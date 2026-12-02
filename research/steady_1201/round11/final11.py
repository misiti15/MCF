"""ROUND 11 (cost audit): assemble out/tables.md from tab11.py (out/tables_part1.md) and rescore11.py (out/rescore11.json)
+ the decision-latency drift and the per-row LIVE-L overstatement with CIs. Usage: python final11.py DATADIR.
Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "round6"))
import feat11 as F, r6lib as R6  # noqa: E402

D = Path(sys.argv[1]); O = HERE / "out"
L = open(O / "tables_part1.md").read().rstrip().split("\n")
P = json.load(open(O / "params11.json")); RS = json.load(open(O / "rescore11.json")); S = json.load(open(O / "summary11.json"))
f = pd.read_parquet(D / "fills11.parquet")
e = f[(f.role == "entry_mkt") & f.ref_price.notna()].copy()
e["pre"] = e.s * ((e.sub_bid + e.sub_ask) / 2 - e.ref_price) / e.ref_price * 1e4
t = F.boot(e, "pre"); tip = F.boot(e[(e.tod == "10:00-11:30")], "pre")
L += ["", "## 6. Decision latency (not slippage): live entries are submitted ~75 s after the decision bar closes", "",
      f"Live bar_age at submission: median {e.bar_age_min.median():.2f} min. Mid move decision-bar close → submission, in the "
      f"trade's direction (Primary): all {F.fmt(t)} bps; 10:00-11:30 {F.fmt(tip)} bps. Rounds 9-10 price entries at the real "
      "quote at decision + 2 s, so this gap is not charged there; it is small and not adverse on these fills "
      "(≈ 0.001R at the rounds 9-10 widths), but it is strategy-dependent and is NOT measured for the R9/R10 signals.", ""]
# overstatement per row: LIVE-L b x w minus the measured exc (entry + 15:55 exit), CI from the exc CIs
L += ["## 7. LIVE-L vs measured non-spread cost on the R9D / R9F / R10B / R10F trades", "",
      "| Row | Split | n | median w bps | LIVE-L b×w bps | b×w R | measured exc RT bps [95 % CI] | overstatement R [95 % CI] |",
      "|---|---|---|---|---|---|---|---|"]
ent, ex = P["entry_exc"], P["exit1555_exc"]
for sp in ("CHECK", "T2"):
    for rnd, name in (("round9", "R9D"), ("round9", "R9F"), ("round10", "R10B"), ("round10", "R10F")):
        T = pd.read_csv(HERE.parent / rnd / "out" / f"trades_{sp}.csv.gz"); T = T[T.cfg == name]
        bw = R6.bterm(T.px.to_numpy()) * T.w.to_numpy(); iw = (1 / T.w).mean()
        m, lo, hi = ent[2] + ex[2], ent[3] + ex[3], ent[4] + ex[4]
        L.append(f"| {name} | {sp} | {len(T)} | {T.w.median():.0f} | {bw.mean():.1f} | {(bw / T.w).mean():.4f} | "
                 f"{m:+.2f} [{lo:+.2f}, {hi:+.2f}] | {(bw / T.w).mean() - m * iw:+.4f} [{(bw / T.w).mean() - hi * iw:+.4f}, {(bw / T.w).mean() - lo * iw:+.4f}] |")
L += ["", "## 8. Re-scored rows (spread at the real NBBO unchanged; only the non-spread cost changes)", "",
      "Random-entry p95 shifted by each row's own mean cost change (approximate: its quote cache no longer exists). "
      "Strict = 7 criteria, SOLID = 5 (round-10 definition incl. Sharpe ≥ 1.5).", "",
      "| Row | Split | Cost model | n | cost R (bps) | R/trade | t | Green d / w / m | Up / down / flat R | Sharpe | Avg R w/o best day | Strict | SOLID |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for k, v in RS.items():
    name, sp, model = k.split("|")
    fl = lambda x: "—" if x is None else f"{x:+.3f}"
    L.append(f"| {name} | {sp} | {model} | {v['n']} | {v['cost_R']:.4f} ({v['cost_bps']:.1f}) | {v['r']:+.4f} | {v['t']:+.2f} | "
             f"{v['green_days']:.0%} / {v['green_weeks']:.0%} / {v['pos_months']:.0%} | {fl(v['up'])} / {fl(v['down'])} / {fl(v['flat'])} | "
             f"{v['sharpe']:+.2f} | {v['r_wo_best']:+.4f} | {'pass' if v['strict_pass'] else 'fail'} ({sum(v['strict'].values())}/7) | "
             f"{'pass' if v['solid_pass'] else 'fail'} ({sum(v['solid'].values())}/5) |")
L += ["", "Rule-change context: LR8 fee rates live 2026-11-12 (inside CHECK and inside the audited fill window "
      "2026-10-06..2026-12-01; fees are charged identically in every model above). Execution rules effective inside the "
      "fill window: Primary position size ~$5k then ~$4k (2026-10-28), Testing cost filter CF (2026-10-30), LR1 half-day "
      "flatten + LR7 flatten retries (2026-11-12), TSZ1 half-size testing lots (2026-11-17), recorded live quotes "
      "(2026-11-18), U9-TGT quote check (2026-11-19), stop-price rounding (2026-11-20), BRAKE-BURST (2026-11-23); ARENA-U2 "
      "sizing (2026-12-02) is after it. None changes how a market order is filled against the NBBO.", ""]
open(O / "tables.md", "w").write("\n".join(L) + "\n")
(O / "tables_part1.md").unlink()
print("\n".join(L[-60:]))
