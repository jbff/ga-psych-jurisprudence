"""Stratified 50-question exam generator and markdown exporter for the Georgia Jurisprudence Exam."""

from __future__ import annotations

import math
import random
from pathlib import Path
from typing import Any

from gamb_exam.db import (
    ensure_db_initialized,
    get_connection,
)

DOMAIN_QUOTAS: dict[str, int] = {
    "prof-relationships": 14,
    "licensure": 13,
    "competence": 9,
    "assessment": 6,
    "privacy": 5,
    "recordkeeping": 3,
}

# Subtopic tags that mark study-only items (for example exam-day logistics from the
# PSI bulletin). They are not part of the official content outline, so they stay in
# study mode and the flashcards but are never drawn into a simulated exam.
#
# The subtopic "study-only-compact" marks the housekeeping provisions of the Psychology
# Interjurisdictional Compact (O.C.G.A. § 43-39-22): the Commission's governance,
# finances, rulemaking, oversight, dispute resolution, enforcement against states,
# effective date, withdrawal, amendment, construction and severability, the
# Coordinated Database, the recitals and purposes, and definitions that the
# practice articles do not turn on. The tag is OFF by default: those items are
# exam-eligible, because the Board's outline does not exclude them. To keep them
# out of simulated exams, practice forms and the mock exam, add
# "study-only-compact" to this set and run `gamb-exam build-assets`; nothing
# else needs to change.
NON_EXAM_SUBTOPICS: frozenset[str] = frozenset({"exam-logistics"})


def is_exam_eligible(question: dict[str, Any]) -> bool:
    """Return True if the question may be drawn into a simulated exam."""
    return (question.get("subtopic") or "") not in NON_EXAM_SUBTOPICS


def domain_target(quota: int) -> int:
    """Smallest whole number of correct answers that is at least 70% of the quota."""
    return math.ceil(quota * 0.70 - 1e-9)


TOTAL_QUESTIONS: int = 50
PASSING_SCORE: int = 38
PASSING_PERCENT: float = 76.0

DOMAIN_DISPLAY_NAMES: dict[str, str] = {
    "prof-relationships": "Professional Relationships",
    "licensure": "Licensure and Regulations",
    "competence": "Competence",
    "assessment": "Assessment",
    "privacy": "Privacy and Confidentiality",
    "recordkeeping": "Recordkeeping and Fees",
}

LEGAL_DISCLAIMER: str = (
    "> [!WARNING]\n"
    "> **LEGAL & REGULATORY DISCLAIMER & EXAM REALITY NOTICE**:\n"
    "> The study materials, question pools, flashcards, reference sheets, and practice exams contained in this repository "
    "are **independently authored study aids** and are **NOT official examination materials** from the "
    "Georgia State Board of Examiners of Psychologists, PSI Services LLC, or the Association of State "
    "and Provincial Psychology Boards (ASPPB). While based on public statutory and regulatory texts "
    "(O.C.G.A. and Georgia Board Rules Chapter 510), these materials **have not been verified, reviewed, or approved "
    "by any licensing board, testing vendor, or regulatory authority**.\n"
    ">\n"
    "> **Field Validation & Exam Format Reality**: In an *n*=1 sample, the author passed the actual Georgia "
    "Psychology Jurisprudence Examination (GAMB) administered at PSI after studying solely from Version 1.0 of this "
    "question pool and flashcard deck. The repository has since been expanded in Version 2.0 (11/06/2026) to be even more thorough. "
    "**However, candidates must be aware that the format, details, narrative structure, complexity, and approach of "
    "the questions on the actual GAMB exam are NOT AT ALL like the direct, fact-checking practice questions in this package.** "
    "The actual examination heavily features applied clinical vignettes, practical decision-making, and indirect scenarios. "
    "While it has been our deliberate **aim to cover all testable legal and regulatory facts** so that candidates have the raw "
    "statutory knowledge necessary to reason through complex questions on the real exam, **we make no claim, representation, "
    "or guarantee that all testable facts are covered**, or that studying this material will result in a passing score. "
    "Laws and regulations change, and these materials may contain errors or omissions. Use of these materials is entirely at your "
    "own risk. The author and contributors disclaim all liability for any claims, damages, direct or consequential losses, "
    "examination outcomes, or reliance upon these materials."
)

LEGAL_DISCLAIMER_HTML: str = (
    "The study materials, question pools, flashcards, reference sheets, and practice exams contained in this repository "
    "are <strong>independently authored study aids</strong> and are <strong>NOT official examination materials</strong> "
    "from the Georgia State Board of Examiners of Psychologists, PSI Services LLC, or the Association of State "
    "and Provincial Psychology Boards (ASPPB). While based on public Georgia statutes (O.C.G.A.) and Board Rules "
    "(Chapter 510), these materials <strong>have not been verified, reviewed, or approved by any licensing board, "
    "testing vendor, or regulatory authority</strong>.<br><br>"
    "<strong>Field Validation &amp; Exam Format Reality:</strong> In an <em>n</em>=1 sample, the author passed the actual "
    "Georgia Psychology Jurisprudence Examination (GAMB) administered at PSI after studying solely from Version 1.0 of this "
    "question pool and flashcard deck. The repository has since been expanded in Version 2.0 (11/06/2026) to be even more thorough. "
    "<strong>However, candidates must be aware that the format, details, narrative structure, complexity, and approach of "
    "the questions on the actual GAMB exam are NOT AT ALL like the direct, fact-checking practice questions in this package.</strong> "
    "The actual examination heavily features applied clinical vignettes, practical decision-making, and indirect scenarios. "
    "While it has been our deliberate <strong>aim to cover all testable legal and regulatory facts</strong> so that candidates "
    "have the raw statutory knowledge necessary to reason through complex questions on the real exam, <strong>we make no claim, "
    "representation, or guarantee that all testable facts are covered</strong>, or that studying this material will result in a passing score. "
    "Laws and regulations change, and these materials may contain errors or omissions. Use of these materials is entirely at your own risk. "
    "The author and contributors disclaim all liability for any claims, damages, direct or consequential losses, examination outcomes, "
    "or reliance upon these materials."
)


def shuffle_question_options(
    question: dict[str, Any], rng: random.Random | None = None
) -> dict[str, Any]:
    """Dynamically shuffle options A, B, C, D for a question and update correct_option."""
    q = dict(question)
    _rng = rng if rng is not None else random.Random()

    orig_correct_letter = q["correct_option"].strip().upper()
    orig_options = {
        "A": q["option_a"],
        "B": q["option_b"],
        "C": q["option_c"],
        "D": q["option_d"],
    }

    pairs = [
        (orig_options["A"], orig_correct_letter == "A"),
        (orig_options["B"], orig_correct_letter == "B"),
        (orig_options["C"], orig_correct_letter == "C"),
        (orig_options["D"], orig_correct_letter == "D"),
    ]
    _rng.shuffle(pairs)

    letters = ["A", "B", "C", "D"]
    for idx, (text, is_correct) in enumerate(pairs):
        letter = letters[idx]
        q[f"option_{letter.lower()}"] = text
        if is_correct:
            q["correct_option"] = letter

    return q


def generate_exam_questions(
    db_path: Path | str | None = None,
    prioritize_unseen: bool = False,
    shuffle_options: bool = True,
    rng: random.Random | None = None,
) -> list[dict[str, Any]]:
    """Generate a stratified 50-question exam matching official Board domain quotas.

    Args:
        db_path: Path to the SQLite database. If None, uses DEFAULT_DB_PATH.
        prioritize_unseen: If True, prioritizes questions answered least often in prior sessions (default False).
        shuffle_options: If True, shuffles options A, B, C, D dynamically.
        rng: Optional Random instance for deterministic generation.

    Returns:
        List of 50 sampled question dicts.
    """
    ensure_db_initialized(db_path)
    _rng = rng if rng is not None else random.Random()
    conn = get_connection(db_path)
    if rng is not None:
        conn.create_function(
            "RANDOM",
            0,
            lambda: rng.randint(-9223372036854775808, 9223372036854775807),
        )

    sampled_questions: list[dict[str, Any]] = []

    try:
        cursor = conn.cursor()
        for domain, quota in DOMAIN_QUOTAS.items():
            if prioritize_unseen:
                query = """
                    SELECT q.*, COUNT(sa.id) AS times_answered
                    FROM questions q
                    LEFT JOIN session_answers sa ON q.id = sa.question_id
                    WHERE q.domain = ?
                      AND COALESCE(q.subtopic, '') NOT IN (__PH__)
                    GROUP BY q.id
                    ORDER BY times_answered ASC, RANDOM()
                    LIMIT ?
                """
            else:
                query = """
                    SELECT q.*
                    FROM questions q
                    WHERE q.domain = ?
                      AND COALESCE(q.subtopic, '') NOT IN (__PH__)
                    ORDER BY RANDOM()
                    LIMIT ?
                """
            excluded = sorted(NON_EXAM_SUBTOPICS)
            query = query.replace("__PH__", ", ".join("?" for _ in excluded))
            cursor.execute(query, (domain, *excluded, quota))
            rows = cursor.fetchall()
            if len(rows) < quota:
                raise ValueError(
                    f"Insufficient questions in domain '{domain}': requested {quota}, found {len(rows)}"
                )
            for row in rows:
                sampled_questions.append(dict(row))
    finally:
        conn.close()

    # Shuffle the combined 50 questions across domains
    _rng.shuffle(sampled_questions)

    # Optionally shuffle options A, B, C, D for each question
    if shuffle_options:
        sampled_questions = [
            shuffle_question_options(q, rng=_rng) for q in sampled_questions
        ]

    return sampled_questions


def export_mock_markdown(
    questions: list[dict[str, Any]],
    output_dir: Path | str = "mocks",
    mock_id: int | str | None = None,
) -> tuple[Path, Path]:
    """Export questions and answer key to Markdown files.

    Args:
        questions: List of 50 question dicts.
        output_dir: Target directory for exported files.
        mock_id: Optional identifier for filenames and titles.

    Returns:
        Tuple of (questions_path, key_path).
    """
    if len(questions) != TOTAL_QUESTIONS:
        raise ValueError(
            f"Expected {TOTAL_QUESTIONS} questions, got {len(questions)}"
        )

    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    if mock_id is None:
        q_filename = "mock_questions.md"
        k_filename = "mock_key.md"
        exam_title = "Mock Exam"
    elif isinstance(mock_id, int):
        q_filename = f"mock{mock_id}_questions.md"
        k_filename = f"mock{mock_id}_key.md"
        exam_title = f"Mock Exam #{mock_id}"
    else:
        str_id = str(mock_id)
        if str_id.startswith("mock"):
            q_filename = f"{str_id}_questions.md"
            k_filename = f"{str_id}_key.md"
            exam_title = f"Mock Exam ({str_id})"
        else:
            q_filename = f"mock_{str_id}_questions.md"
            k_filename = f"mock_{str_id}_key.md"
            exam_title = f"Mock Exam ({str_id})"

    questions_path = out_path / q_filename
    key_path = out_path / k_filename

    # Build questions content
    q_lines = [
        f"# Georgia Psychology Jurisprudence Examination — {exam_title}",
        "",
        LEGAL_DISCLAIMER,
        "",
        "## Exam Instructions",
        "- **Time limit:** 60 minutes",
        f"- **Number of questions:** {TOTAL_QUESTIONS} multiple-choice questions",
        f"- **Passing score:** {PASSING_SCORE} out of {TOTAL_QUESTIONS} ({PASSING_PERCENT:.1f}%)",
        "- **Format:** Closed book, 4 options per question (A, B, C, D).",
        "- Select the single best answer for each question.",
        "",
        "---",
        "",
    ]

    for idx, q in enumerate(questions, start=1):
        q_lines.extend(
            [
                f"**Q{idx}.** {q['question_text']}",
                "",
                f"A. {q['option_a']}",
                f"B. {q['option_b']}",
                f"C. {q['option_c']}",
                f"D. {q['option_d']}",
                "",
                "---",
                "",
            ]
        )

    # Build key content
    k_lines = [
        f"# Georgia Psychology Jurisprudence Examination — {exam_title} Answer Key",
        "",
        LEGAL_DISCLAIMER,
        "",
        "## Domain Score Worksheet",
        "",
        "Use this worksheet to calculate your domain scores and diagnose areas needing further review.",
        "",
        "| Domain | Total Items | Your Score | Target % (>=70%) | Status |",
        "|:-------|:-----------:|:----------:|:----------------:|:------:|",
    ]

    for domain_code, quota in DOMAIN_QUOTAS.items():
        disp_name = DOMAIN_DISPLAY_NAMES.get(domain_code, domain_code)
        target_correct = domain_target(quota)
        k_lines.append(
            f"| {disp_name} (`{domain_code}`) | {quota} | / {quota} | {target_correct}/{quota} | [ ] Pass  [ ] Review |"
        )

    k_lines.extend(
        [
            f"| **Total Exam** | **{TOTAL_QUESTIONS}** | **/ {TOTAL_QUESTIONS}** | **Passing: {PASSING_SCORE}/{TOTAL_QUESTIONS} ({PASSING_PERCENT:.1f}%)** | [ ] PASS  [ ] FAIL |",
            "",
            "### Scoring Guide",
            f"- **{PASSING_SCORE}–{TOTAL_QUESTIONS} correct:** Passing score. You meet the minimum Georgia Jurisprudence standard.",
            f"- **Below {PASSING_SCORE}:** Not passing. Review missed domains and re-take after focused study.",
            "- **Domain-level target:** Aim for at least 70% in each domain to ensure balanced preparation.",
            "",
            "---",
            "",
            "## Answer Key & Explanations",
            "",
            "| Q# | Domain | Answer | Citation | Explanation |",
            "|:--:|:-------|:------:|:---------|:------------|",
        ]
    )

    for idx, q in enumerate(questions, start=1):
        clean_citation = str(q.get("source_citation", "")).replace("|", "\\|").replace("\n", " ").strip()
        clean_explanation = str(q.get("explanation", "")).replace("|", "\\|").replace("\n", " ").strip()
        k_lines.append(
            f"| {idx} | {q.get('domain', '')} | {q.get('correct_option', '')} | {clean_citation} | {clean_explanation} |"
        )

    k_lines.extend(
        [
            "",
            "---",
            "",
            "## Detailed Item-by-Item Review",
            "",
        ]
    )

    for idx, q in enumerate(questions, start=1):
        k_lines.extend(
            [
                f"### Question {idx}",
                f"- **Domain:** `{q.get('domain', '')}`",
                f"- **Question:** {q.get('question_text', '')}",
                f"- **Correct Answer:** {q.get('correct_option', '')}",
                f"- **Citation:** {q.get('source_citation', '')}",
                f"- **Explanation:** {q.get('explanation', '')}",
                "",
            ]
        )

    questions_path.write_text("\n".join(q_lines), encoding="utf-8")
    key_path.write_text("\n".join(k_lines), encoding="utf-8")

    return (questions_path, key_path)


def generate_exam(
    count: int = 50,
    db_path: Path | str | None = None,
    prioritize_unseen: bool = False,
    shuffle_options: bool = True,
    rng: random.Random | None = None,
) -> list[dict[str, Any]]:
    """Convenience alias for generate_exam_questions returning 50 questions."""
    if count != 50:
        raise ValueError(
            f"Georgia jurisprudence exam simulation requires count=50 to satisfy statutory domain quotas, got {count}"
        )
    return generate_exam_questions(
        db_path=db_path,
        prioritize_unseen=prioritize_unseen,
        shuffle_options=shuffle_options,
        rng=rng,
    )

