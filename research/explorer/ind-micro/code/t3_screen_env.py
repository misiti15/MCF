"""I12 / T3 2-year screen: shared set-up (I11's ../../ind-market/code/t3_screen_env.py, itself I5's screen_env.py; unchanged but for this line). The frame, context and signal code is the code checkout's own (research/history2y/build_frames.py, lib.py, research/bdi/cwt/test_b/prep.py,
mcf.research.arena / generator, mcf.strategies.setups.LabStrategy), imported READ-ONLY from MCF_ROOT; only their output folders are pointed at SCREEN_DIR (nothing is written in the checkout).
SCREEN_DIR layout: stage/ (lab universe only: one zst parquet per session from the release packs), tmp/, extra/ (ht_* 15:05-15:55 tail),
h2y/ (frames/month=*, daily_parts, daily.parquet, context/), ck/ (signals), universe.txt (which universe the screen was built on).
Months as I1: scored 2026-01, 02, 03, 08 and 09-01..15; 2025-12 and 2026-07 are warm-up only. The locked block 2024-11-01..2025-02-28 is never read.
Educational only - not financial advice."""
import os, sys
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = os.environ.get("MCF_ROOT", "/home/user/mcf-code"); sys.path[:0] = [ROOT + "/research/history2y", ROOT, ROOT + "/research/bdi/cwt/test_b", str(Path(__file__).resolve().parent)]
BLOCKS = {"b1": ("2025-12-01", "2026-03-31", ["2026-01", "2026-02", "2026-03"], 0), "b2": ("2026-07-01", "2026-09-15", ["2026-08", "2026-09"], 500)}      # first day, last day, scored months, chunk-number offset
MONTHS = ["2026-01", "2026-02", "2026-03", "2026-08", "2026-09"]; LAST = "2026-09-15"; PACK_MONTHS = ["2025-12", "2026-01", "2026-02", "2026-03", "2026-07", "2026-08", "2026-09"]


def hunch200(): return [x for x in (l.split("#")[0].strip() for l in open(ROOT + "/research/hunch/universe200.txt")) if x]
def lab(): return sorted(set(open(ROOT + "/research/lab_symbols.txt").read().split()))
def universe(X):
    """the universe the screen in X was built on: 'hunch200' (the pre-registered 200 names) or 'lab' (the full lab universe, as I1)"""
    f = Path(X) / "universe.txt"; return f.read_text().strip() if f.exists() else None
def symbols(X): return hunch200() if universe(X) == "hunch200" else lab()
def label(X): return "2-year screen, 200 Hunch names" if universe(X) == "hunch200" else "2-year screen"


def patch(X):
    """point the checkout's frame code at SCREEN_DIR/h2y; returns (build_frames, lib)"""
    import build_frames as BF, lib
    BF.DATA = lib.DATA = Path(X) / "h2y"; return BF, lib
