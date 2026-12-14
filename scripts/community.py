"""Add public proposal titles and pending issues to the static Pages build."""

import json
from pathlib import Path
import re
import sys


def metadata(issues):
    """Issue text stays out of simulation data. Only the title is displayed."""
    rows = []
    for item in issues:
        if "pull_request" in item:
            continue
        title = " ".join(item["title"].split())
        title = re.sub(r"^(?:scheme )?proposal:\s*", "", title, flags=re.I)
        rows.append(
            {
                "issue": int(item["number"]),
                "title": "".join(c for c in title if c.isprintable())[:256],
                "author": (item.get("user") or {}).get("login", ""),
                "created": item["created_at"],
                "open": item["state"] == "open",
            }
        )
    return rows


def publish(folder, issues):
    # Escape every '<' including any closing script tag in a title. The client
    # parses inert JSON and uses textContent for all author-supplied strings.
    data = json.dumps(metadata(issues), ensure_ascii=False, separators=(",", ":"))
    payload = data.replace("<", r"\u003c")
    marker = '<script type="application/json" id="community-data">[]</script>'
    for name in ("index.html", "propose.html", "ja/index.html", "ja/propose.html"):
        path = folder / name
        html = path.read_text()
        if html.count(marker) != 1:
            raise ValueError(f"Missing community data placeholder in {path}")
        path.write_text(html.replace(marker, marker.replace("[]", payload)))


if __name__ == "__main__":
    publish(Path(sys.argv[1]), (item for page in json.load(sys.stdin) for item in page))
