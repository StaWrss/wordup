import subprocess
from pathlib import Path

ROOT = Path(__file__).parents[1]
HTML = (ROOT / 'app' / 'index.html').read_text(encoding='utf-8')


def between(start, end):
    a = HTML.index(start)
    b = HTML.index(end, a)
    return HTML[a:b].strip()


def run_node(source):
    result = subprocess.run(['node', '-e', source], text=True, capture_output=True)
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout.strip()


class TestBatch28ActiveRecall:
    def test_normalization_and_grading_boundaries(self):
        js = '\n'.join([
            between('function norm(t)', 'function dueProbes()'),
            between('function gradeAnswer(value,translation)', 'function showResult(r)'),
            r'''
const assert=require('node:assert/strict');
const cases=[
 ['ПРИВЕТ!!!','привет','correct'],
 ['  ВСЕ   ХОРОШО. ','всё хорошо','correct'],
 ['быстрый','быстрый; скорый','correct'],
 ['быстрый, скорый','быстрый; скорый','correct'],
 ['температурa','температура','partial'],
 ['температруа','температура','wrong'],
 ['город','большой город','wrong'],
 ['не знаю','знать','wrong'],
 ['кот','котёнок','wrong'],
 ['   ','ответ','wrong'],
 ['верный ответ!','верный ответ','correct'],
 ['очень-важный','очень важный','correct'],
 ['  ПРИВЕТ!!!  ','привет','correct'],
 ['по-моему','по моему','correct']
];
for(const [a,b,want] of cases){const got=gradeAnswer(a,b);assert.equal(got,want,`${a} / ${b}: ${got}`)}
assert.equal(norm('  Ёлка!!! '),'елка');
console.log(`Active Recall ${cases.length+1}/${cases.length+1}`);
'''
        ])
        assert 'Active Recall' in run_node(js)


class TestBatch28SRS:
    def test_srs_intervals_and_early_review(self):
        js = between('function nextReview(old,kind,now,past)', 'function recordTestSrsResult') + r'''
const assert=require('node:assert/strict');
const now=1_800_000_000_000;
let x=nextReview(null,'again',now,[]);assert.equal(x.interval,10);assert.equal(x.lapses,1);assert.equal(x.reps,0);
x=nextReview(null,'test-wrong',now,[]);assert.equal(x.interval,20);
x=nextReview(null,'know',now,[]);assert.equal(x.interval,4320);assert.equal(x.reps,1);
x=nextReview(null,'hard',now,[]);assert.equal(x.interval,1440);
x=nextReview({due:now+60000,interval:1440,reps:2,ease:2.2,lapses:0},'know',now,[]);assert.equal(x.due,now+60000);assert.equal(x.reps,2);
x=nextReview({due:now-1,interval:4320,reps:1,ease:2.2,lapses:0},'know',now,[]);assert.ok(x.interval>=9504);
x=nextReview({due:now-1,interval:20,reps:0,ease:2,lapses:2},'again',now,[]);assert.equal(x.interval,10);assert.equal(x.lapses,3);
assert.throws(()=>nextReview(null,'invalid',now,[]));
console.log('SRS 8/8');
'''
        assert 'SRS 8/8' in run_node(js)


class TestBatch28Backup:
    def test_backup_validation_round_trip_and_rejection(self):
        helpers = r'''
function isPlainObject(v){return v!==null&&typeof v==="object"&&!Array.isArray(v)&&(Object.getPrototypeOf(v)===Object.prototype||Object.getPrototypeOf(v)===null)}
function validValue(t,v){if(t==="words")return Array.isArray(v)&&v.every(x=>typeof x==="string"&&x.trim().length>0&&x.length<=120);if(t==="num")return Number.isFinite(v)&&v>=0;if(t==="map")return isPlainObject(v);if(t==="any")return true;return false}
'''
        js = '\n'.join([
            __import__('re').search(r'const KEYS=[^;]+;', HTML).group(0),
            helpers,
            between('function validateBackupData(data)', 'function backup(){'),
            r'''
const assert=require('node:assert/strict');
const valid={app:'wordup',version:1,data:{known:['hello'],schedule:{hello:{due:1800000000000,interval:1440,reps:1}},history:{hello:[{at:1800000000000,kind:'know'}]},daily:{'2027-01-01':2}}};
assert.deepEqual(parseBackup(JSON.stringify(valid)),valid.data);
for(const bad of [
 {app:'other',version:1,data:valid.data},
 {app:'wordup',version:2,data:valid.data},
 {app:'wordup',version:1,data:{known:'hello',schedule:{}}},
 {app:'wordup',version:1,data:{known:[],schedule:{x:{due:'tomorrow',interval:5}}}},
 {app:'wordup',version:1,data:{known:[],schedule:{},unknownField:1}},
 {app:'wordup',version:1,data:{known:[],schedule:{},daily:{'bad-date':1}}}
])assert.throws(()=>parseBackup(JSON.stringify(bad)));
console.log('Backup validation 7/7');
'''
        ])
        assert 'Backup validation 7/7' in run_node(js)

    def test_import_success_and_rollback(self):
        helpers = r'''
const STORAGE_TXN={a:"slot_a",b:"slot_b",commit:"txn_commit"};
function isPlainObject(v){return v!==null&&typeof v==="object"&&!Array.isArray(v)&&(Object.getPrototypeOf(v)===Object.prototype||Object.getPrototypeOf(v)===null)}
function validValue(t,v){if(t==="words")return Array.isArray(v)&&v.every(x=>typeof x==="string"&&x.trim().length>0&&x.length<=120);if(t==="num")return Number.isFinite(v)&&v>=0;if(t==="map")return isPlainObject(v);if(t==="any")return true;return false}
'''
        js = '\n'.join([
            __import__('re').search(r'const KEYS=[^;]+;', HTML).group(0),
            helpers,
            between('function validateBackupData(data)', 'function backup(){'),
            between('function applyImportedProgress(data)', '$("importFile").onchange='),
            r'''
const assert=require('node:assert/strict');
let store,commits,failSecondCommit;
function reset(fail=false){store=new Map([['wordup_known','["old"]'],['wordup_schedule','{}'],['wordup_history','{}']]);commits=0;failSecondCommit=fail;}
function storageGet(k){return store.has(k)?store.get(k):null}
function storageSet(k,v){store.set(k,String(v))}
function storageRemove(k){store.delete(k)}
function commitV64Snapshot(data){commits++;if(failSecondCommit&&commits===2)throw new Error('simulated final snapshot failure');storageSet(STORAGE_TXN.commit,JSON.stringify({slot:commits===1?'a':'b',checksum:'test'}));}
const incoming={known:['new'],schedule:{new:{due:1800000000000,interval:1440,reps:1}},history:{new:[{at:1800000000000,kind:'know'}]}};
reset();let ok=applyImportedProgress(incoming);assert.equal(ok.ok,true);assert.deepEqual(JSON.parse(store.get('wordup_known')),['new']);assert.ok(store.has('wordup_schedule'));
reset(true);const beforeKnown=store.get('wordup_known'),beforeSchedule=store.get('wordup_schedule');const failed=applyImportedProgress(incoming);assert.equal(failed.ok,false);assert.equal(failed.rollbackOK,true);assert.equal(store.get('wordup_known'),beforeKnown);assert.equal(store.get('wordup_schedule'),beforeSchedule);
console.log('Import/rollback 2/2');
'''
        ])
        assert 'Import/rollback 2/2' in run_node(js)



class TestBatch28RecallAndUndo:
    def test_empty_and_duplicate_recall_submission_are_blocked(self):
        submit = between('function submitRecall()', '$("activeRecallToggle").onclick=')
        js = submit + r'''const assert=require('node:assert/strict');
let activeRecall=true,shown=false,pending=false,index=0,grades=0,reveals=0,results=0,focused=0;
const input={value:'   ',focus(){focused++},setAttribute(){},removeAttribute(){},blur(){}};
function $(id){return input}
function activePool(){return [{word:'sample',translation:'пример'}]}
function gradeAnswer(){grades++;return 'correct'}
function reveal(){reveals++;shown=true}
function showResult(){results++}
submitRecall();assert.equal(focused,1);assert.equal(grades,0);assert.equal(reveals,0);
input.value='пример';submitRecall();assert.equal(grades,1);assert.equal(reveals,1);assert.equal(results,1);
submitRecall();assert.equal(grades,1);assert.equal(reveals,1);assert.equal(results,1);
console.log('Recall submit guards 3/3');
'''
        assert 'Recall submit guards 3/3' in run_node(js)

    def test_undo_restores_the_last_rating(self):
        js = '\n'.join([
            between('function captureRating(word,day=todayKey())', 'function applyRating(state)'),
            between('function applyRating(state)', 'function undoRating()'),
            between('function undoRating()', '$("undoRate").onclick='),
            r'''const assert=require('node:assert/strict');
function todayKey(){return '2027-01-01'}
let schedule={sample:{due:200,interval:20,reps:0}},probe={},hard={},errors={},history={sample:[{at:100,kind:'again'}]},daily={},dailyCards={},dailyReviews={},known=['sample'],streak={last:'2027-01-01',count:1};
let undoState=null,lastRate=123,index=0;
const undoButton={hidden:false};
function $(id){return undoButton}
function persist(){return true}
function activePool(){return [{word:'sample'}]}
function renderCard(){}
function updateStats(){}
function showSafety(){}
const before=captureRating('sample');
schedule.sample={due:999,interval:999,reps:4};history.sample.push({at:200,kind:'know'});known=[];
const after=captureRating('sample');undoState={before,after};
undoRating();
assert.deepEqual(schedule.sample,{due:200,interval:20,reps:0});
assert.deepEqual(history.sample,[{at:100,kind:'again'}]);
assert.deepEqual(known,['sample']);assert.equal(undoState,null);assert.equal(lastRate,0);
console.log('Undo rating 1/1');
'''
        ])
        assert 'Undo rating 1/1' in run_node(js)
