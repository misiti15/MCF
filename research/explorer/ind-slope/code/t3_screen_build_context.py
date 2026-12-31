"""I9 / T3 2-year screen, step 2: the daily table + the lab context per scored month (build_frames.build_context of the code checkout, unchanged: spy_fo, qqq_fo, breadth, breadth_open,
qqq_vwap over the frame rows). On this screen breadth is the breadth of Hunch's 200 names, not of the lab universe (labelled). No market-data request, no R.
usage: t3_screen_build_context.py SCREEN_DIR        (after both blocks of t3_screen_build_frames.py; DRY=1 for a dry folder)        Scores 0 configurations.
Educational only - not financial advice."""
import glob, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent)); import t3_screen_env as SE  # noqa: E402
X = SE.claim(sys.argv[1]); BF, lib = SE.patch(X)
d = pd.concat([pd.read_parquet(f) for f in glob.glob(str(BF.DATA / "daily_parts" / "*.parquet"))], ignore_index=True); d = d.drop_duplicates(["symbol", "date"]); assert not d.date.astype(str).between("2024-11-01", "2025-02-28").any(), "locked block"
d.to_parquet(BF.DATA / "daily.parquet", index=False); miss = [m for m in SE.MONTHS if m not in lib.months()]
print(SE.LABEL, "| daily rows", len(d), "symbols", d.symbol.nunique(), min(d.date), max(d.date), "| frame months", lib.months(), "| scored months without frames", miss); BF.build_context([m for m in SE.MONTHS if m in lib.months()]); print("DONE | CONFIGS scored: 0")
