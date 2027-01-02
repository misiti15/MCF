"""WK-01 / KQ-12 table (report only, no gate, no threshold): raw and market-adjusted record of every FOOTRACE-EXIT,
RETIRE-R3, GY-LIFE and watch-list name, fixed columns.

usage (cwd = a checkout of the CODE branch):
    python <research>/research/week_review_1231/kq12/kq12.py <research root> <dbdir> <packdir> <outdir>
  <dbdir>   journal.db (= mcf-data) + mcf-data-<acct>.db, exported read-only from the state branches
  <packdir> Live-session 1-minute packs + spy-2026-12-02 / -12-15 patches (KQ-10 code/fetch_packs.py)

Source: Live (journal run 1 / kind paper, closed lots, every account incl. the Graveyard, identical signals counted
once), LR8 R after costs. Loader and market-adjusted lots = KQ-10 build_panel.load / add_madj UNCHANGED, with the beta
helpers taken from mcf/analytics/madj.py (the module build_panel's madj_copy.py is a copy of). Raw columns =
mcf.report.footrace.setup_stats; the same function is fed the adjusted R for the adjusted columns. Sessions needed =
mcf.analytics.madj.sessions_needed (80% power, two-sided 5%) for an edge the size of the record's own per-day mean.
Names: review lists from wk01/footrace.json (regenerated on journals through 12-31); watch list = the other names in
research/bdi/greenweek_0102/reddrag/out/rule_check.csv (GW8 heavy red-day drag + forward-book contributors), fixed.
A measurement only: market-adjusted R is not a gate, a hedge or a promotion rule. Locked block not read.
Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd

RES, D, PACK, OUT = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4])
sys.path.insert(0, ".")
import mcf.analytics.madj as MA
sys.modules["madj_copy"] = MA                       # build_panel imports its copy by this name
sys.path.insert(0, str(RES / "research/kestrel/runs/2026-12-31-KQ-partial-pooling/code"))
import build_panel as bp
from mcf.report import footrace as FR

OUT.mkdir(parents=True, exist_ok=True)
LBL = {"primary": "H", "testing": "G", "testing2": "A", "explore1": "B", "livelab": "C", "testingd": "D",
       "testinge": "E", "testingf": "F", "gen": "Gen", "graveyard": "GY"}
T = bp.load(D)
T = T[T.date <= "2026-12-31"].reset_index(drop=True)
T, facts = bp.add_madj(T, PACK)
U = T[~T.dup].copy()
ft = json.load(open(RES / "research/week_review_1231/wk01/footrace.json"))
reps = json.load(open(RES / "research/week_review_1231/wk01/arena_reps.json"))["setups"]
lists, acct = {}, {}
for e in ft["exit_review"]:
    lists.setdefault(e["setup"], []).append("FOOTRACE-EXIT"); acct[e["setup"]] = LBL[e["account"]]
for e in ft["retire_review"]:
    lists.setdefault(e["setup"], []).append("RETIRE-R3"); acct[e["setup"]] = "/".join(LBL[a] for a in e["accounts"])
for e in ft["archive_review"]:
    lists.setdefault(e["setup"], []).append("GY-LIFE"); acct.setdefault(e["setup"], "GY")
rc = pd.read_csv(RES / "research/bdi/greenweek_0102/reddrag/out/rule_check.csv")
for s, a in zip(rc.setup, rc.accts_now):
    if s not in lists:
        lists[s] = ["WATCH"]; acct[s] = a
names = list(lists)
X = U[U.strategy.isin(names)]


def cols(g, col):
    x = g[["strategy", "date", col]].dropna().rename(columns={col: "r"})
    if not len(x):
        return {}
    s = FR.setup_stats(x).iloc[0].to_dict()
    ds = MA.day_stats(x, "r", "date")
    n = s["n"]
    edge = abs(ds["avg_day_mean"]) if ds["avg_day_mean"] is not None else None
    need = MA.sessions_needed(ds["sd_day_mean"], edge) if ds["sd_day_mean"] else None
    return {"n": n, "days": s["days"], "total": s["total_r"], "avg": s["avg_r"], "wo1": s["wo_avg_r"], "wo2": s["wo2_avg_r"],
            "best_share": s["best_share"], "t": s["t_day"] if s["days"] > 2 else None,
            "shrunk150": n / (n + 150) * s["avg_r"] + 150 / (n + 150) * (-0.10), "last10": s["last10_r"],
            "day_mean": ds["avg_day_mean"], "sd_day_mean": ds["sd_day_mean"], "need": need}


rows = []
for s in names:
    g = X[X.strategy == s]
    raw, adj = cols(g, "r"), cols(g, "r_adjb")
    rp = reps.get(s) or {}
    rows.append({"setup": s, "list": "+".join(lists[s]), "acct": acct[s], "active_days": rp.get("active_days"),
                 "adj_cover": (adj.get("n", 0) / raw["n"]) if raw.get("n") else None,
                 "mkt_total": float(g.mkt_rb.sum(skipna=True)), "side": "long" if g.side.mean() > 0 else "short",
                 **{"raw_" + k: v for k, v in raw.items()}, **{"adj_" + k: v for k, v in adj.items()}})
R = pd.DataFrame(rows)
order = {"FOOTRACE-EXIT": 0, "RETIRE-R3+GY-LIFE": 1, "RETIRE-R3": 1, "GY-LIFE": 2, "WATCH": 3}
R["_o"] = R.list.map(order); R = R.sort_values(["_o", "raw_total"]).drop(columns="_o")
R.to_csv(OUT / "table.csv", index=False, float_format="%.6f")

# RW7 per session (raw and adjusted) from the owner's 12-11 tap on, for the card
rw = U[(U.strategy == "RW7-gapdn-bounce-early-short-FD") & (U.date >= "2026-12-02")]
ps = rw.groupby("date").agg(lots=("r", "size"), raw_R=("r", "sum"), adj_R=("r_adjb", "sum"), adj_lots=("r_adjb", "count"),
                            spy_pct=("spy_ret", lambda v: 100 * v.mean()))
ps.to_csv(OUT / "rw7_sessions.csv", float_format="%.3f")
# parity with REVIEW.md / GW8
AH = U[(U.acct != "graveyard") & (U.acct != "gen") & (U.date >= "2026-12-02")]
par = {"AH_R_since_1202": round(float(AH.r.sum()), 1), "AH_lots": int(len(AH)), "AH_week_1228": round(float(AH[AH.date >= "2026-12-28"].r.sum()), 1),
       "lots_counted_once": int(len(U)), "sessions": int(U.date.nunique()), "first": U.date.min(), "last": U.date.max(),
       "adj_cover_all": round(float(U.r_adjb.notna().mean()), 4), "stop_mismatch": int(U.stop_mismatch.sum()),
       "exit_after_pack": int(U.exit_after_pack.sum()), "rows": len(R)}
json.dump(par, open(OUT / "parity.json", "w"), indent=1)
facts.to_csv(OUT / "pack_facts.csv", index=False)
print(par)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
print(R[["setup", "list", "acct", "raw_n", "raw_days", "raw_total", "raw_avg", "adj_avg", "raw_wo1", "adj_wo1", "raw_t", "adj_t", "raw_need", "adj_need", "adj_cover"]].to_string())
print(ps.to_string())
