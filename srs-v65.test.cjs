const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
function extractFunction(name) {
  const marker = `function ${name}(`;
  const start = html.indexOf(marker);
  assert.notEqual(start, -1, `Missing ${name} in index.html`);
  const open = html.indexOf('{', start);
  let depth = 0, quote = null, escaped = false, lineComment = false, blockComment = false;
  for (let i = open; i < html.length; i++) {
    const c = html[i], n = html[i + 1];
    if (lineComment) { if (c === '\n') lineComment = false; continue; }
    if (blockComment) { if (c === '*' && n === '/') { blockComment = false; i++; } continue; }
    if (quote) { if (escaped) escaped = false; else if (c === '\\') escaped = true; else if (c === quote) quote = null; continue; }
    if (c === '/' && n === '/') { lineComment = true; i++; continue; }
    if (c === '/' && n === '*') { blockComment = true; i++; continue; }
    if (c === '"' || c === "'" || c === '`') { quote = c; continue; }
    if (c === '{') depth++;
    if (c === '}' && --depth === 0) return html.slice(start, i + 1);
  }
  throw new Error(`Unclosed function ${name}`);
}
const srsSource = [extractFunction('nextReview'), extractFunction('recordTestSrsResult')].join('\n');
function createSrs() {
  const context = { schedule: {}, history: {}, Date, Number, Math, Array, Object, Error };
  vm.createContext(context);
  vm.runInContext(srsSource, context);
  return context;
}

const DAY = 24 * 60;

test('all three card ratings use distinct first intervals', () => {
  const c = createSrs(), now = 1_000_000;
  const again = c.nextReview(null, 'again', now, []);
  const hard = c.nextReview(null, 'hard', now, []);
  const easy = c.nextReview(null, 'know', now, []);
  assert.equal(again.interval, 10);
  assert.equal(hard.interval, DAY);
  assert.equal(easy.interval, 3 * DAY);
});

test('Hard rating gradually advances instead of staying stuck at the same interval', () => {
  const c = createSrs(), now = 1_000_000;
  const first = c.nextReview(null, 'hard', now, []);
  const second = c.nextReview(first, 'hard', first.due, []);
  assert.equal(first.interval, DAY);
  assert.equal(second.interval, Math.round(DAY * 1.2));
});

test('early successful rating does not move the scheduled due date', () => {
  const c = createSrs(), now = 1_000_000;
  const old = { due: now + 50_000, interval: 3 * DAY, reps: 2, ease: 2.1, lapses: 0 };
  const result = c.nextReview(old, 'know', now, []);
  assert.equal(result.due, old.due);
  assert.equal(result.interval, old.interval);
});

test('a long sequence of failures keeps intervals short and ease bounded', () => {
  const c = createSrs(); let item = null, now = 1_000_000;
  for (let i = 0; i < 12; i++) item = c.nextReview(item, 'again', now + i * 600_000, []);
  assert.equal(item.interval, 10);
  assert.equal(item.reps, 0);
  assert.equal(item.lapses, 12);
  assert.equal(item.ease, 1.3);
  const recovery = c.nextReview(item, 'know', item.due, []);
  assert.equal(recovery.interval, DAY);
});

test('each word retains its own difficulty coefficient', () => {
  const c = createSrs(), now = 1_000_000;
  const easy = c.nextReview({ due: now - 1, interval: DAY, reps: 2, ease: 2.5, lapses: 0 }, 'know', now, []);
  const difficult = c.nextReview({ due: now - 1, interval: DAY, reps: 2, ease: 1.3, lapses: 2 }, 'know', now, []);
  assert.ok(easy.interval > difficult.interval);
  assert.equal(difficult.ease, 1.35);
});

test('recognition success grows interval more slowly than active reproduction', () => {
  const c = createSrs(), now = 1_000_000;
  const old = { due: now - 1, interval: 3 * DAY, reps: 2, ease: 2, lapses: 0 };
  const recognition = c.nextReview(old, 'test-recognition', now, []);
  const reproduction = c.nextReview(old, 'test-recall', now, []);
  assert.equal(recognition.interval, Math.round(3 * DAY * 1.1));
  assert.equal(reproduction.interval, Math.round(3 * DAY * 1.35));
  assert.ok(reproduction.interval > recognition.interval);
});

test('test result only advances an already-due scheduled word', () => {
  const c = createSrs(), now = 1_000_000;
  c.schedule.due = { due: now - 1, interval: DAY, reps: 2, ease: 2, lapses: 0 };
  c.schedule.early = { due: now + 60_000, interval: DAY, reps: 2, ease: 2, lapses: 0 };
  assert.equal(c.recordTestSrsResult('due', true, 'en-ru', now), 'test-recognition');
  assert.equal(c.recordTestSrsResult('early', true, 'type-en', now), null);
  assert.equal(c.schedule.early.due, now + 60_000);
  assert.equal(c.recordTestSrsResult('due', false, 'type-en', now), 'test-wrong');
  assert.equal(c.schedule.due.interval, 20);
});

test('unknown rating is rejected rather than silently treated as success', () => {
  const c = createSrs();
  assert.throws(() => c.nextReview(null, 'unexpected', 1_000, []), /Unknown SRS rating/);
});

// Queue helpers are extracted from the actual application source, not copied into the test.
const queueSource = [extractFunction('dueWords'), extractFunction('allDue')].join('\n');
test('due queue is sorted and deduplicated by headword', () => {
  const now = 1_000_000;
  const context = {
    Date: class extends Date { static now() { return now; } },
    LEVELS: ['A1', 'A2'],
    WORDS: [{ word: 'same', level: 'A1' }, { word: 'same', level: 'A2' }, { word: 'later', level: 'A1' }],
    schedule: { same: { due: now - 10 }, later: { due: now - 5 } },
    known: [], probe: {}, currentWords: null
  };
  context.currentWords = level => context.WORDS.filter(w => w.level === level);
  vm.createContext(context);
  vm.runInContext(queueSource, context);
  const result = context.allDue();
  assert.deepEqual(Array.from(result, x => x.word), ['same', 'later']);
});
