#!/bin/bash
# One progress line every 4 minutes (240 s) for a background job (designer, 2026-12-23; was every minute).
#   tools/progress.sh OUTPUT_FILE [PERIOD_S]
# OUTPUT_FILE: the job's output file (Claude Code's background task output). Every PERIOD_S (default 240) it prints the elapsed
# time and the job's last non-empty line; it exits when the file contains "[exited with code", the end marker the
# harness writes, success or failure. Used as the command of a Monitor (one notification per line).
f="$1"; p="${2:-240}"; t0=$(date +%s)
for ((;;)); do
  sleep "$p"
  last=$(grep -v '^\s*$' "$f" 2>/dev/null | tail -n 1 | cut -c1-160)
  echo "$(( $(date +%s) - t0 )) s elapsed: ${last:-no output yet}"
  if grep -q '\[exited with code' "$f" 2>/dev/null; then
    echo "job ended: $(grep '\[exited with code' "$f" | tail -n 1)"
    exit 0
  fi
done
