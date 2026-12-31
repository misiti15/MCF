#!/bin/bash
# I9 / T3: (re-)extract the Live journals from the mcf-data* branches. Read-only on the remote: git fetch --depth 1 + git show, no checkout, no push.
# It updates FETCH_HEAD inside $MCF_ROOT/.git only. Graveyard goes to its own folder (never pooled). Run it again after the close: a mid-session copy holds a partial last session.
# usage: t3_refresh_journals.sh JOURNAL_DIR      env MCF_ROOT (default /home/user/MCF)      Educational only - not financial advice.
set -euo pipefail
J=$1; R=${MCF_ROOT:-/home/user/MCF}; mkdir -p "$J/graveyard"; : > "$J/SOURCES.txt"
for b in mcf-data mcf-data-testing mcf-data-testing2 mcf-data-explore1 mcf-data-livelab mcf-data-testingd mcf-data-testinge mcf-data-testingf mcf-data-gen mcf-data-graveyard; do
  git -C "$R" fetch -q --depth 1 origin "$b"
  o="$J/$b.db"; [ "$b" = mcf-data-graveyard ] && o="$J/graveyard/$b.db"
  git -C "$R" show FETCH_HEAD:journal.db > "$o.tmp" && mv "$o.tmp" "$o"
  echo "$b $(git -C "$R" rev-parse FETCH_HEAD) $(git -C "$R" log -1 --format=%ci FETCH_HEAD) $(stat -c %s "$o")" | tee -a "$J/SOURCES.txt"
done
