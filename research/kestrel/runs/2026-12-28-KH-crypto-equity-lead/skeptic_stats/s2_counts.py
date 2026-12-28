"""KH-03 stats skeptic, step 2: count every statistic row the run's scripts actually wrote, and restate the bar.
Educational only - not financial advice. Counts only; no outcome is recomputed here.

A "statistic row" = one mean with its own day t in an output file. Rows that differ only by the cost basis
(before costs / LR8 / LR8-strict) are the same signal: they are also counted once ("distinct").

Usage: python s2_counts.py > out_s2.txt
"""
import csv
import glob
import json
import math
import os

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SC = "/home/user/kh03-scratch/analyst_c"
TKEYS = ("day_t",)
COST = ("gross_R", "R_lr8", "R_strict", "gross", "lr8", "strict")


def walk(o, path, acc):
    if isinstance(o, dict):
        if "day_t" in o:
            acc.append((path, o.get("day_t"), o.get("n", o.get("n_events"))))
        for k, v in o.items():
            walk(v, path + "/" + str(k), acc)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, path + f"[{i}]", acc)
    return acc


def distinct(paths):
    out = set()
    for p in paths:
        q = p
        for c in COST:
            q = q.replace("/" + c, "/<cost>")
        out.add(q)
    return out


tot = {"dev": [0, 0], "holdout": [0, 0]}
best = []
print("JSON outputs (rows with a day t)")
for who, block, f in (("A", "dev", f"{RUN}/analyst_a/results.json"), ("A", "dev", f"{RUN}/analyst_a/results_expl.json"),
                      ("C", "dev", f"{SC}/c2_results.json"), ("C", "dev", f"{SC}/c3_results.json"),
                      ("C", "dev", f"{SC}/c4_results.json"), ("C", "dev", f"{SC}/c5_results.json"),
                      ("freeze", "dev", f"{RUN}/holdout/dev_results.json"),
                      ("holdout run", "holdout", f"{RUN}/holdout/holdout_results.json")):
    if not os.path.exists(f):
        print("  missing", f)
        continue
    a = walk(json.load(open(f)), "", [])
    dd = distinct([p for p, _, _ in a])
    tot[block][0] += len(a)
    tot[block][1] += len(dd)
    ts = sorted([(t, p) for p, t, _ in a if isinstance(t, (int, float)) and t == t], reverse=True)
    best += [(t, who, block, os.path.basename(f) + p) for t, p in ts[:6]]
    print(f"  {who:11s} {block:7s} {os.path.basename(f):22s} rows {len(a):4d} | distinct (cost bases merged) {len(dd):4d}")

print("Analyst B csv tables (DEV)")
for f in sorted(glob.glob(f"{RUN}/analyst_b/*.csv")):
    r = list(csv.DictReader(open(f)))
    tcols = [c for c in r[0].keys() if c == "day_t" or c.endswith("_t") and c not in ("share_close_t", "med_ev_close_t", "implied_bp_close_t", "made_bp_close_t")]
    if not tcols:
        continue
    n = len(r) * len(tcols)
    if "col" in r[0]:
        keyc = [c for c in r[0].keys() if c not in ("col", "n", "sess", "avg", "day_t", "wo_best", "wo_top2", "best_share", "win", "rows")]
        dd = {tuple(x[c] for c in keyc) + (("<cost>",) if any(k in x["col"] for k in ("gross", "lr8", "strict", "R")) else (x["col"],)) for x in r}
        nd = len(dd)
    else:
        nd = n
    tot["dev"][0] += n
    tot["dev"][1] += nd
    for x in r:
        for c in tcols:
            try:
                best.append((float(x[c]), "B", "dev", os.path.basename(f) + ":" + "|".join(str(v) for k, v in x.items() if k in ("h", "cell", "group", "set", "side", "row", "col", "delay", "symbol", "bucket", "tier"))))
            except ValueError:
                pass
    print(f"  {os.path.basename(f):34s} rows {n:4d} | distinct {nd:4d}")

print("\nTOTAL statistic rows written:")
for b, (n, nd) in tot.items():
    print(f"  {b:8s} rows with a day t {n:5d} | distinct signals (cost bases merged) {nd:5d}")
print("  (rows overlap across analysts: the 24 gated cells are in A, C and the freeze; the numbers are upper counts)")
print("  plus Analyst C's randomisation nulls: 3 (P0) + 5 cells x 1 = 8 nulls x 5,000 draws (not rows with a t)")

print("\nBar sqrt(2 ln N) restated (one-sided day t):")
norm_sf = lambda x: 0.5 * math.erfc(x / math.sqrt(2))
for lab, N in (("holdout cells frozen", 3), ("gated grid (registered DEV N)", 24), ("registered configurations", 47),
               ("run's own count, registered + exploratory", 190), ("family after the run", 218),
               ("distinct holdout rows written", tot["holdout"][1]), ("holdout rows written", tot["holdout"][0]),
               ("distinct DEV rows written", tot["dev"][1]), ("DEV rows written", tot["dev"][0])):
    bar = max(1.5, math.sqrt(2 * math.log(N)))
    fw = 1 - (1 - norm_sf(bar)) ** N
    bonf = None
    # Bonferroni 5% one-sided critical z
    lo, hi = 0.0, 8.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if norm_sf(mid) > 0.05 / N:
            lo = mid
        else:
            hi = mid
    print(f"  N = {N:5d} ({lab:42s}) bar {bar:.2f} | chance that at least one of N independent null rows clears it {100 * fw:4.1f}% | Bonferroni-5% z {hi:.2f}")

print("\nLargest day t among everything written (context for 'best of N'):")
for t, who, block, p in sorted(best, reverse=True)[:25]:
    print(f"  t {t:+.2f} | {who} {block} | {p}")
