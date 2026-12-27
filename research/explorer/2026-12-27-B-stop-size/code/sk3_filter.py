"""B17 skeptic 3 (POST HOC): price part and stop effect among trades that would pass the live 0.15R cost filter at 0.25 ATR, and the one repeating cell (10% day up, follow) over both periods. env B16_DATA. Educational only - not financial advice."""
import numpy as np, pandas as pd
from pathlib import Path
import score as S
RES = Path(__file__).resolve().parents[1] / "results"; R = []; keep = {}
for rg, lo, hi in (("old", "2021-04-01", "2024-09-30"), ("new", "2025-05-28", "2026-12-23")):
    days = np.load(S.D / f"days_{rg}.npy", allow_pickle=True); kp = np.flatnonzero((days >= lo) & (days <= hi)); T = len(kp)
    c = ["src", "fam", "t", "k", "style", "cent", "atrbp", "gap3"] + [f"{v}{x}{s}" for x in "HT" for s in S.TAG for v in ("g", "k")] + [f"hH{s}" for s in S.TAG]
    e = pd.read_parquet(S.D / f"trades_{rg}.parquet", columns=c, filters=[("t", ">=", int(kp[0])), ("t", "<=", int(kp[-1])), ("src", "in", [0, 1])]); e = e[e[[x for x in c if x[0] in "gh" and x != "gap3"]].notna().all(axis=1)].reset_index(drop=True); d = e.t.to_numpy(int) - kp[0]; C = S.costs(e); px = 100 / e.cent.to_numpy(float); ab = e.atrbp.to_numpy(float); ok = (4 + 2 * px / 100) / (px * .25 * ab / 1e4 * 100) <= .15; W = S.draws(T, 61); src = e.src.to_numpy(); cell = e.fam.to_numpy(int) * 10 + (e["style"].to_numpy(int) > 0)
    for nm, m in (("events, pass filter", (src == 0) & ok), ("events, fail filter", (src == 0) & ~ok), ("pool, pass filter", (src == 1) & ok), ("pool, fail filter", (src == 1) & ~ok), ("10% day up, follow", (src == 0) & (cell == 611))):
        if not m.any(): continue
        n = np.bincount(d[m], minlength=T).astype(float)
        for s in S.WIDE:
            g = (e[f"gH{s}"] - e["gH25"]).to_numpy(float); h = (e[f"hH{s}"] - e["hH25"]).to_numpy(float); b = g - C["H", s] + C["H", "25"]; r = dict(period="MAIN" if rg == "old" else "RECENT", group=nm, stop=S.TAG[s], n=int(m.sum()), days=int((n > 0).sum()))
            for w, y in (("price_bp", g), ("price_nospy", h), ("effect_bp", b)):
                z = np.bincount(d[m], y[m], minlength=T); mu, u = S.infl(z, n); t, _, se = S.stud(np.float64(mu), u, W); r |= {w: mu, w + "_t": float(t)}
                if w == "price_bp": i = z.argmax(); r |= dict(wo_best=(z.sum() - z[i]) / (n.sum() - n[i]), se=float(se))
            R.append(r)
o = pd.DataFrame(R); o.to_csv(RES / "sk3_filter.csv", index=False, float_format="%.4f"); pd.set_option("display.width", 220); print(o.round(3).to_string())
for s in (.5, 1.):
    q = o[(o.group == "10% day up, follow") & (o.stop == s)]; w = 1 / q.se ** 2; print("10% up follow both periods, stop", s, "price", round((q.price_bp * w).sum() / w.sum(), 2), "t", round((q.price_bp * w).sum() / w.sum() ** .5, 2))
