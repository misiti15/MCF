"""B27 feature builder: one per-stock-day table per full session, exactly as PREREG.md defines it. Nothing is scored here.

Source label: "2-year history bars". Reads only $B27_DATA/panel (the loader refuses the locked block 2024-11-01..2025-02-28).
Writes $B27_DATA/feat/<day>.npz (one row per panel symbol, SPY / ETFs included and flagged) and results/drops.csv.

Usage:  B27_DATA=<dir> python features.py [processes]        build every full session + results/drops.csv
        from features import load_period                     (see its docstring) to read a period back

Clock (panel_lib): bar j starts 09:30 + 5j min; a time is named by the bar that ENDS at it. p0 = 09:50 price; morning = bars 4..17
(14 returns, the first one from p0); bar 18 skipped; afternoon truth = closes of bars TR (10 steps); Q4 entry = open of bar 19,
exit = open of bar 77 (close of bar 76 if no print). All returns are simple returns on last-print prices (`panel_lib.closes`).

Columns of a feature file (n = symbols of the session, order of `sym`):
  sym [n] str; grp [n] i1 (0 common stock, 1 ETF, 2 unknown: B5 lib.groups, today's name lists); etb [n] bool (easy to borrow, today's flag)
  drop [n] i1  first reason the stock-day is out of the common sample, whatever its group (0 = none; names in DROPS)
  ok [n] bool  = common sample of Q1/Q2/Q4: grp == 0 and drop == 0 and not SPY
  adv, atr ($, 14-session), pc (previous close), gap (09:30 open / pc), p0 [n] f8; nprint [n] i1 (bars 4..17 with a print)
  H1 [n] f8    B5's Hist.look slope (raw, NOT clipped): 5-minute log-return slope with intercept on SPY over all bars of the last 20
               earlier full panel sessions inside 45 calendar days; NaN when fewer than 10 such sessions hold the symbol
  h1_n [n] i1  sessions used; H1d [n] f8 = B5's daily fallback (slope with intercept, last 20 columns of d_ret, at least 10; raw)
  H1b5 [n] f8  = exactly what lib.Hist.look returns: clip(H1 if h1_n >= 10 else H1d, 0.2, 3); h1_fb [n] bool = fallback used
  H2, H3 [n]   daily_beta(z, 20, 15), daily_beta(z, 60, 40) (raw); H2x, H3x the same with drop_big=True (robustness row)
  H4 [n] f8    same-clock slope (no intercept) of the 10 afternoon steps on SPY's, pooled over the last 20 earlier full sessions inside
               45 days (raw); h4_n [n] i1 sessions used (a session counts when the stock has a price at the close of bar 18); NaN below 10
  M1 [n] f8    morning slope with intercept (raw); q [n] f8 = M1's sampling variance (residual variance on 12 df / SPY centred SS)
  M2 [n] f8    morning lead-lag slope (raw): stock bars 5..16 against SPY's previous, same and next bar, all inside bars 4..17
  s [n] f8     = M1 - H1 (raw, NOT limited to +-2; crit.blend limits it). NaN where H1 is NaN
  ret_m [n]    p0 -> close 17;  ret_a [n] close 18 -> close 76 (not clipped)
  morn [n x 14] f4 morning 5-minute returns (bars 4..17);  aft [n x 10] f4 afternoon step returns, each clipped at +-1,000 bp
  r5 [n x 58] f4 afternoon 5-minute returns, bars 19..76, each clipped at +-1,000 bp;  nclip [n] i1 clipped step returns in aft
  ent [n] f8 open of bar 19 (NaN = no print = out of Q4); ext [n] f8 open of bar 77, else close of bar 76; r_q4 [n] = ext / ent - 1
  day-level scalars / vectors (SPY is never clipped): day, period, common (bool: the session has a common sample),
  spy_morn [14], spy_aft [10], spy_r5 [58], spy_x (p0 -> close 17), spy_ra (close 18 -> close 76), spy_ent, spy_ext, spy_rq4,
  spy_atr, spy_p0, spy_C (sum of squares of spy_aft = the day's weight in E)
Cost inputs for B5's cost_bp: day, adv, ent (px), beta (caller's), spy_ent (spy_px), etb.
Educational only - not financial advice."""
import os, re, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import panel_lib as pl
ROOT = HERE + "/../../../.."; RES = HERE + "/../results"; FEAT = pl.DATA + "/feat"
TR = [18, 23, 29, 35, 41, 47, 53, 59, 65, 71, 76]          # closes of the afternoon truth: 10 steps, 11:05 .. 15:55
CLIP = .10                                                 # +-1,000 bp per stock step return
DROPS = {0: "kept", 1: "no 09:30 open print (open / prev close cannot be checked)", 2: "09:30 open / prev close outside 0.6-1.6",
         3: "no 09:50 price p0", 4: "fewer than 10 of bars 4..17 printed", 5: "no print in bar 17 or 18",
         6: "H1 has fewer than 10 earlier 5-minute sessions", 7: "H2 missing", 8: "H3 missing", 9: "H4 missing", 10: "M1 missing"}
SCAL = ["grp", "etb", "drop", "ok", "adv", "atr", "pc", "gap", "p0", "nprint", "H1", "h1_n", "H1d", "H1b5", "h1_fb", "H2", "H3", "H2x", "H3x",
        "H4", "h4_n", "M1", "q", "M2", "s", "ret_m", "ret_a", "nclip", "ent", "ext", "r_q4"]
DAYV = ["spy_x", "spy_ra", "spy_ent", "spy_ext", "spy_rq4", "spy_atr", "spy_p0", "spy_C"]

def period(d): return "DEV" if d <= "2025-12-31" else "2026"

def groups():
    """Copy of B5 lib.groups: symbol -> 'common' | 'etf' (absent = 'unknown'), and symbol -> easy to borrow (today's lists)."""
    a = pd.read_csv(ROOT + "/research/swarm1010/w3_daily/assets_meta.csv"); u = pd.read_csv(ROOT + "/data/universe.csv")
    rx = re.compile(r"\bETFs?\b|\bETNs?\b|\bFunds?\b|ProShares|Direxion|iShares|SPDR|Tradr|GraniteShares|T-Rex|YieldMax|Vanguard|VanEck|Grayscale|\b[23]X\b|Notes due", re.I)
    g = {s: ("etf" if e else "common") for s, e in zip(a.symbol, a.is_etf.astype(str) == "True")}
    for s, n in zip(u.symbol, u["name"].astype(str)):
        if rx.search(n): g[s] = "etf"
        else: g.setdefault(s, "common")
    return g, dict(zip(u.symbol, u.easy_to_borrow.astype(str) == "True"))

def slope_i(y, x):
    """Row-wise least-squares slope WITH intercept of y [n x m] on x [m] (all finite); also residual SS and x's centred SS."""
    xc = x - x.mean(); yc = y - y.mean(1, keepdims=True); sxx = (xc * xc).sum(); b = (yc * xc).sum(1) / sxx
    return b, ((yc - b[:, None] * xc) ** 2).sum(1), sxx

def local(day):
    """Everything that needs only this session's file. Saves feat/_loc/<day>.npz; returns the history sums for H1 and H4."""
    z = pl.load(day); i = pl.spy_index(z); n = len(z["sym"]); cp = z["c"].astype(float); o = z["o"].astype(float); c = pl.closes(z)
    G, E = GRP; grp = np.array([{"common": 0, "etf": 1}.get(G.get(s, "unknown"), 2) for s in z["sym"]], "i1"); etb = np.array([bool(E.get(s, False)) for s in z["sym"]])
    # ---- history sums, a copy of B5 lib.Hist.add: log returns of last-print closes over all 78 bars, pooled with SPY's ----
    r = np.diff(np.log(c), axis=1); x = r[i]; ok = np.isfinite(r) & np.isfinite(x); r0 = np.where(ok, r, 0); X = np.where(ok, x, 0)
    h1 = np.c_[(r0 * X).sum(1), (X * X).sum(1), r0.sum(1), X.sum(1), ok.sum(1)]
    # ---- afternoon truth steps and 5-minute steps (stock clipped at +-1,000 bp, SPY not) ----
    with np.errstate(invalid="ignore"):
        A = c[:, TR]; aft_raw = A[:, 1:] / A[:, :-1] - 1; aft = np.clip(aft_raw, -CLIP, CLIP); sa = aft_raw[i].copy()
        r5 = np.clip(c[:, 19:77] / c[:, 18:76] - 1, -CLIP, CLIP); s5 = c[i, 19:77] / c[i, 18:76] - 1
        nclip = (np.abs(aft_raw) > CLIP).sum(1).astype("i1")
    v4 = np.isfinite(c[:, 18]); h4 = np.c_[np.where(v4, (np.where(v4[:, None], aft, 0) * sa).sum(1), 0), np.where(v4, (sa * sa).sum(), 0), v4]
    # ---- 09:50 price and the 14 morning returns ----
    p0 = np.where(np.isfinite(cp[:, 3]), cp[:, 3], o[:, 4]); assert np.isfinite(cp[i, 3:19]).all() and np.isfinite(cp[i, TR]).all()
    with np.errstate(invalid="ignore"):
        P = np.c_[p0, c[:, 4:18]]; morn = P[:, 1:] / P[:, :-1] - 1
    xm = morn[i]; nprint = np.isfinite(cp[:, 4:18]).sum(1).astype("i1"); fin = np.isfinite(morn).all(1)
    M1, q, M2 = np.full(n, np.nan), np.full(n, np.nan), np.full(n, np.nan); y = morn[fin]
    b, rss, sxx = slope_i(y, xm); M1[fin] = b; q[fin] = rss / 12 / sxx
    yy = y[:, 1:13]; yc = yy - yy.mean(1, keepdims=True)                        # stock bars 5..16
    cov3 = sum((yc * (xm[a:a + 12] - xm[a:a + 12].mean())).sum(1) for a in (0, 1, 2))   # SPY bars 4..15 (previous), 5..16 (same), 6..17 (next)
    M2[fin] = cov3 / ((xm[1:13] - xm[1:13].mean()) ** 2).sum()
    # ---- daily betas (raw) ----
    H2, H3, H1d = pl.daily_beta(z, 20, 15)[0], pl.daily_beta(z, 60, 40)[0], pl.daily_beta(z, 20, 10)[0]
    H2x, H3x = pl.daily_beta(z, 20, 15, drop_big=True)[0], pl.daily_beta(z, 60, 40, drop_big=True)[0]
    ent = o[:, 19]; ext = np.where(np.isfinite(o[:, 77]), o[:, 77], c[:, 76])
    os.makedirs(FEAT + "/_loc", exist_ok=True)
    np.savez(f"{FEAT}/_loc/{day}.npz", sym=z["sym"], grp=grp, etb=etb, adv=z["adv"].astype(float), atr=z["atr"].astype(float), pc=z["pc"].astype(float),
        gap=o[:, 0] / z["pc"], p0=p0, nprint=nprint, has1718=np.isfinite(cp[:, 17]) | np.isfinite(cp[:, 18]), H1d=H1d, H2=H2, H3=H3, H2x=H2x, H3x=H3x,
        M1=M1, q=q, M2=M2, ret_m=c[:, 17] / p0 - 1, ret_a=c[:, 76] / c[:, 18] - 1, morn=morn.astype("f4"), aft=aft.astype("f4"), r5=r5.astype("f4"),
        nclip=nclip, ent=ent, ext=ext, r_q4=ext / ent - 1, spy_morn=xm, spy_aft=sa, spy_r5=s5, spy_x=c[i, 17] / p0[i] - 1, spy_ra=c[i, 76] / c[i, 18] - 1,
        spy_ent=ent[i], spy_ext=ext[i], spy_rq4=ext[i] / ent[i] - 1, spy_atr=float(z["atr"][i]), spy_p0=p0[i], spy_C=(sa * sa).sum())
    return day, z["sym"], h1, h4

def history(S, t, sums, syms):
    """B5 Hist.look for session S[t]: the last 20 earlier full sessions, then only those inside 45 calendar days.
    Returns H1 (raw slope, NaN below 10 sessions), sessions holding the symbol, H4 (raw, NaN below 10), its sessions."""
    d = S[t]; lim = str((pd.Timestamp(d) - pd.Timedelta(days=45)).date()); q = [u for u in S[max(0, t - 20):t] if u >= lim]; n = len(syms)
    T1, m, T4 = np.zeros((n, 5)), np.zeros(n, int), np.zeros((n, 3)); pos = pd.Series(np.arange(n), syms)
    for u in q:
        us, h1, h4 = sums[u]; j = pos.reindex(us).to_numpy(); k = np.isfinite(j); j = j[k].astype(int)
        T1[j] += h1[k]; m[j] += 1; T4[j] += h4[k]
    with np.errstate(invalid="ignore", divide="ignore"):
        H1 = np.where(m >= 10, (T1[:, 0] - T1[:, 2] * T1[:, 3] / T1[:, 4]) / (T1[:, 1] - T1[:, 3] ** 2 / T1[:, 4]), np.nan)
        H4 = np.where(T4[:, 2] >= 10, T4[:, 0] / T4[:, 1], np.nan)
    return H1, m, H4, T4[:, 2].astype(int)

def finish(S, t, sums):
    d = S[t]; L = dict(np.load(f"{FEAT}/_loc/{d}.npz")); sym = L["sym"]; H1, m, H4, n4 = history(S, t, sums, sym)
    fb = m < 10; b5 = np.clip(np.where(fb, L["H1d"], H1), .2, 3); gap = L["gap"]
    conds = [~np.isfinite(gap), ~((gap >= .6) & (gap <= 1.6)), ~np.isfinite(L["p0"]), L["nprint"] < 10, ~L["has1718"], ~np.isfinite(H1),
             ~np.isfinite(L["H2"]), ~np.isfinite(L["H3"]), ~np.isfinite(H4), ~np.isfinite(L["M1"])]
    drop = np.select(conds, list(range(1, 11)), 0).astype("i1"); ok = (drop == 0) & (L["grp"] == 0) & (sym != "SPY")
    assert np.isfinite(L["aft"][ok]).all() and np.isfinite(L["q"][ok]).all() and np.isfinite(L["morn"][ok]).all()
    L.pop("has1718"); L.update(H1=H1, h1_n=m.astype("i1"), H1b5=b5, h1_fb=fb, H4=H4, h4_n=n4.astype("i1"), s=L["M1"] - H1, drop=drop, ok=ok,
                               day=d, period=period(d), common=bool(ok.sum() > 0))
    np.savez_compressed(f"{FEAT}/{d}.tmp.npz", **L); os.rename(f"{FEAT}/{d}.tmp.npz", f"{FEAT}/{d}.npz"); os.remove(f"{FEAT}/_loc/{d}.npz")
    return d, L["grp"], drop, ok, sym

def load_period(per="DEV", ok_only=True, r5=False, common_only=True):
    """Read a period back. per = 'DEV' (sessions to 2025-12-31), '2026', 'ALL', or a list of session dates.
    ok_only=True keeps the common sample (common stocks with every forecaster); False keeps every panel symbol (use grp / drop).
    common_only=True skips sessions with no common sample (2024-09-16..09-27 and 2025-04-01..04-29).
    Returns a dict: t = DataFrame, one row per stock-day (day, di = row of the day in `days`, sym and the scalar columns);
    aft [N x 10], morn [N x 14] (and r5 [N x 58] if asked), float32, rows in the order of t;
    days = DataFrame, one row per session (day, period, n, spy_x, spy_ra, spy_ent, spy_ext, spy_rq4, spy_atr, spy_p0, spy_C);
    spy_aft [D x 10], spy_morn [D x 14] (and spy_r5 [D x 58]), float64. So the SPY step row of stock-day r is spy_aft[t.di[r]]."""
    S = sorted(f[:-4] for f in os.listdir(FEAT) if f.endswith(".npz") and ".tmp" not in f)
    S = [d for d in S if (per == "ALL" or period(d) == per)] if isinstance(per, str) else [d for d in S if d in set(per)]
    T, M2d, D, SP = [], {k: [] for k in ["aft", "morn"] + (["r5"] if r5 else [])}, [], {k: [] for k in ["spy_aft", "spy_morn"] + (["spy_r5"] if r5 else [])}
    for d in S:
        z = np.load(f"{FEAT}/{d}.npz")
        if common_only and not bool(z["common"]): continue
        k = z["ok"] if ok_only else np.ones(len(z["sym"]), bool)
        t = pd.DataFrame({c: z[c][k] for c in ["sym"] + SCAL}); t.insert(0, "di", len(D)); t.insert(0, "day", d); T.append(t)
        for c in M2d: M2d[c].append(z[c][k])
        for c in SP: SP[c].append(z[c])
        D.append(dict(day=d, period=str(z["period"]), n=int(k.sum()), **{c: float(z[c]) for c in DAYV}))
    out = dict(t=pd.concat(T, ignore_index=True), days=pd.DataFrame(D)); out.update({c: np.concatenate(v) for c, v in M2d.items()})
    out.update({c: np.vstack(v) for c, v in SP.items()}); return out

def _init():
    global GRP; GRP = groups()

if __name__ == "__main__":
    t0 = time.time(); os.makedirs(FEAT, exist_ok=True); S = pl.sessions(); nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    with ProcessPoolExecutor(nproc, initializer=_init) as ex: sums = {d: (s, a, b) for d, s, a, b in ex.map(local, S, chunksize=4)}
    print(f"local pass: {len(sums)} sessions, {time.time() - t0:.0f}s", flush=True); rows = []
    for t in range(len(S)):
        d, grp, drop, ok, sym = finish(S, t, sums); notspy = sym != "SPY"; com = bool(ok.sum() > 0)
        per = ("DEV" if com else "before the common sample (2024-09-16..09-27, 2025-04-01..04-29)") if d <= "2025-12-31" else "2026"
        rows.append(dict(period=per, session=1, reason="all panel symbols (SPY excluded)", n=int(notspy.sum())))
        rows.append(dict(period=per, session=0, reason="not a common stock: ETF", n=int(((grp == 1) & notspy).sum())))
        rows.append(dict(period=per, session=0, reason="not a common stock: unknown to the name lists", n=int((grp == 2).sum())))
        rows.append(dict(period=per, session=0, reason="common stocks", n=int((grp == 0).sum())))
        for k, name in DROPS.items():
            rows.append(dict(period=per, session=0, reason=("common stock-days KEPT (common sample)" if k == 0 else "dropped: " + name), n=int(((grp == 0) & (drop == k)).sum())))
        rows.append(dict(period=per, session=0, reason="kept, but no print in bar 19 (out of Q4 only)", n=int((ok & ~np.isfinite(np.load(f"{FEAT}/{d}.npz")["ent"])).sum())))
    r = pd.DataFrame(rows); order = list(dict.fromkeys(r.reason))
    tab = r.pivot_table(index="reason", columns="period", values="n", aggfunc="sum").reindex(order).fillna(0).astype(int)
    tab.loc["full sessions"] = r[r.session == 1].groupby("period").size(); tab["all"] = tab.sum(axis=1)
    tab = tab.loc[["full sessions"] + order]; tab.to_csv(RES + "/drops.csv"); print(tab.to_string()); print(f"done {time.time() - t0:.0f}s")
