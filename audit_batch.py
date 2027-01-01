#!/usr/bin/env python3
"""Audit a WordUp dictionary delta against CORE + sidecar without changing app files."""
import argparse, json, re, pathlib, collections

def norm(value):
    return re.sub(r"\s+", " ", value.strip().casefold()).replace("’", "'")

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--app',type=pathlib.Path,required=True,help='WordUp/app directory')
    ap.add_argument('--batch',type=pathlib.Path,required=True,help='JSON array of candidate cards')
    ap.add_argument('--promoted',action='store_true',help='verify a batch already merged into the active dictionary')
    args=ap.parse_args()
    html=(args.app/'index.html').read_text(encoding='utf-8')
    m=re.search(r'const CORE_WORDS\s*=\s*(\[.*?\]);\s*const WORDS',html,re.S)
    if not m: raise SystemExit('CORE_WORDS array not found')
    core=json.loads(m.group(1))
    raw=(args.app/'dictionary-extra.js').read_text(encoding='utf-8')
    side=json.loads(raw.split('=',1)[1].strip().rstrip(';'))
    batch=json.loads(args.batch.read_text(encoding='utf-8'))
    active=[norm(x['word']) for x in core+side]
    counts=collections.Counter(active)
    batch_keys=[norm(x['word']) for x in batch]
    dup_active=[w for w in batch_keys if counts[w]]
    dup_batch=[w for w,n in collections.Counter(batch_keys).items() if n>1]
    missing=[x['word'] for x in batch if not norm(x['word']) in counts]
    active_duplicates=[w for w,n in counts.items() if n>1]
    result={'core':len(core),'sidecar':len(side),'active_total':len(core)+len(side),'batch_cards':len(batch),'batch_by_level':dict(collections.Counter(x['level'] for x in batch)),'duplicate_in_batch':dup_batch,'duplicate_in_active_dictionary':active_duplicates}
    if args.promoted:
        result['batch_cards_present_exactly_once']=[w for w in batch_keys if counts[w]==1]
        result['batch_cards_with_wrong_active_count']=[w for w in batch_keys if counts[w]!=1]
        failed=bool(dup_batch or active_duplicates or result['batch_cards_with_wrong_active_count'])
    else:
        result['candidate_words_already_in_dictionary']=dup_active
        failed=bool(dup_batch or active_duplicates or dup_active)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if failed: raise SystemExit(1)
if __name__=='__main__': main()
