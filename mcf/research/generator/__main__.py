"""Setup Generator CLI (owner 2026-10-19). Educational only - not financial advice.

    python -m mcf.research.generator run --date YYYY-MM-DD --n 10 [--min-long 5] [--apply] [--specs 3000] [--seed S] [--workers 4]
                                         [--no-seeds] [--discovery PATH] [--tradability [--note PATH] [--replay-records PATH]]
    python -m mcf.research.generator summary      # rebuild docs/live/generator_lab.json (Generator Lab card)
    python -m mcf.research.generator expected     # GX5 backfill: expected live trades/day per GEN setup

Without --apply: a dry-run report (research/generator/runs/<date>.json is NOT written; summary printed).
With --apply: writes research/generator/modules/GEN-YYMMDD-NN-<slug>.py, appends the setups to config/account_gen.yaml
(setup_order rebuilt), config/setup_names.yaml + docs/live/setup_names.json, a research/ledger.jsonl line, the run
report research/generator/runs/<date>.json and every generated spec's key to research/generator/registry.jsonl.
Setup lab seeds (owner 2026-10-19): every run also translates the replicated rules of the latest weekly Setup lab scan
(origin/mcf-data:discovery/latest.json, or --discovery PATH; missing -> no seeds) into a few generator specs
(mcf/research/generator/seeds.py) and screens them with the random specs - same screen, ranking and pick rules,
counted in n_tried. A seeded pick carries screen.seed = {source, layers, ...} in the run report (Generator Lab card:
seeded_from_lab). --no-seeds screens random specs only.
--tradability (WK-06, default OFF, report only): also builds the TRAD1 masked pick list (tradability.py: $5 minimum,
exact 0.15R cost filter, spread proxy, easy-to-borrow proxy for shorts, LR8-basis R) and prints both lists side by side
with the seat-fill tags (tags.py: side, PROT-17 family, pre-live Session replay signal-days by day type); --note PATH
writes that note. Seating / --apply keep the current basis whatever the flag says.
Runs only outside market hours is NOT required for the gen account (owner: no freeze for this exploration account is
set; the setup-freeze PR check still applies to PRs).
"""
from __future__ import annotations

import argparse
import json
import sys
import time

from .apply import run


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m mcf.research.generator")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--date", required=True)
    r.add_argument("--n", type=int, default=10)
    r.add_argument("--min-long", type=int, default=5, help="at least this many of the --n picks are long (owner 2026-10-27)")
    r.add_argument("--apply", action="store_true")
    r.add_argument("--specs", type=int, default=3000, help="random specs to screen")
    r.add_argument("--seed", type=int, default=None, help="default: the date as YYYYMMDD")
    r.add_argument("--workers", type=int, default=3, help="processes for the history build (I/O bound)")
    r.add_argument("--screen-workers", type=int, default=4)
    r.add_argument("--no-seeds", action="store_true", help="do not add the weekly Setup lab rules (seeds.py)")
    r.add_argument("--discovery", default=None, help="discovery latest.json path (default: origin/mcf-data via git)")
    r.add_argument("--tradability", action="store_true",
                   help="WK-06, report only: also print the TRAD1 masked pick list beside the current one (seating unchanged)")
    r.add_argument("--note", default=None, help="write the side-by-side seat-fill note (markdown) to this path")
    r.add_argument("--replay-records", default=None,
                   help="research/replay_prelive/records.jsonl (research branch) for the pre-live signal-day tags")
    sub.add_parser("summary", help="rebuild docs/live/generator_lab.json (Generator Lab card)")
    x = sub.add_parser("expected", help="GX5 backfill: expected live trades/day of every GEN setup "
                                        "(research/generator/expected_live.json), then rebuild the summary")
    x.add_argument("--workers", type=int, default=3)
    a = ap.parse_args(argv)
    if a.cmd == "expected":
        from .expect import backfill
        from .summary import write
        rep = backfill(workers=a.workers)
        write()
        for k, v in rep["setups"].items():
            print(f"{k}: screen {v['per_day']}/day, median day (last 60) {v['per_day_median60']}, "
                  f"expected live {v['expected_live_per_day']}/day")
        print("Educational only - not financial advice.")
        return 0
    if a.cmd == "summary":
        from .summary import write
        d = write()
        print(json.dumps({k: d[k] for k in ("generated", "setups_generated", "live_in_gen", "specs_screened")}))
        return 0
    t0 = time.time()
    rep = run(a.date, n=a.n, apply=a.apply, n_specs=a.specs, seed=a.seed, workers=a.workers,
              screen_workers=a.screen_workers, seeds=not a.no_seeds, discovery=a.discovery, min_long=a.min_long,
              tradability=a.tradability)
    print(json.dumps({k: rep[k] for k in ("date", "n_tried", "n_scored", "n_tier1", "applied")}, indent=1))
    if rep.get("seeds"):
        sd = rep["seeds"]
        print(f"seeds ({sd['source']}): {sd['replicated']} replicated rules, {sd['mapped']} mapped, "
              f"{len(sd['skipped'])} skipped, {sd['seeds']} seed specs screened ({sd.get('ranked')} rankable, "
              f"{sd.get('tier1')} tier 1), {sd.get('picked')} picked")
    for p in rep["picks"]:
        tr, va = p["screen"]["train"], p["screen"]["valid"]
        tag = " [seed]" if p["screen"].get("seed") else ""
        print(f"{p['name']}{tag}: train {tr['n']} trades {tr['exp_r']}R t {tr['t']} | valid {va['n']} {va['exp_r']}R t {va['t']}"
              f" | {p['screen']['per_day']}/day (expected live {p['screen'].get('expected_live_per_day')}/day)"
              f" | score {p['screen']['score']}")
        rb = p["screen"].get("robust") or {}
        if "day_t" in rb:   # HK-0102 (GW6 P2): 2-year screen, report only
            f = lambda v, fmt: "n/a" if v is None else format(v, fmt)
            print(f"    2-year screen: best-day share {f(rb['best_day_share'], '.0%')}, avg R w/o best day "
                  f"{f(rb['avg_r_wo_best_day'], '+.3f')}, w/o top 2 days {f(rb['avg_r_wo_top2_days'], '+.3f')}, "
                  f"day t {f(rb['day_t'], '.2f')} ({rb['days']} sessions)")
    if a.tradability or a.note:
        from . import tags as TG
        from ...report import daytype as DTY

        buckets = {d: v.get("bucket") for d, v in DTY._read_cache(DTY.CACHE).items()}   # cache only: no fetch here
        note = TG.side_by_side(rep, records=a.replay_records, buckets=buckets)
        print(note)
        if a.note:
            from pathlib import Path

            Path(a.note).parent.mkdir(parents=True, exist_ok=True)
            Path(a.note).write_text(note)
    print(f"runtime {time.time() - t0:.0f}s. Educational only - not financial advice.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
