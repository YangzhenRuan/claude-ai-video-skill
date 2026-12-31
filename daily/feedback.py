#!/usr/bin/env python3
"""Collect the reviewer's replies to the daily mails, so the next run can learn from them.
Reads only mail threads this job started (ids kept in <send root>/<day>/), only messages from the reviewer's own address that the mail provider
marked as authentic, each once. New replies are added to <feedback folder>/new.md.
usage: feedback.py <send root> <feedback folder> <mailbox> <reviewer address>      (tests: GOG=<stub command>)"""
import base64, datetime as dt, email.utils, html, json, os, pathlib, re, subprocess, sys

def text(part):
    """The plain text of a message; HTML only when there is no plain part."""
    found = {}
    def walk(p):
        data = (p.get("body") or {}).get("data")
        if data and p.get("mimeType", "").startswith("text/"): found.setdefault(p["mimeType"], base64.urlsafe_b64decode(data + "=" * (-len(data) % 4)).decode("utf-8", "replace"))
        for q in p.get("parts") or []: walk(q)
    walk(part)
    return found.get("text/plain") or html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"(?i)<br[^>]*>|</(p|div)>", "\n", re.split(r'(?i)<div class="gmail_quote', found.get("text/html", ""))[0])))

def proven(verdict, address):
    """The receiving server says the mail really comes from this address's domain; a signature of some other domain does not count."""
    return "dmarc=pass" in verdict or bool(re.search(r"dkim=pass[^;]*header\.[di]=(?:\S*@)?" + re.escape(address.split("@")[-1]) + r"(?![\w.-])", verdict))

def own_words(body):
    """Drop the quoted mail below the reply."""
    out = []
    for line in body.replace("\r", "").split("\n"):
        if re.match(r"\s*(On .{5,120}(wrote:|$)|在 ?.{5,120}写道[::：]|.{0,80}于.{5,80}写道[::：]|-{3,} ?(Original|原始|Forwarded)|发件人[:：]|From: )", line): break
        if not line.startswith(">"): out.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()

def main():
    root, folder, mailbox, reviewer = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3], sys.argv[4].lower(); folder.mkdir(parents=True, exist_ok=True)
    seen_file = folder / "seen.txt"; seen = set(seen_file.read_text().split()) if seen_file.exists() else set(); got = 0; failed = 0
    oldest = str(dt.date.today() - dt.timedelta(21))
    for day in sorted(root.glob("20*")):
        if day.name < oldest: continue
        for thread in sorted({t for n in (".sent", ".mailed") if (day / n).exists() for t in re.findall(r"thread_id\s+(\w+)", (day / n).read_text())}):
            r = subprocess.run([os.environ.get("GOG", "gog"), "gmail", "thread", "get", thread, "--account", mailbox, "--no-input", "--json"], capture_output=True, text=True, timeout=60)
            try: messages = json.loads(r.stdout)["thread"]["messages"]
            except Exception: failed += 1; print("thread not read:", thread, r.stderr.strip()[:120]); continue
            for m in messages:
                h = {}
                for x in m["payload"]["headers"]: h.setdefault(x["name"].lower(), x["value"])  # the first one wins: the receiving server puts its own verdict on top
                if email.utils.parseaddr(h.get("from", ""))[1].lower() != reviewer or m["id"] in seen: continue
                if not proven(h.get("authentication-results", ""), reviewer): print("ignored, sender not proven:", m["id"]); continue
                words = own_words(text(m["payload"])); seen.add(m["id"])
                if not words: continue
                when = dt.datetime.fromtimestamp(int(m["internalDate"]) / 1000).strftime("%Y-%m-%d %H:%M"); got += 1
                with open(folder / "new.md", "a") as f: f.write(f"### Mail reply, {when}, about the clips of {day.name} ({h.get('subject', '')})\n\n{words[:4000]}\n\n")
    seen_file.write_text("\n".join(sorted(seen)) + "\n"); print(f"feedback: {got} new" + (f", {failed} threads not read" if failed else ""))
    sys.exit(1 if failed else 0)
main()
