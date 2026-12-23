"""Unit tests for the stratified 50-question exam generator and markdown exporter."""

import random
from pathlib import Path

import pytest

from gamb_exam.db import (
    DEFAULT_DB_PATH,
    create_session,
    get_connection,
    get_question_by_id,
    save_session_answer,
)
from gamb_exam.generator import (
    DOMAIN_QUOTAS,
    PASSING_PERCENT,
    PASSING_SCORE,
    TOTAL_QUESTIONS,
    export_mock_markdown,
    generate_exam_questions,
)
from gamb_exam.seed import seed_database


def test_generate_exam_questions_exact_quotas():
    """Generates an exam from data/gamb_exam.db and verifies exact quotas and uniqueness."""
    questions = generate_exam_questions(db_path=DEFAULT_DB_PATH)
    assert len(questions) == TOTAL_QUESTIONS
    assert len(questions) == 50
    assert PASSING_SCORE == 38
    assert PASSING_PERCENT == 76.0

    # Exact domain quotas
    domain_counts: dict[str, int] = {}
    for q in questions:
        domain = q["domain"]
        domain_counts[domain] = domain_counts.get(domain, 0) + 1

    assert domain_counts.get("prof-relationships") == 14
    assert domain_counts.get("licensure") == 13
    assert domain_counts.get("competence") == 9
    assert domain_counts.get("assessment") == 6
    assert domain_counts.get("privacy") == 5
    assert domain_counts.get("recordkeeping") == 3

    for domain, quota in DOMAIN_QUOTAS.items():
        assert domain_counts[domain] == quota

    # All 50 questions have unique IDs (no duplicates)
    ids = [q["id"] for q in questions]
    assert len(set(ids)) == 50


def test_option_shuffling():
    """Verifies that when shuffle_options=True, the correct option text matches original."""
    questions = generate_exam_questions(db_path=DEFAULT_DB_PATH, shuffle_options=True)
    assert len(questions) == 50

    for q in questions:
        original = get_question_by_id(q["id"], db_path=DEFAULT_DB_PATH)
        assert original is not None

        orig_correct_key = original["correct_option"].strip().upper()
        orig_correct_text = original[f"option_{orig_correct_key.lower()}"]

        shuffled_correct_key = q["correct_option"].strip().upper()
        shuffled_correct_text = q[f"option_{shuffled_correct_key.lower()}"]

        assert shuffled_correct_text == orig_correct_text

        # All four options must be a permutation of the original options
        orig_opts = sorted([original["option_a"], original["option_b"], original["option_c"], original["option_d"]])
        shuffled_opts = sorted([q["option_a"], q["option_b"], q["option_c"], q["option_d"]])
        assert orig_opts == shuffled_opts


def test_shuffle_options_false():
    """Verifies that shuffle_options=False preserves original options and correct key."""
    questions = generate_exam_questions(db_path=DEFAULT_DB_PATH, shuffle_options=False)
    for q in questions:
        orig = get_question_by_id(q["id"], db_path=DEFAULT_DB_PATH)
        assert orig is not None
        assert q["correct_option"] == orig["correct_option"]
        assert q["option_a"] == orig["option_a"]
        assert q["option_b"] == orig["option_b"]
        assert q["option_c"] == orig["option_c"]
        assert q["option_d"] == orig["option_d"]


def test_prioritize_unseen(tmp_db_path: Path):
    """Verifies prioritize_unseen=True prioritizes questions with fewest prior answers and default is False."""
    seed_database(tmp_db_path)

    # Inspect questions in 'recordkeeping' domain (quota = 3, total = 21)
    conn = get_connection(tmp_db_path)
    cur = conn.cursor()
    cur.execute("SELECT id FROM questions WHERE domain = 'recordkeeping' ORDER BY id ASC")
    recordkeeping_ids = [row["id"] for row in cur.fetchall()]
    conn.close()

    assert len(recordkeeping_ids) >= 3

    # Mark all but 2 of the recordkeeping questions as answered
    unseen_ids = set(recordkeeping_ids[:2])
    seen_ids = recordkeeping_ids[2:]

    session_id = create_session(db_path=tmp_db_path)
    for qid in seen_ids:
        save_session_answer(
            session_id=session_id,
            question_id=qid,
            selected_option="A",
            is_correct=True,
            db_path=tmp_db_path,
        )

    # Default generate_exam_questions has prioritize_unseen=False
    default_questions = generate_exam_questions(db_path=tmp_db_path)
    assert len(default_questions) == 50

    # Explicitly generate exam questions with prioritize_unseen=True
    questions = generate_exam_questions(db_path=tmp_db_path, prioritize_unseen=True)
    generated_rk_ids = {q["id"] for q in questions if q["domain"] == "recordkeeping"}

    # Both unseen questions MUST be prioritized into the 3 selected questions
    assert len(generated_rk_ids) == 3
    assert unseen_ids.issubset(generated_rk_ids)


def test_export_mock_markdown(tmp_path: Path):
    """Verifies mock exam markdown export generates valid questions and key files."""
    questions = generate_exam_questions(db_path=DEFAULT_DB_PATH)
    questions_path, key_path = export_mock_markdown(questions, output_dir=tmp_path)

    assert questions_path.is_file()
    assert key_path.is_file()
    assert questions_path.name == "mock_questions.md"
    assert key_path.name == "mock_key.md"

    q_content = questions_path.read_text(encoding="utf-8")
    k_content = key_path.read_text(encoding="utf-8")

    # Questions file contains instructions, cutoff, disclaimer
    assert "60 minutes" in q_content
    assert "50" in q_content
    assert "38" in q_content
    assert "LEGAL" in q_content
    assert "DISCLAIMER" in q_content

    # Questions file contains all 50 question texts and 4 options
    for q in questions:
        assert q["question_text"] in q_content
        assert q["option_a"] in q_content
        assert q["option_b"] in q_content
        assert q["option_c"] in q_content
        assert q["option_d"] in q_content

    # Key file contains all 50 correct options, citations, and explanations
    assert "Domain Score Worksheet" in k_content
    for q in questions:
        assert q["source_citation"] in k_content
        assert q["explanation"] in k_content
        assert q["correct_option"] in k_content


def test_export_mock_markdown_with_custom_id(tmp_path: Path):
    """Verifies mock_id parameter formats filenames properly."""
    questions = generate_exam_questions(db_path=DEFAULT_DB_PATH)
    q_path, k_path = export_mock_markdown(questions, output_dir=tmp_path, mock_id=1)
    assert q_path.name == "mock1_questions.md"
    assert k_path.name == "mock1_key.md"


def test_rng_determinism():
    """Verifies providing an rng produces deterministic question ordering and shuffling."""
    rng1 = random.Random(12345)
    rng2 = random.Random(12345)
    q1 = generate_exam_questions(db_path=DEFAULT_DB_PATH, rng=rng1)
    q2 = generate_exam_questions(db_path=DEFAULT_DB_PATH, rng=rng2)

    assert [q["id"] for q in q1] == [q["id"] for q in q2]
    assert [q["correct_option"] for q in q1] == [q["correct_option"] for q in q2]
    assert [q["option_a"] for q in q1] == [q["option_a"] for q in q2]


def test_export_mock_markdown_invalid_count(tmp_path: Path):
    """Verifies export_mock_markdown raises ValueError if questions count != 50."""
    with pytest.raises(ValueError, match="Expected 50 questions"):
        export_mock_markdown([], output_dir=tmp_path)


def test_generate_exam_count_validation():
    """Verifies generate_exam requires count=50 to satisfy domain quotas."""
    from gamb_exam.generator import generate_exam

    exam = generate_exam(50, db_path=DEFAULT_DB_PATH)
    assert len(exam) == 50

    with pytest.raises(ValueError, match="Georgia jurisprudence exam simulation requires count=50"):
        generate_exam(25, db_path=DEFAULT_DB_PATH)



def test_domain_targets_round_up_to_at_least_70_percent():
    """Per-domain targets are never below 70% and together clear the pass mark."""
    from gamb_exam.generator import domain_target

    targets = {domain: domain_target(quota) for domain, quota in DOMAIN_QUOTAS.items()}
    for domain, quota in DOMAIN_QUOTAS.items():
        assert targets[domain] / quota >= 0.70, f"{domain} target is below 70%"
        assert (targets[domain] - 1) / quota < 0.70, f"{domain} target is higher than needed"
    assert sum(targets.values()) >= PASSING_SCORE


def test_pool_has_no_exam_logistics_items(tmp_path: Path):
    """Items about the test itself (PSI bulletin logistics) are not study content."""
    from gamb_exam.generator import NON_EXAM_SUBTOPICS

    pool = _pool()
    assert all(q["subtopic"] != "exam-logistics" for q in pool)
    assert all("PSI" not in q["source_citation"] for q in pool)
    tmp_db = tmp_path / "logistics.db"
    seed_database(db_path=tmp_db)
    for seed in range(10):
        questions = generate_exam_questions(db_path=tmp_db, rng=random.Random(seed))
        assert all(q["subtopic"] not in NON_EXAM_SUBTOPICS for q in questions)


def _pool() -> list[dict]:
    import json

    pool_path = Path(__file__).resolve().parent.parent / "gamb_exam" / "question_pool.json"
    return json.loads(pool_path.read_text(encoding="utf-8"))


def test_every_item_has_tier_and_outline_topic():
    """Each pool item carries a tier (1-3) and an outline topic; no old study-only compact tag."""
    pool = _pool()
    for q in pool:
        assert q.get("tier") in (1, 2, 3), q["id"]
        assert isinstance(q.get("topic"), str) and q["topic"].strip(), q["id"]
        assert q["subtopic"] != "study-only-compact", q["id"]
    # Every domain can fill three disjoint forms from tier 1 and tier 2 items alone
    for domain, quota in DOMAIN_QUOTAS.items():
        strong = sum(
            1 for q in pool if q["domain"] == domain and q["tier"] < 3 and q["subtopic"] != "exam-logistics"
        )
        assert strong >= 3 * quota, (domain, strong)


def test_exam_sampling_caps_and_tier_weights(tmp_path: Path):
    """Quotas exact; at most one compact item, five tier 3 items and three items per source;
    core items are drawn far more often than their share of the pool."""
    from gamb_exam.generator import (
        MAX_COMPACT_PER_EXAM,
        MAX_PER_SOURCE,
        MAX_TIER3_PER_EXAM,
        TIER3_ALLOWANCE,
        is_compact_item,
        is_exam_eligible,
        item_source,
    )

    by_id = {q["id"]: q for q in _pool()}
    tmp_db = tmp_path / "caps.db"
    seed_database(db_path=tmp_db)
    tier_counts = {1: 0, 2: 0, 3: 0}
    runs = 300
    for seed in range(runs):
        questions = generate_exam_questions(db_path=tmp_db, rng=random.Random(seed))
        items = [by_id[q["id"]] for q in questions]
        assert len({q["id"] for q in items}) == 50
        for domain, quota in DOMAIN_QUOTAS.items():
            in_domain = [q for q in items if q["domain"] == domain]
            assert len(in_domain) == quota
            assert sum(q["tier"] == 3 for q in in_domain) <= TIER3_ALLOWANCE[domain]
        assert sum(is_compact_item(q) for q in items) <= MAX_COMPACT_PER_EXAM
        assert sum(q["tier"] == 3 for q in items) <= MAX_TIER3_PER_EXAM
        sources: dict[str, int] = {}
        for q in items:
            sources[item_source(q)] = sources.get(item_source(q), 0) + 1
            tier_counts[q["tier"]] += 1
        assert max(sources.values()) <= MAX_PER_SOURCE
    eligible = [q for q in by_id.values() if is_exam_eligible(q)]
    pool_share_t1 = sum(q["tier"] == 1 for q in eligible) / len(eligible)
    # Micro-detail items sit in the Extended set, which exams do not draw from.
    pool_share_t3 = sum(q["tier"] == 3 for q in by_id.values()) / len(by_id)
    drawn = runs * 50
    assert tier_counts[1] / drawn >= 0.5 > pool_share_t1
    assert tier_counts[3] / drawn <= 0.10 < pool_share_t3


def test_select_domain_items_relaxes_caps_only_when_pool_is_too_small():
    """A pool of tier 3 compact items still fills the quota (caps relax) instead of failing."""
    from gamb_exam.generator import select_domain_items

    tiny = [
        {
            "id": i,
            "domain": "licensure",
            "subtopic": "43-39",
            "source_citation": "O.C.G.A. § 43-39-22, Art. X",
            "tier": 3,
            "topic": "PSYPACT Practice",
        }
        for i in range(1, 6)
    ]
    picked = select_domain_items(tiny, "licensure", 4, random.Random(0), {})
    assert len({q["id"] for q in picked}) == 4


def test_consolidation_id_map_covers_every_old_item():
    """Every id of the 1,336-item pool maps to an item of this pool (no fact dropped silently)."""
    import json

    root = Path(__file__).resolve().parent.parent
    data = json.loads((root / "data" / "consolidation_id_map.json").read_text(encoding="utf-8"))
    ids = {q["id"] for q in _pool()}
    assert set(data["map"]) == {str(i) for i in range(1, 1337)}
    removed = set(data.get("removed", {}))
    assert {v for k, v in data["map"].items() if k not in removed} <= ids
    assert all(data["map"][k] is None for k in removed)
    for old, info in data["retired"].items():
        assert data["map"][old] == info["covered_by"]


def test_existing_database_is_updated_when_pool_changes(tmp_path: Path):
    """A database seeded from an older pool is brought up to date, keeping history."""
    from gamb_exam.db import ensure_db_initialized, get_pool_fingerprint, set_pool_fingerprint
    from gamb_exam.seed import current_pool_fingerprint

    tmp_db = tmp_path / "stale.db"
    seed_database(db_path=tmp_db)
    assert get_pool_fingerprint(tmp_db) == current_pool_fingerprint()
    assert ensure_db_initialized(tmp_db) is False

    # Simulate a database left over from an older pool: one stale question text,
    # one recorded answer, and an old fingerprint.
    conn = get_connection(tmp_db)
    try:
        with conn:
            conn.execute("UPDATE questions SET question_text = 'STALE' WHERE id = 1")
    finally:
        conn.close()
    session_id = create_session(mode="test", db_path=tmp_db)
    save_session_answer(session_id, 1, "A", True, db_path=tmp_db)
    set_pool_fingerprint("older-pool", db_path=tmp_db)

    assert ensure_db_initialized(tmp_db) is True
    assert get_question_by_id(1, db_path=tmp_db)["question_text"] != "STALE"
    assert get_pool_fingerprint(tmp_db) == current_pool_fingerprint()
    conn = get_connection(tmp_db)
    try:
        assert conn.execute("SELECT count(*) FROM session_answers").fetchone()[0] == 1
    finally:
        conn.close()


def test_custom_database_without_fingerprint_is_left_alone(tmp_db_path: Path):
    """A hand-built database (no fingerprint, not the default path) is never overwritten."""
    from gamb_exam.db import ensure_db_initialized, init_db, insert_question

    init_db(tmp_db_path)
    insert_question(
        {
            "domain": "licensure",
            "subtopic": "custom",
            "source_citation": "Custom",
            "question_text": "Custom question?",
            "option_a": "a",
            "option_b": "b",
            "option_c": "c",
            "option_d": "d",
            "correct_option": "A",
            "explanation": "custom",
        },
        db_path=tmp_db_path,
    )
    assert ensure_db_initialized(tmp_db_path) is False
    assert get_question_by_id(1, db_path=tmp_db_path)["question_text"] == "Custom question?"
