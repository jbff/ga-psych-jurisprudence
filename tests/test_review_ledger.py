"""Every question and every flash card must have been reviewed in its current wording."""
import json
from pathlib import Path

from gamb_exam.generator import CORE_SET, DOMAIN_QUOTAS, STUDY_SETS
from gamb_exam.review_ledger import unreviewed_changes

REPO_ROOT = Path(__file__).resolve().parent.parent


def _pool() -> list[dict]:
    return json.loads((REPO_ROOT / "gamb_exam" / "question_pool.json").read_text(encoding="utf-8"))


def test_no_item_changed_without_review():
    """A question or card edited (or added) after review fails here until re-read and re-stamped."""
    assert unreviewed_changes() == []


def test_every_reviewed_item_has_question_and_card_verdicts():
    ledger = json.loads((REPO_ROOT / "data" / "item_review.json").read_text(encoding="utf-8"))
    covered: set[int] = set()
    for entry in ledger["items"]:
        for part in ("question", "card"):
            assert entry[part]["verdict"] in {"keep", "rewrite", "split", "drop"}
            assert entry[part]["reason"].strip()
        covered.update(entry["result_ids"])
    assert covered == {q["id"] for q in _pool()}


def test_every_item_is_core_or_extended_and_core_fills_three_forms():
    pool = _pool()
    assert all(q.get("set") in STUDY_SETS for q in pool)
    for domain, quota in DOMAIN_QUOTAS.items():
        core = [q for q in pool if q["domain"] == domain and q["set"] == CORE_SET]
        assert len(core) >= 3 * quota, f"Core set too small in {domain}"


def test_core_and_extended_decks_partition_the_master_deck():
    def rows(name: str) -> list[str]:
        text = (REPO_ROOT / "anki" / name).read_text(encoding="utf-8")
        return [line for line in text.split("\n") if line and not line.startswith("#")]

    master = rows("gamb_deck.tsv")
    core, extended = rows("gamb_deck_core.tsv"), rows("gamb_deck_extended.tsv")
    assert sorted(core + extended) == sorted(master)
    pool = _pool()
    assert len(core) == sum(q["set"] == CORE_SET for q in pool)
    assert all(" core " in f" {row.split(chr(9))[2]} " for row in core)
    assert all(" extended " in f" {row.split(chr(9))[2]} " for row in extended)


def test_no_item_is_about_the_examination_itself():
    """Test-day and test-administration items were removed and must not return."""
    banned = ("psi ", "test center", "testing center", "picture identification", "closed-book", "closed book")
    for q in _pool():
        text = (q["question_text"] + " " + " ".join(q["options"].values())).lower()
        assert not any(word in text for word in banned), f"Q{q['id']} looks like a test-logistics item"
