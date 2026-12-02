"""Round 5: markdown tables from out/results.json -> out/tables.md. Educational only - not financial advice."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = json.load(open(HERE / "out" / "results.json"))
IDS = ["G1", "G2", "G3", "G4", "G5", "X1", "X2", "X3"]


def row(s):
    if not s.get("n"):
        return "no trades"
    return (f"{s['r']:+.3f} · {s['t']:+.2f} · {s['green_d']:.0%} · {s['green_w']:.0%} · {s['pos_m']:.0%} · {s['per_day']:.0f}/d "
            f"· gross {s['gross']:+.3f} · cost {s['cost']:.3f}")


L = ["# Round 5 tables (LIVE-L; R/trade · day-clustered t · green days · green weeks · positive months · trades/day)", "",
     "*Educational only — not financial advice.*", ""]
for uni in ("active", "all"):
    L += [f"## Universe: {uni} setups", "", "| ID | CHECK | T2 | random gate R mean / p95 (CHECK; T2) | SOLID C/T | DSR C/T |", "|---|---|---|---|---|---|"]
    c, t = R[f"CHECK_{uni}"], R[f"T2_{uni}"]
    for k in ("ungated", "ungated_bal"):
        L.append(f"| {k} | {row(c[k])} | {row(t[k])} | | | |")
    for i in IDS:
        L.append(f"| {i} | {row(c[i])} | {row(t[i])} | {c[i]['rand_r_mean']:+.3f} / {c[i]['rand_r_p95']:+.3f}; {t[i]['rand_r_mean']:+.3f} / {t[i]['rand_r_p95']:+.3f} "
                 f"| {'Y' if c[i]['solid'] else 'n'}/{'Y' if t[i]['solid'] else 'n'} | {c[i]['dsr']:.3f}/{t[i]['dsr']:.3f} |")
    L += ["", "### Per-criterion misses (strict)", "", "| ID | CHECK misses | T2 misses |", "|---|---|---|"]
    for i in IDS:
        L.append(f"| {i} | {'; '.join(c[i]['misses']) or 'none'} | {'; '.join(t[i]['misses']) or 'none'} |")
    L += ["", "### SPY day type (total R up / down / flat) and best-day share", "", "| ID | CHECK | T2 |", "|---|---|---|"]
    for i in ["ungated"] + IDS:
        f = lambda s: (f"{s['up']:+.0f} / {s['down']:+.0f} / {s['flat']:+.0f}; best day "
                       + ("n/a" if s['best_share'] != s['best_share'] else f"{s['best_share']:.0%}") + f"; long {s['long_share']:.0%}") if s.get("n") else "-"
        L.append(f"| {i} | {f(c[i])} | {f(t[i])} |")
    L += ["", "### Per-setup effect vs the ungated book (setups with >= 10 ungated book trades; R/trade change)", "",
          "| ID | CHECK: improve / worsen (mean +Δ / mean −Δ; dropped out) | T2 |", "|---|---|---|"]
    for i in IDS:
        f = lambda p: (f"{p['improve']} / {p['worsen']} of {p['n_scored']} (+{p['mean_delta_improve']:.3f} / {p['mean_delta_worsen']:+.3f}; "
                       f"{p['dropped_out']} with < 5 kept)")
        L.append(f"| {i} | {f(c[i]['per_setup'])} | {f(t[i]['per_setup'])} |")
    L.append("")
(HERE / "out" / "tables.md").write_text("\n".join(L))
print("\n".join(L))
