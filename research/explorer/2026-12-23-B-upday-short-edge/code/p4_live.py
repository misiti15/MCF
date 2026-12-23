"""Part 4 (descriptive, no config): LIVE arena shorts by market tape at entry. Journals read only (no Graveyard), run_id 1 'paper',
LR8 R (cost_r_lr8), identical signals across accounts once - same filtering as research/bdi/upshort_1222/live_fetch.py, but the
market data is the local 1-minute cache. Up tape = SPY > +0.25% above its own 09:30 open at the last 1-minute bar COMPLETED before the
signal. Stock's own move = same bar vs its own open, in daily ATR (14 prior sessions, as mcf/research/heat.py).
    B1_PANEL=<panel> python p4_live.py <dir with journal copies>     (run from the MCF checkout)
Educational only - not financial advice."""
import json, os, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path[:0] = [".", str(HERE)]
from common import PANEL, stats as _stats  # noqa: E402
from mcf.config import load_config  # noqa: E402
from mcf.costs import cost_r_lr8  # noqa: E402
from mcf.research.shadow_calib import BRANCHES  # noqa: E402
def stats(r, day):
    s = _stats(r, day)
    if s.get("days") == 1:
        s["t"] = None                      # one session has no day-clustered t
    return s
J, OUT, LAST, TZ = Path(sys.argv[1]), HERE.parent / "results", "2026-12-22", "America/New_York"
CACHE = Path("data/cache_hist/1Min")
info = {}

# ---------- trades
parts = []
for acct, br in BRANCHES.items():
    if acct == "graveyard":
        continue
    con = sqlite3.connect(f"file:{J / (br + '.db')}?mode=ro", uri=True)
    x = pd.read_sql("SELECT t.id, strategy, symbol, side, date, signal_time, entry_time, exit_time, entry, stop, target, exit, exit_reason,"
                    " shares, pnl, pnl_adj, r_multiple FROM trades t JOIN runs r ON r.id=t.run_id"
                    " WHERE t.run_id=1 AND r.kind='paper' AND exit_time IS NOT NULL", con)
    con.close(); x["acct"] = acct; parts.append(x)
T = pd.concat(parts, ignore_index=True)
for c in ("signal_time", "entry_time", "exit_time"):
    T[c] = pd.to_datetime(T[c], utc=True, format="mixed").dt.tz_convert(TZ)
T["date"] = T.entry_time.dt.strftime("%Y-%m-%d")
T = T[(T.date <= LAST) & (T.side < 0)].reset_index(drop=True)
info["shorts_all_accounts"] = len(T)
T["r_journal"] = T.r_multiple
T["r"] = cost_r_lr8(T, load_config()).astype(float)
T = T[T.r.notna()]
T["k"] = T.strategy + "|" + T.symbol + "|" + T.date + "|" + T.entry_time.dt.strftime("%H:%M")
order = {a: i for i, a in enumerate(BRANCHES)}
T = T.sort_values("acct", key=lambda s: s.map(order), kind="stable").drop_duplicates("k").reset_index(drop=True)
info["shorts_dedup"] = len(T)

print("trades ready", flush=True)
# ---------- rule class of every short setup (config of all accounts, latest session)
MOD = {  # hand-read module rules (context setups without a gen spec)
    "NM-RWN3-ns3-spyup-early-short": ("up", "spy_fo > 0"), "NM-RWN4-ns2-spyup05-notfri-short": ("up", "spy_fo > 0.5"),
    "NM-RWR1-exh150-gapdn-spyup-pm-short": ("up", "spy_fo > 0.5"), "NM-RWR3-ns3-qqqup-early-short": ("up", "qqq_fo > 0"),
    "NM-RWR4-ns2-up3-qqqup-slopedn-short": ("up", "qqq_fo > 0"),
    "GEN-261023-09-ORBfailDn-Ret15mge0p54-LATE-BRvwgt0p7-holdtr-short-WB4": ("up", "breadth > 0.7"),
    "GEN-261026-03-NewLOD-Flow3lem0p37-FromOpenATRlem0p78-LUNCH-BRopgt0p5-holdtr-short-WB1": ("up", "breadth_open > 0.5"),
    "GEN-261021-04-NewHOD-PDHdistlem0p65-LAM-QQQltm0p6-hold-short-WB2": ("down", "qqq_fo < -0.6"),
    "GEN-261022-05-MACDhge0p079-UpWickge0p71-ORHdistlem0p38-PM-BRoplt0p35-holdtr-short-WB2": ("down", "breadth_open < 0.35"),
    "GEN-261022-10-EMAdChgge0p15-ORLdistge0p41-PDLdistle0p14-PM-BRoplt0p5-holdtr-short-WB2": ("down", "breadth_open < 0.5"),
    "MF3-open-flowsell-rsi5hi-WB2": ("down", "spy_fo <= 0"), "NM-MF3-qqqdn-gapdn-FD": ("down", "qqq_fo < 0"),
    "RW1-gapdn-bounce-flowsell-short-FD-WB3": ("down", "skip if SPY > +0.20% since 09:50"),
    "RW3-gapdn-rsi5pop-flowsell-short-FD-WB4": ("down", "no entries after 12:00 if SPY > +0.15% since 09:50"),
    "RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4": ("down", "skip if SPY > +0.20% since 09:50"),
    "RW7-gapdn-bounce-early-short-FD-WB3": ("down", "skip if SPY > +0.10% since 09:50"),
    "ULT-09-failed-vwap-reclaim-short": ("down", "SPY since 09:50 <= -0.20%"), "ULT-14-snap-short": ("down", "SPY since 09:50 <= +0.20%")}
blk, on = {}, {}
for a in BRANCHES:
    os.environ["MCF_ACCOUNT"] = a
    for k, v in (load_config(asof=LAST).get("strategies") or {}).items():
        v = v or {}
        if v.get("enabled"):
            on.setdefault(k, []).append(a)
        if len(str(v)) > len(str(blk.get(k, ""))):
            blk[k] = v
os.environ.pop("MCF_ACCOUNT")
def rule(k):
    sp = (blk.get(k, {}).get("gen") or {}).get("spec") or {}
    for c, op, v in sp.get("conds", []):
        if c in ("spy_fo", "qqq_fo", "breadth", "breadth_open"):
            return ("up" if op.startswith(">") else "down"), f"{c} {op} {v}"
    return MOD.get(k, ("free", ""))
def is_short(k):
    s = ((blk[k].get("gen") or {}).get("spec") or {}).get("side")
    return s == "short" if s else (k in traded or "short" in k)
traded = set(T.strategy)
T["rule"] = T.strategy.map(lambda k: rule(k)[0])
info["not_in_config"] = sorted(k for k in traded if k not in blk)

# ---------- SPY and stock state at the signal, from the 1-minute cache
sig = T[["signal_time", "entry_time"]].min(axis=1)
T["bar"] = sig.dt.floor("min") - pd.Timedelta(minutes=1)           # last bar completed before the signal
T["hm"] = sig.dt.hour * 100 + sig.dt.minute
FROM = pd.Timestamp("2026-09-01", tz=TZ)
def bars(sym):
    p = CACHE / f"{sym}.parquet"
    if not p.exists():
        return None
    b = pd.read_parquet(p, columns=["open", "high", "low", "close"])
    return b.iloc[b.index.searchsorted(FROM):]
def attach(b, t):
    """price at the bar, day open, day close, daily ATR (prior sessions only) for rows t."""
    loc = b.index.tz_localize(None).to_numpy().astype("datetime64[m]").astype(np.int64)
    day, mins = loc // 1440, loc % 1440
    st = np.flatnonzero(np.r_[True, day[1:] != day[:-1]]); en = np.r_[st[1:], len(day)] - 1
    o, h, l, c = (b[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    D = pd.DataFrame({"o": np.where(mins[st] == 570, o[st], np.nan), "h": np.maximum.reduceat(h, st), "l": np.minimum.reduceat(l, st), "c": c[en]}, index=day[st])
    pc = D.c.shift(1)
    tr = np.maximum(D.h - D.l, np.maximum((D.h - pc).abs(), (D.l - pc).abs()))
    D["atr"] = tr.rolling(14, min_periods=10).mean().shift(1)
    tb = t.bar.dt.tz_localize(None).to_numpy().astype("datetime64[m]").astype(np.int64)
    pos = np.clip(np.searchsorted(loc, tb, side="right") - 1, 0, None)
    age = tb - loc[pos]                                                # last bar at or before; <= 5 min stale allowed
    q = D.reindex(tb // 1440)
    S = lambda v: pd.Series(np.asarray(v, float), index=t.index)
    return S(np.where((age >= 0) & (age <= 5), c[pos], np.nan)), S(q.o), S(q.c), S(q.atr)
print("rules ready", flush=True)
px, op, cl, _ = attach(bars("SPY"), T)
T["spy_fo"], T["spy_rest"] = (px / op - 1) * 100, (cl / px - 1) * 100
info["spy_missing"] = int(T.spy_fo.isna().sum())
T["up"] = T.spy_fo > 0.25
T["fo_pct"] = T["fo_atr"] = np.nan
have = 0
for s, g in T.groupby("symbol"):
    b = bars(s)
    if b is None or not len(b):
        continue
    have += 1
    px, op, _, atr = attach(b, g)
    bad = (px / g.entry - 1).abs() > 0.05                              # different price basis (split) or a bad print
    T.loc[g.index, "fo_pct"] = ((px / op - 1) * 100).mask(bad)
    T.loc[g.index, "fo_atr"] = ((px - op) / atr).mask(bad)
info["symbols"], info["symbols_in_cache"] = int(T.symbol.nunique()), have
info["own_move_coverage"] = float(T.fo_atr.notna().mean())
info["own_move_coverage_up"] = float(T[T.up].fo_atr.notna().mean())
dt = pd.read_csv(PANEL / "spy_daytypes.csv", dtype={"date": str}).set_index("date").daytype
T["dtype"] = T.date.map(dt)
assert T.dtype.notna().all(), "missing day type"
# the cache (every symbol) stops at 12:02 on 2026-12-02 and at 10:43 on 2026-12-15: trades after that have no SPY reading -> left out
m = T[T.spy_fo.isna()]
assert set(m.date) <= {"2026-12-02", "2026-12-15"}, "unexpected SPY gap"
info["left_out_no_SPY_bar"] = {d: {"daytype": g.dtype.iloc[0], **stats(g.r, g.date)} for d, g in m.groupby("date")}
info["all_shorts_incl_left_out"] = stats(T.r, T.date)
T.loc[T.date.isin(["2026-12-02", "2026-12-15"]), "spy_rest"] = np.nan          # no true close on those days
T = T[T.spy_fo.notna()].reset_index(drop=True)
T["tape"] = np.where(T.up, "up tape", "not up")
T["tod"] = pd.cut(T.hm, [0, 1029, 1129, 1359, 1600], labels=["09:50-10:29", "10:30-11:29", "11:30-13:59", "14:00-close"]).astype(str)
T["move"] = pd.cut(T.fo_atr, [-99, -.5, 0, .5, 1, 99], labels=["<= -0.5", "-0.5..0", "0..0.5", "0.5..1", "> 1"]).astype(object).fillna("no cache data")
T["band"] = pd.cut(T.spy_fo, [-99, -.5, -.25, 0, .25, .5, 99], labels=["<= -0.5", "-0.5..-0.25", "-0.25..0", "0..0.25", "0.25..0.5", "> 0.5"]).astype(str)
T["era"] = np.select([T.date < "2026-11-12", T.date < "2026-12-02"], ["10-06..11-11", "11-12..12-01"], "12-02..12-22")

print("bars ready", flush=True)
# ---------- tables
rows = []
def add(tab, key, g):
    s = stats(g.r, g.date)
    rows.append({"table": tab, **key, **s, "spy_rest_avg": float(g.spy_rest.mean()), "setups": g.strategy.nunique(),
                 "verdict_ok": s.get("days", 0) >= 15} if len(g) else {"table": tab, **key, "n": 0})
def by(tab, X, cols):
    for k, g in X.groupby(cols, sort=True, observed=True):
        add(tab, dict(zip(cols, k if isinstance(k, tuple) else (k,))), g)
first = T.sort_values("entry_time").drop_duplicates(["symbol", "date"])
free, U = T[T.rule == "free"], T[T.up]
add("all shorts", {}, T); by("tape", T, ["tape"]); by("day type", T, ["dtype"]); by("tape x day type", T, ["tape", "dtype"])
by("tape, first short per symbol-day", first, ["tape"]); by("tape x day type, first short per symbol-day", first, ["tape", "dtype"])
by("tape x rule class", T, ["rule", "tape"]); by("tape x day type, setups with no tape rule", free, ["tape", "dtype"])
by("spy_fo band", T, ["band"]); by("tape x time", T, ["tape", "tod"]); by("up tape: time x day type", U, ["tod", "dtype"])
by("tape x own move", T, ["tape", "move"]); by("up tape: own move x day type", U, ["move", "dtype"]); by("up tape: own move x time", U, ["move", "tod"])
by("tape x era", T, ["tape", "era"]); by("up-day tape x era", T[T.dtype == "up"], ["tape", "era"])
by("rule class", T, ["rule"]); by("rule class x day type", T, ["rule", "dtype"])
idx = T[T.strategy.map(lambda k: rule(k)[0] == "up" and rule(k)[1].startswith(("spy_fo", "qqq_fo")))]
by("shorts whose rule needs SPY/QQQ up (not breadth)", idx, ["rule"]); by("... by day type", idx, ["dtype"])
R = pd.DataFrame(rows)
R.round(4).to_csv(OUT / "p4_live_tables.csv", index=False)

# ---------- up tape minus not: raw, same-session paired, setup fixed effects (day-clustered)
def ols(X, y, day):
    ok = np.isfinite(X).all(1); X, y, day = X[ok], y[ok], day[ok]
    A = np.linalg.pinv(X.T @ X); b = A @ X.T @ y; e = y - X @ b
    u, inv = np.unique(day, return_inverse=True)
    M = np.zeros((len(u), X.shape[1])); np.add.at(M, inv, X * e[:, None])
    V = A @ M.T @ M @ A * len(u) / (len(u) - 1)
    return float(b[0]), float(b[0] / np.sqrt(V[0, 0]))
def diffs(X):
    o = {}
    up, y, d = X.up.to_numpy(float), X.r.to_numpy(), X.date.to_numpy()
    o["raw"] = ols(np.c_[up, np.ones(len(X))], y, d)
    w = X.groupby(["date", "up"]).r.agg(["mean", "size"]).unstack()
    w = w[(w["size"] >= 5).all(axis=1)]; q = (w["mean"][True] - w["mean"][False])
    o["same_session"] = (float(q.mean()), float(q.mean() / (q.std(ddof=1) / np.sqrt(len(q)))), len(q))
    dm = lambda s: s - s.groupby(X.strategy).transform("mean")
    o["setup_fixed_effects"] = ols(dm(X.up.astype(float)).to_numpy()[:, None], dm(X.r).to_numpy(), d)
    dums = [(X.dtype == k).astype(float) for k in ("up", "down")]
    o["setup_FE_plus_daytype(hindsight)"] = ols(np.c_[tuple(dm(v).to_numpy() for v in [X.up.astype(float)] + dums)], dm(X.r).to_numpy(), d)
    return o
info["up_minus_not"] = {"all": diffs(T), "no_tape_rule": diffs(free), "up_days_only": None}
Y = T[T.dtype == "up"]
info["up_minus_not"]["up_days_only"] = ols(np.c_[Y.up.to_numpy(float), np.ones(len(Y))], Y.r.to_numpy(), Y.date.to_numpy())
def drift(X):
    X = X[X.spy_rest.notna()]
    k = X.spy_rest.to_numpy(); one = np.ones(len(X)); y, d = X.r.to_numpy(), X.date.to_numpy()
    return {"n": len(X), "R_per_+1%_SPY_after_entry": ols(np.c_[k, one], y, d), "avg_R_at_zero_SPY_move": ols(np.c_[one, k], y, d)}
info["drift_(hindsight: SPY entry->close)"] = {"up tape": drift(U), "not up": drift(T[~T.up]), "up tape, own move >= 0.5 ATR": drift(U[U.fo_atr >= .5])}
info["up_tape_worst_day_share_of_loss"] = float(U.groupby("date").r.sum().min() / U.r.sum())
S0 = U[U.fo_atr.notna()]
info["up_tape_stretch_ge0.5_minus_rest"] = ols(np.c_[(S0.fo_atr >= .5).to_numpy(float), np.ones(len(S0))], S0.r.to_numpy(), S0.date.to_numpy())
info["up_tape_best_worst_days"] = U.groupby("date").r.agg(["sum", "size"]).join(dt).sort_values("sum").iloc[[0, 1, 2, -3, -2, -1]].round(1).reset_index().to_dict("records")
sd = T.groupby(["date", "dtype"]).agg(n=("r", "size"), up_n=("up", "sum")).reset_index()
info["sessions"] = {"n": len(sd), "by_type": sd.dtype.value_counts().to_dict(), "with_up_tape_shorts": int((sd.up_n > 0).sum()),
                    "up_tape_by_type": sd[sd.up_n > 0].dtype.value_counts().to_dict(), "span": [T.date.min(), T.date.max()]}

# ---------- sensitivity
sens = {}
for th in (0.15, 0.35, 0.5):
    sens[f"up tape > {th}"] = stats(T[T.spy_fo > th].r, T[T.spy_fo > th].date)
ex = U[U.date != U.groupby("date").r.sum().idxmin()]
sens["up tape w/o WORST day"] = stats(ex.r, ex.date)
ng = U[~U.strategy.str.startswith("GEN-")]; sens["up tape non-GEN"] = stats(ng.r, ng.date)
fg = first[first.up & (first.fo_atr >= .5)]; sens["up tape, own move >= 0.5 ATR, first per symbol-day"] = stats(fg.r, fg.date)
info["sensitivity"] = sens

# ---------- per-setup: rules that need an up tape; and all setups inside the up tape
L = []
for k in sorted(set(blk) | traded):
    if k in blk and not is_short(k):
        continue
    c, txt = rule(k)
    g = T[T.strategy == k]; s = stats(g.r, g.date); a = g[g.up]; sa = stats(a.r, a.date); yd = g[g.dtype == "up"]; sy = stats(yd.r, yd.date)
    L.append({"setup": k, "rule_class": c, "rule": txt, "enabled_in": ",".join(on.get(k, [])), "arena_on": any(z != "graveyard" for z in on.get(k, [])), **s,
              **{f"uptape_{m}": sa.get(m) for m in ("n", "days", "avg", "t", "wo_best", "best_share")}, **{f"upday_{m}": sy.get(m) for m in ("n", "days", "avg", "wo_best", "best_share")}})
L = pd.DataFrame(L)
L[L.rule_class == "up"].round(4).to_csv(OUT / "p4_live_uptape_rule_setups.csv", index=False)
q = L[(L.uptape_n >= 10)].sort_values("uptape_avg", ascending=False)
q.round(4).to_csv(OUT / "p4_live_setups_in_uptape.csv", index=False)
info["setups_in_uptape_n>=10"] = {"n": len(q), "avg>0": int((q.uptape_avg > 0).sum()), "avg>0 and w/o best>0": int(((q.uptape_avg > 0) & (q.uptape_wo_best > 0)).sum()),
                                 "and >=15 sessions": int(((q.uptape_avg > 0) & (q.uptape_wo_best > 0) & (q.uptape_days >= 15)).sum())}
info["longs_with_uptape_rule"] = [f"{k}: {rule(k)[1]}" for k in sorted(blk) if not is_short(k) and rule(k)[0] == "up" and any(z != "graveyard" for z in on.get(k, []))]
json.dump(info, open(OUT / "p4_live.json", "w"), indent=1, default=str)
T.drop(columns=["k"]).to_parquet(J.parent / "p4_trades.parquet")
pd.set_option("display.width", 250, "display.max_rows", 400, "display.max_columns", 40, "display.max_colwidth", 60)
for t, g in R.groupby("table", sort=False):
    print("\n##", t); print(g.drop(columns="table").dropna(axis=1, how="all").round(3).to_string(index=False))
print(json.dumps(info, indent=1, default=str))
print(L[L.rule_class == "up"].drop(columns=["rule_class"]).round(3).to_string(index=False))
print(q.drop(columns=["rule_class", "enabled_in"]).head(15).round(3).to_string(index=False))
