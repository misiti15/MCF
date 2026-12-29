"""SETUP PULSE: bars for the live era only, by running research/compass2_1216/c2_fetch.py unchanged except for its date
window (GET-only Alpaca market data, keys from env, never printed; the locked block is never requested).
    python sp_fetch.py <outdir>   then   python ../compass2_1216/c2_panel.py <outdir>
Educational only - not financial advice."""
import sys
from pathlib import Path

C2 = Path(__file__).resolve().parents[1] / "compass2_1216" / "c2_fetch.py"
src = C2.read_text()
old = 'WINS = [("2024-09-03", "2024-10-31"), ("2025-03-01", END)]'
assert old in src
sys.argv = [str(C2), sys.argv[1], "2026-12-29"]
exec(compile(src.replace(old, 'WINS = [("2026-10-06", END)]'), str(C2), "exec"), {"__name__": "__main__", "__file__": str(C2)})
