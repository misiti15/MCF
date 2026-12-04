"""GET-only Alpaca SIP 1-minute bars for the lab universe (research/lab_symbols.txt), 2024-09-16 .. 2026-12-03, with
research/history2y/download.py itself (same request, RTH, split adjustment, format); only its 10-09 stop time is lifted.
Writes <engine root>/data/cache_hist/1Min (a scratch checkout, never /home/user/MCF). Keys from env, never logged.
Educational only - not financial advice."""
import sys
from datetime import datetime, timezone
from pathlib import Path
root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "research/history2y")); sys.path.insert(0, str(root))
import download as D
D.STOP_UTC = datetime(2099, 1, 1, tzinfo=timezone.utc)
sys.argv = ["download.py", "--start", "2024-09-16", "--end", "2026-12-04", "--workers", sys.argv[2], "--symbols", sys.argv[3]]
exec(compile(open(D.__file__).read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "dl", "exec"), vars(D))
