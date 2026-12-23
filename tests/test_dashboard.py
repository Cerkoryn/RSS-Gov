"""Exercise the live ranking controls and explanatory text with a small DOM stand-in."""

import json
import shutil
import subprocess

import pytest

from rss_gov import website


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_warning_capture_seed_counts_and_fee_break_even_follow_live_controls():
    script = r"""
const fs = require('fs'), vm = require('vm'), assert = require('assert');
class Element {
  constructor(tag = 'div') {
    this.tag = tag; this.children = []; this.events = {}; this.dataset = {};
    this.style = { setProperty() {} }; this.clientWidth = 800; this._text = '';
  }
  set textContent(v) { this._text = String(v); this.children = []; }
  get textContent() { return this._text + this.children.map(c => c.textContent).join(' '); }
  appendChild(c) { this.children.push(c); return c; }
  replaceChildren() { this.textContent = ''; }
  setAttribute(k, v) { this[k] = v; }
  addEventListener(k, f) { this.events[k] = f; }
}
const nodes = new Map();
const document = {
  querySelector(q) { if (!nodes.has(q)) nodes.set(q, new Element()); return nodes.get(q); },
  querySelectorAll() { return []; }, createElement: t => new Element(t),
  createElementNS: (_, t) => new Element(t),
  createTextNode: t => { const e = new Element(); e.textContent = t; return e; },
};
const cov = Array(15).fill(0);
const m = [[0.77,0,0,0,100],[2,0,0,0,100],[3,0,0,0,100]]; // proposers pay all of it
const names = ['participation','tau67','backing','annual_cost_ada','split_gain'];
const s = { name: 'test', rule: 'test', kind: 'idea', idea: 'Test', scheme: {}, fee: 10,
  budget: 0, facts: { top10_award_share: 0.56, paid_dreps: 2, max_award: 4,
    self_move_extra:0.44238, self_move_rank:37, self_move_base_share:0.206328,
    self_move_split_share:0.648709, self_shed_extra:0.442406, operator_extra:0.10461,
    newcomer_capture: 0.8, newcomer_extra: 0.54, incumbent_extra: 0, power_kept: 1 },
  results: {}, few: {10: {central: m[1]}}, inputs: [], refs: [], marks: {}, forgone: 2 };
for (const [i, sc] of ['low','central','high'].entries()) s.results[sc] = { d: [...m[i].slice(0, 4), 0.54],
  c: [0,0,0,0,0], payout: 100, payoutCi: 24.6, fees: [100, 24.6] };
s.results.central_whale = { take: 0.6, d: s.results.central.d };
s.results.central_whale_split = { take: 0.71, d: s.results.central.d };
s.few[20] = {central: m[1]};
const RSS = { designs: [s], axes: names.map(name => ({name, short: name, family: name,
  exact: name === 'split_gain', factor: 1, threshold: 0.01,
  digits: 1, unit: '', better: 'higher'})),
  ranking: { gains: names.slice(0,3), value: [100,1,1], sybil_loss: 1,
    shake: 0.5, rule: {score: 1, floor: 0, share: 0.5}, floor: {cost_share: 0.5},
    score_scenario: 'central', forgone_action_ada: 50,
    designs: {test: {m, c:[cov,cov,cov], s:0.54, f:100,
      outreach:{m:[m[1],m[2],[1,0,0,0,0]],c:[cov,cov,[0.01,...cov.slice(1)]],n:10}}} },
  baseline: {participation: 0.2, tau67: 20, backing: 0.01},
  form: {defaults: {}, fields: []},
  meta: {epochs_per_year:73, epochs:73, short_epochs:36, check_seeds:10, fee_halving:10,
    outsider:100, scenarios:['low','central','high'], scenario_seeds:{low:40,central:100,high:40},
    channels: [], budgets:[100], fees:[10], L:[1], lock_score:0.25, lock_cases:[0,1], stress:[
      {name:'central_whale',base:'central',whale:true,seeds:10},
      {name:'central_whale_split',base:'central',whale:true,seeds:20}]},
};
const ctx = vm.createContext({document, window:{RSS}, addEventListener() {},
  Checks:{sentence(){return 'Rule';},notes(){return [];}}, console, assert});
for (const name of ['common.js','ranking.js','frontier.js','dashboard.js']) {
  let src = fs.readFileSync(WEB + '/' + name,'utf8');
  if (name === 'common.js') src = src.split('\nsetupTheme();')[0];
  if (name === 'dashboard.js') src = src.split('\nhero();')[0];
  vm.runInContext(src, ctx);
}
vm.runInContext(`
// Changing the selected response must keep the same scale, including intervals
// extending beyond the means at either end.
DES[0].results.low.c[0] = 3;
DES[0].results.high.c[0] = 5;
const domains = D.meta.scenarios.map(sc => {
  state.scenario = sc;
  return domainFor(AX.participation, DES);
});
assert(domains[0].lo <= 0.77 - 3 && domains[0].hi >= 3 + 5);
assert.deepEqual(domains[0], domains[1]);
assert.deepEqual(domains[1], domains[2]);
state.scenario = 'central';
DES[0].results.low.c[0] = DES[0].results.high.c[0] = 0;
// Trim by measured width, even for strings with no spaces.
const label = {textContent: '設計案と報酬', getComputedTextLength() {return this.textContent.length * 12;}};
fitLabel(label, 48);
assert.equal(label.textContent, '設計案…');
assert.equal(window.pollDesignLabel(DES[0]), 'Test · 10 ADA fee per action');
// The earlier frontier includes unpaid and earlier submissions. An exact tie
// should not count as progress, even if a different design achieves it.
const older = {name:'old', submitted:'2026-12-10T00:00:00Z'};
const newer = {name:'new', submitted:'2026-12-11T00:00:00Z'};
D.proposals = [newer, older];
plot.before = newer.submitted;
const submissions = [{x:2,y:2,proposal:older}, {x:2,y:2,proposal:newer},
  {x:3,y:3,proposal:newer}];
const comparison = frontierData(submissions, D.meta.scenarios, 'central',
  {name:'x', better:'lower'}, {name:'y', better:'higher'}, (d, key) => d[key],
  plot.before, false);
progress(comparison);
assert.deepEqual(comparison.prior.map(p => p.x), [0,2]);
assert($('#progress').textContent.includes('1 new frontier point'));
// Use paired means, even when the short display series was rounded.
NET.designs.test.m[1][3] = 100;
DES[0].results.central.d[3] = 99.9;
assert.equal(val(DES[0], 'annual_cost_ada'), 100);
NET.designs.test.m[1][3] = DES[0].results.central.d[3] = 0;
assert.equal(val(DES[0], 'annual_cost_ada'), 0);
assert.equal(responseMean(DES[0], 'annual_cost_ada', 'central'), 0);
assert.equal(annualCost(DES[0], 'central'), '0 ADA');
// 200 of gains, less what splitting could take of the pay and the 2 actions put off
assert.equal(netIn(DES[0], 'central'), 200 - 54 - 2 * 50);
assert.equal(ranked().by.test.score, 46);
assert.equal(netParts(ranked().by.test).cost, 154);
assert.equal(val(DES[0], 'participation', 'low'), 0.77);
state.tab = 'glossary'; state.view = 'rank'; rankSide(); state.selected = 'test'; renderAll();
assert.equal(ranked().by.test.floorState, 'below');
window.Approvals = {
  render(host) { host.textContent = 'POLL ACTION'; },
  amount() { return 12500000n; }, format(_s, _r, short) { return short ? '12.5 ₳' : '12.50 ₳'; }, count() { return 2; },
  status() {return {asOf: 1000, offline: true};},
};
state.scenario = 'high'; detail();
const drawer = $('#detail').textContent;
const action = drawer.indexOf('POLL ACTION');
for (const label of ['Medium response', 'Strong response', 'Large loss with a weak response', 'Extra share redirected']) {
  assert(drawer.includes(label) && drawer.indexOf(label) < action);
}
state.scenario = 'central'; detail();
const table = document.createElement('div');
showPoll(false); measureTable(table, DES);
assert(!table.textContent.includes('12.5 ₳'));
showPoll(true); measureTable(table, DES); pollTime();
assert(table.textContent.includes('12.5 ₳') && table.textContent.includes('2 keys'));
assert($('#poll-time').textContent.includes('Refresh failed'));
state.cmp.sort = 'holder'; showPoll(false);
assert.equal(state.cmp.sort, 'net');
assert.equal(ranked().by.test.rank, 1);
assert($('#rank-list').textContent.includes('Newcomer stress: 71%'));
assert($('#rank-list').textContent.includes('DRep top ten: 56%'));
assert($('#rank-list').textContent.includes('Group split gain: 54.0 pp'));
assert(weakSummary().includes('1 with large losses'));
assert($('#detail').textContent.includes('40 weak, 100 medium, 40 strong'));
assert($('#detail').textContent.includes('2.0 expected actions a year'));
assert(!$('#rank-list').textContent.includes('lock') && !$('#detail').textContent.includes('lock'));
assert($('#detail').textContent.includes('The score counts 50 ADA lost for each'));
assert($('#detail').textContent.includes('a loss of 73 ADA for each would bring net benefit to zero'));
assert($('#detail').textContent.includes('100 ± 25 ADA'));
assert($('#detail').textContent.includes('44.2 pp'));
assert($('#detail').textContent.includes('20.6% → 64.9%'));
assert.equal(ranked().outreach.test.by[2],100);
assert.equal(ranked().outreach.test.half[2],19.6);
const sliders = $('#rank-side').children.filter(c => c.className === 'rank-slider');
const gain = sliders[0].children.find(c => c.tag === 'input');
gain.value = 1; gain.events.input();
assert.equal(ranked().outreach.test.by[2],200);
assert.equal(ranked().outreach.test.half[2],39.2);
assert.equal(ranked().by.test.floorState, 'overlap');
assert($('#detail').textContent.includes('Uncertain if responses are weak'));
assert(weakSummary().includes('1 uncertain'));
assert($('#detail').textContent.includes('a loss of 173 ADA for each'));
gain.value = 2; gain.events.input();
assert.equal(ranked().by.test.floorState, 'above');
assert.equal(sliders.length, 4);
assert($('#detail').textContent.includes('0 ADA/yr from the Treasury'));
assert($('#detail').textContent.includes('100 ± 25 ADA/yr paid by proposers'));
assert($('#detail').textContent.includes('higher fees deter more proposals'));
assert($('#detail').textContent.includes('Lower fees allow more proposals'));
assert($('#detail').textContent.includes('Passes weak-response check'));
assert(weakSummary().includes('1 pass'));
// A design that locks pay is scored where 25% of it leaks. Its details, and no list, show the
// cases where the lock holds or fails.
NET.designs.test.lock = {m: [[3,0,0,0,100],[-1,0,0,0,100]], c: NET.designs.test.c.slice(0, 2)};
allCache.key = null; state.view = 'rank'; renderAll(); detail();
const lock = ranked().by.test.lock;
assert.deepEqual(lock.by, [4 * 300 - 154, -4 * 100 - 154]);
$('#outreach-find').value = ''; $('#outreach-set').value = 'all';
outreachTable();
for (const list of ['#rank-list', '#outreach-table']) assert(!$(list).textContent.includes('lock'));
assert($('#detail').textContent.includes('Assumes 25% of locked pay still attracts delegators'));
assert($('#detail').textContent.includes('If the lock holds · ' + signed(lock.by[0])
  + '. If the lock fails · ' + signed(lock.by[1])));
// Choosing a kind of funding leaves one list, with how often each design comes first and how far
// it falls short counted among the designs listed. Ranks stay those among all designs.
const paid = {...DES[0], name: 'paid', rule: 'paid', idea: 'Paid', fee: 0, budget: 100, fork: false, forgone: 0};
DES[0].fork = true; DES.push(paid); BY.paid = paid;
NET.designs.paid = {m: NET.designs.test.m.map(r => [0.6 * r[0], 0, 0, 100, 100]), c: NET.designs.test.c, s: 0};
allCache.key = null; state.rank.pos[0] = 0;
const listed = (funding) => { state.funding = funding; return rankRows().filter(r => r.name); };
assert.deepEqual(listed('all').map(r => r.name), ['test', 'paid']);
assert.deepEqual(listed('fork').map(r => r.name), ['test']);
const [only] = listed('treasury');
assert.deepEqual([only.name, only.score, ranked().by.paid.rank], ['paid', 20, 2]);
assert(only.first > ranked().by.paid.first && only.behind < ranked().by.paid.behind);
rankList(rankRows());
assert($('#rank-list').textContent.includes('Paid') && !$('#rank-list').textContent.includes('Test'));
state.funding = 'all';
`, ctx);
"""
    script = f"const WEB = {json.dumps(str(website.WEB))};\n" + script
    result = subprocess.run(["node", "-e", script], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
