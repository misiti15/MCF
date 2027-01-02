"""GW7 post-hoc diagnostics (NOT counted; written AFTER scoring): SSR / gap-size splits and the BIGDN slice of the
population control. python diag.py OUTDIR  -> diag.json. Educational only - not financial advice."""
import importlib.util, json, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location("eg", HERE / "earngo2.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
W = Path(sys.argv[1]); T = pd.read_parquet(W / "trades.parquet"); m.no_locked(T.date)
sess = [x for x in m.MOD.sessions("2024-09-16", m.END) if not (m.LOCK[0] <= x <= m.LOCK[1])]
nF = sum(1 for x in sess if m.FIT(np.array([x]))[0]); nC = len(sess) - nF


def blk(t):
    F = m.FIT(t.date.to_numpy())
    return {"pooled": m.st(t, nF + nC), "fit": m.st(t[F], nF), "check": m.st(t[~F], nC)}


out = {}
for rule in "AB":
    sg = T[(T.rule == rule) & (T.kind == "sig") & (T.side == -1)]
    out[f"{rule}-short_ssr"] = blk(sg[sg.ssr]); out[f"{rule}-short_nossr"] = blk(sg[~sg.ssr])
    out[f"{rule}-short_gap_le_-10"] = blk(sg[sg.gap <= -10]); out[f"{rule}-short_gap_gt_-10"] = blk(sg[sg.gap > -10])
pp = T[(T.rule == "popAB") & (T.side == -1)]
for g in (-5, -7, -8, -10, -12, -15):
    out[f"BIGDN_gap_le_{g}"] = blk(pp[pp.gap <= g])
b = pp[pp.gap <= -10]
out["BIGDN_2x_costs"] = blk(b.assign(r=b.r - (b.r_gross - b.r)))
out["BIGDN_gross"] = blk(b.assign(r=b.r_gross))
out["BIGDN_by_season"] = {nm: m.st(b[b.date.between(a, z)], 1) for nm, a, z in m.SEASONS}
pl = T[(T.rule == "popAB") & (T.side == 1)]
out["pop_long_gap_ge_10"] = blk(pl[pl.gap >= 10])
(W / "diag.json").write_text(json.dumps(out, indent=1, default=str)); (HERE / "diag.json").write_text(json.dumps(out, indent=1, default=str))
