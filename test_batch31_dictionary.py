import json, re
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).parents[1]
HTML = (ROOT / "app" / "index.html").read_text(encoding="utf-8")
SIDE = (ROOT / "app" / "dictionary-extra.js").read_text(encoding="utf-8")
def norm(s): return re.sub(r"\s+", " ", s.strip().casefold().replace("’", "\\'"))
def active_words():
    start = HTML.index("const CORE_WORDS = ") + len("const CORE_WORDS = ")
    core, _ = json.JSONDecoder().raw_decode(HTML[start:])
    extra = json.loads(SIDE[SIDE.index("=") + 1:].strip().rstrip(";"))
    return core + extra
def test_batch31_addition_is_integrated_and_complete():
    added = [x for x in active_words() if x.get("source") == "WordUp editorial — Batch31 curated entry"]
    assert len(added) == 1
    card = added[0]
    for key in ("word", "translation", "pos", "level", "example", "exampleRu"):
        assert isinstance(card.get(key), str) and card[key].strip()
    assert card["level"] == "A1"
    assert norm(card["word"]) in norm(card["example"])
    assert re.search(r"[а-яё]", card["translation"], re.I)
    assert re.search(r"[а-яё]", card["exampleRu"], re.I)
def test_batch31_does_not_introduce_duplicate_headwords():
    words = [norm(x["word"]) for x in active_words()]
    assert len(words) == len(set(words))
