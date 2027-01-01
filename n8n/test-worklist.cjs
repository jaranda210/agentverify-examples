const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');

const raw = fs.readFileSync(path.join(__dirname, 'AgentVerify-n8n-tutorial-final.json'));
const fingerprint = crypto.createHash('sha256').update(raw).digest('hex');
assert.equal(fingerprint, 'a5742c7db7152869be94fb929fc54941f54583fe8b7815e44aeec66b1338c09c',
  'The test executes only the original reviewed workflow. Review changes before updating this checksum.');
const w = JSON.parse(raw);
const main = w.nodes.filter(n => n.type !== 'n8n-nodes-base.stickyNote');
assert.equal(w.active, false);
assert.equal(main.length, 4);
assert.deepEqual(main.map(n => n.type), ['n8n-nodes-base.manualTrigger', ...Array(3).fill('n8n-nodes-base.code')]);
assert(w.nodes.every(n => !n.credentials));
for (const n of main.slice(1)) assert.equal(n.parameters.language, 'javaScript');
for (let i = 0; i < main.length - 1; i++) {
  assert.deepEqual(w.connections[main[i].name].main, [[{node: main[i+1].name, type: 'main', index: 0}]]);
}
assert.equal(Object.keys(w.connections).length, 3);
assert.equal(Object.keys(w.pinData || {}).length, 0);

function run(name, items = [], transform = s => s) {
  const node = main.find(n => n.name === name);
  return new Function('$input', transform(node.parameters.jsCode))({all: () => items});
}
function execute(mode = 'demo', responses = []) {
  const batch = run('Load V4 response batch', [], code => code
    .replace("const inputMode = 'demo';", `const inputMode = '${mode}';`)
    .replace('const pastedResponses = [];', `const pastedResponses = ${JSON.stringify(responses)};`));
  return run('Build prioritized review worklist', run('Route to human review', batch))[0].json;
}
function validate(result, counts, order) {
  assert.deepEqual(result.queue_counts, counts);
  assert.deepEqual(result.review_worklist.map(x => x.source_index), order);
  assert.equal(result.total_records, order.length);
  assert.equal(result.human_review_required, true);
  assert.equal(result.decision, 'NOT_MADE');
  assert(result.review_worklist.every(r => r.human_review_required === true &&
    r.review_status === 'PENDING_HUMAN_REVIEW' && r.next_steps.length >= 3));
}
validate(execute(), {REVIEW_INCOMPLETE:1,REVIEW_EVIDENCE:2,REVIEW_STANDARD:1}, [4,2,3,1]);
const favorable = {api_version:'4',job:{id:'synthetic-job',state:'complete',error_code:null,
  result:{status:'PROCEED',evidence:[{source:'synthetic'}],conflicts:[]}}};
const malformed = JSON.parse(JSON.stringify(favorable)); malformed.job.result.evidence = [null];
const missing = JSON.parse(JSON.stringify(favorable)); delete missing.job.result.conflicts;
const failed = JSON.parse(JSON.stringify(favorable)); failed.job.error_code = 'SYNTHETIC';
validate(execute('pasted',[null,favorable,malformed]), {REVIEW_INCOMPLETE:1,REVIEW_EVIDENCE:1,REVIEW_STANDARD:1}, [1,3,2]);
validate(execute('pasted',[null,{},favorable,missing,malformed,failed]), {REVIEW_INCOMPLETE:3,REVIEW_EVIDENCE:2,REVIEW_STANDARD:1}, [1,2,6,4,5,3]);
assert.throws(() => execute('pasted', []), /1 to 100/);
assert.throws(() => execute('pasted', Array(101).fill(null)), /1 to 100/);
assert.throws(() => execute('invalid', []), /Choose demo or pasted/);
console.log('PASS: reviewed template checksum, four connected nodes, synthetic demo, pasted input, review priority, malformed evidence, batch guard, all human review.');
