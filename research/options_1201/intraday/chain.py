"""Option chain discovery + ATM implied vol for one split (no outcomes: prices only up to 12:05 ET).
1. expiries: for every (name, weekday E), probe the 3 strikes (multiples of 5) nearest the prior close; E exists if any
   returns a daily bar.  2. strike grid: for existing (name, E) probe candidate strikes on a fine step over the price
   range of the 15 days before E (+-6 %), daily bars -> which strikes traded on which day.  3. per name-day and DTE
   bucket (0 / 1-2 / 3-7 / 8-14; target DTE 0 / 1 / 5 / 10, nearest), 1-minute call+put bars 09:30-12:05 for the strikes
   inside the 09:30-12:00 underlying range (+-1 strike) -> ATM IV every 5 minutes 09:35..12:00 (minute g uses bars
   m < g only).
    python chain.py SPLIT -> OIDATA/expiries_SPLIT.parquet, strikes_SPLIT.parquet, atmiv_SPLIT.parquet
Educational only - not financial advice."""
import sys
import numpy as np
import pandas as pd
import idlib as L

STEP = {"SPY": 1.0, "QQQ": 1.0, "IWM": 1.0, "META": 2.5, "MSFT": 2.5}   # others 0.5 (covers 0.5 / 1 / 2.5 / 5 grids)
TARGET = {"0": 0, "1-2": 1, "3-7": 5, "8-14": 10}
GS = list(range(5, 151, 5))     # decision minutes 09:35 .. 12:00


def raw_daily(sp):
    D = pd.read_parquet(L.DATA / f"udaily_{sp}.parquet")
    for c in ("o", "h", "l", "c"):
        D[c + "r"] = D[c] * D.fac
    return D[D.sym.isin(L.NAMES)]


def expiries(sp, D):
    f = L.DATA / f"expiries_{sp}.parquet"
    if f.exists():
        return pd.read_parquet(f)
    days = sorted(pd.read_parquet(L.DATA / f"ubars_{sp}.parquet", columns=["date"]).date.unique())
    cands = sorted({str((pd.Timestamp(d) + pd.Timedelta(days=k)).date()) for d in days for k in range(15)})
    cands = [e for e in cands if pd.Timestamp(e).weekday() < 5]
    jobs = []
    for n in L.NAMES:
        Dn = D[D.sym == n].set_index("date").cr
        for e in cands:
            prev = Dn[Dn.index < e]
            if not len(prev):
                continue
            s = prev.iloc[-1]; k0 = round(s / 5) * 5
            jobs.append((n, e, [L.occ(n, pd.Timestamp(e).date(), True, k) for k in (k0 - 5, k0, k0 + 5)]))

    def probe(batch):
        syms = sum([j[2] for j in batch], [])
        e_max = max(j[1] for j in batch); e_min = min(j[1] for j in batch)
        a = str((pd.Timestamp(e_min) - pd.Timedelta(days=16)).date())
        b = e_max
        # never span the lock: clip the window to the split side
        if pd.Timestamp(a) <= L.LOCK[1] and pd.Timestamp(b) >= L.LOCK[0]:
            a = max(a, "2025-03-01") if b > "2025-03-01" else a
            b = min(b, "2024-10-31") if a < "2024-11-01" else b
        R = L.option_daily(syms, a, b)
        have = set(R.sym)
        return [(j[0], j[1]) for j in batch if any(s in have for s in j[2])]
    # batch by name and month so the probe window stays short
    jobs.sort(key=lambda j: (j[1], j[0]))
    batches = []
    pre = [j for j in jobs if j[1] < "2025-01-15"]; post = [j for j in jobs if j[1] >= "2025-01-15"]
    for grp in (pre, post):
        batches += [grp[i:i + 30] for i in range(0, len(grp), 30)]
    res = sum(L.pmap(probe, batches, 16), [])
    E = pd.DataFrame(res, columns=["name", "expiry"]).drop_duplicates()
    E.to_parquet(f)
    print(sp, "expiries", len(E), E.groupby("name").size().to_dict(), L.STATS, flush=True)
    return E


def strikes(sp, D, E):
    f = L.DATA / f"strikes_{sp}.parquet"
    if f.exists():
        return pd.read_parquet(f)
    days = sorted(pd.read_parquet(L.DATA / f"ubars_{sp}.parquet", columns=["date"]).date.unique())

    def one(row):
        n, e = row
        a = str((pd.Timestamp(e) - pd.Timedelta(days=15)).date())
        use = [d for d in days if a <= d <= e]
        if not use:
            return None
        Dn = D[(D.sym == n) & (D.date >= use[0]) & (D.date <= e)]
        lo, hi = Dn.lr.min() * 0.94, Dn.hr.max() * 1.06
        st = STEP.get(n, 0.5)
        ks = np.arange(np.floor(lo / st) * st, hi + st, st)
        syms = [L.occ(n, pd.Timestamp(e).date(), True, k) for k in ks]
        R = L.option_daily(syms, use[0], use[-1])
        R = R[R.date.isin(use)]
        if not len(R):
            return None
        R["name"] = n; R["expiry"] = e; R["strike"] = [L.parse_occ(s)["strike"] for s in R.sym]
        return R[["name", "expiry", "strike", "date", "v", "n"]]
    rows = [r for r in L.pmap(one, list(E[["name", "expiry"]].itertuples(index=False, name=None)), 16) if r is not None]
    S = pd.concat(rows)
    S.to_parquet(f)
    print(sp, "strike-days", len(S), L.STATS, flush=True)
    return S


def pick_expiries(E, days):
    """per (name, day, bucket) the expiry nearest the bucket target DTE."""
    out = []
    Eg = {n: sorted(g.expiry) for n, g in E.groupby("name")}
    for n, ex in Eg.items():
        for d in days:
            dd = pd.Timestamp(d)
            dte = [((pd.Timestamp(e) - dd).days, e) for e in ex if e >= d]
            for b, tgt in TARGET.items():
                c = [(abs(x - tgt), x, e) for x, e in dte if L.dte_bucket(x) == b]
                if c:
                    _, x, e = min(c)
                    out.append((n, d, b, e, x))
    return pd.DataFrame(out, columns=["name", "date", "dte_b", "expiry", "dte"])


def atm_iv(sp, D, S, PX):
    part = L.DATA / f"atm_{sp}"; part.mkdir(exist_ok=True)
    U = pd.read_parquet(L.DATA / f"ubars_{sp}.parquet")
    U = U[U.sym.isin(L.NAMES)]
    fac = D.set_index(["sym", "date"]).fac
    Sg = {k: g for k, g in S[S.v > 0].groupby(["name", "date"])}
    Ug = {k: g.set_index("m").c for k, g in U.groupby(["sym", "date"])}
    jobs = [k for k in PX.groupby(["name", "date"]).groups if not (part / f"{k[0]}_{k[1]}.parquet").exists()]
    PXg = {k: g for k, g in PX.groupby(["name", "date"])}

    def one(k):
        n, d = k
        u = Ug.get(k)
        if u is None:
            return
        u = u.reindex(range(390)).ffill().bfill() * fac.get((n, d), 1.0)
        lo, hi = u.loc[:150].min(), u.loc[:150].max()
        syms, meta = [], {}
        st = Sg.get(k)
        if st is None:
            return
        for r in PXg[k].itertuples(index=False):
            ks = np.sort(st[st.expiry == r.expiry].strike.unique())
            if not len(ks):
                continue
            i0 = max(np.searchsorted(ks, lo) - 1, 0); i1 = min(np.searchsorted(ks, hi) + 1, len(ks) - 1)
            for K in ks[i0:i1 + 1]:
                for c in (True, False):
                    s = L.occ(n, pd.Timestamp(r.expiry).date(), c, K)
                    syms.append(s); meta[s] = (r.dte_b, r.expiry, K, c)
        B = L.option_bars(syms, d, "09:30", "12:05")
        out = []
        if len(B):
            B = B[B.m < 150]
            B["dte_b"] = [meta[x][0] for x in B.sym]; B["ex"] = [meta[x][1] for x in B.sym]
            B["K"] = [meta[x][2] for x in B.sym]; B["call"] = [meta[x][3] for x in B.sym]
            B["S"] = u.reindex(B.m).to_numpy()
            B["T"] = [L.t_years(d, m + 1, e) for m, e in zip(B.m, B.ex)]
            B["ivb"] = L.iv_vec(B.c, B.S, B.K, B["T"], B.call)
            B = B[B.ivb.notna()]
            for b, Bb in B.groupby("dte_b"):
                for g in GS:
                    x = Bb[(Bb.m < g) & (Bb.m >= g - 10)]
                    if not len(x):
                        continue
                    x = x.sort_values("m").groupby("sym").tail(1)
                    a = (x.K / u.loc[g - 1] - 1).abs()
                    x = x[a <= 0.02].assign(a=a)
                    if not len(x):
                        continue
                    x = x.nsmallest(4, "a")
                    out.append((n, d, b, g, float(np.average(x.ivb, weights=1.0 / (0.002 + x.a))), len(x)))
        pd.DataFrame(out, columns=["name", "date", "dte_b", "g", "iv", "niv"]).to_parquet(part / f"{n}_{d}.parquet")
    print(sp, "atm jobs", len(jobs), flush=True)
    L.pmap(one, jobs, 16)
    A = pd.concat([pd.read_parquet(f) for f in part.glob("*.parquet")])
    A.to_parquet(L.DATA / f"atmiv_{sp}.parquet")
    print(sp, "atm iv rows", len(A), L.STATS)


def main(sp):
    D = raw_daily(sp)
    E = expiries(sp, D)
    S = strikes(sp, D, E)
    days = sorted(pd.read_parquet(L.DATA / f"ubars_{sp}.parquet", columns=["date"]).date.unique())
    PX = pick_expiries(E, days)
    PX.to_parquet(L.DATA / f"pickexp_{sp}.parquet")
    print(PX.groupby(["name", "dte_b"]).size().unstack())
    atm_iv(sp, D, S, PX)


if __name__ == "__main__":
    main(sys.argv[1])
