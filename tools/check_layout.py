"""Offline check: render every guide embed and verify Discord's size limits."""
import sys
sys.path.insert(0, sys.argv[1])
sys.stdout.reconfigure(encoding="utf-8")

import build
import layout as L


class FakeChan:
    def __init__(self, i):
        self.mention = f"<#{1400000000000000000 + i}>"


b = build.Builder.__new__(build.Builder)
keys = [c["key"] for cat in L.CATEGORIES for c in cat["channels"]]
b.chans = {k: FakeChan(i) for i, k in enumerate(keys)}
b.roles = {r["key"]: FakeChan(500 + i) for i, r in enumerate(L.ROLES)}
for r in b.roles.values():
    r.mention = r.mention.replace("<#", "<@&")
b.emojis = {}
b.emoji = lambda name: f"<:{name}:1400000000000000000>"

problems, n = [], 0
for cat in L.CATEGORIES:
    for spec in cat["channels"]:
        for i, p in enumerate(spec.get("posts", [])):
            e, files = b.render(p, cat["color"], L.HOW.get(spec["key"]) if i == 0 else None)
            n += 1
            for path, _ in files:
                if not path.exists():
                    problems.append(f"{spec['key']}: missing file {path}")
            total = len(e.title or "") + len(e.description or "") + len(e.footer.text or "")
            if len(e.title or "") > 256: problems.append(f"{spec['key']}: title too long")
            if len(e.description or "") > 4096: problems.append(f"{spec['key']}: desc too long")
            if len(e.fields) > 25: problems.append(f"{spec['key']}: too many fields")
            for f in e.fields:
                total += len(f.name) + len(f.value)
                if len(f.name) > 256: problems.append(f"{spec['key']}: field name too long: {f.name[:30]}")
                if len(f.value) > 1024: problems.append(f"{spec['key']}: field value too long ({len(f.value)}): {f.name}")
            if total > 6000: problems.append(f"{spec['key']}: embed total {total} > 6000")
            leftovers = [t for t in ("{#", "{e:") if t in (e.description or "") + "".join(f.value + f.name for f in e.fields)]
            if leftovers: problems.append(f"{spec['key']}: unreplaced placeholder")
        for st in spec.get("starters", []):
            b.fmt(st["desc"])
    if spec.get("type") == "forum":
        for name, emo in spec.get("tags", []):
            if len(name) > 20: problems.append(f"tag too long: {name}")

# every {#key} referenced must exist
import re
src = open(sys.argv[1] + "/layout.py", encoding="utf-8").read()
for k in set(re.findall(r"\{#(\w+)\}", src)):
    if k not in b.chans: problems.append(f"unknown channel key {{#{k}}}")
for k in set(re.findall(r"\{@(\w+)\}", src)):
    if k not in b.roles and k != "key": problems.append(f"unknown role {{@{k}}}")
for k in set(re.findall(r"\{e:(\w+)\}", src)):
    if k not in L.EMOJI_FALLBACK: problems.append(f"unknown emoji {{e:{k}}}")
for bot in L.BOTS:
    for k in bot["channels"]:
        if k not in b.chans: problems.append(f"bot {bot['name']} -> unknown channel {k}")

print(f"rendered {n} embeds across {len(keys)} channels")
print("\n".join(problems) or "all within Discord limits ✔")
