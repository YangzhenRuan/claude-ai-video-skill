#!/usr/bin/env python3
"""Find short videos that broke out on small accounts, to learn their format.

    python3 find_formats.py <config.json> <out folder> [--save]    (--save remembers what was shown, for "new" next week)

Reads public YouTube pages only: no login, no key, no cost, no video is downloaded. Steps:
  1. hashtag pages (config "tags") -> their most viewed Shorts -> the creators
  2. each creator's own Shorts page (plus "youtube" handles you add) -> every video ÷ that creator's median
  3. the best ones: likes, comments, date, length -> "real" or "pushed?" (many views, hardly any reaction)
TikTok handles (config "tiktok") are read with yt-dlp when config "ytdlp" points at it.
Writes formats.json and formats.md. It ranks; whether a format fits the shop is for a person or a model to judge.

Settings worth knowing:
  topic / topic_share  a creator found by hashtag counts only if enough of their titles are about our subject
  skip                 accounts never shown (children on camera, reposts under misleading titles)
  fresh_days           breakouts older than this are marked "old" and ranked last
  seen.json            next to the config: ids from earlier runs, so a weekly run marks what is new
  max_followers_watch  hand-picked accounts (youtube, tiktok) may be bigger than ones found by hashtag;
                       TikTok followers are read from the profile page
  tag_yield            which hashtags really bring creators on our subject, to prune the list
  learned.json         accounts this script found itself and keeps watching: two or more recent breakouts that people reacted to; dropped after
                       learn_days without a new one. "skip" in it: accounts a run decided never to show again
  twins                small YouTube accounts with a breakout are looked up on TikTok under the same handle, to find new accounts there
"""
import datetime as dt, json, os, re, statistics as st, subprocess, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

DEFAULTS = dict(tags=[], youtube=[], tiktok=[], ytdlp="", max_followers=50000, max_followers_watch=300000, min_ratio=5, min_views=20000, min_base=200,
                recent=30, twins=40, learn_max=40, learn_days=45, per_tag=18, check_top=40, per_creator=3, min_like_rate=0.01, min_comments=20, threads=12,
                skip=[], topic="", topic_share=0.2, fresh_days=60)
HEAD = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/130 Safari/537.36", "Accept-Language": "en-US,en;q=0.9"}
UNIT = {"": 1, "K": 1e3, "M": 1e6, "B": 1e9, None: 1, "thousand": 1e3, "million": 1e6, "billion": 1e9}

def get(url):
    for _ in range(2):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=HEAD), timeout=12).read().decode("utf8", "ignore")
        except Exception: time.sleep(.5)
    return ""

def number(text):
    m = re.match(r"([\d.,]+)\s*([KMB]?)", text or "")
    return round(float(m[1].replace(",", "")) * UNIT[m[2]]) if m else None

def walk(o, key):
    for k, v in (o.items() if isinstance(o, dict) else enumerate(o) if isinstance(o, list) else ()):
        if k == key: yield v
        else: yield from walk(v, key)

def page(url):
    html = get(url); m = re.search(r"ytInitialData\s*=\s*(\{.*?\});</script>", html, re.S)
    return html, json.loads(m[1]) if m else None

def shorts(url):
    """(videos, followers); a page that did not load gives ([], None)."""
    html, data = page(url); out = []
    for s in walk(data or {}, "shortsLockupViewModel"):
        meta = s.get("overlayMetadata") or {}
        words = [(p.get("text") or {}).get("content", "") for p in (meta.get("secondRow") or {}).get("metadataParts") or []]
        vid = re.search(r'"videoId":\s*"([\w-]{11})"', json.dumps(s))
        out.append(dict(id=vid and vid[1], title=(meta.get("primaryText") or {}).get("content") or "", views=number(next((w for w in words if "view" in w), ""))))
    sub = re.search(r'"accessibilityLabel":\s*"([\d.,]+)\s*(thousand|million|billion)?\s*subscribers?', html)
    return out, round(float(sub[1].replace(",", "")) * UNIT[sub[2]]) if sub else None

def author(vid):
    try: return json.loads(get("https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(f"https://www.youtube.com/shorts/{vid}", safe="")))["author_url"]
    except Exception: return None

def reaction(row):
    html, data = page(f"https://www.youtube.com/shorts/{row['id']}")
    find = lambda p, t: (re.search(p, t) or [None, None])[1]
    row["likes"] = number(find(r'"likeCount":\s*"?([\d,]+)', html))
    row["comments"] = number(find(r"View ([\d,.KM]+) comments?", json.dumps((data or {}).get("overlay") or {})))
    row["date"] = (find(r'"publishDate":\s*"([^"]+)', html) or "")[:10]; row["secs"] = int(find(r'"lengthSeconds":\s*"(\d+)', html) or 0)

def tiktok_followers(handle):
    m = re.search(r'"followerCount":(\d+)', get(f"https://www.tiktok.com/@{handle.lstrip('@')}"))
    return int(m[1]) if m else None

def tiktok(handle, c):
    try:
        r = subprocess.run([os.path.expanduser(c["ytdlp"]), "--flat-playlist", "--playlist-end", str(c["recent"]), "--no-warnings", "-J", f"https://www.tiktok.com/@{handle.lstrip('@')}"], capture_output=True, text=True, timeout=45)
        entries = [e for e in (json.loads(r.stdout) or {}).get("entries") or [] if e]
        if not entries: print("tiktok empty (wrong handle or blocked):", handle)
        return [dict(id=e["id"], title=e.get("title") or "", views=e.get("view_count"), likes=e.get("like_count"), comments=e.get("comment_count"), secs=e.get("duration") or 0,
                     date=str(dt.date.fromtimestamp(e["timestamp"])) if e.get("timestamp") else "", url=e.get("url")) for e in entries]
    except Exception as e: print("tiktok failed:", handle, str(e)[:80]); return []

def outliers(who, followers, videos, c, platform):
    vs = [v for v in videos if v["views"]][:c["recent"]]
    if len(vs) < 10: return []
    out = []
    for v in vs:
        base = st.median(x["views"] for x in vs if x is not v)
        if base >= c["min_base"] and v["views"] >= c["min_views"] and v["views"] / base >= c["min_ratio"]:
            out.append({**v, "platform": platform, "who": who, "followers": followers, "base": round(base), "ratio": round(v["views"] / base, 1), "sample": len(vs), "url": v.get("url") or f"https://www.youtube.com/shorts/{v['id']}"})
    for o in out: o["hits"] = len(out)  # the same creator broke out more than once: a format, not luck
    return out

def on_topic(videos, c):
    vs = videos[:c["recent"]]
    return not c["topic"] or sum(bool(re.search(c["topic"], v["title"], re.I)) for v in vs) >= max(2, c["topic_share"] * len(vs))

def main():
    c = {**DEFAULTS, **json.load(open(sys.argv[1]))}; folder = sys.argv[2]; os.makedirs(folder, exist_ok=True); t0 = time.time()
    # accounts this job found by itself and keeps watching: {"youtube": {handle: day of its last breakout}, "tiktok": {...}, "skip": [...]}
    learned_file = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "learned.json")
    learned = {"youtube": {}, "tiktok": {}, "skip": [], **(json.load(open(learned_file)) if os.path.exists(learned_file) else {})}
    c["skip"] = c["skip"] + learned["skip"]
    for p in ("youtube", "tiktok"): c[p] = [h for h in dict.fromkeys(c[p] + list(learned[p])) if h not in c["skip"]]
    with ThreadPoolExecutor(c["threads"]) as pool:
        tags = list(pool.map(lambda t: shorts(f"https://www.youtube.com/hashtag/{t}/shorts")[0], c["tags"]))
        tags = [r or shorts(f"https://www.youtube.com/hashtag/{t}/shorts")[0] for t, r in zip(c["tags"], tags)]  # a tag page is sometimes empty once
        empty = [t for t, r in zip(c["tags"], tags) if not any(v["views"] for v in r)]
        per = [[v["id"] for v in sorted(r, key=lambda v: -(v["views"] or 0))[:c["per_tag"]] if v["id"]] for r in tags]
        ids = list({i for p in per for i in p})
        found_by = dict(zip(ids, pool.map(author, ids)))
        watch = {f"https://www.youtube.com/@{h.lstrip('@')}" for h in c["youtube"]}
        who = sorted(a for a in {a for a in found_by.values() if a} | watch if a.split("/")[-1].lstrip("@") not in c["skip"])
        pages = list(pool.map(lambda a: shorts(a + "/shorts"), who))
        on = {a for a, (v, f) in zip(who, pages) if a in watch or on_topic(v, c)}
        small = [(a, f, v) for a, (v, f) in zip(who, pages) if a in on and f is not None and f < c["max_followers_watch" if a in watch else "max_followers"]]
        names = {a for a, _, _ in small}
        tag_yield = {t: len({found_by[i] for i in p} & names) for t, p in zip(c["tags"], per)}
        rows = [o for a, f, v in small for o in outliers(a.split("/")[-1], f, v, c, "youtube")]
        handles = c["tiktok"] if c["ytdlp"] else []
        for h, v, f in zip(handles, pool.map(lambda h: tiktok(h, c), handles), pool.map(tiktok_followers, handles)):
            if f is None or f < c["max_followers_watch"]: rows += outliers("@" + h.lstrip("@"), f, v, c, "tiktok")
            else: print("tiktok too big now:", h, f)
        # TikTok has no open tag list, so new small accounts are found through their YouTube twin: same handle, own breakouts, same topic
        known = {h.lstrip("@").lower() for h in handles}; twins = []
        if c["ytdlp"]: twins = [h for h in dict.fromkeys(r["who"].lstrip("@") for r in sorted(rows, key=lambda r: -r["ratio"]) if r["platform"] == "youtube") if h.lower() not in known][:c["twins"]]
        size = dict(zip(twins, pool.map(tiktok_followers, twins))); twins = [h for h in twins if size[h] and 1000 <= size[h] < c["max_followers_watch"]]
        for h, v in zip(twins, pool.map(lambda h: tiktok(h, c), twins)):
            if on_topic(v, c): rows += outliers("@" + h, size[h], v, c, "tiktok")
        rows.sort(key=lambda r: -r["ratio"]); taken = {}; top = []
        for r in rows:  # a few per creator, so one account cannot fill the list
            taken[r["who"]] = taken.get(r["who"], 0) + 1
            if taken[r["who"]] <= c["per_creator"] and len(top) < c["check_top"]: top.append(r)
        list(pool.map(reaction, [r for r in top if r["platform"] == "youtube"]))
    for r in top:
        if r.get("likes") is None and r.get("comments") is None: r["real"] = None
        else: r["real"] = (r.get("likes") or 0) / r["views"] >= c["min_like_rate"] or (r.get("comments") or 0) >= c["min_comments"]
    seen_file = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "seen.json")
    seen = json.load(open(seen_file)) if os.path.exists(seen_file) else {}
    today = dt.date.today(); cut = str(today - dt.timedelta(c["fresh_days"]))
    for r in top: r["old"] = bool(r.get("date")) and r["date"] < cut; r["new"] = r["id"] not in seen
    top.sort(key=lambda r: (r["real"] is not True, r["old"], -r["ratio"]))
    fixed = {h.lstrip("@").lower() for p in ("youtube", "tiktok") for h in json.load(open(sys.argv[1])).get(p, [])}; new = []
    for r in top:  # two or more breakouts of its own, people reacted, recent: worth watching every day
        h = r["who"].lstrip("@")
        if r["real"] and not r["old"] and r["hits"] >= 2 and h.lower() not in fixed:
            if h not in learned[r["platform"]]: new.append(f"{r['platform']}:{h}")
            learned[r["platform"]][h] = max(learned[r["platform"]].get(h, ""), r.get("date") or str(today))  # the day of its last breakout
    for p in ("youtube", "tiktok"): learned[p] = dict(sorted(((h, d) for h, d in learned[p].items() if d >= str(today - dt.timedelta(c["learn_days"]))), key=lambda x: x[1], reverse=True)[:c["learn_max"]])
    if "--save" in sys.argv: json.dump(learned, open(learned_file, "w"), indent=1)
    print("new accounts to watch:", ", ".join(new) or "none")
    if "--save" in sys.argv: json.dump({**{r["id"]: str(today) for r in top}, **seen}, open(seen_file, "w"), indent=0)
    found = dict(date=str(dt.date.today()), creators=len(who), small=len(small), unread=sum(f is None for _, f in pages), outliers=len(rows), empty_tags=empty, on_topic=len(on), tag_yield=tag_yield, seconds=round(time.time() - t0, 1), config=c, top=top)
    json.dump(found, open(f"{folder}/formats.json", "w"), ensure_ascii=False, indent=1)
    say = {True: "real", False: "pushed?", None: "not read"}
    lines = [f"# {found['date']}: {len(small)} small creators, {len(rows)} breakouts, {len(top)} checked", "", "| video | views | usual | × | likes | comments | secs | date | hits | | |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    lines += [f"| [{r['who']}: {re.sub(r'[|\\[\\]]', ' ', r['title'])[:70]}]({r['url']}) | {r['views']:,} | {r['base']:,} | {r['ratio']} | {r.get('likes') or ''} | {r.get('comments') if r.get('comments') is not None else ''} | {r.get('secs') or ''} | {r.get('date') or ''} | {r['hits']} | {say[r['real']]} | {'old' if r['old'] else ''}{' new' if r['new'] else ''} |" for r in top]
    open(f"{folder}/formats.md", "w").write("\n".join(lines) + "\n")
    print({k: found[k] for k in ("creators", "on_topic", "small", "unread", "outliers", "empty_tags", "tag_yield", "seconds")}, "real:", sum(r["real"] is True for r in top), "of", len(top))

if __name__ == "__main__": main()
