# Claude AI Video Skill: find viral short videos, remake the format for your product

English | [简体中文](README.zh-CN.md)

![Example: nine clips of a small account with about 3,000 views each, one with 2.6 million: that one is worth learning from](assets/hero.png)

A free, open-source [Claude Code](https://claude.com/claude-code) skill (it also works in other assistants that support Agent Skills) for making **TikTok, Instagram Reels, YouTube Shorts, 小红书 and 抖音 videos** for a product or a small shop. It finds formats that went viral on small accounts, breaks down why they worked, and remakes the logic with your own product: from a reference clip or an idea to a finished, branded video. Pictures come from still images plus code, or from AI video generators such as **Seedance / 即梦 (Jimeng)**, Kling, Veo, Sora or Runway. Every clip ends with a retro that makes the next one better, and an optional daily loop does all of it on a schedule.

<img src="assets/example.gif" width="280" align="right" alt="A sundae is built scoop by scoop, the caption says do not eat this, a match lights the cherry stem: it is a candle">

**What it makes.** The clip on the right is the worked example from [METHOD.md](METHOD.md), for a made-up candle shop: eleven still pictures and one script, no video model, no paid generation, music and sounds written in code. [Watch it with sound](assets/example.mp4).

**Install in one line, then ask Claude for a clip:**
```bash
git clone https://github.com/YangzhenRuan/claude-ai-video-skill.git && ./claude-ai-video-skill/install.sh
```
Built and used with Claude Opus 5.5 and Claude Opus 5.6 in Claude Code; the example was made with Opus 5.6 and Codex image generation.

It is not a prompt collection. It is an **engineering workflow**: how to split a clip so feedback rounds cost nothing, where to put cheap gates, how to order jobs around slow generation queues, what to measure instead of eyeballing, and a 10-line checklist that catches what reviewers would otherwise send back.

## Start with the method
**[METHOD.md](METHOD.md)** explains the whole way of working in plain words: find small accounts where one clip broke out, break down why in five lines, remake the logic with your product, have someone else check it, and turn feedback into rules. With an example from start to finish and templates to copy. Three ways to use it:
1. **Only the method**, with any AI chat, nothing to install.
2. **The skill**: one reference in, one clip out.
3. **[The daily loop](daily/README.md)**: it finds, makes and checks two clips a day, mails them to you and learns from your replies.

## The core idea: AI for life, code for exactness
AI video is great at things that must look alive (people, light, crashes, squeezes) and bad at exactness: product shapes drift, logos break, counts change, timing is loose, and every fix is another paid generation. So every clip is split into:
- an **AI layer**, as small as possible (one locked take, or a plate with no products), and
- a **code layer** for everything that must be exact or may change after feedback: product identity, names, captions, logo, cut times, layout, sound, end card.

Changes in the code layer cost 0 credits and seconds. In practice, clips built this way went through many review rounds for free, while all-AI clips paid for whole new videos to fix one detail.

## What's inside
| Path | What it is |
|---|---|
| `METHOD.md` | The method in plain words, for people |
| `SKILL.md` | The flow: break down the reference → ask once → lock the look on stills → generate in queue-aware order → build as a script → measure → checklist → review page → retro |
| `ONBOARDING.md` | First-run interview that creates your private `brand/` profile (rules, fonts, logo, defaults) |
| `references/hooks.md` | Why viewers stop scrolling: research-backed hook types and a hook card to fill per clip (EN/中文) |
| `references/jimeng.md` | Hard-won browser notes for 即梦 / Seedance (free queue, prices, uploads, originals vs previews) |
| `scripts/` | Python/ffmpeg/Swift tools: contact sheets, motion-energy comparison, press/beat frame detection, brand-font text rendering, product names and captions, end card, logo-on-lid repair, artwork on moving stickers, artwork on blank labels, original music and clicks on the beat grid, impact speed ramps, macOS Vision product masks |
| `brand.example/` | Template for the brand profile |
| [`daily/`](daily/README.md) | Optional: the unattended daily loop. Finds formats that broke out on small accounts, makes two clips, has them checked, mails them, and turns your reply into rules |

## Install
```bash
git clone https://github.com/YangzhenRuan/claude-ai-video-skill.git
cd claude-ai-video-skill
./install.sh                     # → ~/.claude/skills/ai-video
# or for one project:
./install.sh ./my-project/.claude/skills/ai-video
```
Then ask Claude: *"Set up the ai-video skill for my brand"* — it runs `ONBOARDING.md`, interviews you once and writes `brand/`.

Already have a private brand pack (rules, lessons, logo, fonts)? Link it instead of onboarding:
```bash
./install.sh <skill folder> --profile <brand pack folder>   # brand/ becomes a link to your pack
```
Retros then write lessons straight into your pack, which you can keep in its own private repo. Updating later: `git pull && ./install.sh <same folder>`; your `brand/` is kept and local edits are backed up.

**Requirements:** ffmpeg, Python 3 with Pillow and NumPy; Google Chrome (headless) for brand-font text, or macOS with `swiftc` for the browser-free renderer; macOS for the Vision product-mask tool. The 即梦 notes assume a browser-automation tool (e.g. Claude in Chrome).

## Typical use
- *"Remake this TikTok for our product: <link>"*
- *"Make a 10-second product video where each bell tap swaps the product."*
- *"Review this AI video before I post it."* / *"复盘一下这条视频"*

## Principles the skill enforces
- Stills before video; no video credits before the reviewer has seen a still with the person.
- Cut on measured contact frames, never by eye; sound on the same frame.
- The AI writes no text; all on-screen text is added in post, large and next to what it names.
- A broken brand name is always a must-fix.
- Turn on the platform's AI-content label when posting; AI footage is not proof of how a real product feels.

## Questions people ask
**How do I make TikTok videos with Claude Code?** Install the skill, give Claude a reference link or an idea and your product photos, and approve one still before the clip is made. See [Install](#install) and [Typical use](#typical-use).

**How do I find viral video formats worth copying?** Look at small accounts, not big ones: a clip with many times the views that account usually gets shows a format that works without followers. The numbers to use are in [METHOD.md](METHOD.md); [`find_formats.py`](daily/find_formats.py) does the arithmetic for YouTube Shorts and TikTok.

**Can I make AI product videos without a video generator?** Yes. When the camera stays still and each beat only swaps something, still images plus code make the whole clip, and every correction is free.

**Can it run every day by itself?** Yes, with the [daily loop](daily/README.md): it researches, makes and checks two clips and mails them to you. It does not post; a person has the last look.

**Is remaking a viral video copying?** The skill takes structure and logic only. Footage, music, people, brands and words are your own.

**Do clips made this way go viral?** Not known yet. They pass a strict reviewer; view numbers are still being collected. Please share yours in an issue.

## License
MIT — see [LICENSE](LICENSE). Bring your own fonts and logo; nothing brand-specific ships with the skill.
