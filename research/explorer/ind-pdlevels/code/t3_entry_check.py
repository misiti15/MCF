"""I16 / T3 Live, BLIND fidelity check (inputs only, no R): does the reading rebuilt by t3_entry.py satisfy each USES setup's OWN prior-day condition at the entry bar?
PD_DIST setups: the parsed `dist_pdh_atr` / `dist_pdl_atr` condition; CWT14 failed breaks: the close is back inside the level; ST1: inside yesterday's range; ST5: above yesterday's high.
usage: t3_entry_check.py SCRATCH RESULTS      Educational only - not financial advice."""
import re, sys
from pathlib import Path
import pandas as pd
SC, RES = map(Path, sys.argv[1:3]); t = pd.read_parquet(SC / "t3_entry.parquet"); R = pd.read_csv(RES / "t3_live_rules.csv"); assert "r" not in t.columns and "r_multiple" not in t.columns
print("BLIND fidelity check (inputs only): does the reading rebuilt here satisfy the setup's own prior-day condition at the entry bar? USES / PD_DIST setups, all accounts"); tot = ok = 0
for r in R[R.subgroup == "PD_DIST"].itertuples():
    g = t[(t.setup == r.setup) & t.dist_pdh_atr.notna()]
    if not len(g): continue
    for col, op, v in re.findall(r"(dist_pd[hl]_atr) (<=|>=) (-?[\d.]+)", r.rule):
        x = g[col]; s = (x <= float(v)) if op == "<=" else (x >= float(v)); near = ((x - float(v)).abs() <= .05) | s; tot += len(g); ok += int(s.sum())
        print(f"  {r.setup[:70]:70s} {col} {op} {v}: trades {len(g)}, condition true {s.mean():.3f}, true or within 0.05 ATR {near.mean():.3f}, median {x.median():+.3f}")
print(f"all PD_DIST conditions: {ok} of {tot} trade-conditions true = {ok / max(tot, 1):.4f}")
for pat, col in (("CWT14-failbrk-pdl", "dist_pdl_atr"), ("CWT14-failbrk-pdh", "dist_pdh_atr")):
    g = t[t.setup.str.startswith(pat) & t[col].notna()]; x = g[col]
    print(f"{pat}* (close back inside the level at the signal bar -> {col} > 0): trades {len(g)}, share > 0 {float((x > 0).mean()):.4f}, median {x.median():+.3f}, 5% {x.quantile(.05):+.3f}, 95% {x.quantile(.95):+.3f}")
g = t[t.setup.str.startswith("ST1-ordn") & t.pd_zone.notna()]; print("ST1 (pd_inside): trades", len(g), "share inside yesterday's range", round(float((g.pd_zone.abs() == 1).mean()), 4))
g = t[t.setup.str.startswith("ST5-pdbrk") & t.pd_zone.notna()]; print("ST5 (close crosses above PDH): trades", len(g), "share above PDH", round(float((g.pd_zone == 2).mean()), 4))
