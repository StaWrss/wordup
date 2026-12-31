const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');

const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');

function extractFunction(name) {
  const marker = `function ${name}(`;
  const start = html.indexOf(marker);
  assert.notEqual(start, -1, `Missing ${name} in index.html`);
  const brace = html.indexOf('{', start);
  let depth = 0, quote = null, escaped = false, lineComment = false, blockComment = false;
  for (let i = brace; i < html.length; i++) {
    const c = html[i], n = html[i + 1];
    if (lineComment) { if (c === '\n') lineComment = false; continue; }
    if (blockComment) { if (c === '*' && n === '/') { blockComment = false; i++; } continue; }
    if (quote) {
      if (escaped) { escaped = false; continue; }
      if (c === '\\') { escaped = true; continue; }
      if (c === quote) quote = null;
      continue;
    }
    if (c === '/' && n === '/') { lineComment = true; i++; continue; }
    if (c === '/' && n === '*') { blockComment = true; i++; continue; }
    if (c === '"' || c === "'" || c === '`') { quote = c; continue; }
    if (c === '{') depth++;
    if (c === '}' && --depth === 0) return html.slice(start, i + 1);
  }
  throw new Error(`Could not extract ${name}`);
}

const functionNames = [
  'storageGet', 'storageSet', 'storageRemove', 'storageKeys', 'storageChecksum',
  'snapshotRecord', 'restoreV64Snapshot', 'commitV64Snapshot',
  'isPlainObject', 'validStoredValue', 'validValue', 'validateBackupData', 'parseBackup', 'applyImportedProgress', 'read'
];
const functionSource = functionNames.map(extractFunction).join('\n');
const prefix = `
const STORAGE_TXN={a:"wordup_v64_snapshot_a",b:"wordup_v64_snapshot_b",commit:"wordup_v64_snapshot_commit"};
const STORAGE_DATA_KEYS=["probe","hard","errors","schedule","known","saved","seen","correct","total","daily","dailyCards","dailyTests","dailyReviews","streak","dailyTarget","newWordsTarget","placementResult","history","quizHistory"];
const KEYS={probe:"map",history:"map",quizHistory:"any",hard:"map",errors:"map",known:"words",saved:"words",schedule:"map",daily:"map",dailyCards:"map",dailyTests:"map",dailyReviews:"map",streak:"map",seen:"num",correct:"num",total:"num",dailyTarget:"num",newWordsTarget:"num",placementResult:"any"};
let storageUnavailable=false;
`;

function makeStorage(initial = new Map(), faults = {}) {
  const map = new Map(initial);
  let failedSet = false, failedRemove = false;
  const api = {
    getItem(key) { if (faults.get && faults.get(key)) throw new Error('get blocked'); return map.has(key) ? map.get(key) : null; },
    setItem(key, value) { if (faults.set && faults.set(key) && !failedSet) { failedSet = true; throw new Error('quota/write blocked'); } map.set(key, String(value)); },
    removeItem(key) { if (faults.remove && faults.remove(key) && !failedRemove) { failedRemove = true; throw new Error('remove blocked'); } map.delete(key); }
  };
  return { map, api };
}
function contextFor(storage) {
  const context = { window: { localStorage: storage.api }, console: { warn() {}, error() {} }, broken: [] };
  vm.createContext(context);
  vm.runInContext(prefix + functionSource, context);
  return context;
}

const baseData = (known = ['hello']) => ({
  probe:{},hard:{},errors:{},schedule:{hello:{due:1000,interval:10,reps:1}},known,saved:[],seen:1,correct:1,total:1,
  daily:{},dailyCards:{},dailyTests:{},dailyReviews:{},streak:{last:'',count:0},dailyTarget:10,newWordsTarget:10,
  placementResult:null,history:{},quizHistory:[]
});

test('storage adapter converts browser storage access failures into explicit errors', () => {
  const st = makeStorage(new Map(), { get: key => key === 'x' });
  const c = contextFor(st);
  assert.throws(() => c.storageGet('x'), /localStorage read failed/);
  assert.equal(vm.runInContext('storageUnavailable', c), true);
});


test('read quarantines malformed legacy values and returns a safe default', () => {
  const st = makeStorage(new Map([['wordup_seen','\"many\"'],['wordup_known','{bad json']]));
  const c = contextFor(st);
  assert.equal(c.read('seen', 0), 0);
  assert.equal(c.read('known', [] ).length, 0);
  assert.equal(st.map.get('wordup_corrupt_seen'), '"many"');
  assert.equal(st.map.get('wordup_corrupt_known'), '{bad json');
  assert.deepEqual(Array.from(c.broken), ['seen','known']);
});

test('storage adapter reports write and remove failures without swallowing them', () => {
  const st = makeStorage(new Map([['x','1']]), { set: key => key === 'x', remove: key => key === 'x' });
  const c = contextFor(st);
  assert.throws(() => c.storageSet('x','2'), /localStorage write failed/);
  assert.throws(() => c.storageRemove('x'), /localStorage remove failed/);
  assert.equal(vm.runInContext('storageUnavailable', c), true);
});

test('snapshot writes alternate between two slots and verifies the commit pointer', () => {
  const st = makeStorage(); const c = contextFor(st);
  c.commitV64Snapshot(baseData(['first']));
  const first = JSON.parse(st.map.get('wordup_v64_snapshot_commit'));
  c.commitV64Snapshot(baseData(['second']));
  const second = JSON.parse(st.map.get('wordup_v64_snapshot_commit'));
  assert.equal(first.slot, 'a');
  assert.equal(second.slot, 'b');
  assert.ok(st.map.has('wordup_v64_snapshot_a'));
  assert.ok(st.map.has('wordup_v64_snapshot_b'));
});


test('snapshot commit refuses to overwrite a slot when storage reads are unreliable', () => {
  const st = makeStorage(new Map(), { get: key => key === 'wordup_v64_snapshot_a' });
  const c = contextFor(st);
  assert.throws(() => c.commitV64Snapshot(baseData()), /Storage read failed/);
  assert.equal(st.map.has('wordup_v64_snapshot_a'), false);
  assert.equal(st.map.has('wordup_v64_snapshot_b'), false);
});

test('recovery restores snapshot and removes stale managed keys but preserves unrelated keys', () => {
  const st = makeStorage(); const c = contextFor(st);
  const snapshot = baseData(['recovered']); delete snapshot.dailyTests;
  c.commitV64Snapshot(snapshot);
  st.map.set('wordup_dailyTests', '{\"old\":9}');
  st.map.set('wordup_unrelated_app_key', 'keep');
  assert.equal(c.restoreV64Snapshot(), true);
  assert.deepEqual(JSON.parse(st.map.get('wordup_known')), ['recovered']);
  assert.equal(st.map.has('wordup_dailyTests'), false);
  assert.equal(st.map.get('wordup_unrelated_app_key'), 'keep');
});

test('damaged pointer falls back to the newest valid snapshot', () => {
  const st = makeStorage(); const c = contextFor(st);
  c.commitV64Snapshot(baseData(['older']));
  c.commitV64Snapshot(baseData(['newer']));
  st.map.set('wordup_v64_snapshot_commit', '{bad json');
  assert.equal(c.restoreV64Snapshot(), true);
  assert.deepEqual(JSON.parse(st.map.get('wordup_known')), ['newer']);
});

test('damaged newest slot falls back to the other valid slot', () => {
  const st = makeStorage(); const c = contextFor(st);
  c.commitV64Snapshot(baseData(['older']));
  c.commitV64Snapshot(baseData(['newer']));
  st.map.set('wordup_v64_snapshot_b', 'corrupted');
  assert.equal(c.restoreV64Snapshot(), true);
  assert.deepEqual(JSON.parse(st.map.get('wordup_known')), ['older']);
});

test('partial restore write attempts to roll back the pre-restore legacy state', () => {
  const initial = new Map([['wordup_known', '["before"]'], ['wordup_saved', '[]']]);
  const st = makeStorage(initial, { set: key => key === 'wordup_saved' });
  const c = contextFor(st);
  // Insert a valid snapshot directly so the first managed-key write succeeds and the next fails.
  const data = baseData(['after']);
  const raw = JSON.stringify({schema:1,savedAt:1,data,dataChecksum:c.storageChecksum(JSON.stringify(data))});
  st.map.set('wordup_v64_snapshot_a', raw);
  st.map.set('wordup_v64_snapshot_commit', JSON.stringify({slot:'a',checksum:c.storageChecksum(raw),savedAt:1}));
  assert.equal(c.restoreV64Snapshot(), false);
  assert.deepEqual(JSON.parse(st.map.get('wordup_known')), ['before']);
});


test('legacy stored values are checked by field type and nested structure', () => {
  const c = contextFor(makeStorage());
  assert.equal(c.validStoredValue('seen', 12, 0), true);
  assert.equal(c.validStoredValue('seen', 'twelve', 0), false);
  const goodSchedule = vm.runInContext('JSON.parse(\'{\"hello\":{\"due\":100,\"interval\":5,\"reps\":1}}\')', c);
  const badSchedule = vm.runInContext('JSON.parse(\'{\"hello\":{\"due\":100,\"interval\":-5}}\')', c);
  const goodDaily = vm.runInContext('JSON.parse(\'{\"2026-12-31\":3}\')', c);
  const badDaily = vm.runInContext('JSON.parse(\'{\"not-a-date\":3}\')', c);
  assert.equal(c.validStoredValue('schedule', goodSchedule, {}), true);
  assert.equal(c.validStoredValue('schedule', badSchedule, {}), false);
  assert.equal(c.validStoredValue('dailyCards', goodDaily, {}), true);
  assert.equal(c.validStoredValue('dailyCards', badDaily, {}), false);
});

test('v63/v64-style backup with null placementResult remains importable', () => {
  const c = contextFor(makeStorage());
  const backup = {app:'wordup',version:1,data:baseData(['legacy'])};
  const parsed = c.parseBackup(JSON.stringify(backup));
  assert.deepEqual(JSON.parse(JSON.stringify(parsed.known)), ['legacy']);
  assert.equal(parsed.placementResult, null);
});

test('backup validation rejects malformed schedules, numeric types and unknown fields', () => {
  const c = contextFor(makeStorage());
  const badSchedule = baseData(); badSchedule.schedule.hello.interval = -1;
  assert.throws(() => c.validateBackupData(badSchedule));
  const badCount = baseData(); badCount.seen = 'many';
  assert.throws(() => c.validateBackupData(badCount));
  const unknown = baseData(); unknown.injected = true;
  assert.throws(() => c.validateBackupData(unknown));
});


test('import applies verified data and retains a pre-import recovery snapshot', () => {
  const st = makeStorage(new Map([['wordup_known','["old"]'],['wordup_schedule','{}'],['wordup_seen','4']]));
  const c = contextFor(st);
  const incoming = vm.runInContext(`JSON.parse(${JSON.stringify(JSON.stringify(baseData(['imported'])))})`, c);
  const result = c.applyImportedProgress(incoming);
  assert.equal(result.ok, true);
  assert.deepEqual(JSON.parse(st.map.get('wordup_known')), ['imported']);
  const ptr = JSON.parse(st.map.get('wordup_v64_snapshot_commit'));
  const snapshot = JSON.parse(st.map.get(ptr.slot === 'a' ? 'wordup_v64_snapshot_a' : 'wordup_v64_snapshot_b'));
  assert.deepEqual(JSON.parse(JSON.stringify(snapshot.data.known)), ['imported']);
  const otherSlot = ptr.slot === 'a' ? 'wordup_v64_snapshot_b' : 'wordup_v64_snapshot_a';
  const prior = JSON.parse(st.map.get(otherSlot));
  assert.deepEqual(JSON.parse(JSON.stringify(prior.data.known)), ['old']);
});

test('failed partial import rolls back original legacy values and keeps recovery snapshot', () => {
  const st = makeStorage(new Map([['wordup_known','["old"]'],['wordup_schedule','{}'],['wordup_seen','4']]), { set: key => key === 'wordup_saved' });
  const c = contextFor(st);
  const incoming = vm.runInContext(`JSON.parse(${JSON.stringify(JSON.stringify(baseData(['imported'])))})`, c);
  const result = c.applyImportedProgress(incoming);
  assert.equal(result.ok, false);
  assert.equal(result.rollbackOK, true);
  assert.deepEqual(JSON.parse(st.map.get('wordup_known')), ['old']);
  assert.equal(st.map.get('wordup_seen'), '4');
});

test('legacy backup may omit fields introduced in later v64 updates', () => {
  const c = contextFor(makeStorage());
  const legacy = {app:'wordup',version:1,data:{known:['word'],schedule:{},daily:{},streak:{last:'',count:0}}};
  assert.deepEqual(JSON.parse(JSON.stringify(c.parseBackup(JSON.stringify(legacy)).known)), ['word']);
});
