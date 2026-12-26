# Onboarding / 上手

The skill keeps everything about one brand in `brand/` next to `SKILL.md`: rules, past lessons, the formats made so far, the logo and fonts. The public skill ships without it. Onboarding creates it once; after that every clip reads it and every retro writes back to it.

Two ways in:
- **New brand**: follow the steps below; the assistant interviews you and writes `brand/`.
- **Existing profile** (a team's private brand pack, kept in its own repo or folder): `./install.sh <skill folder> --profile <profile folder>`. The installer links `brand/` to that folder, so lessons written in retros land in the pack itself, and the pack can be versioned and shared privately.

## Steps for the assistant
1. **Check tools.** `ffmpeg`, `python3` with Pillow and NumPy. Text needs Google Chrome (headless) or, on macOS, `swiftc -O -o textmask scripts/textmask.swift` and `SITEFONT_TEXTMASK=<path to textmask>`. Product masks need macOS (`scripts/subject_mask.swift`). Report anything missing; do not install without asking.
2. **Ask once.** One message, each question with a suggested answer, skip what is already known:
   - Brand name and website; who approves clips and in which language; how to show work (private page, folder, chat).
   - The customer, and what anyone on screen should look like; whether faces may show.
   - How products appear (packaging, grouping by category or colour); where product photos and real sizes are.
   - Logo file (transparent PNG); headline and body font files; end-card background and text colours, and colours to avoid.
   - Video tool and model, default setting or city, credit cap per clip, whether downloads need asking.
   - Where clip folders go; platforms; anything never to show or say.
3. **Write the profile.** Copy `brand.example/` to `brand/`. Fill `brand/brand.md` with the answers, each rule marked with who decided it and the date. Fill `brand/brand.json` (paths relative to `brand/`) and copy the logo and fonts into `brand/assets/`. Leave `lessons.md` and `formats.md` as templates.
4. **Prove it works.** Render one test name and one end card:
   `python3 scripts/sitefont.py '[["Hello",1,"serif"],["small line",0.3,"sans"]]' /tmp/font-test.png`
   `ffmpeg -f lavfi -i color=c=gray:s=720x1280:d=1 -pix_fmt yuv420p /tmp/blank.mp4 && python3 scripts/add_endcard.py /tmp/blank.mp4 /tmp/endcard-test.mp4`
   Look at both at full size and show them to the reviewer: wrong font, logo cut off or wrong colours are fixed now, not in the first clip.
5. **Keep it private.** `brand/` is in `.gitignore`. If the team wants the profile versioned, move it to its own private repo and reinstall with `--profile`.

## Updating the skill later
Pull the public repo and run `./install.sh <skill folder>` again. The installer replaces the flow, references and scripts, keeps `brand/`, and saves any local edits it would overwrite to `.local-changes-<date>/` so nothing is lost. General improvements found in retros are worth sending upstream as a pull request; brand-specific ones stay in `brand/`.
