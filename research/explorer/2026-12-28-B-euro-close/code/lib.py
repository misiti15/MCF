"""B20 shared, FROZEN helpers (pre-registration 2026-12-28). Every analyst script of this study imports from here; nothing below may be
changed after the first score without a dated line in ADDENDUM.md. Source label for every number: "2-year history bars".

Bars: 5-minute, bar k starts 09:30 + 5k min ET (k = 0..77). "Path column" j: col 0 = OPEN of bar 4 (09:50), col j >= 1 = CLOSE of bar 3 + j
(col 20 = 11:30, col 32 = 12:30, col 73 = 15:55). The 09:30 open is never used. LOCKED BLOCK 2024-11-01..2025-02-28 is asserted absent.
CHECK outcomes (2026) are refused until results/frozen.json exists, unless blind_seed is given (one random sign per session).
Usage: B20_DATA=<dir> python -c "import lib; lib.cube()"        Educational only - not financial advice."""
import datetime as dt, functools, hashlib, json, os, sys
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, "..", "results")
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", ".."))
from mcf import costs as _costs                      # noqa: E402
from mcf.analytics import robust as _robust          # noqa: E402

SOURCE = "2-year history bars"
LOCK0, LOCK1 = "2024-11-01", "2025-02-28"
FIT_END = "2025-12-31"                                # FIT = sessions <= this date, CHECK = later
NB, B0950, B1555 = 78, 4, 77
MIN_PRIOR, MAX_PRIOR, PRIOR_DAYS = 4, 20, 45         # prior sessions used for beta and scale
ELIG = dict(px=5.0, adv=1e7); FLOOR = dict(px=10.0, adv=2.5e7)   # P1 eligibility; common floor for the cross-group contrasts
SECTOR = "XLK XLF XLE XLV XLP XLY XLI XLB XLU XLC XLRE SMH".split()
EXTRA = "SPY QQQ VGK EWJ FXI EWT EWY".split()
EU_FAMILY = ("EU", "EU_EARLY", "EU_WEAK")


# ------------------------------------------------------------------------------------------------ clock and calendar
def locked(day): return LOCK0 <= str(day)[:10] <= LOCK1
def bs(hhmm):
    """Index of the bar STARTING at hh:mm ET (its open is the price at hh:mm)."""
    h, m = map(int, hhmm.split(":")); k, r = divmod(h * 60 + m - 570, 5); assert r == 0 and 0 <= k < NB, hhmm; return k
def be(hhmm): return bs(hhmm) - 1                    # bar ENDING at hh:mm (its close is the price at hh:mm)
def col(hhmm): return bs(hhmm) - B0950                # path column of clock time hh:mm (09:50 -> 0, 11:30 -> 20)
def period(day): return "FIT" if str(day) <= FIT_END else "CHECK"
def mismatch(day):
    """True in the clock-change weeks: Europe's 17:30 CET close falls at 12:30 ET instead of 11:30 ET."""
    t = dt.datetime.fromisoformat(str(day) + "T12:00")
    gap = t.replace(tzinfo=ZoneInfo("Europe/Berlin")).utcoffset() - t.replace(tzinfo=ZoneInfo("America/New_York")).utcoffset()
    return gap != dt.timedelta(hours=6)
def t_close(day): return "12:30" if mismatch(day) else "11:30"       # true European close in ET


@functools.lru_cache(None)
def symbols():
    s = pd.read_csv(os.path.join(RES, "symbols.csv")).fillna(""); assert s.symbol.is_unique; return s
@functools.lru_cache(None)
def _closed():
    h = pd.read_csv(os.path.join(RES, "home_closed.csv")); out = {}
    for c, d in zip(h.cal, h.date): out.setdefault(c, set()).add(d)
    return out
def cal_shut(cal, day): return day in _closed().get("ALL", ()) or day in _closed().get(cal, ())
def home_status(sym, day):
    """'open' = every European home line trades normal hours that day; 'shut' = every one shut (or shut before 09:50 ET);
    'partial' = one of two lines shut; '' = no European line (ASIA, US_PRIMARY without one). EU scored tests need 'open'."""
    r = symbols().set_index("symbol").loc[sym]; cals = [c for c in (r["cal"], r["cal2"]) if c]
    if r["group"] == "ASIA" or not cals: return ""
    n = sum(cal_shut(c, day) for c in cals); return "open" if n == 0 else "shut" if n == len(cals) else "partial"


@functools.lru_cache(None)
def sessions():
    """One row per built session: period, mismatch, half_day, truncated, n_prior (usable prior sessions within 45 days, max 20),
    scored (full day, not truncated, n_prior >= 4). From results/panel_manifest.json: no bar data needed."""
    m = json.load(open(os.path.join(RES, "panel_manifest.json")))["per_session"]
    d = pd.DataFrame([dict(day=k, half=int(v["half_day"]), trunc=int(v["truncated"]), spy_bars=int(v["spy_bars"])) for k, v in sorted(m.items())])
    assert not d.day.map(locked).any(), "LOCKED BLOCK session in manifest"
    return _calendar(d)
def _calendar(d):
    d = d.reset_index(drop=True).copy(); d["period"] = d.day.map(period); d["mismatch"] = d.day.map(mismatch)
    good = ((d.half == 0) & (d.trunc == 0)).to_numpy(); dates = pd.to_datetime(d.day).to_numpy(); pri = []
    for i in range(len(d)):
        p = [j for j in range(i - 1, -1, -1) if good[j] and (dates[i] - dates[j]) <= np.timedelta64(PRIOR_DAYS, "D")][:MAX_PRIOR]; pri.append(p)
    d["priors"] = pri; d["n_prior"] = [len(p) for p in pri]; d["scored"] = good & (d.n_prior >= MIN_PRIOR).to_numpy()
    return d


# ------------------------------------------------------------------------------------------------ panel and cube
def load_panel(day):
    """One session's panel (dict of arrays) with the locked-block assertions."""
    assert not locked(day), f"LOCKED BLOCK: {day}"
    z = np.load(os.path.join(os.environ["B20_DATA"], "panel", f"{day}.npz"), allow_pickle=True); z = {k: z[k] for k in z.files}
    assert not locked(str(z["prev"])), "LOCKED BLOCK in prev"
    assert not any(locked(x) for x in z["d_dates"] if x), "LOCKED BLOCK in d_dates"
    return z


def cube_symbols():
    s = symbols(); etfs = sorted(set(s.us_sector_etf) | set(SECTOR) | set(EXTRA)); return list(s.symbol) + [e for e in etfs if e not in set(s.symbol)]


def make_cube(days, syms, P, grp=None, etf=None, half=None, trunc=None):
    """Assemble a cube from per-day dicts P[day] = dict(sym, o, h, l, c, v, adv, atr, pc, d_ret). Used by cube() and by the tests."""
    D, N = len(days), len(syms); ix = {s: i for i, s in enumerate(syms)}
    cu = {q: np.full((D, N, NB), np.nan, "f4") for q in "ohlcv"}; meta = {q: np.full((D, N), np.nan) for q in ("adv", "atr", "pc")}
    dret = np.full((D, N, 60), np.nan, "f4")
    for di, day in enumerate(days):
        assert not locked(day); z = P[day]; pos = {s: i for i, s in enumerate(z["sym"])}
        a = np.array([ix[s] for s in syms if s in pos], int); b = np.array([pos[s] for s in syms if s in pos], int)
        for q in "ohlcv": cu[q][di, a] = z[q][b]
        for q in meta: meta[q][di, a] = z[q][b]
        if "d_ret" in z: dret[di, a] = z["d_ret"][b]
    S = symbols().set_index("symbol")
    grp = grp or {s: (S.group[s] if s in S.index else "ETF") for s in syms}; etf = etf or {s: (S.us_sector_etf[s] if s in S.index else "SPY") for s in syms}
    cal = _calendar(pd.DataFrame(dict(day=list(days), half=half if half is not None else 0, trunc=trunc if trunc is not None else 0)))
    out = dict(days=list(days), sym=list(syms), ix=ix, grp=np.array([grp[s] for s in syms]), etf_ix=np.array([ix[etf[s]] for s in syms]), cal=cal, dret=dret, **cu, **meta)
    _derive(out); return out


def _derive(cu):
    """Forward-filled 09:50-anchored 5-minute path, its returns and the cumulative sums used for beta and scale."""
    p = np.concatenate([cu["o"][:, :, B0950:B0950 + 1], cu["c"][:, :, B0950:]], 2).astype(float)          # [D, N, 75]
    ok = np.isfinite(p); idx = np.where(ok, np.arange(p.shape[2]), 0); idx = np.maximum.accumulate(idx, 2)
    f = np.take_along_axis(p, idx, 2); f[~ok[:, :, 0]] = np.nan                                             # no 09:50-09:55 print: session unusable for that name
    r = f[:, :, 1:] / f[:, :, :-1] - 1; e = r[:, cu["etf_ix"], :]
    z = np.zeros(r.shape[:2] + (1,)); cs = lambda x: np.concatenate([z, np.cumsum(x, 2)], 2)
    cu["_p"], cu["_r"], cu["_nn"], cu["_ne"], cu["_ee"] = f, r, cs(r * r), cs(r * e), cs(e * e); cu["_cache"] = {}


def cube(rebuild=False):
    """All sessions x (study symbols + ETFs) from the panel; cached at $B20_DATA/cube.pkl (outside git)."""
    f = os.path.join(os.environ["B20_DATA"], "cube.pkl"); syms = cube_symbols(); ses = sessions()
    if os.path.exists(f) and not rebuild:
        cu = pd.read_pickle(f)
        if cu["sym"] == syms and cu["days"] == list(ses.day): _derive(cu); return cu
    keep = set(syms); P = {}
    for day in ses.day:
        z = load_panel(day); m = np.array([s in keep for s in z["sym"]])
        P[day] = dict(sym=z["sym"][m], **{q: z[q][m] for q in ("o", "h", "l", "c", "v", "adv", "atr", "pc", "d_ret")})
    cu = make_cube(list(ses.day), syms, P, half=ses.half.to_numpy(), trunc=ses.trunc.to_numpy())
    pd.to_pickle({k: v for k, v in cu.items() if not k.startswith("_")}, f); return cu


# ------------------------------------------------------------------------------------------------ beta and scale (prior sessions only)
def beta(cu, d):
    """Hedge beta of every name to its peer ETF for session index d, from PRIOR sessions only: slope of 30-minute returns (09:50-15:50,
    12 per session, name clipped at +-10%) pooled over the prior <= 20 usable sessions (>= 4 sessions and >= 40 returns), shrunk
    toward the same-session median raw beta of its group family: w = n / (n + 80); clipped to [0, 2.5].  -> (beta, raw, n_obs)"""
    key = ("beta", d)
    if key in cu["_cache"]: return cu["_cache"][key]
    pri = cu["cal"].priors[d]; N = len(cu["sym"]); nanv = np.full(N, np.nan)
    if len(pri) < MIN_PRIOR: out = (nanv, nanv.copy(), np.zeros(N)); cu["_cache"][key] = out; return out
    g = cu["_p"][pri][:, :, ::6]; x = np.clip(g[:, :, 1:] / g[:, :, :-1] - 1, -.10, .10); e = x[:, cu["etf_ix"], :]             # [P, N, 12]
    ok = np.isfinite(x) & np.isfinite(e); n = ok.sum((0, 2)); ns = ok.any(2).sum(0)
    x0, e0 = np.where(ok, x, 0), np.where(ok, e, 0); nn = np.maximum(n, 1)
    sxe = (x0 * e0).sum((0, 2)) - x0.sum((0, 2)) * e0.sum((0, 2)) / nn; see = (e0 * e0).sum((0, 2)) - e0.sum((0, 2)) ** 2 / nn
    with np.errstate(invalid="ignore", divide="ignore"): raw = np.where((n >= 40) & (ns >= MIN_PRIOR) & (see > 0), sxe / see, np.nan)
    fam = np.where(np.isin(cu["grp"], EU_FAMILY), "EU", cu["grp"]); b = nanv.copy()
    for f in set(fam):
        m = fam == f; v = raw[m]
        if np.isfinite(v).any(): w = n[m] / (n[m] + 80.0); b[m] = np.clip(w * v + (1 - w) * np.nanmedian(v), 0.0, 2.5)
    out = (b, raw, n); cu["_cache"][key] = out; return out


def scale(cu, d, a, b, bta=None):
    """Expected size of the hedged move between path columns a < b (return units): sqrt of the mean, over the prior <= 20 usable sessions
    (>= 4 with a 09:50 print), of the sum of squared 5-minute hedged returns in the SAME clock window, at this session's beta."""
    bta = beta(cu, d)[0] if bta is None else bta; pri = cu["cal"].priors[d]
    if len(pri) < MIN_PRIOR: return np.full(len(cu["sym"]), np.nan)
    dd = lambda q: cu[q][pri][:, :, b] - cu[q][pri][:, :, a]
    rss = dd("_nn") - 2 * bta * dd("_ne") + bta ** 2 * dd("_ee"); n = np.isfinite(rss).sum(0)
    with np.errstate(invalid="ignore"): return np.where(n >= MIN_PRIOR, np.sqrt(np.nanmean(np.where(n[None] > 0, rss, 0.0), 0)), np.nan)


# ------------------------------------------------------------------------------------------------ signal and outcome
def px_col(cu, d, j):
    """RAW (never forward-filled) price at path column j: open of bar 4 for j = 0, else the close of bar 3 + j."""
    return (cu["o"][d, :, B0950] if j == 0 else cu["c"][d, :, B0950 - 1 + j]).astype(float)


def signal(cu, d, a, b, bta=None):
    """Gap from peers between path columns a and b, known at the time of column b. Strict prints: the name and its ETF must both
    print in the bars that give the two prices (no stale price). gap = name return - beta x peer ETF return; z = gap / scale(d, a, b)."""
    bta = beta(cu, d)[0] if bta is None else bta; e = cu["etf_ix"]; p0, p1 = px_col(cu, d, a), px_col(cu, d, b)
    rn, re_ = p1 / p0 - 1, (p1 / p0 - 1)[e]; gap = rn - bta * re_; s = scale(cu, d, a, b, bta)
    with np.errstate(invalid="ignore", divide="ignore"): z = np.where(s > 0, gap / s, np.nan)
    return dict(gap=gap, z=z, beta=bta, scale=s, name_ret=rn, etf_ret=re_)


def entry_ok(cu, d, kc):
    """Event guard, all known before the entry at the open of bar kc + 2: the name printed in the bar ending at c (kc), in the next bar
    (kc + 1, the auction bar) and at the entry bar's open. Otherwise no event (counted per group)."""
    c, o = cu["c"][d], cu["o"][d]; return np.isfinite(c[:, kc]) & np.isfinite(c[:, kc + 1]) & np.isfinite(o[:, kc + 2])


def check_is_open(): return os.path.exists(os.path.join(RES, "frozen.json"))
def session_sign(day, seed):
    """One seeded random +-1 per session (blind / planted-effect / permutation work)."""
    return 1.0 if hashlib.sha256(f"{seed}|{day}".encode()).digest()[0] % 2 else -1.0


def outcome(cu, d, ke, exit_, bta=None, hedged=True, blind_seed=None):
    """Hedged return (unsigned: multiply by sign(gap) yourself) from the OPEN of bar ke to the exit.
    exit_ = ("x", 77): open of the 15:55 bar; if the name has none, its last close in bars 76, 75, 74; else NaN (dropped, counted).
    exit_ = ("c", k): close of bar k; if none, the close of k - 1, then k - 2; else NaN.  The ETF price comes from the SAME bar and field.
    CHECK sessions are refused until results/frozen.json exists; blind_seed multiplies the session by one random sign instead."""
    day = cu["days"][d]
    assert blind_seed is not None or period(day) == "FIT" or check_is_open(), f"CHECK is locked: {day}"
    bta = beta(cu, d)[0] if bta is None else bta; e = cu["etf_ix"]; o, c = cu["o"][d].astype(float), cu["c"][d].astype(float)
    kind, k = exit_; cands = ([o[:, k]] if kind == "x" else [c[:, k]]) + [c[:, k - 1], c[:, k - 2]] + ([c[:, k - 3]] if kind == "x" else [])
    xn = np.full(len(e), np.nan); xe = xn.copy()
    for v in cands:
        m = np.isnan(xn) & np.isfinite(v); xn[m] = v[m]; xe[m] = v[e][m]
    rn, re_ = xn / o[:, ke] - 1, xe / o[e, ke] - 1; r = rn - bta * re_ if hedged else rn
    s = 1.0 if blind_seed is None else session_sign(day, blind_seed)
    return dict(ret=s * r, name_ret=s * rn, etf_ret=s * re_, entry_px=o[:, ke], etf_entry_px=o[e, ke], exit_px=xn)


def eligible(cu, d, floor=ELIG):
    """Prior-day facts only: previous close >= floor px, panel adv >= floor adv, a valid beta. Home-market status is applied separately."""
    with np.errstate(invalid="ignore"): return (cu["pc"][d] >= floor["px"]) & (cu["adv"][d] >= floor["adv"]) & np.isfinite(beta(cu, d)[0])


def atr_ok(cu, d):
    """False if any of the last 15 prior daily returns is beyond +-35% (split / ratio change / instrument change): ATR not trusted."""
    with np.errstate(invalid="ignore"): return ~(np.abs(cu["dret"][d][:, -15:]) > .35).any(1) & np.isfinite(cu["atr"][d])


def fm_slope(z, u, clip=3.0):
    """One session's cross-sectional slope through the origin of the standardised outcome u on the winsorised signal z."""
    z = np.clip(np.asarray(z, float), -clip, clip); u = np.asarray(u, float); m = np.isfinite(z) & np.isfinite(u)
    return float((z[m] * u[m]).sum() / (z[m] ** 2).sum()) if m.sum() >= 5 and (z[m] ** 2).sum() > 0 else np.nan


# ------------------------------------------------------------------------------------------------ costs (LR8 via mcf.costs)
@functools.lru_cache(None)
def _model():
    from mcf.config import load_config
    m = _costs.live_model(load_config()); assert m, "LR8 live model missing from config"; return m
def _old_fee_gap_bp(px, day):
    """Fees in force before the first dated config entry (the config starts SEC at 2025-05-14 and TAF / CAT at 2025-01-01), so the
    2024 and early-2025 sessions are not costed cheaper: SEC $27.80 per $1M of sales, TAF $0.000166 and CAT $0.00005 x 2 per share."""
    px = np.asarray(px, float); day = str(day)
    return (0.278 if day < "2025-05-14" else 0.0) + ((0.000166 + 0.0001) / px * 1e4 if day < "2025-01-01" else 0.0 * px)
def fees_bp(px, day):
    """Round-trip regulatory fees in bp of one leg: the dated config rates (mcf.costs.rate_on) + the pre-config gap above."""
    f = _model()["fees"]; day = str(day); R = _costs.rate_on
    sec = R(f["sec_per_million"], day).get("rate", 0.0); taf = R(f["taf"], day).get("per_share", 0.0); cat = R(f["cat"], day).get("per_share_side", 0.0)
    return sec / 100.0 + (taf + 2 * cat) / np.asarray(px, float) * 1e4 + _old_fee_gap_bp(px, day)
def spread_bp(px, adv, stress=1.0):
    """Stand-in for the quoted spread paid over a round trip (no quotes may be pulled in this run): max($0.01, 2 bp) for adv >= $50M,
    max($0.02, 4 bp) below. stress = 2 is the required harsher line."""
    px = np.asarray(px, float); thin = np.asarray(adv, float) < 5e7
    return stress * np.where(thin, np.maximum(200.0 / px, 4.0), np.maximum(100.0 / px, 2.0))
def leg_cost_bp(px, day, adv, stress=1.0, stop_exit=False):
    """Round-trip cost in bp of one leg at price px: LR8 entry (1 bp) + LR8 exit (market: max($0.01, 1 bp); stop: max($0.02, 4 bp),
    x stress) + fees + the spread stand-in. Equals mcf.costs.lot_costs + spread_bp (asserted in test_lib.py)."""
    m = _model(); px = np.asarray(px, float)
    ex = np.maximum(1e4 * m["stop_min_per_share"] / px, m["stop_bps"]) if stop_exit else np.maximum(1e4 * m["market_exit_min_per_share"] / px, m["market_exit_bps"])
    return m["entry_bps"] + stress * ex + fees_bp(px, day) + spread_bp(px, adv, stress)
def K_bp(px, etf_px, bta, day, adv, hedged=True, stress=1.0, stop_exit=False):
    """Cost K of one round trip in bp of the name's notional: name leg + |beta| x peer-ETF leg (ETF taken as adv >= $50M)."""
    k = leg_cost_bp(px, day, adv, stress, stop_exit)
    return k + (np.abs(bta) * leg_cost_bp(etf_px, day, 1e9, stress) if hedged else 0.0)
def lot_cost_usd(side, entry, qty, exit_px, reason, day, adv, stress=1.0):
    """$ cost of one closed lot for the setup engine: mcf.costs.lot_costs (reason 'stop' or 'flatten'; x stress on its exit term)
    + the pre-config fee gap + the spread stand-in (both on the entry notional)."""
    c = _costs.lot_costs(side, entry, qty, [(qty, exit_px, reason)], None, str(day), _model()); notional = entry * qty
    return c["total"] + (stress - 1) * (c["stop"] + c["market"]) + (float(spread_bp(entry, adv, stress)) + float(_old_fee_gap_bp(entry, day))) * notional / 1e4


# ------------------------------------------------------------------------------------------------ statistics
def day_stats(day, val, n_perm=2000, seed=20):
    """Per-event values -> the table every cited line needs. mean_day = mean of per-session means (the scored quantity), t = day-clustered t
    (mcf.analytics.robust.day_t), wo_best / wo_top2 = per-event average without the best 1 / 2 sessions by total (robust.wo_top_days),
    best_share = best session's share of the total (None if total <= 0), perm_p = two-sided session sign-flip permutation p of mean_day."""
    f = pd.DataFrame(dict(day=np.asarray(day), v=np.asarray(val, float))).dropna()
    if not len(f): return dict(n=0, sessions=0)
    g = f.groupby("day").v.agg(["size", "sum", "mean"]); days = {k: [int(a), float(b)] for k, a, b in zip(g.index, g["size"], g["sum"])}
    m = g["mean"].to_numpy(); n = len(m); se = float(m.std(ddof=1) / np.sqrt(n)) if n > 1 else np.nan; tot = float(g["sum"].sum())
    rng = np.random.default_rng(seed); flips = rng.choice([-1.0, 1.0], size=(n_perm, n)); pm = np.abs((flips * m).mean(1))
    return dict(n=int(len(f)), sessions=n, mean_event=float(f.v.mean()), mean_day=float(m.mean()), se_day=se, t=_robust.day_t(m),
                wo_best=_robust.wo_top_days(days, 1), wo_top2=_robust.wo_top_days(days, 2), best_share=(float(g["sum"].max()) / tot if tot > 0 else None),
                perm_p=float((1 + (pm >= abs(m.mean()) - 1e-15).sum()) / (1 + n_perm)), green_days=float((m > 0).mean()))
def series_stats(x, n_perm=2000, seed=20):
    """One value per session (contrasts): n, mean, se, day t, session sign-flip permutation p, mean without the 2 best / 2 worst sessions."""
    x = np.asarray(x, float); x = x[np.isfinite(x)]; n = len(x)
    if n < 3: return dict(n=n)
    rng = np.random.default_rng(seed); pm = np.abs((rng.choice([-1.0, 1.0], size=(n_perm, n)) * x).mean(1)); o = np.sort(x)
    return dict(n=n, mean=float(x.mean()), se=float(x.std(ddof=1) / np.sqrt(n)), t=_robust.day_t(x), perm_p=float((1 + (pm >= abs(x.mean()) - 1e-15).sum()) / (1 + n_perm)),
                wo_top2=float(o[:-2].mean()), wo_bottom2=float(o[2:].mean()))
def blind_se(x):
    """Standard error of a per-session series WITHOUT its sign: sqrt(mean(x^2) / n). Never below the usual SE; shows no direction."""
    x = np.asarray(x, float); x = x[np.isfinite(x)]; return float(np.sqrt((x ** 2).mean() / len(x))) if len(x) else np.nan
def mde(se, mult=2.8): return mult * se              # smallest visible effect: 80% power, two-sided 5% (3.2 for the Holm contrasts)
def shrunk(n, avg): return n / (n + 150.0) * avg + 150.0 / (n + 150.0) * (-0.10)       # C3-BAR2 shrunk estimate (R)
def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); adj = np.empty(len(p)); run = 0.0
    for r, i in enumerate(o): run = max(run, (len(p) - r) * p[i]); adj[i] = min(1.0, run)
    return adj
