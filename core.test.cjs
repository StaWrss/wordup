const test=require('node:test');
const assert=require('node:assert/strict');
const MERGED={"analyse":"analyze","apologise":"apologize","emphasise":"emphasize","scrutinise":"scrutinize","criticise":"criticize"};
function norm(t){return t.toLowerCase().replace(/ё/g,"е").replace(/[.!?«»"]/g,"").replace(/\s+/g," ").trim()}
function variants(t){return [t.replace(/\(.*?\)/g,""),t.replace(/[()]/g,"")].flatMap(x=>x.split(/[,;\/]/)).concat(t).map(norm).filter(Boolean)}
function englishVariants(t){const n=norm(t);return [n,...Object.entries(MERGED).filter(([from,to])=>norm(to)===n).map(([from])=>norm(from))]}
test('Russian normalization handles ё, punctuation and spaces',()=>assert.equal(norm('  Ёлка,   дом! '),'елка, дом'));
test('Translation variants split common alternatives',()=>assert.ok(variants('привет, здравствуй').includes('здравствуй')));
test('English spelling accepts known UK-US variant',()=>assert.ok(englishVariants('analyze').includes('analyse')));
