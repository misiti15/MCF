"""ROUND 13 tables from out/results13.json -> out/tables.md. Educational only - not financial advice."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = json.load(open(HERE / "out" / "results13.json"))
CF = json.load(open(HERE / "out" / "configs13.json"))
VN = {"LIVE": "LIVE-L", "P11HI": "P11-hi (proposal)", "LR8S": "LR8+spread"}
L = ["# STEADY_1201 round 13 — tables (scored once)", "", "*Educational only — not financial advice.*", ""]


def pct(x):
    return f"{100 * x:.0f}%"


for v in ("LIVE", "P11HI", "LR8S"):
    L += [f"## {VN[v]}", "",
          "| Cfg | Split | units | trades/day | R/trade | t | green d | green w | pos m | SPY up / down / flat (R) | best-day share | "
          "R w/o best day | Sharpe | DSR | random p95 | strict | SOLID |", "|" + "---|" * 17]
    for cid in CF:
        for sp in ("CHECK", "T2"):
            s = R[f"{cid}|{sp}|{v}"]
            bs = "n/a (total ≤ 0)" if s["best_share"] != s["best_share"] else pct(s["best_share"])
            L.append(f"| {cid} | {sp} | {len(CF[cid]['units'])} | {s['tpd_raw']:.1f} | {s['r']:+.4f} | {s['t']:+.2f} | "
                     f"{pct(s['green_d'])} | {pct(s['green_w'])} | {pct(s['pos_m'])} | {s['up']:+.1f} / {s['down']:+.1f} / "
                     f"{s['flat']:+.1f} | {bs} | {s['r_wo_best']:+.4f} | {s['sharpe']:+.2f} | {s['dsr']:.3f} | "
                     f"{s['rand_p95']:+.4f} | {s['strict_n']}/9 | {s['solid_n']}/5 |")
    L.append("")

L += ["## Strict / SOLID misses (LIVE-L)", ""]
for cid in CF:
    for sp in ("CHECK", "T2"):
        s = R[f"{cid}|{sp}|LIVE"]
        ms = [k for k, ok in s["strict"].items() if not ok]
        mo = [k for k, ok in s["solid"].items() if not ok]
        L.append(f"- **{cid} {sp}**: strict misses {', '.join(ms) or 'none'}; SOLID misses {', '.join(mo) or 'none'}")
L.append("")

L += ["## One-big-day check and sleeves (LIVE-L)", "",
      "| Cfg | Split | total R | best day | best-day R share | avg R/trade w/o best day | worst day R | long-setup R | short-setup R | in-play R |",
      "|" + "---|" * 10]
for cid in CF:
    for sp in ("CHECK", "T2"):
        s = R[f"{cid}|{sp}|LIVE"]
        bs = "n/a" if s["best_share"] != s["best_share"] else pct(s["best_share"])
        L.append(f"| {cid} | {sp} | {s['tot']:+.1f} | {s['best_day']} | {bs} | {s['r_wo_best']:+.4f} | {s['worst_day']:+.1f} | "
                 f"{s['long_tot']:+.1f} | {s['short_tot']:+.1f} | {s['inplay_tot']:+.1f} |")
L.append("")

L += ["## Per-unit and per-family contribution (owner remedies rule; weighted total R on the split, LIVE-L)", "",
      "| Cfg | Split | units help / hurt | R from helpers / hurters | drop-one Sharpe: help / hurt | families help / hurt | worst families (R) | top helpers | top hurters |",
      "|" + "---|" * 9]
for cid in CF:
    for sp in ("CHECK", "T2"):
        c = R[f"{cid}|{sp}|LIVE"]["contrib"]
        wf = ", ".join(f"{k} {v:+.1f}" for k, v in list(c["fam_R"].items())[:3])
        th = ", ".join(f"{u[:22]} {r:+.1f}" for u, r in c["top_help"][:3])
        tu = ", ".join(f"{u[:22]} {r:+.1f}" for u, r in c["top_hurt"][:3])
        L.append(f"| {cid} | {sp} | {c['help']} / {c['hurt']} | {c['help_R']:+.1f} / {c['hurt_R']:+.1f} | "
                 f"{c['sharpe_help']} / {c['sharpe_hurt']} | {c['fam_help']} / {c['fam_hurt']} | {wf} | {th} | {tu} |")
L.append("")
(HERE / "out" / "tables.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
