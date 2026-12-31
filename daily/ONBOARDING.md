# Set up the daily loop / 设置每天自动出片

For the assistant. The person said something like "set up daily clips for me". Work through this in order, in their language, and explain each result in plain words. Read `METHOD.md` in the repo first: it is what this loop does.

**Before you start.** The loop needs a brand profile and some taste to work from. If the ai-video skill has no `brand/`, run the main `ONBOARDING.md` first. If fewer than two clips were ever made and approved with it, say so and suggest making those first.

## 1. Check the machine
macOS, `claude`, `python3` with Pillow and NumPy, `ffmpeg`, `yt-dlp`, a mail tool (`gog` by default), and an image tool that works from the command line. List what is missing with the install command, and let the person decide. Logins are theirs to do.

## 2. Ask once
One message, each question with a suggested answer, skipping what the brand profile already says:
- What do buyers search for or watch? (10 to 16 hashtags, and 10 to 20 words that show a title is about this subject)
- Which small accounts in this field do they already like? Any to never show?
- Who reviews, at which address, and which mailbox sends? A separate sending mailbox is best: replies are read there.
- When should clips arrive? (a run takes up to about six hours; plan a second start later that morning and put its hour into `LAST_SLOT`)
- Which image tool? It must be covered by a plan they already pay for: the loop is told to spend nothing. A tool that charges per picture means changing the Limits in `prompt.md`, with a daily cap the person names.
- What must never be shown or said?

## 3. Write the private files
`settings.sh` from `settings.example.sh`, `config.json` from `config.example.json`, `rules.md` from `rules.example.md` with any taste they already stated (their words, the date), and an empty `log.md`. All are in `.gitignore`. Then go through `prompt.md` with them and adapt section 1 and 2: the image tool's command, folders, house rules that broke clips before.

## 4. Try the finder
`python3 find_formats.py config.json runs/test`. Open `runs/test/formats.md` together. Fewer than ten small accounts on the subject: change hashtags or topic words and run again. Look at the top five with `look.py` and ask whether their buyers would watch these.

## 5. Try every part, then one full day
1. `./run.sh --smoke`: tools, logins and paths; each line must be fine. It makes no clip, sends no mail and does not test the making itself.
2. `DAY_NAME=$(date +%F)-test ./run.sh`: a real day, hours long, ending with a mail. Ask before starting it: it uses their AI quota and mails the reviewer.
3. Have the reviewer reply to that mail with one sentence, then `./run.sh --retro`. `rules.md` must show the sentence, and the retro must say what it changed.

## 6. Schedule it
Only after step 5 worked and the person says yes. Fill in `com.example.video-daily.plist` (label as in `settings.sh`, path, log), copy it to `~/Library/LaunchAgents/`, load it, and show the next start time. A scheduled run has less access than a terminal: run `--smoke` once through launchd too, with a log file under `~/Library/Logs/`.

## 7. Tell them four things
- Reply to the mail in plain words; silence changes nothing.
- It never posts, spends or mails anyone else, and a reply cannot switch that on.
- How to stop it: `launchctl bootout gui/$(id -u)/<label>`.
- `./run.sh --status` shows the last seven days.
