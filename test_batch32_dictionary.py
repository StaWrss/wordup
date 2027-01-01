import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_active():
    html = (ROOT / 'app/index.html').read_text(encoding='utf-8')
    match = re.search(r'const CORE_WORDS\s*=\s*(\[.*?\]);\s*const WORDS', html, re.S)
    assert match, 'CORE_WORDS array not found'
    core = json.loads(match.group(1))
    side_text = (ROOT / 'app/dictionary-extra.js').read_text(encoding='utf-8')
    side = json.loads(side_text.split('=', 1)[1].strip().rstrip(';'))
    return core + side


def test_batch32_cards_are_active_and_complete():
    batch = json.loads((ROOT / 'data/batch32-cards.json').read_text(encoding='utf-8'))
    active = load_active()
    active_words = {w['word'].casefold() for w in active}
    assert batch
    for card in batch:
        assert card['word'].casefold() in active_words
        assert card['level'] in {'A1', 'A2', 'B1', 'B2', 'C1', 'C2'}
        assert card['translation'] and re.search(r'[А-Яа-яЁё]', card['translation'])
        assert card['example'] and re.search(r'[A-Za-z]', card['example'])
        assert card['exampleRu'] and re.search(r'[А-Яа-яЁё]', card['exampleRu'])
        assert card['pos'] and card['source']


def test_batch32_has_no_duplicate_headwords():
    batch = json.loads((ROOT / 'data/batch32-cards.json').read_text(encoding='utf-8'))
    words = [re.sub(r'\s+', ' ', w['word'].strip().casefold()) for w in batch]
    assert len(words) == len(set(words))


def test_active_dictionary_has_no_duplicate_normalized_headwords():
    words = [re.sub(r'\s+', ' ', w['word'].strip().casefold()) for w in load_active()]
    assert len(words) == len(set(words))
