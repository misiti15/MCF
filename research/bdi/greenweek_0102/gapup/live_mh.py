"""GW9 gapup - Live Move Hunt by SPY open type (research/bdi/moves/moves.csv, 2026-10-29..12-31; top 25 per side per session,
sets 'all' and 'tradable' = earnings-blackout names removed). Source: Live (catalogue from Live session bars; capture from the
live journals, after costs as booked: pnl_adj). SPY gap = SIP daily open / prior close - 1 (Alpaca market-data GET, spy_live_daily.csv).
Descriptive, 0 configs. Usage: python live_mh.py <scratch>. Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
S = Path(sys.argv[1])
C = pd.read_csv(S / "moves.csv")
# unify the catalogue versions: 'all' = set all (10-29..12-02) + lite-* (12-03..12-31, same top 25 per side; setup names not stored, account only);
# 'tradable' = set tradable to 12-03 (re-ranked without blackout names) + the lite rows with blackout == 0 from 12-04 (NOT re-ranked: < 50 per session)
C["blackout"] = C.blackout.astype(str).isin(["True", "1", "1.0"])
L = C[C.set.str.startswith("lite")]
C = pd.concat([C[C.set == "all"], L.assign(set="all"), C[C.set == "tradable"], L[(~L.blackout) & (L.date > "2026-12-03")].assign(set="tradable")], ignore_index=True)
b = pd.read_csv(S / "spy_live_daily.csv", index_col=0)
C["spy_gap"] = C.date.map(b.gap); C["spy_oc"] = C.date.map(b.oc)
C["dt"] = np.where(C.spy_gap >= 0.30, "gap-up", np.where(C.spy_gap <= -0.30, "gap-down", "flat"))
C["caught"] = C.n_right > 0; C["early"] = C.decision <= "09:45"; C["post950"] = C.decision >= "09:50"
C["sg"] = np.where(C.side == "long", 1, -1); C["gap_with"] = np.sign(C.gap) == C.sg; C["fo_with"] = np.sign(C.fromOpen) == C.sg
print("sessions:", C.groupby("dt").date.nunique().to_dict(), "| total", C.date.nunique())
print("gap-up sessions (SPY gap %, open->close %):", {d: (round(b.gap[d], 2), round(b.oc[d], 2)) for d in sorted(C[C.dt == "gap-up"].date.unique())})
for sset in ("all", "tradable"):
    X = C[C.set == sset]
    print(f"\n== set {sset}: capture by SPY open type")
    print(X.groupby("dt").apply(lambda x: pd.Series({"sessions": x.date.nunique(), "moves": len(x), "caught": x.caught.sum(), "capture": x.caught.mean(),
        "R_captured": x.r_captured.sum(), "R_per_session": x.r_captured.sum() / x.date.nunique(), "wrong_side_lots": x.n_wrong.sum(), "R_wrong": x.r_wrong.sum(),
        "move_atr": x.move_atr.mean(), "decided<=09:45": x.early.mean(), "gap_with_move": x.gap_with.mean(), "fromOpen_with": x.fo_with.mean()}), include_groups=False).round(3).to_string())
    print(f"-- {sset}: by type x side"); print(X.groupby(["dt", "side"]).apply(lambda x: pd.Series({"moves": len(x), "capture": x.caught.mean(), "R_captured": x.r_captured.sum(),
        "R_wrong": x.r_wrong.sum(), "move_atr": x.move_atr.mean(), "early": x.early.mean(), "gap_with": x.gap_with.mean(), "fo_with": x.fo_with.mean()}), include_groups=False).round(3).to_string())
    print(f"-- {sset}: moves decided at/after 09:50 only"); Y = X[X.post950]
    print(Y.groupby("dt").apply(lambda x: pd.Series({"moves": len(x), "capture": x.caught.mean(), "R_captured": x.r_captured.sum(), "move_atr": x.move_atr.mean()}), include_groups=False).round(3).to_string())
    print(f"-- {sset}: before / from ARENA (2026-12-02), gap-up sessions")
    G = X[X.dt == "gap-up"]; G = G.assign(era=np.where(G.date >= "2026-12-02", "from 12-02", "before 12-02"))
    print(G.groupby("era").apply(lambda x: pd.Series({"sessions": x.date.nunique(), "moves": len(x), "capture": x.caught.mean(), "R_captured": x.r_captured.sum()}), include_groups=False).round(3).to_string())
G = C[(C.set == "all") & (C.dt == "gap-up")]
print("\ngap-up miss reasons (all):", G.miss_reason.str.split(":").str[0].value_counts().to_dict())
print("gap-up per session (all): capture / R captured / R wrong side")
print(G.groupby("date").apply(lambda x: pd.Series({"spy_gap": x.spy_gap.iloc[0], "spy_oc": x.spy_oc.iloc[0], "capture": x.caught.mean(), "R_cap": x.r_captured.sum(), "R_wrong": x.r_wrong.sum(),
      "long_move": x[x.side == "long"].move_atr.mean(), "short_move": x[x.side == "short"].move_atr.mean()}), include_groups=False).round(2).to_string())
# which setups caught gap-up movers
rows = []
for _, r in G[G.caught].iterrows():
    su = sorted({c.split(":", 1)[1] for c in str(r.caught_by).split(";") if ":" in c})
    for s in su: rows.append((s, r.date, r.side, r.r_captured / max(1, len(su))))
K = pd.DataFrame(rows, columns=["setup", "date", "side", "r_share"])
print("\nsetups that caught gap-up movers ('all' set; R = the move's captured R split equally over the setups that caught it):")
print(K.groupby("setup").agg(moves=("date", "size"), sessions=("date", "nunique"), r=("r_share", "sum")).sort_values("moves", ascending=False).head(25).round(2).to_string())
fam = K.setup.str.extract(r"^(GEN|CWT\d+|L\d+|RW\w*?|NM|ULT|[A-Za-z]+)")[0]
print("\nby family:"); print(K.assign(fam=fam).groupby(["fam", "side"]).agg(moves=("date", "size"), r=("r_share", "sum")).round(2).to_string())
print("\ngap-up tradable movers: stock gap bucket x side (n, move ATR, capture)")
T = C[(C.set == "tradable") & (C.dt == "gap-up")]
print(T.groupby([pd.cut(T.gap, [-50, -1.5, 0, 1.5, 4, 50]), "side"], observed=True).agg(n=("caught", "size"), move=("move_atr", "mean"), capture=("caught", "mean")).round(2).to_string())
print("Educational only - not financial advice.")
