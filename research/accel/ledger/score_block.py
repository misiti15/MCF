"""Score one matured prediction-ledger block (ACCEL-LEDGER). Educational only - not financial advice.

    python research/accel/ledger/score_block.py --anchor 2026-12-21 [--end <last session>]
      -> research/accel/ledger/scores/<anchor>.json (+ <anchor>_rows.csv)

Builds the truth tables to a temp dir from the journals (nightly.truth, read-only; window up to --end, default the
latest session in the rosters) and runs the frozen backfill scorer score.py (byte-identical to
research/accel_1222/r2/predledger/score.py; rules in its PREREG.md) on rows/<anchor>.jsonl. Research only; never
benches, kills or gates anything (rule 26)."""
import argparse
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import nightly  # noqa: E402
import score  # noqa: E402
import writer  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--anchor", required=True)
ap.add_argument("--end", default="2099-12-31")
ap.add_argument("--ledger", default=str(HERE / "rows"))
a = ap.parse_args()
tmp = tempfile.mkdtemp()
ss, tr, _ = nightly.truth(a.end)
ss.to_csv(os.path.join(tmp, "setup_sessions.csv"), index=False)
tr.to_csv(os.path.join(tmp, "trades.csv"), index=False)
writer.TRUTH = tmp
(HERE / "scores").mkdir(exist_ok=True)
sys.argv = ["score.py", "--blocks", a.anchor, "--ledger", a.ledger,
            "--out", str(HERE / "scores" / f"{a.anchor}.json")]
score.main()
