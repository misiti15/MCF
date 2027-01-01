"""I14 / T3 Live: does the BOLLINGER / Z-SCORE reading at entry (side-signed: higher = the stock was stretched in the trade's own direction) separate winners from losers in OUR trades?
PREREG.md "T3. In setups" + "Critic review" point 7. Source: Live (run kind "paper"), LR8 cost basis (mcf.costs.with_cost_r); Live Graveyard scored separately, never pooled.
Report only: NO gate, switch or filter (owner stop list, rule 26). Adapted from I12's ../../ind-micro/code/t3_live.py (itself I11's / I5's / I1's); the statistics functions are the same.
usage: t3_live.py features JOURNALS SCRATCH RESULTS    FIRST step that loads R: joins R after costs onto SCRATCH/t3_entry.parquet (t3_entry.py, blind) -> SCRATCH/t3_trades.pkl.
                                                       Refuses unless RESULTS/t3_live_rules.csv exists (written and committed before R).
       t3_live.py test SCRATCH RESULTS                 scores -> RESULTS/t3_live_{coverage,main,splits,thirds,primary_checks,subgroups,uses_minus_not,groups,per_setup}.csv
       t3_live.py selftest RESULTS                     made-up trades with a planted slope through the same test() (no journal, no R)
Readings (t3_entry.py, bblib's formulas on 3-min bars stepped back from the last complete minute before the signal): primary x1 = side x bb_z20, x2 = side x bb_z12_5m (the code's z12);
described: bb_width20 and bb_squeeze (UNSIGNED: x = the reading), side x kc_z20, side x bb_z20d.
Test: R after costs on x, both centred within setup (setups with >= 20 usable trades), x scaled to one within-setup sd and clipped at 5: slope in R per sd, standard error clustered by day,
p from t with (days - 1) df. Primary = 4 Live slopes (x1, x2 times USES / NOT), Holm over 4. PREREG: if USES has fewer than 500 Live trades or 15 sessions (counted on the group's closed
Live trades, known before R), its rows are shown as "too thin" and the Live family is the 2 NOT tests (Holm over 2).
Checks of the primary slopes (planned, counted, 8): one trade per bet (same stock, side, 5-min bar); I1's control = against same-side trades at the same 5-min bar (setup + date x bar x side
fixed effects: what is left is the choice of stock, not the day or the time).
Wording (as I12): "passes" only if Holm p < 0.05 on raw trades AND the one-per-bet t is at least 2 with the same sign.
[added] before any R was loaded (counted, 8 rows, described only): the two primary readings inside USES' two kinds (Z12, BB_PCTB12: the same information, two ways to write the condition),
inside the USES setups that FADE the band (long on a low z / short on a high z: `bb_vs_trade` = against; their x is negative by construction, so the slope asks whether a DEEPER stretch
against the trade did better or worse) and inside NOT's VWAP_BAND kind (RW6G1: a VWAP +- 2 sd guard, I1's reading).
Educational only - not financial advice."""
import sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
warnings.simplefilter("ignore"); sys.path.insert(0, str(Path(__file__).resolve().parent))
READ = ["bb_z20", "bb_z12_5m", "bb_width20", "bb_squeeze", "kc_z20", "bb_z20d"]; PRIM = READ[:2]; SIGNED = {"bb_z20", "bb_z12_5m", "kc_z20", "bb_z20d"}; THIN = dict(n=500, days=15)
ERA, TO, D1125 = "2026-12-02", "2026-12-24", "2026-11-25"; SRC = ("Live", "Live Graveyard")
FEW = dict(setups=2, n=200, days=20)        # "too few to test" (PREREG, decided on counts): fewer than 2 setups of >= 20 trades, fewer than 200 trades, or fewer than 20 traded sessions


def features(J, SC, RES):
    assert (RES / "t3_live_rules.csv").exists() and (SC / "t3_entry.parquet").exists(), "the rule file and the blind readings must exist before R is loaded"
    import glob, sqlite3, os
    sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF"))
    from mcf.config import load_config
    from mcf.costs import with_cost_r
    from t3_entry import NAME
    cfg = load_config(); P = []
    for f in sorted(glob.glob(str(J / "*.db")) + glob.glob(str(J / "graveyard" / "*.db"))):
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True); q = pd.read_sql("select t.* from trades t join runs r on r.id=t.run_id where r.kind='paper' and t.exit_time is not null", c); c.close()
        q = with_cost_r(q, cfg); q["account"] = NAME[Path(f).stem]; P.append(q[["account", "id", "r_multiple", "entry_time"]])
    r = pd.concat(P, ignore_index=True).rename(columns={"r_multiple": "r"}); r["r"] = pd.to_numeric(r.r, errors="coerce"); e = pd.read_parquet(SC / "t3_entry.parquet")
    t = e.merge(r, on=["account", "id"], how="left", validate="1:1"); t.to_pickle(SC / "t3_trades.pkl"); print("trades with a blind reading row", len(e), "| R joined", int(t.r.notna().sum()), "| no R", int(t.r.isna().sum()), "| cost basis: LR8 (with_cost_r)")


def prep(t, x, mn=20):
    """side-signed reading (unsigned for bb_width20 / bb_squeeze), z-scored within setup (clipped at +-5), thirds within setup; setups with >= mn usable trades and some spread in x"""
    u = t[np.isfinite(t[x]) & np.isfinite(t.r)].copy(); u["x"] = u[x] * u["side"] if x in SIGNED else u[x]; g = u.groupby("setup"); u = u[(g.x.transform("size") >= mn) & (g.x.transform("std") > 0)].copy(); g = u.groupby("setup")
    u["z"] = ((u.x - g.x.transform("mean")) / g.x.transform("std")).clip(-5, 5); u["rc"] = u.r - g.r.transform("mean"); pr = g.x.rank(pct=True, method="average"); u["third"] = np.where(pr <= 1 / 3, 0, np.where(pr <= 2 / 3, 1, 2))
    u["bar"] = u.date + "|" + u.sig.dt.floor("5min").dt.strftime("%H%M") + "|" + u.side.astype(str); return u
def dem(u, v, fe):
    v = pd.Series(np.asarray(v, float), index=u.index)
    if not fe: return (v - v.mean()).to_numpy()
    for _ in range(80 if len(fe) > 1 else 1):
        for f in fe: v = v - v.groupby(u[f].to_numpy()).transform("mean")
    return v.to_numpy()
def cv(inf, *keys):
    k = keys[0] if len(keys) == 1 else pd.MultiIndex.from_arrays(keys); d = pd.Series(inf).groupby(np.asarray(k) if len(keys) == 1 else k).sum(); G = len(d); return float((d ** 2).sum() * G / max(G - 1, 1)), G
def ols(u, fe=("setup",), y="r"):
    """slope of R on z with the given fixed effects; day-clustered se; also clustered by day and ticker (two-way) when a symbol column exists"""
    z, r = dem(u, u.z, fe), dem(u, u[y], fe); Q = z @ z; b = z @ r / Q; inf = z * (r - b * z) / Q; vd, G = cv(inf, u.date.to_numpy()); t2 = np.nan
    if "symbol" in u: vs, _ = cv(inf, u.symbol.to_numpy()); vds, _ = cv(inf, u.date.to_numpy(), u.symbol.to_numpy()); t2 = b / np.sqrt(max(vd + vs - vds, 1e-30))
    se = np.sqrt(vd); q = stats.t.ppf(.975, max(G - 1, 1)); dc = pd.Series(z * r / Q).groupby(u.date.to_numpy()).sum()
    return dict(slope=b, se=se, t=b / se, days=G, p=2 * stats.t.sf(abs(b / se), max(G - 1, 1)), lo=b - q * se, hi=b + q * se, t_day_and_ticker=t2), dc, inf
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
    """USES slope minus NOT slope, day-clustered jointly"""
    ou, _, iu = ols(u); ov, _, iv = ols(v); var, G = cv(np.r_[iu, -iv], np.r_[u.date.to_numpy(), v.date.to_numpy()]); se = np.sqrt(var); d = ou["slope"] - ov["slope"]; return d, se, d / se, G
def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); h = np.empty(len(p)); h[o] = np.minimum(1, np.maximum.accumulate(p[o] * (len(p) - np.arange(len(p))))); return h
def meanR(g, **k):
    """a group's mean R with the owner's robustness columns (mcf/analytics/robust.py: day t, avg R w/o top 2 days) + best day's share and avg R without it"""
    import os; sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF"))
    from mcf.analytics import robust as RB
    g = g[np.isfinite(g.r)]; d = g.groupby("date").r.agg(["size", "sum"]); days = {a: [int(b), float(c)] for a, b, c in zip(d.index, d["size"], d["sum"])}; tot = d["sum"].sum(); bd = d["sum"].idxmax() if len(d) else None
    return dict(**k, trades=len(g), sessions=len(d), setups=g.setup.nunique(), avgR=g.r.mean() if len(g) else np.nan, totalR=tot, win=(g.r > 0).mean() if len(g) else np.nan, day_t=RB.day_t_daily(days) if len(d) > 1 else np.nan, best_day=bd,
                best_day_share_of_totalR=d["sum"].max() / tot if len(d) and tot > 0 else np.nan, avgR_wo_best_day=RB.wo_top_days(days, 1) if len(d) > 1 else np.nan, avgR_wo_top2_days=RB.wo_top_days(days, 2) if len(d) > 2 else np.nan)


SUB = [("USES: Z12 condition only", lambda t: (t.group == "USES") & (t.subgroup == "Z12"), "[added]"), ("USES: BB_PCTB12 condition only", lambda t: (t.group == "USES") & (t.subgroup == "BB_PCTB12"), "[added]"),
       ("USES: setups that fade the band (against)", lambda t: (t.group == "USES") & (t.bb_vs_trade == "against"), "[added]"), ("NOT: VWAP_BAND only (RW6G1)", lambda t: t.subgroup == "VWAP_BAND", "[added]")]
def test(t, R, RES):
    t = t.merge(R[["setup", "group", "subgroup", "bb_vs_trade"]], on="setup", how="left"); t["group"] = t.group.fillna("unclassified"); t["subgroup"] = t.subgroup.fillna(""); t["bb_vs_trade"] = t.bb_vs_trade.fillna("")
    t["pool"] = np.where(t.account == "Graveyard", SRC[1], SRC[0]); t["era"] = np.where(t.date < ERA, "before 12-02", "from 12-02"); t["sig"] = pd.to_datetime(t.sig, utc=True)
    o, GR, PS = [], [], []
    for p, g in t.groupby("pool"):
        k = g.groupby(["symbol", "side", "date", g.sig.dt.floor("5min")]); d = dict(pool=p, trades=len(g), sessions=g.date.nunique(), first=g.date.min(), last=g.date.max(), setups=g.setup.nunique(), symbol_days=g.groupby(["symbol", "date"]).ngroups, bets=k.ngroups,
                 share_trades_sharing_a_bet=float((k.r.transform("size") > 1).mean()), date_5min_side_cells=g.groupby(["date", g.sig.dt.floor("5min"), "side"]).ngroups, no_R=int(g.r.isna().sum()), signal_before_0933=int((g.M < 2).sum()),
                 long_trades=int((g.side == 1).sum()), short_trades=int((g.side == -1).sum()), trades_from_12_02=int((g.date >= ERA).sum()), trades_after_12_24=int((g.date > TO).sum()),
                 **{f"trades_{a}": int((g.group == a).sum()) for a in ("USES", "NOT", "unknown", "unclassified")}, **{f"trades_{a}": int((g.subgroup == a).sum()) for a in ("Z12", "BB_PCTB12", "VWAP_BAND", "NONE")}, trades_USES_against=int(((g.group == "USES") & (g.bb_vs_trade == "against")).sum()), trades_USES_with=int(((g.group == "USES") & (g.bb_vs_trade == "with")).sum()),
                 sessions_USES=int(g[g.group == "USES"].date.nunique()), setups_USES=int(g[g.group == "USES"].setup.nunique()))
        for x in READ:
            d[f"no_{x}"] = int(g[x].isna().sum())
            for a in ("USES", "NOT"): u = prep(g[g.group == a], x); d[f"{a}_{x}_setups20/trades/days"] = f"{u.setup.nunique()}/{len(u)}/{u.date.nunique()}"
        o.append(d)
        for a in ("USES", "NOT"):
            for e, h in [("all", g[g.group == a])] + [(e, h) for e, h in g[g.group == a].groupby("era")] + [("long", g[(g.group == a) & (g.side == 1)]), ("short", g[(g.group == a) & (g.side == -1)])]: GR.append(meanR(h, source=p, group=a, cut=e))
        for (a, b), h in g[g.group == "USES"].groupby(["group", "subgroup"]): GR.append(meanR(h, source=p, group=a, cut=f"kind: {b}"))
        for s, h in g[g.group == "USES"].groupby("setup"): PS.append(meanR(h, source=p, setup=s, subgroup=h.subgroup.iloc[0], bb_vs_trade=h.bb_vs_trade.iloc[0], side="long" if h.side.iloc[0] == 1 else "short", **{f"median_{x}_side_signed": float((h[x] * h.side).median()) for x in PRIM}, **{f"sd_{x}_side_signed": float((h[x] * h.side).std()) for x in PRIM}))
    C = pd.DataFrame(o).set_index("pool").T; C.to_csv(RES / "t3_live_coverage.csv"); pd.set_option("display.width", 260); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 500); print(C.to_string())
    GR = pd.DataFrame(GR); GR.to_csv(RES / "t3_live_groups.csv", index=False); print(GR.round(4).to_string()); PS = pd.DataFrame(PS); PS.to_csv(RES / "t3_live_per_setup.csv", index=False)
    M, S, TH, PC, SG, DF = [], [], [], [], [], []
    for p in SRC:
        for x in READ:
            U = {}
            for g in ("USES", "NOT"):
                T = t[(t.pool == p) & (t.group == g)]; u = prep(T, x); U[g] = u; k = dict(source=p, reading=x, group=g, primary=bool(x in PRIM and p == "Live")); M.append(row(u, **k, config="planned"))
                for nm, v in [(f"era: {a}", w) for a, w in u.groupby("era")] + [("to 12-24 only", u[u.date <= TO])] + [(f"side: {'long' if a == 1 else 'short'}", w) for a, w in u.groupby("side")]: S.append(row(v, full=False, **k, split=nm))
                for q, v in u.groupby("third"): TH.append(dict(**k, third=["low", "mid", "high"][q], n=len(v), days=v.date.nunique(), x_median=v.x.median(), avgR=v.r.mean(), win=(v.r > 0).mean()))
                if k["primary"]:
                    b = bets(u); PC.append(row(b, full=False, fe=(), **k, check="one trade per bet (stock, side, 5-min bar)", config="planned", trades=len(u), share_bets_with_2plus_trades=float((b.trades > 1).mean())))
                    PC.append(row(u, full=False, fe=("setup", "bar"), **k, check="same 5-min bar and side (setup + date x bar x side fixed effects)", config="planned", share_in_shared_bars=float((u.groupby("bar").setup.transform("size") > 1).mean())))
            if len(U["USES"]) >= 50 and len(U["NOT"]) >= 50: a, se, tt, G = diff(U["USES"], U["NOT"]); DF.append(dict(source=p, reading=x, uses_minus_not=a, se=se, t=tt, days=G))
        if p == "Live":
            for x in PRIM:
                for nm, f, cfg in SUB: SG.append(row(prep(t[(t.pool == p) & f(t)], x), source=p, reading=x, subgroup=nm, config=cfg))
    L = t[(t.pool == "Live") & (t.group == "USES")]; thin = bool(len(L) < THIN["n"] or L.date.nunique() < THIN["days"]); print(f"USES, Live: {len(L)} closed trades, {L.date.nunique()} sessions -> {'TOO THIN: the Live family is the 2 NOT tests' if thin else 'not thin: Holm over 4'}")
    M = pd.DataFrame(M); assert int(M.primary.sum()) == 4; M["too_thin"] = M.primary & (M.group == "USES") & thin; i = M.index[M.primary & ~M.too_thin]; M["holm_family"] = np.where(M.index.isin(i), len(i), 0)
    M.loc[i, "p_holm4"] = holm(M.loc[i, "p"].fillna(1).to_numpy()) if "p" in M else np.nan; PC = pd.DataFrame(PC); b1 = PC[PC.check.str.startswith("one trade per bet")].set_index(["reading", "group"]).get("t")
    def word(r):
        if not r.primary: return ""
        if r.too_thin: return "too thin (PREREG: USES under 500 trades or 15 sessions)"
        if r.too_few_to_test: return "too few to test"
        tb = b1.get((r.reading, r.group), np.nan) if b1 is not None else np.nan
        return "passes" if r.p_holm4 < .05 and abs(tb) >= 2 and np.sign(tb) == np.sign(r.slope) else "does not survive one-per-bet" if r.p_holm4 < .05 else "no separation shown"
    M["wording"] = M.apply(word, axis=1)
    for nm, z in (("main", M), ("splits", pd.DataFrame(S)), ("thirds", pd.DataFrame(TH)), ("primary_checks", PC), ("subgroups", pd.DataFrame(SG)), ("uses_minus_not", pd.DataFrame(DF))): z.to_csv(RES / f"t3_live_{nm}.csv", index=False)
    c = [x for x in ["source", "reading", "group", "n", "days", "setups", "too_few_to_test", "avgR", "slope", "lo", "hi", "t", "p", "p_holm4", "t_day_and_ticker", "slope_best_day", "slope_best_day_share", "slope_wo_best", "slope_wo_top2", "slope_wo_1125", "mde80", "wording"] if x in M]; print(M[c].round(4).to_string())
    c = [x for x in ["source", "reading", "group", "R_low", "R_mid", "R_high", "high_minus_low", "hl_lo", "hl_hi", "hl_t", "hl_best_share", "hl_wo_best", "auc", "auc_lo", "auc_hi", "setups_pos", "setups_neg", "x_low", "x_high"] if x in M]; print(M[c].round(3).to_string())
    for z in (PC, pd.DataFrame(SG), pd.DataFrame(DF), pd.DataFrame(S)):
        c = [x for x in ["source", "reading", "group", "subgroup", "check", "split", "config", "n", "days", "setups", "too_few_to_test", "slope", "lo", "hi", "t", "p", "t_day_and_ticker", "slope_best_day_share", "slope_wo_best", "slope_wo_top2", "slope_wo_1125", "uses_minus_not", "se"] if x in z]; print(z[c].round(4).to_string())
    print(PS.round(3).to_string())
    print("CONFIGS: main", len(M), "(6 readings x 2 groups x Live, Graveyard) | primary checks", len(PC), "(4 x 2 planned) | subgroup rows", len(SG), "([added]) | not counted: splits", len(S), ", USES minus NOT", len(DF))
    return M, PC, pd.DataFrame(SG)


def selftest(RES):
    import tempfile
    rng = np.random.default_rng(0); R = pd.read_csv(RES / "t3_live_rules.csv"); R = R[R.group != "unknown"]; days = [str(x.date()) for x in pd.bdate_range("2026-10-06", "2026-12-31")]; n = 40000
    su = rng.choice(R.setup.to_numpy(), n, p=np.where(R.group == "USES", 8.0, 1.0) / np.where(R.group == "USES", 8.0, 1.0).sum()); t = pd.DataFrame(dict(setup=su, date=rng.choice(days, n), symbol=rng.choice([f"S{i}" for i in range(300)], n))); t["side"] = np.where(t.setup.str.len() % 2 == 0, 1, -1)
    t["account"] = np.where(rng.random(n) < .3, "Graveyard", "Testing A"); t["id"] = np.arange(n); b5 = rng.integers(4, 66, n); t["M"] = b5 * 5; t["sig"] = pd.to_datetime(t.date + " 14:30", utc=True) + pd.to_timedelta(b5 * 300 + 3, unit="s")
    for x in READ: t[x] = rng.normal(0, 1.3, n) if x in SIGNED else rng.lognormal(0, .4, n)
    sd = (t.bb_z20 * t.side).groupby(t.setup).transform("std"); t["r"] = .10 * (t.bb_z20 * t.side) / sd + rng.standard_t(4, n) * .8
    with tempfile.TemporaryDirectory() as d:
        M, PC, SG = test(t, R, Path(d)); m = M.set_index(["source", "reading", "group"]); a = m.loc[("Live", "bb_z20", "NOT")]; b = m.loc[("Live", "bb_z12_5m", "NOT")]; c = m.loc[("Live", "bb_z20", "USES")]
        assert abs(a.slope - .10) < .03 and a.t > 4 and a.wording == "passes" and abs(c.slope - .10) < .04 and abs(b.slope) < .04 and b.wording != "passes", (a.slope, a.t, a.wording, c.slope, b.slope, b.wording)
        assert int(M.primary.sum()) == 4 and len(M) == 24 and len(PC) == 8 and len(SG) == 8 and M.p_holm4.notna().sum() == 4
        q = PC.set_index(["reading", "group", "check"]).slope; assert all(abs(q[("bb_z20", "NOT", k)] - .10) < .04 for k in q.index.get_level_values(2).unique())
        u = prep(t[(t.account != "Graveyard") & t.setup.isin(R[R.group == "NOT"].setup)], "bb_z20"); o, dc, _ = ols(u); assert abs(dc.sum() - o["slope"]) < 1e-12 and abs(o["slope"] - np.linalg.lstsq(np.c_[u.z, pd.get_dummies(u.setup).to_numpy(float)], u.r, rcond=None)[0][0]) < 1e-8
        w = prep(t[t.account != "Graveyard"], "bb_width20"); assert (w.x > 0).all()                       # the unsigned readings are not multiplied by the side
        t2 = t[~((t.account != "Graveyard") & t.setup.isin(R[R.group == "USES"].setup)) | (rng.random(n) < .02)]; M2, _, _ = test(t2, R, Path(d)); assert M2.too_thin.sum() == 2 and M2.p_holm4.notna().sum() == 2 and (M2.holm_family.max() == 2)
    print("t3_live selftest ok: planted slope 0.10 recovered (main, one-per-bet, same-bar control) and passes; flat reading stays flat; Holm over 4; thin USES -> Holm over the 2 NOT tests; setup fixed effects = dummy regression; 24 main, 8 checks, 8 subgroup rows")


if __name__ == "__main__":
    m = sys.argv[1]
    if m == "selftest": selftest(Path(sys.argv[2]))
    elif m == "features": features(*map(Path, sys.argv[2:5]))
    else: SC, RES = map(Path, sys.argv[2:4]); test(pd.read_pickle(SC / "t3_trades.pkl"), pd.read_csv(RES / "t3_live_rules.csv"), RES)
