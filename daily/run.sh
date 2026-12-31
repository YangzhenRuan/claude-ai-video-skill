#!/bin/zsh
# One day of clips, unattended:
#   read the reviewer's replies -> retro (rules change) -> find what is hot -> make two clips -> a second Claude checks them -> mail what passed
# Private settings: settings.sh next to this file. Nothing is posted and nothing is bought.
#   run.sh                    the whole thing; a second start on the same day does nothing once the clips are out
#   run.sh --smoke            checks every part, makes no clip, sends no mail
#   run.sh --status           the last seven days at a glance
#   run.sh --feedback "..."   adds feedback given outside the mail (a chat, a call)
#   run.sh --retro            only reads the feedback and updates the rules
#   run.sh --check            only has today's clips checked by a second Claude
#   run.sh --send DAY         mails what is in that day's folder
#   DAY_NAME=2027-01-05b run.sh   an extra full run besides the normal one of that day
set -u
T=${0:A:h}; export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
source ${SETTINGS:-$T/settings.sh}; DATA=${DATA:-$T}
DAY=${DAY_NAME:-$(date +%F)}; MODE=${1:-}; [[ $MODE == --send ]] && DAY=${2:?which day}
RUN=$FINDER/runs/$DAY; SEND=$OUT/$DAY; FB=$DATA/feedback; LOCK=/tmp/$LABEL.lock; MAIL=${MAIL:-gog}; CLAUDE=${CLAUDE:-claude}
free_gb() { df -k "$1" | awk 'NR==2{print int($4/1048576)}'; }
room() { (( $(free_gb /) >= 6 && $(free_gb $ROOT) >= 10 )); }
note() { [[ -n ${QUIET:-} ]] || osascript -e "display notification \"$1\" with title \"$NAME\"" 2>/dev/null; }
clips() { print -l $SEND/*.mp4(N); }
paths() { print -r -- "

DAY=$DAY
RUN=$RUN
SEND=$SEND
CLIPS=$CLIPS
PACK=$PACK
DATA=$DATA
LOOK=$PY $T/look.py
SKIPLIST=$FINDER/learned.json"; }
prints() { shasum $T/{run.sh,look.py,feedback.py,prompt.md,retro.md,check.md} ${SETTINGS:-$T/settings.sh} 2>/dev/null; }

claude_() { # prompt, seconds. Headless Claude with only the tools this job needs: no mail, browser, deploy, commit or schedule
  $CLAUDE -p "$1" --model $MODEL --permission-mode default --strict-mcp-config --no-chrome \
    --allowedTools Bash Read Write Edit Glob Grep Skill \
    --disallowedTools WebFetch WebSearch Agent Workflow SendMessage CronCreate RemoteTrigger "Bash(*gog *)" "Bash(*git push*)" "Bash(*git commit*)" "Bash(gh *)" "Bash(*vercel*)" "Bash(*sudo *)" "Bash(*launchctl*)" "Bash(claude *)" "Bash(*osascript*)" "Bash(*crontab*)" < /dev/null &
  local p=$!; ( sleep $2; kill $p 2>/dev/null ) & local w=$!; wait $p; local c=$?; pkill -P $w 2>/dev/null; kill $w 2>/dev/null; return $c; }

mail_() { # subject, body file, attachments...; keeps the thread id, that is where replies arrive
  local s=$1 b=$2 f i out; shift 2; local a=(); for f in "$@"; do a+=(--attach "$f"); done
  for i in 1 2 3; do out=$($MAIL gmail send --account $FROM --no-input --to $TO --subject "$s" --body-file "$b" "${a[@]}" 2>&1) && { print -r -- "$out" | tee -a $SEND/.mailed; return 0; }; print -r -- "mail failed: $out" | tail -2; sleep ${MAIL_WAIT:-60}; done
  note "mail failed, the clips are in $SEND"; return 1; }

sorry() { # the early start stays quiet and leaves it to the last one
  echo "no clip: $1"; (( 10#$(date +%H) < LAST_SLOT )) && { echo "the next start today tries again"; return; }
  mkdir -p $SEND; [[ -f $SEND/.mailed ]] && return; printf "$SAY_NONE\n" "$1" > $SEND/none.txt; [[ -s $SEND/retro.txt ]] && { echo; cat $SEND/retro.txt; } >> $SEND/none.txt; mail_ "$NAME $DAY" $SEND/none.txt; }

feedback() { mkdir -p $FB; GOG=$MAIL python3 $T/feedback.py $OUT $FB $FROM $TO || note "replies could not be read"; }
retro() { # feedback -> rules; every Monday also a look back at the week. The old rules are kept in history/
  [[ -s $FB/new.md || $(date +%u) == 1 ]] || { echo "retro: no feedback"; return 0; }
  local h=$DATA/history/$DAY f; mkdir -p $h $SEND; for f in $DATA/rules.md $DATA/log.md $PACK/{brand,formats,lessons}.md; do [[ -f $f ]] && cp -n $f $h/; done
  claude_ "$(cat $T/retro.md)$(paths)" 1500 | tail -15
  local n=$(wc -c < $DATA/rules.md 2>/dev/null || echo 0); (( n > 200 && n < 9000 )) || { echo "retro left rules.md at $n bytes: old one put back"; cp $h/rules.md $DATA/rules.md; }
  if [[ -s $FB/new.md && -s $SEND/retro.txt ]]; then mkdir -p $FB/done; cat $FB/new.md >> $FB/done/$DAY.md && rm $FB/new.md; elif [[ -s $FB/new.md ]]; then echo "retro did not finish: the feedback stays for next time"; fi; }

make_() { claude_ "$(cat $T/prompt.md)$(paths)${1:-}" ${2:-10800} | tail -40; }
check() { # a second Claude that did not make the clips; failed ones get one repair round, then stay out of the mail
  local i f; mkdir -p $SEND/held
  for i in 1 2; do
    rm -f $SEND/check.txt; claude_ "$(cat $T/check.md)$(paths)" 2400 | tail -5
    grep -qE '^(PASS|FAIL) ' $SEND/check.txt 2>/dev/null || { echo "check did not run"; return 1; }
    grep -E '^(PASS|FAIL) ' $SEND/check.txt; grep -q '^FAIL ' $SEND/check.txt || return 0
    (( i == 1 )) && room && make_ "

REPAIR ROUND: the clips are made. Read SEND/check.txt, repair only what it marks FAIL, replace those files in SEND under the same names and bring body.txt up to date. Make nothing new. You have one hour." 4200
  done
  for f in $(clips); do grep -qF "FAIL ${f:t}" $SEND/check.txt && mv $f $SEND/held/; done; return 0; }

send() {
  local ok=() f info b=$SEND/mail.txt s
  for f in $(clips); do
    info=$(ffprobe -v error -show_entries stream=codec_type,width,height:format=duration -of csv=p=0 $f | tr '\n' ' ')
    [[ $info == *video,1080,1920* && $info == *audio* && $(stat -f %z $f) -lt 10500000 ]] && awk -v d="${${(s: :)info}[-1]}" 'BEGIN{exit !(d>=4 && d<=35)}' && ok+=($f) || echo "left out: $f ($info)"
  done
  (( $#ok )) || { sorry "$SAY_NOCLIP"; return 1; }
  s=$(head -1 $SEND/subject.txt 2>/dev/null); [[ -z $s || -n $(print -l $SEND/held/*.mp4(N)) ]] && s="$NAME $DAY"
  { [[ -s $SEND/retro.txt ]] && { cat $SEND/retro.txt; echo; }; cat $SEND/body.txt 2>/dev/null; echo
    for f in $SEND/held/*.mp4(N); do echo "$SAY_HELD"; grep -F "FAIL ${f:t}" $SEND/check.txt | sed 's/^FAIL //'; echo; done
    [[ -n ${NOCHECK:-} ]] && echo "$SAY_NOCHECK\n"; [[ -n ${CHANGED:-} ]] && printf "$SAY_CHANGED\n\n" "$CHANGED"; echo "$SAY_REPLY"; } > $b
  mail_ "$s" $b $ok && cp $SEND/.mailed $SEND/.sent; }

cd $ROOT || exit 1; echo "== $(date) ${MODE:-daily}"
case $MODE in
  --send) send; exit;;
  --feedback) mkdir -p $FB; printf '### Told directly, %s\n\n%s\n\n' "$(date '+%F %H:%M')" "${2:?what was said}" >> $FB/new.md; echo "noted, read before the next clips"; exit;;
  --retro) feedback; retro; exit;;
  --check) mkdir -p $SEND; claude_ "$(cat $T/check.md)$(paths)" 2400 | tail -5; cat $SEND/check.txt; exit;;
  --status) for i in {0..6}; do d=$(date -v-${i}d +%F); f=($OUT/$d/*.mp4(N)); echo "$d  clips $#f  $([[ -f $OUT/$d/.sent ]] && echo mailed || echo '-')  $([[ -f $FB/done/$d.md ]] && echo 'retro done')"; done; echo "feedback waiting: $(grep -c '^###' $FB/new.md 2>/dev/null || true)"; exit;;
  --smoke) echo "disk $(free_gb /) GB, project $(free_gb $ROOT) GB"; D=$(mktemp -d); python3 -c "import json; print('finder config ok,', len(json.load(open('$FINDER/$CONFIG'))['tags']), 'tags')"
    $PY $T/look.py 5WypQlrrxb4 $D/x.jpg | head -1; smoke_extra; $MAIL gmail labels list --account $FROM --no-input >/dev/null 2>&1 && echo "mail login ok" || echo "MAIL LOGIN BROKEN"
    python3 $T/feedback.py $OUT $D/fb $FROM $TO; claude_ "Self-test of a nightly job. Write the word ok into $D/ok.txt and read the first 3 lines of $PACK/formats.md. Answer in one line: CLAUDE OK plus the title you read." 240; cat $D/ok.txt; echo; exit;;
esac
[[ -f $SEND/.sent ]] && { echo "today is done"; exit 0; }
[[ -d $LOCK && -n $(find $LOCK -maxdepth 0 -mmin +480 2>/dev/null) ]] && rmdir $LOCK; mkdir $LOCK 2>/dev/null || { echo "another run is going"; exit 0; }; trap 'rmdir $LOCK 2>/dev/null' EXIT
for i in 1 2 3; do room && break; echo "disk $(free_gb /) GB, waiting"; sleep ${DISK_WAIT:-900}; done; room || { sorry "$SAY_DISK ($(free_gb /) GB)"; exit 1; }
mkdir -p $RUN $SEND; before=$(prints)
feedback; retro
if [[ -z $(clips) ]]; then
  (cd $FINDER && python3 find_formats.py $CONFIG $RUN --save) | tail -3
  t0=$SECONDS; make_; [[ -z $(clips) ]] && (( SECONDS - t0 < 1500 )) && { echo "ended early without a clip, one more try"; sleep ${RETRY_WAIT:-1200}; make_; }
fi
[[ -z $(clips) ]] || check || NOCHECK=1
CHANGED=$(diff <(print -r -- "$before") <(prints) | awk '/^>/{print $3}' | xargs -n1 basename 2>/dev/null | tr '\n' ' ')
echo "made and checked $(date)"; send && note "$SAY_DONE"
