"""Proposal handoff validation and copy fallbacks, without a network request."""

import json
import shutil
import subprocess

import pytest

from rss_gov import website


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
@pytest.mark.parametrize("japanese", [False, True])
def test_proposal_handoff_checks_duplicates_and_preserves_long_text(japanese):
    script = r"""
const fs = require('fs'), vm = require('vm'), assert = require('node:assert/strict');
const nodes = new Map();
let focused;
class Element {
  constructor() { this.value = ''; this.children = []; this.events = {}; }
  appendChild(c) { this.children.push(c); return c; }
  addEventListener(k, f) { this.events[k] = f; }
  focus() { focused = this; }
  select() { this.selected = true; }
  closest() { return $('#issue-fallback'); }
}
const $ = q => { if (!nodes.has(q)) nodes.set(q, new Element()); return nodes.get(q); };
function h(tag, props, host, text) {
  const e = Object.assign(new Element(), props, {tag, textContent: text});
  if (e.id) nodes.set('#' + e.id, e);
  host.appendChild(e); return e;
}
const defaults = {alpha:1, basis:'power', power_share:0, pledge_leverage:0, equal_share:0,
  pledge_pot_rate:0, base_per_vote_ada:0, base_n_pay:0, base_max_share:1, rationale_bonus:0,
  fee_ada:false, fee_tops_up:false};
const fields = Object.keys(defaults).map(name => ({name, min:0, max:100,
  kind:name === 'basis' ? 'choice' : name.startsWith('fee') ? 'bool' : 'share'}));
const ctx = vm.createContext({
  D: {form:{defaults,fields},
      meta:{repository:'https://github.com/example/research', top_up_fee:10000},
      designs:[{rule:'existing',scheme:defaults}]},
  JA: JAPANESE ? {fields:{},fixedPayError:()=>null} : null,
  T: (en,ja) => JAPANESE ? ja : en,
  document:{querySelector:()=>null}, window:{}, $, h,
  Checks:require(WEB + '/checks.js'),
  setting:(_,v)=>v, URLSearchParams, navigator:{},
});
vm.runInContext(fs.readFileSync(WEB + '/propose.js','utf8').replace(/start\(\);\s*$/, ''),ctx);
const mixed = {...defaults, pledge_leverage:1, power_share:0.5};
assert.equal(ctx.invalid(mixed), null);
assert.equal(ctx.invalid({...defaults, equal_share:1}), null);
for (const equal_share of [0.5 - 5e-10, 0.5, 0.6])
  assert.match(ctx.invalid({...mixed, equal_share}), JAPANESE ? /100%未満/ : /less than 100%/);
for (const delegator_mode of ['flat','per_drep'])
  assert(ctx.invalid({...mixed, delegator_mode, delegator_share:1}));
assert.equal(ctx.invalid({...mixed, delegator_mode:'passthrough', delegator_share:1}), null);
vm.runInContext('values.power_share = 0.5',ctx);
assert.equal(ctx.payload().power_share,0);
vm.runInContext('values.pledge_leverage = 1',ctx);
assert(ctx.yaml(ctx.payload()).includes('power_share: 0.5'));
vm.runInContext('values.pledge_pot_rate = 0.08; values.base_per_vote_ada = 50; values.base_n_pay = 9',ctx);
assert.equal(ctx.payload().pledge_pot_rate,0.08);
assert.equal(ctx.payload().base_n_pay,9);
vm.runInContext('values.power_share = 0; values.rationale_bonus = 1',ctx);
assert.equal(ctx.payload().pledge_pot_rate,0); // no pot beside the pledge pot
assert.deepEqual([ctx.payload().base_per_vote_ada,ctx.payload().base_n_pay],[0,0]);
vm.runInContext('values.fee_tops_up = true',ctx);
assert.equal(ctx.payload().fee_tops_up,false);
$('#budget').value = '2000000';
const previewed = vm.runInContext('previewed',ctx);
const funded = p => { const s = previewed({...ctx.payload(), ...p}); return [s.budget_ada, s.fee_ada]; };
assert.deepEqual(funded({}),[2e6,0]);
assert.deepEqual(funded({fee_ada:true}),[0,2e6]);
assert.deepEqual(funded({fee_ada:true,fee_tops_up:true}),[2e6,1e4]);
vm.runInContext('Object.assign(values, D.form.defaults)',ctx);
vm.runInContext('actions()',ctx);
const submit = $('#submit-proposal');
assert(submit.href.startsWith('https://github.com/example/research/issues/new?'));
assert.equal(submit.target,'_blank');
function click() {
  let prevented = false;
  submit.events.click({preventDefault(){prevented=true}});
  return prevented;
}
// Blank names and duplicate rules block the handoff and focus the readable error.
assert(click()); assert.equal(focused, $('#status'));
$('#m-name').value = 'variant';
assert(click()); assert($('#status').textContent.includes('existing'));
vm.runInContext('values.alpha = 0.75',ctx);
$('#m-hypothesis').value = '参加率の改善と費用の比較';
submit.href = vm.runInContext('issueURL(payload())',ctx);
assert(!click());
const url = new URL(submit.href);
assert.equal(url.searchParams.get('hypothesis'),$('#m-hypothesis').value);
assert(url.searchParams.get('rule').includes('alpha: 0.75'));
assert.equal(url.searchParams.get('template'),'proposal.yml');
// Long Japanese text remains available through the short form's two fields.
$('#m-hypothesis').value = '改善'.repeat(1000);
$('#issue-hypothesis').value = $('#m-hypothesis').value;
$('#issue-rule').value = vm.runInContext('yaml(payload(), false)',ctx);
submit.href = vm.runInContext('issueURL(payload())',ctx);
assert(click()); assert.equal(focused,$('#issue-hypothesis'));
assert($('#issue-fallback').open); assert($('#issue-hypothesis').selected);
assert.equal($('#issue-hypothesis').value.length,2000);
const empty = $('#fallback-actions').children.find(e=>e.tag==='a');
assert.equal(new URL(empty.href).searchParams.get('template'),'proposal.yml');
// A blocked clipboard selects the requested field for a manual keyboard copy.
vm.runInContext('copyField($("#issue-rule"))',ctx).then(()=>{
  assert.equal(focused,$('#issue-rule')); assert($('#issue-rule').selected);
});
"""
    script = (
        f"const WEB = {json.dumps(str(website.WEB))}, JAPANESE = {json.dumps(japanese)};\n" + script
    )
    result = subprocess.run(["node", "-e", script], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
