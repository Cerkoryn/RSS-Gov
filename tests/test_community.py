"""Publication joins public issue metadata to completed simulations by issue number."""

import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

import pytest

from rss_gov import website


def test_published_issue_titles_are_inert_and_do_not_include_bodies(tmp_path):
    title = '</script><script>alert("unsafe")</script> 報酬'
    issue = {
        "number": 42,
        "title": "Proposal: " + title,
        "body": "This text stays on GitHub.",
        "user": {"login": "contributor"},
        "state": "open",
        "created_at": "2026-12-14T13:10:00Z",
    }
    files = ["index.html", "propose.html", "ja/index.html", "ja/propose.html"]
    (tmp_path / "ja").mkdir()
    for name in files:
        shutil.copyfile(website.WEB / name, tmp_path / name)
    subprocess.run(
        [sys.executable, str(Path(__file__).parents[1] / "scripts/community.py"), str(tmp_path)],
        input=json.dumps([[dict(issue, pull_request={})], [issue]]),
        text=True,
        check=True,
    )
    for name in files:
        page = (tmp_path / name).read_text()
        assert title not in page and issue["body"] not in page
        raw = re.search(r'id="community-data">([^<]+)</script>', page)[1]
        (row,) = json.loads(raw)
        assert row["title"] == title and row["author"] == "contributor"
        assert row["issue"] == 42 and row["open"] and row["created"] == issue["created_at"]


@pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js")
def test_community_groups_variants_and_uses_results_as_source_of_truth():
    script = """
        const assert = require("node:assert/strict");
        const proposals = [{name:"issue_7", issue:7, author:"Alice", submitted:"2026-12-13"}];
        const designs = [1000,5000,10000].map(fee => ({rule:"issue_7", kind:"proposal", fee}));
        const issues = [
          {issue:7, title:"Rule A", created:"2026-12-10", open:true},
          {issue:8, title:"Rule B", created:"2026-12-11", open:false},
          {issue:9, title:"Rule C", created:"2026-12-12", open:true}
        ];
        const rows = communityRows(proposals, designs, issues);
        assert.deepEqual(rows.map(row => row.issue), [9,7]);
        assert.equal(rows[0].variants.length, 0);
        assert.equal(rows[1].title, "Rule A");
        assert.equal(rows[1].author, "Alice");
        assert.deepEqual(rows[1].variants, designs);
        assert.equal(communityRows(proposals, [], issues)[1].variants.length, 0);
        assert.equal(communityRows(proposals, designs, [])[0].variants.length, 3);
    """
    code = (website.WEB / "community.js").read_text().split("\ncommunity();")[0]
    subprocess.run(["node", "-e", code + script], check=True)
