"""GEN re-mine 1205: merge stage-B cards of the runs into out/cards_all.json and print the top-10 table (by pooled T3+T2 day t).
    python summarize.py OUT_JSON RUN_DIR [RUN_DIR ...]
Educational only - not financial advice."""
import json, sys
from pathlib import Path


def f(x, d=3):
    return "-" if x is None else (f"{x:+.{d}f}" if isinstance(x, float) else str(x))


if __name__ == "__main__":
    allc = {}
    for d in sys.argv[2:]:
        p = Path(d) / "cards.json"
        if p.exists():
            for k, c in json.load(open(p)).items():
                allc[k] = c
    json.dump(allc, open(sys.argv[1], "w"), indent=1, default=float)
    ok = [k for k, c in allc.items() if c.get("PASS")]
    print(f"cards {len(allc)}  PASS {len(ok)} {ok}\n")
    rows = sorted([k for k in allc if "POOLED_T3T2" in allc[k]], key=lambda k: -(allc[k]["POOLED_T3T2"]["day_t"] or -99))
    print("| # | setup | window | n | avg LIVE-L | LR8 | gross | w/o best day | best-day share | day t | w/o top-2 | green % | median day R |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for j, k in enumerate(rows[:10], 1):
        c = allc[k]
        for w in ("T3", "T2", "FIT", "CHECK"):
            x = c.get(w)
            if not x:
                continue
            print(f"| {j} | {k if w == 'T3' else ''} | {w} | {x.get('n')} | {f(x.get('avg'))} | {f(x.get('lr8'))} | {f(x.get('gross'))} | "
                  f"{f(x.get('wo_best'))} | {f(x.get('best_share'), 2)} | {f(x.get('day_t'), 2)} | {f(x.get('wo_top2'))} | "
                  f"{'-' if x.get('green_days') is None else round(100 * x['green_days'])} | {f(x.get('med_day'))} |")
        p = c["POOLED_T3T2"]
        print(f"| {j} | | POOLED T3+T2 | {p['n']} | {f(p['avg'])} | | | | | {f(p['day_t'], 2)} | | | |")
        print(f"| {j} | | fails | {'; '.join(c['fails'])} | | | | | | | | | |")
