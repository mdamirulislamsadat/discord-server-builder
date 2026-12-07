"""Parses every feed in feeds.json with the courier's own parser; posts nothing."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
folder = Path(sys.argv[1])
sys.path.insert(0, str(folder))
import courier  # noqa: E402

feeds = json.loads((folder / "feeds.json").read_text(encoding="utf-8"))["feeds"]


def run(feed):
    try:
        items = courier.parse_feed(courier.fetch(feed["url"]))
    except Exception as e:
        return f"FAIL {feed['name']}: {type(e).__name__} {e}"
    top = items[0] if items else {}
    extra = ""
    if feed.get("keywords"):
        extra = f" | keyword matches: {sum(courier.matches(i, feed['keywords']) for i in items)}"
    missing = sum(1 for i in items if not i["link"])
    return (f"OK   {feed['name']:<32} {len(items):>4} items, {missing} without link{extra}\n"
            f"       newest: {top.get('title', '')[:70]!r} {top.get('date') or ''}\n"
            f"       summary: {top.get('summary', '')[:90]!r}")


with ThreadPoolExecutor(8) as ex:
    for line in ex.map(run, feeds):
        print(line)
