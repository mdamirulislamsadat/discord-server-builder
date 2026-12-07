"""Uploads the cat-courier folder into the GitHub repo through the contents API (via gh)."""
import base64
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
GH = r"C:\Program Files\GitHub CLI\gh.exe"
REPO = "mdamirulislamsadat/cat-courier"
SRC = Path(sys.argv[1])
FILES = sys.argv[2:] or ["README.md", "courier.py", "feeds.json", "seen.json", ".github/workflows/courier.yml"]


def gh_api(*args, payload=None):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(payload or {}, f)
    cmd = [GH, "api", *args] + (["--input", f.name] if payload else [])
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    Path(f.name).unlink()
    return res


for rel in FILES:
    data = (SRC / rel).read_bytes()
    existing = gh_api(f"repos/{REPO}/contents/{rel}")
    sha = json.loads(existing.stdout).get("sha") if existing.returncode == 0 else None
    payload = {"message": f"Add {rel}", "content": base64.b64encode(data).decode()}
    if sha:
        payload.update(message=f"Update {rel}", sha=sha)
    res = gh_api("--method", "PUT", f"repos/{REPO}/contents/{rel}", payload=payload)
    print(("✅" if res.returncode == 0 else "❌"), rel, "" if res.returncode == 0 else res.stderr.strip()[:200])
