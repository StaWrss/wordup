import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def active_words():
    html=(ROOT/'app/index.html').read_text(encoding='utf-8')
    core=json.loads(re.search(r'const CORE_WORDS\s*=\s*(\[.*?\]);\s*const WORDS',html,re.S).group(1))
    side=json.loads((ROOT/'app/dictionary-extra.js').read_text(encoding='utf-8').split('=',1)[1].strip().rstrip(';'))
    return core+side

def test_batch33_cards_are_active_and_complete():
    batch=json.loads((ROOT/'data/batch33-cards.json').read_text(encoding='utf-8'))
    words={x['word'].casefold() for x in active_words()}
    assert len(batch)>=30
    for c in batch:
        assert c['word'].casefold() in words
        assert c['level'] in {'A1','A2','B1','B2','C1','C2'}
        assert re.search(r'[А-Яа-яЁё]',c['translation'])
        assert re.search(r'[A-Za-z]',c['example'])
        assert re.search(r'[А-Яа-яЁё]',c['exampleRu'])
        assert c['pos'] and c['source']
        assert len(c['example'].split())>=4

def test_batch33_has_no_duplicate_headwords():
    batch=json.loads((ROOT/'data/batch33-cards.json').read_text(encoding='utf-8'))
    words=[re.sub(r'\s+',' ',x['word'].strip().casefold()) for x in batch]
    assert len(words)==len(set(words))

def test_active_dictionary_has_no_duplicate_headwords():
    words=[re.sub(r'\s+',' ',x['word'].strip().casefold()) for x in active_words()]
    assert len(words)==len(set(words))
