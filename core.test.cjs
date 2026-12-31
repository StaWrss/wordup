const test=require('node:test');const assert=require('node:assert/strict');
const MERGED={"analyse": "analyze", "apologise": "apologize", "emphasise": "emphasize", "scrutinise": "scrutinize", "criticise": "criticize"};
function norm(t){return t.toLowerCase().replace(/ё/g,"е").replace(/[.!?«»"]/g,"").replace(/\s+/g," ").trim()}
function variants(t){return [t.replace(/\(.*?\)/g,""),t.replace(/[()]/g,"")].flatMap(x=>x.split(/[,;\/]/)).concat(t).map(norm).filter(Boolean)}
function englishVariants(t){const n=norm(t);return [n,...Object.entries(MERGED).filter(([from,to])=>norm(to)===n).map(([from])=>norm(from))]}
function nextReview(old,kind,now,past){
 const fail=kind==="again"||kind==="test-wrong",seenFails=(past||[]).filter(x=>x.kind==="again"||x.kind==="test-wrong").length;
 let lapses=old&&Number.isFinite(old.lapses)?old.lapses:seenFails,ease=old&&Number.isFinite(old.ease)?old.ease:Math.max(1.3,2.2-.2*Math.min(lapses,4)),reps=old&&Number.isFinite(old.reps)?old.reps:0,minutes;
 if(fail){lapses++;ease=Math.max(1.3,ease-.2);reps=0;minutes=kind==="again"?10:20}
 else{if(old&&old.due>now)return {...old,last:now,lastRating:kind};const first=!old||old.reps===0,base=lapses>=3?1440:lapses?2880:4320;
  if(kind==="know"){minutes=first?base:Math.max(base,Math.round((old.interval||base)*ease));ease=Math.min(2.6,ease+.05)}
  else if(kind==="hard"){const prior=old&&Number.isFinite(old.interval)?old.interval:1440;minutes=first?Math.min(1440,prior):Math.max(10,Math.min(prior,Math.round(prior*1.2)));ease=Math.max(1.3,ease-.05)}
  else{minutes=Math.max(1440,Math.round((old.interval||1440)*(1+(ease-1)*.3)))}minutes=Math.min(525600,minutes);reps++}
 return {...(old||{}),due:now+minutes*60000,interval:minutes,reps,ease:Math.round(ease*100)/100,lapses,last:now,lastRating:kind};
}

test('SRS failure schedules a short retry and resets repetitions',()=>{const now=100000;const r=nextReview({due:now,interval:4320,reps:4,ease:2.1,lapses:0},'again',now,[]);assert.equal(r.interval,10);assert.equal(r.reps,0);assert.ok(r.due<now+11*60000)});
test('SRS test error never increases interval',()=>{const now=100000;const r=nextReview({due:now,interval:4320,reps:3,ease:2,lapses:0},'test-wrong',now,[]);assert.equal(r.interval,20);assert.equal(r.reps,0)});
test('Hard recall does not increase an existing interval',()=>{const now=100000;const r=nextReview({due:now,interval:4320,reps:3,ease:2,lapses:0},'hard',now,[]);assert.ok(r.interval<=4320);assert.equal(r.lastRating,'hard')});
test('Hard recall preserves a short lapse interval',()=>{const now=100000;const r=nextReview({due:now,interval:10,reps:0,ease:1.8,lapses:1},'hard',now,[]);assert.equal(r.interval,10)});
test('Easy recall increases interval only after due date',()=>{const now=100000;const old={due:now-1,interval:4320,reps:2,ease:2,lapses:0};const r=nextReview(old,'know',now,[]);assert.ok(r.interval>=4320)});
test('Early success does not advance the due date',()=>{const now=100000;const old={due:now+60000,interval:4320,reps:2,ease:2,lapses:0};const r=nextReview(old,'know',now,[]);assert.equal(r.due,old.due)});
test('Russian normalization handles ё, punctuation and spaces',()=>assert.equal(norm('  Ёлка,   дом! '),'елка, дом'));
test('Translation variants split common alternatives',()=>assert.ok(variants('привет, здравствуй').includes('здравствуй')));
test('English spelling accepts known UK-US variant',()=>assert.ok(englishVariants('analyze').includes('analyse')));
test('Empty or malformed interval data stays bounded',()=>{const r=nextReview(null,'again',0,[]);assert.equal(r.interval,10);assert.ok(Number.isFinite(r.due))});
