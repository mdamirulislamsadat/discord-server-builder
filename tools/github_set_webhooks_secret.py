"""Stores the webhook JSON as a GitHub secret, piping raw bytes (no BOM, never printed)."""
import json
import subprocess
import sys
from pathlib import Path

data = Path(sys.argv[1]).read_text(encoding="utf-8-sig").strip()
json.loads(data)  # make sure it's valid before storing
res = subprocess.run([r"C:\Program Files\GitHub CLI\gh.exe", "secret", "set", "DISCORD_WEBHOOKS",
                      "--repo", "mdamirulislamsadat/cat-courier"], input=data.encode("utf-8"), capture_output=True)
print("secret stored" if res.returncode == 0 else f"failed: {res.stderr.decode()[:200]}")
