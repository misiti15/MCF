#!/usr/bin/env bash
# KQ-02 builder: fetch the Live journals READ-ONLY into a scratch dir (never into the repo, never written back).
# usage: bash fetch_journals.sh <scratch dir>     -> <scratch>/db/journal.db (= mcf-data) and <scratch>/db/mcf-data-<acct>.db
# A depth-1, blob-less, no-checkout clone per branch, then `git show HEAD:journal.db` (a plain `git fetch origin
# mcf-data-*` in the shared worktree pulls the whole history and takes > 10 minutes per branch).
# Educational only - not financial advice.
set -euo pipefail
S="$1"; URL="$(git remote get-url origin)"; mkdir -p "$S/db"; : > "$S/tips.txt"
for b in mcf-data mcf-data-testing mcf-data-testing2 mcf-data-gen mcf-data-graveyard mcf-data-livelab mcf-data-explore1 \
         mcf-data-testingd mcf-data-testinge mcf-data-testingf; do
  rm -rf "$S/c_$b"
  GIT_TERMINAL_PROMPT=0 git clone -q --depth 1 --filter=blob:none --no-checkout --single-branch --branch "$b" "$URL" "$S/c_$b"
  n=journal.db; [ "$b" != mcf-data ] && n="$b.db"
  git -C "$S/c_$b" show HEAD:journal.db > "$S/db/$n"
  echo "$b $(git -C "$S/c_$b" log -1 --format='%H %ci')" >> "$S/tips.txt"
done
cat "$S/tips.txt"
