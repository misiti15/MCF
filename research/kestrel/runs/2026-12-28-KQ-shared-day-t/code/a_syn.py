"""KQ-02 analyst A: SYN synthetic check of the tool (PREREG section 6).
A simulated panel shaped like the arena: 50 setups, 57 sessions, Poisson lots, true mean 0, with a common session
shock giving within-session correlation rho (0.2 and 0). 2,000 panels each, seed 2026122824; inside each panel the
(d) bootstrap uses B = 999 (as registered for placebo worlds), a fresh joint date draw per panel.
Pass: tool IR_a within 10% of the simulated truth; IR 0.90-1.10 at rho = 0; (d) size 3-8%.
Simulated data only - no Live R is read. Educational only - not financial advice.
Usage: python code/a_syn.py"""
import os
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from shared_day_boot import boot_from_arrays, counts_from_indices, draw_indices  # noqa: E402

K, S, D, B_IN = 2000, 50, 57, 999
SEED, SEED_WILD, B_WILD = 2026122824, 2026122806, 9999
SIGMA = 1.3                      # sd of one lot's R (arena lots: about 1.3-1.4)
LAM = np.geomspace(1.0, 45.0, S)  # lots per setup-session: from 1 to 45, mean about 11.6 (arena: 558 lots / session)
T975 = {56: 2.00324, 49: 2.00958}  # t(0.975, df) for D - 1 = 56 and min(D, S) - 1 = 49
t0 = time.time()

wild_rng = np.random.default_rng(SEED_WILD)
WW = wild_rng.choice([-1.0, 1.0], size=(B_WILD, D))  # one fixed set of whole-day sign flips, reused for every panel


def run(rho, rng):
    sa, se = SIGMA * np.sqrt(rho), SIGMA * np.sqrt(1 - rho)
    rows = []
    for k in range(K):
        g = rng.lognormal(-0.125, 0.5, size=D)                    # busy and quiet sessions (mean 1)
        n = rng.poisson(LAM[:, None] * g[None, :]).astype(float)  # S x D lots
        a = rng.normal(0, sa, size=D) if rho > 0 else np.zeros(D)  # the common session shock
        z = rng.normal(size=(S, D))
        chi = rng.chisquare(np.maximum(n - 1, 1e-9)) * (n > 1)
        sum_e = se * np.sqrt(n) * z                              # sum of the n idiosyncratic parts
        sum_e2 = se ** 2 * (z ** 2 * (n > 0) + chi)              # sum of their squares (exact joint law)
        T_sd = n * a[None, :] + sum_e
        Q_sd = n * a[None, :] ** 2 + 2 * a[None, :] * sum_e + sum_e2
        act_c = n > 0
        m_sd = np.divide(T_sd, n, out=np.zeros_like(T_sd), where=act_c)
        nd, Td, Qd = n.sum(0), T_sd.sum(0), Q_sd.sum(0)
        u = dict(n=nd, T=Td, Q=Qd, c=act_c.sum(0).astype(float), A=m_sd.sum(0), A2=(m_sd ** 2).sum(0),
                 act=(nd > 0).astype(float), m=np.divide(Td, nd, out=np.zeros(D), where=nd > 0), n_setups=S)
        W = counts_from_indices(draw_indices(D, 1, B_IN, rng), D)
        o = boot_from_arrays(u, W)
        N, Dn = nd.sum(), int((nd > 0).sum())
        th = o["theta_lot"]
        # (e) two-way cluster (session and setup) on theta_lot - A's quick copy for the SYN table only
        Sn = int((n.sum(1) > 0).sum())
        C = int(act_c.sum())
        v_day = Dn / (Dn - 1) * ((Td - th * nd) ** 2).sum() / N ** 2
        v_set = Sn / (Sn - 1) * ((T_sd.sum(1) - th * n.sum(1)) ** 2).sum() / N ** 2
        v_cell = C / (C - 1) * ((T_sd - th * n) ** 2).sum() / N ** 2
        v2 = v_day + v_set - v_cell
        flag_e = int(v_set < v_cell or v2 <= 0)
        se_2w = np.sqrt(v_day if flag_e else v2)
        # (f2) wild cluster bootstrap-t, null imposed, whole-day sign flips
        thw = (WW @ Td) / N
        ssw = (Td ** 2).sum() - 2 * thw * (WW @ (Td * nd)) + thw ** 2 * (nd ** 2).sum()
        tw = thw / (np.sqrt(np.maximum(ssw, 0) * Dn / (Dn - 1)) / N)
        p_f2_lot = (np.abs(tw) >= abs(o["t_cr1"])).mean()
        md = u["m"]
        mw = (WW @ md) / Dn
        sdw = np.sqrt(np.maximum((md ** 2).sum() - Dn * mw ** 2, 0) / (Dn - 1) / Dn)
        p_f2_day = (np.abs(mw / sdw) >= abs(o["t_c"])).mean()
        rows.append(dict(theta_lot=th, theta_cell=o["theta_cell"], theta_day=o["theta_day"], se_lot=o["se_lot"],
                         se_cell=o["se_cell"], se_dayw=o["se_dayw"], se_cr1=o["se_cr1"],
                         se_boot_lot=o["se_boot_lot"], se_boot_cell=o["se_boot_cell"], se_boot_day=o["se_boot_day"],
                         IR_a=o["IR_a"], IR_b=o["IR_b"], IR_c=o["IR_c"], t_a=o["t_a"], t_b=o["t_b"], t_c=o["t_c"],
                         t_cr1=o["t_cr1"], p_lot=o["p_boot_lot"], p_cell=o["p_boot_cell"], p_day=o["p_boot_day"],
                         c95_lot=o["c95_lot"], c95_day=o["c95_day"], t_e=th / se_2w, flag_e=flag_e,
                         p_f2_lot=p_f2_lot, p_f2_day=p_f2_day, m_bar=(nd ** 2).sum() / N, N=N,
                         invalid=o["invalid_share"]))
    return pd.DataFrame(rows)


def size(rej):
    return float(np.mean(rej))


out, tests = [], []
rng = np.random.default_rng(SEED)
for rho in (0.2, 0.0):
    X = run(rho, rng)
    X.round(6).to_csv(os.path.join(RUN, "results", f"a_syn_panels_rho{str(rho).replace('.', '')}.csv"), index=False)
    row = dict(rho=rho, panels=K, setups=S, sessions=D, lots_mean=X.N.mean(), m_bar=X.m_bar.mean(),
               analytic_IR_a=np.sqrt(1 + (X.m_bar.mean() - 1) * rho))
    for x, th, se, sb in (("a", "theta_lot", "se_lot", "se_boot_lot"), ("b", "theta_cell", "se_cell", "se_boot_cell"),
                          ("c", "theta_day", "se_dayw", "se_boot_day")):
        true_sd = X[th].std(ddof=1)
        truth = true_sd / np.sqrt((X[se] ** 2).mean())
        row[f"true_sd_{x}"] = true_sd
        row[f"truth_IR_{x}"] = truth
        row[f"tool_IR_{x}_mean"] = X[f"IR_{x}"].mean()
        row[f"tool_IR_{x}_median"] = X[f"IR_{x}"].median()
        row[f"tool_IR_{x}_rms"] = np.sqrt((X[sb] ** 2).mean() / (X[se] ** 2).mean())
        row[f"tool_over_truth_{x}"] = row[f"tool_IR_{x}_mean"] / truth
        row[f"se_boot_rms_over_true_sd_{x}"] = np.sqrt((X[sb] ** 2).mean()) / true_sd
    out.append(row)
    T = [("(a) lot t vs 1.96", X.t_a.abs() > 1.96, X.t_a),
         ("(b) setup-day t vs 1.96", X.t_b.abs() > 1.96, X.t_b),
         ("(c) day t vs 2.0 flat", X.t_c.abs() > 2.0, X.t_c),
         ("(c) day t vs t(D-1)", X.t_c.abs() > T975[56], X.t_c),
         ("(d) boot-t p<0.05, theta_lot", X.p_lot < 0.05, X.t_cr1),
         ("(d) boot-t p<0.05, theta_cell", X.p_cell < 0.05, X.theta_cell),
         ("(d) boot-t p<0.05, theta_day", X.p_day < 0.05, X.t_c),
         ("(e) two-way t vs t(min(D,S)-1)", X.t_e.abs() > T975[49], X.t_e),
         ("(f1) CR1 t vs t(D-1)", X.t_cr1.abs() > T975[56], X.t_cr1),
         ("(f2) wild sign-flip p<0.05, theta_lot", X.p_f2_lot < 0.05, X.t_cr1),
         ("(f2) wild sign-flip p<0.05, theta_day", X.p_f2_day < 0.05, X.t_c)]
    for name, rej, sign in T:
        tests.append(dict(rho=rho, test=name, size=size(rej), too_high=size(rej & (sign > 0)),
                          too_low=size(rej & (sign < 0)), holds_3_8=int(0.03 <= size(rej) <= 0.08)))
    print(f"rho {rho}: done {time.time() - t0:.0f}s; (e) fell back to SE_session in {X.flag_e.mean():.1%} of panels;"
          f" median c95_lot {X.c95_lot.median():.3f}, median c95_day {X.c95_day.median():.3f}", flush=True)
O, TS = pd.DataFrame(out), pd.DataFrame(tests)
O.round(5).to_csv(os.path.join(RUN, "results", "a_syn_summary.csv"), index=False)
TS.round(4).to_csv(os.path.join(RUN, "results", "a_syn_tests.csv"), index=False)
print("Educational only - not financial advice. SIMULATED panels (no Live R). Seed", SEED)
with pd.option_context("display.width", 250, "display.max_columns", 60):
    print(O.T.round(4).to_string())
    print(TS.round(4).to_string(index=False))
r2, r0 = O.iloc[0], O.iloc[1]
d2 = TS[(TS.rho == 0.2) & TS.test.str.startswith("(d)")]
d0 = TS[(TS.rho == 0.0) & TS.test.str.startswith("(d)")]
c1 = abs(r2.tool_over_truth_a - 1) <= 0.10
c2 = all(0.90 <= r0[f"tool_over_truth_{x}"] <= 1.10 for x in "abc") and all(
    0.90 <= r0[f"tool_IR_{x}_mean"] <= 1.10 for x in "abc")
c3 = bool(d2.holds_3_8.all() and d0.holds_3_8.all())
print(f"SYN bar 1 (IR_a within 10% of truth at rho 0.2): tool {r2.tool_IR_a_mean:.3f} vs truth {r2.truth_IR_a:.3f}"
      f" -> {'PASS' if c1 else 'FAIL'}")
print(f"SYN bar 2 (IR 0.90-1.10 at rho 0): a {r0.tool_IR_a_mean:.3f} b {r0.tool_IR_b_mean:.3f} "
      f"c {r0.tool_IR_c_mean:.3f} -> {'PASS' if c2 else 'FAIL'}")
print(f"SYN bar 3 ((d) size 3-8%): rho 0.2 {d2['size'].round(4).tolist()} rho 0 {d0['size'].round(4).tolist()}"
      f" -> {'PASS' if c3 else 'FAIL'}")
print("SYN overall:", "PASS" if (c1 and c2 and c3) else "FAIL")
