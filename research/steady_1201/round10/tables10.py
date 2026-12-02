"""ROUND 10 tables from out/results_{CHECK,T2}.json -> out/tables.md. Educational only - not financial advice."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
P = lambda x, d=3: "—" if x is None else (f"{x:+.{d}f}" if isinstance(x, float) else str(x))
pc = lambda x: "—" if x is None else f"{100 * x:.0f} %"
L = ["# ROUND 10 scored tables (LIVE-L primary)", "", "Educational only — not financial advice.", "",
     "| Config | Split | n | Trades/day | R/trade | t | LR8+spr R | Green d / w / m | Up / down / flat R | Best-day share | "
     "Avg R w/o best day | Sharpe (ann.) | Rand-entry mean / p95 | Indicator effect | Sign-ctrl p95 | mid / spread / cost / hedge R | "
     "L / S R | Mkt-entry R | DSR | Strict | SOLID |", "|" + "---|" * 21]
miss = []
for sp in ("CHECK", "T2"):
    f = HERE / f"out/results_{sp}.json"
    if not f.exists():
        continue
    r = json.load(open(f))
    for k, v in r["configs"].items():
        s = v["stats"]
        bs = s.get("best_share")
        L.append(f"| {k} | {sp} | {s['n']} | {s.get('tpd', 0):.2f} | {P(s.get('r'))} | {P(s.get('t'), 2)} | "
                 f"{P(v['stats_lr8'].get('r'))} | {pc(s.get('green_days'))} / {pc(s.get('green_weeks'))} / "
                 f"{pc(s.get('pos_months'))} | {P(s.get('up'))} / {P(s.get('down'))} / {P(s.get('flat'))} | "
                 f"{'— (total ≤ 0)' if bs is None else f'{100 * bs:.0f} %'} | {P(s.get('r_wo_best'))} | "
                 f"{P(s.get('sharpe'), 2)} | {P(v['rand_entry_mean'])} / {P(v['rand_entry_p95'])} | "
                 f"{P(v['indicator_effect'])} | {P(v['sign_ctrl_p95'])} | {P(v['mid_R'])} / {P(v['spread_R'])} / "
                 f"{P(v['cost_R'])} / {P(v['hedge_R'])} | {P(s.get('r_L'))} / {P(s.get('r_S'))} | "
                 f"{P(v['stats_mkt_entry'].get('r'))} | {v['deflated_sharpe']:.2f} | "
                 f"{'PASS' if v['strict_pass'] else 'fail'} | {'PASS' if v['solid_pass'] else 'fail'} |")
        miss.append(f"- {k} {sp}: strict misses: {', '.join(a for a, b in v['strict'].items() if not b) or 'none'}; "
                    f"SOLID misses: {', '.join(a for a, b in v['solid'].items() if not b) or 'none'}")
    L.append("")
L += ["## Per-criterion misses", ""] + miss
(HERE / "out/tables.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
