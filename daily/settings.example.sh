# Copy to settings.sh and fill in. settings.sh stays private (it is in .gitignore).
LABEL=com.example.video-daily
ROOT=$HOME/my-project                                  # the project Claude works in; the skill is installed in its .claude/skills
CLIPS=$ROOT/clips                                      # one folder per clip
OUT=$CLIPS/send                                        # deliveries, one folder per day
PACK=$ROOT/.claude/skills/ai-video/brand               # brand.md, formats.md, lessons.md
FINDER=$T; CONFIG=config.json                          # find_formats.py and your config
PY=python3                                             # a Python with Pillow and NumPy
FROM=clips-bot@example.com; TO=reviewer@example.com    # sending mailbox (logged in with gog) and the person who reviews
MODEL=opus; LAST_SLOT=9                                # hour of the last start of the day: only that one mails "no clip today"
NAME="Daily clips"
SAY_NONE="No clip today. Reason: %s

Nothing for you to do, it runs again tomorrow."
SAY_NOCLIP="nothing was good enough to pass the check"; SAY_DISK="the disk is nearly full, so it did not start"; SAY_DONE="Today's clips are in your mailbox"
SAY_REPLY="--
Reply to this mail in plain words: which clip works, which does not, what to change. The next run reads it first and changes its rules before making anything new."
SAY_HELD="Made, but it did not pass the check and is not attached:"
SAY_NOCHECK="Note: the second check did not run today; these clips only passed the maker's own check."
SAY_CHANGED="Note: files of the job itself were changed during the run (%s). Please have a look."
smoke_extra() { :; }                                   # your own checks for run.sh --smoke: fonts, image tool login, sound tools
