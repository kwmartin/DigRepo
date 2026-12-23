#!/bin/sh
# Install (or update) the nightly cell calibration as a systemd user timer, g22 only (designer, 2026-11-20).
#
#   /home/martin/IC_Design/Testbenches/NgSpice/SimLib/install_calibration_timer.sh [--remove]
#
# Copies systemd/cell-calibration.{service,timer} into ~/.config/systemd/user/, reloads systemd and
# starts the timer. No sudo: it is your own (user) systemd. --remove stops it and moves the two unit
# files to ~/leftovers-<date>/. Run it again after changing the unit files.
set -eu
if [ "$(hostname)" != "g22" ]; then
  echo "cell calibration runs on g22 only (designer, 2026-11-20); this is $(hostname): nothing installed"
  exit 1
fi
HERE=$(cd "$(dirname "$0")" && pwd)
U=$HOME/.config/systemd/user
if [ "${1-}" = "--remove" ]; then
  systemctl --user disable --now cell-calibration.timer || true
  L=$HOME/leftovers-$(date +%F); mkdir -p "$L"
  for f in cell-calibration.service cell-calibration.timer; do
    if [ -f "$U/$f" ]; then mv "$U/$f" "$L/"; fi
  done
  systemctl --user daemon-reload
  echo "removed; the unit files are in $L"
  exit 0
fi
mkdir -p "$U"
cp "$HERE/systemd/cell-calibration.service" "$HERE/systemd/cell-calibration.timer" "$U/"
chmod 644 "$U/cell-calibration.service" "$U/cell-calibration.timer"
systemd-analyze --user verify "$U/cell-calibration.service" "$U/cell-calibration.timer"
systemctl --user daemon-reload
systemctl --user enable --now cell-calibration.timer
systemctl --user list-timers cell-calibration.timer --no-pager
echo "installed. run it now:  systemctl --user start cell-calibration.service"
echo "report:                 /home/martin/IC_Design/Testbenches/NgSpice/SimLib/results/nightly_calibration/latest.md"
