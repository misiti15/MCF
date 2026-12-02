"""ROUND 9 tables from out/results_{CHECK,T2}.json -> out/tables.md. Educational only - not financial advice."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
L = ["# ROUND 9 scored tables (LIVE-L primary)", "", "Educational only — not financial advice.", ""]
P = lambda x, d=3: "—" if x is None else (f"{x:+.{d}f}" if isinstance(x, float) else str(x))
pc = lambda x: "—" if x is None else f"{100 * x:.0f} %"
L += ["| Config | Split | n | Trades/day | R/trade | t | LR8+spr R | Green d / w / m | Up / down / flat R | Best-day share | "
      "Avg R w/o best day | Sharpe (ann.) | Rand-entry mean / p95 | Indicator effect | Sign-ctrl p95 (corrected, diag9) | L / S R | DSR |",
      "|" + "---|" * 17]
miss = []
DG = json.load(open(HERE / "out/diag_post.json")) if (HERE / "out/diag_post.json").exists() else {}
for sp in ("CHECK", "T2"):
    f = HERE / f"out/results_{sp}.json"
    if not f.exists():
        continue
    r = json.load(open(f))
    for k, v in r["configs"].items():
        s = v["stats"]
        L.append(f"| {k} | {sp} | {s['n']} | {s.get('tpd', 0):.2f} | {P(s.get('r'))} | {P(s.get('t'), 2)} | "
                 f"{P(v['stats_lr8'].get('r'))} | {pc(s.get('green_days'))} / {pc(s.get('green_weeks'))} / "
                 f"{pc(s.get('pos_months'))} | {P(s.get('up'))} / {P(s.get('down'))} / {P(s.get('flat'))} | "
                 f"{'—' if s.get('best_share') is None else f'{100 * s['best_share']:.0f} %'} | {P(s.get('r_wo_best'))} | "
                 f"{P(s.get('sharpe'), 2)} | {P(v['rand_entry_mean'])} / {P(v['rand_entry_p95'])} | "
                 f"{P(v['indicator_effect'])} | {P(DG.get(f'{k}|{sp}', {}).get('sign_ctrl_p95'))} | {P(s.get('r_L'))} / {P(s.get('r_S'))} | "
                 f"{v['deflated_sharpe']:.2f} |")
        miss.append(f"- {k} {sp}: strict misses: {', '.join(a for a, b in v['strict'].items() if not b) or 'none'}; "
                    f"SOLID misses: {', '.join(a for a, b in v['solid'].items() if not b) or 'none'}")
    L += [""]
L += ["", "## Per-criterion misses", ""] + miss + ["", "## Selection baseline (random time and side)", ""]
for sp in ("CHECK", "T2"):
    f = HERE / f"out/results_{sp}.json"
    if f.exists():
        for k, v in json.load(open(f))["selection_baseline"].items():
            L.append(f"- {sp} {k}: n {v['n']}, R {v['r']:+.3f}, LIVE-L cost {v['cost_R']:.3f}R, spread {v['spread_R']:.3f}R, "
                     f"|mid move| {v['absmid_R']:.3f}R, w {v['w_bps']:.0f} bps, quoted spread {v['spr_bps']:.1f} bps")
(HERE / "out/tables.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
