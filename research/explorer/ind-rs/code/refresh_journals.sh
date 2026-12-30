#!/bin/bash
# I5 / T3: re-extract the Live journals after the close (the 12-30 snapshot was taken mid-session). Read-only on the remote: git fetch --depth 1 + git show, no checkout, no push.
# It updates remote-tracking refs inside /home/user/MCF/.git only (as the first extraction did). usage: refresh_journals.sh JOURNAL_DIR      Educational only - not financial advice.
set -euo pipefail
J=$1; R=${MCF_ROOT:-/home/user/MCF}; mkdir -p "$J/graveyard"; : > "$J/SOURCES.txt"
for b in mcf-data mcf-data-testing mcf-data-testing2 mcf-data-explore1 mcf-data-livelab mcf-data-testingd mcf-data-testinge mcf-data-testingf mcf-data-gen mcf-data-graveyard; do
  git -C "$R" fetch -q --depth 1 origin "$b"
  o="$J/$b.db"; [ "$b" = mcf-data-graveyard ] && o="$J/graveyard/$b.db"
  git -C "$R" show FETCH_HEAD:journal.db > "$o.tmp" && mv "$o.tmp" "$o"
  echo "$b $(git -C "$R" rev-parse FETCH_HEAD) $(git -C "$R" log -1 --format=%ci FETCH_HEAD) $(stat -c %s "$o")" | tee -a "$J/SOURCES.txt"
done
