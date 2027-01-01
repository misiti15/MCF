# 1231: copy of research/bdi/1230 (date + inputs only) unless noted.
# 1231: EARN-recent window = 12-28..12-30 (prior 3 sessions).
# 1230: copy of research/bdi/1223 (date + inputs only) unless noted.
# 1230: optional argv[1] = date (12-28 / 12-29 back-fill, reads mh_top_<dd>.csv); EARN-recent window = the prior 3 sessions of the date.
# 1223: copy of research/bdi/1222 (date + inputs only) unless noted.
"""BDI 1222: append today's Move Hunt rows (mh_top.csv) to research/bdi/moves/moves.csv and tag earnings-reaction moves
from the new calendar (research/earnings_cal_1222/earnings_calendar.csv): EARN = an event whose reaction_date is today;
EARN-recent = reaction_date in the prior 3 sessions (12-18..12-22); the column earnings_dates carries the calendar's
reaction date (the live blackout flag stays in `blackout`). Date notices are not events (calendar rule). Educational only."""
from pathlib import Path
import sys, pandas as pd
H = Path(__file__).resolve().parent; R = H.parents[1]; D = sys.argv[1] if len(sys.argv) > 1 else "2026-12-31"; BF = len(sys.argv) > 1
M = pd.read_csv(H / (f"mh_top_{D[-2:]}.csv" if BF else "mh_top.csv")); E = pd.read_csv(R / "earnings_cal_1222" / "earnings_calendar.csv")
E = E[(E.reaction_date >= {"2026-12-28": "2026-12-22", "2026-12-29": "2026-12-23"}.get(D, "2026-12-28")) & (E.reaction_date <= D)]
last = E.sort_values("reaction_date").groupby("symbol").reaction_date.last()
M["earnings_dates"] = M.symbol.map(last)
M["earn_tag"] = M.earnings_dates.map(lambda d: "" if pd.isna(d) else ("EARN" if d == D else "EARN-recent"))
for sset, X in (("all", M), ("tradable (live blackout out)", M[M.blackout == 0]), ("tradable and no calendar earnings", M[(M.blackout == 0) & (M.earn_tag == "")])):
    c = X[X.miss_reason == "caught"]; print(f"{sset}: {len(c)}/{len(X)} = {len(c)/len(X):.0%}, R {c.r_captured.sum():+.2f}")
ng = M[(M.miss_reason == "caught") & M.caught_by.fillna("").map(lambda s: any(a != "GY" for a in s.split("|")))]
print(f"caught by a non-Graveyard account: {len(ng)}/{len(M)} ({', '.join(ng.symbol)})")
print("calendar-tagged moves:", M.loc[M.earn_tag != "", ["side", "symbol", "decision", "move_atr", "blackout", "miss_reason", "earn_tag", "earnings_dates"]].to_string(index=False))
print("decided before 09:50:", int((M.decision < "09:50").sum()), "of", len(M), "; median move", M.move_atr.median(), "ATR")
mv = R / "bdi" / "moves" / "moves.csv"; old = pd.read_csv(mv, low_memory=False); old = old[old.date != D]
add = M.reindex(columns=old.columns); add["blackout"] = M.blackout.astype(bool); add["any_trade_today"] = M.any_trade_today.astype(bool)
assert not (pd.read_csv(mv, usecols=["date"]).date == D).any(), "already appended"
add.to_csv(mv, mode="a", header=False, index=False); print("moves.csv rows", len(old) + len(add), "(+", len(add), ", appended)")
print("Educational only - not financial advice.")
