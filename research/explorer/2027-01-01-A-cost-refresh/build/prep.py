"""A22 cost refresh - builder. Faithful copy of research/primshorts_1126/calib_live.py prep() / fit() / predict_R() / tab()
reading the A22 pack, for ALL dates, with a window label (FIT / GAP / TEST), the frozen LIVE-L prediction (liveL_R) and a
step-by-step drop log (AMENDMENTS A9). Formulas are unchanged; the only additions are bookkeeping columns.
Live = paper, run 1. Research only. Usage:
  python prep.py [PACK_DIR] [CELLS_JSON]      -> PACK_DIR/scored.parquet (kept trades), PACK_DIR/scored_all.parquet (all
  trades + drop reason, cost columns wherever computable, for the A9 bound run), build/drops.csv, build/rows.csv
Prints row counts only - no cost / error statistic of GAP or TEST. Educational only - not financial advice."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(HERE + "/../../../..")
sys.path.insert(0, ROOT)
from mcf.research.gates import tod_cost_mult  # noqa: E402
PACK = "/tmp/claude-0/-home-user-MCF/2d099b3b-c492-519d-ae2f-4a83d6a91648/scratchpad/pack"
CELLS = ROOT + "/research/primshorts_1126/cells_live.json"
BORROW = 1.2e-4
PB = [5, 10, 20, 50, 100, 1e9]; PBL = ["5-10", "10-20", "20-50", "50-100", "100+"]
WB = [0, 50, 100, 200, 1e9]; WBL = ["<50", "50-100", "100-200", "200+"]
TB = [0, 1030, 1200, 1400, 2400]; TBL = ["<1030", "1030-1200", "1200-1400", ">=1400"]
KIND = {"stop": "stop", "target": "target", "flatten": "market", "timestop": "market", "spy_exit": "market"}
FIT_END, GAP0, GAP1, TEST0, TEST1 = "2026-11-25", "2026-11-27", "2026-12-01", "2026-12-02", "2026-12-31"
STEPS = ["no_ref_price", "no_bar_time", "multi_part", "unmapped_exit_reason", "fill_vs_ref_gt_2pct", "price_lt_5",
         "no_exit_bar", "risk_le_0", "bad_exit_bar", "moved_stop"]
OUTCOME_STEPS = ["fill_vs_ref_gt_2pct", "no_exit_bar", "bad_exit_bar", "moved_stop"]


def pbucket(p): return pd.cut(np.asarray(p, float), PB, labels=PBL, right=False).astype(str)
def wbucket(w): return pd.cut(np.asarray(w, float), WB, labels=WBL, right=False).astype(str)


def window(d):
    d = pd.Series(d).astype(str)
    return np.where(d <= FIT_END, "FIT", np.where((d >= GAP0) & (d <= GAP1), "GAP",
                    np.where((d >= TEST0) & (d <= TEST1), "TEST", "NONE")))


def add_costs(t):
    """cost columns exactly as calib_live.prep(); rows where an input is missing get NaN (they are dropped rows)."""
    t = t.copy()
    bt = pd.to_numeric(t.bar_time, errors="coerce"); m = (bt // 100) * 60 + bt % 100 + 1
    t["tod"] = (m // 60) * 100 + m % 60
    t["risk_ps"] = (t.ref_price - t.stop).abs()
    p, s, sh = t.ref_price, t.side, t.shares.abs()
    eng = np.where(s > 0, np.minimum(t.x_open, t.stop), np.maximum(t.x_open, t.stop))
    eng = np.where(np.isnan(t.x_open), t.stop, eng)
    xslip = np.where(t.kind == "stop", s * (eng - t.exit), np.where(t.kind == "market", s * (t.x_open - t.exit), 0.0))
    t["ent_ps"] = s * (t.entry - p) + t.lr8_entry_usd / sh
    t["ext_ps"] = xslip + (t.lr8_usd - t.lr8_entry_usd) / sh
    t["real_ps"] = t.ent_ps + t.ext_ps + np.where(s < 0, BORROW * p, 0.0)
    xpx = np.where(t.kind == "target", t.target, np.where(t.kind == "stop", t.stop, t.x_open))
    tod = t.tod.to_numpy(float)
    mult = np.full(len(t), np.nan); ok = ~np.isnan(tod)
    mult[ok] = tod_cost_mult(tod[ok].astype(int))
    ec = (0.01 + p * 1e-4) * mult
    xc = np.where(t.kind == "target", 0.0, 0.01 + xpx * 1e-4) + np.where(t.kind == "stop", 0.02, 0.0)
    t["res_ps"] = ec + xc + np.where(s < 0, BORROW * p, 0.0)
    rk = t.risk_ps.where(t.risk_ps > 0)
    t["w_bps"] = rk / p * 1e4
    t["pb"] = pbucket(p); t["wb"] = wbucket(t.w_bps)
    t["tb"] = pd.cut(t.tod, TB, labels=TBL, right=False).astype(str)
    t["real_R"] = t.real_ps / rk; t["res_R"] = t.res_ps / rk
    t["ent_R"] = t.ent_ps / rk; t["ext_R"] = t.ext_ps / rk
    return t


def build(pack=PACK):
    """-> (all rows with `drop` = first failing prep() step or '', and one f_<step> flag per filter)."""
    t = pd.read_parquet(pack + "/live.parquet")
    x = pd.read_parquet(pack + "/exitbars.parquet")
    ndup_x = int(x.k.duplicated().sum()); ndup_t = int(t.k.duplicated().sum())
    t = t.drop_duplicates("k").merge(x.drop_duplicates("k"), on="k", how="left")
    t["kind"] = t.exit_reason.map(KIND)
    t["window"] = window(t.date)
    t["group"] = np.where(t.account == "graveyard", "Graveyard", "Testing")
    t = add_costs(t)
    s = t.side; sm = t.kind.isin(["stop", "market"])
    f = {"no_ref_price": t.ref_price.isna(), "no_bar_time": t.bar_time.isna(), "multi_part": t.multi_part.astype(bool),
         "unmapped_exit_reason": t.kind.isna(),
         "fill_vs_ref_gt_2pct": ~((t.entry - t.ref_price).abs() / t.ref_price <= 0.02),
         "price_lt_5": ~(t.ref_price >= 5),
         "no_exit_bar": sm & t.x_open.isna(),
         "risk_le_0": ~(t.risk_ps > 0),
         "bad_exit_bar": sm & ((t.x_open / t.exit - 1).abs() > 0.10),
         "moved_stop": (t.kind == "stop") & (s * (t.stop - t.exit) < -0.25 * t.risk_ps)}
    t["drop"] = ""
    for st in STEPS:
        t[f"f_{st}"] = f[st].to_numpy()
        t.loc[(t["drop"] == "") & f[st], "drop"] = st
    t.attrs = {}
    return t, ndup_t, ndup_x


def prep(pack=PACK):
    """the calib_live.prep() result (kept trades, all dates)."""
    t, _, _ = build(pack)
    t = t[t["drop"] == ""].copy()
    t["tod"] = t.tod.astype(int)
    print("live trades", "-> used", len(t), "dates", t.date.min(), t.date.max())
    return t


def fit(t):
    w = t.copy()
    lo, hi = w.real_R.quantile([0.01, 0.99]); w["y"] = w.real_R.clip(lo, hi)
    cells = {}
    def ols(g):
        X = np.c_[1.0 / g.w_bps.to_numpy(), np.ones(len(g))]
        a, b = np.linalg.lstsq(X, g.y.to_numpy(), rcond=None)[0]
        return [float(a), float(b), int(len(g))]
    for k, g in w.groupby("kind"):
        cells[f"*|{k}"] = ols(g)
    for (pb, k), g in w.groupby(["pb", "kind"]):
        if len(g) >= 50:
            cells[f"{pb}|{k}"] = ols(g)
    return cells


def predict_R(cells, price, risk, kind, side=None):
    """cost in R for arrays (kind strings stop/market/target). Borrow (1.2 bp shorts) is inside the fit (live side)."""
    price = np.asarray(price, float); risk = np.asarray(risk, float); kind = np.asarray(kind).astype(str)
    pb = pbucket(price); w = risk / price * 1e4
    ab = np.array([cells.get(f"{a}|{k}", cells[f"*|{k}"])[:2] for a, k in zip(pb, kind)])
    return ab[:, 0] / w + ab[:, 1]


def tab(g):
    """calib_live.tab() unchanged (own-group 1 / 99 clip = PREREG original; the A1 frozen-bound version is the tracks')."""
    lo, hi = g.real_R.quantile([0.01, 0.99]); rw = g.real_R.clip(lo, hi)
    return pd.Series({"n": len(g), "live_R": rw.mean(), "lr8res_R": g.res_R.mean(), "liveL_R": g.cal_R.mean(),
                      "err_lr8": g.res_R.mean() - rw.mean(), "err_liveL": g.cal_R.mean() - rw.mean(),
                      "live_bps": (g.real_ps / g.ref_price * 1e4).mean(), "lr8_bps": (g.res_ps / g.ref_price * 1e4).mean(),
                      "entry_slip_R": g.ent_R.mean(), "med_w_bps": g.w_bps.median()})


def drops_table(t):
    rows = []
    for win in ["FIT", "GAP", "TEST"]:
        for grp in ["ALL", "Testing", "Graveyard"]:
            g = t[(t.window == win) & ((t.group == grp) | (grp == "ALL"))]
            left = len(g); raw = left
            rows.append(dict(window=win, group=grp, step="raw", dropped=0, pct_of_prev=0.0, remaining=left,
                             pct_of_raw=0.0, base="", base_n=left, pct_of_base=0.0))
            alive = g["drop"].notna()
            for st in STEPS:
                live = g[alive]
                d = int((live["drop"] == st).sum())
                # natural base: the trades the filter can act on (stop/market exits, or stops)
                if st in ("no_exit_bar", "bad_exit_bar"): base, bn = "stop+market exits", int(live.kind.isin(["stop", "market"]).sum())
                elif st == "moved_stop": base, bn = "stop exits", int((live.kind == "stop").sum())
                else: base, bn = "all remaining", len(live)
                rows.append(dict(window=win, group=grp, step=st, dropped=d, pct_of_prev=100 * d / left if left else 0.0,
                                 remaining=left - d, pct_of_raw=100 * d / raw if raw else 0.0, base=base, base_n=bn,
                                 pct_of_base=100 * d / bn if bn else 0.0))
                alive = alive & (g["drop"] != st); left -= d
            rows.append(dict(window=win, group=grp, step="USED", dropped=raw - left, pct_of_prev=0.0, remaining=left,
                             pct_of_raw=100 * (raw - left) / raw if raw else 0.0, base="", base_n=raw,
                             pct_of_base=100 * left / raw if raw else 0.0))
    return pd.DataFrame(rows).round(3)


COLS = ["k", "date", "window", "account", "group", "strategy", "symbol", "side", "kind", "exit_reason", "ref_price", "entry",
        "stop", "target", "exit", "shares", "risk_ps", "w_bps", "pb", "wb", "tb", "tod", "bar_time", "spread_bps",
        "x_open", "x_high", "x_low", "x_close", "lr8_usd", "lr8_entry_usd", "ent_ps", "ext_ps", "real_ps", "res_ps",
        "real_R", "res_R", "ent_R", "ext_R", "liveL_R", "r", "r_multiple", "entry_time", "exit_time"]

if __name__ == "__main__":
    pack = sys.argv[1] if len(sys.argv) > 1 else PACK
    cells = json.load(open(sys.argv[2] if len(sys.argv) > 2 else CELLS))
    a, ndt, ndx = build(pack)
    ok = a.ref_price.notna() & a.kind.notna() & (a.risk_ps > 0)
    a["liveL_R"] = np.nan
    a.loc[ok, "liveL_R"] = predict_R(cells, a.ref_price[ok], a.risk_ps[ok], a.kind[ok])
    a.to_parquet(pack + "/scored_all.parquet", index=False)
    t = a[a["drop"] == ""].copy(); t["tod"] = t.tod.astype(int)
    assert t[["real_R", "res_R", "liveL_R", "w_bps"]].notna().all().all()
    t[COLS].to_parquet(pack + "/scored.parquet", index=False)
    d = drops_table(a); d.to_csv(HERE + "/drops.csv", index=False)
    print("duplicate k: live", ndt, "exitbars", ndx)
    print("raw", len(a), "used", len(t)); print(a.groupby("window").size().to_string()); print(t.groupby("window").size().to_string())
    r = t.groupby(["window", "account", "kind"]).size().unstack(fill_value=0); r["all"] = r.sum(axis=1)
    r.to_csv(HERE + "/rows.csv"); print(r.to_string())
    pd.set_option("display.width", 250)
    print(d[d.group == "ALL"].to_string())
