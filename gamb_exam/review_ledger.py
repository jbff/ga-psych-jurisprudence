"""Item review ledger: every question and card carries a stamp of its reviewed text.

`data/item_review.json` records the verdict each question and each flash card
received when it was read on its own against its source. `data/item_review_stamps.json`
holds, per item id, a fingerprint of the reviewed question and of the reviewed card.
The test suite fails when an item's text no longer matches its stamp, so a
question or card cannot be changed, or a new one added, without being reviewed
and stamped again:

    python -m gamb_exam.review_ledger --check
    python -m gamb_exam.review_ledger --stamp   # only after re-reading the changed items
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
POOL_PATH = REPO_ROOT / "gamb_exam" / "question_pool.json"
DECK_PATH = REPO_ROOT / "anki" / "gamb_deck.tsv"
STAMPS_PATH = REPO_ROOT / "data" / "item_review_stamps.json"


def _digest(parts: list[str]) -> str:
    return hashlib.sha256("\x1f".join(parts).encode("utf-8")).hexdigest()[:16]


def current_stamps() -> dict[str, dict[str, str]]:
    """Fingerprints of every question and card as they stand now."""
    pool = json.loads(POOL_PATH.read_text(encoding="utf-8"))
    cards = [
        line.split("\t")
        for line in DECK_PATH.read_text(encoding="utf-8").split("\n")
        if line and not line.startswith("#")
    ]
    stamps: dict[str, dict[str, str]] = {}
    for question, card in zip(pool, cards, strict=True):
        options = question["options"]
        stamps[str(question["id"])] = {
            "question": _digest(
                [
                    question["question_text"],
                    *(options[k] for k in "ABCD"),
                    question["correct_option"],
                    question["explanation"],
                ]
            ),
            "card": _digest([card[0], card[1]]),
        }
    return stamps


def unreviewed_changes() -> list[str]:
    """Describe every item whose text differs from its reviewed stamp."""
    recorded = json.loads(STAMPS_PATH.read_text(encoding="utf-8"))["stamps"]
    current = current_stamps()
    problems: list[str] = []
    for item_id, stamp in current.items():
        seen = recorded.get(item_id)
        if seen is None:
            problems.append(f"item {item_id}: no review stamp")
            continue
        for part in ("question", "card"):
            if seen[part] != stamp[part]:
                problems.append(f"item {item_id}: {part} changed since it was reviewed")
    problems.extend(f"item {i}: stamped but not in the pool" for i in recorded if i not in current)
    return problems


def write_stamps() -> int:
    stamps = current_stamps()
    payload = {
        "note": (
            "Fingerprint of each reviewed question and flash card. Regenerate only after "
            "the changed items have been re-read against their sources."
        ),
        "stamps": stamps,
    }
    STAMPS_PATH.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
    return len(stamps)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true", help="list items changed since review")
    group.add_argument("--stamp", action="store_true", help="record the current text as reviewed")
    args = parser.parse_args()
    if args.stamp:
        print(f"Stamped {write_stamps()} items.")
        return 0
    problems = unreviewed_changes()
    print("\n".join(problems) if problems else "Every question and card matches its review stamp.")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
