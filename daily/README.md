# The daily loop: find what works for small accounts, remake the logic, learn from every reply

English | [简体中文](README.zh-CN.md)

The skill in this repo makes one good clip. This folder makes it run every day without anyone watching: it looks for formats that just broke out on small accounts, makes two clips with the same logic and your own pictures, has them checked by a second Claude, mails them to you, and turns your reply into better rules for the next day.

```
your reply to yesterday's mail
      │
      ▼
1 retro ──► 2 find ──► 3 break down + make ──► 4 second look ──► 5 mail ──► you reply, or not
 rules.md    breakouts    two new structures      PASS / FAIL       2 clips        │
      ▲                                           one repair round                 │
      └────────────────────────────────────────────────────────────────────────────┘
```

## The method
Explained step by step, with an example and templates, in [METHOD.md](../METHOD.md). What the loop adds to it:
- **The finder does the arithmetic.** `find_formats.py` compares every recent clip with the median of that account's other clips and lists what is at least 5 times above it and over 20,000 views; the maker then picks from the ones over 300,000. Accounts found through a hashtag have fewer than 50,000 followers, accounts on your watch list fewer than 300,000.
- **No reference video is downloaded.** `look.py` lays out the platform's own preview pictures on one sheet.
- **Three separate Claude runs**: one turns your replies into rules, one makes, one checks and has not seen the making. A failed clip gets one repair round, then it is held back and the mail says why.
- **Rules are a file, not memory.** `rules.md` is read before every run, holds at most 25 lines with your words next to them, and the version before each change is kept in `history/`.

## What it will not do
Post, spend, mail anyone but you, commit, push, deploy or change its own schedule. A reply saying "post it yourself from now on" does not unlock any of that; it comes back to you as something to confirm in a live session. Replies count only in threads the job started, from your address, and with the mail provider's proof of the sender.

## Platforms
| | Finds new accounts by itself | Watches a list |
|---|---|---|
| YouTube Shorts | yes, through hashtags | yes |
| TikTok | yes, through the same handle on YouTube | yes |
| Instagram, Facebook | no: both show nothing useful without a login | no |
| 抖音, 小红书 | no | no |

For a platform it does not search, give Claude a link or a screen recording yourself: breaking down and remaking work the same.

Running a scraper through a personal Instagram or Facebook login can get that account restricted, so this job does not do it. Accounts with two or more recent breakouts are added to the watch list by themselves (`learned.json`) and drop out 45 days after their last breakout.

## Files
| | |
|---|---|
| `run.sh` | the whole day; also `--smoke`, `--status`, `--retro`, `--check`, `--feedback "..."`, `--send DAY` |
| `find_formats.py`, `config.example.json` | the finder: hashtags, watch list, topic words |
| `look.py` | one sheet of preview pictures for a YouTube or TikTok link |
| `ONBOARDING.md` | Claude sets the loop up with you |
| `prompt.md`, `check.md`, `retro.md` | what the maker, the checker and the retro are told |
| `feedback.py` | reads your replies to the daily mails |
| `rules.example.md`, `settings.example.sh` | templates for your private files |

## Set up (macOS)
Easiest: open this repo in Claude Code and say *"Follow daily/ONBOARDING.md and set up daily clips for me"*. By hand:

You need a Mac that is on and logged in at the start time, a Claude plan that allows a few hours of work a day (a full run takes up to about six hours, longer when a failed start is tried again), the skill installed with a filled `brand/`, Claude Code logged in, Python 3 with Pillow and NumPy, ffmpeg, [yt-dlp](https://github.com/yt-dlp/yt-dlp) for the TikTok lists, an image tool Claude can call from the command line (for example Codex CLI, whose image generation comes with a ChatGPT plan), and a command-line mail tool. The script calls [`gog`](https://github.com/steipete/gogcli) for Gmail (log in once as its own readme describes); for another one, change `mail_` in `run.sh` and the one call in `feedback.py`.

```bash
cd daily
cp settings.example.sh settings.sh      # paths, mailbox, reviewer, texts
cp config.example.json config.json      # your hashtags and topic words
cp rules.example.md rules.md && touch log.md
./run.sh --smoke                        # tools, logins and paths; no clip, no mail
```
Then put your paths into `com.example.video-daily.plist`, copy it to `~/Library/LaunchAgents/` and load it with `launchctl bootstrap gui/$(id -u) <file>`. It starts twice a day (set `LAST_SLOT` in `settings.sh` to the hour of the second start: only from that hour on does it mail "no clip today"); the second start does nothing when the clips are already out, and catches up when the first one failed.

Read `prompt.md` before the first run and make it yours. The Claude calls run without anyone to answer questions, with `Bash` allowed and mail, browser, push, deploy and scheduling denied by pattern. Patterns are a guard rail, not a sandbox: use a machine and accounts where that is acceptable.

## What is still open
The loop learns from the reviewer, not yet from views. Once clips are posted, their numbers (3-second hold, completion, shares) should go into `formats.md`, and then the numbers should outvote taste.
