"""B17 an2 (POST HOC, Live, description only): is avg R after costs comparable between setups with different stops?
Live lots 2026-10-06..12-24, LR8 basis for every row, copies of one signal in several accounts within 5 minutes = one lot.
env AN2_LIVE = folder <account>/journal.db (read-only copies of origin/mcf-data*), B16_DATA. Educational only - not financial advice."""
import os, pickle, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import spearmanr
HERE = Path(__file__).resolve(); ROOT = HERE.parents[4]; RES = HERE.parents[1] / "results"; sys.path.insert(0, str(ROOT))
from mcf.config import load_config
from mcf.costs import cost_r_lr8
from mcf.analytics.robust import day_t
LIVE = Path(os.environ["AN2_LIVE"]); D = Path(os.environ["B16_DATA"]); G = np.random.default_rng(17)
AC = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen"]
rho = lambda a, b: float(spearmanr(a, b, nan_policy="omit")[0]) if len(a) > 4 else np.nan

def atr_table():
    m = pickle.load(open(D / "meta_new.pkl", "rb")); A = np.load(D / "cube_new.npy", mmap_mode="r"); i0 = m["days"].index("2026-08-20"); days = m["days"][i0:]; out = {}
    for i, s in enumerate(m["sym"]):
        x = np.array(A[i][:4, i0:], float)
        with np.errstate(all="ignore"): h, l = pd.DataFrame(x[1]).max(axis=1).to_numpy(), pd.DataFrame(x[2]).min(axis=1).to_numpy()
        c = pd.DataFrame(x[3]).ffill(axis=1).iloc[:, -1].ffill(); pc = c.shift(1).to_numpy(); tr = np.fmax(h, pc) - np.fmin(l, pc); tr[np.abs(x[0][:, 0] / pc - 1) > .4] = np.nan
        out[s] = pd.Series(tr).rolling(20, min_periods=15).mean().shift(1).to_numpy() / pc * 1e4
    return pd.DataFrame(out, index=days).stack().rename("atr_bp")

def load(accts):
    cfg = load_config(); o = []
    for a in accts:
        c = sqlite3.connect(f"file:{LIVE}/{a}/journal.db?mode=ro", uri=True); q = pd.read_sql("select * from trades where run_id=1 and exit_time is not null", c); c.close(); q["date"] = q.date.str[:10]; q["r"] = cost_r_lr8(q, cfg).astype(float); q["account"] = a; o.append(q)
    t = pd.concat(o, ignore_index=True); t = t[(t.date >= "2026-10-06") & (t.date <= "2026-12-24")]; w = (t.entry - t.stop) * t.side; t["stop_bp"] = w / t.entry * 1e4; n0 = len(t); t = t[(t.stop_bp > 1) & t.r.notna()].copy(); print("rows", n0, "dropped (no usable stop or R)", n0 - len(t))
    t["gross"] = t.pnl / ((t.entry - t.stop).abs() * t.shares.abs()); t["cost"] = t.gross - t.r; t["bp"] = t.r * t.stop_bp; t["gbp"] = t.gross * t.stop_bp
    e = pd.to_datetime(t.entry_time, utc=True, format="mixed"); t["sec"] = e.dt.hour * 3600 + e.dt.minute * 60 + e.dt.second; t = t.sort_values(["strategy", "date", "symbol", "side", "sec"]).reset_index(drop=True)
    g = np.zeros(len(t), int); n = -1; prev = None; t0 = 0; acc = set()                      # B12/B13 rule once()
    for i, (k, s, a) in enumerate(zip(zip(t.strategy, t.date, t.symbol, t.side), t.sec, t.account)):
        if k != prev or s - t0 > 300 or a in acc: n += 1; prev, t0, acc = k, s, set()
        acc.add(a); g[i] = n
    num = ["r", "gross", "cost", "bp", "gbp", "stop_bp"]; u = t.groupby(g).first(); u[num] = t.groupby(g)[num].mean(); u = u.merge(AT.reset_index().set_axis(["date", "symbol", "atr_bp"], axis=1), on=["date", "symbol"], how="left"); u["stop_atr"] = u.stop_bp / u.atr_bp; u["matr"] = u.bp / u.atr_bp; print("lots", len(u), "ATR known", round(u.atr_bp.notna().mean(), 3)); return u

def per_setup(u):
    R = []
    for s, x in u.groupby("strategy"):
        d = x.groupby("date").r.agg(["sum", "size", "mean"])
        if len(x) < 30 or len(d) < 15: continue
        b = d["sum"].idxmax(); w = x[x.date != b]; tot = x.r.sum(); a = x[x.atr_bp.notna()]; ok = len(a) >= .5 * len(x)
        R.append(dict(setup=s, side="long" if x.side.mean() > 0 else "short", n=len(x), days=len(d), stop_bp=x.stop_bp.median(), stop_atr=a.stop_atr.median() if ok else np.nan, atr_cover=len(a) / len(x), avgR=x.r.mean(), grossR=x.gross.mean(), costR=x.cost.mean(), net_bp=x.bp.mean(), gross_bp=x.gbp.mean(), cost_bp=(x.gbp - x.bp).mean(), net_atr=a.matr.mean() if ok else np.nan, day_t=day_t(d["mean"]), day_t_bp=day_t(x.groupby("date").bp.mean()),
                      wo_best=w.r.mean(), wo_best_bp=w.bp.mean(), wo_best_atr=w.matr.mean() if ok else np.nan, best_share=d["sum"].max() / tot if tot > 0 else np.nan, last10=d["sum"].iloc[-10:].sum()))
    return pd.DataFrame(R)

def stats(p, lab):
    """rank link of avg R with stop width; what it would be if net bp had nothing to do with width (bp shuffled between setups of the same sign)"""
    O = []
    for w, q in (("stop_bp", "net_bp"), ("stop_atr", "net_atr")):
        z = p[p[w].notna()]
        for nm, m in (("all", z.avgR == z.avgR), ("losers", z.avgR < 0), ("winners", z.avgR > 0)):
            v = z[m]; S, B = v[w].to_numpy(), v[q].to_numpy(); eff = B / v.avgR.to_numpy()
            nul = np.array([rho(G.permutation(B) / S, S) for _ in range(1000)]); bt = np.array([rho(v.avgR.to_numpy()[i], S[i]) for i in G.integers(0, len(v), (1000, len(v)))]); r = rho(v.avgR, S)
            k = np.abs(B) > 0; X = np.log(S[k]); Y = np.log(np.abs(B[k])); sl = np.polyfit(X, Y, 1)[0]; bs = [np.polyfit(X[i], Y[i], 1)[0] for i in G.integers(0, len(X), (1000, len(X)))]
            O.append(dict(group=lab, width=w, who=nm, setups=len(v), rho_avgR_width=r, lo=np.nanpercentile(bt, 2.5), hi=np.nanpercentile(bt, 97.5), rho_if_move_unrelated=nul.mean(), null_lo=np.percentile(nul, 2.5), null_hi=np.percentile(nul, 97.5), rho_move_width=rho(B, S), rho_absR_width=rho(v.avgR.abs(), S), rho_grossR_width=rho(v.grossR, S), rho_costR_width=rho(v.costR, S), rho_costbp_width=rho(v.cost_bp, v.stop_bp), slope_log_absmove_on_width=np.nan if nm == "all" else sl, slope_lo=np.nan if nm == "all" else np.percentile(bs, 2.5), slope_hi=np.nan if nm == "all" else np.percentile(bs, 97.5)))
    return pd.DataFrame(O)

if __name__ == "__main__":
    pd.set_option("display.width", 250, "display.max_columns", 60, "display.max_rows", 300, "display.max_colwidth", 45); AT = atr_table(); AT = AT[AT.notna()]
    u = load(AC); u.to_parquet(LIVE / "an2_lots.parquet"); p = per_setup(u); g = load(["graveyard"]); pg = per_setup(g)
    print("setups", len(p), "losers", (p.avgR < 0).sum(), "graveyard", len(pg)); T = pd.concat([stats(p, "arena"), stats(pg, "graveyard")]); T.to_csv(RES / "an2_links.csv", index=False, float_format="%.4f"); print(T.round(3).T.to_string())
    # width thirds
    p["third"] = pd.qcut(p.stop_bp, 3, labels=["tight", "middle", "wide"]); H = p.groupby("third", observed=True).agg(setups=("n", "size"), lots=("n", "sum"), stop_bp=("stop_bp", "median"), stop_atr=("stop_atr", "median"), avgR=("avgR", "mean"), sd_avgR=("avgR", "std"), grossR=("grossR", "mean"), costR=("costR", "mean"), net_bp=("net_bp", "mean"), sd_bp=("net_bp", "std"), cost_bp=("cost_bp", "mean"), losers=("avgR", lambda x: (x < 0).sum()), wo_best=("wo_best", "mean"), at_line=("wo_best", lambda x: (x <= -.10).sum())).reset_index(); H.to_csv(RES / "an2_thirds.csv", index=False, float_format="%.4f"); print(H.round(3).to_string())
    u["w"] = pd.cut(u.stop_atr, [0, .2, .3, .4, .6, .8, 1.2, 9]); u["wb"] = pd.qcut(u.stop_bp, 6); L = []
    for k in ("w", "wb"):
        for b, x in u.groupby(k, observed=True): d = x.groupby("date").r.agg(["mean", "sum", "size"]); i = d["sum"].idxmax(); L.append(dict(by="daily ATR" if k == "w" else "bp", bin=str(b), n=len(x), days=len(d), setups=x.strategy.nunique(), avgR=x.r.mean(), day_t=day_t(d["mean"]), wo_best=x[x.date != i].r.mean(), best_share=d["sum"].max() / x.r.sum() if x.r.sum() > 0 else np.nan, grossR=x.gross.mean(), costR=x.cost.mean(), net_bp=x.bp.mean(), gross_bp=x.gbp.mean(), cost_bp=(x.gbp - x.bp).mean()))
    L = pd.DataFrame(L); L.to_csv(RES / "an2_lot_bins.csv", index=False, float_format="%.4f"); print(L.round(3).to_string())
    # ordering
    for a in ("avgR", "net_bp", "net_atr", "wo_best", "wo_best_bp"): p["rk_" + a] = p[a].rank(ascending=False)
    N = len(p); d = (p.rk_avgR - p.rk_net_bp); print("rank corr R vs bp", rho(p.avgR, p.net_bp), "R vs ATR units", rho(p.avgR, p.net_atr), "| within losers", rho(p[p.avgR < 0].avgR, p[p.avgR < 0].net_bp), rho(p[p.avgR < 0].avgR, p[p.avgR < 0].net_atr), "winners", rho(p[p.avgR > 0].avgR, p[p.avgR > 0].net_bp), "| median |shift|", d.abs().median(), "max", d.abs().max(), "moved 10+", (d.abs() >= 10).sum(), "20+", (d.abs() >= 20).sum(), "of", N, "| sign differs", (np.sign(p.avgR) != np.sign(p.net_bp)).sum())
    for k in (10, 30): print("top", k, "shared", len(set(p.nlargest(k, "avgR").setup) & set(p.nlargest(k, "net_bp").setup)), "bottom", k, "shared", len(set(p.nsmallest(k, "avgR").setup) & set(p.nsmallest(k, "net_bp").setup)))
    # the -0.10 line at one common width: the study's price part is about zero, so the same bp result is re-read at the median setup width
    cb, ca = p.stop_bp.median(), p.stop_atr.median(); p["wo_common_bp"] = p.wo_best_bp / cb; p["wo_common_atr"] = p.wo_best_atr / ca; print("common width", cb, ca)
    for c in ("wo_common_bp", "wo_common_atr"):
        q = p[p[c].notna()]; a, b = q.wo_best <= -.10, q[c] <= -.10; full = (q.days >= 20) & (q.n >= 150); print(c, "setups", len(q), "at/below line in R", a.sum(), "in common width", b.sum(), "both", (a & b).sum(), "only R (tight stop puts it in)", (a & ~b).sum(), "only common (wide stop keeps it out)", (~a & b).sum(), "| with >=20 days and >=150 lots:", full.sum(), (a & full).sum(), (b & full).sum(), "only R", (a & ~b & full).sum(), "only common", (~a & b & full).sum(), "| of these last10<=0:", (a & ~b & full & (q.last10 <= 0)).sum(), (~a & b & full & (q.last10 <= 0)).sum()); print(q[(a != b)][["setup", "n", "days", "stop_bp", "stop_atr", "wo_best", c, "day_t", "last10"]].round(3).sort_values("stop_bp").to_string())
    near = p.wo_best.between(-.15, -.05); print("within 0.05 of the line", near.sum(), "of", N)
    p["zero_edge_R"] = -p.costR; print("setups whose own LR8 cost alone is >= .10R", (p.costR >= .1).sum(), ">= .05R", (p.costR >= .05).sum(), "corr", rho(p.costR, p.stop_bp), "cost R quantiles", p.costR.quantile([.05, .25, .5, .75, .95]).round(3).tolist())
    # split halves: which ordering repeats? odd against even sessions
    dd = sorted(u.date.unique()); od = set(dd[::2]); v = u[u.strategy.isin(p.setup)]; A, B = (v[v.date.isin(od) == z].groupby("strategy")[["r", "bp", "matr", "stop_bp"]].mean() for z in (True, False)); print("odd-even repeat", {c: round(rho(A[c], B[c].reindex(A.index)), 3) for c in ("r", "bp", "matr")}, "first-second half", end=" "); h = dd[len(dd) // 2]; A, B = v[v.date < h], v[v.date >= h]; A, B = A.groupby("strategy")[["r", "bp", "matr"]].mean(), B.groupby("strategy")[["r", "bp", "matr"]].mean(); k = A.index.intersection(B.index); print(len(k), {c: round(rho(A.loc[k, c], B.loc[k, c]), 3) for c in ("r", "bp", "matr")})
    # against random entries of the study
    for f in ("main", "recent"): z = pd.read_csv(RES / f"{f}.csv"); z = z[(z.c < 2) & (z.exit == "H")]; print(f, z.groupby("stop")[["grossR", "costR", "netR"]].mean().round(3).to_dict())
    k = np.array([[1 / .25, 1 / .5, 1.]]).ravel(); m = pd.read_csv(RES / "main.csv"); y = m[(m.c < 2) & (m.exit == "H")].groupby("stop").netR.mean().to_numpy(); kk = (k @ y) / (k @ k); p["random_same_width"] = kk / p.stop_atr; q = p[p.stop_atr.notna()]; ex = q.avgR - q.random_same_width; print("random curve R = %.4f / width" % kk, "fit", (kk * k).round(3), y.round(3), "| setups above random at own width", (ex > 0).sum(), "of", len(q), "avg R > 0", (q.avgR > 0).sum(), "mean excess", ex.mean().round(3), "losers beating random", ((q.avgR < 0) & (ex > 0)).sum(), "of", (q.avgR < 0).sum(), "| rank corr of excess with width", round(rho(ex, q.stop_atr), 3), "raw", round(rho(q.avgR, q.stop_atr), 3))
    print("near-line and random", p[p.wo_best <= -.10].random_same_width.describe().round(3).to_dict()); p.sort_values("avgR").drop(columns=["third"]).to_csv(RES / "an2_setups.csv", index=False, float_format="%.4f"); pg.sort_values("avgR").to_csv(RES / "an2_setups_graveyard.csv", index=False, float_format="%.4f"); print(p[["stop_bp", "stop_atr", "avgR", "net_bp", "costR", "cost_bp"]].describe().round(3).to_string())
