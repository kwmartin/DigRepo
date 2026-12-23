#!/bin/sh
# Refuse commits touching sync-managed folders unless made by sync/sync.py (its commit_msg template
# starts with "sync:", sync/sync.yaml). Installed as .git/hooks/commit-msg by tools/install_hooks.sh
# (plan section A: the destination is never edited by hand). commit-msg, not pre-commit: only here
# is the message readable while the index is already built. POSIX sh + awk/sed/grep only — no
# python, no yaml module — so it works before setup.sh has made a .venv. Dest resolution covers
# ${root}-relative values in paths.yaml (today: every dest); anything else is reported, not enforced.
# Folder names are assumed space-free (the manifest excludes filenames with spaces anyway).
MSGFILE=$1
[ -n "$MSGFILE" ] && [ -f "$MSGFILE" ] || exit 0
TOP=$(git rev-parse --show-toplevel) || exit 0
case "$(head -1 "$MSGFILE")" in
  sync:*) exit 0 ;;
esac
managed=""
for dest in $(awk '/^[ \t]*dest:[ \t]*/{print $2}' "$TOP/sync/manifest.yaml" | sort -u); do
  val=$(sed -n "s|^${dest}:[ \t]*||p" "$TOP/paths.yaml" | head -1)
  case "$val" in
    '${root}'/*) managed="$managed ${val#'${root}/'}" ;;
    '') echo "commit-msg-sync-guard: warning: no paths.yaml entry for dest '$dest'" >&2 ;;
    *)  echo "commit-msg-sync-guard: warning: dest '$dest' -> '$val' is not \${root}-relative; not enforced" >&2 ;;
  esac
done
staged=$(git diff --cached --name-only)
[ -z "$staged" ] && exit 0
hits=""
for m in $managed; do
  hits="$hits $(printf '%s\n' "$staged" | grep "^${m}/" | head -3 | tr '\n' ' ')"
done
hits=$(echo $hits)
if [ -n "$hits" ]; then
  echo "refused: this commit changes sync-managed files: $hits" >&2
  echo "  Copies in DigRepo are made only by sync/sync.py (commit message starting 'sync:')." >&2
  echo "  Edit the source repo instead; a hand edit here is overwritten by the next sync." >&2
  exit 1
fi
exit 0