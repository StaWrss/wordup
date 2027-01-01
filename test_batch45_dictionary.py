import json
from pathlib import Path
import re

ROOT = Path(__file__).parents[1]

def norm(value):
    return re.sub(r"\s+", " ", value.strip().casefold()).replace("’", "'")

def test_batch45_cards_are_integrated_once_and_total_is_5000():
    html = (ROOT / "app" / "index.html").read_text(encoding="utf-8")
    match = re.search(r"const CORE_WORDS = (\[.*?\]);\s*const WORDS", html, re.S)
    assert match
    core = json.loads(match.group(1))
    side = json.loads((ROOT / "app" / "dictionary-extra.js").read_text(encoding="utf-8").split("=", 1)[1].strip().rstrip(";"))
    batch = json.loads((ROOT / "data" / "batch45-cards.json").read_text(encoding="utf-8"))
    words = [norm(card["word"]) for card in core + side]
    assert len(words) == 5000
    assert len(set(words)) == 5000
    assert len(batch) == 67
    assert all(words.count(norm(card["word"])) == 1 for card in batch)
    assert all(card.get("translation") and card.get("example") and card.get("exampleRu") and card.get("pos") for card in batch)
