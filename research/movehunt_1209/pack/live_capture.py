"""live_capture.csv from research/bdi/moves/moves.csv (research branch head, 10-29..12-09): one row per catalogued move
(which live setups caught it, R captured, miss reason) + a per-day summary block. Source: Live (run 1 journals)."""
import sys, pandas as pd, numpy as np
M = pd.read_csv("moves_latest.csv")
M["set"] = M["set"].fillna("all")
M["primary_set"] = M["set"].eq("all") | M["set"].str.startswith("lite") | M.date.eq("2026-12-03")  # one catalogue per day (lite-* from 12-03)
M["miss_class"] = M.miss_reason.fillna("").str.split(":").str[0]
M["caught"] = M.n_right.fillna(0).gt(0)
def dec_bucket(t):
    try: h, m = map(int, str(t).split(":")); x = h * 100 + m
    except Exception: return "?"
    return "pre-0950" if x < 950 else "0950-1100" if x < 1100 else "1100-1400" if x < 1400 else "1400+"
M["decision_bucket"] = M.decision.map(dec_bucket)
cols = ["date", "set", "primary_set", "side", "rank", "symbol", "decision", "decision_bucket", "extreme", "move_atr", "move_pct", "mae_before_atr",
        "adv_musd", "blackout", "earnings_dates", "caught", "caught_by", "n_right", "r_captured", "n_wrong", "r_wrong", "miss_class", "miss_reason",
        "any_trade_today", "gap", "fromOpen", "rvol", "spy_fo"]
M[[c for c in cols if c in M]].to_csv(sys.argv[1] + "/live_capture.csv", index=False)
A = M[M.primary_set]
print("days", A.date.nunique(), "moves", len(A))
print("capture overall", round(A.caught.mean(), 3), "R captured", round(A.r_captured.sum(), 2))
print(A.groupby("side").caught.mean().round(3).to_dict())
print(A.groupby("decision_bucket").agg(n=("caught", "size"), cap=("caught", "mean")).round(3).to_string())
print(A.miss_class.value_counts().to_string())
d = A.groupby("date").caught.mean().round(3); print(d.tail(10).to_string())
st = A[A.caught].caught_by.fillna("").str.replace("|", ";").str.split(";").explode().str.split(":").str[-1].value_counts().head(12); print(st.to_string())
