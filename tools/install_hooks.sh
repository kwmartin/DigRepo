#!/bin/sh
# Install DigRepo's mirror guard: .git/hooks/commit-msg refuses hand commits touching sync-managed
# folders (plan section A). Idempotent; also called by setup.sh (step 7 of the resume plan).
# Usage: sh tools/install_hooks.sh   (run from anywhere inside the repo)
set -e
TOP=$(git rev-parse --show-toplevel)
cp "$TOP/tools/commit-msg-sync-guard.sh" "$TOP/.git/hooks/commit-msg"
chmod +x "$TOP/.git/hooks/commit-msg"
echo "installed $TOP/.git/hooks/commit-msg (from tools/commit-msg-sync-guard.sh)"