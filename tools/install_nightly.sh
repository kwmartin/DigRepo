#!/bin/sh
# Install (or update) the timer that runs tools/nightly.py every night at 03:11, on g22 only (docs/nightly.md).
#   sh tools/install_nightly.sh            install and start the timer; nothing runs before 03:11
#   sh tools/install_nightly.sh --remove   stop it; its two files go to ~/leftovers-<date>/
# No sudo: it is your own (user) systemd. Run it again after changing the files in tools/systemd.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
U=$HOME/.config/systemd/user
[ "$(hostname)" = g22 ] || { echo "refused: the timer runs on g22 only"; exit 1; }
if [ "${1-}" = "--remove" ]; then
  systemctl --user disable --now digrepo-nightly.timer || true
  L=$HOME/leftovers-$(date +%F); mkdir -p "$L"
  for f in digrepo-nightly.service digrepo-nightly.timer; do
    if [ -f "$U/$f" ]; then mv "$U/$f" "$L/"; fi
  done
  systemctl --user daemon-reload
  echo "removed; the two files are in $L"
  exit 0
fi
mkdir -p "$U"
# without this, a timer that never ran and is installed after 03:11 would start the job at once
S=$HOME/.local/share/systemd/timers; mkdir -p "$S"
[ -e "$S/stamp-digrepo-nightly.timer" ] || touch "$S/stamp-digrepo-nightly.timer"
cp "$HERE/systemd/digrepo-nightly.service" "$HERE/systemd/digrepo-nightly.timer" "$U/"
chmod 644 "$U/digrepo-nightly.service" "$U/digrepo-nightly.timer"
systemctl --user daemon-reload
systemctl --user enable --now digrepo-nightly.timer
systemctl --user list-timers digrepo-nightly.timer --no-pager
