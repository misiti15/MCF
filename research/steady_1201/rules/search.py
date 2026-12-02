"""STEADY-1201 rules step 3: the FIT-only search (20,000 combos), finalist selection, Reality Check / SPA / deflated
Sharpe. Reads WORK/rows_FIT.npz only. Writes out/search_log.csv.gz, out/finalists.json, out/search_summary.json,
out/search_out.txt. Educational only - not financial advice."""
import gzip
import json
import math
import os
import sys
import numpy as np
import pandas as pd
from scipy.stats import norm, skew, kurtosis
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from common import WORK  # noqa: E402
import library as L  # noqa: E402
import engine as E  # noqa: E402

OUT = H + "/out"; os.makedirs(OUT, exist_ok=True)
LOG = []
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.append(s)

Z = np.load(f"{WORK}/rows_FIT.npz", allow_pickle=True)
dates_all = Z["dates"]
fit_days = np.unique(Z["date"])
assert all(not ("2024-11-01" <= str(dates_all[d]) <= "2025-02-28") for d in fit_days)
dmap = np.full(len(dates_all), -1, np.int64); dmap[fit_days] = np.arange(len(fit_days)); ND = len(fit_days)
say("FIT rows", len(Z["date"]), "sessions", ND)
SIDE = {1: (Z["lol"], Z["hil"], Z["RL"], Z["XL"], np.ones(len(Z["RL"]), bool)),
        -1: (Z["los"], Z["his"], Z["RS"], Z["XS"], Z["shortable"])}
COND = [c[0] for c in L.LIB]; NTH = {c[0]: len(c[4]) for c in L.LIB}
RNG = np.random.default_rng(1201)
BUDGET_RANDOM, BUDGET_BEAM_ROUND, ROUNDS, TOPP = 6000, 1000, 4, 40
seen = {}
rows = []
daily = []


def valid(conds):
    return all(len(g & set(conds)) <= 1 for g in L.EXCL)


def key_of(side, combo):
    return (side, tuple(sorted(combo)))


def evaluate(side, combo):
    """combo: tuple of (cond, thidx). returns stats dict."""
    bits = [L.BIT_OF[c] for c in combo]
    mlo, mhi = L.combo_mask(bits)
    lo, hi, R, XB, allowed = SIDE[side]
    S, N, _ = E.run(lo, hi, mlo, mhi, R, XB, Z["date"], Z["sym"], Z["k"], allowed, dmap, ND, False)
    st = E.stats(S, N)
    st["eligible"] = bool(st["n"] >= 30 and st["tpd"] >= 3.0 and st["green"] >= 0.55)
    st["side"] = side; st["combo"] = L.describe(bits); st["size"] = len(combo)
    st["fams"] = "|".join(sorted(set(L.FAMILY[c] for c, _ in combo)))
    st["conds"] = "|".join(sorted(c for c, _ in combo))
    st["_combo"] = combo
    seen[key_of(side, combo)] = len(rows)
    rows.append(st); daily.append(S.astype(np.float32))
    return st


def rand_combo():
    while True:
        n = RNG.integers(3, 7)
        cs = list(RNG.choice(COND, n, replace=False))
        if valid(cs):
            return tuple(sorted((c, int(RNG.integers(NTH[c]))) for c in cs))


def rank_key(i):
    r = rows[i]
    t = r["t"] if (r["n"] >= 30 and np.isfinite(r["t"])) else -1e9
    return (r["eligible"], t)


def mutate(combo):
    combo = list(combo)
    cs = [c for c, _ in combo]
    for _ in range(100):
        op = RNG.integers(4)
        new = list(combo)
        if op == 0:
            i = RNG.integers(len(new)); c, j = new[i]
            if NTH[c] < 2:
                continue
            j2 = int(RNG.choice([x for x in range(NTH[c]) if x != j])); new[i] = (c, j2)
        elif op == 1:
            i = RNG.integers(len(new)); pool = [c for c in COND if c not in cs]
            c = str(RNG.choice(pool)); new[i] = (c, int(RNG.integers(NTH[c])))
        elif op == 2:
            if len(new) >= 6:
                continue
            pool = [c for c in COND if c not in cs]; c = str(RNG.choice(pool)); new.append((c, int(RNG.integers(NTH[c]))))
        else:
            if len(new) <= 3:
                continue
            new.pop(RNG.integers(len(new)))
        if valid([c for c, _ in new]):
            return tuple(sorted(new))
    return None


# 1. random stage
for side in (1, -1):
    n = 0
    while n < BUDGET_RANDOM:
        c = rand_combo()
        if key_of(side, c) in seen:
            continue
        evaluate(side, c); n += 1
    say("random stage side", side, "done", n)
# 2. beam stage
for rnd in range(ROUNDS):
    for side in (1, -1):
        idx = [i for i in range(len(rows)) if rows[i]["side"] == side]
        idx.sort(key=rank_key, reverse=True)
        parents = idx[:TOPP]
        n = 0; tries = 0
        while n < BUDGET_BEAM_ROUND and tries < 200000:
            tries += 1
            p = rows[parents[RNG.integers(len(parents))]]["_combo"]
            c = mutate(p)
            if c is None or key_of(side, c) in seen:
                continue
            evaluate(side, c); n += 1
        say("beam round", rnd + 1, "side", side, "new", n, "best t",
            round(max(rows[i]["t"] for i in idx[:TOPP] if np.isfinite(rows[i]["t"])), 2))

NCONF = len(rows)
say("configs evaluated", NCONF)
D = np.vstack(daily).astype(np.float64)              # (NCONF, ND) daily net R sums
log = pd.DataFrame([{k: v for k, v in r.items() if k != "_combo"} for r in rows])
log.to_csv(OUT + "/search_log.csv.gz", index=False)

# 3. finalists
def trade_set(side, combo):
    bits = [L.BIT_OF[c] for c in combo]; mlo, mhi = L.combo_mask(bits)
    lo, hi, R, XB, allowed = SIDE[side]
    _, _, idx = E.run(lo, hi, mlo, mhi, R, XB, Z["date"], Z["sym"], Z["k"], allowed, dmap, ND, True)
    return set((side * (i + 1)) for i in idx.tolist())

order = sorted(range(NCONF), key=lambda i: (rows[i]["t"] if rows[i]["eligible"] and np.isfinite(rows[i]["t"]) else -1e9),
               reverse=True)
fin, sets = [], []
for i in order:
    if not rows[i]["eligible"] or len(fin) >= 20:
        break
    ts = trade_set(rows[i]["side"], rows[i]["_combo"])
    if any(len(ts & s2) / len(ts | s2) >= 0.7 for s2 in sets):
        continue
    fin.append((i, "eligible")); sets.append(ts)
n_elig = int(sum(r["eligible"] for r in rows))
say("eligible combos", n_elig)
if len(fin) < 20:
    order2 = sorted([i for i in range(NCONF) if rows[i]["tpd"] >= 3.0 and rows[i]["n"] >= 30 and np.isfinite(rows[i]["t"])
                     and not rows[i]["eligible"]], key=lambda i: rows[i]["t"], reverse=True)
    for i in order2:
        if len(fin) >= 20:
            break
        ts = trade_set(rows[i]["side"], rows[i]["_combo"])
        if any(len(ts & s2) / len(ts | s2) >= 0.7 for s2 in sets):
            continue
        fin.append((i, "filled")); sets.append(ts)
F = []
for rank, (i, lab) in enumerate(fin, 1):
    r = rows[i]
    F.append({"rank": rank, "label": lab, "side": int(r["side"]), "combo": [list(x) for x in r["_combo"]],
              "desc": r["combo"], "fams": r["fams"], "fit": {k: r[k] for k in ("n", "avg", "t", "tpd", "green")}})
    say(f"F{rank:02d} {lab:8s} {'L' if r['side'] > 0 else 'S'} {r['combo']:70s} n {r['n']} tpd {r['tpd']:.1f} "
        f"avg {r['avg']:+.4f} t {r['t']:.2f} green {r['green']:.3f}")
json.dump(F, open(OUT + "/finalists.json", "w"), indent=1)

# 4. Reality Check / SPA over all configs (studentised, stationary bootstrap)
n = ND
mu = D.mean(1); sd = D.std(1, ddof=1); sd[sd <= 0] = np.inf
T = np.sqrt(n) * mu / sd
Tmax = float(np.nanmax(T))
B = 2000; p_block = 1 / 5.0
rng = np.random.default_rng(1201)
def sb_index():
    idx = np.empty(n, int); idx[0] = rng.integers(n)
    for j in range(1, n):
        idx[j] = rng.integers(n) if rng.random() < p_block else (idx[j - 1] + 1) % n
    return idx
thr = -np.sqrt(2 * np.log(np.log(n)))
mu_c = np.where(T <= thr, mu, 0.0)        # Hansen SPA_c recentring: only clearly bad configs keep their mean
rc = np.empty(B); spa = np.empty(B)
for b in range(B):
    ix = sb_index()
    mb = D[:, ix].mean(1)
    rc[b] = np.nanmax(np.sqrt(n) * (mb - mu) / sd)
    spa[b] = max(0.0, np.nanmax(np.sqrt(n) * (mb - mu + mu_c) / sd))
p_rc = float((rc >= Tmax).mean()); p_spa = float((spa >= max(Tmax, 0)).mean())
say(f"Reality Check over {NCONF} configs: best studentised daily stat {Tmax:.2f}; RC p = {p_rc:.4f}; SPA_c p = {p_spa:.4f}")
# deflated Sharpe of the best daily-Sharpe config
SR = mu / np.where(np.isfinite(sd), sd, np.nan)
ib = int(np.nanargmax(SR)); x = D[ib]
sr = float(SR[ib]); V = float(np.nanvar(SR)); g = 0.5772156649
sr0 = math.sqrt(V) * ((1 - g) * norm.ppf(1 - 1 / NCONF) + g * norm.ppf(1 - 1 / (NCONF * math.e)))
sk = float(skew(x)); ku = float(kurtosis(x, fisher=False))
dsr = float(norm.cdf((sr - sr0) * math.sqrt(n - 1) / math.sqrt(1 - sk * sr + (ku - 1) / 4 * sr ** 2)))
say(f"Deflated Sharpe: best daily SR {sr:.3f} ({rows[ib]['combo']}, side {rows[ib]['side']}), expected max under null "
    f"{sr0:.3f}, DSR = {dsr:.3f}")
# family stats
fam_rows = []
top = log[log.eligible].sort_values("t", ascending=False).head(200)
if len(top) == 0:   # no eligible combo: descriptive fallback (post-hoc), top 200 by FIT t among >= 3 trades/session
    top = log[(log.tpd >= 3) & (log.n >= 30)].sort_values("t", ascending=False).head(200)
for c in COND:
    has = log.conds.str.split("|").apply(lambda z: c in z)
    fam_rows.append({"cond": c, "family": L.FAMILY[c], "n_combos": int(has.sum()),
                     "mean_t_with": float(log.t[has].mean()), "mean_t_without": float(log.t[~has].mean()),
                     "share_top200": float(top.conds.str.split("|").apply(lambda z: c in z).mean()) if len(top) else np.nan,
                     "share_all": float(has.mean())})
fam = pd.DataFrame(fam_rows).sort_values("share_top200", ascending=False)
fam.to_csv(OUT + "/condition_importance.csv", index=False)
say(fam.round(3).to_string(index=False))
say("by side: eligible", log.groupby("side").eligible.sum().to_dict(), "median t", log.groupby("side").t.median().round(2).to_dict(),
    "share t>0", log.groupby("side").t.apply(lambda z: float((z > 0).mean())).round(3).to_dict())
hf = log[(log.tpd >= 3) & (log.n >= 30)]
say("combos with >= 3 trades/session:", len(hf), "max green-day rate", round(float(hf.green.max()), 3) if len(hf) else None,
    "| combos with green >= 55%:", int((log.green >= 0.55).sum()), "max tpd among them",
    round(float(log.tpd[log.green >= 0.55].max()), 2) if (log.green >= 0.55).any() else None)
say("share of configs with FIT avg R > 0:", round(float((log.avg > 0).mean()), 3), "| with t >= 2:", int((log.t >= 2).sum()),
    "| t >= 3:", int((log.t >= 3).sum()))
say("t distribution over all configs:", log.t.describe().round(3).to_dict())
json.dump({"configs": NCONF, "eligible": n_elig, "fit_sessions": ND, "Tmax": Tmax, "p_rc": p_rc, "p_spa": p_spa,
           "dsr": dsr, "best_sr": sr, "sr0": sr0, "finalists": len(F)}, open(OUT + "/search_summary.json", "w"), indent=1)
open(OUT + "/search_out.txt", "w").write("\n".join(LOG) + "\n")
