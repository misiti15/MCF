"""I9 / T3 Live: does the slope / trend reading at entry separate winners from losers in OUR trades? PREREG.md "T3. In setups". Source: Live (run kind "paper"), LR8 cost basis
(mcf.costs.with_cost_r); Live Graveyard scored separately, never pooled. Report only: no gate, no filter, no vote. Educational only - not financial advice.
usage: t3_live.py features JOURNALS SCRATCH RESULTS    FIRST step that loads R: joins R after costs onto SCRATCH/t3_entry.parquet (t3_entry.py) -> SCRATCH/t3_trades.pkl.
                                                       Refuses to run unless RESULTS/t3_live_rules.csv and RESULTS/t3_live_rule_changes.csv already exist (both written before R).
       t3_live.py test SCRATCH RESULTS                 scores -> RESULTS/t3_live_{coverage,main,splits,thirds,primary_checks,subgroups,uses_minus_not}.csv
       t3_live.py selftest RESULTS                     made-up trades with a planted slope through the same test() (no journal, no R); RESULTS only for the setup list
env    DRY=1   BLIND plumbing check: `features` shuffles R within day (inside Live and inside Live Graveyard) before anything is stored or printed and writes SCRATCH/t3_trades_DRY.pkl;
               `test` reads that file, prints the banner and writes its tables to SCRATCH/dry_results/ (never into RESULTS). Every number of a DRY run is meaningless.
       MCF_ROOT (default /home/user/MCF)
Readings (side-signed, x = side x reading: higher = the slope / trend already points the trade's way), on the rules' own 5-min scale (t3_entry.py): x1 = slope6_atr, x2 = emaDiff (primary);
described: emaDiff_chg3, sma20_slope_pct, fromOpen_atr, a950_datr. Groups from t3_live_rules.csv: USES / NOT (market-only trend and slope-in-score are NOT); unknown / unclassified left out, counted.
Test (as I1 / I5): R after costs on the reading, both centred within setup (setups with >= 20 usable trades), x scaled to one within-setup sd and clipped at 5: slope in R per 1 sd; standard
error clustered by day ("day t"; the same day-cluster sandwich as I1's and I5's t3_live.py - ielib's helpers are for Brier skill, not for a regression slope), p from t with (days - 1) degrees
of freedom; top minus bottom within-setup third; AUC; setups leaning each way. Primary = 4 Live slopes (x1, x2 times USES / NOT), Holm over 4.
Wording: "passes" only if Holm p < 0.05 on raw trades AND the one-per-bet |t| >= 2; otherwise "does not survive de-duplication". Too few to test = fewer than 2 setups of >= 20 trades,
fewer than 200 trades or fewer than 20 traded sessions (still printed and counted)."""
import os, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
warnings.simplefilter("ignore"); sys.path.insert(0, str(Path(__file__).resolve().parent))
from t3_entry import READ, PRIM, NAME  # noqa: E402
ERA, TO, D1125 = "2026-12-02", "2026-12-24", "2026-11-25"; SRC = ("Live", "Live Graveyard"); DRY = os.environ.get("DRY") == "1"
FEW = dict(setups=2, n=200, days=20)
BANNER = "*** DRY=1: R is shuffled within day. Every slope, t, p, AUC and R figure printed below is MEANINGLESS (plumbing check only). ***"
KEYDATES = ("rule / config changes inside the Live window (quote next to every Live number): 10-13 lots per symbol; 10-23 / 10-29 setup stop; 10-30 cost filter; 11-12 LR8 costs and wider halts; "
            "11-17 half-size lots; 11-20 stop rounding; 11-23 burst brake; 12-02 ARENA (0.125% size, -2R setup stop, 0.15R cost filter, SHOCK-V); 12-03 halt change; lineup changes through December; 12-24 half day")


def features(J, SC, RES):
    assert (RES / "t3_live_rules.csv").exists() and (RES / "t3_live_rule_changes.csv").exists() and (SC / "t3_entry.parquet").exists(), "the USES list, the rule-change list and the blind readings must exist before R is loaded"
    import glob, sqlite3
    sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF"))
    from mcf.config import load_config
    from mcf.costs import with_cost_r
    cfg = load_config(); P = []
    for f in sorted(glob.glob(str(J / "*.db")) + glob.glob(str(J / "graveyard" / "*.db"))):
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True); q = pd.read_sql("select t.* from trades t join runs r on r.id=t.run_id where r.kind='paper' and t.exit_time is not null", c); c.close()
        q = with_cost_r(q, cfg); q["account"] = NAME[Path(f).stem]; P.append(q[["account", "id", "r_multiple"]])
    r = pd.concat(P, ignore_index=True).rename(columns={"r_multiple": "r"}); r["r"] = pd.to_numeric(r.r, errors="coerce"); e = pd.read_parquet(SC / "t3_entry.parquet")
    t = e.merge(r, on=["account", "id"], how="left", validate="1:1"); t["dry"] = DRY
    if DRY:                                                                      # shuffle R within day (and pool) BEFORE anything is stored or printed
        g = np.random.default_rng(20261231); k = (t.account == "Graveyard").astype(str) + "|" + t.date; t["r"] = t.groupby(k).r.transform(lambda v: g.permutation(v.to_numpy()))
    t.to_pickle(SC / ("t3_trades_DRY.pkl" if DRY else "t3_trades.pkl")); print(BANNER if DRY else "", "\ntrades with a blind reading row", len(e), "| R joined", int(t.r.notna().sum()), "| no R", int(t.r.isna().sum()), "| cost basis: LR8 (with_cost_r) | source: Live, run kind paper")
    print("CONFIGS scored by this command: 0")


def prep(t, x, mn=20):
    """side-signed reading, z-scored within setup (clipped at +-5), thirds within setup; setups with >= mn usable trades"""
    u = t[np.isfinite(t[x]) & np.isfinite(t.r)].copy(); u["x"] = u[x] * u.side; g = u.groupby("setup"); u = u[(g.x.transform("size") >= mn) & (g.x.transform("std") > 0)].copy(); g = u.groupby("setup")
    u["z"] = ((u.x - g.x.transform("mean")) / g.x.transform("std")).clip(-5, 5); u["rc"] = u.r - g.r.transform("mean"); pr = g.x.rank(pct=True, method="average"); u["third"] = np.where(pr <= 1 / 3, 0, np.where(pr <= 2 / 3, 1, 2)); return u
def dem(u, v, fe):
    v = pd.Series(np.asarray(v, float), index=u.index)
    if not fe: return (v - v.mean()).to_numpy()
    for _ in range(80 if len(fe) > 1 else 1):
        for f in fe: v = v - v.groupby(u[f].to_numpy()).transform("mean")
    return v.to_numpy()
def cv(inf, *keys):
    k = keys[0] if len(keys) == 1 else pd.MultiIndex.from_arrays(keys); d = pd.Series(inf).groupby(np.asarray(k) if len(keys) == 1 else k).sum(); G = len(d); return float((d ** 2).sum() * G / max(G - 1, 1)), G
def ols(u, fe=("setup",), y="r"):
    """slope of R on z with the given fixed effects; day-clustered se; also clustered by day and ticker (two-way)"""
    z, r = dem(u, u.z, fe), dem(u, u[y], fe); Q = z @ z; b = z @ r / Q; inf = z * (r - b * z) / Q; vd, G = cv(inf, u.date.to_numpy()); vs, _ = cv(inf, u.symbol.to_numpy()); vds, _ = cv(inf, u.date.to_numpy(), u.symbol.to_numpy())
    se = np.sqrt(vd); q = stats.t.ppf(.975, max(G - 1, 1)); dc = pd.Series(z * r / Q).groupby(u.date.to_numpy()).sum()
    return dict(slope=b, se=se, t=b / se, days=G, p=2 * stats.t.sf(abs(b / se), max(G - 1, 1)), lo=b - q * se, hi=b + q * se, t_day_and_ticker=b / np.sqrt(max(vd + vs - vds, 1e-30))), dc, inf
def auc(z, w):
    k = stats.rankdata(z); n1 = w.sum(); n0 = len(w) - n1; return (k[w].sum() - n1 * (n1 + 1) / 2) / (n1 * n0) if n1 and n0 else np.nan
def few(u): return bool(u.setup.nunique() < FEW["setups"] or len(u) < FEW["n"] or u.date.nunique() < FEW["days"])
def row(u, full=True, fe=("setup",), y="r", **k):
    k = dict(**k, n=len(u), days=u.date.nunique(), setups=u.setup.nunique() if "setup" in u else np.nan, too_few_to_test=few(u) if "setup" in u else np.nan)
    if len(u) < 50 or u.date.nunique() < 5: return k
    o, dc, _ = ols(u, fe, y); b = o["slope"]; s = np.sign(b) or 1; top = (dc * s).nlargest(2).index; G = o["days"]
    k.update(avgR=u.r.mean() if "r" in u else np.nan, **{a: o[a] for a in ("slope", "se", "t", "p", "lo", "hi", "t_day_and_ticker")}, slope_best_day=top[0], slope_best_day_share=dc[top[0]] / b, slope_wo_best=ols(u[u.date != top[0]], fe, y)[0]["slope"],
             slope_wo_top2=ols(u[~u.date.isin(top)], fe, y)[0]["slope"] if G > 6 else np.nan, slope_wo_1125=ols(u[u.date != D1125], fe, y)[0]["slope"] if (u.date == D1125).any() else b,
             mde80=(stats.t.ppf(.975, G - 1) + stats.t.ppf(.8, G - 1)) * o["se"], mde80_holm4=(stats.t.ppf(1 - .0125 / 2, G - 1) + stats.t.ppf(.8, G - 1)) * o["se"])
    if not full: return k
    hi, lo = u[u.third == 2], u[u.third == 0]; D = hi.r.mean() - lo.r.mean(); inf = np.where(u.third == 2, (u.r - hi.r.mean()) / len(hi), 0) - np.where(u.third == 0, (u.r - lo.r.mean()) / len(lo), 0); v, _ = cv(inf, u.date.to_numpy()); sd = np.sqrt(v); q = stats.t.ppf(.975, G - 1)
    c = (hi.groupby("date").r.sum() / len(hi)).sub(lo.groupby("date").r.sum() / len(lo), fill_value=0); s = np.sign(D) or 1; bd = (c * s).idxmax()
    z, w, dy = u.z.to_numpy(), (u.r > 0).to_numpy(), u.date.to_numpy(); a = auc(z, w); jk = np.array([auc(z[dy != d], w[dy != d]) for d in np.unique(dy)]); ase = np.sqrt((G - 1) / G * ((jk - jk.mean()) ** 2).sum()); ps = u.groupby("setup").apply(lambda v: (v.z - v.z.mean()) @ v.r)
    k.update(win=w.mean(), R_low=lo.r.mean(), R_mid=u[u.third == 1].r.mean(), R_high=hi.r.mean(), high_minus_low=D, hl_lo=D - q * sd, hl_hi=D + q * sd, hl_t=D / sd, hl_best_day=bd, hl_best_share=(c * s).max() / (c * s).sum() if (c * s).sum() > 0 else np.nan,
             hl_wo_best=hi[hi.date != bd].r.mean() - lo[lo.date != bd].r.mean(), x_low=lo.x.median(), x_high=hi.x.median(), auc=a, auc_lo=a - q * ase, auc_hi=a + q * ase, setups_pos=int((ps > 0).sum()), setups_neg=int((ps < 0).sum()))
    return k
def bets(u):
    """one row per bet = same stock, side and 5-min bar: the mean of its trades' setup-centred R and within-setup z"""
    return u.assign(b5=u.sig.dt.floor("5min")).groupby(["symbol", "side", "date", "b5"], sort=False).agg(z=("z", "mean"), r=("rc", "mean"), trades=("z", "size"), setup=("setup", "first")).reset_index()
def diff(u, v):
    """USES slope minus NOT slope, clustered by day jointly (described; a contrast of two counted slopes, not an extra configuration)"""
    if min(len(u), len(v)) < 50 or min(u.date.nunique(), v.date.nunique()) < 5: return dict(uses_minus_not=np.nan)
    a, _, iu = ols(u); b, _, iv = ols(v); var, G = cv(np.r_[iu, -iv], np.r_[u.date.to_numpy(), v.date.to_numpy()]); se = np.sqrt(var); return dict(uses_minus_not=a["slope"] - b["slope"], se=se, t=(a["slope"] - b["slope"]) / se, days=G)
def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); h = np.empty(len(p)); h[o] = np.minimum(1, np.maximum.accumulate(p[o] * (len(p) - np.arange(len(p))))); return h


def test(t, R, OUT):
    t = t.merge(R[["setup", "group", "kind", "direction", "flags"]].rename(columns={"group": "grp", "flags": "flag"}), on="setup", how="left"); t["cls"] = t.grp.fillna("UNCLASSIFIED"); t["group"] = t.cls.where(t.cls.isin(["USES", "NOT"]), "left out")
    t["pool"] = np.where(t.account == "Graveyard", SRC[1], SRC[0]); t["era"] = np.where(t.date < ERA, "before 12-02", "from 12-02"); t["sig"] = pd.to_datetime(t.sig, utc=True); t["bar"] = t.date + "_" + t.side.astype(str) + "_" + t.sig.dt.floor("5min").dt.strftime("%H%M")
    lab = lambda s: ("DRY RUN (R shuffled within day: meaningless) - " if DRY else "") + s
    # coverage (counts only)
    o = []
    for p, g in t.groupby("pool"):
        k = g.groupby(["symbol", "side", "date", "bar"]); d = dict(pool=lab(p), trades=len(g), sessions=g.date.nunique(), first=g.date.min(), last=g.date.max(), setups=g.setup.nunique(), symbol_days=g.groupby(["symbol", "date"]).ngroups, bets=k.ngroups, share_trades_sharing_a_bet=float((k.id.transform("size") > 1).mean()),
                 no_R=int(g.r.isna().sum()), trades_from_12_02=int((g.date >= ERA).sum()), trades_after_12_24=int((g.date > TO).sum()), **{f"trades_{c}": int((g.cls == c).sum()) for c in ("USES", "NOT", "unknown", "UNCLASSIFIED")},
                 uses_with_trades=int(((g.cls == "USES") & (g.direction == "with")).sum()), uses_against_trades=int(((g.cls == "USES") & (g.direction == "against")).sum()), uses_band_trades=int(((g.cls == "USES") & (g.direction == "band")).sum()),
                 not_market_trend_trades=int(((g.cls == "NOT") & g.flag.fillna("").str.contains("market_trend")).sum()), not_slope_in_score_trades=int(((g.cls == "NOT") & g.flag.fillna("").str.contains("slope_in_score")).sum()), unclassified_setups=g[g.cls == "UNCLASSIFIED"].setup.nunique())
        for x in READ:
            d[f"no_{x}"] = int(g[x].isna().sum())
            for gg in ("USES", "NOT"): u = prep(g[g.group == gg], x); d[f"{gg}_{x}_setups20/trades/days"] = f"{u.setup.nunique()}/{len(u)}/{u.date.nunique()}"
        o.append(d)
    C = pd.DataFrame(o).set_index("pool").T; C.to_csv(OUT / "t3_live_coverage.csv"); pd.set_option("display.width", 260); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500); print(C.to_string())
    M, S, TH, PC, SG, DF = [], [], [], [], [], []
    for p in SRC:
        for x in READ:
            U = {}
            for g in ("USES", "NOT"):
                T = t[(t.pool == p) & (t.group == g)]; u = prep(T, x); U[g] = u; k = dict(source=lab(p), reading=x, group=g, primary=bool(x in PRIM and p == "Live")); M.append(row(u, **k, config="planned"))
                for nm, v in [(f"era: {a}", w) for a, w in u.groupby("era")] + [("to 12-24 only", u[u.date <= TO])] + [(f"side: {'long' if a == 1 else 'short'}", w) for a, w in u.groupby("side")]: S.append(row(v, full=False, **k, split=nm))
                for q, v in u.groupby("third"): TH.append(dict(**k, third=["low", "mid", "high"][q], n=len(v), days=v.date.nunique(), x_median=v.x.median(), avgR=v.r.mean(), win=(v.r > 0).mean()))
                if k["primary"]:
                    b = bets(u); PC.append(row(b, full=False, fe=(), **k, check="one trade per bet (stock, side, 5-min bar)", trades=len(u), share_bets_with_2plus_trades=float((b.trades > 1).mean()) if len(b) else np.nan))
                    PC.append(row(u, full=False, fe=("setup", "bar"), **k, check="same 5-min bar and side (setup + bar fixed effects)", share_in_shared_bars=float((u.groupby("bar").setup.transform("size") > 1).mean()) if len(u) else np.nan))
            DF.append(dict(source=lab(p), reading=x, **diff(U["USES"], U["NOT"])))
        if p == "Live":
            L = t[(t.pool == p) & (t.cls == "USES")]
            for nm in ("with", "against"):
                for x in PRIM: SG.append(row(prep(L[L.direction == nm], x), source=lab(p), reading=x, subgroup=f"USES, direction {nm}", config="planned, described"))
    M = pd.DataFrame(M); i = M.index[M.primary]; assert len(i) == 4; M.loc[i, "p_holm4"] = holm(M.loc[i, "p"].fillna(1).to_numpy()) if "p" in M else np.nan; PC = pd.DataFrame(PC); b1 = PC[PC.check.str.startswith("one trade")].set_index(["reading", "group"]).get("t")
    def word(r):
        if not r.primary: return ""
        if r.too_few_to_test: return "too few to test"
        tb = b1.get((r.reading, r.group), np.nan) if b1 is not None else np.nan
        return "passes" if r.p_holm4 < .05 and abs(tb) >= 2 else "does not survive de-duplication" if r.p_holm4 < .05 else "no separation shown"
    M["wording"] = M.apply(word, axis=1); SG, S, DF = pd.DataFrame(SG), pd.DataFrame(S), pd.DataFrame(DF)
    for nm, z in (("main", M), ("splits", S), ("thirds", pd.DataFrame(TH)), ("primary_checks", PC), ("subgroups", SG), ("uses_minus_not", DF)): z.to_csv(OUT / f"t3_live_{nm}.csv", index=False)
    c = [x for x in ["source", "reading", "group", "n", "days", "setups", "too_few_to_test", "avgR", "slope", "lo", "hi", "t", "p", "p_holm4", "t_day_and_ticker", "slope_best_day", "slope_best_day_share", "slope_wo_best", "slope_wo_top2", "slope_wo_1125", "mde80", "wording"] if x in M]; print(M[c].round(4).to_string())
    c = [x for x in ["source", "reading", "group", "R_low", "R_mid", "R_high", "high_minus_low", "hl_lo", "hl_hi", "hl_t", "hl_best_share", "hl_wo_best", "auc", "auc_lo", "auc_hi", "setups_pos", "setups_neg", "x_low", "x_high"] if x in M]; print(M[c].round(3).to_string())
    for z in (PC, SG, DF, S):
        c = [x for x in ["source", "reading", "group", "subgroup", "check", "split", "n", "days", "setups", "too_few_to_test", "slope", "lo", "hi", "t", "t_day_and_ticker", "slope_best_day_share", "slope_wo_best", "slope_wo_top2", "slope_wo_1125", "uses_minus_not", "se"] if x in z]; print(z[c].round(4).to_string())
    print(KEYDATES); print("Classed by TODAY's rule, not the rule on the trade date. A setup that selects on slope has a narrow range of x, so a flat slope there does not judge its rule.")
    print("CONFIGS scored by this command:", len(M) + len(PC) + len(SG), "= main", len(M), "(6 readings x USES / NOT x Live, Live Graveyard) + primary checks", len(PC), "(4 one-per-bet + 4 same-bar same-side) + subgroups", len(SG),
          "(x1, x2 on USES-with, USES-against) | not counted: splits of the same samples", len(S), "and USES-minus-NOT contrasts", len(DF), "| T3 Live planned 36, + 2-year screen 12 = 48")
    if DRY: print(BANNER)
    return M, PC, SG


def selftest(RES):
    import tempfile
    rng = np.random.default_rng(0); R = pd.read_csv(RES / "t3_live_rules.csv"); R = R[R.group.isin(["USES", "NOT"])]; days = [str(x.date()) for x in pd.bdate_range("2026-10-06", "2026-12-29")]; n = 24000; setups = R.setup.to_numpy()
    w = np.where(R.group == "USES", 2.0, 1.0); t = pd.DataFrame(dict(setup=rng.choice(setups, n, p=w / w.sum()), date=rng.choice(days, n), symbol=rng.choice([f"S{i}" for i in range(300)], n), side=rng.choice([1, -1], n)))
    t["account"] = np.where(rng.random(n) < .3, "Graveyard", "Testing A"); t["sig"] = pd.to_datetime(t.date + " 14:00", utc=True) + pd.to_timedelta(rng.integers(0, 60, n) * 300 + rng.integers(20, 200, n), unit="s")
    dup = t.sample(4000, random_state=1).assign(account="Testing B"); t = pd.concat([t, dup], ignore_index=True); n = len(t); t["id"] = np.arange(n); dayfx = pd.Series(rng.normal(0, .3, len(days)), index=days); sc = 1 + (t.setup.str.len() % 3)
    for x in READ: t[x] = rng.normal(0, sc, n) * t.side
    t.loc[rng.random(n) < .05, READ[0]] = np.nan; e = rng.standard_t(4, n) * .8
    t["r"] = .10 * (t[READ[0]].fillna(0) * t.side) / sc + t.date.map(dayfx).to_numpy() * t.side + e                        # planted: +0.10R per within-setup sd of x1; x2 is flat
    with tempfile.TemporaryDirectory() as d:
        M, PC, SG = test(t, R, Path(d)); m = M.set_index(["source", "reading", "group"]); L = [s for s in M.source.unique() if s.endswith("Live")][0]
        a = m.loc[(L, READ[0], "NOT")]; b = m.loc[(L, READ[1], "NOT")]
        assert abs(a.slope - .10) < .02 and a.t > 5 and a.wording == "passes" and abs(b.slope) < .03 and b.wording != "passes", (a.slope, a.t, a.wording, b.slope, b.wording)
        assert int(M.primary.sum()) == 4 and len(M) == 24 and len(PC) == 8 and len(SG) == 4 and M.p_holm4.notna().sum() == 4 and (M[M.primary].p_holm4 >= M[M.primary].p - 1e-12).all()
        k = PC[(PC.reading == READ[0]) & (PC.group == "NOT")].set_index("check"); assert (abs(k.slope - .10) < .03).all(), k.slope
        u = prep(t[(t.account != "Graveyard") & (t.setup.map(R.set_index("setup")["group"]) == "NOT")], READ[0]); o, dc, _ = ols(u); z = u.z - u.groupby("setup").z.transform("mean"); y = u.r - u.groupby("setup").r.transform("mean")
        assert abs(o["slope"] - (z @ y) / (z @ z)) < 1e-12 and abs(dc.sum() - o["slope"]) < 1e-12 and abs(o["slope"] - np.linalg.lstsq(np.c_[u.z, pd.get_dummies(u.setup).to_numpy(float)], u.r, rcond=None)[0][0]) < 1e-8
    print("t3_live selftest ok (MADE-UP trades, no journal, no R): planted slope 0.10 recovered (main, one-per-bet, same-bar), flat reading stays flat, Holm over 4, setup fixed effects = dummy regression; 24 + 8 + 4 = 36 configurations")


if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else ""
    if m == "selftest": selftest(Path(sys.argv[2]))
    elif m == "features": features(*map(Path, sys.argv[2:5]))
    elif m == "test":
        SC, RES = map(Path, sys.argv[2:4]); t = pd.read_pickle(SC / ("t3_trades_DRY.pkl" if DRY else "t3_trades.pkl")); assert bool(t.dry.iloc[0]) == DRY, "a DRY trade file can never be scored as real, and the reverse"
        OUT = SC / "dry_results" if DRY else RES; OUT.mkdir(parents=True, exist_ok=True); print(BANNER if DRY else "source: Live (run kind paper), LR8 costs; Live Graveyard separate"); test(t.drop(columns="dry"), pd.read_csv(RES / "t3_live_rules.csv"), OUT)
    else: sys.exit(__doc__)
