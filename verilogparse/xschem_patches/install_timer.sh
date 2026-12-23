#!/bin/sh
# Install (or update) the daily xschem update check as a systemd user timer (designer, 2026-11-15).
#
#   /home/martin/.xschem/verilogParse/xschem_patches/install_timer.sh [--remove]
#
# Copies systemd/xschem-update-check.{service,timer} into ~/.config/systemd/user/, reloads systemd and
# starts the timer. No sudo: it is your own (user) systemd. --remove stops it and moves the two unit files
# to ~/leftovers-<date>/. Run it on g22 and on g23; run it again after changing the unit files.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
U=$HOME/.config/systemd/user
if [ "${1-}" = "--remove" ]; then
  systemctl --user disable --now xschem-update-check.timer || true
  L=$HOME/leftovers-$(date +%F); mkdir -p "$L"
  for f in xschem-update-check.service xschem-update-check.timer; do
    if [ -f "$U/$f" ]; then mv "$U/$f" "$L/"; fi
  done
  systemctl --user daemon-reload
  echo "removed; the unit files are in $L"
  exit 0
fi
mkdir -p "$U"
cp "$HERE/systemd/xschem-update-check.service" "$HERE/systemd/xschem-update-check.timer" "$U/"
chmod 644 "$U/xschem-update-check.service" "$U/xschem-update-check.timer"
systemd-analyze --user verify "$U/xschem-update-check.service" "$U/xschem-update-check.timer"
systemctl --user daemon-reload
systemctl --user enable --now xschem-update-check.timer
systemctl --user list-timers xschem-update-check.timer --no-pager
echo "installed. run the check now: systemctl --user start xschem-update-check.service"
echo "its output:                   journalctl --user -u xschem-update-check -n 5"
