"""B12 setups: the 12 pre-registered SPY trades after the day's first fresh pile (PREREG "Setups"), through lib.trades (mcf.backtest.engine.simulate, LR8 costs).
  python3 t2_setups.py fit     FIT only -> results/t2_fit.csv, t2_fit_trades.csv, finalists.json
  python3 t2_setups.py check   refuses unless finalists.json is pushed; scores the finalists once -> results/t2_check.csv, t2_years.csv, t2_bars.csv, t2_trades.csv
Educational only - not financial advice."""
import json, subprocess, sys
from itertools import product
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
import lib
RES = Path(__file__).resolve().parents[1] / "results"; SRC = "5-minute rule replay, 2021-2024"; REC = "2-year screen, 2025-2026"
STATE = dict(any=None, ran_with=1, ran_against=-1)
SETUPS = {f"{w}|{s}|{x}": (1 if w == "with" else -1, s, 60 if x == "60min" else "close") for w, s, x in product(("with", "against"), STATE, ("60min", "15:55"))}
assert len(SETUPS) == 12
def run(EV, name, delay=lib.DELAY):
    """the setup's trades on the event list"""
    w, s, h = SETUPS[name]; v = EV if STATE[s] is None else EV[EV.ran == STATE[s]]; v = v.reset_index(drop=True)
    t = lib.trades(v.date, v.minute, w * v.side.to_numpy(), h=h, delay=delay); assert len(t) == len(v) and not t.date.duplicated().any()
    t["minute"], t["period"], t["year"], t["setup"], t["pile_n"] = v.minute, v.period, v.year, name, v.n; t["net_bp"] = 1e4 * t.R * t.dist / t.entry; t["gross_bp"] = 1e4 * t.gross_R * t.dist / t.entry; return t
def stats(t):
    """net R per day with t, w/o best day, before costs, bp, stops"""
    r = lib.day_mean(t.R, t.date); return dict(days=r["days"], avg_R=r["mean"], day_t=r["t"], lo=r["lo"], hi=r["hi"], sd_R=r["sd"], wo_best_day=r["wo_best"], best_day=r["best_day"], best_day_R=t.R.max(), best_share=r["best_share"], total_R=t.R.sum(), gross_R=t.gross_R.mean(), gross_t=lib.day_mean(t.gross_R, t.date)["t"],
        net_bp=t.net_bp.mean(), gross_bp=t.gross_bp.mean(), cost_bp=t.cost_bp.mean(), cost_R=(t.gross_R - t.R).mean(), green=(t.R > 0).mean(), stop_share=(t.reason == "stop").mean(), long_share=(t.side > 0).mean(), R_bp=(1e4 * t.dist / t.entry).median())
def fit():
    E, _ = lib.load(); EV = lib.events(E, periods=("FIT",)); assert len(EV) == 218 and EV.date.max() < "2023"
    T = {n: run(EV, n) for n in SETUPS}; F = pd.DataFrame([dict(source=SRC, setup=n, sample="FIT", **stats(t)) for n, t in T.items()]); F["qualifies"] = (F.days >= 30) & (F.avg_R > 0)
    F = F.sort_values("day_t", ascending=False).reset_index(drop=True); F.round(5).to_csv(RES / "t2_fit.csv", index=False); q = F[F.qualifies].head(2); ok = len(q) > 0
    fin = list(q.setup) if ok else [F[F.setup.str.startswith(w + "|")].setup.iloc[0] for w in ("with", "against")]
    pd.concat([T[n] for n in fin]).round(6).to_csv(RES / "t2_fit_trades.csv", index=False)
    json.dump(dict(source=SRC, rule="two best on FIT by day t, >= 30 days, average > 0 (PREREG Setups)", qualifying=int(F.qualifies.sum()), finalists=fin, can_pass=bool(ok), note="Frozen before any CHECK number. Educational only - not financial advice."), open(RES / "finalists.json", "w"), indent=1)
    pd.set_option("display.width", 300, "display.max_columns", 40); print(F.drop(columns=["source", "sample"]).round(3).to_string()); print((RES / "finalists.json").read_text())
def _score(a): d, m, s, h = a; return lib.trades(d, m, s, h=h).R.to_numpy()
def check():
    git = lambda *a: subprocess.run(["git", "-C", str(RES), *a], capture_output=True, text=True, check=True).stdout; txt = (RES / "finalists.json").read_text()
    rel = (RES / "finalists.json").relative_to(git("rev-parse", "--show-toplevel").strip()); assert git("show", f"origin/claude/charming-mccarthy-i3rhhr:{rel}") == txt, "finalists not pushed"
    J = json.loads(txt); E, B = lib.load(); EV = lib.events(E); RV = lib.events(E, periods=("RECENT",)); Q = lib.pool(E, B); old = pd.read_csv(RES / "t2_fit.csv").set_index("setup"); rows, yrs, bars, keep = [], [], [], []
    x = EV.side * lib.fwd(EV.date, EV.minute); p1 = {p: x[EV.period == p].mean() for p in lib.MAIN}; print("P1 sign inputs (bp):", {k: round(v, 2) for k, v in p1.items()}, flush=True)
    for n in J["finalists"]:
        w, s, h = SETUPS[n]; t, late, rc = run(EV, n), run(EV, n, 3), run(RV, n); cut = lambda z, p: z[z.period == p]; assert abs(cut(t, "FIT").R.mean() - old.avg_R[n]) < 1e-4
        S = {"FIT": cut(t, "FIT"), "CHECK": cut(t, "CHECK"), "FIT+CHECK": t, "CHECK one minute later": cut(late, "CHECK"), "FIT+CHECK one minute later": late, "RECENT": rc, "CHECK long trades": cut(t, "CHECK")[cut(t, "CHECK").side > 0], "CHECK short trades": cut(t, "CHECK")[cut(t, "CHECK").side < 0]}
        S = {k: stats(v) for k, v in S.items()}; rows += [dict(source=REC if k == "RECENT" else SRC, setup=n, sample=k, **v) for k, v in S.items()]
        y = pd.concat([t, rc]).groupby("year").R.agg(["mean", "size", "sum"]); yrs += [dict(source=SRC if i < "2025" else REC, setup=n, year=i, avg_R=v["mean"], days=int(v["size"]), total_R=v["sum"]) for i, v in y.iterrows()]
        v = EV[(EV.period == "CHECK") & (True if STATE[s] is None else EV.ran == STATE[s])].reset_index(drop=True); P = lib.placebo(v, Q); K = P * 2 + (w * v.side.to_numpy() > 0); u, inv = np.unique(K, return_inverse=True)
        q = Q.iloc[u // 2]; sd = np.where(u % 2, 1, -1); parts = np.array_split(np.arange(len(u)), 12)
        with Pool(3) as ex: R = np.concatenate(ex.map(_score, [(q.date.to_numpy()[i], q.minute.to_numpy()[i], sd[i], h) for i in parts], chunksize=1))
        runs = R[inv].reshape(K.shape).mean(1); C, X = S["CHECK"], S["FIT+CHECK"]; p95 = np.quantile(runs, .95); g = y.loc["2021":"2024", "mean"]; L = S["CHECK one minute later"]; match = all(w * p1[p] > 0 for p in lib.MAIN); print(n, "distinct placebo trades", len(u), flush=True)
        line = [("CHECK net R > 0", C["avg_R"], C["avg_R"] > 0), ("CHECK day t >= 2.23", C["day_t"], C["day_t"] >= 2.23), ("FIT+CHECK w/o best day > 0", X["wo_best_day"], X["wo_best_day"] > 0), ("FIT+CHECK best-day share < 50%", X["best_share"], X["best_share"] < .5), ("positive years >= 3 of 4", (g > 0).sum(), (g > 0).sum() >= 3),
                (f"CHECK above 95th pct of 1,000 placebo runs ({p95:+.4f}; mean {runs.mean():+.4f})", C["avg_R"], C["avg_R"] > p95), ("CHECK one minute later > 0", L["avg_R"], L["avg_R"] > 0)]
        ok = all(bool(a[2]) for a in line) and J["can_pass"]; prom = J["can_pass"] and C["avg_R"] > 0 and C["day_t"] >= 1.3 and C["wo_best_day"] > 0 and match
        line += [("share of placebo runs below CHECK (info)", (runs < C["avg_R"]).mean(), ""), ("CHECK w/o best day > 0 (PROMISING line)", C["wo_best_day"], C["wo_best_day"] > 0), (f"P1 sign matches in FIT and CHECK ({p1['FIT']:+.2f} / {p1['CHECK']:+.2f} bp) (PROMISING line)", "", match), ("VERDICT", "PASS" if ok else "PROMISING" if prom else "FAIL", "")]
        bars += [dict(source=SRC, setup=n, line=a, value=round(float(b), 5) if not isinstance(b, str) else b, ok=c if c == "" else bool(c)) for a, b, c in line]; keep += [t, rc]
    pd.DataFrame(rows).round(5).to_csv(RES / "t2_check.csv", index=False); pd.DataFrame(yrs).round(5).to_csv(RES / "t2_years.csv", index=False); pd.DataFrame(bars).to_csv(RES / "t2_bars.csv", index=False); pd.concat(keep).round(6).to_csv(RES / "t2_trades.csv", index=False)
    pd.set_option("display.width", 320, "display.max_columns", 40, "display.max_colwidth", 95); print(pd.DataFrame(rows).drop(columns="source").round(4).to_string()); print(pd.DataFrame(yrs).drop(columns="source").round(3).to_string()); print(pd.DataFrame(bars).drop(columns="source").to_string())
if __name__ == "__main__": dict(fit=fit, check=check)[sys.argv[1]]()
