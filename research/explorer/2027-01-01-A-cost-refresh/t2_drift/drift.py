"""A22 cost refresh - track T2 "where did it move" (information, secondary in PREREG).
Reads the builder's scored.parquet (Live, paper, run 1; costs in) and explains the FIT -> TEST change of realised cost:
(a) entry part / exit part by exit kind, in R, bps of price and cents per share; (b) mix shift vs within-cell drift
(price x kind x width re-weighting both ways); (c) ARENA (1R halved 12-02): risk $ per trade by account, same account x
setup both sides, fees per share; (d) cuts by week / account / time / width / spread / side / holiday weeks; (e) stop-width
distribution and the a/width term.  Ranges: session-clustered bootstrap, 2,000 draws, 5 / 95 percentile; TEST dates seed
20270101 (A3), FIT dates seed 20270102 (FIT and TEST are different sessions, so they are resampled independently).
Research only: reads one parquet, writes csv / json / png into this folder. Usage: python drift.py [PACK_DIR]
Educational only - not financial advice."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
PACK = sys.argv[1] if len(sys.argv) > 1 else \
    "/tmp/claude-0/-home-user-MCF/2d099b3b-c492-519d-ae2f-4a83d6a91648/scratchpad/pack"
B = json.load(open(HERE + "/../build/winsor_bounds.json")); LO, HI = B["lo"], B["hi"]
NB = 2000
ACC = {"primary": "Testing H", "testing": "Testing G", "testing2": "Testing A", "explore1": "Testing B",
       "livelab": "Testing C", "testingd": "Testing D", "testinge": "Testing E", "testingf": "Testing F",
       "gen": "Setup Generator", "graveyard": "Graveyard"}
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 50)
CONFIGS = []   # every cut / contrast computed, counted


def load():
    d = pd.read_parquet(PACK + "/scored.parquet")
    sh = d.shares.abs(); p = d.ref_price
    d["y"] = d.real_R.clip(LO, HI)                       # A1 frozen bounds
    d["E"] = d.liveL_R - d.y
    d["ent_slip_ps"] = d.side * (d.entry - p)
    d["ent_fee_ps"] = d.lr8_entry_usd / sh
    d["ext_fee_ps"] = (d.lr8_usd - d.lr8_entry_usd) / sh
    d["ext_slip_ps"] = d.ext_ps - d.ext_fee_ps
    d["bor_ps"] = np.where(d.side < 0, 1.2e-4 * p, 0.0)
    for c in ["ent_slip", "ent_fee", "ext_slip", "ext_fee", "bor", "ent", "ext", "real"]:
        d[c + "_R0"] = d[c + "_ps"] / d.risk_ps          # raw R
        d[c + "_bp"] = d[c + "_ps"] / p * 1e4
        d[c + "_c"] = d[c + "_ps"] * 100                 # cents per share
    d["risk_usd"] = sh * d.risk_ps
    d["inv_w"] = 1.0 / d.w_bps
    d["acct"] = d.account.map(ACC)
    d["holdtr"] = d.strategy.str.contains("holdtr")
    d["sideL"] = np.where(d.side > 0, "long", "short")
    dt = pd.to_datetime(d.date)
    d["week"] = (dt - pd.to_timedelta(dt.dt.weekday, unit="D")).dt.strftime("%m-%d")
    et = pd.to_datetime(d.entry_time, format="ISO8601"); xt = pd.to_datetime(d.exit_time, format="ISO8601")
    d["hold_min"] = (xt - et).dt.total_seconds() / 60
    d["hb"] = pd.cut(d.hold_min, [-1, 5, 15, 60, 1e9], labels=["1 <5 min", "2 5-15 min", "3 15-60 min", "4 60+ min"]).astype(str)
    el = et.dt.tz_convert("America/New_York")
    d["delay_s"] = el.dt.hour * 3600 + el.dt.minute * 60 + el.dt.second - ((d.tod // 100) * 3600 + (d.tod % 100) * 60)
    d["cell3"] = d.pb + "|" + d.kind + "|" + d.wb
    d["cell2"] = d.pb + "|" + d.kind
    return d


# ------------------------------------------------------------------ frozen winsor bounds for the components [added]
def freeze_bounds(d, cols):
    f = d[d.window == "FIT"]
    return {c: tuple(f[c].quantile([0.01, 0.99])) for c in cols}


# ------------------------------------------------------------------ session-clustered bootstrap machinery
class Boot:
    """draw matrices of date counts; FIT and TEST resampled independently."""
    def __init__(self, d):
        self.dates = {w: np.array(sorted(d[d.window == w].date.unique())) for w in ["FIT", "TEST"]}
        rt = np.random.default_rng(20270101); rf = np.random.default_rng(20270102)
        self.C = {}
        for w, r in [("TEST", rt), ("FIT", rf)]:
            n = len(self.dates[w]); idx = r.integers(0, n, size=(NB, n))
            c = np.zeros((NB, n)); np.add.at(c, (np.repeat(np.arange(NB), n), idx.ravel()), 1.0)
            self.C[w] = c

    def sums(self, g, w, col, cell=None):
        """per-date (x per-cell) sum and count matrices for rows g of window w."""
        di = pd.Index(self.dates[w]).get_indexer(g.date)
        nd = len(self.dates[w])
        if cell is None:
            S = np.bincount(di, g[col].to_numpy(float), nd); N = np.bincount(di, minlength=nd).astype(float)
            return S, N
        ci, nc = cell
        S = np.zeros((nd, nc)); N = np.zeros((nd, nc))
        np.add.at(S, (di, ci), g[col].to_numpy(float)); np.add.at(N, (di, ci), 1.0)
        return S, N

    def mean(self, g, w, col):
        """point mean and its bootstrap draws."""
        if len(g) == 0:
            return np.nan, np.full(NB, np.nan)
        S, N = self.sums(g, w, col)
        with np.errstate(invalid="ignore", divide="ignore"):
            return S.sum() / N.sum(), (self.C[w] @ S) / (self.C[w] @ N)

    def rw_mean(self, g, w, col, gref, wref, cellcol):
        """mean of col in (g, window w) re-weighted to the cell shares of (gref, window wref). Cells empty on either side
        are left out and the weights renormalised (share of reference weight covered is returned)."""
        cats = pd.Index(sorted(set(g[cellcol]) | set(gref[cellcol]))); nc = len(cats)
        S, N = self.sums(g, w, col, (cats.get_indexer(g[cellcol]), nc))
        _, NR = self.sums(gref, wref, col, (cats.get_indexer(gref[cellcol]), nc))

        def calc(s, n, nr):
            with np.errstate(invalid="ignore", divide="ignore"):
                m = s / n
            ok = (n > 0) & (nr > 0)
            wt = np.where(ok, nr, 0.0)
            return (np.where(ok, m, 0.0) * wt).sum(-1) / wt.sum(-1), wt.sum(-1) / nr.sum(-1)
        pt, cov = calc(S.sum(0), N.sum(0), NR.sum(0))
        dr, _ = calc(self.C[w] @ S, self.C[w] @ N, self.C[wref] @ NR)
        return pt, dr, cov


def rng90(x):
    x = x[~np.isnan(x)]
    return (np.nan, np.nan) if len(x) < NB * 0.9 else tuple(np.percentile(x, [5, 95]))


def sess_t(d, a_mask, b_mask, col):
    """Welch t of the per-session means, b minus a."""
    a = d[a_mask].groupby("date")[col].mean(); b = d[b_mask].groupby("date")[col].mean()
    if len(a) < 2 or len(b) < 2:
        return np.nan
    se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    return (b.mean() - a.mean()) / se if se > 0 else np.nan


def contrast(bt, d, name, col, mF, mT, extra=None):
    """TEST minus FIT for column col inside masks; row dict with range and session t."""
    pf, df_ = bt.mean(d[mF], "FIT", col); pt, dt_ = bt.mean(d[mT], "TEST", col)
    lo, hi = rng90(dt_ - df_)
    r = dict(contrast=name, metric=col, n_FIT=int(mF.sum()), n_TEST=int(mT.sum()), FIT=pf, TEST=pt, delta=pt - pf,
             lo90=lo, hi90=hi, sess_t=sess_t(d, mF, mT, col))
    if extra: r.update(extra)
    return r


# ------------------------------------------------------------------ (a) components
def part_a(d, bt, bnd):
    rows = []
    comps = ["ent_slip", "ent_fee", "ext_slip", "ext_fee", "bor", "ent", "ext", "real"]
    for kind in ["ALL", "stop", "market", "target"]:
        for win in ["FIT", "GAP", "TEST"]:
            g = d[(d.window == win) & ((d.kind == kind) | (kind == "ALL"))]
            r = dict(kind=kind, window=win, n=len(g), sessions=g.date.nunique(), real_R_A1clip=g.y.mean(),
                     liveL_R=g.liveL_R.mean(), E=g.E.mean(), clip_lo_pct=100 * (g.real_R < LO).mean(),
                     clip_hi_pct=100 * (g.real_R > HI).mean(), med_price=g.ref_price.median(), med_w_bps=g.w_bps.median(),
                     med_risk_c=(g.risk_ps * 100).median(), med_shares=g.shares.abs().median())
            for c in comps:
                for u in ["R0", "bp", "c"]:
                    col = f"{c}_{u}"; lo, hi = bnd[col]
                    r[f"{c}_{u}_raw"] = g[col].mean(); r[f"{c}_{u}_w"] = g[col].clip(lo, hi).mean()
                    if c in ("ent", "ext", "real", "ent_slip", "ext_slip"):
                        r[f"{c}_{u}_med"] = g[col].median()
            rows.append(r)
    A = pd.DataFrame(rows)
    A.to_csv(HERE + "/a_components.csv", index=False, float_format="%.5f")
    # contrasts with ranges: TEST - FIT per kind, per component, three units (component winsorised at its own FIT 1 / 99)
    crow = []
    for kind in ["ALL", "stop", "market", "target"]:
        km = (d.kind == kind) | (kind == "ALL")
        mF, mT = (d.window == "FIT") & km, (d.window == "TEST") & km
        crow.append(contrast(bt, d, f"a|{kind}", "y", mF, mT, dict(unit="R", note="total, A1 clip")))
        crow.append(contrast(bt, d, f"a|{kind}", "liveL_R", mF, mT, dict(unit="R", note="frozen LIVE-L prediction")))
        crow.append(contrast(bt, d, f"a|{kind}", "E", mF, mT, dict(unit="R", note="E = prediction - realised")))
        for c in comps:
            for u in ["R0", "bp", "c"]:
                col = f"{c}_{u}"
                crow.append(contrast(bt, d, f"a|{kind}", col + "_w", mF, mT,
                                     dict(unit={"R0": "R", "bp": "bps", "c": "cents/share"}[u], note="own FIT 1/99 clip")))
        CONFIGS.append(f"(a) components x 3 units, kind={kind}")
    C = pd.DataFrame(crow)
    C.to_csv(HERE + "/a_contrasts.csv", index=False, float_format="%.5f")
    return A, C


# ------------------------------------------------------------------ (b) mix vs drift
def part_b(d, bt):
    F, T = d[d.window == "FIT"], d[d.window == "TEST"]
    rows = []
    for col, lab in [("y", "realised cost R (A1 clip)"), ("ent_R0_w", "entry part R"), ("ext_R0_w", "exit part R"),
                     ("liveL_R", "frozen LIVE-L prediction R"), ("E", "E = prediction - realised")]:
        pF, dF = bt.mean(F, "FIT", col); pT, dT = bt.mean(T, "TEST", col)
        for cellcol, lab2 in [("kind", "kind (3)"), ("cell2", "price x kind (15)"), ("cell3", "price x kind x width (60)"),
                              ("cell4", "price x kind x width x account group (120) [added]"),
                              ("cell5", "price x kind x width x side (120) [added]")]:
            t_at_f, d1, cov1 = bt.rw_mean(T, "TEST", col, F, "FIT", cellcol)   # TEST costs at the FIT mix
            f_at_t, d2, cov2 = bt.rw_mean(F, "FIT", col, T, "TEST", cellcol)   # FIT costs at the TEST mix
            r = dict(metric=lab, cells=lab2, FIT=pF, TEST=pT, delta=pT - pF)
            r["delta_lo90"], r["delta_hi90"] = rng90(dT - dF)
            # decomposition 1 (FIT weights for the within part): within = TEST@FITmix - FIT; mix = TEST - TEST@FITmix
            r["TEST_at_FITmix"] = t_at_f; r["within_1"] = t_at_f - pF; r["mix_1"] = pT - t_at_f
            r["within_1_lo90"], r["within_1_hi90"] = rng90(d1 - dF); r["mix_1_lo90"], r["mix_1_hi90"] = rng90(dT - d1)
            # decomposition 2 (TEST weights): within = TEST - FIT@TESTmix; mix = FIT@TESTmix - FIT
            r["FIT_at_TESTmix"] = f_at_t; r["within_2"] = pT - f_at_t; r["mix_2"] = f_at_t - pF
            r["within_2_lo90"], r["within_2_hi90"] = rng90(dT - d2); r["mix_2_lo90"], r["mix_2_hi90"] = rng90(d2 - dF)
            r["mix_share_1_pct"] = 100 * r["mix_1"] / r["delta"] if abs(r["delta"]) > 1e-9 else np.nan
            r["mix_share_2_pct"] = 100 * r["mix_2"] / r["delta"] if abs(r["delta"]) > 1e-9 else np.nan
            r["weight_covered_1"] = cov1; r["weight_covered_2"] = cov2
            rows.append(r)
            CONFIGS.append(f"(b) re-weight {lab} over {lab2}, both directions")
    Bm = pd.DataFrame(rows); Bm.to_csv(HERE + "/b_mix.csv", index=False, float_format="%.5f")
    # the mix itself
    mrows = []
    for cellcol in ["kind", "pb", "wb", "cell2", "cell3", "tb", "sideL", "acct", "group"]:
        a = F[cellcol].value_counts(normalize=True); b = T[cellcol].value_counts(normalize=True)
        for k in sorted(set(a.index) | set(b.index)):
            mf, mt = (F[cellcol] == k), (T[cellcol] == k)
            mrows.append(dict(by=cellcol, cell=k, share_FIT=100 * a.get(k, 0), share_TEST=100 * b.get(k, 0),
                              n_FIT=int(mf.sum()), n_TEST=int(mt.sum()), y_FIT=F.y[mf].mean(), y_TEST=T.y[mt].mean(),
                              liveL_FIT=F.liveL_R[mf].mean(), liveL_TEST=T.liveL_R[mt].mean(),
                              E_FIT=F.E[mf].mean(), E_TEST=T.E[mt].mean()))
    M = pd.DataFrame(mrows); M["d_share"] = M.share_TEST - M.share_FIT; M["d_y"] = M.y_TEST - M.y_FIT
    M.to_csv(HERE + "/b_mix_shares.csv", index=False, float_format="%.4f")
    return Bm, M


# ------------------------------------------------------------------ (c) ARENA
def part_c(d, bt):
    # 1R in dollars: median shares x per-share risk per account and week
    r1 = d.groupby(["acct", "week"]).agg(n=("k", "size"), med_risk_usd=("risk_usd", "median"),
                                         med_shares=("shares", lambda x: x.abs().median()),
                                         med_price=("ref_price", "median")).reset_index()
    r1.to_csv(HERE + "/c_risk_usd_by_account_week.csv", index=False, float_format="%.2f")
    # pre = the last FIT sessions that already share the TEST seat map as far as possible: 11-16..11-25 (7 sessions)
    rows = []
    for a, g in d.groupby("acct"):
        pre = g[(g.date >= "2026-11-16") & (g.window == "FIT")]; gap = g[g.window == "GAP"]; post = g[g.window == "TEST"]
        allf = g[g.window == "FIT"]
        rows.append(dict(account=a, n_FIT=len(allf), n_pre_1116_1125=len(pre), n_GAP=len(gap), n_TEST=len(post),
                         risk_usd_FIT=allf.risk_usd.median(), risk_usd_pre=pre.risk_usd.median(),
                         risk_usd_GAP=gap.risk_usd.median(), risk_usd_TEST=post.risk_usd.median(),
                         ratio_TEST_over_pre=post.risk_usd.median() / pre.risk_usd.median() if len(pre) else np.nan,
                         shares_pre=pre.shares.abs().median(), shares_TEST=post.shares.abs().median(),
                         y_FIT=allf.y.mean(), y_pre=pre.y.mean(), y_GAP=gap.y.mean(), y_TEST=post.y.mean(),
                         E_FIT=allf.E.mean(), E_TEST=post.E.mean(),
                         ent_FIT=allf.ent_R0_w.mean(), ent_TEST=post.ent_R0_w.mean(),
                         ext_FIT=allf.ext_R0_w.mean(), ext_TEST=post.ext_R0_w.mean()))
    acc = pd.DataFrame(rows); acc.to_csv(HERE + "/c_accounts.csv", index=False, float_format="%.4f")
    # contrasts per account with ranges
    crow = []
    for a in sorted(d.acct.unique()):
        for col in ["y", "E", "ent_R0_w", "ext_R0_w"]:
            crow.append(contrast(bt, d, f"c|account={a}", col, (d.window == "FIT") & (d.acct == a),
                                 (d.window == "TEST") & (d.acct == a)))
        CONFIGS.append(f"(c) account {a} FIT vs TEST")
    # same account x setup (and x kind) on both sides of 12-02
    F, T = d[d.window == "FIT"], d[d.window == "TEST"]
    srows = []
    for cellcol, lab, minn in [("as_", "same account x setup", 20), ("ask", "same account x setup x exit kind", 10),
                               ("askw", "same account x setup x exit kind x width bucket", 5),
                               ("sk", "same setup x exit kind (any account)", 10)]:
        nf = F[cellcol].value_counts(); nt = T[cellcol].value_counts()
        keep = [c for c in nf.index if nf[c] >= minn and nt.get(c, 0) >= minn]
        f2, t2 = F[F[cellcol].isin(keep)], T[T[cellcol].isin(keep)]
        for col in ["y", "ent_R0_w", "ext_R0_w", "liveL_R", "E", "w_bps_w", "ref_price_w"]:
            # weights = the TEST trade counts of the matched cells, applied to both sides (exposure held at TEST mix)
            pt, dT = bt.mean(t2, "TEST", col)
            pf, dF, cov = bt.rw_mean(f2, "FIT", col, t2, "TEST", cellcol)
            lo, hi = rng90(dT - dF)
            srows.append(dict(match=lab, min_n_each_side=minn, cells=len(keep), n_FIT=len(f2), n_TEST=len(t2),
                              share_of_TEST_pct=100 * len(t2) / len(T), metric=col, FIT_at_TEST_weights=pf, TEST=pt,
                              delta=pt - pf, lo90=lo, hi90=hi))
        CONFIGS.append(f"(c) matched {lab}, min {minn} each side")
    S = pd.DataFrame(srows); S.to_csv(HERE + "/c_same_setup.csv", index=False, float_format="%.5f")
    # per-setup detail for the account x setup match (record cut: shown with R stats in NOTES only where cited)
    nf = F["as_"].value_counts(); nt = T["as_"].value_counts()
    keep = [c for c in nf.index if nf[c] >= 20 and nt.get(c, 0) >= 20]
    det = []
    for c in keep:
        f, t = F[F.as_ == c], T[T.as_ == c]
        det.append(dict(account_setup=c, n_FIT=len(f), n_TEST=len(t), y_FIT=f.y.mean(), y_TEST=t.y.mean(),
                        d_y=t.y.mean() - f.y.mean(), E_FIT=f.E.mean(), E_TEST=t.E.mean(), w_FIT=f.w_bps.median(),
                        w_TEST=t.w_bps.median(), price_FIT=f.ref_price.median(), price_TEST=t.ref_price.median(),
                        shares_FIT=f.shares.abs().median(), shares_TEST=t.shares.abs().median(),
                        stop_pct_FIT=100 * (f.kind == "stop").mean(), stop_pct_TEST=100 * (t.kind == "stop").mean(),
                        target_pct_FIT=100 * (f.kind == "target").mean(), target_pct_TEST=100 * (t.kind == "target").mean()))
    D = pd.DataFrame(det).sort_values("n_TEST", ascending=False)
    D.to_csv(HERE + "/c_same_setup_detail.csv", index=False, float_format="%.4f")
    # fees per share: do fixed minimums change with share count? (A8: all per share, so no)
    frows = []
    for (win, pb), g in d[d.window != "GAP"].groupby(["window", "pb"]):
        frows.append(dict(by="price bucket", cell=pb, window=win, n=len(g), med_shares=g.shares.abs().median(),
                          fee_c=((g.ent_fee_ps + g.ext_fee_ps) * 100).mean(), fee_bp=(g.ent_fee_bp + g.ext_fee_bp).mean(),
                          fee_R=(g.ent_fee_R0 + g.ext_fee_R0).mean(), y=g.y.mean(), E=g.E.mean()))
    d["shb"] = pd.cut(d.shares.abs(), [0, 1, 2, 5, 10, 20, 50, 1e9], labels=["1", "2", "3-5", "6-10", "11-20", "21-50", "51+"]).astype(str)
    for (win, sb), g in d[d.window != "GAP"].groupby(["window", "shb"]):
        frows.append(dict(by="shares", cell=sb, window=win, n=len(g), med_shares=g.shares.abs().median(),
                          fee_c=((g.ent_fee_ps + g.ext_fee_ps) * 100).mean(), fee_bp=(g.ent_fee_bp + g.ext_fee_bp).mean(),
                          fee_R=(g.ent_fee_R0 + g.ext_fee_R0).mean(), y=g.y.mean(), E=g.E.mean(),
                          med_price=g.ref_price.median(), med_w=g.w_bps.median()))
    # fee per share given (price bucket, kind): FIT vs TEST should be the same number if nothing is per order
    for (pb, k), g in d[d.window != "GAP"].groupby(["pb", "kind"]):
        for win in ["FIT", "TEST"]:
            h = g[g.window == win]
            frows.append(dict(by="price x kind", cell=f"{pb}|{k}", window=win, n=len(h), med_shares=h.shares.abs().median(),
                              fee_c=((h.ent_fee_ps + h.ext_fee_ps) * 100).mean(), fee_bp=(h.ent_fee_bp + h.ext_fee_bp).mean(),
                              fee_R=(h.ent_fee_R0 + h.ext_fee_R0).mean(), y=h.y.mean(), E=h.E.mean(),
                              med_price=h.ref_price.median(), med_w=h.w_bps.median()))
    Fe = pd.DataFrame(frows); Fe.to_csv(HERE + "/c_fees_shares.csv", index=False, float_format="%.5f")
    CONFIGS.append("(c) fees per share by price bucket / share count / price x kind")
    # fee in cents per share vs share count, holding price: per-order fixed charge test (slope of fee_c on 1/shares)
    # per-order fixed charge test: fee per share (bps of price) vs 1 / shares inside fine price bins x kind x side
    x = d[d.window != "GAP"].copy(); x["fee_b"] = x.ent_fee_bp + x.ext_fee_bp
    x["pfine"] = pd.qcut(np.log(x.ref_price), 100, labels=False, duplicates="drop")
    gk = ["pfine", "kind", "sideL"]
    x["resid"] = x.fee_b - x.groupby(gk).fee_b.transform("mean")
    x["inv_sh"] = 1 / x.shares.abs(); x["ish_res"] = x.inv_sh - x.groupby(gk).inv_sh.transform("mean")
    slope = float((x.resid * x.ish_res).sum() / (x.ish_res ** 2).sum())   # bps per (1 / share): ~0 = nothing per order
    CONFIGS.append("(c) slope of fee bps on 1/shares within 100 price bins x kind x side")
    # [added] dose-response: accounts whose median risk $ per trade barely moved vs accounts where it was cut
    keepA = acc[acc.ratio_TEST_over_pre >= 0.85].account.tolist(); cutA = acc[acc.ratio_TEST_over_pre < 0.75].account.tolist()
    drow = []
    for col in ["y", "E", "ent_R0_w", "ext_R0_w"]:
        dd = {}
        for lab, al in [("risk $ about unchanged", keepA), ("risk $ cut", cutA)]:
            m = d.acct.isin(al)
            pf, df_ = bt.mean(d[m & (d.window == "FIT")], "FIT", col); pt, dt_ = bt.mean(d[m & (d.window == "TEST")], "TEST", col)
            lo, hi = rng90(dt_ - df_); dd[lab] = (pt - pf, dt_ - df_)
            drow.append(dict(group=lab, accounts=", ".join(al), metric=col, n_FIT=int((m & (d.window == "FIT")).sum()),
                             n_TEST=int((m & (d.window == "TEST")).sum()), FIT=pf, TEST=pt, delta=pt - pf, lo90=lo, hi90=hi))
        a, b = dd["risk $ cut"], dd["risk $ about unchanged"]; lo, hi = rng90(a[1] - b[1])
        drow.append(dict(group="difference: cut minus unchanged", accounts="", metric=col, delta=a[0] - b[0], lo90=lo, hi90=hi))
    pd.DataFrame(drow).to_csv(HERE + "/c_risk_dose.csv", index=False, float_format="%.5f")
    CONFIGS.append("[added] (c) accounts with risk $ unchanged vs cut (dose-response)")
    print("\n=== c dose\n" + pd.DataFrame(drow).round(4).to_string())
    return r1, acc, pd.DataFrame(crow), S, D, Fe, slope


# ------------------------------------------------------------------ (d) cuts
def part_d(d, bt):
    F = d.window == "FIT"; T = d.window == "TEST"
    rows = []
    for by in ["acct", "group", "tb", "wb", "sb", "sideL", "pb", "kind", "shb", "holdtr", "pk"]:
        for cell in sorted(d[by].astype(str).unique()):
            m = d[by].astype(str) == cell
            if (m & T).sum() < 30 or (m & F).sum() < 30:
                f, t = d[m & F], d[m & T]
                rows.append(dict(by=by, cell=cell, n_FIT=len(f), n_TEST=len(t), y_FIT=f.y.mean(), y_TEST=t.y.mean(),
                                 note="< 30 trades on one side: no range"))
                continue
            base = dict(by=by, cell=cell, share_FIT=100 * (m & F).sum() / F.sum(), share_TEST=100 * (m & T).sum() / T.sum())
            for col in ["y", "ent_R0_w", "ext_R0_w", "liveL_R", "E", "real_bp_w", "real_c_w"]:
                c = contrast(bt, d, "", col, m & F, m & T)
                base.update({"n_FIT": c["n_FIT"], "n_TEST": c["n_TEST"], f"{col}_FIT": c["FIT"], f"{col}_TEST": c["TEST"],
                             f"{col}_d": c["delta"], f"{col}_lo90": c["lo90"], f"{col}_hi90": c["hi90"], f"{col}_t": c["sess_t"]})
            base["med_w_FIT"] = d.w_bps[m & F].median(); base["med_w_TEST"] = d.w_bps[m & T].median()
            base["med_price_FIT"] = d.ref_price[m & F].median(); base["med_price_TEST"] = d.ref_price[m & T].median()
            rows.append(base)
        CONFIGS.append(f"(d) cut by {by}")
    Dc = pd.DataFrame(rows); Dc.to_csv(HERE + "/d_cuts.csv", index=False, float_format="%.5f")
    # by week (all windows)
    wk = []
    for w, g in d.groupby("week"):
        hol = g.date.min() >= "2026-12-21"
        wk.append(dict(week_of=w, window="/".join(sorted(g.window.unique())), holiday_week=bool(hol), sessions=g.date.nunique(),
                       n=len(g), y=g.y.mean(), ent=g.ent_R0_w.mean(), ext=g.ext_R0_w.mean(), liveL=g.liveL_R.mean(),
                       E=g.E.mean(), real_bp=g.real_bp_w.mean(), real_c=g.real_c_w.mean(), med_w_bps=g.w_bps.median(),
                       med_price=g.ref_price.median(), med_spread_bps=g.spread_bps.median(),
                       stop_pct=100 * (g.kind == "stop").mean(), market_pct=100 * (g.kind == "market").mean(),
                       target_pct=100 * (g.kind == "target").mean(), graveyard_pct=100 * (g.group == "Graveyard").mean(),
                       clip_hi_pct=100 * (g.real_R > HI).mean(), clip_lo_pct=100 * (g.real_R < LO).mean()))
    W = pd.DataFrame(wk); W.to_csv(HERE + "/d_weeks.csv", index=False, float_format="%.4f")
    # by session (TEST + GAP + FIT) for the record
    ses = d.groupby(["date", "window"]).agg(n=("k", "size"), y=("y", "mean"), ent=("ent_R0_w", "mean"), ext=("ext_R0_w", "mean"),
                                            liveL=("liveL_R", "mean"), E=("E", "mean"), med_w=("w_bps", "median")).reset_index()
    ses.to_csv(HERE + "/d_sessions.csv", index=False, float_format="%.4f")
    # holiday weeks vs early December inside TEST (same TEST draws for both halves)
    hrows = []
    early = T & (d.date <= "2026-12-18"); hol = T & (d.date >= "2026-12-21")
    Ct = bt.C["TEST"]
    for scope, sm in [("ALL", np.ones(len(d), bool)), ("stop", d.kind == "stop"), ("market", d.kind == "market"),
                      ("target", d.kind == "target"), ("Testing", d.group == "Testing"), ("Graveyard", d.group == "Graveyard")]:
        for col in ["y", "ent_R0_w", "ext_R0_w", "liveL_R", "E"]:
            S1, N1 = bt.sums(d[early & sm], "TEST", col); S2, N2 = bt.sums(d[hol & sm], "TEST", col)
            with np.errstate(invalid="ignore", divide="ignore"):
                dr = (Ct @ S2) / (Ct @ N2) - (Ct @ S1) / (Ct @ N1)
            lo, hi = rng90(dr)
            hrows.append(dict(scope=scope, metric=col, n_early=int((early & sm).sum()), n_holiday=int((hol & sm).sum()),
                              early_1202_1218=S1.sum() / N1.sum(), holiday_1221_1231=S2.sum() / N2.sum(),
                              delta=S2.sum() / N2.sum() - S1.sum() / N1.sum(), lo90=lo, hi90=hi,
                              sess_t=sess_t(d, early & sm, hol & sm, col)))
        CONFIGS.append(f"(d) holiday weeks vs early December, {scope}")
    # holiday vs early at the early mix (price x kind x width)
    for col in ["y", "E"]:
        e, h = d[early], d[hol]
        cats = pd.Index(sorted(set(e.cell3) | set(h.cell3))); nc = len(cats)
        S1, N1 = bt.sums(e, "TEST", col, (cats.get_indexer(e.cell3), nc)); S2, N2 = bt.sums(h, "TEST", col, (cats.get_indexer(h.cell3), nc))

        def calc(s1, n1, s2, n2):
            with np.errstate(invalid="ignore", divide="ignore"):
                ok = (n1 > 0) & (n2 > 0); wt = np.where(ok, n1, 0.0)
                return ((np.where(ok, s2 / n2, 0) - np.where(ok, s1 / n1, 0)) * wt).sum(-1) / wt.sum(-1)
        pt = calc(S1.sum(0), N1.sum(0), S2.sum(0), N2.sum(0)); dr = calc(Ct @ S1, Ct @ N1, Ct @ S2, Ct @ N2)
        lo, hi = rng90(dr)
        hrows.append(dict(scope="ALL, holiday re-weighted to the early-December price x kind x width mix", metric=col,
                          n_early=len(e), n_holiday=len(h), delta=float(pt), lo90=lo, hi90=hi))
    CONFIGS.append("(d) holiday vs early December at the early mix")
    H = pd.DataFrame(hrows); H.to_csv(HERE + "/d_holiday.csv", index=False, float_format="%.5f")
    return Dc, W, H


# ------------------------------------------------------------------ (e) stop-width distribution
def part_e(d, bt, cells):
    rows = []
    qs = [0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95]
    for scope in ["ALL", "stop", "market", "target", "Testing", "Graveyard", "long", "short"]:
        m = (d.kind == scope) | (d.group == scope) | (d.sideL == scope) | (scope == "ALL")
        for win in ["FIT", "GAP", "TEST"]:
            g = d[m & (d.window == win)]
            r = dict(scope=scope, window=win, n=len(g), mean_w=g.w_bps.mean(), mean_inv_w_x100=100 * g.inv_w.mean(),
                     harmonic_mean_w=1 / g.inv_w.mean())
            r.update({f"q{int(q * 100):02d}": g.w_bps.quantile(q) for q in qs})
            for wb in ["<50", "50-100", "100-200", "200+"]:
                r[f"share_{wb}"] = 100 * (g.wb == wb).mean()
            r["share_lt25"] = 100 * (g.w_bps < 25).mean(); r["share_lt35"] = 100 * (g.w_bps < 35).mean()
            r["med_price"] = g.ref_price.median(); r["med_risk_c"] = 100 * g.risk_ps.median()
            rows.append(r)
    Wd = pd.DataFrame(rows); Wd.to_csv(HERE + "/e_width_dist.csv", index=False, float_format="%.4f")
    # a/width term: split the prediction into a/w and b
    ab = np.array([cells.get(f"{p}|{k}", cells[f"*|{k}"])[:2] for p, k in zip(d.pb, d.kind)])
    d["a_term"] = ab[:, 0] / d.w_bps; d["b_term"] = ab[:, 1]
    assert np.allclose(d.a_term + d.b_term, d.liveL_R, atol=1e-9)
    F, T = d[d.window == "FIT"], d[d.window == "TEST"]
    trow = []
    for scope in ["ALL", "stop", "market", "target"]:
        m = (d.kind == scope) | (scope == "ALL")
        for col in ["a_term", "b_term", "liveL_R", "inv_w", "w_bps_w", "y"]:
            trow.append(contrast(bt, d, f"e|{scope}", col, m & (d.window == "FIT"), m & (d.window == "TEST")))
    # width effect inside cells: TEST a-term at the FIT price x kind mix minus FIT a-term
    for col in ["a_term", "inv_w", "w_bps_w"]:
        pF, dF = bt.mean(F, "FIT", col); t_at_f, d1, _ = bt.rw_mean(T, "TEST", col, F, "FIT", "cell2")
        lo, hi = rng90(d1 - dF)
        trow.append(dict(contrast="e|ALL, TEST at the FIT price x kind mix", metric=col, n_FIT=len(F), n_TEST=len(T), FIT=pF,
                         TEST=t_at_f, delta=t_at_f - pF, lo90=lo, hi90=hi))
    CONFIGS.append("(e) width distribution and a/width term, 4 kinds + within price x kind")
    Te = pd.DataFrame(trow); Te.to_csv(HERE + "/e_width_term.csv", index=False, float_format="%.6f")
    # is the a/width shape still right in TEST? E by width bucket x kind (FIT vs TEST) and a finer width grid
    d["wfine"] = pd.cut(d.w_bps, [0, 25, 35, 50, 75, 100, 150, 200, 300, 1e9],
                        labels=["<25", "25-35", "35-50", "50-75", "75-100", "100-150", "150-200", "200-300", "300+"]).astype(str)
    srow = []
    for kind in ["ALL", "stop", "market", "target"]:
        for wcol in ["wb", "wfine"]:
            for cell in d[wcol].unique():
                m = (d[wcol] == cell) & ((d.kind == kind) | (kind == "ALL"))
                f, t = d[m & (d.window == "FIT")], d[m & (d.window == "TEST")]
                r = dict(kind=kind, grid=wcol, width=cell, n_FIT=len(f), n_TEST=len(t), y_FIT=f.y.mean(), y_TEST=t.y.mean(),
                         liveL_FIT=f.liveL_R.mean(), liveL_TEST=t.liveL_R.mean(), E_FIT=f.E.mean(), E_TEST=t.E.mean(),
                         real_bp_FIT=f.real_bp_w.mean(), real_bp_TEST=t.real_bp_w.mean())
                if len(f) >= 30 and len(t) >= 30:
                    c = contrast(bt, d, "", "E", m & (d.window == "FIT"), m & (d.window == "TEST"))
                    r.update(dE=c["delta"], dE_lo90=c["lo90"], dE_hi90=c["hi90"], dE_t=c["sess_t"])
                srow.append(r)
    CONFIGS.append("(e) E by width bucket x kind, coarse and fine grid")
    Sh = pd.DataFrame(srow); Sh.to_csv(HERE + "/e_width_shape.csv", index=False, float_format="%.5f")
    return Wd, Te, Sh


# ------------------------------------------------------------------ [added] stop cells without the trailing-stop family
def part_added(d, bt):
    rows = []
    for lab, m in [("stops, all", d.kind == "stop"), ("stops, without holdtr [added]", (d.kind == "stop") & ~d.holdtr),
                   ("stops, holdtr only [added]", (d.kind == "stop") & d.holdtr),
                   ("market exits, without holdtr [added]", (d.kind == "market") & ~d.holdtr),
                   ("market exits, holdtr only [added]", (d.kind == "market") & d.holdtr),
                   ("all trades, without holdtr [added]", ~d.holdtr), ("all trades, holdtr only [added]", d.holdtr)]:
        for col in ["y", "ent_R0_w", "ext_R0_w", "liveL_R", "E"]:
            rows.append(contrast(bt, d, lab, col, m & (d.window == "FIT"), m & (d.window == "TEST")))
    CONFIGS.append("[added] stop / market cells with and without the holdtr (trailing-stop) family")
    X = pd.DataFrame(rows); X.to_csv(HERE + "/x_holdtr.csv", index=False, float_format="%.5f")
    return X



# ------------------------------------------------------------------ [added] why the stop cells moved
def part_stops(d, bt):
    s = d[d.kind == "stop"]
    F, T = s[s.window == "FIT"], s[s.window == "TEST"]
    # S1: by holding time
    rows = []
    for kind in ["stop", "market", "target"]:
        for (win, hb), g in d[(d.kind == kind) & (d.window != "GAP")].groupby(["window", "hb"]):
            tot = ((d.kind == kind) & (d.window == win)).sum()
            rows.append(dict(kind=kind, window=win, hold=hb, n=len(g), share_pct=100 * len(g) / tot, y=g.y.mean(), liveL=g.liveL_R.mean(),
                             E=g.E.mean(), ent_R=g.ent_R0_w.mean(), ext_R=g.ext_R0_w.mean(), ent_slip_bp=g.ent_slip_bp_w.mean(),
                             ext_slip_bp=g.ext_slip_bp_w.mean(), med_w_bps=g.w_bps.median()))
    H1 = pd.DataFrame(rows); H1.to_csv(HERE + "/x_hold.csv", index=False, float_format="%.4f")
    CONFIGS.append("[added] cost by holding-time bucket x kind")
    # S2: TEST stops re-weighted to the FIT holding-time mix (and the reverse)
    d["hcell"] = d.hb + "|" + d.pb + "|" + d.wb
    F, T = d[(d.kind == "stop") & (d.window == "FIT")], d[(d.kind == "stop") & (d.window == "TEST")]
    rrow = []
    for cellcol, lab in [("hb", "holding time (4)"), ("hcell", "holding time x price x width (80)")]:
        for col in ["y", "ent_R0_w", "ext_R0_w", "liveL_R", "E"]:
            pF, dF = bt.mean(F, "FIT", col); pT, dT = bt.mean(T, "TEST", col)
            t_at_f, d1, c1 = bt.rw_mean(T, "TEST", col, F, "FIT", cellcol); f_at_t, d2, c2 = bt.rw_mean(F, "FIT", col, T, "TEST", cellcol)
            r = dict(scope="stop exits", cells=lab, metric=col, FIT=pF, TEST=pT, delta=pT - pF, within_FITmix=t_at_f - pF,
                     mix_1=pT - t_at_f, within_TESTmix=pT - f_at_t, mix_2=f_at_t - pF, cov1=c1, cov2=c2)
            r["delta_lo90"], r["delta_hi90"] = rng90(dT - dF); r["within_FITmix_lo90"], r["within_FITmix_hi90"] = rng90(d1 - dF)
            r["within_TESTmix_lo90"], r["within_TESTmix_hi90"] = rng90(dT - d2)
            rrow.append(r)
        CONFIGS.append(f"[added] stop exits re-weighted over {lab}, both directions")
    # all trades: kind x holding time (12) and kind x holding x price x width
    d["khb"] = d.kind + "|" + d.hb; d["khcell"] = d.kind + "|" + d.hcell
    Fa, Ta = d[d.window == "FIT"], d[d.window == "TEST"]
    for cellcol, lab in [("khb", "kind x holding time (12)"), ("khcell", "kind x holding time x price x width (240)")]:
        for col in ["y", "liveL_R", "E"]:
            pF, dF = bt.mean(Fa, "FIT", col); pT, dT = bt.mean(Ta, "TEST", col)
            t_at_f, d1, c1 = bt.rw_mean(Ta, "TEST", col, Fa, "FIT", cellcol); f_at_t, d2, c2 = bt.rw_mean(Fa, "FIT", col, Ta, "TEST", cellcol)
            r = dict(scope="all trades", cells=lab, metric=col, FIT=pF, TEST=pT, delta=pT - pF, within_FITmix=t_at_f - pF,
                     mix_1=pT - t_at_f, within_TESTmix=pT - f_at_t, mix_2=f_at_t - pF, cov1=c1, cov2=c2)
            r["delta_lo90"], r["delta_hi90"] = rng90(dT - dF); r["within_FITmix_lo90"], r["within_FITmix_hi90"] = rng90(d1 - dF)
            r["within_TESTmix_lo90"], r["within_TESTmix_hi90"] = rng90(dT - d2)
            rrow.append(r)
        CONFIGS.append(f"[added] all trades re-weighted over {lab}, both directions")
    H2 = pd.DataFrame(rrow); H2.to_csv(HERE + "/x_hold_reweight.csv", index=False, float_format="%.5f")
    # S3: stop exit slip around the 2026-11-20 stop-rounding change (ledger 2026-11-20-stop-rounding)
    prow = []
    per = [("FIT before 11-20", (s.date < "2026-11-20")), ("FIT 11-20..11-25", (s.date >= "2026-11-20") & (s.window == "FIT")),
           ("GAP 11-27..12-01", s.window == "GAP"), ("TEST 12-02..12-31", s.window == "TEST")]
    for lab, m in per:
        g = s[m]
        prow.append(dict(period=lab, sessions=g.date.nunique(), n=len(g), exit_slip_c_median=g.ext_slip_c.median(),
                         exit_slip_c_q25=g.ext_slip_c.quantile(0.25), exit_slip_c_q75=g.ext_slip_c.quantile(0.75),
                         exit_slip_c_w=g.ext_slip_c_w.mean(), exit_slip_bp_median=g.ext_slip_bp.median(), exit_slip_bp_w=g.ext_slip_bp_w.mean(),
                         exit_slip_R_w=g.ext_slip_R0_w.mean(), share_slip_le0_pct=100 * (g.ext_slip_c <= 0.001).mean(),
                         ent_slip_bp_w=g.ent_slip_bp_w.mean(), fast_lt15_pct=100 * (g.hold_min < 15).mean(), y=g.y.mean(), liveL=g.liveL_R.mean(),
                         E=g.E.mean(), med_w_bps=g.w_bps.median(), med_risk_c=100 * g.risk_ps.median()))
    P3 = pd.DataFrame(prow); P3.to_csv(HERE + "/x_stop_rounding.csv", index=False, float_format="%.4f")
    # ranges: late FIT minus early FIT (same FIT draws), TEST minus late FIT, TEST minus early FIT
    crow = []
    Cf = bt.C["FIT"]
    for col in ["ext_slip_c_w", "ext_slip_bp_w", "ext_slip_R0_w", "ent_slip_bp_w", "y", "E"]:
        e, l = s[per[0][1]], s[per[1][1]]; t = s[per[3][1]]
        S1, N1 = bt.sums(e, "FIT", col); S2, N2 = bt.sums(l, "FIT", col); pt, dT = bt.mean(t, "TEST", col)
        with np.errstate(invalid="ignore", divide="ignore"):
            de, dl = (Cf @ S1) / (Cf @ N1), (Cf @ S2) / (Cf @ N2)
        pe, pl = S1.sum() / N1.sum(), S2.sum() / N2.sum()
        for lab, pt_, dr in [("FIT 11-20..25 minus FIT before 11-20", pl - pe, dl - de), ("TEST minus FIT 11-20..25", pt - pl, dT - dl),
                             ("TEST minus FIT before 11-20", pt - pe, dT - de)]:
            lo, hi = rng90(dr); crow.append(dict(contrast=lab, metric=col, delta=pt_, lo90=lo, hi90=hi))
    P4 = pd.DataFrame(crow); P4.to_csv(HERE + "/x_stop_rounding_contrasts.csv", index=False, float_format="%.5f")
    CONFIGS.append("[added] stop exit slip before / after the 11-20 stop-rounding change, 3 contrasts")
    # S4: weeks x kind (entry / exit slip, fast-stop share, entry delay)
    wrow = []
    for (wk, kind), g in d.groupby(["week", "kind"]):
        wrow.append(dict(week_of=wk, kind=kind, n=len(g), y=g.y.mean(), liveL=g.liveL_R.mean(), E=g.E.mean(), ent_slip_bp=g.ent_slip_bp_w.mean(),
                         ext_slip_bp=g.ext_slip_bp_w.mean(), ext_slip_c_median=g.ext_slip_c.median(), hold_lt15_pct=100 * (g.hold_min < 15).mean(),
                         hold_median_min=g.hold_min.median(), entry_delay_s_median=g.delay_s.median(), med_w_bps=g.w_bps.median()))
    W2 = pd.DataFrame(wrow); W2.to_csv(HERE + "/x_weeks_kind.csv", index=False, float_format="%.4f")
    # fast-stop share inside the same setups (>= 30 stops each side), TEST-count weights
    g = s[s.window != "GAP"].assign(fast=s.hold_min < 15).groupby(["strategy", "window"]).agg(n=("k", "size"), fast=("fast", "mean")).unstack()
    g = g[(g[("n", "FIT")] >= 30) & (g[("n", "TEST")] >= 30)]
    same = dict(setups=len(g), fast_FIT=float(np.average(g[("fast", "FIT")], weights=g[("n", "TEST")])),
                fast_TEST=float(np.average(g[("fast", "TEST")], weights=g[("n", "TEST")])),
                fast_all_FIT=float((F.hold_min < 15).mean()), fast_all_TEST=float((T.hold_min < 15).mean()))
    CONFIGS.append("[added] fast-stop share inside the same setups")
    dl = d.groupby("window").delay_s.agg(["median", lambda x: x.quantile(0.9)]).round(1)
    return H1, H2, P3, P4, W2, same, dl

# ------------------------------------------------------------------ chart
def chart(d, bt):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    BLUE, ORANGE, INK, SEC, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
    comps = [("ent_slip_R0_w", "Entry fill vs\ndecision close"), ("ent_fee_R0_w", "Entry fees"),
             ("ext_slip_R0_w", "Exit fill vs\nengine fill"), ("ext_fee_R0_w", "Exit fees\n(LR8)"), ("bor_R0_w", "Borrow\n(shorts)"),
             ("y", "TOTAL\n(A1 clip)"), ("liveL_R", "LIVE-L\npredicted")]
    fig, axs = plt.subplots(2, 2, figsize=(13, 8.2), sharey=True)
    for ax, kind in zip(axs.ravel(), ["ALL", "stop", "market", "target"]):
        km = (d.kind == kind) | (kind == "ALL")
        x = np.arange(len(comps)); wd = 0.36
        for j, (win, colr) in enumerate([("FIT", BLUE), ("TEST", ORANGE)]):
            g = d[km & (d.window == win)]
            vals, los, his = [], [], []
            for col, _ in comps:
                p, dr = bt.mean(g, win, col); lo, hi = rng90(dr); vals.append(p); los.append(p - lo); his.append(hi - p)
            xs = x + (j - 0.5) * (wd + 0.03)
            ax.bar(xs, vals, wd, color=colr, label=f"{win} ({len(g):,} trades)", zorder=3, linewidth=0)
            ax.errorbar(xs, vals, yerr=[los, his], fmt="none", ecolor=INK, elinewidth=1, capsize=2, zorder=4)
            for xi, v, h in zip(xs, vals, his):
                if abs(v) >= 0.0005:
                    ax.text(xi, max(v, 0) + h + 0.004, f"{v:.3f}", ha="center", va="bottom", fontsize=7.5, color=INK)
        ax.axhline(0, color=SEC, lw=0.8, zorder=2); ax.axvline(4.5, color=GRID, lw=1.2, zorder=1)
        ax.set_xticks(x); ax.set_xticklabels([c[1] for c in comps], fontsize=8, color=INK)
        ax.set_title({"ALL": "All trades", "stop": "Stop exits", "market": "Market exits (flatten / time stop)",
                      "target": "Target exits"}[kind], fontsize=11, color=INK, loc="left", fontweight="bold")
        ax.grid(axis="y", color=GRID, lw=0.7, zorder=0); ax.set_axisbelow(True)
        for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(GRID); ax.tick_params(colors=SEC, length=0)
        ax.legend(frameon=False, fontsize=8.5, loc="upper left", labelcolor=INK)
    for ax in axs[:, 0]: ax.set_ylabel("cost, R per trade", color=SEC, fontsize=9)
    fig.suptitle("Realised cost per trade by component: FIT (10-14..11-25) vs TEST (12-02..12-31)  |  Live (paper, run 1), costs in",
                 fontsize=12.5, color=INK, x=0.01, ha="left", fontweight="bold")
    fig.text(0.01, 0.012, "Bars = mean R per trade; components clipped at their own FIT 1st / 99th percentile, TOTAL at the frozen A1 bounds. "
             "Whiskers = 90% session-clustered bootstrap range (31 / 21 sessions: somewhat too narrow).\n"
             "Rule change between the windows: ARENA 12-02 (1R halved, one rulebook, seat moves). Educational only \u2014 not financial advice.",
             fontsize=8, color=SEC, ha="left", va="bottom")
    fig.tight_layout(rect=(0, 0.055, 1, 0.96))
    fig.savefig(HERE + "/drift.png", dpi=110, facecolor="white"); plt.close(fig)


def main():
    d = load()
    comp_cols = [f"{c}_{u}" for c in ["ent_slip", "ent_fee", "ext_slip", "ext_fee", "bor", "ent", "ext", "real"] for u in ["R0", "bp", "c"]]
    bnd = freeze_bounds(d, comp_cols + ["w_bps", "ref_price"])
    for c in comp_cols + ["w_bps", "ref_price"]:
        d[c + "_w"] = d[c].clip(*bnd[c])
    d["cell4"] = d.cell3 + "|" + d.group; d["cell5"] = d.cell3 + "|" + d.sideL
    d["as_"] = d.acct + "|" + d.strategy; d["ask"] = d.as_ + "|" + d.kind; d["askw"] = d.ask + "|" + d.wb
    d["sk"] = d.strategy + "|" + d.kind
    sq = d[d.window == "FIT"].spread_bps.quantile([0.25, 0.5, 0.75]).round(1).tolist()
    d["sb"] = pd.cut(d.spread_bps, [-1] + sq + [1e9], labels=[f"1 <= {sq[0]}", f"2 {sq[0]}-{sq[1]}", f"3 {sq[1]}-{sq[2]}", f"4 > {sq[2]}"]).astype(str)
    d["pk"] = d.cell2
    bt = Boot(d)
    cells = json.load(open(HERE + "/../../../primshorts_1126/cells_live.json"))
    if "cells" in cells: cells = cells["cells"]
    out = {}
    A, C = part_a(d, bt, bnd); Bm, M = part_b(d, bt)
    r1, acc, crow, S, D, Fe, slope = part_c(d, bt)
    Dc, W, H = part_d(d, bt)
    # account contrasts saved after part_d so the file has both
    crow.to_csv(HERE + "/c_account_contrasts.csv", index=False, float_format="%.5f")
    Wd, Te, Sh = part_e(d, bt, cells); X = part_added(d, bt)
    H1, H2, P3, P4, W2, same, dl = part_stops(d, bt)
    out["fast_stop_share_same_setups"] = same
    chart(d, bt)
    out["bounds_A1"] = [LO, HI]
    out["component_bounds_FIT_1_99"] = {k: [float(v[0]), float(v[1])] for k, v in bnd.items()}
    out["fee_c_slope_on_inv_shares"] = slope
    out["n_configs"] = len(CONFIGS); out["configs"] = CONFIGS
    json.dump(out, open(HERE + "/drift.json", "w"), indent=1)
    P = lambda t, x: print("\n=== " + t + "\n" + (x.to_string() if hasattr(x, "to_string") else str(x)))
    sm = ["kind", "window", "n", "real_R_A1clip", "liveL_R", "E", "real_R0_raw", "ent_R0_w", "ext_R0_w", "ent_slip_R0_w", "ent_fee_R0_w",
          "ext_slip_R0_w", "ext_fee_R0_w", "bor_R0_w", "clip_lo_pct", "clip_hi_pct", "med_price", "med_w_bps", "med_risk_c", "med_shares"]
    P("a components R", A[sm].round(4))
    P("a bps", A[["kind", "window", "real_bp_w", "real_bp_raw", "real_bp_med", "ent_bp_w", "ext_bp_w", "ent_slip_bp_w", "ent_slip_bp_med", "ent_fee_bp_w", "ext_slip_bp_w", "ext_slip_bp_med", "ext_fee_bp_w", "bor_bp_w"]].round(3))
    P("a cents", A[["kind", "window", "real_c_w", "real_c_raw", "real_c_med", "ent_c_w", "ext_c_w", "ent_slip_c_w", "ent_slip_c_med", "ent_fee_c_w", "ext_slip_c_w", "ext_slip_c_med", "ext_fee_c_w", "bor_c_w"]].round(3))
    P("a contrasts", C.round(4))
    P("b mix", Bm.round(4).T)
    P("b shares", M.round(3))
    P("c risk usd", r1.pivot(index="week", columns="acct", values="med_risk_usd").round(1))
    P("c accounts", acc.round(3).T)
    P("c account contrasts", crow.round(4))
    P("c same setup", S.round(4)); P("c detail", D.round(3)); P("c fees", Fe.round(4)); print("fee slope", slope)
    P("d cuts", Dc[["by", "cell", "n_FIT", "n_TEST", "share_FIT", "share_TEST", "y_FIT", "y_TEST", "y_d", "y_lo90", "y_hi90", "y_t",
                    "ent_R0_w_d", "ext_R0_w_d", "liveL_R_d", "E_FIT", "E_TEST", "E_d", "E_lo90", "E_hi90", "E_t", "med_w_FIT", "med_w_TEST"]].round(4))
    P("d weeks", W.round(4)); P("d holiday", H.round(4))
    P("e width", Wd.round(3).T); P("e term", Te.round(5)); P("e shape", Sh.round(4)); P("x holdtr", X.round(4))
    P("x hold", H1.round(4)); P("x hold reweight", H2.round(4)); P("x stop rounding", P3.round(3).T); P("x rounding contrasts", P4.round(4))
    P("x weeks kind", W2.round(3)); print(same); print(dl)
    print("configs", len(CONFIGS))


if __name__ == "__main__":
    main()
