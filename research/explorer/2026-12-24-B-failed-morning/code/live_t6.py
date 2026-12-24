"""T6 live check (description only; no gate or switch proposed, rule 26). LIVE arena trades (run_id 1 'paper', no Graveyard),
LR8 R (cost_r_lr8), identical signals across accounts counted once, entered at or after the end of the SPY trigger bar (events.csv).
Day statistics use one value per day = that day's mean R. Baseline = the same side, entered after the same clock time, on sessions
without an event (mean of their day means). Run from the MCF checkout:
    B5_DATA=<scratch> python live_t6.py <dir with journal copies>
Educational only - not financial advice."""
import json, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
import lib
sys.path.insert(0, lib.ROOT)
from mcf.config import load_config  # noqa: E402
from mcf.costs import cost_r_lr8  # noqa: E402
from mcf.research.shadow_calib import BRANCHES  # noqa: E402
J, FROM, info = Path(sys.argv[1]), "2026-10-06", {}
S = [d for d in lib.days() if d >= FROM]                                    # half days and the two cut-off sessions are out
E = pd.read_csv(lib.RES + "/events.csv"); E = E[E.day >= FROM].set_index("day")
E["mins"] = 575 + 5 * E.k; E["s"] = -np.sign(E.x).astype(int); N = [d for d in S if d not in E.index]
P = []
for a, br in BRANCHES.items():
    if a == "graveyard": continue
    con = sqlite3.connect(f"file:{J / (br + '.db')}?mode=ro", uri=True)
    x = pd.read_sql("SELECT t.id, strategy, symbol, side, date, signal_time, entry_time, exit_time, entry, stop, target, exit, exit_reason, shares, pnl,"
                    " pnl_adj, r_multiple, t.meta FROM trades t JOIN runs r ON r.id=t.run_id WHERE t.run_id=1 AND r.kind='paper' AND exit_time IS NOT NULL", con)
    con.close(); x["acct"] = a; P.append(x)
T = pd.concat(P, ignore_index=True)
et = pd.to_datetime(T.entry_time, utc=True, format="mixed").dt.tz_convert("America/New_York")
T["date"] = et.dt.strftime("%Y-%m-%d"); T["mins"] = et.dt.hour * 60 + et.dt.minute + et.dt.second / 60; T["hm"] = et.dt.strftime("%H:%M")
T = T[T.date.isin(S)].reset_index(drop=True); info["trades"] = len(T); T["r"] = cost_r_lr8(T, load_config()).astype(float)
info["no_R"] = int(T.r.isna().sum()); T = T[T.r.notna()].drop_duplicates(["strategy", "symbol", "date", "hm", "side"]); info["deduped"] = len(T)
T["grp"] = T.symbol.map(lib.groups()[0]).fillna("unknown")
def st(g, w="r"):
    """avg = per trade; day_* = one value per day; w/o best day and share by the day's total R."""
    if not len(g): return dict(n=0)
    d = g.groupby("date")[w].agg(["sum", "mean", "size"]); n = len(d); b = d["sum"].idxmax(); q = g[g.date != b][w]; tot = d["sum"].sum()
    se = d["mean"].std(ddof=1) / np.sqrt(n) if n > 1 else np.nan
    return dict(n=len(g), days=n, avg=g[w].mean(), day_mean=d["mean"].mean(), day_t=d["mean"].mean() / se, sumR=tot, wo_best=q.mean() if len(q) else np.nan,
                best_day=b, best_share=d["sum"].max() / tot if tot > 0 else np.nan, green=(d["mean"] > 0).mean())
def after(X):
    X = X[X.date.isin(E.index)].copy(); X["s"] = X.date.map(E.s); return X[X.mins >= X.date.map(E.mins)].assign(rel=lambda q: np.where(q.side == q.s, "with", "against"))
def base(X, m, side):
    g = X[X.date.isin(N) & (X.mins >= m)]; g = g if side == 0 else g[g.side == side]; return g.groupby("date").r.mean()
rng = np.random.default_rng(5)
def versus(X, V, sel):
    """Event-day mean minus same-clock, same-side mean of non-event days; calendar-day bootstrap over both sets of days."""
    v = V[sel(V)]; ev = v.groupby("date").r.mean(); B = {}
    for d in ev.index:
        side = 0 if v[v.date == d].side.nunique() > 1 else int(v[v.date == d].side.iloc[0]); B[d] = base(X, E.mins[d], side).reindex(N)
    B = pd.DataFrame(B); diff = ev - B.mean(); a, M, bs = ev.to_numpy(), B.to_numpy(), []
    for _ in range(4000):
        i = rng.integers(0, len(a), len(a)); j = rng.integers(0, len(N), len(N)); bs.append((a[i] - np.nanmean(M[j][:, i], axis=0)).mean())
    return dict(days=len(diff), event=ev.mean(), base=B.mean().mean(), diff=diff.mean(), boot_t=diff.mean() / np.std(bs), wo_best=diff.sort_values()[:-1].mean())
def block(name, X):
    V = after(X); up = V.s < 0; rows = []
    cuts = {"all after trigger": V.r.notna(), "with": V.rel == "with", "against": V.rel == "against", "long": V.side > 0, "short": V.side < 0,
            "with, long (morning drop failed)": (V.rel == "with") & ~up, "with, short (morning rise failed)": (V.rel == "with") & up,
            "against, long (morning rise failed)": (V.rel == "against") & up, "against, short (morning drop failed)": (V.rel == "against") & ~up}
    for k, m in cuts.items(): rows.append(dict(sample=name, cut=k, **st(V[m]), **{"vs_" + a: b for a, b in versus(X, V, lambda q, m=m: m).items() if a != "days"}))
    w = V.groupby(["date", "rel"]).r.mean().unstack().dropna(); q = lib.stats(w["with"] - w["against"]); rows.append(dict(sample=name, cut="with minus against, same day", days=q["n"], day_mean=q["mean"], day_t=q["t"], wo_best=q["wo1"], best_share=q["best_share"]))
    return V, rows
V, R = block("all", T); _, r2 = block("common stock only", T[T.grp == "common"]); R += r2
for n, lo, hi in (("10-06..11-11 (before LR8 / testing D-F)", FROM, "2026-11-11"), ("11-12..12-01 (LR8)", "2026-11-12", "2026-12-01"), ("12-02..12-23 (ARENA)", "2026-12-02", "2026-12-23")):
    for c in ("with", "against"): R.append(dict(sample=n, cut=c, **st(V[(V.rel == c) & V.date.between(lo, hi)])))
R = pd.DataFrame(R); R.round(4).to_csv(lib.RES + "/live_t6.csv", index=False)
D = V.groupby(["date", "rel"]).r.agg(["size", "mean", "sum"]).unstack(); D.columns = [f"{b}_{a}" for a, b in D.columns]
D = E[["time", "s"]].join(D); D.round(3).to_csv(lib.RES + "/live_t6_days.csv")
info.update(sessions=len(S), events=len(E), nonevent=len(N), events_with_trades=int(V.date.nunique()), after_trigger=len(V), grp=V.grp.value_counts().to_dict(),
            events_up_failed=int((E.s < 0).sum()), events_down_failed=int((E.s > 0).sum()))
json.dump(info, open(lib.RES + "/live_t6.json", "w"), indent=1)
pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_colwidth", 42)
print(json.dumps(info)); print(R.round(3).to_string(index=False)); print(D.round(3).to_string())
