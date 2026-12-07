"""Harness self-test: two toy patterns through the full standard + timings. Educational only - not financial advice.
python research/swarm_1207/harness/selftest.py  -> research/swarm_1207/harness/selftest.jsonl"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import swarmlib as S  # noqa: E402

OUT = Path(__file__).resolve().parent / "selftest.jsonl"
if OUT.exists():
    OUT.unlink()
t0 = time.time()
snaps = {w: S.load_snap(w, tods=[1000]) for w in ("T3", "T2", "X")}
t1 = time.time()
daily = {w: S.load_daily(w) for w in ("T3", "T2", "X")}
t2 = time.time()
print(f"load snap@1000 x3 windows {t1 - t0:.1f}s, daily x3 {t2 - t1:.1f}s", {w: len(p) for w, p in snaps.items()})

# toy 1: strong first 30 min (>= +0.5 ATR above the open) and above VWAP at 10:00 -> up into 15:55
ts = time.time()
r1 = S.evaluate_all(lambda w, P: (P.r_open_atr >= 0.5) & (P.vwap_atr > 0), lane="harness", pattern_id="toy1_strong_open_cont",
                    family="selftest", desc="10:00: >= +0.5 ATR above open and above VWAP -> higher at 15:55", side=1,
                    horizon="rod", outcome="dir", tods=[1000], n_tried=2, mechanism="toy (momentum continuation)", panels=snaps)
te1 = time.time() - ts
S.write_result(r1, OUT)
# toy 2: daily: close down >= 2 ATR on >= 2x volume -> next-day close higher (bounce)
ts = time.time()
r2 = S.evaluate_all(lambda w, P: (P.ret_atr <= -2) & (P.rvol >= 2), lane="harness", pattern_id="toy2_flush_bounce_d1",
                    family="selftest", desc="close down >= 2 ATR on >= 2x volume -> next-day close higher", side=1,
                    horizon="d1", outcome="dir", tods=[1600], n_tried=2, mechanism="toy (overreaction bounce)", panels=daily)
te2 = time.time() - ts
S.write_result(r2, OUT)
for r, te in ((r1, te1), (r2, te2)):
    print(r["pattern_id"], r["verdict"], f"eval {te:.1f}s (3 windows, panels preloaded)")
    for w, m in r["windows"].items():
        print(" ", w, {k: m.get(k) for k in ("n", "days", "base", "hit", "lift", "z_dm", "mean_atr")}, "R", m.get("stock_r", {}).get("avg"),
              "opt7", m.get("options", {}).get("7dte"))
