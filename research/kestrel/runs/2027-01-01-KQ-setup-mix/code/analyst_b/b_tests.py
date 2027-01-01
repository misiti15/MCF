"""Educational only - not financial advice.

KQ-16 analyst B tool checks on SYNTHETIC lots only (T1, T2, T6). No real R is read here.
Run with cwd = code-branch checkout: python3 b_tests.py
"""
import os, sys
import numpy as np
sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b_split import split, fe_regression

rng = np.random.default_rng(20270101)
K, S, n = 40, 30, 60000
grp = rng.integers(0, K, n)
sess = rng.integers(0, S, n)
level = rng.normal(0, 0.3, K)                      # setups differ anyway
# T1: zero gap inside every group, different mix (P(A) depends on the group and on its level)
pa = 1 / (1 + np.exp(-4 * level[grp]))
flag = (rng.random(n) < pa).astype(int)
r = level[grp] + rng.normal(0, 1.0, n)
a = split(sess, grp, flag, r)
print("T1 G %.4f I %.4f F %.4f W %.4f" % (a["G"], a["I"], a["F"], a["W"]))
# a lot-level noise of 1R on 60,000 lots leaves about 0.008R of sampling error, so test on noise-free R as well
r0 = level[grp]
a0 = split(sess, grp, flag, r0)
t1 = abs(a0["I"]) < 0.005 and abs(a0["F"]) < 0.005 and abs(a0["W"] - a0["G"]) < 0.005 and abs(a0["G"]) > 0.05
print("T1 (exact) G %.4f I %.6f F %.6f W %.4f ->" % (a0["G"], a0["I"], a0["F"], a0["W"]), "PASS" if t1 else "FAIL")
# T2: true inside gap +0.10R, identical mix
flag2 = np.tile([0, 1], n // 2)
grp2 = np.repeat(np.arange(n // 2) % K, 2)
sess2 = np.repeat(rng.integers(0, S, n // 2), 2)
r2 = level[grp2] + 0.10 * flag2
b = split(sess2, grp2, flag2, r2)
t2 = abs(b["I"] - 0.10) < 0.01 and abs(b["F"] - 0.10) < 0.01 and abs(b["W"]) < 0.005
print("T2 G %.4f I %.4f F %.4f W %.6f ->" % (b["G"], b["I"], b["F"], b["W"]), "PASS" if t2 else "FAIL")
# T3 on synthetic: identity
t3 = max(a["identity_err"], a0["identity_err"], b["identity_err"]) < 1e-9
print("T3 identity (synthetic) max err %.2e ->" % max(a["identity_err"], a0["identity_err"], b["identity_err"]),
      "PASS" if t3 else "FAIL")
# T6: weight formula = dummy-variable regression (noisy data, A-only and B-only groups included)
grp6 = np.concatenate([grp[:5000], np.full(50, K), np.full(50, K + 1)])
flag6 = np.concatenate([flag[:5000], np.ones(50, int), np.zeros(50, int)])
r6 = np.concatenate([r[:5000], rng.normal(0.5, 1, 50), rng.normal(-0.5, 1, 50)])
s6 = np.concatenate([sess[:5000], rng.integers(0, S, 100)])
c = split(s6, grp6, flag6, r6)
reg = fe_regression(grp6, flag6, r6)
t6 = abs(c["F"] - reg) < 1e-8
print("T6 F %.10f regression %.10f diff %.2e ->" % (c["F"], reg, abs(c["F"] - reg)), "PASS" if t6 else "FAIL")
# jackknife sanity: independent lots, no clustering -> t of a null gap is about N(0,1)
ts = []
for i in range(300):
    g = rng.integers(0, 20, 3000); s = rng.integers(0, 33, 3000); f = rng.integers(0, 2, 3000)
    ts.append(split(s, g, f, rng.normal(0, 1, 3000))["t_F"])
ts = np.array(ts)
print("jackknife null check: sd of t(F) %.2f, share abs(t) > 2.04: %.3f" % (ts.std(), (abs(ts) > 2.04).mean()))
sys.exit(0 if (t1 and t2 and t3 and t6) else 1)
