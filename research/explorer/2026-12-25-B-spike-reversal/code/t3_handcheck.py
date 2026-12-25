"""Independent re-walk of the finalists' trades from the raw parquet bars: no engine, no lib.py, no pandas time index.
  python t3_handcheck.py t3_fit_trades.csv   (or t3_trades.csv)   -> prints 12 trades bar by bar into t3_handcheck_<file>.txt and re-checks every trade.
Only trades already in the file are read. Educational only - not financial advice."""
import glob, math, os, random, sys
import pandas as pd
RES = os.path.dirname(os.path.abspath(__file__)) + "/../results"; f = sys.argv[1]; T = pd.read_csv(f"{RES}/{f}")
B = {}; ORDER = {}
for s in ("SPY", "QQQ"):
    d = pd.concat([pd.read_parquet(x) for x in sorted(glob.glob(os.environ["B11_DATA"] + f"/{s}_*.parquet"))]); d = d[(d.date <= T.day.max()) & (d.m >= 570) & (d.m <= 955)]
    for r in d.itertuples(): B.setdefault((s, r.date), {})[r.m] = (r.o, r.h, r.l, r.c)
    ORDER[s] = sorted({k[1] for k in B if k[0] == s})
cl = lambda b, m: next(b[x][3] for x in range(m, 560, -5) if x in b)
lab = lambda m: f"{m // 60:02d}:{m % 60:02d}"
def walk(t):
    """Rebuild one trade from bars; returns dict and a text trace."""
    side_nm, wk, ent, ex = t.strategy.split("|"); W, k = int(wk[1:3]), float(wk.split("k")[1]); b = B[t.symbol, t.day]; tx = []
    # usual move: RMS of the same-clock log move over the prior 20 full sessions (the file of dates used by the study)
    full = [d for d in FULL[t.symbol] if d < t.day]; prior = full[-20:]; trig = None
    for m in range(590 + W - 5, 716, 5):
        mv = math.log(cl(b, m) / cl(b, m - W)); s = math.sqrt(sum(math.log(cl(B[t.symbol, d], m) / cl(B[t.symbol, d], m - W)) ** 2 for d in prior) / 20)
        if abs(mv) >= k * s: trig = m; break
    size = abs(cl(b, trig) - cl(b, trig - W)); up = 1 if mv > 0 else -1; side = -up if side_nm == "fade" else up
    tx.append(f"trigger bar {lab(trig)} close {cl(b, trig):.4f}, {W} min earlier {cl(b, trig - W):.4f}: move {1e4 * mv:+.1f} bp = {abs(mv) / s:.2f} x usual {1e4 * s:.1f} bp; 1R = ${size:.4f}")
    m = trig
    if ent == "third":
        m = next(j for j in range(trig + 5, trig + 65, 5) if side * (cl(b, j) - cl(b, trig)) >= size / 3 - 1e-9); tx.append(f"first close a third of the way: bar {lab(m)} close {cl(b, m):.4f} (needs {cl(b, trig) + side * size / 3:.4f})")
    e = m + 5; o = b[e][0]; stop = round(o - side * size, 6); tgt = round(o + side * size, 6) if ex == "1R" else None; tx.append(f"enter {'long' if side > 0 else 'short'} at {lab(e)} open {o:.4f}, stop {stop:.4f}" + (f", target {tgt:.4f}" if tgt else ""))
    for q in range(e, 960, 5):
        if q not in b: continue
        O, H, L, C = b[q]
        if q == 955: x, why = O, "time"; break
        near = (L <= stop if side > 0 else H >= stop); hit = tgt is not None and (round(H - tgt, 6) >= .01 if side > 0 else round(tgt - L, 6) >= .01)
        tx.append(f"  {lab(q)} O {O:.4f} H {H:.4f} L {L:.4f} C {C:.4f}" + (" STOP" if near else " TARGET" if hit else ""))
        if near: x, why = (O if side * (O - stop) < 0 else stop), "stop"; break
        if hit: x, why = tgt, "target"; break
    sell = x if side > 0 else o; c = 1e-4 * o + {"stop": max(.02, 4e-4 * x), "target": 0, "time": max(.01, 1e-4 * x)}[why] + 20.60e-6 * sell + .000195 + 2 * .00005
    R = (side * (x - o) - c) / size; tx.append(f"exit {why} at {lab(q)} {x:.4f}; before costs {side * (x - o) / size:+.4f}R, costs ${c:.4f} ({1e4 * c / o:.2f} bp), net {R:+.4f}R | engine {t.R:+.4f}R")
    return dict(entry=o, side=side, dist=size, exit=x, why=why, R=R), tx
FULL = {}
import lib                                                       # only for the list of early-close days
for s in ("SPY", "QQQ"): FULL[s] = [d for d in ORDER[s] if d not in lib.HALF and len(B[s, d]) >= 76 and 955 in B[s, d] and 570 in B[s, d]]
bad = 0; worst = 0; out = {}
for i, t in enumerate(T.itertuples()):
    r, tx = walk(t); worst = max(worst, abs(r["R"] - t.R)); ok = abs(r["entry"] - t.entry) < 1e-5 and r["side"] == t.side and abs(r["exit"] - t.raw_exit) < 1e-5 and r["why"] == t.exit_reason and abs(r["R"] - t.R) < 1e-4; bad += not ok; out[i] = tx
    if not ok: print("MISMATCH", t, tx)
random.seed(7); pick = [i for (_, _), g in T.groupby(["strategy", "exit_reason"]) for i in random.sample(list(g.index), min(3, len(g)))]
head = f"Backtester on 10-year index bars: {len(T)} trades re-walked from raw bars without the engine, {bad} mismatches, largest R difference {worst:.6f}. {len(pick)} shown. Educational only - not financial advice."
open(f"{RES}/t3_handcheck_{f.replace('.csv', '')}.txt", "w").write(head + "\n\n" + "\n\n".join(f"{T.strategy[i]} {T.symbol[i]} {T.day[i]}\n" + "\n".join(out[i]) for i in pick) + "\n"); print(head)
