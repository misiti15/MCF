"""ROUND 12 tables: out/rescore12.json (exact re-score from committed per-trade tables) -> out/tables.md, plus an
APPROXIMATE R-only shift for the frozen rows with no committed per-trade table (mechanism, round 3, neutral) from their
committed summary stats: R(P11) ~ R(LR8 + median spread) - (A x legs + 3 bps x stop share) / mean width; t scaled by the
same ratio (daily dispersion assumed unchanged). Green days / weeks / months cannot be recomputed for those rows.
PROPOSAL-ONLY cost models; nothing here is a pass. Educational only - not financial advice."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent; S = HERE.parent
P = json.load(open(S / "round11/out/params11.json")); A = {"P11-pt": P["pt_rt_bps"], "P11-hi": P["hi_rt_bps"]}
R = json.load(open(HERE / "out/rescore12.json"))
f = lambda v, d=3: "—" if v is None else f"{v:+.{d}f}"
p = lambda v: "—" if v is None else f"{100 * v:.0f}%"
L = ["# Round 12 tables (information only; P11 models are a PROPOSAL, not approved)", "",
     "Educational only — not financial advice.", "",
     "## A. Exact re-score from committed per-trade tables",
     "R/trade (day-clustered t). Strict = 7 criteria, SOLID = 5 (R > 0, t ≥ 2, green days ≥ 55 %, green weeks ≥ 60 %, "
     "Sharpe ≥ 1.5). Control: 'exact' = recomputed, '≈' = scored p95 shifted by the row's own cost change.", "",
     "| Row | Split | n | med w bps | LIVE-L | P11-pt | P11-hi | P11-hi gd / gw / pm | P11-hi up / down / flat | best-day share | ctrl p95 (P11-hi) | DSR (N 3.13M) | strict L / pt / hi | SOLID L / pt / hi |",
     "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for k, v in R.items():
    rnd, cfg, sp = k.split("|"); a, b, c = v["LIVE-L"], v["P11-pt"], v["P11-hi"]
    L.append(f"| {rnd.replace('round', 'r')} {cfg} | {sp} | {v['n']} | {v['w_med_bps']:.0f} | {f(a['r'])} ({a['t']:+.2f}) | "
             f"{f(b['r'])} ({b['t']:+.2f}) | **{f(c['r'])} ({c['t']:+.2f})** | {p(c['green_days'])} / {p(c['green_weeks'])} / "
             f"{p(c['pos_months'])} | {f(c['up'])} / {f(c['down'])} / {f(c['flat'])} | {p(c['best_share'])} | "
             f"{f(c['ctrl_p95'])} {'exact' if v['control_kind'] == 'exact' else '≈'} | {c['dsr']:.3f} | "
             f"{a['strict_n']} / {b['strict_n']} / {c['strict_n']} of 7 | {a['solid_n']} / {b['solid_n']} / {c['solid_n']} of 5 |")
n_pass = sum(v[m]["strict_pass"] or v[m]["solid_pass"] for v in R.values() for m in ("P11-pt", "P11-hi"))
L += ["", f"Rows re-scored: {len(R)} (row × split). Rows meeting strict or SOLID under P11-pt or P11-hi: **{n_pass}**.", ""]

L += ["## B. Approximate R-only shift (no committed per-trade table)", "",
      "| Row | Split | mean w bps | LIVE-L R (t) | LR8+spread R (t) | ≈ P11-pt R (t) | ≈ P11-hi R (t) | note |", "|---|---|---|---|---|---|---|---|"]
APPROX = {}


def approx(name, sp, w, rl, tl, rs, ts, legs, stop_share, note):
    out = {}
    for m, al in A.items():
        r = rs - (al * legs + 3.0 * stop_share) / w
        out[m] = (r, ts * r / rs if rs else None)
    APPROX[f"{name}|{sp}"] = dict(w=w, livel=(rl, tl), lr8s=(rs, ts), **{m: v for m, v in out.items()})
    g = lambda x: "—" if x is None else f"{x:+.2f}"
    L.append(f"| {name} | {sp} | {w:.0f} | {rl:+.3f} ({g(tl)}) | {rs:+.3f} ({g(ts)}) | {out['P11-pt'][0]:+.3f} ({g(out['P11-pt'][1])}) | "
             f"{out['P11-hi'][0]:+.3f} ({g(out['P11-hi'][1])}) | {note} |")


M = json.load(open(S / "mechanism/out/results.json"))
for fam in M.values():
    for c, v in fam.items():
        for sp in ("CHECK", "T2"):
            x = v[sp]
            approx(f"mech {c}", sp, x["width_bps"], x["livel"]["r"], x["livel"]["t"], x["lr8s"]["r"], x["lr8s"]["t"], 1,
                   x["stop_rate"], "1 leg")
R3 = json.load(open(S / "round3/out/results.json"))
for c, v in R3.items():
    for sp in ("CHECK", "T2"):
        x = v.get(sp)
        if not x or "livel" not in x or not x.get("gross"):
            continue
        approx(f"r3 {c}", sp, x["gross_bps"] / x["gross"], x["livel"]["r"], x["livel"]["t"], x["lr8s"]["r"], x["lr8s"]["t"], 1, 1.0,
               "w from gross bps / gross R; stop share unknown → 3 bps on all" + ("; B-HOLD split" if c.startswith("B") else ""))
for x in json.load(open(S / "neutral/out/results.json")):
    if x["split"] in ("CHECK", "T2"):
        approx(f"neutral {x['id']}", x["split"], x["cost_bps"] / x["cost_R"], x["r"], x["t"], x["r_lr8s"], x["t_lr8s"], 2,
               x["stop_rate"], "pair: 2 legs (|β| ≈ 1 assumed)")
json.dump(APPROX, open(HERE / "out/approx12.json", "w"), indent=1)
(HERE / "out/tables.md").write_text("\n".join(L) + "\n")
print("\n".join(L[-40:]))
