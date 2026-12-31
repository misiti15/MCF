"""I9 / T3 2-year screen: shared set-up for t3_screen*.py (adapted from ../../ind-rs/code/screen_env.py). Not run by itself.
The frame, context and signal code is the code checkout's own (research/history2y/build_frames.py, lib.py, research/bdi/cwt/test_b/prep.py, mcf.research.arena / generator,
mcf.strategies.setups.LabStrategy), imported READ-ONLY from MCF_ROOT; only their output folders are pointed at SCREEN_DIR (nothing is written in the checkout).
SCREEN_DIR layout: tmp/, extra/ (ht_* = the 15:05-15:55 tail the exit simulation needs, done_* markers), h2y/ (frames/month=*, daily_parts, daily.parquet, context/), ck/ (signals),
universe.txt, DRY (marker: this folder holds a dry run).
Months as I1 / I5 (PREREG T3): scored 2026-01, 02, 03, 08 and 09-01..15 (92 sessions); 2025-12 and 2026-07 are warm-up only. The locked block 2024-11-01..2025-02-28 is never read.
env MCF_ROOT (code checkout, default /home/user/MCF).
env DRY=1: dry-run semantics. One block "dry" on whatever small sample of bars is local (DRY_FIRST, DRY_LAST, DRY_MONTHS; default 2026-11-13, 2026-12-30, 2026-12), R shuffled within day
before it is written and again before it is scored, outputs named t3_screen_DRY_*: every printed score is meaningless. A folder is either dry or real, never both.
Educational only - not financial advice."""
import os, sys
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = os.environ.get("MCF_ROOT", "/home/user/MCF"); HERE = Path(__file__).resolve().parent; sys.path[:0] = [ROOT + "/research/history2y", ROOT, ROOT + "/research/bdi/cwt/test_b", str(HERE)]
DRY = os.environ.get("DRY") == "1"
if DRY:
    _a, _z, _m = os.environ.get("DRY_FIRST", "2026-11-13"), os.environ.get("DRY_LAST", "2026-12-30"), os.environ.get("DRY_MONTHS", "2026-12").split(",")
    BLOCKS = {"dry": (_a, _z, _m, 900)}; MONTHS = _m; LAST = _z
else:
    BLOCKS = {"b1": ("2025-12-01", "2026-03-31", ["2026-01", "2026-02", "2026-03"], 0), "b2": ("2026-07-01", "2026-09-15", ["2026-08", "2026-09"], 500)}      # first day, last day, scored months, chunk-number offset
    MONTHS = ["2026-01", "2026-02", "2026-03", "2026-08", "2026-09"]; LAST = "2026-09-15"
FIRST = min(b[0] for b in BLOCKS.values()); assert FIRST > "2025-02-28", "locked block"
LABEL = ("DRY RUN (R shuffled within day: meaningless) - " if DRY else "") + "2-year screen, 200 Hunch names"
# the six T3 readings on the rules' own scale = columns of mcf.research.arena.indicators.compute() on the lab frame (PREREG T3: "Screen: the frame's own columns, which are what the rules see")
IND = ["slope6_atr", "emaDiff", "emaDiff_chg3", "sma20_slope_pct", "fromOpen_atr", "ret_since950_atr"]; READ = IND[:5] + ["a950_datr"]; PRIM = READ[:2]     # a950_datr = ret_since950_atr, missing on the 09:50 row
BANNER = "*** DRY=1: R is shuffled within day. Every score, slope, t and AUC printed below is MEANINGLESS (plumbing check only). ***"


def hunch200(): return [x for x in (l.split("#")[0].strip() for l in open(ROOT + "/research/hunch/universe200.txt")) if x]


def claim(X):
    """a SCREEN_DIR is dry or real, never both (so a dry signal file can never be scored as real, and the reverse)"""
    X = Path(X); X.mkdir(parents=True, exist_ok=True); m, u = X / "DRY", X / "universe.txt"
    if DRY:
        assert m.exists() or not u.exists(), f"{X} holds a real screen: give DRY=1 its own folder"; m.write_text("dry run: R shuffled within day\n")
    else: assert not m.exists(), f"{X} holds a DRY run: use another folder for the real screen (or set DRY=1)"
    u.write_text("hunch200"); return X


def patch(X):
    """point the checkout's frame code at SCREEN_DIR/h2y; returns (build_frames, lib)"""
    import build_frames as BF, lib
    BF.DATA = lib.DATA = Path(X) / "h2y"; return BF, lib


def rules(RES):
    """setup -> USES / NOT / left out, from the list written before any R (t3_live_rules.csv; env RULES = another path). Reads `group` (I1 layout) or `class` (I5 layout): USES* -> USES;
    NOT* and MARKET_ONLY -> NOT (PREREG: market-only trend and slope-in-score count as NOT); anything else (unknown) is left out and counted. Extra columns kept: kind, direction."""
    import pandas as pd
    f = Path(os.environ.get("RULES") or Path(RES) / "t3_live_rules.csv"); assert f.exists(), f"{f} missing: the USES list must exist before any R is loaded (PREREG T3)"
    R = pd.read_csv(f); c = next((c for c in ("group", "class", "cls") if c in R), None); assert c and "setup" in R, f"{f}: need columns setup and group (or class)"
    g = R[c].astype(str).str.upper().str.strip(); R["grp"] = ["USES" if v.startswith("USES") else "NOT" if v.startswith("NOT") or v == "MARKET_ONLY" else "left out" for v in g]
    return R.drop_duplicates("setup"), f
