#!/usr/bin/env python3
"""WordUp dictionary intake pipeline. Standard library only; candidates never become active by default."""
from __future__ import annotations
import argparse, csv, json, re, sys, hashlib
from pathlib import Path
from collections import Counter, defaultdict

LEVELS = {f'A{i}' for i in (1,2)} | {f'B{i}' for i in (1,2)} | {f'C{i}' for i in (1,2)}
POS_MAP = {
 'noun':'сущ.', 'n':'сущ.', 'verb':'гл.', 'v':'гл.', 'adjective':'прил.', 'adj':'прил.',
 'adverb':'нареч.', 'adv':'нареч.', 'preposition':'предл.', 'prep':'предл.',
 'pronoun':'мест.', 'pron':'мест.', 'conjunction':'союз', 'conj':'союз',
 'interjection':'межд.', 'phrase':'фраза', 'phrasal verb':'фраз. гл.', 'phrasal_verb':'фраз. гл.',
 'idiom':'идиома', 'determiner':'определитель', 'modal verb':'модальный гл.',
 'expression':'выражение', 'fixed expression':'устойчивое выраж.', 'numeral':'числ.',
 'pronoun/adjective':'мест./опр.'
}
# Labels already used by the application. Unknown non-empty labels are not trusted.
VALID_POS = {
 'сущ.','прил.','гл.','нареч.','фраз. гл.','сущ./гл.','предл.','выражение','уст.',
 'фраза','нареч. выраж.','гл. выраж.','гл./сущ.','союз','определитель','идиома','сущ./прил.',
 'мест.','межд.','прил./сущ.','прил./нареч.','сущ. выраж.','фраз. выраж.','прил. выраж.',
 'гл./прил.','прил./гл.','предл./нареч.','нареч./прил.','местоим.','модальный гл.',
 'сущ./нареч.','мест./опр.','нареч./предл.','числ.','грамм. конструкция',
 'устойчивое выраж.','предлог. выраж.','союз. выраж.','вводн.'
}
ALIASES = {
 'word':['word','headword','lemma','term','english','en'],
 'translation':['translation','translate','russian','ru','meaning_ru'],
 'pos':['pos','part_of_speech','part of speech','speech'],
 'level':['level','cefr','cefr_level'],
 'definition':['definition','gloss','meaning','definition_en'],
 'example':['example','example_en','sentence','sentence_en'],
 'exampleRu':['example_ru','exampleru','translation_example','sentence_ru'],
 'source':['source','source_name','provenance'],
 'frequency':['frequency','freq','zipf','rank']
}
CYR = re.compile(r'[А-Яа-яЁё]')
WORD_RE = re.compile(r"^[a-z]+(?:[ '-][a-z]+)*$", re.I)

def norm(s):
    return re.sub(r'\s+', ' ', str(s or '').strip().casefold().replace('’', "'").replace('ё','е'))

def pick(row, key):
    lowered = {str(k).strip().casefold(): v for k,v in row.items()}
    for alias in ALIASES[key]:
        if alias in lowered and str(lowered[alias] or '').strip(): return str(lowered[alias]).strip()
    return ''

def load_rows(path: Path):
    suffix = path.suffix.casefold()
    if suffix == '.json':
        data = json.loads(path.read_text(encoding='utf-8-sig'))
        if isinstance(data, dict): data = data.get('words', data.get('items', data.get('data', [])))
        if not isinstance(data, list): raise ValueError('JSON must be an array or contain words/items/data array')
        return data
    if suffix in ('.csv','.tsv'):
        dialect = 'excel-tab' if suffix == '.tsv' else 'excel'
        with path.open(encoding='utf-8-sig', newline='') as f: return list(csv.DictReader(f, dialect=dialect))
    raise ValueError('Supported input formats: CSV, TSV, JSON')

def parse_row(row, index):
    if not isinstance(row, dict): row = {}
    word = pick(row,'word')
    translation = pick(row,'translation')
    raw_pos = pick(row,'pos')
    pos = POS_MAP.get(raw_pos.casefold(), raw_pos.strip())
    pos_valid = pos in VALID_POS
    level = pick(row,'level').upper() or None
    definition, example, example_ru, source = (pick(row,k) for k in ('definition','example','exampleRu','source'))
    freq = pick(row,'frequency')
    flags=[]; score=0
    if word and WORD_RE.fullmatch(word): score += 20
    else: flags.append('invalid_or_non_english_headword')
    if translation and CYR.search(translation): score += 20
    else: flags.append('missing_or_non_cyrillic_translation')
    if pos_valid: score += 10
    elif pos: flags.append('unknown_pos_label')
    else: flags.append('missing_pos')
    if level in LEVELS: score += 15
    elif level is None: flags.append('cefr_unknown')
    else: flags.append('invalid_cefr')
    if definition: score += 10
    else: flags.append('missing_definition')
    if example and re.search(r'\b[A-Za-z]{2,}\b', example) and len(example.split()) >= 3: score += 10
    else: flags.append('missing_or_weak_example')
    if example_ru and CYR.search(example_ru): score += 10
    else: flags.append('missing_example_translation')
    if source: score += 5
    else: flags.append('missing_source')
    if freq:
        try:
            if float(freq) > 0: score += 5
            else: flags.append('invalid_frequency')
        except ValueError: flags.append('invalid_frequency')
    else: flags.append('frequency_unknown')
    card = {'word':word, 'translation':translation, 'pos':pos, 'level':level,
            'definition':definition, 'example':example, 'exampleRu':example_ru,
            'source':source, 'frequency':freq or None}
    return {'row':index, 'card':card, 'score':score, 'flags':flags, 'status':'candidate', 'pos_valid':pos_valid}

def load_existing(paths):
    found=[]
    for path in (paths or []):
        p=Path(path); txt=p.read_text(encoding='utf-8-sig')
        if p.suffix == '.js':
            m=re.search(r'window\.WORDUP_EXTRA_WORDS\s*=\s*(\[.*?\]);',txt,re.S)
            if not m: raise ValueError(f'Could not locate WORDUP_EXTRA_WORDS array in {p}')
            found.extend(json.loads(m.group(1)))
        elif p.suffix == '.html':
            m=re.search(r'const CORE_WORDS\s*=\s*(\[.*?\]);\s*const WORDS',txt,re.S)
            if not m: raise ValueError(f'Could not locate CORE_WORDS array in {p}')
            found.extend(json.loads(m.group(1)))
        else:
            data=json.loads(txt)
            found.extend(data if isinstance(data,list) else data.get('words',[]))
    return found

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('input', help='CSV, TSV or JSON input')
    ap.add_argument('--existing', nargs='*', help='Existing JSON, index.html and/or dictionary-extra.js for duplicate checks')
    ap.add_argument('--out',default='wordup-import-output',help='Output directory')
    ap.add_argument('--promote',action='store_true',help='Write eligible cards to active JS; off by default')
    ap.add_argument('--min-score',type=int,default=90)
    args=ap.parse_args()
    out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    rows=load_rows(Path(args.input)); parsed=[parse_row(r,i+1) for i,r in enumerate(rows)]
    existing=load_existing(args.existing)
    seen=defaultdict(list)
    for x in existing:
        seen[(norm(x.get('word')),norm(x.get('pos')))].append('existing')
    duplicate_count=0; rejected=0; accepted=[]; review=[]; candidates=[]
    seen_words=defaultdict(set)
    for x in existing:
        seen_words[norm(x.get('word'))].add(norm(x.get('pos')))

    for item in parsed:
        c=item['card']; key=(norm(c['word']),norm(c['pos']))
        if not c['word'] or not c['translation'] or not c['pos_valid'] or not WORD_RE.fullmatch(c['word']):
            item['status']='rejected'; item['flags'].append('required_field_or_headword_failure'); rejected+=1
        elif seen[key]:
            item['status']='duplicate'; item['flags'].append('duplicate_word_pos'); duplicate_count+=1
        else:
            seen[key].append(item['row'])
            word_key=norm(c['word']); other_pos=seen_words[word_key] - {norm(c['pos'])}
            if other_pos:
                item['flags'].append('headword_collision_progress_key_review')
            seen_words[word_key].add(norm(c['pos']))
            # Exact duplicates within the incoming batch are counted separately from existing collisions.
            if item['score'] >= args.min_score and c['level'] in LEVELS and c['example'] and c['exampleRu'] and c['source'] and not other_pos:
                item['status']='eligible_for_activation'; accepted.append(item)
            else:
                item['status']='manual_review'; review.append(item)
        candidates.append(item)
    # Active JS cards keep the application's established field names; unknown CEFR records never enter it.
    active=[]
    if args.promote:
        for item in accepted:
            c=item['card']; active.append({k:c[k] for k in ('level','word','translation','example','exampleRu','pos','source')} | ({'definition':c['definition']} if c['definition'] else {}))
    (out/'candidates.json').write_text(json.dumps(candidates,ensure_ascii=False,indent=2),encoding='utf-8')
    (out/'eligible.json').write_text(json.dumps([x['card'] for x in accepted],ensure_ascii=False,indent=2),encoding='utf-8')
    if args.promote:
        (out/'dictionary-extra-import.js').write_text('window.WORDUP_EXTRA_WORDS = '+json.dumps(active,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
    levels=Counter(x['card']['level'] for x in accepted)
    report={'input_rows':len(rows),'duplicates':duplicate_count,'rejected':rejected,
            'eligible_verified_records':len(accepted),'manual_review':len(review),
            'headword_collision_reviews':sum('headword_collision_progress_key_review' in x['flags'] for x in candidates),
            'unknown_pos_rejected':sum('unknown_pos_label' in x['flags'] for x in candidates),
            'active_cards_written':len(active),'promoted':bool(args.promote),
            'eligible_by_cefr':{k:levels.get(k,0) for k in ('A1','A2','B1','B2','C1','C2')},
            'sources':dict(Counter(x['card']['source'] for x in accepted if x['card']['source'])),
            'note':'Eligibility is rule-based, not a guarantee of linguistic correctness. Candidates are not active unless --promote is explicitly used.'}
    (out/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['WORDUP IMPORT REPORT','',f"Input rows: {len(rows)}",f"Duplicates: {duplicate_count}",f"Rejected: {rejected}",f"Eligible: {len(accepted)}",f"Manual review: {len(review)}",f"Active cards written: {len(active)}",'', 'Eligible by CEFR:']+[f"  {k}: {levels.get(k,0)}" for k in ('A1','A2','B1','B2','C1','C2')]
    (out/'report.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=='__main__': main()
