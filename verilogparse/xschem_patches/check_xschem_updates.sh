#!/bin/sh
# Are there new xschem commits on GitHub? (designer, 2026-11-15). Only looks: `git fetch` in the clone,
# then counts the upstream commits the clone does not have yet. Never pulls, builds or installs: that is
# `xsup` (update_xschem.sh, beside this file).
#
#   /home/martin/.xschem/verilogParse/xschem_patches/check_xschem_updates.sh [--notify] [--no-fetch]
#
#   --notify    also show a desktop notification when there are new commits (the daily timer uses this)
#   --no-fetch  count against what the last fetch brought (no network)
# Prints one line. Exit status 0 = up to date, 10 = new commits (run xsup), 1 = could not check.
# Used by devsync (devsync.yaml xschem_check) and by the systemd user timer xschem-update-check.timer.
XS=${XSCHEM_SRC:-/home/martin/IC_Design/Xschem/xschem}
NOTIFY=0
FETCH=1
for a in "$@"; do
  case $a in
    --notify) NOTIFY=1 ;;
    --no-fetch) FETCH=0 ;;
    *) echo "unknown option $a (use --notify, --no-fetch)"; exit 2 ;;
  esac
done

if ! git -C "$XS" rev-parse --git-dir >/dev/null 2>&1; then
  echo "xschem: no clone at $XS"; exit 1
fi
UP=$(git -C "$XS" rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>/dev/null) || {
  echo "xschem: the clone's branch has no upstream"; exit 1; }
if [ $FETCH -eq 1 ]; then
  if ! timeout 60 git -C "$XS" fetch -q 2>/dev/null; then
    echo "xschem: could not reach GitHub (git fetch failed)"; exit 1
  fi
fi
N=$(git -C "$XS" rev-list --count "HEAD..$UP")
HEAD_ID=$(git -C "$XS" log -1 --format='%h %cs' HEAD)
if [ "$N" -eq 0 ]; then
  echo "xschem: up to date ($HEAD_ID)"
  exit 0
fi
UP_ID=$(git -C "$XS" log -1 --format='%h %cs' "$UP")
echo "xschem: $N new upstream commits (clone $HEAD_ID, GitHub $UP_ID): run xsup"
if [ $NOTIFY -eq 1 ] && command -v notify-send >/dev/null 2>&1; then
  notify-send -a xschem "xschem: $N new upstream commits" \
    "$(hostname): clone $HEAD_ID, GitHub $UP_ID. To update and install: xsup" || true
fi
exit 10
