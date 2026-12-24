"""Build one 5-minute panel per session from the stored SIP 1-minute bar packs (GitHub releases; no Alpaca calls).
Sessions: 2024-09-16..2024-10-31, 2025-04-01..2026-12-23. The locked block 2024-11-01..2025-02-28 is never downloaded, and March 2025
is skipped because its daily packs reach back into the block. Universe per session (known the evening before): mean dollar volume of the
last 20 earlier sessions >= $25M, last close >= $5, 14-session ATR >= 1% of price; SPY QQQ IWM always kept.
Each npz: sym, adv, atr, pc (previous close), d_ret (prior daily close-to-close returns, up to 20), o h l c v [n x 78] (NaN = no print),
vw = cumulative VWAP at the end of each bar. Bar k starts 09:30 + 5k minutes. Usage: B5_DATA=<dir> python build_panel.py
Educational only - not financial advice."""
import json, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
OUT = os.environ["B5_DATA"]; REPO = "repos/misiti15/mcf/releases"
MONTHS = [f"bars2y-{m}" for m in ["2024-09", "2024-10"] + [f"2025-{k:02d}" for k in range(4, 13)] + [f"2026-{k:02d}" for k in range(1, 11)]] + ["bars-2026-10", "bars-2026-11", "bars-2026-12"]
def gh(*a): return subprocess.run(["gh", "api", *a], capture_output=True, check=True).stdout
def pull(i, f):
    for k in range(5):
        try:
            b = gh("-H", "Accept: application/octet-stream", f"{REPO}/assets/{i}"); open(f, "wb").write(b); return pd.read_parquet(f)
        except Exception as e: err = e; __import__("time").sleep(3 * 2 ** k)
    raise RuntimeError(err)
def job(x):
    day, i1, id_ = x; f = f"{OUT}/panel/{day}.npz"
    assert not ("2024-11-01" <= day <= "2025-03-31")
    if os.path.exists(f): return day, "have"
    t1, t2 = f"{OUT}/tmp/{day}.d", f"{OUT}/tmp/{day}.m"
    d = pull(id_, t1); u = pd.Series(d.ts.unique()); d["date"] = d.ts.map(dict(zip(u, u.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d"))))
    assert not ((d.date >= "2024-11-01") & (d.date <= "2025-02-28")).any(), "locked"
    d = d[d.date < day].sort_values(["symbol", "date"]); d["symbol"] = d.symbol.astype(str)
    g = d.groupby("symbol"); d["pc"] = g.close.shift(1)
    d["tr"] = np.maximum(d.high, d.pc.fillna(d.high)) - np.minimum(d.low, d.pc.fillna(d.low)); d["dv"] = d.close * d.volume; d["ret"] = d.close / d.pc - 1
    last = sorted(d.date.unique())[-1]
    a = pd.DataFrame(dict(adv=d.groupby("symbol").dv.apply(lambda s: s.iloc[-20:].mean()),
        atr=d.groupby("symbol").tr.apply(lambda s: s.iloc[-14:].mean()), n=g.size(), pc=g.close.last(), last=g.date.last()))
    keep = a[(a["last"] == last) & (a.n >= 14) & (((a.adv >= 25e6) & (a.pc >= 5) & (a.atr >= .01 * a.pc)) | a.index.isin(["SPY", "QQQ", "IWM"]))]
    m = pull(i1, t2); m = m[m.symbol.isin(set(keep.index))].copy(); m["symbol"] = m.symbol.astype(str)
    t = m.ts.dt.tz_convert("America/New_York"); assert str(t.min().date()) == day == str(t.max().date())
    mi = t.dt.hour * 60 + t.dt.minute - 570; m = m[(mi >= 0) & (mi < 390)].assign(k=(mi // 5)).sort_values(["symbol", "ts"])
    m["tpv"] = (m.high + m.low + m.close) / 3 * m.volume
    b = m.groupby(["symbol", "k"]).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), v=("volume", "sum"), p=("tpv", "sum"))
    have = set(m.symbol); syms = [s for s in keep.index if s in have]; P = {q: b[q].unstack("k").reindex(index=syms, columns=range(78)).to_numpy(float) for q in "ohlcvp"}
    vw = np.nancumsum(P["p"], 1) / np.maximum(np.nancumsum(P["v"], 1), 1); r = d[d.symbol.isin(syms)].groupby("symbol").ret.apply(lambda s: s.to_numpy()[-20:])
    dr = np.full((len(syms), 20), np.nan)
    for j, s in enumerate(syms): dr[j, 20 - len(r[s]):] = r[s]
    k = keep.loc[syms]
    np.savez_compressed(f + ".tmp.npz", sym=np.array(syms), adv=k.adv.to_numpy(), atr=k.atr.to_numpy(), pc=k.pc.to_numpy(), prev=last, d_ret=dr.astype("f4"), **{q: P[q].astype("f4") for q in "ohlcv"}, vw=vw.astype("f4"))
    os.rename(f + ".tmp.npz", f); os.remove(t1); os.remove(t2); return day, len(syms)
if __name__ == "__main__":
    os.makedirs(OUT + "/panel", exist_ok=True); os.makedirs(OUT + "/tmp", exist_ok=True); J = {}
    for tag in MONTHS:
        rid = json.loads(gh(f"{REPO}/tags/{tag}"))["id"]; A = {}; p = 1
        while True:
            z = json.loads(gh(f"{REPO}/{rid}/assets?per_page=100&page={p}")); A.update({q["name"]: q["id"] for q in z}); p += 1
            if len(z) < 100: break
        for n, i in A.items():
            if n.startswith("1min-"):
                day = n[5:15]
                if f"1day-{day}.parquet" in A: J[day] = (day, i, A[f"1day-{day}.parquet"])      # live pack wins where both exist
                else: print("no daily", day)
    print("sessions", len(J), flush=True); bad = []
    from concurrent.futures import as_completed
    with ProcessPoolExecutor(4) as ex:
        F = {ex.submit(job, v): k for k, v in sorted(J.items())}
        for n, q in enumerate(as_completed(F)):
            try:
                r = q.result()
                if n % 40 == 0: print(n, r, flush=True)
            except Exception as e: bad.append(F[q]); print("BAD", F[q], repr(e)[:200], flush=True)
    print("done; bad:", bad, flush=True)
