#!/bin/bash
# git-home-sync.sh — run on the home machine (g23) at the end of a session:
# pushes history and the uncommitted working tree to work (g22), then has g22
# push everything onward to GitHub. See GIT_SYNC_HOME_WORK.md.
#
# Usage: git-home-sync.sh [repo-path]
#   With no argument it syncs /home/martin/.xschem/verilogParse. Works for any
#   repo whose path is identical on both machines, provided the one-time setup
#   was done: 'work' remote here, 'home' remote on g22, updateInstead and the
#   post-commit hook on both sides. Submodules on the parent's .gitmodules are
#   pushed as well (submodule first, so g22's gitlinks stay consistent).
#
# SAFETY — never add --delete or --delete-excluded to the rsync here.
# .exclude_files suppresses dotfiles (including .git), so --delete-excluded
# would wipe g22's .git/.claude/etc. (this is how they were lost 2026-08-01).

set -euo pipefail

PROJ=${1:-/home/martin/.xschem/verilogParse}
HOST=g22

cd "$PROJ"

git remote | grep -qx work \
    || { echo "error: no 'work' remote — git remote add work ${HOST}:$PROJ"; exit 1; }

branch=$(git branch --show-current)
[ -n "$branch" ] || { echo "error: $PROJ has a detached HEAD"; exit 1; }

# Submodules listed in .gitmodules (may be none).
sub_paths=()
sub_branches=()
if [ -f .gitmodules ]; then
    for s in $(git config --file .gitmodules --get-regexp '^submodule\..*\.path$' | awk '{print $2}'); do
        git -C "$s" rev-parse --git-dir >/dev/null 2>&1 \
            || { echo "error: '$s' is not an initialised git repo"; exit 1; }
        git -C "$s" remote | grep -qx work \
            || { echo "error: no 'work' remote in $s — git -C $s remote add work ${HOST}:$PROJ/$s"; exit 1; }
        sb=$(git -C "$s" branch --show-current)
        [ -n "$sb" ] || { echo "error: $s detached — git -C $s checkout main first"; exit 1; }
        sub_paths+=("$s")
        sub_branches+=("$sb")
    done
fi

echo "=== 1/3  Pushing history to $HOST (submodules, then parent)..."
for i in "${!sub_paths[@]}"; do
    git -C "${sub_paths[$i]}" push work "${sub_branches[$i]}"
done
git push work "$branch"

echo "=== 2/3  Rsyncing uncommitted working tree to $HOST (no --delete, ever)..."
rsync -avu --exclude-from="$HOME/.exclude_files" . "$HOST:$PROJ"

echo "=== 3/3  Pushing both repos to origin from $HOST (only work talks to GitHub)..."
ssh_cmd="cd $PROJ && git push origin $branch"
for i in "${!sub_paths[@]}"; do
    ssh_cmd+=" && git -C ${sub_paths[$i]} push origin ${sub_branches[$i]}"
done
ssh "$HOST" "$ssh_cmd"

echo "git-home-sync: done."