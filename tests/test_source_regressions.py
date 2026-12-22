"""Regression tests tying corrected answers to the source text held in sources/.

Each case names a question, words that its keyed answer (or explanation) must
contain, and words that must be present in the cited source file. The cases are
the answers corrected in the December 2026 review; a change to either the pool or
the source text that breaks the link fails here.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from gamb_exam.seed import DEFAULT_TSV_PATH, QUESTION_POOL_JSON

ROOT = Path(__file__).resolve().parent.parent
RULES = "sources/rules_510/department_510_full.txt"
PSI = "sources/psi/README.md"  # pointer file; the bulletin itself is not redistributed
SAT = "sources/ocga_satellites/"
CH39 = "sources/ocga_43-39/"

# (question id, words required in keyed answer + explanation, source file, words required in source)
CASES: list[tuple[int, list[str], str, list[str]]] = [
    (21, ["1,500"], RULES, ["1500 hours"]),
    (25, ["2,000"], RULES, ["internship of at least 2000 hours"]),
    (32, ["may not use the license"], RULES, ["510-7-.03"]),
    (41, ["four years"], RULES, ["shall maintain for four years"]),
    (98, ["seven days after it is executed"], SAT + "37-3-41.md", ["shall expire seven days after it is executed"]),
    (104, ["as soon as the emergency has ended"], RULES, ["as soon as the emergency has ended or appropriate services are available"]),
    (160, ["three years after", "seven years"], RULES, ["three years after the age of majority"]),
    (173, ["disciplined by this board"], RULES, ["510-5-.10"]),
    (250, ["same effect as a revocation"], SAT + "43-1-19.md", ["voluntary surrender"]),
    (428, ["conclusive evidence"], SAT + "43-1-19.md", ["conclusive evidence"]),
    (440, ["237 coliseum drive"], RULES, ["237 Coliseum Drive"]),
    (441, ["non-refundable", "one year"], RULES, ["510-1-.05"]),
    (442, ["employing, using, persuading, inducing, enticing, or coercing"], SAT + "19-7-5.md",
     ["employing, using, persuading, inducing, enticing, or coercing any minor who is not such person's spouse"]),
    (443, ["person in charge"], SAT + "19-7-5.md", ["person in charge"]),
    (449, ["previously convicted", "21 years of age or older"], SAT + "16-6-3.md", ["21 years of age or older"]),
    (453, ["not less than 25 years", "probation for life"], SAT + "16-6-4.md", ["probation for life"]),
    (462, ["fingerprint record check"], CH39 + "43-39-8.md", ["fingerprint record check"]),
    (463, ["50 questions", "five to ten"], PSI, ["38 out of 50", "experimental"]),
    (465, ["38 correct out of 50"], PSI, ["38 out of 50"]),
    (499, ["18 years of age or older", "65 years of age or older"], SAT + "30-5-3.md",
     ["means a person 65 years of age or older who is not a resident"]),
    (510, ["five years", "three references"], RULES, ["510-3-.02"]),
    (517, ["minimum of three", "maximum of eight"], RULES, ["minimum of three (3) psychologists"]),
]


def _norm(text: str) -> str:
    text = text.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", text).lower()


@pytest.fixture(scope="module")
def pool() -> dict[int, dict]:
    with open(QUESTION_POOL_JSON, encoding="utf-8") as f:
        return {q["id"]: q for q in json.load(f)}


@pytest.mark.parametrize("qid,answer_words,source_file,source_words", CASES, ids=[f"Q{c[0]}" for c in CASES])
def test_corrected_answer_matches_source(pool, qid, answer_words, source_file, source_words):
    question = pool[qid]
    keyed = question["options"][question["correct_option"]]
    haystack = _norm(keyed + " " + question["explanation"])
    for words in answer_words:
        assert _norm(words) in haystack, f"Q{qid}: keyed answer/explanation no longer says {words!r}"
    source_path = ROOT / source_file
    assert source_path.exists(), f"Q{qid}: source file {source_file} is missing"
    source_text = _norm(source_path.read_text(encoding="utf-8", errors="ignore"))
    for words in source_words:
        assert _norm(words) in source_text, f"Q{qid}: source {source_file} no longer contains {words!r}"


def test_no_question_cites_repealed_privilege_statute(pool):
    """O.C.G.A. § 24-9-21 was repealed; privilege questions must cite § 24-5-501."""
    offenders = [qid for qid, q in pool.items() if "24-9-21" in q["source_citation"]]
    assert not offenders, f"Questions still citing repealed § 24-9-21: {offenders}"


def test_every_cited_statute_section_is_held(pool):
    """Every O.C.G.A. section cited by a question has a text file in sources/."""
    from gamb_exam.fact_registry import citation_keys

    missing: set[str] = set()
    for q in pool.values():
        for key in citation_keys(q["source_citation"]):
            if key == "PSI" or key.startswith(("APA ", "Rule ")):
                continue
            name = key.replace(".", "_") + ".md"
            if not ((ROOT / CH39 / name).exists() or (ROOT / SAT / name).exists()):
                missing.add(key)
    assert not missing, f"Cited sections with no source file: {sorted(missing)}"


def test_card_n_matches_question_n(pool):
    """Card n carries question n's citation and its domain tag."""
    with open(DEFAULT_TSV_PATH, encoding="utf-8") as f:
        rows = [line.rstrip("\n").split("\t") for line in f if line.strip() and not line.startswith("#")]
    assert len(rows) == len(pool)
    for qid, row in enumerate(rows, start=1):
        question = pool[qid]
        assert len(row) == 3, f"Card {qid} must have 3 columns"
        assert question["domain"] in row[2].split(), f"Card {qid} lacks domain tag {question['domain']}"
        for fid in question["fact_ids"]:
            assert f"fact:{fid}" in row[2].split(), f"Card {qid} lacks tag fact:{fid}"


# Wording confirmed against the official Code (LexisNexis public access,
# current through the 2026 sessions) on 2026-12-22. Each tuple is
# (file, text that must be present, text that must be absent).
OFFICIAL_TEXT_CHECKS = [
    (SAT + "19-7-5.md", "United States Space Force", None),
    (SAT + "24-5-501.md", "(10) Communications made in the context of victim centered practices", None),
    (SAT + "37-3-41.md", "As used in this Code section, the term", "For purposes of this Code section, the term"),
    (SAT + "37-3-42.md", "As used in this subsection, the term", "For purposes of this subsection, the term"),
    (CH39 + "43-39-22.md", "2. Has a mechanism in place for receiving and investigating complaints about licensed individuals; 4. Requires an Identity History Summary", None),
]


@pytest.mark.parametrize("source_file,present,absent", OFFICIAL_TEXT_CHECKS)
def test_statute_file_matches_official_wording(source_file, present, absent):
    text = (ROOT / source_file).read_text(encoding="utf-8")
    assert present in text
    if absent:
        assert absent not in text


@pytest.mark.parametrize("section", ["43-1-19", "43-1-27"])
def test_future_statute_versions_are_marked_not_in_force(section):
    future = ROOT / SAT / f"{section}_effective_2027-07-01.md"
    assert "NOT YET IN FORCE" in future.read_text(encoding="utf-8")
    assert "until July 1, 2027" in (ROOT / SAT / f"{section}.md").read_text(encoding="utf-8")
