---
name: ai-video
description: Make short social videos (TikTok, Reels, YouTube Shorts, 小红书, 抖音) with AI video tools such as Seedance / 即梦, Kling, Veo or Sora, from a reference clip or an idea to a finished, branded file, then run a retro that improves this skill. Use when someone shares a reference video to remake, asks for a product clip, a viral or TikTok-style video, asks to review or 复盘 a finished AI video, or gives feedback on one.
---

# AI short video: the engineering flow

Goal: an approved clip in the fewest review rounds, the fewest credits and the least waiting. The reviewer should look twice: once at stills, once at the finished clip.

**Start here.** If `brand/brand.json` does not exist next to this file, run onboarding first (`ONBOARDING.md`). Then read, every time:
- `brand/brand.md`: who reviews and in what language, the audience, brand and text rules, defaults, where clip folders go.
- `brand/lessons.md`: what went wrong in past clips and why.
- `brand/formats.md`: past clips and their reusable code (a catalog, not a rulebook).
- `references/hooks.md`: why viewers stop or scroll; fill its hook card for every clip.
- `references/jimeng.md`: browser notes for 即梦 / Seedance (similar traps exist in other tools).

## The one principle: AI for life, code for exactness
AI is good at what must look alive: a person moving, light, a crash, a squeeze. It is bad at exactness: product shapes drift, logos and lettering break, counts change, timing is loose, and every fix costs a new generation and a wait in a queue.
So split every clip into two layers before making anything:
- **AI layer**: only what must move or look real. Keep it small: one locked take beats several shots; a plate (the scene with the hand, no products) beats a full scene.
- **Code layer**: everything that must be exact or may change after feedback: product identity, names, text, logo, cut times, counts, layout, sound, end card. Changes here cost nothing and take seconds.
The more that sits in the code layer, the cheaper each round. Clips built as plate + code went through many rounds for free; clips that were all AI paid for whole new videos to fix one detail.

## Flow
### 0. No reference yet? Find one
`METHOD.md` has the way to find and judge one: small accounts where a clip got at least 5 times the usual views, the five-line breakdown (hook, beats, odd thing, payoff, reason to share) and the three gates (new, clear, doable). Compare with `brand/formats.md`: an old structure with another product is a repeat. For clips every day without anyone watching, set up the loop in `daily/` of the public repo (`daily/ONBOARDING.md`).

### 1. Break the reference down (no generation yet)
- Contact sheets: `scripts/sheet.sh <video> <out.jpg> [start] [seconds] [fps]`, whole clip at 2 fps, key moments at 5 fps or more. If a link cannot be read, ask for a screen recording.
- Write a shot list: camera (locked or moving), what moves, what changes per beat, where text sits, timing of each beat, the hook in the first 2 s and the payoff at the end (`hooks.md`).
- Name the one odd thing the idea hangs on, and keep it odd in your version.
- Fit check: write why a viewer understands the reference (what its object or action means to everyone) and whether your product carries that meaning. A famous-brand shopping bag is wanted on sight; a food-shaped toy on a seat reads as someone's lunch. If the meaning does not carry over, change the object's role or pick another reference before making anything.
- A remake keeps every beat of the reference in order and swaps only the person and the product. Improvements are options shown beside the faithful version, never quiet replacements.
- Does the clip need a video model at all? If the camera is locked and every beat is only a swap, a cut or a light change, make it from stills plus code: no queue, no drift, every change free. Three clips made this way were all approved, the last two at first view and made together in about 20 minutes. A hand that comes in from the frame edge and only points or taps can be one still pose moved in code.
- A deformation is not a swap: a squeeze, pour, tear or melt seen close up needs one continuous take, filmed or generated. Stills cut together read as fake however good each one is. Look first for a take already approved in an earlier clip; reusing it costs nothing.
- A person on screen is one piece: never cut a visible person's hand, arm or head into its own layer, not even for a depth effect. The moment it moves it slides off the body and reads as severed. If a person must move inside a coded scene (a photo, a screen, a card), put a short whole-frame video there and let code move only the frame around it.
- Decide per element: AI layer or code layer. Write the split down; it decides the plan. Copy its beats, never its people, footage or brand.

### 2. Ask once
One message, only what is unknown, each with a recommended answer: products, setting, face or no face, packaging, names/captions, credit cap, whether downloads are approved. Defaults come from `brand/brand.md`.
If the reviewer says to deliver without review, skip the asking, not the gates: do every check below yourself, and say in the delivery what you added to the reference and what you could not check.

### 3. Lock the look on stills (the cheapest gate)
- A still costs little and takes minutes; a video costs a queue wait and real credits. Fix person, light, layout, product shape and text placement here. Show one still with the person before making the rest, and no video before the reviewer has seen it.
- Use real product photos as references. Change one thing at a time: base still as image 1, product photo as image 2, "change only one thing" plus everything that must stay. Put the first still beside the real photo at the same size and compare the material (shine, softness, grain, how much light comes through), not only the shape: with a wrong material, every later fix to the motion still looks fake.
- Products in a lit scene: pasted studio cut-outs look flat and float. Have the tool draw each product into the approved plate's light, then cut it out (`scripts/subject_mask.swift`) and take its shadow as still ÷ plate brightness.
- Two states of one scene (lamp on and off, with and without the hand): make one still, then have the tool edit that same still with one named change. Such pairs can line up within 0.3 px, and then every state between them is code: dark + mask × (lit − dark), or the hand and its shadow from still ÷ empty plate. To cut a hand off paper use the red/blue ratio; plain difference also takes the shaded paper.
- Ask for blank labels and put the real artwork on in code (`scripts/art_on_blank.py`).
- Mock the on-screen text on a still, first the frame with the most on it (all names at once); "too small" and "wrong place" get caught for free there.

### 4. Generate, in an order that hides waiting
- Show the prompt and the hook card; wait for a go unless already given. Spend only inside the credit cap; read the price right before clicking. Never cancel a job you did not start.
- Free queues often run one job per account, shared with other sessions. Submit the job that blocks the most work first (usually the video, as soon as its plate is approved), and make stills, code and tests while it runs.
- Several jobs in a one-at-a-time queue add up. Before the first one, tell the reviewer jobs × wait and the paid price for the same jobs, and let them choose then, not halfway.
- Download originals early, never page previews. Keep raw files untouched in `dl/`.
- One bad shot in a good clip: redo only that shot, not the whole clip.
- For a shot-for-shot remake the reference clip can go in as the tool's video reference: crop off its captions and watermarks first. Its logos and lettering leak onto your labels, so check every label.

### 5. Build the clip as a script, not by hand
- One folder per clip (location in `brand/brand.md`): `dl/` raw, `stills/`, `tools/` code, `work/` scratch, `page/` review page, `status.md` log (decisions, the reviewer's words, what is next).
- One command re-renders the whole clip from raw files plus a few parameters (cut times, names, colours, layout). A feedback round is then a number changed and a re-run. Keep the previous build script when a round changes it.
- Check the real frame rate first: some tools label downloads 60 fps but hold 24 real frames a second.
- Work at the video's own size; check one frame (`--still`) before rendering everything.

### 6. Measure, do not eyeball
Contact sheets show shapes, not timing or energy. Measure:
- **Timing**: cuts on a tap, press or beat land on the contact frame: `scripts/press_frames.py`, then check on a strip of crops. Sound hits go on the same frame. Cut times picked by eye miss the beat. For original music keep all times in one file on a beat grid (120 bpm = 15 frames at 30 fps) that picture and sound both import (`scripts/soundkit.py`). Whatever causes a cut rests, then moves in the last 0.15 s before it; moving all the way through makes the cut look late.
- **Energy**: `scripts/motion.py <reference> <ours>`; the climax must be the most moving moment; no cut may leave the place or repeat an action. A weak hit: `scripts/impact_ramp.py`. Run it on the product part alone too. It measures movement, not realism: a jumpy fake squeeze scores high.
- **Alignment**: measure the shift between stills or plates (phase correlation) before compositing or differencing. Separate generations are a few pixels off and need registering; a one-change edit is often exact.
- **Loudness**: about -14 LUFS, set by measurement (`scripts/loudness.py`; one loudnorm pass lands short on peaky sound). You cannot hear the clip: say so, and have the reviewer listen.

### 7. Check before the reviewer sees it
- [ ] A stranger can tell what happens and why from the pictures; the hook starts by about 1 s, reads with the sound off, and the ending answers it
- [ ] Every product: right count, shape, material (beside the real photo), details, real-size ratio, packaging as agreed
- [ ] Light: composited things carry the scene's light and their own shadow; nothing floats
- [ ] Physics: cause and direction of any hit, fall or throw visible in frame; nothing between a flying thing and the lens; every hand joins an arm and a body from the first frame it shows; lids and doors turn on their hinge and nothing grows or bends in a fast move (look at every frame of it: an 8 fps sheet hides a 0.3 s morph)
- [ ] Brand name and logo: zoom on every lid, sticker, seal, every 5th frame where it moves; misspelled or broken is a must-fix
- [ ] Text: brand fonts, large, next to what it names, readable at phone size; the AI wrote none of it
- [ ] Cuts and sound on measured frames; motion check passed
- [ ] End card checked at full size
- [ ] Phone view: look at it about 390 px wide
- [ ] Whole clip sheet at 2.5 fps, close-ups at 6 fps, ending at full size next to the references

### 8. Show the reviewer
A private page with the clip in it (local paths are not visible to them), updated in place each round: what works, what is wrong split into must-fix and acceptable, credits used, whether the sound was heard. Send or upload files only when asked.

### 9. Retro, every time (approved, dropped, or results came in)
1. Entry at the top of `brand/lessons.md` (template there): rounds, credits, time, each round's cause, the earliest step that could have caught it, the reviewer's own words.
2. Turn each cause into a general rule in this flow: a step, a measurement or a checklist line that applies to any format. Brand-specific rulings go to `brand/brand.md`, format notes to `brand/formats.md`. Rewrite or merge rather than add; delete rules proved wrong; the checklist stays at 10 lines.
3. A rule needs evidence: one bad result is a note; twice, or the reviewer's direct ruling, makes it a rule. Mark guesses as unverified. A one-clip exception stays with that clip.
4. Reusable code goes to `scripts/` with a usage line; clip-only code stays in the clip folder with a line in `brand/formats.md`.
5. Post numbers (3-second hold, completion, shares, visits) go into the entry and `brand/formats.md`; only numbers decide which format to repeat.
6. Tell the reviewer in three lines: what we learned, what changed, what to try next.

## Details that cost rounds
**Product fidelity**
- AI redraws drift: check shape, details and size on every still and on video frames. Video models follow a reference still loosely (30% size changes happen).
- A prompt saying "no text anywhere" also wipes your own sticker or label: name what must stay.

**Continuity**
- Jumps between takes hide under a cut on an action (contact to contact) or a change of framing. A join at the same framing on a held moment shows every drift, face or background, as a glitch.
- Shots from different generations differ in colour and sharpness: give the whole clip one grade and grain in code (unverified).
- Use a locked camera whenever the idea allows; it makes compositing, holds and repairs possible.

**When the feedback is about meaning or realism**
- "Makes no sense" or "weird" is not fixed by captions or extra shots. Go back to step 1 with two or three other ideas on stills; after two rounds on the same problem, offer to drop the clip.
- "Not real" twice on the same part: stop adjusting what you changed last and check what all the rounds share: the material, the subject or the method.

**What to make next**
- Ask the reviewer whether they want series or variety, and write it in `brand/brand.md`. Series: repeat a working format about three times with new products. Variety: every clip gets its own structure. Either way, post: without numbers you cannot tell which format works. Mix in real footage, which shows the true feel.

**Cost and time**
- Free queue first; it can vanish for a while and come back. Paid only inside the cap.
- A repair shot beats a full redo. A code fix beats any generation.

**Posting**
- Turn on the platform's AI-content label; downloaded files carry no visible mark. AI-made product behaviour is not proof of the real product: keep it off product pages.

## Toolbox (`scripts/`, Python 3 + Pillow + NumPy + ffmpeg; Swift tools need macOS)
Look: `sheet.sh` contact sheets · `motion.py` energy vs reference · `press_frames.py` contact frames.
Text: `sitefont.py` brand fonts via headless Chrome (`textmask.swift` without a browser) · `add_names.py` · `add_captions.py` · `add_lens_text.py` · `word_swap.py`.
Repair: `lid_print.py` puts real artwork on a moving lid or panel · `label_track.py` the same for an oval or round sticker on a moving bag or cup (needs OpenCV) · `hinge_redraw.py` redraws a lid closing on its hinge where the AI slid or bent it · `impact_ramp.py` speed ramp, blur, shake, thump.
Composite: `subject_mask.swift` product mask with macOS Vision · `art_on_blank.py` real artwork on a blank label in a still (needs OpenCV).
Sound: `soundkit.py` original music, clicks and taps on the cut times (needs a soundfont; see its header).
Finish: `add_endcard.py` logo and address on the brand background · `loudness.py` sets the loudness by measurement.
Browser: `jimeng_page.js` upload and paste helpers for 即梦.
Brand settings for all of these: `brand/brand.json` (`scripts/brand.py`).
