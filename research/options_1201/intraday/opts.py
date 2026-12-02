"""Part B (and Part-A break-even) trades on real OPRA 1-minute option bars, one split.
For every entry (entries.py) x DTE bucket (0 / 1-2 / 3-7 / 8-14) x target delta (0.3 / 0.5 / 0.7):
  contract  calls for long, puts for short; the bucket's expiry (chain.py); strike = the listed strike that traded
            that day nearest the Black-Scholes strike for the target delta at the 5-minute ATM IV known at g (no skew).
  entry     MKT : first option bar in minutes g..g+2; pay bar vwap x (1 + half spread) + $0.05/contract.
            LMT : limit at the vwap of the contract's last bar in g-5..g-1; filled at the limit in the first minute
                  g..g+4 whose bar low <= limit - $0.01 (a print through the limit); else no trade.
            LMTC: LMT, unfilled -> market (MKT pricing) in g+5..g+7.
  exits     triggers read closed 1-minute bars (option bar close for premium rules, underlying close for the rest);
            the exit order goes in the next minute and fills at the vwap of the first option bar in that minute + 2,
            x (1 - half spread) - $0.05; no bar in that window -> model fallback (BS at the entry IV), flagged fb.
            Every rule ends at 15:50 (T1530 at 15:30).
  half spread = name x DTE x delta median from today's snapshots (spreads_intraday.csv) x 1.5 stress, x 1.5 more for
            entries before 10:00 (no opening snapshot).
    python opts.py SPLIT -> OIDATA/trades_SPLIT.parquet  (resumable parts per name-day)
Stored: entry price (mid proxy or limit), pay_in (1 = paid the half spread), exit price per rule before costs (x_RULE),
fallback flag (fb_RULE), exit fill minute (m_RULE).  Costs are applied in stats.ret() so the cost table and stress
can be varied without re-pricing: return = (x (1 - hs) - fee) / (entry (1 + hs pay_in) + fee) - 1 = '% of premium
after costs'.
Educational only - not financial advice."""
import sys
import numpy as np
import pandas as pd
from scipy.stats import norm
import idlib as L

DELTAS = (0.3, 0.5, 0.7)
RULES = ["T1530", "T1550", "T60", "T120", "P30", "P50", "G50", "G100", "P30G50", "P30G100", "P50G50", "P50G100",
         "U25_50", "U25_100", "U50_50", "U50_100", "U50", "TR25", "TR50", "VWL", "SO50", "SO50V"]
END, END1530 = 380, 360


def strike_for(S, T, sig, d, call, r=0.04):
    d1 = norm.ppf(d) if call else norm.ppf(1 - d)
    return S * np.exp(-d1 * sig * np.sqrt(T) + (r + sig * sig / 2) * T)


def first(mask, start, stop):
    """first minute m in [start, stop] with mask[m] True, else None."""
    if start > stop:
        return None
    k = np.flatnonzero(mask[start:stop + 1])
    return int(start + k[0]) if len(k) else None


class Path:
    def __init__(self, B):
        self.has = np.zeros(392, bool); self.vw = np.full(392, np.nan); self.c = np.full(392, np.nan)
        self.lo = np.full(392, np.nan)
        m = B.m.to_numpy(); m = m[(m >= 0) & (m < 390)]
        Bm = B[(B.m >= 0) & (B.m < 390)]
        self.has[m] = True; self.vw[m] = Bm.vw.to_numpy(); self.c[m] = Bm.c.to_numpy(); self.lo[m] = Bm.l.to_numpy()


def run_day(n, d, E, PX, Sk, A, u, uvw, atr, fac):
    day_rows = []
    exp = {r.dte_b: (r.expiry, r.dte) for r in PX.itertuples(index=False)}
    ivs = {(r.dte_b, r.g): r.iv for r in A.itertuples(index=False)}
    ks = {e: np.sort(g.strike.unique()) for e, g in Sk.groupby("expiry")}
    want = []
    for e in E.itertuples(index=False):
        g = int(e.g); call = e.side > 0
        for b, (ex, dte) in exp.items():
            g5 = max(5, g - g % 5)
            sig = next((ivs[(b, x)] for x in range(g5, 0, -5) if (b, x) in ivs), None)
            if sig is None or ex not in ks:
                continue
            S = u[g - 1]; T = L.t_years(d, g, ex)
            for dl in DELTAS:
                K0 = strike_for(S, T, sig, dl, call)
                K = float(ks[ex][np.argmin(np.abs(ks[ex] - K0))])
                if abs(K / K0 - 1) > 0.03:
                    continue
                want.append((e, b, ex, dte, dl, K, L.occ(n, pd.Timestamp(ex).date(), call, K), sig))
    if not want:
        return []
    syms = sorted({w[6] for w in want})
    B = L.option_bars(syms, d)
    P = {s: Path(g) for s, g in B.groupby("sym")} if len(B) else {}
    # underlying trigger series (raw prices, closes of bar m)
    for (e, b, ex, dte, dl, K, sym, sig) in want:
        p = P.get(sym)
        if p is None:
            continue
        g = int(e.g); call = e.side > 0; s = e.side
        # entries
        q_m = first(p.has, g, g + 2)
        lim_bar = None
        for m in range(g - 1, max(g - 6, -1), -1):
            if p.has[m]:
                lim_bar = m; break
        styles = {}
        if q_m is not None:
            styles["MKT"] = (q_m, p.vw[q_m], 1)
        if lim_bar is not None:
            lim = p.vw[lim_bar]
            fill = first(p.has & (p.lo <= lim - 0.01), g, g + 4)
            if fill is not None:
                styles["LMT"] = (fill, lim, 0)
                styles["LMTC"] = styles["LMT"]
            else:
                qc = first(p.has, g + 5, g + 7)
                if qc is not None:
                    styles["LMTC"] = (qc, p.vw[qc], 1)
        if not styles:
            continue
        for st, (q0, mid0, pay_in) in styles.items():
            if q0 >= END - 2:
                continue
            T0 = L.t_years(d, q0, ex)
            ivo = L.iv(mid0, u[q0], K, T0, call)
            dlt = L.bs_delta(u[q0], K, T0, ivo, call) if ivo == ivo else np.nan
            ivx = ivo if ivo == ivo else sig

            def sell(m_order, end=END):
                """exit order placed at minute m_order -> (exit price before costs, fb, fill minute)."""
                m_order = min(m_order, end)
                f = first(p.has, m_order, min(m_order + 2, 389))
                if f is not None:
                    return p.vw[f], 0, f
                Tm = L.t_years(d, m_order, ex)
                return L.bs(u[m_order], K, Tm, ivx, call), 1, m_order
            ex_px = {}
            # trigger arrays over minutes m (bar m closed); orders at m + 1
            ms = np.arange(q0 + 1, END)
            opt_c = p.c[ms]; oh = p.has[ms]
            r_opt = opt_c / mid0 - 1
            mvu = s * (u[ms] / u[q0] - 1) * u[q0]           # favourable underlying move in $ (raw)
            best = np.maximum.accumulate(s * u[ms]) * s if len(ms) else ms
            trail = s * (u[ms] - best)                       # <= 0: retrace from best close
            vwl = (s * (u[ms] - uvw[ms]) < 0) & (ms >= q0 + 5)

            def trig(mask, end=END):
                k = np.flatnonzero(mask)
                return sell(int(ms[k[0]]) + 1) if len(k) else sell(end, end)
            ex_px["T1530"] = sell(END1530, END1530)
            ex_px["T1550"] = sell(END)
            ex_px["T60"] = sell(min(q0 + 60, END)); ex_px["T120"] = sell(min(q0 + 120, END))
            for nm, stp, tgt in (("P30", .3, None), ("P50", .5, None), ("G50", None, .5), ("G100", None, 1.0),
                                 ("P30G50", .3, .5), ("P30G100", .3, 1.0), ("P50G50", .5, .5), ("P50G100", .5, 1.0)):
                mk = np.zeros(len(ms), bool)
                if stp:
                    mk |= oh & (r_opt <= -stp)
                if tgt:
                    mk |= oh & (r_opt >= tgt)
                ex_px[nm] = trig(mk)
            for nm, stp, tgt in (("U25_50", .25, .5), ("U25_100", .25, 1.0), ("U50_50", .5, .5), ("U50_100", .5, 1.0),
                                 ("U50", .5, None)):
                mk = mvu <= -stp * atr * fac
                if tgt:
                    mk |= mvu >= tgt * atr * fac
                ex_px[nm] = trig(mk)
            ex_px["TR25"] = trig(trail <= -0.25 * atr * fac)
            ex_px["TR50"] = trig(trail <= -0.5 * atr * fac)
            ex_px["VWL"] = trig(vwl)
            h1 = trig(oh & (r_opt >= 0.5))
            hit = bool(np.any(oh & (r_opt >= 0.5)))
            for nm, rest in (("SO50", ex_px["T1550"]), ("SO50V", ex_px["VWL"])):
                if hit and h1[2] < rest[2]:
                    ex_px[nm] = ((h1[0] + rest[0]) / 2, max(h1[1], rest[1]), rest[2])
                else:
                    ex_px[nm] = rest
            row = dict(name=n, date=d, win=e.win, src=e.src, g=g, side=s, dte_b=b, dte=dte, dl=dl, K=K, style=st,
                       q0=q0, mid0=mid0, pay_in=pay_in, iv0=ivo, delta0=dlt, sig_atm=sig, S0=u[q0],
                       mv1530=s * (u[359] / u[q0] - 1), mv1550=s * (u[379] / u[q0] - 1), atrp=atr / (u[q0] / fac))
            for nm in RULES:
                pr, fb, fm = ex_px[nm]
                row["x_" + nm] = pr; row["fb_" + nm] = fb; row["m_" + nm] = fm
            day_rows.append(row)
    return day_rows


def main(sp):
    L.load_spreads()
    part = L.DATA / f"tr_{sp}"; part.mkdir(exist_ok=True)
    E = pd.read_parquet(L.DATA / f"entries_{sp}.parquet")
    E = E[E.g >= 5]
    PX = pd.read_parquet(L.DATA / f"pickexp_{sp}.parquet")
    Sk = pd.read_parquet(L.DATA / f"strikes_{sp}.parquet"); Sk = Sk[Sk.v > 0]
    A = pd.read_parquet(L.DATA / f"atmiv_{sp}.parquet")
    U = pd.read_parquet(L.DATA / f"ubars_{sp}.parquet"); U = U[U.sym.isin(L.NAMES)]
    D = pd.read_parquet(L.DATA / f"udaily_{sp}.parquet").set_index(["sym", "date"]).fac
    F = pd.read_parquet(L.DATA / f"feat_{sp}.parquet", columns=["name", "date", "g", "atr"])
    atr = F[F.g == 5].set_index(["name", "date"]).atr
    Eg = {k: g for k, g in E.groupby(["name", "date"])}
    PXg = {k: g for k, g in PX.groupby(["name", "date"])}
    Skg = {k: g for k, g in Sk.groupby(["name", "date"])}
    Ag = {k: g for k, g in A.groupby(["name", "date"])}
    Ug = {k: g for k, g in U.groupby(["sym", "date"])}
    jobs = [k for k in Eg if not (part / f"{k[0]}_{k[1]}.parquet").exists()]
    print(sp, "name-days to run", len(jobs), flush=True)

    def one(k):
        n, d = k
        try:
            ub = Ug.get(k)
            if ub is None or k not in PXg or k not in Skg or k not in Ag or k not in atr.index:
                pd.DataFrame().to_parquet(part / f"{n}_{d}.parquet"); return 0
            fac = D.get((n, d), 1.0)
            x = ub.set_index("m").reindex(range(392))
            c = x.c.ffill().bfill().to_numpy() * fac
            h = x.h.fillna(x.c).ffill().bfill().to_numpy() * fac; lo = x.l.fillna(x.c).ffill().bfill().to_numpy() * fac
            v = x.v.fillna(0).to_numpy()
            uvw = np.cumsum((h + lo + c) / 3 * v) / np.maximum(np.cumsum(v), 1e-9)
            rows = run_day(n, d, Eg[k], PXg[k], Skg[k], Ag[k], c, uvw, float(atr[k]), fac)
            R = pd.DataFrame(rows)
            for col in R.columns:
                if R[col].dtype == np.float64:
                    R[col] = R[col].astype(np.float32)
                elif col.startswith("fb_") or col == "pay_in":
                    R[col] = R[col].astype(np.int8)
                elif col.startswith("m_"):
                    R[col] = R[col].astype(np.int16)
            R.to_parquet(part / f"{n}_{d}.parquet")
            return len(R)
        except Exception as ex:  # keep going; the name-day is retried on the next run
            print("ERR", k, repr(ex)[:200], flush=True)
            return 0
    done = 0
    for i in range(0, len(jobs), 64):
        done += sum(L.pmap(one, jobs[i:i + 64], 12))
        print(f"  {i + 64}/{len(jobs)} rows {done} {L.STATS}", flush=True)
    T = pd.concat([pd.read_parquet(f) for f in part.glob("*.parquet")], ignore_index=True)
    T.to_parquet(L.DATA / f"trades_{sp}.parquet")
    print(sp, "trades", len(T))


if __name__ == "__main__":
    main(sys.argv[1])
