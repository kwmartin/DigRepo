#!/bin/sh
# Put the committed files of main on the branch "public", without main's history, for publication
# (licenses/plan.md step 12). The first run makes a commit without parents; later runs add one
# commit on top of public. main, the working files and every remote stay unchanged; nothing is pushed.
# Run it only at the release: everything on public becomes public history.
# Usage: sh tools/public_branch.sh "commit message"
# Then:  git push URL public:main      (never push main: its history holds files that were removed)
set -e
[ -n "$1" ] || { echo 'usage: sh tools/public_branch.sh "commit message"'; exit 1; }
cd "$(git rev-parse --show-toplevel)"
SRC=$(git rev-parse --verify refs/heads/main)
bad=$(git grep -lE 'BWP[0-9]+' "$SRC" || true
      git ls-tree -r --name-only "$SRC" | grep -E '(\.enc|(^|/)hello\.py)$' || true)
if [ -n "$bad" ]; then
  echo "refused: files with TSMC cell names, encrypted model cards or their key file:"; echo "$bad"; exit 1
fi
OLD=$(git rev-parse -q --verify refs/heads/public || true)
NEW=$(git commit-tree "$SRC^{tree}" ${OLD:+-p "$OLD"} -m "$1")
git update-ref refs/heads/public "$NEW" "$OLD"
echo "public is now $(git rev-parse --short public): $(git ls-tree -r --name-only public | wc -l) files, $(git rev-list --count public) commit(s) of history"
