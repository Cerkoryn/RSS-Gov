"""Signed diagnostic values and matched heatmap arithmetic in both page languages."""

import json
import shutil
import subprocess

import pytest

from rss_gov import website


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
@pytest.mark.parametrize("language", ["en", "ja"])
def test_signed_responses_and_heatmap_use_matched_values(language):
    script = r"""
const fs = require('fs'), vm = require('vm'), assert = require('assert');
class Element {
  constructor(tag = 'div') {
    this.tag = tag; this.children = []; this.events = {}; this.dataset = {};
    this.style = {}; this.clientWidth = 800; this._text = '';
  }
  set textContent(v) { this._text = String(v); this.children = []; }
  get textContent() { return this._text + this.children.map(c => c.textContent).join(' '); }
  appendChild(c) { this.children.push(c); return c; }
  setAttribute(k, v) { this[k] = v; }
  addEventListener(k, f) { this.events[k] = f; }
}
const nodes = new Map();
const document = {
  documentElement: {lang: LANG},
  querySelector(q) { if (!nodes.has(q)) nodes.set(q, new Element()); return nodes.get(q); },
  querySelectorAll() { return []; }, createElement: t => new Element(t),
  createElementNS: (_, t) => new Element(t),
  createTextNode: t => { const e = new Element(); e.textContent = t; return e; },
};
const axes = [
  {name:'participation', factor:100, threshold:1, digits:1, unit:' pts'},
  {name:'tau67', factor:1, threshold:1, digits:1, unit:''},
  {name:'backing', factor:100, threshold:0.2, digits:2, unit:' pts'},
  {name:'annual_cost_ada', factor:1e-6, threshold:0.5, digits:3, unit:'M'},
].map(a => ({...a, short:a.name, better:a.name === 'annual_cost_ada' ? 'lower' : 'higher'}));
const channels = ['voting_only','yield_only','reinvest_only','pledge_only'].map(name => ({name,label:name}));
function design(name, matched, main) {
  const values = [.0298, 0, -.0368, 0];
  return {name, rule:name, kind:'idea', idea:name, fee:0, budget:1e6, scheme:{},
    few:{10:{central:[matched,0,0,1e5]}},
    results: Object.fromEntries([
      ['central', {d:[main,0,-.001,1e5], c:[.00001,.00001,.00001,0]}],
      ['low', {d:[.005,.4,-.001,1e5], c:[.00001,.00001,.00001,0]}],
      ...channels.map((c,i) => [c.name, {d:[values[i],0,0,1e5]}]),
    ]),
  };
}
const a = design('A', -.009, .03), b = design('B', .01, -.03);
const RSS = {designs:[a,b], axes, form:{defaults:{}},
  baseline:{participation:.2,tau67:20,backing:.0079},
  meta:{epochs:73, epochs_per_year:73, scenarios:['low','central','high'], check_seeds:10,
    scenario_seeds:{central:100},channels,lock_cases:[]},
  ranking:{value:[1e8,1.25e6,4.5e8], gains:axes.slice(0,3).map(a=>a.name),
    sybil_loss:0, designs:Object.fromEntries([a,b].map(s=>[s.name,{
      m:[s.results.low.d,s.results.central.d,s.results.central.d],t:1,s:0}]))},
};
const ctx = vm.createContext({document,window:{RSS},assert,console,addEventListener(){}});
for (const name of ['ja.js','common.js','ranking.js','dashboard.js']) {
  let source = fs.readFileSync(WEB + '/' + name,'utf8');
  if (name === 'common.js') source = source.split('\nsetupTheme();')[0];
  if (name === 'dashboard.js') source = source.split('\nhero();')[0];
  vm.runInContext(source,ctx);
}
vm.runInContext(`
const s = DES[0], r = restsOn(s);
assert(Math.abs(r.parts[0].worth - 2.98e6) < 1e-7);
assert(Math.abs(r.parts[2].worth + 3.68e6) < 1e-7);
assert(Math.abs(r.all + .9e6) < 1e-7);
assert(r.say.includes('+2.98M') && r.say.includes('−3.68M') && r.say.includes('−0.90M'));
assert(!r.say.includes('%'));
assert(Math.abs(netIn(s,'central') + 1e6) < 1e-7);
// Live weights must update every signed amount, including the combined amount.
state.rank.pos[0] = 1;
assert(Math.abs(restsOn(s).all + 1.8e6) < 1e-7);
state.rank.pos[0] = 0;
s.fee = 100;
NET.designs.A.t = 0;
NET.designs.A.s = 0.2;
s.results.central.payout = 1e5;
s.results.central.payoutCi = 1234;
s.results.central.c[3] = 0;
const feeNote = effect(s, 'annual_cost_ada');
assert(feeNote.includes('0 ADA') && feeNote.includes('100,000 ± 1,234 ADA'));
assert(feeNote.includes(JA ? '提案者負担' : 'paid by proposers'));
assert(feeNote.includes(JA ? 'トレジャリー支出' : 'Treasury'));
NET.designs.A.t = 1;
NET.designs.A.s = 0;
assert(restsOn(s).caveat.includes(JA ? '提案抑止' : 'deterrence'));
assert(restsOn(s).caveat.includes(JA ? '比較はない' : 'unavailable'));
s.fee = 0;
// A narrow interval excluding zero does not justify calling a small estimate uncertain.
for (const axis of ['participation','tau67','backing']) {
  const explanation = effect(s,axis,'low');
  assert(explanation.includes(JA ? '閾値' : 'threshold'));
  assert(explanation.includes(fmt(axis,val(s,axis,'low'))));
  assert(!/No clear|About the same|明確な変化なし|ほぼ変化なし/.test(explanation));
}
assert(effect(s,'backing').includes('0.79% → 0.69%'));
// Combined matched means have the opposite order to the 100-run means.
state.heatv.sort = 'central'; heat();
const body = $('#heat').children[0].children[1], rows = body.children;
assert(rows[0].children[0].textContent.startsWith('B'));
assert(rows[1].children[0].textContent.startsWith('A'));
assert.equal(rows[0].children.at(-1).textContent, fmt('participation',.01));
assert.equal(rows[1].children.at(-1).textContent, fmt('participation',-.009));
assert.equal(rows[1].children.at(-1).style.background,'var(--div-mid)');
// The colour scale also uses matched means, not the larger full-ranking means.
const scaleMax = .0368;
assert(rows[0].children.at(-1).style.background.includes(Math.round(10+35*.01/scaleMax)+'%'));
for (const row of rows) for (const cell of row.children.slice(1)) {
  assert.equal(cell.style.color,'var(--ink)');
}
assert($('#heat-count').textContent.includes(JA ? '同一シード10回' : '10 matched runs'));
`,ctx);
"""
    prefix = f"const WEB = {json.dumps(str(website.WEB))}, LANG = {json.dumps(language)};\n"
    result = subprocess.run(["node", "-e", prefix + script], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
