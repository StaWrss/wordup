import json
from pathlib import Path
import re

ROOT = Path(__file__).parents[1]


def norm(value):
    return re.sub(r"\s+", " ", value.strip().casefold()).replace("’", "'")


def test_batch44_cards_are_integrated_once():
    html = (ROOT / "app" / "index.html").read_text(encoding="utf-8")
    core_match = re.search(r"const CORE_WORDS = (\[.*?\]);\s*\n", html, re.S)
    assert core_match
    core = json.loads(core_match.group(1))
    sidecar_text = (ROOT / "app" / "dictionary-extra.js").read_text(encoding="utf-8")
    sidecar = json.loads(sidecar_text.split("=", 1)[1].strip().rstrip(";"))
    batch = json.loads((ROOT / "data" / "batch44-cards.json").read_text(encoding="utf-8"))
    counts = {}
    for card in core + sidecar:
        counts[norm(card["word"])] = counts.get(norm(card["word"]), 0) + 1
    assert len(batch) == 48
    assert all(counts[norm(card["word"])] == 1 for card in batch)
    assert all(card.get("translation") and card.get("example") and card.get("exampleRu") and card.get("pos") for card in batch)
    assert len(counts) == len(core) + len(sidecar)
