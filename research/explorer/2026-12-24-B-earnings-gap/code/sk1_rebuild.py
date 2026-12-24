"""Skeptic 1: independent rebuild of V1-V4 and V9 from the PREREG text (written before reading score.py). 1-minute event backtest.
Starts from cand*.parquet + the per-day minute-bar files, not from signals.parquet. Usage: EG_DATA=<dir> python sk1_rebuild.py
Writes results/sk1_stats.csv and <EG_DATA>/sk1_trades.parquet. Educational only - not financial advice."""
import glob, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from s2_intraday import common                      # universe filter (part of the data build, listed in the PREREG)
D = os.environ["EG_DATA"]; RES = os.path.dirname(os.path.abspath(__file__)) + "/../results/"
OLD = set("""AAPL MSFT NVDA AMZN GOOGL META TSLA AMD NFLX AVGO ORCL CRM ADBE INTC MU QCOM TXN AMAT LRCX KLAC MRVL SMCI PLTR SNOW SHOP UBER ABNB COIN MSTR RIVN LCID NIO
BABA PDD JD PYPL ROKU ZM DOCU CRWD PANW NET DDOG ZS JPM BAC WFC C GS MS SCHW V MA AXP XOM CVX OXY COP SLB HAL DVN UNH JNJ PFE MRK ABBV LLY MRNA BMY GILD CVS WMT COST TGT HD
LOW NKE SBUX MCD DIS BA CAT DE GE F GM T VZ KO PEP PG CCL AAL DAL UAL MARA RIOT SOFI HOOD AFRM DKNG GME AMC CVNA ENPH FSLR FB GOOG""".split())
SEC = [("2016-02-16", 21.8), ("2017-07-04", 23.1), ("2018-05-22", 13.0), ("2019-04-16", 20.7), ("2020-02-18", 22.1), ("2021-02-25", 5.1), ("2022-05-14", 22.9),
       ("2023-02-27", 8.0), ("2024-05-22", 27.8), ("2025-05-14", 0.0), ("2026-04-04", 20.6)]
TAF = [("2022-01-01", .00013), ("2023-01-01", .000145), ("2024-01-01", .000166), ("2026-01-01", .000195)]
def rate(t, d, first):
    for a, r in t:
        if d >= a: first = r
    return first
C = {x: pd.read_parquet(f"{D}/cand{x}.parquet") for x in ("", "_dead", "_fix")}
def sim(o, h, l, c, v, side, stop):
    """-> kind, entry, exit, exit minute"""
    if not v[30] > 0 or np.isnan(o[30]): return "noentry", np.nan, np.nan, 0
    e = o[30]
    if side * (e - stop) <= 0: return "at_stop", e, np.nan, 30
    for m in range(30, 386):
        if np.isnan(o[m]): continue
        if side * (o[m] - stop) <= 0: return "stop", e, o[m], m
        if (l[m] <= stop) if side > 0 else (h[m] >= stop): return "stop", e, stop, m
    if not np.isnan(c[385]): return "time", e, c[385], 385
    for m in range(386, 390):
        if not np.isnan(o[m]): return "late", e, o[m], m
    m = np.flatnonzero(~np.isnan(c[:385]))[-1]; return "halted", e, c[m], m
def day(f):
    d = os.path.basename(f)[:-4]; x = os.path.basename(os.path.dirname(f))[3:]; z = np.load(f); cc = C[x]; cc = cc[cc.day == d].set_index("sym", drop=False); out = []
    if "2024-11-01" <= d <= "2025-03-31": return out
    A = {k: z[k].astype(float) for k in "ohlcv"}
    for i, s in enumerate(z["sym"]):
        if s == "SPY" or s not in cc.index: continue
        e = cc.loc[s]; o, h, l, c, v = (A[k][i] for k in "ohlcv"); rv = float(z["rv15"][i])
        if not common(e) or not rv >= 3 or np.isnan(o[0]): continue
        pc = e.ro / (1 + e.gap); g = o[0] / pc - 1
        if abs(g) < .05: continue
        p = c[:30][~np.isnan(c[:30])][-1]; hi, lo = np.nanmax(h[:15]), np.nanmin(l[:15]); H, L = np.nanmax(h[:30]), np.nanmin(l[:30]); up = g > 0
        hold = p > hi if up else p < lo; fail = p < lo if up else p > hi
        if not (hold or fail): continue
        side = (1 if up else -1) * (1 if hold else -1); stop = L if side > 0 else H; kind, en, xx, m = sim(o, h, l, c, v, side, stop)
        out.append(dict(day=d, sym=s, src=x, i=i, gap=g, rv=rv, hold=hold, side=side, stop=stop, kind=kind, entry=en, exit=xx, m=m, pc=pc, rpc=e.rpc, adv=e.adv, status=e.status,
            adj=abs((e.ro / e.rpc) / (1 + e.gap) - 1) > .015, ssr=side < 0 and L <= .9 * pc))
    return out
def stats(t, name):
    g = t.groupby("day"); a = g.R.mean(); n = len(a); s = g.R.sum(); tot = s.sum(); b = g.net.mean(); w = a.sort_values(ascending=False)
    return dict(name=name, trades=len(t), days=n, R=a.mean(), t=a.mean() / (a.std() / n ** .5), hi95=a.mean() + 1.96 * a.std() / n ** .5, wo_best=w.iloc[1:].mean(), wo_best2=w.iloc[2:].mean(), best_share=s.max() / tot if tot > 0 else np.nan, best_day=w.index[0],
        pooledR=t.R.mean(), clipR=t.R.clip(-3, 3).groupby(t.day).mean().mean(), bp=b.mean(), bp_t=b.mean() / (b.std() / n ** .5), gross_bp=g.gross.mean().mean(), cost_bp=(t.gross - t.net).groupby(t.day).mean().mean(), green=(a > 0).mean())
if __name__ == "__main__":
    F = sorted(glob.glob(D + "/day/*.npz") + glob.glob(D + "/day_dead/*.npz") + glob.glob(D + "/day_fix/*.npz"))
    with ProcessPoolExecutor(4) as ex: T = pd.DataFrame([r for x in ex.map(day, [f for f in F if ".tmp" not in f], chunksize=40) for r in x])
    T["o"] = T.src.map({"": 0, "_dead": 1, "_fix": 2}); T = T.sort_values(["day", "sym", "o"]); print("rows", len(T), "dup", T.duplicated(["day", "sym"]).sum()); T = T.drop_duplicates(["day", "sym"])
    corp = pd.read_parquet(D + "/corp.parquet"); ex_ = set(zip(corp.day, corp.sym)); q = pd.read_csv(RES + "removed_check.csv"); q = q[q.reason == "artefact"]; man = set(zip(q.day, q.sym))
    ty = pd.read_csv(RES + "types.csv"); bad = set(ty[ty.type == "fund"].sym); key = list(zip(T.day, T.sym))
    T["drop"] = np.select([T.adj, [k in ex_ for k in key], [k in man for k in key], (T.src == "_dead") & T.sym.isin(bad)], ["adj", "corp", "manual", "fund"], "")
    print("dropped (all V2/V9-type rows)", T["drop"].value_counts().to_dict()); T = T[T["drop"] == ""].copy()
    S = pd.read_parquet(D + "/spreads.parquet"); S["at"] = S["at"].str.replace(":", ""); S = S.pivot_table(index=["day", "sym"], columns="at", values="sp", aggfunc="first").add_prefix("s").reset_index()
    T = T.merge(S, on=["day", "sym"], how="left"); T["grp"] = pd.cut(T.rpc, [0, 10, 20, 50, 100, 1e9]).astype(str) + pd.cut(T.adv, [0, 5e7, 1e8, 5e8, 1e15]).astype(str)
    T["miss"] = T.s1000.isna() | T.s1555.isna()
    for k in ("s1000", "s1555"): T[k] = T[k].fillna(T.groupby("grp")[k].transform(lambda x: x.quantile(.75)))
    print("kinds V1", T[T.hold & (T.rv >= 5)].kind.value_counts().to_dict(), "V9", T[~T.hold & (T.rv >= 5)].kind.value_counts().to_dict())
    N = T[T.kind.isin(["noentry", "at_stop"])]; N.to_parquet(D + "/sk1_notrade.parquet"); T = T[~T.index.isin(N.index)].copy()
    st = T.kind != "time"; T["gross"] = T.side * (T.exit / T.entry - 1) * 1e4; r = T.exit / T.entry; en = T.s1000 * np.where(T.ssr, 1, .5) + 1
    xs = np.where(st, np.maximum(T.s1000, T.s1555) / 2, T.s1555 / 2) + np.where(st, np.maximum(200 / T.exit, 4), np.maximum(100 / T.exit, 1))
    sell = np.where(T.side > 0, T.exit, T.entry); fee = [(rate(SEC, d, 18.4) / 1e6 * p + rate(TAF, d, .000119)) for d, p in zip(T.day, sell)]
    T["cost"] = en + xs * r + np.array(fee) / T.entry * 1e4 + np.where(T.side < 0, 5, 0); T["net"] = T.gross - T.cost; T["w"] = np.maximum((T.entry - T.stop).abs() / T.entry * 1e4, 5); T["R"] = T.net / T.w
    old = T.sym.isin(OLD) & (T.day >= "2021"); T["block"] = np.select([T.day < "2021", old, T.day < "2024-11"], ["N1", "OLD", "N2"], "N3"); T.to_parquet(D + "/sk1_trades.parquet")
    n = T[T.block != "OLD"]; v1 = n[n.hold & (n.rv >= 5)]; v2 = n[n.hold]; v9 = n[~n.hold & (n.rv >= 5)]; al = T[T.hold & (T.rv >= 5)]; R = []
    for nm, t in (("V1", v1), ("V2", v2), ("V3 long", v1[v1.side > 0]), ("V4 short", v1[v1.side < 0]), ("V9", v9)):
        R.append(stats(t, nm)); R += [stats(t[t.block == b], nm + " " + b) for b in ("N1", "N2", "N3")]
    R += [stats(al[al.block == "OLD"], "V1 OLD"), stats(v1[v1.day < "2019"], "V1 2016-18"), stats(v1[v1.day < "2020"], "V1 2016-19")]
    hv = v1.copy(); k = hv.kind == "halted"; hv.loc[k, "R"] = np.minimum(hv.R[k], -1); R.append(stats(hv, "V1 halted at -1R")); R = pd.DataFrame(R); R.to_csv(RES + "sk1_stats.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30); print(R.round(4).to_string())
