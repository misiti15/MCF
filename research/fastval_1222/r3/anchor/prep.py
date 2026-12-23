"""ANCHOR prep: lot-level and setup-level features from replay output + matching to live. Educational only - not
financial advice. Research only."""
import os, sys, re, json, time
import numpy as np, pandas as pd
A = os.path.dirname(os.path.abspath(__file__))
F = os.path.abspath(A + "/../..")
SP = os.path.abspath(F + "/..")
sys.path.insert(0, F + "/r2/verdict/scripts")
import common as C, lib
SM = C.SM
t0 = time.time()
pop = C.patch_scorer()

P = C.replay()  # cover only
X = pd.read_parquet(F + "/r1/pairlearn/data/replay_trades_all.parquet")
X["entry_utc"] = SM._utc(X.entry_time)
key = ["setup", "symbol", "account", "entry_utc"]
X = X.drop_duplicates(key)
P = P.merge(X[key + ["spread_bps", "stop_cost_r", "cap_qty", "mae_r", "mfe_r", "qty"]], on=key, how="left")
print("feature join miss", int(P.spread_bps.isna().sum()), "of", len(P))
P["exit_utc"] = SM._utc(P.exit_time)

L = C.live_all(); L = L[L.run_id == 1]
Lc = L[SM._cover_mask(L, C.COVER)].reset_index(drop=True)

# ---------------- matching (all setups, one-to-one, 2 min, same setup/symbol/date)
pairs = SM._match(Lc, P)
li, pi = zip(*pairs)
P["matched"] = False; P.loc[list(pi), "matched"] = True
P["live_r"] = np.nan; P.loc[list(pi), "live_r"] = Lc.loc[list(li), "r"].values
Lc["matched"] = False; Lc.loc[list(li), "matched"] = True
print("pairs", len(pairs))

# ---------------- lot features
P["minute"] = (P.entry_utc.dt.tz_convert(C.NY) - P.entry_utc.dt.tz_convert(C.NY).dt.normalize()).dt.total_seconds() / 60 - 570
ex = P.exit_reason.astype(str)
P["ex_target"] = ex.str.contains("target").astype(int)
P["ex_stop"] = ex.eq("stop").astype(int)
P["ex_flat"] = ex.str.contains("flatten|eod").astype(int)
P["ex_other"] = 1 - P.ex_target - P.ex_stop - P.ex_flat
P["liq"] = np.log1p(P.cap_qty.fillna(P.qty).fillna(1) * P.entry)
P["short"] = (P.side < 0).astype(int)
# borrow
B = pd.read_parquet(F + "/r2/polltape/data/borrow.parquet")
snaps = sorted(B.snap.unique())
etb = B.pivot_table(index="symbol", columns="snap", values="easy_to_borrow", aggfunc="first")
def etb_border(sym, date):
    if sym not in etb.index: return 1
    prior = [s for s in snaps if s <= date]
    if not prior: return 0
    i = snaps.index(prior[-1]); row = etb.loc[sym]
    v = row[snaps[i]]
    win = row[snaps[max(0, i - 3): i + 4]].dropna()
    return int((v != 1) or (win.nunique() > 1))
P["etb_border"] = [etb_border(s, d) if sd < 0 else 0 for s, d, sd in zip(P.symbol, P.date, P.side)]
# day type
DT = pd.read_csv(SP + "/ref_daytypes.csv").set_index("date").bucket
P["down_day"] = P.date.map(DT).eq("down").astype(int)
P["up_day"] = P.date.map(DT).eq("up").astype(int)
# book load (replay lots open in the same account at entry) and burst (same setup lots in prior 10 min)
P["book"] = 0; P["burst10"] = 0
for (a, d), g in P.groupby(["account", "date"]):
    e = g.entry_utc.values.astype("int64"); x = g.exit_utc.values.astype("int64")
    P.loc[g.index, "book"] = [(int(((e < ei) & (x > ei)).sum())) for ei in e]
    for s, h in g.groupby("setup"):
        eh = h.entry_utc.values.astype("int64")
        P.loc[h.index, "burst10"] = [int(((eh < ei) & (eh >= ei - 600e9)).sum()) for ei in eh]
# transplant: live lot of another setup (not a twin), same symbol+side, within 2 min (all live, all accounts)
def root(s):
    r = s
    while True:
        r2 = re.sub(r"(-FD|-WB\d+|-K)$", "", r)
        if r2 == r: return r
        r = r2
P["root"] = P.setup.map(root)
Lt = L[["setup", "symbol", "side", "entry_time"]].copy(); Lt["entry_utc"] = SM._utc(Lt.entry_time)
Lt["root"] = Lt.setup.map(root)
Lt["date"] = Lt.entry_utc.dt.tz_convert(C.NY).dt.strftime("%Y-%m-%d")
m = P.reset_index()[["index", "symbol", "side", "date", "entry_utc", "root"]].merge(
    Lt[["symbol", "side", "date", "entry_utc", "root"]], on=["symbol", "side", "date"], suffixes=("", "_l"))
m = m[(m.root != m.root_l) & ((m.entry_utc - m.entry_utc_l).abs().dt.total_seconds() <= 120)]
P["transplant"] = 0; P.loc[m["index"].unique(), "transplant"] = 1
print("transplant share", P.transplant.mean().round(3))

# ---------------- replay skip reasons -> burst share
S = pd.read_parquet(F + "/r1/pairlearn/data/replay_signals_all.parquet")
S = S[(S.day >= "2026-11-17") & (S.day <= "2026-12-17")]
burst_share = S.reason.fillna("").str.contains("burst").groupby(S.strategy).mean()

# ---------------- setup covariates
def setup_cov(g):
    dd = g.groupby("date").r.agg(["count", "sum"])
    means = dd["sum"] / dd["count"]
    N = len(g); G = len(dd); mp = g.r.mean()
    e = (dd["sum"] - mp * dd["count"]) / N
    se = float(np.sqrt((e ** 2).sum() * G / max(G - 1, 1)))
    return pd.Series(dict(n_rep=N, days_rep=G, rep_avg=mp, se_rep=se, short=g.short.mean(), minute=g.minute.mean(),
                          ex_target=g.ex_target.mean(), ex_stop=g.ex_stop.mean(), ex_flat=g.ex_flat.mean(),
                          stop_cost=g.stop_cost_r.median(), spread=g.spread_bps.median(), liq=g.liq.median(),
                          etb_border=g.etb_border.mean(), lots_per_day=np.log(N / G), book=g.book.median(),
                          down_share=g.down_day.mean(), transplant=g.transplant.mean()))
SC = P.groupby("setup").apply(setup_cov)
SC["burst"] = burst_share.reindex(SC.index).fillna(0)
SC["fam"] = [lib.fam(s) for s in SC.index]
# live truth (cover)
ls = Lc.groupby("setup").r.agg(["count", "mean"]).rename(columns={"count": "n_live", "mean": "live_avg"})
SC = SC.join(ls)
SC["n_live"] = SC.n_live.fillna(0)
SC["scorable"] = (SC.n_live >= 10) & (SC.n_rep >= 10)
# lifetime live sessions (panel definition)
SC["life_sessions"] = L.groupby("setup").date.nunique().reindex(SC.index).fillna(0)
popmap = {}
for k in ("CAL16", "WIDE", "EXT"):
    for s in pop[k]: popmap.setdefault(s, k)
SC["pop"] = [popmap.get(s, "other") for s in SC.index]
SC["old8"] = SC.index.isin(pop["OLD8"])
# live-only lots per setup
lo = Lc[~Lc.matched].groupby("setup").r.agg(["count", "mean"]).rename(columns={"count": "n_liveonly", "mean": "liveonly_avg"})
SC = SC.join(lo)
SC["n_matched"] = P[P.matched].groupby("setup").size().reindex(SC.index).fillna(0)
SC["matched_live_avg"] = P[P.matched].groupby("setup").live_r.mean().reindex(SC.index)

# symbol-day sets for overlap
SD = P.groupby("setup").apply(lambda g: sorted(set(zip(g.symbol, g.date))))
os.makedirs(A + "/data", exist_ok=True)
keep = ["setup", "symbol", "side", "account", "date", "entry_utc", "exit_utc", "exit_reason", "entry", "stop", "exit",
        "r", "matched", "live_r", "minute", "ex_target", "ex_stop", "ex_flat", "ex_other", "liq", "short", "etb_border",
        "down_day", "up_day", "book", "burst10", "transplant", "spread_bps", "stop_cost_r", "mae_r", "mfe_r"]
P[keep].to_parquet(A + "/data/lots.parquet")
Lc[["setup", "symbol", "side", "account", "date", "entry_utc", "r", "matched"]].to_parquet(A + "/data/live_cover.parquet")
SC.to_csv(A + "/data/setups.csv")
json.dump({s: [list(x) for x in v] for s, v in SD.items()}, open(A + "/data/symday.json", "w"))
print(SC.groupby("pop").scorable.sum(), "secs", round(time.time() - t0, 1))
