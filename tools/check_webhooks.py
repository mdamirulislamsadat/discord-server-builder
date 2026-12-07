"""GETs each webhook (read-only) to confirm it still exists. Never prints the URLs."""
import json
import sys
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")
hooks = json.loads(open(sys.argv[1], encoding="utf-8-sig").read())
for key, url in hooks.items():
    req = urllib.request.Request(url, headers={"User-Agent": "DiscordBot (https://github.com, 1.0) CatCourier"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            info = json.loads(r.read())
            print(f"✅ {key:<11} alive  (name: {info.get('name')})")
    except urllib.error.HTTPError as e:
        print(f"❌ {key:<11} HTTP {e.code}")
