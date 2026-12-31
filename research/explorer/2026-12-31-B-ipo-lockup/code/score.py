"""B23 scorer (PREREG.md, as amended by its "Pre-scoring review"). NO requests. Source label of every number: "10-year bars event study".

  python score.py selftest   synthetic world in a temp folder: s3_match + every step below end to end, planted effect found, null not
                             found, LR8 cost line against mcf.costs. Reads no real bar. Run it before anything else.
  python score.py costs      half-spread cells from quotes.parquet (spreads only)                    -> results/cost_cells.csv
  python score.py power      OWN-CONTROL days D-10..D-7 only: spread, counts, floors, planted-effect check (FIT control days)
                             -> results/power.csv, power.json, power_sessions.csv. Prints no mean of any return.
  python score.py fit        FIT events only (refuses unless power.json says the planted check passed)   -> results/fit.csv, frozen.json
  python score.py check      CHECK events, once (refuses without frozen.json; refuses a second run)      -> results/check.csv, verdict.json

Order is enforced by the files: power -> fit -> check. Each step logs what it loaded in results/score_log.csv.
Educational only - not financial advice."""
import functools, glob, json, os, sys, time
import numpy as np, pandas as pd, lib, s3_match as s3

LABEL = "10-year bars event study"
D4 = (0, 1, 2, 3)
CFG = {  # the 14 configurations of PREREG section 6 (nothing else is scored)
    "C01": dict(what="PRIMARY: D0..D3, all eligible ipo names, short"),
    "C02": dict(what="D0 only", days=(0,)),
    "C03": dict(what="run-in D-3..D-1", days=(-3, -2, -1)),
    "C04": dict(what="C01 on names easy to borrow today", sub="etb"),
    "C05": dict(what="C01 on DV20 >= $50M", sub="liq"),
    "C06": dict(what="C01 on run-up >= 1.20x first-day close", sub="runup"),
    "C11": dict(what="after-drift D4..D8", days=(4, 5, 6, 7, 8)),
    "C12": dict(what="long mirror of C01", long=True),
    "C07": dict(what="placebo: fake day at +150 calendar days", kind="p150"),
    "C08": dict(what="placebo: fake day at +210 calendar days", kind="p210"),
    "C09": dict(what="description: overnight part (prior close to 09:50), gross", ov=True),
    "C10": dict(what="description: C01 on direct / despac names", cls=("direct", "despac")),
    "C13": dict(what="description: C01 without ADRs", sub="noadr"),
    "C14": dict(what="description: C01 with news days kept", keepnews=True)}
SECOND = ["C02", "C03", "C04", "C05", "C06", "C11"]          # Holm family: always 6
NFLIP, NBOOT, SEED = 100000, 10000, 23                      # sign-flip draws, bootstrap draws, seed (PREREG section 1)
HFLIP = 20000                                               # sign-flip draws inside each of the 200 planted-effect draws
ROLE_DAYS = {"main": dict(own=range(-10, -6), far=range(-24, -20), ev=range(-3, 9)), "p150": dict(own=range(-10, -6), ev=range(0, 4)), "p210": dict(own=range(-10, -6), ev=range(0, 4))}


def nconf():
    """Configurations counted so far: the 14 of CFG plus every extra row someone added to results/configs_tried.md."""
    f = lib.RES + "/configs_tried.md"; n = sum(1 for l in open(f) if l.startswith("| C") or l.startswith("| X")) if os.path.exists(f) else 0
    return max(len(CFG), n)


def tbar(): return max(1.5, float(np.sqrt(2 * np.log(nconf()))))          # RESEARCH_RULES 19: day-clustered t bar for N tries


def log(step, **k):
    os.makedirs(lib.RES, exist_ok=True); f = lib.RES + "/score_log.csv"; new = not os.path.exists(f)
    with open(f, "a") as h:
        if new: h.write("time,step,detail\n")
        h.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')},{step},\"{json.dumps(k)[:400].replace(chr(34), chr(39))}\"\n")


# ---------------------------------------------------------------- statistics
def keys(d0):
    """Cluster keys of an event from its D0: ISO year-week, calendar month, 2-ISO-week block."""
    t = pd.Timestamp(d0); i = t.isocalendar(); mon = (t - pd.Timedelta(days=t.dayofweek)).toordinal()
    return f"{i.year}-W{i.week:02d}", d0[:7], int(mon // 14)


def csum(v, k): return pd.Series(np.asarray(v, float)).groupby(np.asarray(k)).sum().to_numpy()


def flip_p(v, k, n=None, seed=SEED):
    """One-sided sign-flip p on cluster sums: the share of random sign patterns whose total is >= the observed total (exact with
    <= 20 clusters). H0: cluster sums are symmetric around 0."""
    s = csum(v, k); m = len(s); n = n or NFLIP
    if m < 2: return 1.0
    if m <= 20: F = ((np.arange(2 ** m)[:, None] >> np.arange(m)) & 1).astype(np.float32) * 2 - 1; return float((F @ s.astype(np.float32) >= s.sum() - 1e-7 * abs(s).sum()).mean())
    g = np.random.default_rng(seed); hit = 0; s = s / abs(s).max() if abs(s).max() > 0 else s; tot = s.sum() - 1e-6 * abs(s).sum(); s32 = s.astype(np.float32)
    for a in range(0, n, 20000):
        F = np.where(g.random((min(20000, n - a), m), dtype=np.float32) < 0.5, np.float32(-1), np.float32(1)); hit += int(((F @ s32).astype(np.float64) >= tot).sum())
    return (hit + 1) / (n + 1)


def ct(v, k):
    """Cluster-robust t of the mean: se = sqrt(G/(G-1) x sum over clusters of (sum of (v - mean))^2) / N."""
    v = np.asarray(v, float); s = csum(v - v.mean(), k); g = len(s)
    if g < 3: return 0.0
    se = np.sqrt(g / (g - 1) * (s ** 2).sum()) / len(v); return float(v.mean() / se) if se > 0 else 0.0


def boot(v, k, n=None, seed=SEED):
    """90% percentile bootstrap interval of the mean, whole clusters resampled."""
    v = np.asarray(v, float); s = csum(v, k); c = csum(np.ones(len(v)), k); g = np.random.default_rng(seed); m = len(s); n = n or NBOOT
    if m < 3: return (np.nan, np.nan)
    i = g.integers(0, m, (n, m)); return tuple(float(x) for x in np.quantile(s[i].sum(1) / c[i].sum(1), [0.05, 0.95]))


def day_t(x):
    """Day-clustered t as mcf/analytics/robust.py: mean of per-session means over its standard error (0 with <= 2 sessions)."""
    x = np.asarray(x, float); n = len(x)
    if n <= 2 or not x.std(ddof=1) > 0: return 0.0
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(n)))


def tests(v, K, pre=""):
    """Mean, cluster t's and the BINDING p = the larger of the sign-flip p on ISO-week sums and on calendar-month sums."""
    v = np.asarray(v, float)
    if len(v) < 3: return {pre + "n": len(v), pre + "avg": float(np.mean(v)) if len(v) else np.nan, pre + "p": 1.0, pre + "week_t": 0.0, pre + "month_t": 0.0, pre + "p_week": 1.0, pre + "p_month": 1.0, pre + "p_2wk": 1.0, pre + "lo90": np.nan, pre + "hi90": np.nan}
    pw, pm = flip_p(v, K.week), flip_p(v, K.month); lo, hi = boot(v, K.week)
    return {pre + "n": len(v), pre + "avg": float(v.mean()), pre + "week_t": ct(v, K.week), pre + "month_t": ct(v, K.month), pre + "p_week": pw, pre + "p_month": pm, pre + "p": max(pw, pm),
            pre + "p_2wk": flip_p(v, K.blk), pre + "lo90": lo, pre + "hi90": hi}


# ---------------------------------------------------------------- bars
class Bars:
    """Minute bars by (ticker, run, session) from m1/ (event windows) and m1x/ (controls, placebo days); SPY from idx/."""

    def __init__(self):
        self.cal = lib.Cal(); self.ix = {}; self.touched = set()
        for f in glob.glob(lib.D + "/m1/*.npz"):
            s, g, l = os.path.basename(f)[:-4].split("_"); w = self.cal.window(l, -25, 8)
            if w: self.ix.setdefault((s, int(g)), []).append((w[0], w[-1], f))
        for f in glob.glob(lib.D + "/m1x/*.npz"):
            s, g, a, b = os.path.basename(f)[:-4].split("_"); self.ix.setdefault((s, int(g)), []).append((a, b, f))

    @staticmethod
    @functools.lru_cache(maxsize=256)
    def _load(f):
        z = np.load(f, allow_pickle=False); d = [str(x) for x in z["days"]]; lib.guard_dates(d); x = z["x"].copy(); h = z["half"] if "half" in z else np.zeros(len(d), bool)
        x[h, :, 210:] = np.nan; return {k: i for i, k in enumerate(d)}, x                  # early close: nothing after 13:00 exists

    def get(self, sym, seg, day):
        lib.guard(day)
        for a, b, f in self.ix.get((sym, seg), []):
            if a <= day <= b:
                d, x = self._load(f)
                if day in d: self.touched.add(day); return x[d[day]]
        return None

    def spy(self, day):
        f = f"{lib.D}/idx/{day}.npz"
        if not os.path.exists(f): return None
        return self._load(f)[1][0]


def first_bar(o, so, a, b):
    m = np.flatnonzero(np.isfinite(o[a:b]) & np.isfinite(so[a:b])); return a + int(m[0]) if len(m) else None


def day_trade(x, sx, pc, spc, beta, atrp, nxt=None, rc=np.nan, src=np.nan):
    """One stock-day by the PREREG per-day rules. x, sx = (7, 390) minute arrays of the stock and SPY (o, h, l, c, v, n, vw);
    nxt() -> the next session's arrays (called only for a stock halted into the close).
    Returns a dict with g = gross SHORT return in bp, hedged (minus the stock's hedged 09:50 -> 15:55 return), or {'why': reason}."""
    o, so = x[0], sx[0]; e = first_bar(o, so, 20, 51)
    if e is None: return dict(why="no entry bar 09:50-10:20 (halt / no trade)")
    if not (pc > 0 and spc > 0): return dict(why="no prior close")
    pe, se = float(o[e]), float(so[e]); gap = (pe / pc - 1) - beta * (se / spc - 1); halt = False; cl = False; q = first_bar(o, so, 385, 390)
    if q is not None: px, sp = float(o[q]), float(so[q])
    elif np.isfinite(o[360:390]).any():                       # traded after 15:30 but not in the last 5 minutes: the official close
        if not (rc > 0 and src > 0): return dict(why="no exit price")
        px, sp, cl = float(rc), float(src), True
    else:                                                     # halted into the close: a short could not cover; out at the next session's first regular bar
        nx, snx = nxt() if nxt else (None, None); m = first_bar(nx[0], snx[0], 0, 390) if nx is not None and snx is not None else None
        if m is None: return dict(why="halted into the close, no next-session bar")
        px, sp, halt = float(nx[0][m]), float(snx[0][m]), True
    g = -1e4 * ((px / pe - 1) - beta * (sp / se - 1)); e2 = first_bar(o, so, e + 1, 52)
    gl = -1e4 * ((px / float(o[e2]) - 1) - beta * (sp / float(so[e2]) - 1)) if e2 is not None else np.nan
    lo = np.nanmin(x[2][:20]) if np.isfinite(x[2][:20]).any() else np.inf
    return dict(g=g, g_late=gl, ov=-1e4 * gap, news=bool(abs(gap) >= atrp), late_bar=e != 20, halt=halt, close_exit=cl, pe=pe, se=se, upt_am=bool(lo <= 0.90 * pc))


# ---------------------------------------------------------------- costs
def cost_cells(verbose=False):
    """Half-spread per cell (period x DV20 group, the $10-30M group split at $15 when both halves have >= 20 quotes), entry and exit:
    each quote capped at 200 bp, a symbol-day without quotes = the cell's 75th percentile, value charged = cell mean + 1 standard error.
    A cell with fewer than 20 quotes is pooled with the next DV20 group."""
    q = pd.read_parquet(lib.D + "/quotes.parquet"); G = ["10-30M", "30-100M", "100M+"]; out = {}; T = []
    for per in ("FIT", "CHECK"):
        for i, g in enumerate(G):
            pool = [g]; z = q[(q.period == per) & q.dvg.isin(pool)]
            for nxt in G[i + 1:] + G[:i][::-1]:
                if z[z.which == "in"].hs.notna().sum() >= 20 and z[z.which == "out"].hs.notna().sum() >= 20: break
                pool.append(nxt); z = q[(q.period == per) & q.dvg.isin(pool)]
            halves = {"all": z}
            if g == "10-30M" and pool == [g]:
                lo, hi = z[z.px11 < 15], z[z.px11 >= 15]
                if min(lo[lo.which == "in"].hs.notna().sum(), hi[hi.which == "in"].hs.notna().sum(), lo[lo.which == "out"].hs.notna().sum(), hi[hi.which == "out"].hs.notna().sum()) >= 20: halves = {"lo": lo, "hi": hi}
            for ph, zz in halves.items():
                v = {}
                for w in ("in", "out"):
                    h = zz[zz.which == w].hs; c = h.clip(upper=200); c = c.fillna(c.quantile(0.75)); n = len(c); se = float(c.std(ddof=1) / np.sqrt(n)) if n > 1 else 0.0; v[w] = float(c.mean() + se) if n else 10.0
                    T.append(dict(period=per, dv20=g, price="<$15" if ph == "lo" else ">=$15" if ph == "hi" else "all", when="09:50" if w == "in" else "15:55", pooled_with="+".join(pool[1:]), quotes=n,
                                  no_quote=int(h.isna().sum()), capped_at_200=int((h > 200).sum()), mean_bp=round(float(c.mean()), 2) if n else np.nan, uncapped_mean_bp=round(float(h.mean()), 2) if n else np.nan,
                                  se_bp=round(se, 2), charged_bp=round(v[w], 2)))
                out[per, g, ph] = (v["in"], v["out"])
    T = pd.DataFrame(T)
    if verbose: os.makedirs(lib.RES, exist_ok=True); T.to_csv(lib.RES + "/cost_cells.csv", index=False); print(T.to_string(index=False))
    return out


def cell_of(cells, per, dv20, px11):
    g = "10-30M" if dv20 < 30e6 else "30-100M" if dv20 < 100e6 else "100M+"; per = per if per in ("FIT", "CHECK") else "FIT"
    return cells.get((per, g, "lo" if px11 < 15 else "hi")) or cells[per, g, "all"]


# ---------------------------------------------------------------- trade-day table
TCOL = ["eid", "kind", "role", "j", "k", "day", "g", "g_late", "ov", "news", "upt", "halt", "close_exit", "late_bar", "cost", "cost_long", "atrp"]


def build(periods, roles, kinds=("main", "p150", "p210"), step=""):
    """Trade-days of the pulled events of `periods`: one row per (event, role, day). ONLY the sessions of the asked roles are read.
    Days that cannot be traded are counted by reason (returned as the second value), never silently lost."""
    cal, R = s3.load(); I = pd.read_parquet(lib.D + "/inputs.parquet"); I = I[I.pull & I.period.isin(periods) & I.kind.isin(kinds)]; B = Bars(); cells = cost_cells()
    C = pd.read_parquet(lib.D + "/controls.parquet") if os.path.exists(lib.D + "/controls.parquet") else pd.DataFrame(columns=["sym", "seg", "lock_day"])
    CG = {k: g for k, g in C.groupby(["sym", "seg", "lock_day"])} if len(C) else {}
    dl = pd.read_parquet(lib.D + "/daily.parquet"); S = dl[dl.seg == -1].sort_values("day"); SC = dict(zip(S.day, S.rc)); SP = dict(zip(S.day, S.rc.shift(1)))
    rows = []; why = {}; DM = {}

    def dmap(key):
        if key not in DM: q = R[key]; DM[key] = {d: (p, s, c) for d, p, s, c in zip(q.day, q.prc, q.ssr.shift(1).fillna(False), q.rc)}
        return DM[key]

    def one(eid, kind, role, j, k, d0, key, beta, atrp, ca_rel, hin, hout):
        day = cal.shift(d0, k); bad = None
        if day is None or day > lib.LAST: bad = "off the calendar / across the block"
        elif day in cal.half: bad = "half day (never traded)"
        elif k >= ca_rel: bad = "corporate action on that day or earlier in the window"
        else:
            dd = dmap(key).get(day); x = B.get(key[0], key[1], day); sx = B.spy(day)
            if dd is None: bad = "no daily bar (no trade that day)"
            elif x is None or sx is None: bad = "no minute file"
            else:
                nd = cal.shift(day, 1); nxt = (lambda: (B.get(key[0], key[1], nd), B.spy(nd))) if nd and nd <= lib.LAST else None     # read ONLY when the stock was halted into the close
                t = day_trade(x, sx, dd[0], SP.get(day, np.nan), beta, atrp, nxt, dd[2], SC.get(day, np.nan)); bad = t.get("why")
        if bad: why[kind, role, bad] = why.get((kind, role, bad), 0) + 1; return
        upt = bool(t["upt_am"] or dd[1]); hl = float(beta * lib.leg_cost_bp(t["se"]))
        rows.append((eid, kind, role, j, k, day, t["g"], t["g_late"], t["ov"], t["news"], upt, t["halt"], t["close_exit"], t["late_bar"],
                     float(lib.leg_cost_bp(t["pe"], hin * (2 if upt else 1), hout)) + hl, float(lib.leg_cost_bp(t["pe"], hin, hout)) + hl, atrp))

    for r in I.itertuples():
        eid = f"{r.sym}|{r.seg}|{r.lock_day}"; hin, hout = cell_of(cells, r.period, r.dv20, r.px11)
        for role, ks in ROLE_DAYS[r.kind].items():
            if role in roles:
                for k in ks: one(eid, r.kind, role, -1, k, r.d0, (r.sym, r.seg), r.beta, r.atrp, r.ca_rel, hin, hout)
        if r.kind == "main" and "match" in roles:
            for c in (CG[r.sym, r.seg, r.lock_day].itertuples() if (r.sym, r.seg, r.lock_day) in CG else []):
                a, _ = s3.first_act(R[c.csym, c.cseg], cal.ix[r.d0] - 10, cal.ix[r.d0] + 9); h2 = cell_of(cells, r.period, c.dv20, c.px11)
                for k in ROLE_DAYS["main"]["ev"]: one(eid, r.kind, "match", c.j, k, r.d0, (c.csym, c.cseg), c.beta, c.atrp, 99 if a is None else a - cal.ix[r.d0], *h2)
    T = pd.DataFrame(rows, columns=TCOL); lib.guard_dates(T.day)
    W = pd.DataFrame([(a, b, c, n) for (a, b, c), n in sorted(why.items())], columns=["kind", "role", "not_traded_because", "days"])
    log(step, periods=list(periods), roles=list(roles), kinds=list(kinds), events=int(len(I)), trade_days=int(len(T)), sessions_read=len(B.touched), first=min(B.touched, default=""), last=max(B.touched, default=""))
    return T, W, I, sorted(B.touched)


def info(I):
    """Per-event facts with cluster keys (the D0 of its own kind)."""
    J = I.copy(); J["eid"] = J.sym + "|" + J.seg.astype(str) + "|" + J.lock_day; k = [keys(d) for d in J.d0]; J["week"] = [a for a, _, _ in k]; J["month"] = [b for _, b, _ in k]; J["blk"] = [c for _, _, c in k]
    return J.set_index(["kind", "eid"])


SUB = dict(etb=lambda J: J.etb_today, liq=lambda J: J.dv20 >= 50e6, runup=lambda J: J.runup >= 1.20, noadr=lambda J: ~J.adr)


def values(T, J, days=D4, kind="main", long=False, sub=None, cls=("ipo",), late=False, keepnews=False, noupt=False, ov=False, etb=False, only=None, **_):
    """Event values of one configuration. Sample = events with >= 1 traded config day AND >= 1 traded own-control day.
    Returns (V, E): V per event (g gross, net, cost, own, d_own, far, d_far, ctl, d_match, cluster keys, R), E its event trade-days."""
    if kind not in J.index.get_level_values(0): return pd.DataFrame(), pd.DataFrame()
    Jk = J.loc[kind]; Jk = Jk[Jk.cls.isin(cls)]
    if sub: Jk = Jk[SUB[sub](Jk).fillna(False).astype(bool)]
    if etb: Jk = Jk[Jk.etb_today]
    if only is not None: Jk = Jk[Jk.index.isin(only)]
    x = T[(T.kind == kind) & T.eid.isin(Jk.index)]; sg = -1.0 if long else 1.0; col = "ov" if ov else "g_late" if late else "g"
    x = x.assign(v=sg * x[col], c=0.0 if ov else x.cost_long if long else x.cost); x = x[np.isfinite(x.v)]
    if not (keepnews or ov): x = x[~x.news]
    if noupt: x = x[~x.upt]
    x = x.assign(net=x.v - x.c, r=(x.v - x.c) / (2500 * x.atrp))
    E = x[(x.role == "ev") & x.k.isin(days)]; O = x[x.role == "own"]; own = O.groupby("eid").v.mean(); e = E.groupby("eid")
    V = pd.DataFrame(dict(g=e.v.mean(), v=e.v.mean(), net=e.net.mean(), cost=e.c.mean(), R=e.r.mean(), nd=e.size())); V["own"] = own; V = V.dropna(subset=["own"]); V["d_own"] = V.g - V.own
    V["far"] = x[x.role == "far"].groupby("eid").v.mean(); V["d_far"] = V.g - V.far
    M = x[(x.role == "match") & x.k.isin(days)].groupby(["eid", "day"]).v.mean().rename("cv")          # per calendar day: mean over the controls that traded
    P = E.set_index(["eid", "day"]).v.to_frame("ev").join(M, how="inner"); P["d"] = P.ev - P.cv; pg = P.groupby("eid")
    V["ctl"] = pg.cv.mean(); V["g_paired"] = pg.ev.mean(); V["d_match"] = pg.d.mean()
    V = V.join(Jk[["week", "month", "blk", "etb_today", "period", "d0"]]); E = E[E.eid.isin(V.index)]
    return V, E.assign(w=1.0 / E.eid.map(V.nd))


def wo_days(E, col, drop):
    """Event average of `col` after removing the trade-days whose key (session or month) is in `drop`."""
    e = E[~drop]; return float(e.groupby("eid")[col].mean().mean()) if len(e) else np.nan


def level(V, E, col="net"):
    """Everything PREREG section 7 prints for a level."""
    if len(V) < 3: return dict(events=len(V))
    o = dict(events=len(V), trade_days=len(E), weeks=V.week.nunique(), months=V.month.nunique(), median=float(V[col].median()))
    o.update(tests(V[col], V)); o["avg_R"] = float(V.R.mean()) if col == "net" else np.nan
    N = len(V); c = (E.w * E[col]).groupby(E.day).sum() / N; best = c.sort_values(ascending=False).index; tot = c.sum()
    o["day_t"] = day_t(E.groupby("day")[col].mean()); o["wo_best_day"] = wo_days(E, col, E.day.isin(best[:1])); o["wo_top2_days"] = wo_days(E, col, E.day.isin(best[:2]))
    o["best_day_share"] = float(c.max() / tot) if tot > 0 else np.nan; cm = (E.w * E[col]).groupby(E.day.str[:7]).sum(); o["wo_best_month"] = wo_days(E, col, E.day.str[:7] == cm.idxmax())
    o["per_trade_day"] = float(E[col].mean()); n = len(E); r = float((E.net / (2500 * E.atrp)).mean()); o["shrunk_R"] = n / (n + 150) * r + 150 / (n + 150) * -0.10
    return o


def row(T, J, name, direction=1, common=None):
    """All printed numbers of one configuration on the trade table T (one period)."""
    c = dict(CFG[name]); c.pop("what"); lg = bool(c.pop("long", False)) or direction < 0                    # C12 is always long; a frozen direction "long" scores every config long
    if c.get("kind", "main") != "main": c["only"] = common                                               # placebos: the events common to C01
    V, E = values(T, J, long=lg, **c); o = dict(config=name, side="long" if lg else "short")
    if len(V) < 3: o["events"] = len(V); return o, V
    o.update({"net_" + k if k in ("avg", "p", "p_week", "p_month", "p_2wk", "week_t", "month_t", "lo90", "hi90", "median", "n") else k: v for k, v in level(V, E, "net").items()})
    o.update({"gross_" + k: v for k, v in level(V, E, "v").items() if k in ("avg", "p", "p_week", "p_month", "week_t", "month_t", "wo_best_day", "median")}); o["cost"] = float(V.cost.mean())
    o.update(tests(V.d_own, V, "d_own_")); o["own_level"] = float(V.own.mean()); o["gross_level"] = float(V.g.mean())
    F = V.dropna(subset=["d_far"]); o.update({k: v for k, v in tests(F.d_far, F, "d_far_").items() if k.split("_")[-1] in ("n", "avg", "p", "lo90", "hi90")})
    M = V.dropna(subset=["d_match"]); o.update(tests(M.d_match, M, "d_match_")); o["ctl_level"] = float(M.ctl.mean()) if len(M) else np.nan; o["ev_level_paired"] = float(M.g_paired.mean()) if len(M) else np.nan
    if c.get("kind", "main") == "main" and not c.get("ov"):
        for tag, kw in (("etb", dict(etb=True)), ("noupt", dict(noupt=True)), ("late", dict(late=True))):
            V2, E2 = values(T, J, long=lg, **{**c, **kw}); l2 = level(V2, E2, "net") if len(V2) >= 3 else {}
            o[tag + "_events"] = len(V2); o[tag + "_net"] = l2.get("avg", np.nan); o[tag + "_p"] = l2.get("p", np.nan); o[tag + "_wo_best_day"] = l2.get("wo_best_day", np.nan)
        o["net_plus5bp_borrow"] = o["net_avg"] - 5.0; o["not_etb_net_plus5bp"] = float(V[~V.etb_today].net.mean() - 5.0) if (~V.etb_today).any() else np.nan
        o["etb_excluded_only_because_gone"] = int((J.loc["main"].reindex(V.index).gone & ~V.etb_today).sum())
    return o, V


def table(T, J, direction=1):
    V1 = values(T, J, long=direction < 0)[0]; R = {}; VV = {}
    for n in CFG: R[n], VV[n] = row(T, J, n, direction, common=V1.index)
    if all(len(VV[k]) for k in ("C01", "C07", "C08")):                # paired: C01 gross minus the mean of the two placebos, same events
        d = (VV["C01"].g - (VV["C07"].g.reindex(VV["C01"].index) + VV["C08"].g.reindex(VV["C01"].index)) / 2).dropna()
        if len(d) >= 3: R["C01"].update(tests(d, VV["C01"].loc[d.index], "vs_placebo_"))
    return R, VV


def show(R, f):
    X = pd.DataFrame(list(R.values())).set_index("config"); X.insert(0, "source", LABEL); os.makedirs(lib.RES, exist_ok=True); X.to_csv(f"{lib.RES}/{f}.csv", float_format="%.4f")
    with pd.option_context("display.width", 250, "display.max_rows", 200): print(X.drop(columns=["source"]).T.to_string(float_format=lambda v: f"{v:.3f}"))
    return X


def need(o, *k): return all(np.isfinite(o.get(x, np.nan)) for x in k)


def placebo_clean(R):
    """Line 7: neither placebo shows a gross short return > 0 with one-sided p < 0.05 (the SMALLER of the week / month p: against us),
    and C01's gross event value minus the mean of the two placebos (same events) is > 0."""
    for k in ("C07", "C08"):
        o = R[k]
        if o.get("gross_avg", 0) > 0 and min(o.get("gross_p_week", 1), o.get("gross_p_month", 1)) < 0.05: return False
    return R["C01"].get("vs_placebo_avg", -1) > 0


# ---------------------------------------------------------------- power (control days only)
def power_rows(T, J):
    out = []
    for per in ("FIT", "CHECK"):
        for name in ["C01", "C02", "C03", "C04", "C05", "C06", "C11", "C12"]:
            c = dict(CFG[name]); nd = len(c.get("days", D4)); Jk = J.loc["main"]; Jk = Jk[(Jk.cls == "ipo") & (Jk.period == per)]
            if c.get("sub"): Jk = Jk[SUB[c["sub"]](Jk).fillna(False).astype(bool)]
            x = T[(T.role == "own") & ~T.news & T.eid.isin(Jk.index) & (T.k < -10 + min(nd, 4))]; v = x.groupby("eid").g.mean(); K = Jk.loc[v.index]; N = len(v)
            if N < 10: out.append(dict(period=per, config=name, events=N)); continue
            s = float(v.std(ddof=1)); cs = csum(v - v.mean(), K.week); G = len(cs); de = float(G / (G - 1) * (cs ** 2).sum() / N / s ** 2); se = 1.2 * s * np.sqrt(de / N); cost = float(x.groupby("eid").cost.mean().mean())
            out.append(dict(period=per, config=name, events=N, weeks=G, months=K.month.nunique(), sd_bp=s, sd_x1_2=1.2 * s, design_effect=de, se_bp=se, floor_level=2.80 * se, floor_paired=2.80 * np.sqrt(2) * se,
                            floor_level_holm=3.47 * se, mean_cost=cost, sees_5bp=2.80 * np.sqrt(2) * se <= 5, sees_cost=2.80 * np.sqrt(2) * se <= cost, sees_25bp=2.80 * np.sqrt(2) * se <= 25))
    return pd.DataFrame(out)


def planted(v, wk, mo, floor, draws=200, flips=None, seed=SEED):
    """Planted-effect check: the values are centred INSIDE this function (their mean is never returned or printed); each draw resamples
    whole D0-MONTHS with replacement (every drawn copy is its own month and keeps its weeks intact, so both the week test and the month
    test see whole clusters), adds 0 or `floor`, and runs the binding sign-flip test at 5%. Returns the two flag rates."""
    flips = flips or HFLIP; v = np.asarray(v, float) - np.mean(v); g = np.random.default_rng(seed); hit = [0, 0]
    for d in range(draws):
        i, w, m = redraw(wk, mo, g)
        for a, add in enumerate((0.0, floor)):
            x = v[i] + add; hit[a] += max(flip_p(x, w, flips, seed + d), flip_p(x, m, flips, seed + d)) < 0.05
    return hit[0] / draws, hit[1] / draws


def redraw(wk, mo, g):
    """One cluster-bootstrap draw: whole months with replacement -> (row positions, week ids, month ids); a month drawn twice gives
    two separate months with separate weeks."""
    wk = np.asarray(wk); mo = np.asarray(mo); U = np.unique(mo); wc = pd.factorize(wk)[0]; pick = g.choice(U, len(U)); ii = [np.flatnonzero(mo == u) for u in pick]
    return np.concatenate(ii), np.concatenate([n * 100000 + wc[q] for n, q in enumerate(ii)]), np.concatenate([np.full(len(q), n) for n, q in enumerate(ii)])


def conj(T, J, floor_pair, drift, bar, draws=200, flips=None, seed=SEED):
    """Power of PASS lines 1 + 3 and the luck rate under a 'young stocks just drift' world, on FIT control days only.
    Each event's control days are split: D-8, D-7 play the event, D-10, D-9 play the control (2-day arms: noisier than the real 4-day
    arms, so the power printed is on the low side). Both arms are centred inside the function. World A: + floor_pair on the pretend
    event (a true effect at the paired floor). World B: + drift on BOTH arms (level drift, no event effect).
    Draws = whole D0-months with replacement, as in planted().
    Returns rates: A lines 1+3 at 5% | B lines 1+3 at 5% (false PASS) | B lines 1+3 at 15% (false PROMISING route, upper bound)."""
    flips = flips or HFLIP; Jk = J.loc["main"]; x = T[(T.role == "own") & ~T.news & T.eid.isin(Jk[(Jk.cls == "ipo") & (Jk.period == "FIT")].index)]
    a = x[x.k >= -8].groupby("eid").g.mean(); b = x[x.k <= -9].groupby("eid").g.mean(); e = a.index.intersection(b.index); a, b = a[e] - a[e].mean(), b[e] - b[e].mean()
    K = Jk.loc[e]; wk = K.week.to_numpy(); mo = K.month.to_numpy(); g = np.random.default_rng(seed); R = np.zeros(3)
    X = x[(x.k >= -8) & x.eid.isin(e)]; X = X.assign(gc=X.g - X.g.mean()); pos = {k: n for n, k in enumerate(e)}; X = X.assign(i=X.eid.map(pos))      # centred trade-days of the pretend event arm (for the day t)
    dg = {i: q for i, q in X.groupby("i")}
    for d in range(draws):
        i, w, m = redraw(wk, mo, g); dd = pd.concat([dg[k][["day", "gc"]].assign(day=dg[k].day + f"#{c}") for k, c in zip(i, m) if k in dg])
        for world, (ae, ac) in enumerate(((floor_pair, 0.0), (drift, drift))):
            ev = a.to_numpy()[i] + ae; co = b.to_numpy()[i] + ac; dif = ev - co; dt = day_t(dd.groupby("day").gc.mean() + ae)
            p1 = max(flip_p(ev, w, flips, seed + d), flip_p(ev, m, flips, seed + d)); p3 = max(flip_p(dif, w, flips, seed + d), flip_p(dif, m, flips, seed + d)); tt = min(ct(ev, w), ct(ev, m))
            if world == 0: R[0] += p1 < 0.05 and p3 < 0.05 and tt >= 1.5 and dt >= bar and dif.mean() > 0
            else: R[1] += p1 < 0.05 and p3 < 0.05 and tt >= 1.5 and dt >= bar and dif.mean() > 0; R[2] += p1 < 0.15 and p3 < 0.15 and tt >= 1.5 and dt >= 1.5 and dif.mean() > 0
    return R / draws


def power():
    T, W, I, S = build(("FIT", "CHECK"), ("own",), ("main",), "power"); J = info(I); assert set(T.role) <= {"own"} and (T.k <= -7).all() and (T.k >= -10).all()
    pd.DataFrame(dict(session=S)).to_csv(lib.RES + "/power_sessions.csv", index=False); P = power_rows(T, J); P.insert(0, "source", LABEL + " (own-control days D-10..D-7 only)"); P.to_csv(lib.RES + "/power.csv", index=False, float_format="%.3f")
    print("POWER - own-control days only; spread and counts, no mean of any return. SD is inflated x1.2 for event days (a guess, pre-set).\n" + P.drop(columns=["source"]).to_string(index=False, float_format=lambda v: f"{v:.2f}"))
    print("days not traded, by reason:\n" + W.to_string(index=False)); Jk = J.loc["main"]; Jk = Jk[(Jk.cls == "ipo") & (Jk.period == "FIT")]
    x = T[~T.news & T.eid.isin(Jk.index)]; v = x.groupby("eid").g.mean(); K = Jk.loc[v.index]; f = P[(P.period == "FIT") & (P.config == "C01")].iloc[0]; c = P[(P.period == "CHECK") & (P.config == "C01")].iloc[0]
    r0, r1 = planted(v, K.week, K.month, f.floor_level); cj = conj(T, J, f.floor_paired, f.floor_level + f.mean_cost, tbar())
    o = dict(source=LABEL, planted_false_flags=r0, planted_hits_at_floor=r1, planted_ok=bool(r0 <= 0.10 and r1 >= 0.70), fit_floor_level=float(f.floor_level), fit_floor_paired=float(f.floor_paired),
             check_floor_level=float(c.floor_level), check_floor_paired=float(c.floor_paired), check_mean_cost=float(c.mean_cost), underpowered=bool(c.floor_paired > c.mean_cost),
             no_effect_word_allowed=bool(c.floor_paired <= 10.0), pass_power_lines_1_3_at_fit_paired_floor=float(cj[0]), drift_null_false_pass=float(cj[1]), drift_null_promising_one_route=float(cj[2]),
             drift_null_promising_bound_6_routes=float(min(1.0, 6 * cj[2])), day_t_bar=tbar(), configs_counted=nconf(), sessions_read=len(S))
    json.dump(o, open(lib.RES + "/power.json", "w"), indent=1); print(json.dumps(o, indent=1))
    print("C01 CHECK is", "UNDERPOWERED (paired floor above the mean cost): a null will read 'not shown'" if o["underpowered"] else "not underpowered by the pre-set rule",
          "| planted-effect check", "PASSED" if o["planted_ok"] else "FAILED - fix the code, not the definitions; fit refuses to run")


# ---------------------------------------------------------------- FIT, freeze, CHECK
def fit():
    P = json.load(open(lib.RES + "/power.json")); assert P["planted_ok"], "planted-effect check failed: fix the code first"
    assert not os.path.exists(lib.RES + "/frozen.json"), "frozen.json exists: FIT was already scored (a re-run is a new look and must be counted)"
    T, W, I, _ = build(("FIT",), ("own", "far", "ev", "match"), step="fit"); J = info(I); R, _ = table(T, J, 1); c = R["C01"]; direction = 1
    if c.get("gross_avg", 0) < 0 and abs(c.get("gross_week_t", 0)) >= 1.5 and abs(c["gross_avg"]) > c["cost"]: direction = -1; R, _ = table(T, J, -1)
    for n, o in R.items():
        o["qualifies"] = bool(need(o, "gross_week_t", "gross_avg", "cost", "wo_best_day", "d_own_avg") and o["gross_week_t"] >= 1.5 and o["gross_avg"] > o["cost"] and o["wo_best_day"] > 0 and o["d_own_avg"] > 0
                              and n not in ("C07", "C08", "C09", "C10", "C13", "C14") and (n != "C12" or direction < 0))
    show(R, "fit"); print("days not traded, by reason:\n" + W.to_string(index=False)); main = "C12" if direction < 0 else "C01"
    F = dict(source=LABEL, direction="long" if direction < 0 else "short", primary=main, qualifiers=[n for n, o in R.items() if o["qualifies"]], configs_counted=nconf(), day_t_bar=tbar(), power=P,
             fit={n: {k: (None if isinstance(v, float) and not np.isfinite(v) else v) for k, v in o.items()} for n, o in R.items()})
    json.dump(F, open(lib.RES + "/frozen.json", "w"), indent=1, default=lambda v: v.item() if hasattr(v, "item") else str(v)); print("FROZEN:", F["direction"], "qualifiers", F["qualifiers"], "| day t bar", round(tbar(), 2), "| push frozen.json BEFORE check")


def verdict(R, F, halves):
    """PREREG section 9 on the CHECK table R. Returns (verdict, mechanism word, detail lines)."""
    P = F["power"]; lg = F["direction"] == "long"; m = R[F["primary"]]; pc = placebo_clean(R); bar = max(F["day_t_bar"], tbar()); L = {}

    def lines(o, p13, p4, dt, nmin, wmin):
        l = {}
        l[1] = need(o, "net_avg", "net_p", "net_week_t", "net_month_t", "day_t") and o["net_avg"] > 0 and o["net_p"] < p13 and o["net_week_t"] >= 1.5 and o["net_month_t"] >= 1.5 and o["day_t"] >= dt
        l[2] = need(o, "wo_best_day", "wo_top2_days", "best_day_share", "wo_best_month") and o["wo_best_day"] > 0 and o["wo_top2_days"] > 0 and o["best_day_share"] < 0.5 and o["wo_best_month"] > 0
        l[3] = need(o, "d_own_avg", "d_own_p") and o["d_own_avg"] > 0 and o["d_own_p"] < p13
        l[4] = need(o, "d_match_avg", "d_match_p") and o["d_match_avg"] > 0 and o["d_match_p"] < p4
        l[5] = True if lg else bool(need(o, "etb_net", "etb_p", "etb_wo_best_day", "noupt_net") and o["etb_net"] > 0 and o["etb_p"] < 0.15 and o["etb_wo_best_day"] > 0 and o["noupt_net"] > 0)
        l[6] = need(o, "late_net", "net_plus5bp_borrow") and o["late_net"] > 0 and (lg or o["net_plus5bp_borrow"] > 0)
        l[7] = pc
        l[8] = all(h > 0 for h in halves) and len(halves) == 2 and o.get("events", 0) >= nmin and o.get("weeks", 0) >= wmin and need(o, "per_trade_day") and (o["per_trade_day"] > 0) == (o["net_avg"] > 0)
        return {k: bool(v) for k, v in l.items()}
    q = F["primary"] in F["qualifiers"]; L["PASS"] = lines(m, 0.05, 0.10, bar, 100, 60); L["PROMISING"] = lines(m, 0.15, 0.15, 1.5, 60, 0); v = "FAIL"; det = []
    if q and not lg and all(L["PASS"].values()): v = "PASS"
    elif q and all(L["PROMISING"].values()): v = "PROMISING (C01)" if not lg else "PROMISING (C12 long; the mechanism predicts the other sign)"
    ps = sorted((R[k].get("net_p", 1.0), k) for k in SECOND); h = 0.0; holm = {}
    for i, (p, k) in enumerate(ps): h = max(h, min(1.0, p * (len(SECOND) - i))); holm[k] = h
    for k in ("C02", "C03", "C05", "C06", "C11"):                     # C04 is the borrow condition, never a verdict by itself
        o = R[k]; o["holm_p"] = holm[k]
        ok = (k in F["qualifiers"] and holm[k] < 0.05 and need(o, "wo_best_day", "d_own_avg", "d_own_p", "d_match_avg", "d_match_p") and o["wo_best_day"] > 0 and o["d_own_avg"] > 0 and o["d_own_p"] < 0.15
              and o["d_match_avg"] > 0 and o["d_match_p"] < 0.15 and pc and (lg or (need(o, "etb_net") and o["etb_net"] > 0)))
        if ok: det.append(f"secondary {k} meets the PROMISING route"); v = v if v != "FAIL" else f"PROMISING ({k})"
    R["C04"]["holm_p"] = holm["C04"]
    if not q: det.append(f"{F['primary']} did not qualify on FIT")
    cost = m.get("cost", np.nan); inside = lambda a, b: need(m, a, b) and -cost < m[a] and m[b] < cost; far_ok = not (need(m, "d_far_lo90", "d_far_hi90") and (m["d_far_lo90"] > cost or m["d_far_hi90"] < -cost))
    if v == "FAIL": v = "FAIL (ruled out: the 90% intervals of both differences lie inside +/- the mean cost)" if (inside("d_own_lo90", "d_own_hi90") and inside("d_match_lo90", "d_match_hi90") and far_ok and not P["underpowered"]) else "FAIL (not shown)"
    below = lambda b: need(m, b) and m[b] < 10.0
    if need(m, "d_own_avg", "d_own_p", "d_match_avg", "d_match_p") and m["d_own_avg"] > 0 and m["d_own_p"] < 0.05 and m["d_match_avg"] > 0 and m["d_match_p"] < 0.10 and pc: w = "SUPPORTED"
    elif P["no_effect_word_allowed"] and below("d_own_hi90") and below("d_match_hi90") and not (need(m, "d_far_lo90") and m["d_far_lo90"] > 10.0): w = "NO EFFECT OF 10 bp OR MORE"
    else: w = "UNDECIDED"
    return v, w + " (gross, on days without a 1-ATR morning gap)", L, det


def check():
    F = json.load(open(lib.RES + "/frozen.json")); assert not os.path.exists(lib.RES + "/verdict.json"), "CHECK was already opened once (verdict.json exists)"
    T, W, I, _ = build(("CHECK",), ("own", "far", "ev", "match"), step="check"); J = info(I); d = -1 if F["direction"] == "long" else 1; R, VV = table(T, J, d); V = VV[F["primary"]]
    halves = [float(V[V.d0 < "2024-11-01"].net.mean()), float(V[V.d0 > "2025-02-28"].net.mean())] if len(V) else []
    v, w, L, det = verdict(R, F, [h for h in halves if np.isfinite(h)]); show(R, "check"); print("days not traded, by reason:\n" + W.to_string(index=False))
    M = VV[F["primary"]].dropna(subset=["d_match"]); C = pd.read_parquet(lib.D + "/controls.parquet"); C = C.assign(eid=C.sym + "|" + C.seg.astype(str) + "|" + C.lock_day)
    yb = {b: float(M[M.index.isin(C[C.band == b].eid)].d_match.mean()) for b in ("young", "old")} if len(M) else {}
    out = dict(source=LABEL, verdict=v, mechanism=w, lines=L, notes=det, halves_net_bp=halves, d_match_by_band_description=yb, configs_counted=nconf(), day_t_bar=max(F["day_t_bar"], tbar()),
               news_days=T.groupby(["kind", "role"]).news.agg(["sum", "size"]).reset_index().astype(str).values.tolist(), underpowered=F["power"]["underpowered"])
    json.dump(out, open(lib.RES + "/verdict.json", "w"), indent=1); print(json.dumps(out, indent=1))


def costs(): cost_cells(verbose=True)


if __name__ == "__main__":
    if sys.argv[1] == "selftest": import selftest; selftest.main()
    else: {"costs": costs, "power": power, "fit": fit, "check": check}[sys.argv[1]]()
