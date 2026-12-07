"""Cat Courier 🐾 posts new items from RSS/Atom feeds into Discord channels through webhooks,
and hunts for papers by keyword.

GitHub Actions runs it every hour, and on demand from the "Run workflow" form:
  check feeds now     post what's new in feeds.json, plus anything matching the keywords you follow
  search papers       find papers for keywords and post the ones not posted before
  follow keywords     keep watching keywords: new matching papers, lab posts, blogs and videos go to the radar
  unfollow keywords / list my keywords

Files:
  feeds.json        what to watch and which channel it goes to (edit this to add feeds)
  interests.json    the keywords you follow
  seen.json         feed items already handled   (updated automatically)
  memory.json       papers already posted        (updated automatically)
  DISCORD_WEBHOOKS  repo secret: {"channel_key": "https://discord.com/api/webhooks/...", ...}

Standard library only, so nothing extra gets installed.
"""
import gzip
import hashlib
import html
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from itertools import zip_longest
from pathlib import Path

HERE = Path(__file__).parent
SEEN_FILE = HERE / "seen.json"
MEMORY_FILE = HERE / "memory.json"
INTERESTS_FILE = HERE / "interests.json"
FEED_UA = "CatCourier/1.0 (personal Discord feed relay)"
DISCORD_UA = "DiscordBot (https://github.com, 1.0) CatCourier"
ATOM = "{http://www.w3.org/2005/Atom}"
MAX_EACH = 8          # most posts per feed per run, so a backlog never floods a channel
KEEP_SEEN = 4000      # remembered item ids per feed
KEEP_MEMORY = 20000   # remembered papers
PER_INTEREST = 5      # most radar posts per keyword per hourly run
FOOTER = {"text": "🐾 Cat Courier"}
SOURCE_COLOUR = {"arXiv": 0xB31B1B, "OpenAlex": 0x6EC3E8, "Hugging Face": 0xFFD21E}
DRY_RUN = os.environ.get("COURIER_DRY_RUN") == "1"  # print instead of posting (for testing)


# ---------------------------------------------------------------- small helpers

def load_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return default


def save_json(path, data, indent=None):
    path.write_text(json.dumps(data, indent=indent, sort_keys=True, ensure_ascii=False), encoding="utf-8")


def today():
    return datetime.now(timezone.utc).date().isoformat()


def local(tag):
    return tag.rsplit("}", 1)[-1]


def child(el, *names):
    for c in el:
        if local(c.tag) in names:
            return c
    return None


def clean(raw, limit):
    text = html.unescape(re.sub(r"<[^>]+>", " ", raw or ""))
    text = re.sub(r"^.*?Abstract:\s*", "", text, count=1, flags=re.S)  # arXiv puts ids before the abstract
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= limit else text[: limit - 1].rsplit(" ", 1)[0] + "…"


def paper_key(title):
    """Same paper from different sources -> same key (titles compared without case, spaces or punctuation)."""
    return hashlib.sha1(re.sub(r"[^a-z0-9]", "", (title or "").lower()).encode()).hexdigest()[:16]


def names(people, limit=3):
    people = [p for p in people if p]
    return ", ".join(people[:limit]) + (" et al." if len(people) > limit else "")


def split_keywords(raw):
    return [k.strip().strip('"\'') for k in re.split(r"[,;\n]", raw or "") if k.strip().strip('"\'')][:10]


def mentions(keyword, text):
    """Phrase match at a word start, hyphens counted as spaces ("mixture-of-experts" = "mixture of experts")."""
    flat = lambda s: re.sub(r"[-_\s]+", " ", s.lower())
    return re.search(r"\b" + re.escape(flat(keyword).strip()), flat(text)) is not None


def http_get(url, timeout=30, tries=2):
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": FEED_UA, "Accept-Encoding": "gzip"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = resp.read(20_000_000)
            if data[:2] == b"\x1f\x8b":  # some sites gzip no matter what
                data = gzip.GzipFile(fileobj=io.BytesIO(data)).read(50_000_000)
            return data
        except (urllib.error.URLError, TimeoutError):
            if attempt == tries - 1:
                raise
            time.sleep(4)


# ---------------------------------------------------------------- Discord

def send(hook, payload):
    # Always signs as Cat Courier (whatever the webhook is called), and nothing posted can ever ping anyone.
    payload = {**payload, "username": "Cat Courier", "allowed_mentions": {"parse": []}}
    if DRY_RUN:
        titles = [e.get("title", "")[:60] for e in payload.get("embeds", [])]
        print(f"   [dry run → {hook}] {payload.get('content', '')[:90]} {titles}")
        return
    body = json.dumps(payload).encode()
    for _ in range(6):
        req = urllib.request.Request(hook + "?wait=true", data=body, method="POST",
                                     headers={"Content-Type": "application/json", "User-Agent": DISCORD_UA})
        try:
            with urllib.request.urlopen(req, timeout=30):
                time.sleep(1.0)
                return
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(float(json.loads(e.read() or b"{}").get("retry_after", 2)) + 0.5)
                continue
            raise RuntimeError(f"Discord answered {e.code}") from None
    raise RuntimeError("Discord kept rate limiting")


def colour(feed):
    return int(feed.get("color", "#F6A75B").lstrip("#"), 16)


# ---------------------------------------------------------------- feeds

def parse_date(raw):
    if not raw:
        return None
    raw = raw.strip()
    try:
        return parsedate_to_datetime(raw)
    except (TypeError, ValueError):
        pass
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None


def parse_feed(data):
    items = []
    for el in ET.fromstring(data).iter():
        if local(el.tag) not in ("item", "entry"):
            continue
        link = ""
        for c in el:
            if local(c.tag) == "link":
                if c.get("href") and c.get("rel", "alternate") == "alternate":
                    link = c.get("href")
                    break
                if (c.text or "").strip():
                    link = c.text.strip()
                    break
        title = clean((child(el, "title").text if child(el, "title") is not None else ""), 250) or "(untitled)"
        ident = child(el, "guid", "id")
        ident = (ident.text or "").strip() if ident is not None else ""
        body = child(el, "description", "summary", "content", "group")
        if body is not None and local(body.tag) == "group":  # YouTube keeps the description in media:group
            body = child(body, "description")
        date = child(el, "pubDate", "published", "updated", "date")
        when = parse_date(date.text if date is not None else None)
        items.append({
            "id": hashlib.sha1((ident or link or title).encode()).hexdigest()[:16],
            "title": title, "link": link,
            "summary": clean(body.text if body is not None else "", 300),
            "date": when.astimezone(timezone.utc).isoformat() if when else None,
        })
    if all(i["date"] for i in items):
        items.sort(key=lambda i: i["date"], reverse=True)
    return items


def fetch(url):
    return http_get(url)


def matches(item, keywords):
    hay = f"{item['title']} {item['summary']}".lower()
    return any(k.lower() in hay for k in keywords)


def post_each(hook, feed, items):
    embeds = []
    for it in reversed(items):  # oldest first, so the channel reads in order
        e = {"author": {"name": feed["name"]}, "title": it["title"], "color": colour(feed), "footer": FOOTER}
        if it["link"]:
            e["url"] = it["link"]
        if it["summary"] and it["summary"] != it["title"]:
            e["description"] = it["summary"]
        if it["date"]:
            e["timestamp"] = it["date"]
        embeds.append(e)
    for i in range(0, len(embeds), 10):
        send(hook, {"embeds": embeds[i:i + 10]})


def post_digest(hook, feed, new, picked, first_time):
    limit = feed.get("max", 25)
    lines, size = [], 0
    for it in picked[:limit]:
        line = f"• [{it['title'][:140]}]({it['link']})" if it["link"] else f"• {it['title'][:140]}"
        if size + len(line) > 3700:
            break
        lines.append(line)
        size += len(line) + 1
    title = f"{feed.get('emoji', '📚')} {feed['name']}: {len(new)} new"
    if first_time:
        title = f"{feed.get('emoji', '📚')} {feed['name']}: the latest few (now watching!)"
    elif feed.get("keywords"):
        title += f", {len(picked)} match your keywords"
    rest = len(picked) - len(lines)
    if rest > 0:
        lines.append(f"\n…and {rest} more" + (f" → [browse them all]({feed['browse']})" if feed.get("browse") else ""))
    send(hook, {"embeds": [{"title": title[:256], "description": "\n".join(lines), "color": colour(feed),
                            "footer": FOOTER, "timestamp": datetime.now(timezone.utc).isoformat()}]})
    return picked[:len(lines) - (1 if rest > 0 else 0)]


# ---------------------------------------------------------------- paper search

def paper(title, link, summary, date, authors, venue, source, extra=""):
    full = clean(summary, 4000)
    title = clean(title, 250)
    return {"key": paper_key(title), "title": title, "link": link or "", "summary": clean(full, 280),
            "date": (date or "")[:10], "authors": authors, "venue": venue, "source": source, "extra": extra,
            "hay": f"{title} {full}"}  # used for keyword checks, never posted


def search_arxiv(query, n, newest):
    params = {"search_query": f'all:"{query}"', "max_results": n, "sortOrder": "descending",
              "sortBy": "submittedDate" if newest else "relevance"}
    root = ET.fromstring(http_get("https://export.arxiv.org/api/query?" + urllib.parse.urlencode(params), timeout=60))
    time.sleep(3)  # arXiv asks for at most one request every 3 seconds
    out = []
    for e in root.findall(f"{ATOM}entry"):
        link = (e.findtext(f"{ATOM}id") or "").replace("http://", "https://")
        if "/api/errors" in link:
            continue
        cat = e.find("{http://arxiv.org/schemas/atom}primary_category")
        out.append(paper(e.findtext(f"{ATOM}title"), link, e.findtext(f"{ATOM}summary"), e.findtext(f"{ATOM}published"),
                         names([a.findtext(f"{ATOM}name") for a in e.findall(f"{ATOM}author")]),
                         f"arXiv {cat.get('term')}" if cat is not None else "arXiv", "arXiv"))
    return out


def search_openalex(query, n, newest):
    params = {"search": f'"{query}"' if " " in query else query, "per-page": n,  # quotes = exact phrase
              "select": "title,doi,publication_date,cited_by_count,primary_location,authorships,abstract_inverted_index"}
    if newest:
        params["sort"] = "publication_date:desc"
        start = (datetime.now(timezone.utc) - timedelta(days=60)).date().isoformat()
        params["filter"] = f"from_publication_date:{start},to_publication_date:{today()}"
    data = json.loads(http_get("https://api.openalex.org/works?" + urllib.parse.urlencode(params)))
    out = []
    for w in data.get("results", []):
        if not w.get("title"):
            continue
        loc = w.get("primary_location") or {}
        inv = w.get("abstract_inverted_index") or {}
        abstract = " ".join(word for _, word in sorted((p, word) for word, ps in inv.items() for p in ps))
        out.append(paper(w["title"], loc.get("landing_page_url") or w.get("doi"), abstract, w.get("publication_date"),
                         names([(a.get("author") or {}).get("display_name") for a in w.get("authorships", [])]),
                         (loc.get("source") or {}).get("display_name") or "", "OpenAlex",
                         f"{w.get('cited_by_count', 0)} citations"))
    return out


def search_hf(query, n):
    rows = json.loads(http_get("https://huggingface.co/api/papers/search?" + urllib.parse.urlencode({"q": query})))
    out = []
    for r in rows[:n]:
        p = r.get("paper", r)
        if p.get("id"):
            out.append(paper(p.get("title"), f"https://huggingface.co/papers/{p['id']}", p.get("summary"),
                             p.get("publishedAt"), names([a.get("name") for a in p.get("authors", [])]),
                             "Hugging Face Papers", "Hugging Face", f"{p.get('upvotes', 0)} upvotes"))
    return out


def hunt(query, n, newest):
    """Asks arXiv, OpenAlex (published papers, ACL included) and Hugging Face, merged without duplicates."""
    sources = [("arXiv", lambda: search_arxiv(query, n, newest)), ("OpenAlex", lambda: search_openalex(query, n, newest))]
    if not newest:
        sources.append(("Hugging Face", lambda: search_hf(query, n)))
    lists = []
    for name, fn in sources:
        try:
            lists.append(fn())
        except Exception as e:
            print(f"⚠️  {name} search for '{query}' failed ({type(e).__name__}); using the others")
    merged, keys = [], set()
    for row in zip_longest(*lists):  # take turns so every source gets a say
        for p in row:
            if p and p["key"] not in keys and mentions(query, p["hay"]):  # must really be about it
                keys.add(p["key"])
                merged.append(p)
    if newest:
        merged.sort(key=lambda p: p["date"], reverse=True)
    return merged


def paper_embed(p, note=""):
    e = {"title": p["title"][:256], "color": SOURCE_COLOUR.get(p["source"], p.get("colour", 0xF6A75B)),
         "footer": {"text": " · ".join(x for x in (p["venue"], p["date"], p["extra"]) if x)[:2048] or "🐾"}}
    if p["link"]:
        e["url"] = p["link"]
    if p["authors"]:
        e["author"] = {"name": p["authors"][:256]}
    desc = "\n".join(x for x in (note, p["summary"] if p["summary"] != p["title"] else "") if x)
    if desc:
        e["description"] = desc[:4096]
    return e


def post_papers(hook, header, papers, note=None):
    embeds = [paper_embed(p, note(p) if note else "") for p in papers]
    if not embeds:
        send(hook, {"content": header})
    for i in range(0, len(embeds), 10):
        send(hook, {"embeds": embeds[i:i + 10], **({"content": header} if i == 0 else {})})


# ---------------------------------------------------------------- memory of posted papers

def load_memory():
    m = load_json(MEMORY_FILE, {})
    return {"posted": m.get("posted", {}), "radar": m.get("radar", {}), "flags": m.get("flags", {})}


def remember(mem, key, posted=True, radar=False):
    if posted:
        mem["posted"].setdefault(key, today())
    if radar:
        mem["radar"].setdefault(key, today())


def save_memory(mem):
    for part in ("posted", "radar"):
        if len(mem[part]) > KEEP_MEMORY:
            mem[part] = dict(sorted(mem[part].items(), key=lambda kv: kv[1])[-KEEP_MEMORY:])
    save_json(MEMORY_FILE, mem)


# ---------------------------------------------------------------- actions

def need_radar(hooks):
    if "radar" not in hooks:
        sys.exit("No webhook for the 'radar' channel in DISCORD_WEBHOOKS, so there's nowhere to post results.")
    return hooks["radar"]


def actions_link():
    server, repo = os.environ.get("GITHUB_SERVER_URL"), os.environ.get("GITHUB_REPOSITORY")
    return f"{server}/{repo}/actions/workflows/courier.yml" if server and repo else ""


def radar_intro(hook):
    link = actions_link()
    where = f"[the Cat Courier form]({link})" if link else "GitHub → Actions → Cat Courier → Run workflow"
    send(hook, {"embeds": [{
        "title": "🎯 Welcome to your radar", "color": 0xF6A75B, "footer": FOOTER,
        "description": (
            f"This channel is yours to steer, from {where} (works in the GitHub phone app too):\n\n"
            "🔎 **search papers**: type keywords → the top papers land here in about a minute. "
            "Papers already posted anywhere in the server are skipped.\n"
            "🎯 **follow keywords**: every hour, new papers *and* lab posts, blogs and videos that mention them "
            "land here. They also join the arXiv daily filter.\n"
            "➖ **unfollow keywords** · 📋 **list my keywords**\n\n"
            "Separate several keywords with commas, e.g. `speculative decoding, mixture of experts`.\n"
            "Pin this message so it's easy to find!")}]})


def do_search(hooks, mem, keywords, count, newest):
    hook = need_radar(hooks)
    for kw in keywords:
        found = hunt(kw, count, newest)
        fresh = [p for p in found if p["key"] not in mem["posted"]][:count]
        old = sum(1 for p in found if p["key"] in mem["posted"])
        if not found:
            header = f"🔎 **{kw}**: no papers found. Try fewer or simpler words."
        elif not fresh:
            header = f"🔎 **{kw}**: nothing new, all {old} were already posted before."
        else:
            header = f"🔎 **{kw}**: {len(fresh)} {'newest' if newest else 'top'} papers"
            header += f" ({old} already posted before, skipped)" if old else ""
        post_papers(hook, header, fresh)
        for p in fresh:
            remember(mem, p["key"], radar=True)
        print(f"🔎 {kw}: found {len(found)}, posted {len(fresh)}, skipped {old}")


def do_follow(hooks, mem, interests, keywords):
    hook = need_radar(hooks)
    known = {i.lower() for i in interests}
    added = [k for k in keywords if k.lower() not in known]
    if not added:
        send(hook, {"content": "🎯 Already following " + ", ".join(f"**{k}**" for k in keywords) + "."})
    for kw in added:
        interests.append(kw)
        found = hunt(kw, 15, newest=True)
        fresh = [p for p in found if p["key"] not in mem["radar"]][:5]
        post_papers(hook, f"🎯 Now following **{kw}**! The newest papers are below; new ones arrive every hour.", fresh)
        for p in found:  # what wasn't shown now counts as seen, so the first hourly run doesn't flood
            remember(mem, p["key"], posted=p in fresh, radar=True)
        print(f"🎯 following {kw}: showed {len(fresh)}")


def do_unfollow(hooks, interests, keywords):
    hook = need_radar(hooks)
    drop = {k.lower() for k in keywords}
    gone = [i for i in interests if i.lower() in drop]
    interests[:] = [i for i in interests if i.lower() not in drop]
    send(hook, {"content": ("➖ Stopped following " + ", ".join(f"**{g}**" for g in gone) + ".") if gone
                else "➖ I wasn't following any of those."})


def do_list(hooks, interests):
    send(need_radar(hooks), {"content": "📋 Following: " + ", ".join(f"**{i}**" for i in interests) if interests
                             else "📋 Not following any keywords yet. Use **follow keywords** in the form."})


def run_feeds(hooks, mem, interests, seen):
    feeds = load_json(HERE / "feeds.json", {})["feeds"]
    problems, fresh_items = 0, []
    for feed in feeds:
        hook = hooks.get(feed["channel"])
        if not hook:
            print(f"⚠️  {feed['name']}: no webhook for channel '{feed['channel']}'")
            problems += 1
            continue
        try:
            items = parse_feed(fetch(feed["url"]))
        except Exception as e:
            print(f"⚠️  {feed['name']}: couldn't read the feed ({type(e).__name__}: {e})")
            problems += 1
            continue
        first_time = feed["url"] not in seen
        known = set(seen.get(feed["url"], []))
        new = [i for i in items if i["id"] not in known]
        keywords = feed.get("keywords")
        if keywords:
            keywords = keywords + interests  # your followed keywords join the filter
        picked = [i for i in new if matches(i, keywords)] if keywords else new
        digest = feed.get("mode") == "digest"
        if first_time:  # just a small sample the first time, not the whole history
            picked = picked[:5 if digest else 1]
        try:
            if picked and digest:
                shown = post_digest(hook, feed, new, picked, first_time)
            elif picked:
                shown = picked[:MAX_EACH]
                post_each(hook, feed, shown)
            else:
                shown = []
        except Exception as e:
            print(f"⚠️  {feed['name']}: couldn't post to Discord ({e}); will retry next run")
            problems += 1
            continue
        for it in shown:
            remember(mem, paper_key(it["title"]))
        if not first_time:
            fresh_items += [(feed, it) for it in new]
        seen[feed["url"]] = list(dict.fromkeys([i["id"] for i in items] + seen.get(feed["url"], [])))[:KEEP_SEEN]
        print(f"🐾 {feed['name']}: {len(new)} new, posted {len(shown)}")

    if interests and "radar" in hooks:
        problems += radar_sweep(hooks["radar"], mem, interests, fresh_items)
    if problems:
        print(f"{problems} problem(s) (see above)")


def radar_sweep(hook, mem, interests, fresh_items):
    """For each followed keyword: matching new items from every feed, plus brand-new papers."""
    problems = 0
    for kw in interests:
        candidates = [dict(paper(it["title"], it["link"], it["summary"], it["date"], "", feed["name"], "feed"),
                           colour=colour(feed)) for feed, it in fresh_items]
        candidates = [p for p in candidates if mentions(kw, p["hay"])]
        candidates += hunt(kw, 15, newest=True)
        out, keys = [], set()
        for p in candidates:
            if p["key"] not in mem["radar"] and p["key"] not in keys:
                keys.add(p["key"])
                out.append(p)
        if not out:
            continue
        shown = out[:PER_INTEREST]
        try:
            post_papers(hook, f"🎯 New for **{kw}**", shown)
        except Exception as e:
            print(f"⚠️  radar '{kw}': couldn't post ({e})")
            problems += 1
            continue
        for p in out:
            remember(mem, p["key"], posted=p in shown, radar=True)
        print(f"🎯 {kw}: {len(out)} new, posted {len(shown)}")
    return problems


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    hooks = json.loads((os.environ.get("DISCORD_WEBHOOKS") or "{}").lstrip("﻿").strip())
    if not hooks:
        sys.exit("DISCORD_WEBHOOKS secret is missing or empty")
    action = (os.environ.get("COURIER_ACTION") or "check feeds now").strip().lower()
    keywords = split_keywords(os.environ.get("COURIER_KEYWORDS"))
    count = max(1, min(20, int(os.environ.get("COURIER_COUNT") or 10)))
    newest = (os.environ.get("COURIER_SORT") or "").lower().startswith("newest")

    mem = load_memory()
    interests = load_json(INTERESTS_FILE, {}).get("keywords", [])
    seen = load_json(SEEN_FILE, {})
    if "radar" in hooks and not mem["flags"].get("radar_intro"):
        radar_intro(hooks["radar"])
        mem["flags"]["radar_intro"] = today()

    if action.startswith(("search", "follow", "unfollow")) and not keywords:
        send(need_radar(hooks), {"content": f"🙀 You picked **{action}** but didn't type any keywords. Try again!"})
    elif action.startswith("search"):
        do_search(hooks, mem, keywords, count, newest)
    elif action.startswith("follow"):
        do_follow(hooks, mem, interests, keywords)
    elif action.startswith("unfollow"):
        do_unfollow(hooks, interests, keywords)
    elif action.startswith("list"):
        do_list(hooks, interests)
    else:
        run_feeds(hooks, mem, interests, seen)

    save_json(SEEN_FILE, seen, indent=0)
    save_memory(mem)
    save_json(INTERESTS_FILE, {"keywords": interests}, indent=2)


if __name__ == "__main__":
    main()
