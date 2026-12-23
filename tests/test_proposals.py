from dataclasses import replace
import json
from pathlib import Path
import shutil
import subprocess

import pytest
import yaml

from rss_gov import designs, mechanisms, proposals

CONFIG = Path(__file__).parents[1] / "config.yaml"
VALID = dict(name="My Idea!", alpha=0.5, k_exclude=7, cap_ada=None, hypothesis="why", author="me")


def test_a_valid_proposal_becomes_a_rule():
    scheme, meta = proposals.parse(VALID)
    assert scheme.name == "my_idea"
    assert scheme.budget_ada == 0 and scheme.alpha == 0.5 and scheme.k_exclude == 7
    assert meta == {"hypothesis": "why", "author": "me"}


@pytest.mark.parametrize(
    "change, message",
    [
        (dict(fee_ada=25_000), "true or false"),
        (dict(budget_ada=1e6), "every budget"),
        (dict(alpha="0.5"), "number"),
        (dict(alpha=float("nan")), "between"),
        (dict(min_delegators=2.5), "whole"),
        (dict(hard_cap=1), "true or false"),
        (dict(delegator_mode="weird"), "one of"),
        (dict(surprise=1), "unknown fields"),
        (dict(pledge_leverage=True), "number"),
        (dict(pledge_leverage=0.5), "at least 1"),
        (dict(pledge_leverage=10_001), "between"),
        (dict(hard_cap=True, pledge_leverage=0.0), "pledge_leverage"),
        (dict(author="x" * 81), "longer than"),
    ],
)
def test_bad_values_are_refused_with_a_reason(change, message):
    with pytest.raises(ValueError, match=message):
        proposals.parse({**VALID, **change})


def test_names_are_safe_and_never_collide_with_existing_designs():
    assert proposals.slug("../../etc/passwd") == "etc_passwd"
    assert proposals.slug("42 ideas") == "p_42_ideas"
    assert proposals.slug("") == "proposal"
    scheme, _ = proposals.parse(VALID, taken={"my_idea", "my_idea_2"})
    assert scheme.name == "my_idea_3"


def test_control_characters_are_dropped_from_text():
    _, meta = proposals.parse({**VALID, "hypothesis": "line one\nline\x07 two\x00"})
    assert meta["hypothesis"] == "line one\nline two"


def test_a_stored_submission_is_read_back_as_the_same_rule(tmp_path):
    scheme, meta = proposals.parse(VALID)
    path = proposals.submit(tmp_path, scheme, meta, "web")
    rows = yaml.safe_load(path.read_text())
    row, kept = proposals.split(rows[0])
    assert row == scheme.to_dict()
    assert kept["hypothesis"] == "why" and kept["source"] == "web"
    (listed,) = proposals.listing(tmp_path)
    assert listed["name"] == "my_idea" and listed["author"] == "me"


ISSUE = """### Hypothesis

Paying the middle ranks should spread power.

### Rule

```yaml
- name: "middle ranks"
  author: ""
  alpha: 0.5
  k_exclude: 20
```
"""


def test_a_github_issue_body_becomes_a_submission():
    row = proposals.from_text(ISSUE)
    assert row["hypothesis"] == "Paying the middle ranks should spread power."
    scheme, meta = proposals.parse(row)
    assert scheme.name == "middle_ranks" and scheme.k_exclude == 20
    assert proposals.from_text("alpha: 0.25\n")["alpha"] == 0.25
    empty = ISSUE.replace("Paying the middle ranks should spread power.", "_No response_")
    assert "hypothesis" not in proposals.from_text(empty)
    for text in ("just words", "```yaml\n- a\n- b\n```"):
        with pytest.raises(ValueError, match="one proposal"):
            proposals.from_text(text)


@pytest.mark.skipif(not shutil.which("jq") or not shutil.which("bash"), reason="needs bash and jq")
def test_opened_issue_must_look_like_a_proposal_and_still_hits_the_limit(tmp_path):
    workflow = yaml.safe_load((CONFIG.parent / ".github/workflows/proposal.yml").read_text())
    steps = workflow["jobs"]["simulate"]["steps"]
    check = next(s["run"] for s in steps if s.get("id") == "limit")
    mock = """
        ISSUE=38 ACTION=opened AUTOMATIC=true ASSOC=NONE PER_AUTHOR=20 PER_DAY=100
        RUNNER_TEMP=$PWD GITHUB_OUTPUT=/dev/stdout
        gh() {
            case "$1 $2" in
                "issue view") cat fixture.json ;;
                "issue list") echo 21 ;;
                *) echo "$@" ;;
            esac
        }
    """

    def opened(title, body):
        issue = dict(title=title, body=body, state="OPEN", labels=[], author=dict(login="tester"))
        (tmp_path / "fixture.json").write_text(json.dumps(issue))
        return subprocess.check_output(
            ["bash", "-eo", "pipefail", "-c", mock + check], cwd=tmp_path, text=True
        )

    assert not opened("Method review: test", ISSUE)
    assert not opened("Proposal: test", ISSUE.replace("### Rule", "### Example"))
    assert not opened("Proposal: test", ISSUE.replace("```yaml", "```json"))
    for title, body in [
        ("Proposal: test", ISSUE),
        ("  SCHEME proposal: test", ISSUE.replace("yaml", "yml")),
    ]:
        out = opened(title, body)
        assert "issue edit 38 --add-label proposal" in out
        assert "workflow run pages.yml --ref main" in out
        assert "issue comment 38" in out and "run=false" in out


def test_accept_refuses_a_rule_that_is_already_listed(tmp_path):
    config = {**yaml.safe_load(CONFIG.read_text()), "results": str(tmp_path)}
    with pytest.raises(ValueError, match="already listed as proportional"):
        proposals.accept(config, dict(name="copy", alpha=1.0))
    with pytest.raises(ValueError, match="every budget"):
        proposals.accept(config, {**VALID, "budget_ada": 5_000_000})
    fee, _ = proposals.accept(config, {**VALID, "name": "fee", "fee_ada": True})
    assert fee.paid and fee.budget_ada == 0 and fee.fee_ada
    proposals.submit(tmp_path, fee, {}, "issue #0")  # runs at every fee, like the fee ideas
    listed = [d.scheme.fee_ada for d in designs.every(config, tmp_path) if d.rule == "fee"]
    assert listed == list(map(float, config["designs"]["fees_ada"]))
    with pytest.raises(ValueError, match="already listed as pledge_soft_cap"):
        proposals.accept(config, dict(name="copy", alpha=1.0, pledge_leverage=1))
    with pytest.raises(ValueError, match="already listed as by_pledge_L2"):
        rule = dict(name="copy", alpha=1.0, pledge_leverage=2, activity_gate=0.7)
        proposals.accept(config, rule)
    own, _ = proposals.accept(config, dict(name="own", alpha=1.0, pledge_leverage=25))
    proposals.submit(tmp_path, own, {}, "issue #2")  # a listed idea at its own L, and only that
    mine = [d.scheme for d in designs.every(config, tmp_path) if d.rule.startswith("own")]
    assert [s.budget_ada for s in mine] == list(map(float, config["designs"]["budgets_ada"]))
    assert {s.pledge_leverage for s in mine} == {25.0}
    scheme, _ = proposals.accept(config, VALID)
    proposals.submit(tmp_path, scheme, {}, "issue #1")
    with pytest.raises(ValueError, match="already listed as my_idea"):
        proposals.accept(config, {**VALID, "name": "again"})
    taken, _ = proposals.accept(config, {**VALID, "name": "sqrt", "alpha": 0.25})
    assert taken.name == "sqrt_2"  # a listed rule's name is taken


def test_an_issue_is_stored_under_its_number_and_github_name(tmp_path):
    from rss_gov import cli

    config = yaml.safe_load(CONFIG.read_text())
    config["results"] = str(tmp_path / "results")
    (tmp_path / "config.yaml").write_text(yaml.safe_dump(config))
    issue = tmp_path / "issue.md"
    issue.write_text("```yaml\n" + yaml.safe_dump([dict(VALID, author="someone else")]) + "```\n")
    cli.main(["--config", str(tmp_path / "config.yaml"), "submit", str(issue),
              "--name", "issue_7", "--author", "login", "--source", "issue #7"])  # fmt: skip
    (row,) = proposals.listing(tmp_path / "results")
    assert row["name"] == "issue_7" and row["author"] == "login" and row["issue"] == 7
    assert row["hypothesis"] == ""
    assert proposals.issue("issue #12") == 12 and proposals.issue("web") is None


def test_submissions_that_break_a_rule_between_fields_are_refused():
    base = {"name": "x"}
    for bad in [dict(k_exclude=20, skip_share=0.9), dict(delegator_yield_cap=0.5)]:
        with pytest.raises(ValueError):
            proposals.parse({**base, **bad})
    with pytest.raises(ValueError, match="name must be text"):
        proposals.parse({"name": ["a", "list"]})
    proposals.parse({**base, "skip_share": 0.9, "min_paid": 10})


@pytest.mark.parametrize(
    "inactive",
    [
        dict(
            delegator_mode="per_drep",
            delegator_alpha=0,
            delegator_k_exclude=70,
            delegator_yield_cap=2,
        ),
        dict(pledge_hold_epochs=18),
        dict(top_weight=0.5),
        dict(min_paid=1),
    ],
)
def test_duplicate_detection_normalizes_inactive_controls(tmp_path, inactive):
    config = {**yaml.safe_load(CONFIG.read_text()), "results": str(tmp_path)}
    with pytest.raises(ValueError, match="already listed as proportional"):
        proposals.accept(config, dict(name="copy", alpha=1, **inactive))


@pytest.mark.parametrize("field", ["equal_share", "rationale_bonus"])
def test_fixed_pay_combinations_are_rejected_on_submission(field):
    with pytest.raises(ValueError, match=field):
        proposals.parse(dict(name="fixed", alpha=0, per_vote_ada=100, **{field: 0.5}))


def test_a_power_pot_is_accepted_only_beside_a_pledge_soft_cap():
    rule = proposals.from_text("### Rule\n\n```yml\npledge_leverage: 1\npower_share: 0.5\n```")
    s, _ = proposals.parse(rule)
    assert s.power_share == 0.5 and proposals.normalized(s).power_share == 0.5
    with pytest.raises(ValueError, match="power_share"):
        proposals.parse(dict(name="two", alpha=1, power_share=0.5))
    with pytest.raises(ValueError, match="power_share"):
        proposals.parse(rule | dict(equal_share=0.5))
    assert proposals.parse(rule | dict(delegator_share=1))[0].power_share == 0.5


def test_a_fee_on_top_of_a_budget_is_a_rule_of_its_own_at_every_budget(tmp_path):
    config = {**yaml.safe_load(CONFIG.read_text()), "results": str(tmp_path)}
    rule = dict(alpha=0.35, fee_ada=True)
    alone, _ = proposals.accept(config, dict(name="alone", **rule))
    both, _ = proposals.accept(config, dict(name="both", **rule, fee_tops_up=True))
    assert proposals.normalized(alone) != proposals.normalized(both)
    proposals.submit(tmp_path, both, {}, "test")
    ran = [d for d in designs.every(config, tmp_path) if d.rule == "both"]
    budgets = config["designs"]["budgets_ada"]
    assert [d.scheme.budget_ada for d in ran] == budgets and ran[0].name == "both_1m_fee_10k"
    assert {d.scheme.fee_ada for d in ran} == {config["designs"]["top_up_fee_ada"]}
    with pytest.raises(ValueError, match="fee_tops_up"):
        proposals.parse(dict(name="none", fee_tops_up=True))


def test_a_stored_rule_without_a_fee_keeps_its_ballot_id(tmp_path):
    config = {**yaml.safe_load(CONFIG.read_text()), "results": str(tmp_path)}
    scheme, _ = proposals.accept(config, dict(name="mine", alpha=0.35, fee_ada=False))
    proposals.submit(tmp_path, scheme, {}, "test")
    (first, *_) = [d for d in designs.every(config, tmp_path) if d.rule == "mine"]
    assert first.scheme.fee_ada is False  # as stored: the ID hashes false, not 0.0


def test_a_lock_on_pay_makes_it_another_rule_even_where_pledge_is_not_read(tmp_path):
    config = {**yaml.safe_load(CONFIG.read_text()), "results": str(tmp_path)}
    s, _ = proposals.accept(config, dict(name="locked", alpha=1, lock_above_ada=30_000_000))
    assert proposals.normalized(s).lock_above_ada == 3e7 and not s.reads_pledge
    with pytest.raises(ValueError, match="already listed as locked_pay"):
        proposals.accept(config, dict(name="copy", alpha=0, n_pay=100, lock_above_ada=50_000_000))


def test_base_pay_settings_mean_nothing_without_base_pay():
    s = mechanisms.scheme(base_n_pay=100, base_max_share=0.25)
    assert proposals.normalized(s) == proposals.normalized(mechanisms.Scheme())


@pytest.mark.parametrize("rank", [dict(k_exclude=2), dict(skip_share=0.5), dict(n_pay=2)])
def test_duplicate_detection_preserves_a_rank_floor(rank):
    s = mechanisms.scheme(min_paid=4, **rank)
    assert proposals.normalized(s).min_paid == 4
    assert proposals.normalized(s) != proposals.normalized(replace(s, min_paid=0))


def test_duplicate_detection_preserves_pledge_that_sets_eligibility():
    # Equal pay ignores size, but minimum pledge still decides who may be paid.
    s = mechanisms.scheme(alpha=0, min_pledge_ada=1000, pledge_hold_epochs=18)
    normalized = proposals.normalized(s)
    assert normalized.min_pledge_ada == 1000 and normalized.pledge_hold_epochs == 18
