import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_families_do_not_cross_splits() -> None:
    splits = json.loads(
        (ROOT / "data" / "synthetic" / "notes-v0.1" / "splits.json").read_text(encoding="utf-8")
    )
    train = set(splits["families"]["train"])
    dev = set(splits["families"]["dev"])
    heldout = set(splits["families"]["heldout"])
    assert train.isdisjoint(dev)
    assert train.isdisjoint(heldout)
    assert dev.isdisjoint(heldout)
