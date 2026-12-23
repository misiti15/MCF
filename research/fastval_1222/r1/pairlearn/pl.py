"""pairlearn library: paired-error correction layer on top of the Session replay. Educational only - not financial
advice. Research only."""
import os, sys, glob, sqlite3, json
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.abspath(HERE + "/../../baseline")
sys.path.insert(0, B)
import score_method as SM

NY = "America/New_York"
J = os.path.abspath(HERE + "/../../../prim")
COVER = pd.read_csv(B + "/tools/replay_aslive_cover.csv")
CAL = SM.setups_for("calibration")
HOLD = SM.setups_for("holdout")
BASE24 = set(CAL) | set(HOLD)
LATCH_WHY = ("setup daily loss limit",)
HALT_WHY = ("halted",)


def _t(s):
    return SM._utc(s)


def load():
    P = pd.read_parquet(HERE + "/data/replay_trades_all.parquet")
    W = pd.read_parquet(HERE + "/data/replay_whatif_all.parquet")
    for d in (P, W):
        d["entry_utc"] = _t(d.entry_time)
        d["exit_utc"] = _t(d.exit_time)
        d["date"] = d.entry_utc.dt.tz_convert(NY).dt.strftime("%Y-%m-%d")
    W["skip_why"] = W.skip_why.fillna("")
    return P, W


def journal():
    """Live journal (run 1) signals + trades of every account in the cover window, EXCLUDING the hold-out setups."""
    f = HERE + "/data/journal_ctx.parquet"
    if os.path.exists(f):
        return pd.read_parquet(f), pd.read_parquet(HERE + "/data/journal_ctx_trades.parquet")
    S, T = [], []
    for db in sorted(glob.glob(J + "/*.db")):
        acc = "primary" if os.path.basename(db) == "journal.db" else os.path.basename(db)[9:-3]
        c = sqlite3.connect(db)
        s = pd.read_sql("select day, ts, symbol, strategy, side, status, reason from signals where run_id=1 "
                        "and day>='2026-11-17' and day<='2026-12-17'", c)
        t = pd.read_sql("select date, entry_time, symbol, strategy, side from trades where run_id=1 "
                        "and date>='2026-11-17' and date<='2026-12-17'", c)
        s["account"] = acc; t["account"] = acc
        S.append(s); T.append(t)
    S = pd.concat(S, ignore_index=True); T = pd.concat(T, ignore_index=True)
    S = S[~S.strategy.isin(HOLD)]; T = T[~T.strategy.isin(HOLD)]
    S.to_parquet(f); T.to_parquet(HERE + "/data/journal_ctx_trades.parquet")
    return S, T


# ------------------------------------------------------------------------------------------------------- features
FEATS_NUM = ["spread_bps", "stop_bps", "logpx", "minute", "hold_min", "mfe_r", "mae_r", "crowd", "is_whatif", "side",
             "r_pred"]


def features(D, P_all=None):
    X = pd.DataFrame(index=D.index)
    X["spread_bps"] = pd.to_numeric(D.get("spread_bps"), errors="coerce")
    X["stop_bps"] = (D.entry - D.stop).abs() / D.entry * 1e4
    X["logpx"] = np.log(D.entry.clip(lower=0.5))
    lt = D.entry_utc.dt.tz_convert(NY)
    X["minute"] = lt.dt.hour * 60 + lt.dt.minute - 570
    X["hold_min"] = (D.exit_utc - D.entry_utc).dt.total_seconds() / 60
    X["mfe_r"] = pd.to_numeric(D.mfe_r, errors="coerce")
    X["mae_r"] = pd.to_numeric(D.mae_r, errors="coerce")
    X["is_whatif"] = (D.src == "whatif").astype(float)
    X["side"] = D.side.astype(float)
    X["r_pred"] = D.r.astype(float)
    if P_all is not None:
        k = P_all.account + "|" + P_all.entry_utc.dt.floor("min").astype(str)
        cnt = k.value_counts()
        X["crowd"] = (D.account + "|" + D.entry_utc.dt.floor("min").astype(str)).map(cnt).fillna(1).values
    else:
        X["crowd"] = 1.0
    for er in ["stop", "target", "flatten", "eod", "timestop", "spy_exit"]:
        X["ex_" + er] = (D.exit_reason.astype(str).str.replace("scaled+", "", regex=False) == er).astype(float)
    return X


def pairs(L, D, setups):
    """Matched (live idx, pred idx) using the scorer's rule, restricted to setups."""
    l = L[L.setup.isin(setups)].copy(); d = D[D.setup.isin(setups)].copy()
    return SM._match(l, d)


def live():
    L = SM.load_live()
    return L


def pair_table(L, P, W, setups):
    """Calibration pairs: live lot <-> replay trade (first), then remaining live lots <-> replay what-if."""
    l = L[L.setup.isin(setups)]
    l = l[SM._cover_mask(l, COVER)].reset_index(drop=True)
    p = P[P.setup.isin(setups)]; p = p[SM._cover_mask(p, COVER)].reset_index(drop=True)
    w = W[W.setup.isin(setups)]; w = w[SM._cover_mask(w, COVER)].reset_index(drop=True)
    pr = SM._match(l, p)
    used = {a for a, _ in pr}
    rest = l[~l.index.isin(used)]
    pr2 = SM._match(rest, w)
    a = p.loc[[j for _, j in pr]].copy(); a["live_r"] = l.loc[[i for i, _ in pr], "r"].values
    b = w.loc[[j for _, j in pr2]].copy(); b["live_r"] = l.loc[[i for i, _ in pr2], "r"].values
    a["live_idx"] = [i for i, _ in pr]; b["live_idx"] = [i for i, _ in pr2]
    out = pd.concat([a, b], ignore_index=True)
    out["gap"] = out.r - out.live_r
    return out


# ------------------------------------------------------------------------------------------- correction pipeline
def norm_why(s):
    return s.fillna("").str.lower()


def etb_tables(S, T):
    s = S[norm_why(S.reason).str.contains("shortable|split-tape", regex=True) & (S.side == -1)]
    etb_days = set(zip(s.symbol, s.day.astype(str).str[:10]))
    t = T[T.side == -1].copy()
    t["utc"] = _t(t.entry_time); t["d"] = t.date.astype(str).str[:10]
    short_days = set(zip(t.symbol, t.d))
    short_times = {k: np.sort(g.utc.values.astype("datetime64[ns]").astype(np.int64)) for k, g in t.groupby(["symbol", "d"])}
    return etb_days, short_days, short_times


def halt_times(S):
    s = S[norm_why(S.reason).eq("halted")].copy()
    s["utc"] = _t(s.ts)
    return s.groupby(["account", s.day.astype(str).str[:10]]).utc.min().to_dict()


def latch_active(acc, day):
    return acc == "primary" or day >= "2026-12-02"


def run(P, W, S, T, cfg, gap_const):
    """Apply the correction layer. cfg keys: A (bool), B in {0,1,2}, C in {0,1,2}, H in {0,1}. Returns lots table."""
    D = P.copy(); D["kind"] = "trade"
    cand = W.copy(); cand["kind"] = "whatif"
    m = 0.005 if cfg.get("A", True) else 0.0
    g = gap_const if cfg.get("A", True) else 0.0
    D["r_corr"] = D.r - g - m
    cand["r_corr"] = cand.r - g - m          # A1: one constant for both sources (chosen on LOSO)
    why = norm_why(cand.skip_why)
    add = []
    # ---- B: shortability lookup
    if cfg.get("B", 0) >= 1:
        etb_days, short_days, short_times = etb_tables(S, T)
        k = list(zip(D.symbol, D.date))
        bad = np.array([(kk in etb_days) and (kk not in short_days) for kk in k]) & (D.side.values == -1)
        D = D[~bad]
        if cfg["B"] == 2:
            c = cand[why.str.contains("shortable") & (cand.side == -1)]
            ok = []
            for i, r in c.iterrows():
                st = short_times.get((r.symbol, r.date))
                ok.append(st is not None and np.min(np.abs(st - r.entry_utc.value)) <= 30 * 60e9)
            add.append(c[np.array(ok, bool)])
    # ---- H: account halt from the journal
    if cfg.get("H", 0) == 1:
        ht = halt_times(S)
        hv = np.array([ht.get((a, d), pd.Timestamp.max.tz_localize("UTC")) for a, d in zip(D.account, D.date)])
        D = D[~(D.entry_utc.values >= pd.to_datetime(hv, utc=True).values)]
        c = cand[why.eq("halted")]
        hc = pd.to_datetime(np.array([ht.get((a, d), pd.Timestamp.max.tz_localize("UTC")) for a, d in zip(c.account, c.date)]), utc=True)
        add.append(c[c.entry_utc.values < hc.values])
    if cfg.get("H", 0) == 2:   # post-hoc (disclosed): one-way, drop lots after the journal halt time, no re-admission
        ht = halt_times(S)
        hv = np.array([ht.get((a, d), pd.Timestamp.max.tz_localize("UTC")) for a, d in zip(D.account, D.date)])
        D = D[~(D.entry_utc.values >= pd.to_datetime(hv, utc=True).values)]
    if add:
        D = pd.concat([D] + add, ignore_index=False)
    # ---- C: per-setup -2R latch re-simulated on corrected R
    if cfg.get("C", 0) >= 1:
        lc = cand[why.str.startswith("setup daily loss limit")]
        if cfg["C"] == 3:   # post-hoc (disclosed): keep the replay's own latch (bar-path open marks), only add latching
            lc = lc.iloc[0:0]
        if cfg.get("H", 0) == 1:
            hc = pd.to_datetime(np.array([ht.get((a, d), pd.Timestamp.max.tz_localize("UTC")) for a, d in zip(lc.account, lc.date)]), utc=True)
            lc = lc[lc.entry_utc.values < hc.values]
        pool = pd.concat([D, lc], ignore_index=True)
        keep = np.ones(len(pool), bool)
        en = pool.entry_utc.values.astype("datetime64[ns]").astype(np.int64)
        ex = pool.exit_utc.values.astype("datetime64[ns]").astype(np.int64)
        rr = pool.r_corr.fillna(0).values
        for (acc, day, st), idx in pool.groupby(["account", "date", "setup"]).indices.items():
            if not latch_active(acc, day):
                continue   # latch off there: replay logged no latch skips, keep everything
            idx = idx[np.argsort(en[idx], kind="stable")]
            acc_ix = []
            for i in idx:
                t = en[i]
                closed = sum(rr[j] for j in acc_ix if ex[j] <= t)
                mark = closed
                if cfg["C"] in (2,):
                    for j in acc_ix:
                        if ex[j] > t and ex[j] > en[j]:
                            mark += rr[j] * (t - en[j]) / (ex[j] - en[j])
                if mark <= -2.0:
                    keep[i] = False
                else:
                    acc_ix.append(i)
        D = pool[keep]
    return D
