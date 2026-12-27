Educational only — not financial advice

# A13 build: shared inputs (Offline recompute, 2026-12-26)

S = `/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad` (session scratch, not in git).
B = `/home/user/mcf-research/research/explorer/2026-12-26-A-gen-parity/build`

## In S
| Path | What |
|---|---|
| packs_all/1min-DAY, 1day-DAY, full-DAY .parquet | bar packs: 1min 11-09..12-24 (33 sessions), 1day 12-02..12-24, full = refetched 12-02 and 12-15 (use `full` when it exists; the 1min packs of those two are cut short) |
| live/ACCOUNT/setups/DAY.json, live/ACCOUNT/earnings/DAY.json | frozen settings and earnings lists, 9 accounts x 17 sessions |
| polls/ACCOUNT/polls/DAY/*.jsonl.gz | Live poll logs (4,508 files) |
| uni/ACCOUNT_DAY.csv.gz, uni/index.json | universe file of each morning |
| pins.txt, pop.py | pinned names of all accounts; seated setup-days (`from pop import d`) |
| five/, frames/, frames_unknown/, pri/ | 5-minute bars, indicator frames (patched and filled), thin names with unknown opening ratio, priors |
| t1/hits_DAY, stats_DAY (and hitsunk_, statsunk_) .parquet | recompute, own-account inputs, all 2,815 lab setup-days. Trigger-day = any row with `emit` True |
| t1/reverse, missed_hits; hits.parquet, classes.parquet | calibration and class tables |
| t2/traced_DAY.parquet | A11 tracer on every hit: `ok` = some Live poll evaluated the bar, `cause` if not |
| build_logs/ | logs |

Accounts: primary (Testing H), testing (G), testing2 (A), gen (Setup Generator), livelab (C), explore1 (B), testingd, testinge, testingf.

## Use
```python
import os, sys
S = "/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad"; os.environ["A11_S"] = S          # also the default in these copies
sys.path[:0] = ["/home/user/mcf-research/research/explorer/2026-12-26-A-gen-parity/build/t1_classes", S]
from lib import *                # DAYS, snap(a,d), earn(a,d), pri(d), frame(d), context(a,d), strategy(name, block, sn), with_context, tradable(a,d,sn), window
from pop import d as POP         # 3,010 seats; columns date account setup type module b nosig signals trades gen wb family ...
```
- `recompute.run(d)` runs on import from sys.argv and overwrites S/t1. For swaps, copy recompute.py to your own folder and write elsewhere.
- `strategy()` takes exits and `lab_` live defaults from the snapshot you pass.
- **Swap trap:** `context(a, d)` takes breadth over every name in pri/ minus account a's EARNINGS list. It does not read a's universe file. pri/ is Testing H's universe plus the few names
  other accounts had. five/ holds only names in some Testing H file or pins. See results.json `universe_files` for how small the file differences are.
- `frame()` cuts 12-24 at tod 1250. `frame`, `pri`, `_above` hold the 2 newest days and `context` the 12 newest: loop by day, not by account.
- `tracer.polls` caches 9 account-days (poll logs are big): one process per day, at most 2 processes.

## Order run
fetch_branches.sh, get_packs.py, get_inputs.py, pop.py + pins.txt, build_frames.py (days; five; patch; fill), recompute.py, calibrate.py, classes.py, validate.py, run_trace.py, check_trace.py.
run_all.sh does patch to validate. Only paths were changed in A11's scripts, no logic. fetch_branches.sh is a tidied copy of the script that ran.

## Validation against A11's committed files (validate.py, check_trace.py, results.json)
- Population: 3,010 seats (195 coded, 2,815 lab), 1,608 silent, 1,512 of them lab: the same 1,512 setup-days as classes.csv.gz.
- Class: 1,512 of 1,512 equal; every other column of classes.csv.gz equal on all 1,512 rows.
- Calibration: 227 of 227 numbers in results.json equal (setup-days 1,303 of 1,303; names 18,616 of 18,677; single-name days 285 of 285). 58,112 hit rows, as A11. Same 15 missed lab days.
- Tracer: 1,554 of 24,739 emitted trigger moments not evaluated, equal in total and in each of the 9 accounts.
- This shows the rebuild repeats A11. It is the same code on the same inputs, so it is not new proof that A11 was right.
- 195 coded setup-days are not recomputed (no GEN setup is coded).
