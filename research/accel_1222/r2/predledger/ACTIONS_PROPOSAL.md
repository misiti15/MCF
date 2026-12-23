# Proposal (owner decision, NOT applied): nightly prediction-ledger step

Educational only — not financial advice. Research only: no live path, no orders, no config / setup / rotation change.

## What it does (~1 runner-minute)
After the close, once the data branches hold the session:
1. WRITE: `python research/accel/ledger/writer.py --asof <day>` -> `research/accel/ledger/<day>.jsonl` +
   `<day>.manifest.json` (frozen predictions for every setup seated on <day> outside the Graveyard; data <= <day>).
2. SCORE (only when a block matures): block anchors are every 7th session counted from 2026-12-01
   (12-01, 12-10, 12-21, 12-31, ...). When <day> is an anchor, score the previous anchor's ledger on the 7 sessions
   just finished -> `research/accel/ledger/scores/<anchor>.json`, and update `research/accel/ledger/pooled.json`
   (pooled per era + the PREREG firm-bar check: >= 3 arena blocks same sign, pooled CI excluding 0 on the wider of
   setup-cluster and day bootstrap, wrong-flag rate stated).
3. Commit the two/three files (append-only: an existing `<day>.jsonl` is never rewritten; the step fails if its hash
   would change).

## Where it plugs in
Preferred: a step 7 in `research/reps2/nightly.py` (it already runs after the close with every mcf-data* branch
fetched and commits docs/live outputs). Input adapter: instead of accel/truth CSVs, build the trades table from the
journals with the footrace loader (run 1 only, dedupe strategy|symbol|date|entry_time[:16], `with_cost_r` LR8) and
the seat table from `setups/<date>.json` on the data branches - the same sources truth/build.py used. Journals are
opened read-only (`sqlite3 ... ?mode=ro`).

Alternative: its own workflow (draft):
```yaml
name: predledger
on:
  workflow_run: {workflows: [eod], types: [completed]}
  workflow_dispatch: {inputs: {day: {default: ""}}}
permissions: {contents: write}
jobs:
  ledger:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    concurrency: {group: mcf-predledger, cancel-in-progress: false}
    steps:
      - uses: actions/checkout@v4
        with: {ref: claude/charming-mccarthy-i3rhhr}
      - run: git fetch --depth=1 origin 'refs/heads/mcf-data*:refs/remotes/origin/mcf-data*'
      - run: pip install -e ".[dev]"
      - run: python research/accel/ledger/nightly.py --day "${{ inputs.day }}"   # write + score-if-anchor, read-only journals
      - run: |
          git add research/accel/ledger && git commit -m "predledger $(date +%F)" && git push || echo "nothing to commit"
```
No secrets needed (no market data, no account keys). No Alpaca calls.

## Owner choices needed
- yes / no to the step, and where (reps2 nightly step vs own workflow), with any condition.
- Reporting: per the evening-messages rule, nothing is sent unless a block matures; then at most one line in the
  research report ("MCF — prediction ledger": block n, sign per predictor, firm bar met / not met).
- The ledger never feeds rotation, footrace, retire or any gate (rule 26). Using it for anything beyond evidence
  is a separate owner question.
