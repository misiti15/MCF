"""B27 panel builder (adapted from research/explorer/2026-12-24-B-failed-morning/code/build_panel.py). Data only: nothing is scored here.

One 5-minute panel per session from the stored SIP 1-minute bar packs (GitHub releases, read with `gh api`; no Alpaca calls).
Sessions: 2024-09-16..2024-10-31 and 2025-04-01..2026-12-31. The locked block 2024-11-01..2025-02-28 is never downloaded or read
(asserted on the session date and on every daily-bar date); March 2025 is skipped because its packs have too few earlier sessions
outside the block for the universe rule.

Universe per session, known the evening before (same rule as B5): mean dollar volume of the symbol's last 20 earlier sessions >= $25M,
last close >= $5, 14-session ATR >= 1% of price, >= 14 earlier daily bars, traded on the last earlier session; SPY QQQ IWM always kept.

What the packs hold (mcf/replay/packs.py): 1min-<day>.parquet = regular-hours 1-minute SIP bars; 1day-<day>.parquet = daily bars for
about 80 calendar days up to the session (about 55 sessions; fewer right after the locked block, where the pack starts 2025-03-01).
Both are SPLIT-adjusted as of the day the pack was fetched (pack metadata "adjustment": "split", stored here as `adj`). They are NOT
dividend-adjusted: an ex-dividend day shows a close-to-close return too low by the dividend yield (small for ordinary dividends, large
for special ones). So the pack offers at most about 54 prior daily returns, not 60: the left of d_ret is NaN-padded.
Any |daily return| > 50% is kept but flagged (d_big = number of such returns in the symbol's row), never silently used or dropped.

Each npz (n = symbols, in the order of `sym`):
  sym [n], adv [n], atr [n], pc [n] (previous close), prev (last earlier session date),
  o h l c v [n x 78] 5-minute bars (NaN = no print in the bar), vw [n x 78] cumulative VWAP at the end of each bar,
  d_dates [60]   date of each daily-return column ('' where padded); the LAST column is the last session before this one,
  d_ret [n x 60] close-to-close return on that date (close / close of the previous pack date - 1); NaN where the symbol has no bar on
                 that date or on the pack date before it (so no return ever spans a gap), and NaN in the padded columns,
  d_spy [60]     SPY's return on the same dates (same row as SPY in d_ret), so a daily beta on 20 / 40 / 60 sessions needs no look-ahead,
  d_n [n]        number of finite returns in the row, d_big [n] number with |return| > 50%,
  m_last         minutes after 09:30 of the last 1-minute bar in the file (389 on a full day; lower = half day or a file cut short),
  m_rows         number of 1-minute rows kept, adj (the pack's adjustment label).
Bar k starts 09:30 + 5k minutes (09:50 = bar 4). Usage: B27_DATA=<dir> python build_panel.py [processes]
Educational only - not financial advice."""
import json, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np, pandas as pd, pyarrow.parquet as pq
OUT = os.environ["B27_DATA"]; REPO = "repos/misiti15/mcf/releases"; ND = 60; BIG = .5
LOCK_A, LOCK_B = "2024-11-01", "2025-02-28"
MONTHS = [f"bars2y-{m}" for m in ["2024-09", "2024-10"] + [f"2025-{k:02d}" for k in range(4, 13)] + [f"2026-{k:02d}" for k in range(1, 11)]] + ["bars-2026-10", "bars-2026-11", "bars-2026-12"]
def gh(*a): return subprocess.run(["gh", "api", *a], capture_output=True, check=True).stdout
def pull(i, f):
    for k in range(6):
        try:
            b = gh("-H", "Accept: application/octet-stream", f"{REPO}/assets/{i}"); open(f, "wb").write(b); return pd.read_parquet(f)
        except Exception as e: err = e; time.sleep(3 * 2 ** k)
    raise RuntimeError(err)
def job(x):
    day, i1, id_ = x; f = f"{OUT}/panel/{day}.npz"
    assert not (LOCK_A <= day <= "2025-03-31"), "locked block / March 2025"
    if os.path.exists(f): return day, "have"
    t1, t2 = f"{OUT}/tmp/{day}.d", f"{OUT}/tmp/{day}.m"
    d = pull(id_, t1); u = pd.Series(d.ts.unique()); d["date"] = d.ts.map(dict(zip(u, u.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d"))))
    assert not ((d.date >= LOCK_A) & (d.date <= LOCK_B)).any(), "locked"
    meta = json.loads((pq.read_schema(t1).metadata or {}).get(b"mcf_pack", b"{}")); adj = str(meta.get("adjustment", "unknown"))
    d = d[d.date < day].drop_duplicates(["symbol", "date"], keep="last").sort_values(["symbol", "date"]); d["symbol"] = d.symbol.astype(str)
    # ---- universe: identical to B5 ----
    g = d.groupby("symbol"); d["pc"] = g.close.shift(1)
    d["tr"] = np.maximum(d.high, d.pc.fillna(d.high)) - np.minimum(d.low, d.pc.fillna(d.low)); d["dv"] = d.close * d.volume
    last = sorted(d.date.unique())[-1]
    a = pd.DataFrame(dict(adv=d.groupby("symbol").dv.apply(lambda s: s.iloc[-20:].mean()),
        atr=d.groupby("symbol").tr.apply(lambda s: s.iloc[-14:].mean()), n=g.size(), pc=g.close.last(), last=g.date.last()))
    keep = a[(a["last"] == last) & (a.n >= 14) & (((a.adv >= 25e6) & (a.pc >= 5) & (a.atr >= .01 * a.pc)) | a.index.isin(["SPY", "QQQ", "IWM"]))]
    # ---- 5-minute bars ----
    m = pull(i1, t2); m = m[m.symbol.isin(set(keep.index))].copy(); m["symbol"] = m.symbol.astype(str)
    t = m.ts.dt.tz_convert("America/New_York"); assert str(t.min().date()) == day == str(t.max().date())
    mi = t.dt.hour * 60 + t.dt.minute - 570; m = m[(mi >= 0) & (mi < 390)].assign(k=(mi // 5)).sort_values(["symbol", "ts"])
    m_last = int(mi[(mi >= 0) & (mi < 390)].max()); m["tpv"] = (m.high + m.low + m.close) / 3 * m.volume
    b = m.groupby(["symbol", "k"]).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), v=("volume", "sum"), p=("tpv", "sum"))
    have = set(m.symbol); syms = [s for s in keep.index if s in have]; assert "SPY" in syms, "no SPY"
    P = {q: b[q].unstack("k").reindex(index=syms, columns=range(78)).to_numpy(float) for q in "ohlcvp"}
    vw = np.nancumsum(P["p"], 1) / np.maximum(np.nancumsum(P["v"], 1), 1)
    # ---- daily returns on one shared date grid (columns = pack dates before the session, oldest first) ----
    grid = sorted(d.date.unique()); assert grid[-1] < day and grid[-1] == last
    C = d[d.symbol.isin(syms)].pivot(index="symbol", columns="date", values="close").reindex(index=syms, columns=grid).to_numpy(float)
    R = C[:, 1:] / C[:, :-1] - 1; dates = grid[1:]                       # NaN wherever either close is missing: no return spans a gap
    R, dates = R[:, -ND:], dates[-ND:]; w = R.shape[1]
    dr = np.full((len(syms), ND), np.nan); dr[:, ND - w:] = R; dd = np.array([""] * (ND - w) + list(dates))
    ds = dr[syms.index("SPY")].copy(); assert np.isfinite(ds[ND - w:]).all(), "SPY daily gap"
    k = keep.loc[syms]
    np.savez_compressed(f + ".tmp.npz", sym=np.array(syms), adv=k.adv.to_numpy(), atr=k.atr.to_numpy(), pc=k.pc.to_numpy(), prev=last,
        d_dates=dd, d_ret=dr.astype("f4"), d_spy=ds.astype("f4"), d_n=np.isfinite(dr).sum(1).astype("i2"), d_big=(np.abs(dr) > BIG).sum(1).astype("i2"),
        m_last=m_last, m_rows=len(m), adj=adj, **{q: P[q].astype("f4") for q in "ohlcv"}, vw=vw.astype("f4"))
    os.rename(f + ".tmp.npz", f); os.remove(t1); os.remove(t2); return day, len(syms)
def jobs():
    J = {}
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
    return J
if __name__ == "__main__":
    os.makedirs(OUT + "/panel", exist_ok=True); os.makedirs(OUT + "/tmp", exist_ok=True); J = jobs(); nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    print("sessions", len(J), min(J), max(J), flush=True); todo = sorted(J)
    for rnd in range(3):                                                 # failed sessions are retried twice
        bad = []
        with ProcessPoolExecutor(nproc) as ex:
            F = {ex.submit(job, J[k]): k for k in todo}
            for n, q in enumerate(as_completed(F)):
                try:
                    r = q.result()
                    if n % 40 == 0: print(rnd, n, r, flush=True)
                except Exception as e: bad.append(F[q]); print("BAD", F[q], repr(e)[:300], flush=True)
        todo = sorted(bad)
        if not todo: break
    json.dump(dict(sessions=sorted(J), bad=todo), open(OUT + "/build_log.json", "w"))
    print("done; bad:", todo, flush=True)
