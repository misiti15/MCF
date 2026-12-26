"""KQ-11 positive-control test of the pipeline. Educational only - not financial advice.

usage: python positive_control.py <lots.parquet from analysis/load.py> [sims=2000] [seed=7]

Plants synthetic setups with a KNOWN after-cost edge in the Live arena's own noise (since ARENA 12-02, no Graveyard):
each simulated session draws one real session at random (with replacement, so the real market-day swing is kept), the
setup is active with the activity rate of a real setup drawn once per simulation (lots per active day too), and every
lot's R is a random real lot of the SAME side on that real day, minus that side's whole-window mean (so a zero-edge
setup has expectation 0), plus the planted edge.  Gates applied to the running record, evaluated at the Friday review
(every 5th session):
  PASS  = path-to-live step 1 core: >= 15 active days, >= 60 lots, avg > 0, avg w/o best day > 0, best-day share < 50%,
          day t >= 1.5 (research/arena_1130/PLAN.md section 5; the C10 / pile-up / latch / shrunk sub-checks are not
          simulated, so real pass rates are a little lower).
  EXIT  = FOOTRACE-EXIT: >= 15 active days, >= 30 lots, avg <= 0, avg w/o best day <= 0, day t <= -1.5 -> Graveyard.
One configuration, fixed before running; nothing tuned.  Limits: 17 real sessions to resample; lots within a
setup-day are drawn independently (real same-setup lots are more alike, so real verdicts are somewhat slower).
"""
import sys, numpy as np, pandas as pd
T = pd.read_parquet(sys.argv[1]); T = T[(~T.dup) & (T.acct != "graveyard") & (T.date >= "2026-12-02")]
SIMS = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
rng = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 7)
days = sorted(T.date.unique()); ND = len(days)
pool = {s: [T[(T.date == d) & (T.side == s)].r.values - T[T.side == s].r.mean() for d in days] for s in (1, -1)}
sd = T.groupby(["strategy", "side"]).agg(active=("date", "nunique"), lots=("r", "size"), first=("date", "min")).reset_index()
sd["seated"] = sd["first"].map(lambda f: sum(d >= f for d in days)); sd = sd[sd.seated >= 8]
sd["rate"] = sd.active / sd.seated; sd["lpd"] = sd.lots / sd.active
print(f"real setups used for activity profiles: {len(sd)}; median active rate {sd.rate.median():.2f}, median lots per active day {sd.lpd.median():.1f}")
HORIZ = (20, 40, 60, 120, 250)
def one(edge, side, H=250):
    prof = sd[sd.side == side].sample(1, random_state=int(rng.integers(1 << 31))).iloc[0]
    dsum, dn = [], []; passed = exited = None
    for s in range(1, H + 1):
        if rng.random() < prof.rate:
            k = max(1, rng.poisson(prof.lpd)); p = pool[side][rng.integers(ND)]
            if len(p):
                x = rng.choice(p, k) + edge; dsum.append(x.sum()); dn.append(k)
        if s % 5 == 0 and len(dn) >= 15:
            a = np.array(dsum); n = np.array(dn); N = n.sum(); tot = a.sum(); avg = tot / N; b = a.argmax()
            wo = (tot - a[b]) / max(N - n[b], 1); m = a / n; t = m.mean() / (m.std(ddof=1) / np.sqrt(len(m)))
            if passed is None and N >= 60 and avg > 0 and wo > 0 and a[b] < 0.5 * tot and t >= 1.5: passed = s
            if exited is None and passed is None and N >= 30 and avg <= 0 and wo <= 0 and t <= -1.5: exited = s
        if passed is not None: break
    return passed, exited
rows = []
for side in (1, -1):
    for edge in (0.0, 0.05, 0.10, 0.20, 0.30):
        res = [one(edge, side) for _ in range(SIMS)]
        p = np.array([r[0] if r[0] else 10 ** 6 for r in res]); e = np.array([r[1] if r[1] else 10 ** 6 for r in res])
        r = dict(side="long" if side == 1 else "short", edge=edge)
        for h in HORIZ: r[f"pass<={h}"] = round(100 * (p <= h).mean(), 1)
        r["median sessions to pass"] = int(np.median(p)) if (p < 10 ** 6).mean() >= 0.5 else ">250"
        r["sent to Graveyard first %"] = round(100 * (e < p).mean(), 1)
        r["Graveyard by 60 %"] = round(100 * ((e <= 60) & (e < p)).mean(), 1)
        rows.append(r)
print(pd.DataFrame(rows).to_string(index=False))
