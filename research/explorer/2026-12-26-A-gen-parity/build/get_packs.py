"""Bar packs (public release assets) into SCRATCH/packs_all: 1min 2026-11-09..12-24, 1day 12-02..12-24. Educational only — not financial advice.
usage: get_packs.py SCRATCH"""
import sys, os, shutil; from pathlib import Path; from datetime import date, timedelta
sys.path.insert(0, "/home/user/MCF"); from mcf.replay import store
P = Path(sys.argv[1]) / "packs_all"; store.pack_path = lambda d, kind="1min": P / store.pack_name(d, kind)
d = date(2026, 11, 8)
while d <= date(2026, 12, 24):
    if d.weekday() < 5:
        a = store.fetch_pack(d); b = store.fetch_pack(d, "1day") if d >= date(2026, 12, 2) else None
        if not a or (d >= date(2026, 12, 2) and not b): print("no pack", d, a, b, flush=True)
    d += timedelta(days=1)
