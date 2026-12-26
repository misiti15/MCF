Educational only — not financial advice

# A12 rig: how to run one account-day (Session replay)

`rig.py` runs one recorded account-day through the real live runner of any checkout, patched or not. It never edits a checkout.

```bash
S=/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad
R=/home/user/mcf-research/research/explorer/2026-12-26-A-silence-journal/rig/rig.py
# cached mode, whole day (first run of a day builds the frames and masks; later runs read them from $S/rig/cache)
$S/slot python -W ignore $R --run $S/run --account explore1 --day 2026-12-07 --out OUTDIR --siglog
# exact mode, small set of names or a short morning
$S/slot python -W ignore $R --run $S/run --account explore1 --day 2026-12-07 --mode exact --names names.txt --out OUTDIR
$S/slot python -W ignore $R --run $S/run --account explore1 --day 2026-12-07 --mode exact --until 10:06 --out OUTDIR
# compare two output folders (order ids mapped by first appearance); exit code 1 if anything differs
python $R --compare DIR_A DIR_B
```

From Python (one checkout per process; import nothing from `mcf` before `use`):

```python
import sys; sys.path.insert(0, "<this folder>")
import rig
rig.use("/path/to/checkout")
def hook(r, client, quotes, feed, clock, day, cached): ...   # last thing before the session starts; wrap r.fetch, r.step here
res = rig.run_day("explore1", "2026-12-07", mode="cached", names=None, until=None, hook=hook, out="DIR",
                  cfg_edit=None, siglog=True)
res["runner"], res["signals"], res["trades"], res["calls"], res["polls_s"], res["rig"]
```

- `--hook file.py:function` does the same from the command line. `cfg_edit(cfg)` may change the day's config before anything is built.
- `RIG_V=1` prints the seconds of every poll. `rig.names_for_faults(account, day, journal_symbols, n, universe)` = the amendment 26 name set.
- Files in OUTDIR: `signals`, `trades`, `whatif` (csv.gz), `calls.jsonl.gz` (every broker and quote call the runner made, in order, replay clock),
  `generated.csv.gz` (with `--siglog`: every signal a setup returned, also those with an old bar, with first / last poll, times and "ever fresh"),
  `state.json` (moments, last entries, latches, evaluated buckets, risk state), `polls.json`, `rig.json` (timing, notes).

## What cached mode is

The runner's own `_step`, `_contexts`, `eligible`, `generate`, `_enter` run and see every name; signals of the latest bar and of old bars
pass exactly as Live. Only maths is served from memory (5-minute bars, lab frame, masks, opening volume, minute numbers, breadth). Breadth is
the breadth of that poll, with late names as they stood. A stored mask is used only when the poll's context columns match the stored ones (or fall on the same
side of every fixed number the module compares them with); else the real mask runs. Bars the rig did not hand out itself (cut, holed, edited copies) always go to the
real code. The rig replaces these names while the session runs, so a patch must keep them: `setups._LAB_FRAMES`, `setups._LAB_D5`, `mcf.data.bars.resample`,
`lab_context.context_table`, `lab_context.add_context`, `steady_research._mos`, `beginner_setups._hm`, `DayContext.rvol`, `engine.pinned_symbols`, `st.mod.mask`, `r._contexts`, `r.step`, `r.fetch`.

**It cannot show** hits born later from a revised bar (the replay has none). Speed of a patch must be measured in exact mode.
One thing is assumed, and tested below: a mask at a bar uses only that bar and earlier ones.
The replay's clock is simulated, so equal results mean "same logic", not "no effect Live".

Memory: Python's garbage sweep is off inside a poll and runs every 15 polls between polls (sweeps cost ~10 s each otherwise). A version of `rig.py` before
16:50 today never swept and grew to 7 GB on a full day; results are the same, memory figures from it are not usable. Measure memory and speed in exact mode.

Hash seed: the runner's `_sync_open` builds `risk.state.lots` by walking a Python set of names, so the ORDER of that dictionary changes from run to run with Python's
hash seed (Live too). The command line fixes the seed at 0 unless `PYTHONHASHSEED` is set. From Python, start your script with `PYTHONHASHSEED=0`, else
`state.json` can differ in the order of `lots` alone.

## Validation: cached = exact (amendment 25; Session replay, unpatched code 31f8c704)

Compared line by line: signals, trades, what-if, broker / quote calls in order, end state, every generated signal (old-bar ones too).

| Account-day | Names | Hours | Signals | Late bars hidden | Exact | Cached | Differences |
|---|---|---|---|---|---|---|---|
| explore1 12-07 | all | open to 10:06 | 3 | 4 | 755 s | 58 s | 0 |
| testingd 12-22 | all | open to 10:06 | 11 | 243 | 597 s | 54 s | 0 after the hash seed is matched (see above) |
| explore1 12-07 | 200 | whole day | 79 | 0 | 740 s | 59 s | 0 |
| testingd 12-22 | 200 | whole day | 136 | 17 | 1,007 s | 220 s | 0 |
| explore1 12-14 (test day; extra, only cached against exact) | 200 | whole day | 125 | 271 | 586 s | 52 s | 0; the only one that needed real masks because of late names (1,304) |

`check_cache.py` (explore1 12-07, all names, 5% made late on purpose): breadth and SPY / QQQ columns at 5 times of day, 0 values differ; 14 random frames with all 22 lab masks
rebuilt from cut bars, 0 differ. Not tested against exact: all names after 10:06 as one full run. None of the days seats a `type: heat` setup.

## Unpatched base runs

All 12 account-days are in `$S/rig/base/<account>_<date>/`. Second runs with another hash seed (`..__2`): testing 12-10 and explore1 12-04 have 0 differences; livelab 12-24 differs only in
the after-hours flatten order ids, which the broker code stamps with the computer's own clock (`--compare` now masks that stamp; everything else equal).
explore1 12-04, testingf 12-03, testinge 12-09 and testing 12-10 ran before the hash seed was fixed.

Time per full account-day: 11 to 25 min for the session on a shared machine (half day 6 to 8), plus 2 to 6 min the first time a day is warmed up. **The 12-minute aim was missed on 8 of 12 days** for the
session alone. A second run (patched code) reads the warm-up from disk in about 5 s.

**Half day (12-24):** the last poll is 12:54, the last one in Live's log, but the replay's simulated clock closes at 16:00, so the runner in the replay **flattens at 15:55, not before 13:00**.
Exits on that day are wrong, and a patch that takes the day's close from the runner will see 16:00 there (matters for "window never open"; the calendar has the right close).
