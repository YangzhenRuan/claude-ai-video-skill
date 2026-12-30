# Claude AI Video Skill — AI short video & product ad workflow for Claude Code

English | [简体中文](README.zh-CN.md)

A [Claude Code](https://claude.com/claude-code) skill (also usable as an Agent Skill in other assistants) that turns an AI coding agent into a careful short-video producer: from a reference clip or an idea to a finished, branded TikTok / Reels / Shorts / 小红书 / 抖音 video made with AI video generators such as **Seedance / 即梦 (Jimeng)**, Kling, Veo, Sora or Runway, plus a retro after every clip that makes the next one faster.

It is not a prompt collection. It is an **engineering workflow**: how to split a clip so feedback rounds cost nothing, where to put cheap gates, how to order jobs around slow generation queues, what to measure instead of eyeballing, and a 10-line checklist that catches what reviewers would otherwise send back.

## The core idea: AI for life, code for exactness
AI video is great at things that must look alive (people, light, crashes, squeezes) and bad at exactness: product shapes drift, logos break, counts change, timing is loose, and every fix is another paid generation. So every clip is split into:
- an **AI layer**, as small as possible (one locked take, or a plate with no products), and
- a **code layer** for everything that must be exact or may change after feedback: product identity, names, captions, logo, cut times, layout, sound, end card.

Changes in the code layer cost 0 credits and seconds. In practice, clips built this way went through many review rounds for free, while all-AI clips paid for whole new videos to fix one detail.

## What's inside
| Path | What it is |
|---|---|
| `SKILL.md` | The flow: break down the reference → ask once → lock the look on stills → generate in queue-aware order → build as a script → measure → checklist → review page → retro |
| `ONBOARDING.md` | First-run interview that creates your private `brand/` profile (rules, fonts, logo, defaults) |
| `references/hooks.md` | Why viewers stop scrolling: research-backed hook types and a hook card to fill per clip (EN/中文) |
| `references/jimeng.md` | Hard-won browser notes for 即梦 / Seedance (free queue, prices, uploads, originals vs previews) |
| `scripts/` | Python/ffmpeg/Swift tools: contact sheets, motion-energy comparison, press/beat frame detection, brand-font text rendering, product names and captions, end card, logo-on-lid repair, artwork on moving stickers, artwork on blank labels, original music and clicks on the beat grid, impact speed ramps, macOS Vision product masks |
| `brand.example/` | Template for the brand profile |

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

## License
MIT — see [LICENSE](LICENSE). Bring your own fonts and logo; nothing brand-specific ships with the skill.

Keywords: claude code skill, agent skills, ai video generation, seedance, jimeng, 即梦, kling, sora, veo, tiktok video, reels, shorts, product video, ai ads, ugc, short video workflow, video automation, ffmpeg.
