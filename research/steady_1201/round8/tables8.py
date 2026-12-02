"""ROUND 8 tables from out/results_SPLIT.json -> out/tables.md. Educational only - not financial advice."""
import json, sys
from pathlib import Path
HERE = Path(__file__).parent
splits = sys.argv[1:] or ["FIT", "CHECK", "T2"]
f = lambda x, d=3: "—" if x is None else (f"{x:+.{d}f}" if isinstance(x, (int, float)) else str(x))
p = lambda x: "—" if x is None else f"{100 * x:.0f} %"
L = ["# ROUND 8 tables", "", "Educational only — not financial advice.", ""]
L += ["## Configs (rule N primary; P = pessimistic queue; NL = +1 s latency)", "",
      "| Config | Split | n | Fill | R | t | R (P) | t (P) | R (NL) | R adj | Gross bps | Spread capt bps | Cost bps | Net bps | Green d / w / m | Up / down / flat | Best-day share | R w/o best | Sign ctrl mean / p95 | DSR |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
R = {s: json.load(open(HERE / f"out/results_{s}.json")) for s in splits}
for k in R[splits[0]]["configs"]:
    for s in splits:
        c = R[s]["configs"][k]; n = c["N"]; d = c["N_diag"]
        L.append(f"| {k} | {s} | {n.get('n')} | {p(d['fill_rate'])} | {f(n.get('r'))} | {f(n.get('t'), 1)} | {f(c['P'].get('r'))} | {f(c['P'].get('t'), 1)} | "
                 f"{f(c['NL'].get('r'))} | {f(c['N_adj'].get('r'))} | {f(d['gross'], 1)} | {f(d['spread_capt'], 1)} | {f(d['cost'], 1)} | {f(d['net_bps'], 1)} | "
                 f"{p(n.get('green_days'))} / {p(n.get('green_weeks'))} / {p(n.get('pos_months'))} | {f(n.get('up'))} / {f(n.get('down'))} / {f(n.get('flat'))} | "
                 f"{p(n.get('best_share'))} | {f(n.get('r_wo_best'))} | {f(c['sign_ctrl_mean'])} / {f(c['sign_ctrl_p95'])} | {c['deflated_sharpe']:.2f} |")
L += ["", "## Adverse selection (rule N, all orders of each config)", "",
      "| Config | Split | Fill L / S | Market-entry gross filled / unfilled (bps) | Mid move from post, filled / unfilled (bps) | Drift to cancel end, filled (bps) | Exit passive share |",
      "|---|---|---|---|---|---|---|"]
for k in R[splits[0]]["configs"]:
    for s in splits:
        d = R[s]["configs"][k]["N_diag"]
        L.append(f"| {k} | {s} | {p(d['fill_rate_L'])} / {p(d['fill_rate_S'])} | {f(d['mkt_gross_filled'], 1)} / {f(d['mkt_gross_unfilled'], 1)} | "
                 f"{f(d['mid_from_post_filled'], 1)} / {f(d['mid_from_post_unfilled'], 1)} | {f(d['drift_to_cancel_end_filled'], 1)} | {p(d['exit_passive'])} |")
L += ["", "## Gross vs net by hold (every signal order, K = all candidates, passive exit, rule N)", "",
      "| Split | Set | Kind | Hold | Cancel | Fill | Mid move all orders | Mid move filled | Spread capt | Gross | Cost | Net bps | R |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for s in splits:
    for d in R[s]["diag_by_hold"]:
        if d["C"] not in (2, 10):
            continue
        L.append(f"| {s} | {d['set']} | {d['kind']} | {d['H']} | {d['C']} | {p(d['fill_rate'])} | {f(d['mid_all'], 1)} | {f(d['mid_from_post_filled'], 1)} | "
                 f"{f(d['spread_capt'], 1)} | {f(d['gross'], 1)} | {f(d['cost'], 1)} | {f(d['net_bps'], 1)} | {f(d['R'])} |")
L += ["", "## Bar IC of S (close-to-close, includes bid-ask bounce)", ""]
for s in splits:
    L.append(f"- {s}: " + "; ".join(f"{h} min IC {v['ic']:+.3f} (t {v['t']:.1f})" for h, v in R[s]["bar_ic"].items()))
L += ["", "## Per-criterion misses (✗ = missed; rule N / rule P)", ""]
crit = list(R[splits[0]]["configs"]["R8A"]["strict"].keys()); sc = list(R[splits[0]]["configs"]["R8A"]["solid"].keys())
L += ["| Config | Split | " + " | ".join(crit) + " | SOLID: " + " | ".join(sc) + " |", "|---" * (2 + len(crit) + len(sc)) + "|"]
for k in R[splits[0]]["configs"]:
    for s in splits:
        c = R[s]["configs"][k]
        m = lambda a, b: ("✓" if a else "✗") + "/" + ("✓" if b else "✗")
        L.append(f"| {k} | {s} | " + " | ".join(m(c["strict"][x], c["P_strict"][x]) for x in crit) + " | " +
                 " | ".join(m(c["solid"][x], c["P_solid"][x]) for x in sc) + " |")
open(HERE / "out/tables.md", "w").write("\n".join(L) + "\n")
print("\n".join(L))
