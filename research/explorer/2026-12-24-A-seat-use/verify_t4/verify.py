"""Independent re-computation of T4 from journal.db + frozen setups files (not the shared CSVs, not t4.py). Live paper only.
Educational only - not financial advice.   python3 verify.py <scratchpad root>"""
import json, os, sqlite3, sys
from collections import defaultdict
from zoneinfo import ZoneInfo
from datetime import datetime
import numpy as np
R = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
AH = dict(H="primary", G="testing", A="testing2", B="explore1", C="livelab", D="testingd", E="testinge", F="testingf")
ALL = dict(AH, Gen="gen", GY="graveyard"); ET = ZoneInfo("America/New_York")
FIT = ["2026-12-%02d" % d for d in (7, 8, 9, 10, 11, 14, 15, 16)]; HO = ["2026-12-%02d" % d for d in (17, 18, 21, 22, 23, 24)]
DAYS = FIT + HO; EX = HO[:-1]; HALF = HO[-1]
FREE = dict(zip(HO, (20, 24, 11, 2, 13, 27)))
en = defaultdict(dict); first = {}; bench = 0
for k, a in ALL.items():
    for n in sorted(os.listdir(f"{R}/data/tree/{a}/setups")):
        d = n[:10]
        if not "2026-10-06" <= d <= HALF: continue
        s = {x for x, v in json.load(open(f"{R}/data/tree/{a}/setups/{n}"))["strategies"].items() if v.get("enabled")}
        en[d][k] = s
        for x in s: first[x] = min(first.get(x, "9"), d)
rows = []; opened = 0
for k, a in ALL.items():
    c = sqlite3.connect(f"file:{R}/data/tree/{a}/journal.db?mode=ro", uri=True)
    for s, y, sd, d, e, x in c.execute("select strategy,symbol,side,date,entry_time,exit_time from trades where run_id=1 and date>='2026-10-06'"):
        d = d[:10]; first[s] = min(first.get(s, "9"), d)
        if d in DAYS:
            t = datetime.fromisoformat(str(e).replace("Z", "+00:00")); t = t.astimezone(ET) if t.tzinfo else t
            opened += x is None; rows.append((d, k, s, y, 1 if str(sd).lower() in ("1", "long", "buy", "1.0") else -1, t.timestamp()))
seat = {d: set().union(*(en[d][k] for k in AH)) for d in DAYS}
empty = {d: 200 - sum(len(en[d][k]) for k in AH) for d in DAYS}
allseat = set().union(*seat.values())
arr = {s: f for s, f in first.items() if f >= DAYS[0] and s in allseat}
FA = sorted(s for s in arr if arr[s] <= FIT[-1]); HA = sorted(s for s in arr if arr[s] > FIT[-1])
MOVES = sorted(s for s in allseat if s not in arr and s not in set().union(*(seat_ for d, seat_ in ((d, set().union(*(en[d][k] for k in AH))) for d in ("2026-12-02", "2026-12-03", "2026-12-04")))))
def idx(scope): 
    K = defaultdict(lambda: defaultdict(set))
    for d, k, s, y, sd, t in rows:
        if k in scope: K[d][(y, sd)].add(s)
    return K
SC = list(AH) + ["Gen"]; K = idx(SC); KG = idx(list(ALL)); KS = defaultdict(lambda: defaultdict(set))
for d in K:
    for (y, sd), v in K[d].items(): KS[d][y] |= v              # symbol only, either side
def F(d, drop=(), mode="strict", K=K):
    drop = set(drop); o = set()
    for v in K[d].values():
        v = v - drop
        if mode == "raw" or len(v) == 1: o |= v
    return o
act = lambda ds, **k: sum(len(F(d, **k)) for d in ds)
def marg(A, ds, **k): return np.array([[len(F(d, **k)) - len(F(d, (a,), **k)) for d in ds] for a in A])
def grp(A, ds, other=(), **k): return sum(len(F(d, other, **k)) - len(F(d, set(A) | set(other), **k)) for d in ds)
sd_ = lambda A, ds: np.array([[a in seat[d] for d in ds] for a in A], int)
nF, mF = sd_(FA, FIT), marg(FA, FIT); nH, mH = sd_(HA, HO), marg(HA, HO)
c1 = [i for i, a in enumerate(FA) if arr[a] == FIT[0]]; c2 = [i for i, a in enumerate(FA) if arr[a] != FIT[0]]
loo = {a: (mF.sum() - mF[i].sum()) / (nF.sum() - nF[i].sum()) for i, a in enumerate(FA)}
inc = {d: [s for k in SC for s in en[d][k] if s not in arr] for d in DAYS}
activ = lambda d: len({s for v in K[d].values() for s in v} & set(inc[d])) / len(set(inc[d]))
scale = min(1, activ(HALF) / (sum(len({s for v in K[d].values() for s in v} & set(inc[d])) for d in EX) / sum(len(set(inc[d])) for d in EX)))
pct = lambda r, seats, ds, sc=scale, **k: round(100 * r * sum(seats[d] * (sc if d == HALF else 1) for d in ds) / act(ds, **k), 3)
both = lambda r, seats=FREE, **k: [pct(r, seats, HO, **k), pct(r, seats, EX, **k)]
isgen = lambda a: a.startswith("GEN-") and "-WB" not in a
rates = {"net_marginal": mF.sum() / nF.sum(), "net_group": grp(FA, FIT) / nF.sum(),
         "gross": sum(a in F(d) for a in FA for d in FIT) / nF.sum(),
         "cohort_1207_marginal(leave 12-15 out)": mF[c1].sum() / nF[c1].sum(), "cohort_1215_marginal(leave 12-07 out)": mF[c2].sum() / nF[c2].sum(),
         "drop_one_arrival_min": min(loo.values()),
         "picks_only": sum(mF[i].sum() for i, a in enumerate(FA) if isgen(a)) / sum(nF[i].sum() for i, a in enumerate(FA) if isgen(a)),
         "copies_only": sum(mF[i].sum() for i, a in enumerate(FA) if not isgen(a)) / sum(nF[i].sum() for i, a in enumerate(FA) if not isgen(a)),
         "drop_one_session_min": min((mF.sum() - mF[:, j].sum()) / (nF.sum() - nF[:, j].sum()) for j in range(8))}
rng = np.random.default_rng(7)
def boot(n, m, cs, sess=True, arrv=True, B=4000, denom=None):
    o = []
    for _ in range(B):
        i = np.concatenate([rng.choice(c, len(c)) if arrv else np.array(c) for c in cs]); j = rng.integers(0, n.shape[1], n.shape[1]) if sess else np.arange(n.shape[1])
        a, b = m[np.ix_(i, j)].sum(), n[np.ix_(i, j)].sum()
        if b: o.append(a / b)
    return np.array(o)
bp = boot(nF, mF, [c1, c2]); b1 = boot(nF[c1], mF[c1], [list(range(len(c1)))]); b2 = boot(nF[c2][:, 6:], mF[c2][:, 6:], [list(range(len(c2)))])
def full(br, ds):   # hold-out sessions resampled in numerator and denominator together
    A = np.array([len(F(d)) for d in ds]); w = np.array([FREE[d] * (scale if d == HALF else 1) for d in ds]); o = []
    for r in br:
        j = rng.integers(0, len(ds), len(ds)); o.append(100 * r * w[j].sum() / A[j].sum())
    return [round(float(x), 2) for x in np.percentile(o, [2.5, 97.5])]
ci = lambda b: [round(float(x), 3) for x in np.percentile(b, [2.5, 97.5])]
SUP = dict(zip(HO, (5, 5, 0, 2, 11, 11))); SUPH = dict(zip(HO, (14, 14, 9, 2, 13, 20)))
nm = {}
for name, kw in (("others incl. Graveyard", dict(K=KG)), ("symbol only (either side counts as overlap)", dict(K=KS))):
    m = marg(FA, FIT, **kw); r = m.sum() / nF.sum(); lo = min((m.sum() - m[i].sum()) / (nF.sum() - nF[i].sum()) for i in range(24)); mh = marg(HA, HO, **kw)
    den = {ds[-1]: sum(len([s for s in F(d, **kw) if s in inc[d] or s in arr]) for d in ds) for ds in (HO, EX)}
    nm[name] = dict(rate=r, lowest=lo, pct_i_lowest=[round(100 * lo * sum(FREE[d] * (scale if d == HALF else 1) for d in ds) / den[ds[-1]], 2) for ds in (HO, EX)], holdout_rate=mh.sum() / nH.sum())
rl = min(loo.values()); hr = mH.sum() / nH.sum(); pooled = (mF.sum() + mH.sum()) / (nF.sum() + nH.sum())
cap = lambda sc: sum((sc if d == HALF else 1) * nH[:, j].sum() for j, d in enumerate(HO))
# exact-ish test: is hold-out rate below fit rate? permute arrivals' cohort membership
tot = np.r_[mF.sum(1), mH.sum(1)]; ns = np.r_[nF.sum(1), nH.sum(1)]; obs = hr - mF.sum() / nF.sum(); cnt = 0
for _ in range(20000):
    p = rng.permutation(44); cnt += tot[p[24:]].sum() / ns[p[24:]].sum() - tot[p[:24]].sum() / ns[p[:24]].sum() <= obs
bb = boot(nH, mH, [[i for i, a in enumerate(HA) if arr[a] == x] for x in ("2026-12-17", "2026-12-21")])
gh = [a for a in HA if arr[a] == "2026-12-21"]; ch = [a for a in HA if arr[a] == "2026-12-17"]
out = dict(note="Live paper, LR8 not needed (counts). Testing A-H + Setup Generator. Educational only - not financial advice.",
  arrivals={d: sum(v == d for v in arr.values()) for d in sorted(set(arr.values()))}, fit_seat_days=int(nF.sum()), holdout_seat_days=int(nH.sum()), moves_not_arrivals=MOVES,
  empty={d: empty[d] for d in HO}, empty_total=[sum(empty[d] for d in HO), sum(empty[d] for d in EX)], free_total=[sum(FREE.values()), sum(FREE[d] for d in EX)], open_trades_dropped_elsewhere=opened,
  actual_strict={d: len(F(d)) for d in HO}, actual_total=[act(HO), act(EX)], actual_AH_scope=[sum(len(F(d) & seat[d]) for d in ds) for ds in (HO, EX)], actual_raw=[act(HO, mode="raw"), act(EX, mode="raw")],
  scale_1224=scale, net_counts=dict(marginal=int(mF.sum()), group=grp(FA, FIT)), rates=rates, loo_worst=min(loo, key=loo.get),
  case_i_pct={k: both(v) for k, v in rates.items()}, case_ii_pct_lowest=both(rl, empty), supply_cap_pct_lowest=both(rl, SUP), supply_cap_held_pct_lowest=both(rl, SUPH),
  case_i_pct_AH_denominator=[round(100 * rl * sum(FREE[d] * (scale if d == HALF else 1) for d in ds) / sum(len(F(d) & seat[d]) for d in ds), 2) for ds in (HO, EX)],
  no_halfday_scaling=pct(rl, FREE, HO, 1), break_even_rate=[.1 / pct(1, FREE, HO) * 100, .1 / pct(1, FREE, EX) * 100],
  rate_range95=dict(pooled=ci(bp), c1207=ci(b1), c1215=ci(b2)),
  case_i_range95=dict(pooled=[full(bp, HO), full(bp, EX)], c1207=[full(b1, HO), full(b1, EX)], c1215=[full(b2, HO), full(b2, EX)]),
  alternative_fresh=nm,
  holdout_check=dict(net=int(mH.sum()), net_ex=int(mH[:, :-1].sum()), group=grp(HA, HO), gross=sum(a in F(d) for a in HA for d in HO), rate=hr, rate_range95=ci(bb),
     forecast=mF.sum() / nF.sum() * cap(scale), forecast_ex=mF.sum() / nF.sum() * nH[:, :-1].sum(), copies_net=int(marg(ch, HO).sum()), picks_net=int(marg(gh, HO).sum()),
     net_by_session=dict(zip(HO, map(int, mH.sum(0)))), raw=int(marg(HA, HO, mode="raw").sum()), diff=obs, permutation_p_one_sided=cnt / 20000),
  case_i_at_holdout_rate=both(hr), case_i_at_all44_rate=[pooled, *both(pooled)],
  fit_arrivals_on_holdout=[int(marg(FA, HO).sum()), int(sd_(FA, HO).sum())])
# loose freshness (item 23): no other setup in the same symbol+side in the prior 10 minutes, same-minute ties not fresh
E = defaultdict(lambda: defaultdict(list))
for d, k, s, y, sd, t in rows:
    if k in SC: E[d][(y, sd)].append((t, s))
def L(d, drop=()):
    return {s for v in E[d].values() for t, s in v if s not in drop and not any(o != s and o not in drop and u >= t - 600 and u // 60 <= t // 60 for u, o in v)}
base = {d: len(L(d)) for d in DAYS}
ml = lambda A, ds: np.array([[base[d] - len(L(d, (a,))) for d in ds] for a in A])
lf, lh = ml(FA, FIT), ml(HA, HO); lr = min((lf.sum() - lf[i].sum()) / (nF.sum() - nF[i].sum()) for i in range(24))
wt = lambda ds: sum(FREE[d] * (scale if d == HALF else 1) for d in ds)
out["loose"] = dict(actual=[sum(base[d] for d in ds) for ds in (HO, EX)], net=int(lf.sum()), lowest=lr, case_i_pct=[100 * lr * wt(ds) / sum(base[d] for d in ds) for ds in (HO, EX)], holdout_net=int(lh.sum()), holdout_forecast=lf.sum() / nF.sum() * cap(scale))
mr = marg(FA, FIT, mode="raw"); rr = min((mr.sum() - mr[i].sum()) / (nF.sum() - nF[i].sum()) for i in range(24))
out["raw"] = dict(net=int(mr.sum()), lowest=rr, case_i_pct=both(rr, mode="raw"), holdout_net=out["holdout_check"]["raw"], holdout_forecast=mr.sum() / nF.sum() * cap(scale))
SUPE = dict(SUP); SUPE["2026-12-21"] = 11
out["supply_readings_pct"] = {"named in that night's own note only (item 10 read literally): 0 seat-days": [0.0, 0.0], "T3 count, 34 / 23 seat-days": both(rl, SUP),
  "T3 count + the 11 picks rejected on 12-21, 45 / 34": both(rl, SUPE), "T3 count at the pooled rate 0.273": both(rates["net_marginal"], SUP), "T3 count at the picks-only rate 0.391": both(rates["picks_only"], SUP), "T3 count + held copies, 72 / 52": both(rl, SUPH)}
json.dump(out, open(f"{HERE}/results.json", "w"), indent=1, default=float); print(json.dumps({k: out[k] for k in ("loose", "raw", "supply_readings_pct")}, indent=1, default=float))
out["review"] = dict(status="holds (arithmetic reproduced; PROMISING only on the uncapped reading)",
  configs="27 = 9 rate readings of case (i) + case (ii) + 6 supply readings + 2 alternative overlap definitions + A-H denominator + no half-day scaling + 3 range bases + loose + raw + rate at hold-out arrivals + rate at all 44; the hold-out check and the permutation test are diagnostics, not configurations",
  flips=["PASS: only under the original PREREG wording (lower limit > 0) with the pooled or group rate; amendment 28 (>= +5%) governs and no range basis reaches it in both windows",
         "Below the +5% line: every supply-capped reading at the verdict rate without held copies, and case (i) at the hold-out arrivals' own rate"],
  corrections=["All 34 supply-cap seat-days, not 24, rest on picks that night's own note does not name: the 10 on 12-17 / 12-18 are generator leftovers last named in the 12-14 fill ledger entry. Read literally, amendment 10 gives a cap of 0.",
               "The +3.6 to +27.7 range is an envelope: lowest limit and highest limit over several rate bases. The pooled-arrival range is about +4.8 to +18.9 (+4.0 to +17.3 without 12-24).",
               "10.015% depends on the half-day scale (0.538 theirs, 0.541 here gives 10.025%); do not describe it as clearing 10%."])
json.dump(out, open(f"{HERE}/results.json", "w"), indent=1, default=float)
