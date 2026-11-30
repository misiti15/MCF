"""VPRIMARY-1130: print the report tables from results.json / conflicts.json. Educational only - not financial advice."""
import json, sys
import numpy as np
D = sys.argv[1]
R = json.load(open(f"{D}/results.json")); C = json.load(open(f"{D}/conflicts.json"))
cols = ["R", "R_day", "R_week", "green_days", "green_3s", "green_weeks", "worst5", "maxdd", "wobd_day", "best_share", "per100k"]
print("| Book | Accts | " + " | ".join(cols) + " | naive R | rand mean / p95 / pct | lots | acct R | leader |")
print("|" + "---|" * (len(cols) + 7))
a = R["actual_primary"]
print("| actual Primary | 1 | " + " | ".join(str(a[c]) for c in cols) + " | - | - | - | - | - |")
for k, m in R["configs"].items():
    print(f"| {k} | {m['accounts']} | " + " | ".join(str(m[c]) for c in cols) +
          f" | {m['naive']['R']} | {m['random']['mean']} / {m['random']['p95']} / {m['random']['pct']} | {m['lots']} | {m['acctR']} | {m['leader']} |")
print()
print("| Book | per-lot rule / random mean / pct |")
for k, m in R["configs"].items():
    q = m["random_per_lot"]; print(f"| {k} | {q['rule']} / {q['mean']} / {q['pct']} |")
print()
print("| Book | " + " | ".join(["halt", "latch", "slots", "setup_cap", "sym_cap", "netting", "brake"]) + " |")
for k, m in R["configs"].items():
    print(f"| {k} | " + " | ".join(str(m["skips"][c]) for c in ["halt", "latch", "slots", "setup_cap", "sym_cap", "netting", "brake"]) + " |")
print()
for k in ["T10-SH", "T5-SH", "SB3-SEP"]:
    print(k, "per setup:", R["configs"][k]["per_setup"])
print()
for w, s in R["selections"].items():
    print(w, "pool", s["pool"], "SH top10:", s["SH"])
    print("   G3 top3:", s["G3"])
print()
for k in ["T10-SH-2B-MIN", "T10-SH-2B-SIDE"]:
    print(k, {w: [len(b) for b in v] for w, v in R["configs"][k]["books"].items()})
    print("  W5:", R["configs"][k]["books"]["W5"])
print()
for w in ["W2", "W3", "W4", "W5"]:
    P = C[w].values()
    sh = np.mean([p["shared"] for p in P]); op = np.mean([p["opp"] for p in P]); co = np.nanmean([p["corr"] for p in P])
    hi = sum(p["corr"] >= 0.5 for p in P); bk = sum(p["basket"] for p in P); opp_pairs = sum(p["opp"] > 0 for p in P)
    print(w, f"pairs {len(C[w])} mean shared-symday {sh:.3f} mean opp {op:.3f} pairs with any opp {opp_pairs} mean corr {co:.2f} pairs corr>=0.5 {hi} basket co-days {bk}")
F = C["final_top10_1127"]
print("final top10 (as of 11-27):", F["setups"])
for k, p in sorted(F["pairs"].items(), key=lambda kv: -kv[1]["corr"])[:8]:
    print("  ", k[:110], {a: round(b, 2) if isinstance(b, float) else b for a, b in p.items()})
print("  pairs with opposite-side overlap:", [(k[:90], round(p["opp"], 3)) for k, p in F["pairs"].items() if p["opp"] > 0][:10])
print("final split:", C["final_split_min"])
