"""I16 / T3 2-year screen, step 2: daily table + the lab context per month (build_frames.build_context unchanged: spy_fo, qqq_fo, breadth, breadth_open, qqq_vwap over the frame rows).
On the 200-name screen breadth is the breadth of Hunch's 200 names, not of the lab universe (labelled). usage: t3_screen_build_context.py SCREEN_DIR     Educational only - not financial advice."""
import glob, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent)); import t3_screen_env as SE  # noqa: E402
BF, lib = SE.patch(sys.argv[1])
d = pd.concat([pd.read_parquet(f) for f in glob.glob(str(BF.DATA / "daily_parts" / "*.parquet"))], ignore_index=True); d = d.drop_duplicates(["symbol", "date"]); d.to_parquet(BF.DATA / "daily.parquet", index=False)
print("daily rows", len(d), "symbols", d.symbol.nunique(), min(d.date), max(d.date), "| frame months", lib.months()); BF.build_context([m for m in SE.MONTHS if m in lib.months()])
