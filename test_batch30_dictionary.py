import json, re
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).parents[1]
HTML=(ROOT/'app'/'index.html').read_text(encoding='utf-8')
SIDE=(ROOT/'app'/'dictionary-extra.js').read_text(encoding='utf-8')
def norm(s): return re.sub(r'\s+',' ',s.strip().casefold().replace('’',"'"))
def all_words():
 start=HTML.index('const CORE_WORDS = ')+len('const CORE_WORDS = ')
 core,_=json.JSONDecoder().raw_decode(HTML[start:])
 extra=json.loads(SIDE[SIDE.index('=')+1:].strip().rstrip(';'))
 return core+extra
def test_batch30_has_large_curated_addition():
 added=[x for x in all_words() if x.get('source')=='WordUp editorial — Batch30 curated entry']
 assert len(added)==110
 counts=Counter(x['level'] for x in added)
 assert counts['A2']>0 and counts['B1']>0 and counts['B2']>0 and counts['C1']>0
 assert sum(counts.values())==110
def test_batch30_cards_are_complete_and_examples_contain_headword():
 added=[x for x in all_words() if x.get('source')=='WordUp editorial — Batch30 curated entry']
 for x in added:
  for field in ('word','translation','pos','level','example','exampleRu'):
   assert isinstance(x.get(field),str) and x[field].strip(), (x.get('word'),field)
  assert x['level'] in {'A1','A2','B1','B2','C1','C2'}
  assert norm(x['word']) in norm(x['example']),x['word']
  assert re.search('[а-яё]',x['translation'],re.I)
  assert re.search('[а-яё]',x['exampleRu'],re.I)
def test_no_duplicate_active_headwords_after_batch30():
 words=[norm(x['word']) for x in all_words()]
 assert len(words)==len(set(words))
