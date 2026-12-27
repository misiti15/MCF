"""B18 skeptic, POST HOC. Wild-episode simulation: chance that the whole plan (FIT gate, HOLD core of PASS / PROMISING) finds a planted net move; sign chosen by FIT. Educational only - not financial advice."""
import numpy as np, pandas as pd, stats as S
from scipy.stats import t as Tq
G = np.random.default_rng(204); f, h = S.load("fit"), S.load("hold"); N = 3000; R = []; Q = []
def prep(r, t): d = r[(r.test == t) & (r.use == "shock") & (r.delay == 0)].sort_values("date"); e = pd.factorize(d.ep)[0]; return d.date.to_numpy(), d.bp.to_numpy() - d.bp.mean(), d.cost.to_numpy(), d.rng.to_numpy(), e, np.eye(e.max() + 1)[e]
def ct(Z, D): m = Z.mean(1); s = (Z - m[:, None]) @ D; g = D.shape[1]; return m / (np.sqrt((s**2).sum(1) * g / (g - 1)) / Z.shape[1])
def flip(Z, D):   # sign-flip p for every simulated row
    s = Z @ D; K = G.choice([-1., 1.], (1000, D.shape[1])); return ((s @ K.T >= s.sum(1)[:, None] - 1e-9).sum(1) + 1) / 1001
for t in S.V:
    a, b = prep(f, t), prep(h, t); cv = (a[0] >= S.COVID[0]) & (a[0] <= S.COVID[1]); nv = b[0] >= "2026-11-01"; c = np.r_[a[2], b[2]].mean()
    for q in ("gross0", 0, 2, 5, 10, 15, 20, 30):
        mu = 0 if q == "gross0" else c + q; w = lambda x: x[1] * G.choice([-1., 1.], (N, x[5].shape[1]))[:, x[4]] + mu
        A, B = w(a), w(b); sg = np.sign(A.mean(1))[:, None]; A *= sg; B *= sg; n = A - a[2]; gate = (ct(A / a[3], a[5]) >= 1.5) & (n.mean(1) > 0) & (n[:, ~cv].mean(1) > 0)
        n = B - b[2]; T = n.sum(1); e = n @ b[5]; L = b[5].sum(0); i = e.argmax(1); mx = n.max(1); p = flip(n / b[3], b[5]); base = (T > 0) & (T - mx > 0) & (T - e.max(1) > 0) & (n[:, ~nv].mean(1) > 0) & (mx < .5 * T); ps = base & (p < .05); pr = base & (p < .15) & ((e > 0).sum(1) >= 9)
        R.append(dict(test=t, true_net=q, cost=c, gate=gate.mean(), hold_pass=ps.mean(), hold_p05=(p < .05).mean(), all_pass=(gate & ps).mean(), all_pass_or_promising=(gate & (ps | pr)).mean()))
    for nm, x in (("HOLD", b), ("POOL", tuple(np.concatenate(z) for z in zip(a[:4], b[:4])) + (np.r_[a[4], b[4] + a[5].shape[1]],))) if False else (("HOLD", b),):
        s = np.bincount(x[4], x[1]); g = len(s); se = np.sqrt((s**2).sum() * g / (g - 1)) / len(x[1]); Q.append(dict(test=t, per=nm, se_raw=se, mde_gross_m1=c + (Tq.ppf(.95, g - 1) + .84) * se, mde_net_m1=(Tq.ppf(.95, g - 1) + .84) * se))
    s = np.r_[np.bincount(a[4], a[1]), np.bincount(b[4], b[1])]; g = len(s); se = np.sqrt((s**2).sum() * g / (g - 1)) / (len(a[1]) + len(b[1])); Q.append(dict(test=t, per="POOL", se_raw=se, mde_gross_m1=c + (Tq.ppf(.95, g - 1) + .84) * se, mde_net_m1=(Tq.ppf(.95, g - 1) + .84) * se, mde_net_14=(Tq.ppf(1 - .05 / 14, g - 1) + .84) * se))
R = pd.DataFrame(R); R.to_csv(S.HERE + "/results/sk2_power.csv", index=False, float_format="%.4f"); Q = pd.DataFrame(Q); Q.to_csv(S.HERE + "/results/sk2_mde.csv", index=False, float_format="%.3f")
print(R.round(3).to_string(index=False)); print(Q.round(2).to_string(index=False)); print("sum gate at gross 0:", R[R.true_net == "gross0"].gate.sum())
