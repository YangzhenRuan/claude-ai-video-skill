#!/usr/bin/env bash
# Install or update the skill.
# usage: ./install.sh [target folder] [--name skill-name] [--profile brand-pack-folder]
#   target   default ~/.claude/skills/ai-video (use <project>/.claude/skills/<name> for one project)
#   --name   rename the skill (the folder name and the "name:" line), e.g. to keep an old name
#   --profile link brand/ to an existing private brand pack instead of running onboarding
#   A profile's brand/triggers.txt (one line) is appended to the skill description, e.g. brand words that should trigger it.
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
TARGET="$HOME/.claude/skills/ai-video"; NAME=""; PROFILE=""
while [ $# -gt 0 ]; do
  case "$1" in
    --name) NAME="$2"; shift 2;;
    --profile) PROFILE="$(cd "$2" && pwd)"; shift 2;;
    -h|--help) sed -n 2,7p "$0"; exit 0;;
    *) TARGET="$1"; shift;;
  esac
done
mkdir -p "$TARGET"
FILES="SKILL.md METHOD.md METHOD.zh-CN.md ONBOARDING.md LICENSE references scripts brand.example"
# keep local edits that would be overwritten (anything changed since the last install)
sig() { (cd "$TARGET" && find $FILES -type f ! -path '*__pycache__*' 2>/dev/null | sort | xargs shasum 2>/dev/null) ; }
CHANGED=""
if [ -f "$TARGET/.installed" ]; then
  CHANGED="$(diff <(sig) "$TARGET/.installed" | grep '^<' | awk '{print $3}' | cut -d/ -f1 | sort -u | tr '\n' ' ' || true)"   # no local edits: grep finds nothing
else
  for f in $FILES; do [ -e "$TARGET/$f" ] && CHANGED="$CHANGED $f"; done
fi
if [ -n "${CHANGED// /}" ]; then
  KEEP="$TARGET/.local-changes-$(date +%Y%m%d-%H%M%S)"; mkdir -p "$KEEP"
  for f in $CHANGED; do cp -R "$TARGET/$f" "$KEEP/"; done
  echo "Saved local versions of: $CHANGED-> $KEEP (compare and merge what you still need)"
fi
for f in $FILES; do rm -rf "$TARGET/$f"; cp -R "$SRC/$f" "$TARGET/$f"; done
find "$TARGET/scripts" -name __pycache__ -prune -exec rm -rf {} +
if [ -n "$NAME" ]; then
  sed -i.bak "s/^name: .*/name: $NAME/" "$TARGET/SKILL.md" && rm "$TARGET/SKILL.md.bak"
fi
if [ -n "$PROFILE" ]; then
  if [ -e "$TARGET/brand" ] && [ ! -L "$TARGET/brand" ]; then mv "$TARGET/brand" "$TARGET/brand.before-profile-$(date +%Y%m%d-%H%M%S)"; fi
  ln -sfn "$PROFILE" "$TARGET/brand"
  echo "brand/ -> $PROFILE"
fi
# a profile may add words that should trigger the skill (brand/triggers.txt, one line)
if [ -f "$TARGET/brand/triggers.txt" ]; then
  EXTRA="$(head -1 "$TARGET/brand/triggers.txt" | sed 's/[\/&]/\\&/g')"
  sed -i.bak "s/^\(description: .*\)$/\1 $EXTRA/" "$TARGET/SKILL.md" && rm "$TARGET/SKILL.md.bak"
fi
sig > "$TARGET/.installed"
[ -f "$TARGET/brand/brand.json" ] && echo "Installed to $TARGET with a brand profile." || echo "Installed to $TARGET. No brand profile yet: ask your assistant to run ONBOARDING.md."
