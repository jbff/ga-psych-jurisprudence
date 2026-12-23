"""Stratified 50-question exam generator and markdown exporter for the Georgia Jurisprudence Exam."""

from __future__ import annotations

import math
import random
import re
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

# Subtopic tags that mark study-only items: kept in study mode and the
# flashcards but never drawn into a simulated exam. None at present (the
# exam-logistics items about the test itself were removed from the pool).
NON_EXAM_SUBTOPICS: frozenset[str] = frozenset()

# --- Exam sampling rule -------------------------------------------------------
# Every pool item carries a tier and an outline topic (see question_pool.json):
#   tier 1  core rule a practising Georgia psychologist must know
#   tier 2  supporting number, deadline, condition or exception
#   tier 3  micro-detail (governance, procedure, housekeeping, bare definitions)
# A simulated exam keeps the domain quotas exact and, inside each domain, takes
# one item per outline topic in turn so the exam spreads across topics. Within a
# topic the item is drawn with these weights, so core rules dominate:
TIER_WEIGHTS: dict[int, int] = {1: 6, 2: 3, 3: 1}
# Tier 3 items allowed per domain in one exam:
TIER3_ALLOWANCE: dict[str, int] = {
    "prof-relationships": 1,
    "licensure": 1,
    "competence": 1,
    "assessment": 1,
    "privacy": 1,
    "recordkeeping": 1,
}
# ... and in the whole exam:
MAX_TIER3_PER_EXAM: int = 5
# Items on the Psychology Interjurisdictional Compact (O.C.G.A. § 43-39-22)
# allowed in one exam:
MAX_COMPACT_PER_EXAM: int = 1
COMPACT_CITATION_MARK: str = "43-39-22"
# Items from one Code section, Board rule or APA standard allowed in one exam (for example Rule 510-2-.05 or O.C.G.A. § 37-3-1):
MAX_PER_SOURCE: int = 3
# Study mode and the flash cards are not affected by the caps above.

# --- Core and Extended --------------------------------------------------------
# Every pool item belongs to one study set (field "set" in question_pool.json):
#   core      the default: short questions on what a candidate most needs
#   extended  everything else the sources say (governance, procedure, penalty
#             ranges, fine detail); optional second-pass material
# Simulated exams, the practice forms and the default drill use Core only.
CORE_SET: str = "core"
EXTENDED_SET: str = "extended"
STUDY_SETS: tuple[str, ...] = (CORE_SET, EXTENDED_SET)

_SOURCE_RE = re.compile(r"\d+-\d+-\.\d+|\d+-\d+-\d+(?:\.\d+)?|\b\d{1,2}\.\d{2}\b")
_POOL_JSON = Path(__file__).resolve().parent / "question_pool.json"
_META_CACHE: dict[str, Any] = {"mtime": None, "meta": {}}


def load_item_meta() -> dict[int, tuple[int, str, str]]:
    """Return {question id: (tier, outline topic, study set)} from question_pool.json."""
    try:
        mtime = _POOL_JSON.stat().st_mtime
    except OSError:
        return {}
    if _META_CACHE["mtime"] != mtime:
        import json

        with _POOL_JSON.open("r", encoding="utf-8") as f:
            pool = json.load(f)
        _META_CACHE["meta"] = {
            q["id"]: (
                int(q.get("tier", 1)),
                str(q.get("topic") or "Other"),
                str(q.get("set") or CORE_SET),
            )
            for q in pool
        }
        _META_CACHE["mtime"] = mtime
    return _META_CACHE["meta"]


def item_set(question: dict[str, Any]) -> str:
    """Study set of the item: "core" or "extended"."""
    study_set = question.get("set")
    if not study_set and "options" in question:
        # A pool-style item that names no set (hand-built pools) counts as Core.
        return CORE_SET
    if not study_set:
        # Database rows carry no set: look it up in the pool by id.
        study_set = load_item_meta().get(question.get("id"), (1, "", CORE_SET))[2]
    return str(study_set)


def is_exam_eligible(question: dict[str, Any]) -> bool:
    """Return True if the question may be drawn into a simulated exam (Core items only)."""
    if (question.get("subtopic") or "") in NON_EXAM_SUBTOPICS:
        return False
    return item_set(question) == CORE_SET


def is_compact_item(question: dict[str, Any]) -> bool:
    """Return True if the question is on the Psychology Interjurisdictional Compact."""
    return COMPACT_CITATION_MARK in (question.get("source_citation") or "")


def item_source(question: dict[str, Any]) -> str:
    """Code section, Board rule or APA standard the item cites, without paragraph."""
    cite = question.get("source_citation") or ""
    m = _SOURCE_RE.search(cite)
    return m.group(0) if m else cite


def item_tier(question: dict[str, Any]) -> int:
    tier = question.get("tier")
    if tier is None:
        tier = load_item_meta().get(question.get("id"), (1, "", CORE_SET))[0]
    return int(tier)


def item_topic(question: dict[str, Any]) -> str:
    topic = question.get("topic")
    if not topic:
        topic = load_item_meta().get(question.get("id"), (1, "", CORE_SET))[1]
    return str(topic or question.get("subtopic") or "Other")


def select_domain_items(
    candidates: list[dict[str, Any]],
    domain: str,
    quota: int,
    rng: random.Random,
    state: dict[str, Any] | None = None,
    prioritize_unseen: bool = False,
) -> list[dict[str, Any]]:
    """Pick `quota` items for one domain under the exam sampling rule.

    `candidates` are the exam-eligible items of the domain. `state` is shared by
    the domains of one exam: compact items drawn ("compact"), tier 3 items drawn
    ("tier3") and items drawn per source ("sources").
    """
    if state is None:
        state = {}
    state.setdefault("compact", 0)
    state.setdefault("tier3", 0)
    source_count: dict[str, int] = state.setdefault("sources", {})  # type: ignore[assignment]
    if len(candidates) < quota:
        raise ValueError(
            f"Insufficient questions in domain '{domain}': requested {quota}, found {len(candidates)}"
        )
    candidates = sorted(candidates, key=lambda x: x.get("id", 0))
    # Look tier, topic and source up once per item.
    tiers = {id(q): item_tier(q) for q in candidates}
    topics = {id(q): item_topic(q) for q in candidates}
    sources = {id(q): item_source(q) for q in candidates}
    allowance = TIER3_ALLOWANCE.get(domain, 0)
    picked: list[dict[str, Any]] = []
    picked_ids: set[Any] = set()
    tier3 = 0
    # relax 0: all caps; 1: tier-3 allowance lifted; 2: compact cap lifted too;
    # 3: per-source cap lifted. Relaxation only happens when a (small) pool
    # cannot fill the quota otherwise.
    relax = 0
    def allowed(q: dict[str, Any]) -> bool:
        if q.get("id") in picked_ids:
            return False
        if relax < 1 and tiers[id(q)] >= 3 and (
            tier3 >= allowance or state["tier3"] >= MAX_TIER3_PER_EXAM
        ):
            return False
        if relax < 2 and is_compact_item(q) and state["compact"] >= MAX_COMPACT_PER_EXAM:
            return False
        if relax < 3 and source_count.get(sources[id(q)], 0) >= MAX_PER_SOURCE:
            return False
        return True

    def answered(q: dict[str, Any]) -> int:
        return q.get("times_answered", 0) or 0

    round_used: set[str] = set()
    while len(picked) < quota:
        usable = [q for q in candidates if allowed(q)]
        if not usable:
            relax += 1
            if relax > 3:
                raise ValueError(f"Insufficient questions in domain '{domain}'")
            continue
        if prioritize_unseen:
            least = min(answered(q) for q in usable)
            usable = [q for q in usable if answered(q) == least]
        open_topics = sorted({topics[id(q)] for q in usable} - round_used)
        if not open_topics:
            # every topic that can still offer an item has had its turn
            round_used.clear()
            continue
        # Topics that can only offer tier 3 items wait until the others have had a turn.
        mixed = sorted({topics[id(q)] for q in usable if tiers[id(q)] < 3} - round_used)
        topic = rng.choice(mixed or open_topics)
        round_used.add(topic)
        options = [q for q in usable if topics[id(q)] == topic]
        weights = [TIER_WEIGHTS.get(tiers[id(q)], 1) for q in options]
        choice = rng.choices(options, weights=weights, k=1)[0]
        picked.append(choice)
        picked_ids.add(choice.get("id"))
        source_count[sources[id(choice)]] = source_count.get(sources[id(choice)], 0) + 1
        if tiers[id(choice)] >= 3:
            tier3 += 1
            state["tier3"] += 1
        if is_compact_item(choice):
            state["compact"] += 1
    return picked


def select_exam_items(
    items: list[dict[str, Any]],
    rng: random.Random,
    exclude_ids: set[Any] | None = None,
    prioritize_unseen: bool = False,
) -> list[dict[str, Any]]:
    """Pick a full exam (domain quotas exact) from pool items under the sampling rule."""
    state: dict[str, Any] = {}
    selected: list[dict[str, Any]] = []
    for domain, quota in DOMAIN_QUOTAS.items():
        eligible = [q for q in items if q.get("domain") == domain and is_exam_eligible(q)]
        candidates = [q for q in eligible if not exclude_ids or q.get("id") not in exclude_ids]
        if len(candidates) < quota:
            candidates = eligible
        selected.extend(
            select_domain_items(candidates, domain, quota, rng, state, prioritize_unseen)
        )
    return selected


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
    "question pool and flashcard deck. The repository has since been expanded in Version 2.0 and, in Version 3.0 (12/23/2026), re-checked item by item against the source text and split into a Core and an Extended set. "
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
    "question pool and flashcard deck. The repository has since been expanded in Version 2.0 and, in Version 3.0 (12/23/2026), re-checked item by item against the source text and split into a Core and an Extended set. "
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
        excluded = sorted(NON_EXAM_SUBTOPICS)
        placeholders = ", ".join("?" for _ in excluded)
        state: dict[str, Any] = {}
        for domain, quota in DOMAIN_QUOTAS.items():
            query = f"""
                SELECT q.*, COUNT(sa.id) AS times_answered
                FROM questions q
                LEFT JOIN session_answers sa ON q.id = sa.question_id
                WHERE q.domain = ?
                  AND COALESCE(q.subtopic, '') NOT IN ({placeholders})
                GROUP BY q.id
                ORDER BY q.id
            """
            cursor.execute(query, (domain, *excluded))
            candidates = [dict(row) for row in cursor.fetchall()]
            core = [q for q in candidates if is_exam_eligible(q)]
            # Core only; a reduced pool (tests, custom databases) that cannot fill
            # the quota from Core falls back to every item of the domain.
            candidates = core if len(core) >= quota else candidates
            picked = select_domain_items(
                candidates, domain, quota, _rng, state, prioritize_unseen
            )
            for row in picked:
                row.pop("times_answered", None)
                sampled_questions.append(row)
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

