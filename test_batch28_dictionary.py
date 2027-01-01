import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parents[1]
HTML = (ROOT / 'app' / 'index.html').read_text(encoding='utf-8')
EXTRA_TEXT = (ROOT / 'app' / 'dictionary-extra.js').read_text(encoding='utf-8')


def norm(value):
    return re.sub(r"\s+", " ", value.strip().casefold().replace('’', "'"))


def all_words():
    start = HTML.index('const CORE_WORDS = ') + len('const CORE_WORDS = ')
    core, _ = json.JSONDecoder().raw_decode(HTML[start:])
    extra_start = EXTRA_TEXT.index('=') + 1
    extra = json.loads(EXTRA_TEXT[extra_start:].strip().rstrip(';'))
    return core + extra


def test_all_dictionary_cards_have_required_fields_and_valid_cefr():
    words = all_words()
    valid_levels = {'A1', 'A2', 'B1', 'B2', 'C1', 'C2'}
    for item in words:
        for field in ('word', 'translation', 'example', 'exampleRu', 'pos', 'level'):
            assert isinstance(item.get(field), str) and item[field].strip(), (item.get('word'), field)
        assert item['level'] in valid_levels, item
        assert len(item['word']) <= 100
        assert len(item['example']) >= 8 and len(item['exampleRu']) >= 8


def test_no_duplicate_normalized_word_pos_pairs():
    seen = set()
    for item in all_words():
        key = (norm(item['word']), norm(item['pos']))
        assert key not in seen, key
        seen.add(key)



def test_no_active_headword_collisions_across_parts_of_speech():
    # Progress is keyed by headword in the current app schema. Different POS
    # entries would therefore share schedule/history and must remain staged.
    seen = set()
    for item in all_words():
        head = norm(item['word'])
        assert head not in seen, head
        seen.add(head)

def test_batch28_additions_are_present_and_level_distribution_is_not_flat():
    added = [x for x in all_words() if x.get('source') == 'WordUp editorial — Batch28 curated entry']
    counts = Counter(x['level'] for x in added)
    assert len(added) >= 140
    assert counts['A1'] > counts['B1']
    assert counts['A2'] > counts['B1']
    assert counts['B1'] > counts['B2'] > counts['C1'] >= counts['C2']
    assert counts['B2'] > 0
    assert sum(counts.values()) == len(added)


def test_examples_contain_the_headword_or_phrase():
    added = [x for x in all_words() if x.get('source') == 'WordUp editorial — Batch28 curated entry']
    for item in added:
        assert norm(item['word']) in norm(item['example']), item['word']


def test_combined_pos_labels_do_not_duplicate_a_separate_pos_card():
    by_word = {}
    for item in all_words():
        by_word.setdefault(norm(item['word']), set()).add(norm(item['pos']))
    for word, labels in by_word.items():
        for label in labels:
            if '/' not in label:
                continue
            components = {part.strip() for part in label.split('/')}
            assert not (components & (labels - {label})), (word, label, labels)


def test_batch29_additions_are_present_and_provenanced():
    added = [x for x in all_words() if x.get('source') == 'WordUp editorial — Batch29 curated entry']
    counts = Counter(x['level'] for x in added)
    assert len(added) == 33
    assert counts['A2'] > 0 and counts['B1'] > 0 and counts['B2'] > 0 and counts['C1'] > 0
    assert all(x['word'].casefold() in x['example'].casefold() for x in added)
