"""Skeptic, TEST 2: rebuild VWAP readings from raw 1-min bars, cut at the end of bar b, and compare with the pack. Also reruns the live forward check. 2-year backtest bars + Live guesses. Educational only."""
import json, os
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
PK, O, B1 = Path(os.environ["PACK"]), Path(os.environ["T2OUT"]), Path(os.environ["BARS1"]); m = json.load(open(PK / "meta.json")); D, S = m["dates"], m["symbols"]; rg = np.random.default_rng(3); G = {f: np.load(PK / f"{f}.npy", mmap_mode="r") for f in ("v_pct", "v_sd", "v_side", "v_cross", "v_slope5", "v_spy_sd", "v_qqq_pct", "v_breadth", "vwap_atr")}; ATR = np.load(PK / "raw_atr.npy", mmap_mode="r")
def rd(s, t0, t1): x = pd.read_parquet(B1 / f"{s}.parquet"); x.index = x.index.tz_convert("America/New_York"); return x[(x.index >= t0) & (x.index < t1)]
def read(s, d, b):
    o = pd.Timestamp(d + " 09:30", tz="America/New_York"); x = rd(s, o, o + pd.Timedelta(minutes=3 * (b + 1)))          # nothing after bar b exists here
    if not len(x): return None
    tp, v, c = ((x.high + x.low + x.close) / 3).to_numpy(float), x.volume.to_numpy(float), x.close.to_numpy(float); k = ((x.index - o).total_seconds() // 180).to_numpy(int); cv = v.cumsum(); vw = (tp * v).cumsum() / cv; var = np.sqrt(max((v * (tp - vw[-1]) ** 2).sum() / cv[-1], 0))
    g = pd.DataFrame({"k": k, "c": c, "w": vw}).groupby("k").last().reindex(range(b + 1)).ffill(); e = np.sign(g.c - g.w).to_numpy(); fl = [i for i in range(1, b + 1) if e[i] != e[i - 1] and e[i] != 0 and np.isfinite(e[i - 1])]
    return dict(v_pct=(c[-1] / vw[-1] - 1) * 100, v_sd=np.clip((c[-1] - vw[-1]) / var, -8, 8) if var > 0 else np.nan, v_cross=sum(i >= m["g0"] for i in fl), slope=g.w.iloc[-1] - g.w.iloc[-6] if b >= 5 else np.nan)
q = []
for _ in range(150):
    i, j, b = rg.integers(103, len(D)), rg.integers(200), int(rg.integers(6, 126)); r = read(S[j], D[i], b)
    if r is None or not np.isfinite(G["v_pct"][i, b - 6, j]): continue
    q.append(dict(d=D[i], s=S[j], b=b, **{"my_" + k: r[k] for k in ("v_pct", "v_sd", "v_cross")}, my_v_slope5=np.clip(r["slope"] / ATR[i, b, j], -20, 20), **{k: float(G[k][i, b - 6, j]) for k in ("v_pct", "v_sd", "v_cross", "v_slope5")}))
q = pd.DataFrame(q)
for k in ("v_pct", "v_sd", "v_cross", "v_slope5"): print(k, len(q), "max abs diff", (q[k] - q["my_" + k]).abs().max().round(5), "corr", round(q[k].corr(q["my_" + k]), 6), "within 1%:", ((q[k] - q["my_" + k]).abs() <= .01 * q["my_" + k].abs() + .002).mean().round(3))
for i, b in [(200, 20), (300, 60), (400, 100)]:
    a, z = read("SPY", D[i], b), read("QQQ", D[i], b); br = [r["v_pct"] > 0 for s in S if (r := read(s, D[i], b)) is not None]; j = S.index("AAPL"); print("market", D[i], b, "spy", round(a["v_sd"], 3), G["v_spy_sd"][i, b - 6, j], "qqq", round(z["v_pct"], 4), G["v_qqq_pct"][i, b - 6, j], "breadth", round(np.mean(br), 3), G["v_breadth"][i, b - 6, j])
g = pd.concat([pd.read_csv(f, dtype={"date": str}) for f in sorted(Path(os.environ["GUESSES"]).glob("2026-12-*.csv"))]); g = g[(g.date >= "2026-12-10") & (g.date <= "2026-12-24") & (g.backfill == 0) & g.p_v2.notna() & g.outcome.notna()]
ix = np.load(O / "idx_2026-12.npy"); P = {v: pd.Series(np.load(O / f"{v}_2026-12.npy").astype(float), ix) for v in ("PLUS", "FULL")}; r = (g.date.map({d: i for i, d in enumerate(D)}) * 121 + g.b - m["g0"]) * 200 + g.symbol.map({s: i for i, s in enumerate(S)}); lg = lambda p: np.log(p / (1 - p)); z = r.map(lg(P["PLUS"]) - lg(P["FULL"])); g = g.assign(q=1 / (1 + np.exp(-(lg(g.p_v2) + z))))[z.notna()]
a = pd.DataFrame({"n": (g.p_v2 - g.outcome) ** 2 - (g.q - g.outcome) ** 2, "d": (g.p_v2 - g.outcome) ** 2, "k": g.date}).groupby("k").sum(); s = a.n.sum() / a.d.sum(); e = a.n - s * a.d; se = np.sqrt((e ** 2).sum() * 11 / 10) / a.d.sum(); c = stats.t.ppf(.975, 10)
print("forward", len(g), "skill", 100 * s, "CI t(10)", 100 * (s - c * se), 100 * (s + c * se), "days better", (a.n > 0).sum(), "per day", (100 * a.n / a.d).round(3).to_dict()); print("drop worst day", 100 * a.n.drop(a.n.idxmin()).sum() / a.d.drop(a.n.idxmin()).sum(), "hit", ((g.p_v2 > .5) == (g.outcome > .5)).mean(), ((g.q > .5) == (g.outcome > .5)).mean(), "maj", max(g.outcome.mean(), 1 - g.outcome.mean()))
# [added] same forward check with the skeptic's own December refit: all 13 readings, and the 10 own-stock ones only
K = Path(os.environ["SK"]); l0 = lg(np.load(K / "FULL_2026-12.npy").astype(float))
for v in ("PLUS", "PLUS10", "PLACEBO"):
    zz = pd.Series(lg(np.load(K / f"{v}_2026-12.npy").astype(float)) - l0, ix); h = g.assign(q=1 / (1 + np.exp(-(lg(g.p_v2) + r[g.index].map(zz) if g.index.is_unique else lg(g.p_v2).to_numpy() + zz.reindex(((g.date.map({d: i for i, d in enumerate(D)}) * 121 + g.b - m["g0"]) * 200 + g.symbol.map({s: i for i, s in enumerate(S)})).to_numpy()).to_numpy()))))
    a = pd.DataFrame({"n": (h.p_v2 - h.outcome) ** 2 - (h.q - h.outcome) ** 2, "d": (h.p_v2 - h.outcome) ** 2, "k": h.date}).groupby("k").sum(); s = a.n.sum() / a.d.sum(); e = a.n - s * a.d; se = np.sqrt((e ** 2).sum() * 1.1) / a.d.sum(); print("forward refit", v, round(100 * s, 4), "CI", round(100 * (s - c * se), 4), round(100 * (s + c * se), 4), "days better", (a.n > 0).sum())
