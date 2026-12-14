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
const defaults = {alpha:1};
const ctx = vm.createContext({
  D: {form:{defaults,fields:[{name:'alpha',kind:'share',min:0,max:1}]},
      meta:{repository:'https://github.com/example/research'},
      designs:[{rule:'existing',scheme:defaults}]},
  JA: JAPANESE ? {fields:{},fixedPayError:()=>null} : null,
  T: (en,ja) => JAPANESE ? ja : en,
  document:{querySelector:()=>null}, window:{}, $, h,
  Checks:{normalized:p=>p, fixedPayError:()=>null, powerPot:()=>false},
  setting:(_,v)=>v, URLSearchParams, navigator:{},
});
vm.runInContext(fs.readFileSync(WEB + '/propose.js','utf8').replace(/start\(\);\s*$/, ''),ctx);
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
