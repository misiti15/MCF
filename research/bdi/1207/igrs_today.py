"""BDI 1207 0a precursor check on today's Move Hunt rows (mh_rows.parquet from mh.py): IGRS rule at the 09:50 decision (gap >= +1.0%,
below own open, SPY gap -0.44% qualifies) - hit rate of a >= 1.0 / >= 0.75 ATR drop within 90 min vs the base rate of all 09:50
rows; plus the in-sample 1-min t1s1 proxy is NOT computed (lab geometry only in the 2-year test). Usage: python igrs_today.py <scratch>."""
import sys, pandas as pd
R = pd.read_parquet(sys.argv[1].rstrip("/") + "/mh_rows.parquet"); R = R[(R.m0 == 20) & ~R.blackout & ~R.symbol.isin(["SPY", "QQQ", "IWM"])]
A = R[(R.gap >= 1.0) & (R.fromOpen < 0)]
for k in (1.0, 0.75):
    print(f">= {k} ATR drop by 11:20: rule {(A.dn_atr >= k).mean():.1%} ({int((A.dn_atr >= k).sum())}/{len(A)}) vs base {(R.dn_atr >= k).mean():.1%} ({int((R.dn_atr >= k).sum())}/{len(R)})")
print(f"mean drop rule {A.dn_atr.mean():.2f} ATR vs base {R.dn_atr.mean():.2f}; mean rise rule {A.up_atr.mean():.2f} vs base {R.up_atr.mean():.2f}")
print(A.sort_values("dn_atr", ascending=False)[["symbol", "gap", "fromOpen", "dn_atr", "up_atr"]].head(12).round(2).to_string(index=False))
print("ONE day, hindsight; nominates the rule only. Educational only - not financial advice.")
