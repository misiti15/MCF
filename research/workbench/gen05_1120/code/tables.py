"""Fill the two generated tables of NOTES.md from results.json. Usage: python tables.py results.json NOTES.md
Educational only - not financial advice."""
import json, sys

r = json.load(open(sys.argv[1])); notes = open(sys.argv[2]).read()


def f(x):
    return "–" if x is None else (f"{x:+.3f}" if isinstance(x, float) else str(x))


rows = []
for v, c in r["components"].items():
    cells = []
    for lg in ("2Y", "LIVE_ERA"):
        for k in ("nonDA", "DA"):
            d = c[lg].get("same_day_diff_" + k)
            cells.append("–" if not d or d["diff"] is None else f"{d['diff']:+.3f} (t {d['t']}, {d['days']} d)")
    rows.append(f"| {c['component']} | " + " | ".join(cells) + " |")
notes = notes.replace("RESULTS_COMP_TABLE", "\n".join(rows))

hdr = ("| leg (engine) | variant | trades | days | avg R | w/o best day | w/o top 2 | day t | best-day share | worst day | verdict | paired vs parent (R/day, t) |\n"
       "|---|---|---|---|---|---|---|---|---|---|---|---|")
rows = [hdr]
names = {"CHECK_E3": "CHECK 11-18..12-07 (E3 Session replay)", "CHECK_E1": "CHECK 11-18..12-03 (E1 live-era lab replay)",
         "2Y_E1": "2-year backtest (E1)"}
for leg in ("CHECK_E3", "CHECK_E1", "2Y_E1"):
    if leg not in r["copies"]:
        continue
    for k, s in r["copies"][leg].items():
        p = s.get("paired_vs_parent") or {}
        rows.append(f"| {names[leg]} | {k} | {s['n']} | {s['days']} | {f(s['avg'])} | {f(s['wo_best'])} | {f(s['wo_top2'])} | "
                    f"{f(s['day_t'])} | {f(s['best_share'])} | {f(s['worst_day'])} | {s.get('verdict', '')} | "
                    f"{'' if not p else str(p.get('mean_R_per_day')) + ', ' + str(p.get('t'))} |")
fin = r.get("copy_verdicts", {})
rows.append("")
rows += [f"- **{k}: {v}**" for k, v in fin.items()]
notes = notes.replace("RESULTS_COPY_TABLE", "\n".join(rows))
open(sys.argv[2], "w").write(notes)
