"""A10 skeptic 2: is the 'lost good specs' luck count fair, and does the answer survive other definitions? 2-year screen only.
Own code (not run.py). Educational only - not financial advice."""
import json, os
import numpy as np, pandas as pd
P = os.environ["A10_PANEL"]; HERE = os.path.dirname(os.path.abspath(__file__)); R = {}
r4 = lambda x: None if x is None or not np.isfinite(x) else round(float(x), 4)
f = pd.read_parquet(P + "/specs.parquet")
flag = pd.read_csv(P + "/days.csv", dtype=str, keep_default_na=False).set_index("date")["flag"]
ok = (f.in_registry & ~f.lab_seed).to_numpy(); ix = np.flatnonzero(ok); ix = ix[~f.key.iloc[ix].duplicated().to_numpy()]; g = f.iloc[ix].reset_index(drop=True)
g["cell"] = (g.side == "short") * 2 + g.geom.isin(["hold", "holdtr"]) * 1
t1 = (g.rankable & g.per_day.between(1, 40) & (g.train_exp_r > 0) & (g.valid_exp_r > 0)).to_numpy(); assert t1.sum() == 284
def ld(n, ks):
    z = np.load(f"{P}/{n}.npz"); c = (flag.loc[z["days"]] == "").to_numpy(); return z["days"][c], {k: z[k][ix][:, c].astype(np.float32) for k in ks}
fd, F = ld("forward", ["N", "S", "C"]); hd, H = ld("history", ["N", "S"])
cell = g.cell.to_numpy()
def good(n, s, w):
    """w days x draws copies. avg > 0, > 0 without the best single day copy, day t >= 1.5, 3+ distinct days."""
    a = n > 0; m = np.where(a, s / np.maximum(n, 1), 0)
    out = np.zeros((len(n), w.shape[1]), bool); T = s @ w; k = a.astype(np.float32) @ w
    mu = (m @ w) / np.maximum(k, 1); v = np.maximum(((m * m) @ w - k * mu * mu) / np.maximum(k - 1, 1), 0); t = mu / np.sqrt(np.maximum(v / np.maximum(k, 1), 1e-12))
    for j in range(w.shape[1]):
        q = w[:, j] > 0
        out[:, j] = (T[:, j] > 0) & (T[:, j] > np.where(a[:, q], s[:, q], -np.inf).max(1)) & (t[:, j] >= 1.5) & (a[:, q].sum(1) >= 3)
    return out
def bw(D, B, seed):
    rng = np.random.default_rng(seed); w = np.zeros((D, B), np.float32)
    for j in range(B):
        st = rng.integers(0, D, int(np.ceil(D / 5))); np.add.at(w[:, j], ((st[:, None] + np.arange(5)) % D).ravel()[:D], 1)
    return w
fl = lambda n: (n.sum(1) >= 8) & ((n > 0).sum(1) >= 3)
def null(n, s, c, B, seed):
    own = s.sum(1) / n.sum(1); lev = pd.Series(own).groupby(c).transform("mean").to_numpy()
    return good(n, (s - n * (own - lev)[:, None]).astype(np.float32), bw(n.shape[1], B, seed)).sum(0)
one = np.ones((27, 1), np.float32)
n1, s1 = F["N"][:, :27], F["S"][:, :27]; e = fl(n1); G = np.zeros(len(g), bool); G[np.flatnonzero(e)] = good(n1[e], s1[e], one)[:, 0]
nn = null(n1[e], s1[e], cell[e], 300, 11)
R["H1_forward"] = dict(eligible=int(e.sum()), good=int(G.sum()), good_dropped=int((G & ~t1).sum()), luck_mean=r4(nn.mean()), luck_median=float(np.median(nn)), luck_95=[float(np.percentile(nn, q)) for q in (2.5, 97.5)])
# calibration of the null: same rule and same null on 14 earlier 27-day windows (all specs, no selection)
cal = []
for b in range(385, 26, -27):
    n, s = H["N"][:, b - 27:b], H["S"][:, b - 27:b]; z = fl(n); a = int(good(n[z], s[z], one).sum()); u = null(n[z], s[z], cell[z], 60, b)
    cal.append([str(hd[b - 27]), str(hd[b - 1]), a, r4(u.mean()), float(np.median(u)), r4((u <= a).mean())])
R["null_on_history_windows"] = dict(cols=["from", "to", "really good", "luck mean", "luck median", "share of draws <= real"], rows=cal[::-1], median_real_over_mean=r4(np.median([c[2] / c[3] for c in cal])), real_total=sum(c[2] for c in cal), luck_total=r4(sum(c[3] for c in cal)), inside_95=int(sum(.025 <= c[5] <= .975 for c in cal)), n=len(cal))
# other definitions of a lost good spec, always judged on H2
n2, s2, x2 = F["N"][:, 27:], F["S"][:, 27:], F["S"][:, 27:] - F["C"][:, 27:]; x1 = F["S"][:, :27] - F["C"][:, :27]; e2 = fl(n2)
r2, q2 = s2.sum(1) / np.maximum(n2.sum(1), 1), x2.sum(1) / np.maximum(n2.sum(1), 1)
def rep(gd):
    a, b = gd & e & e2 & ~t1, ~gd & e & e2 & ~t1; w = np.bincount(cell[a], minlength=4); d = lambda v: sum(w[c] * (v[a & (cell == c)].mean() - v[b & (cell == c)].mean()) for c in range(4) if w[c] >= 10) / w[w >= 10].sum()
    return dict(n=int(a.sum()), short=r4((g.side[a] == "short").mean()), h2_raw=r4(r2[a].mean()), h2_excess=r4(q2[a].mean()), gap_raw_same_cell=r4(d(r2)), gap_excess_same_cell=r4(d(q2)))
Gx = np.zeros(len(g), bool); Gx[np.flatnonzero(e)] = good(n1[e], x1[e], one)[:, 0]
R["definitions"] = {"good on raw R (frozen)": rep(G), "good on excess R": rep(Gx), "good on both": rep(G & Gx)}
# could it have found anything? plant a true +0.10R / +0.20R on 500 random dropped specs, count how many H1 flags
rng = np.random.default_rng(5); pool = np.flatnonzero(e & e2 & ~t1); pw = {}
lev = pd.Series((s1.sum(1) / np.maximum(n1.sum(1), 1)))
for up in (0., .1, .2, .3):
    i = rng.choice(pool, 4000, replace=False); pw[up] = r4(good(n1[i], s1[i] + up * n1[i], one).mean())
R["chance_H1_rule_flags_a_dropped_spec_given_extra_R"] = pw
# labels on the LR8 basis (production costs were used by the generator's own rule)
yr = np.array([d <= "2025-12-31" for d in hd]); tr, va = H["S"][:, yr].sum(1) / np.maximum(H["N"][:, yr].sum(1), 1), H["S"][:, ~yr].sum(1) / np.maximum(H["N"][:, ~yr].sum(1), 1)
L = t1 & (tr > 0) & (va > 0); R["tier1_still_positive_on_LR8_from_2025_03_24"] = int(L.sum()); el = (F["N"].sum(1) >= 15) & ((F["N"] > 0).sum(1) >= 5)
S49 = F["S"].sum(1) / np.maximum(F["N"].sum(1), 1); X49 = (F["S"] - F["C"]).sum(1) / np.maximum(F["N"].sum(1), 1)
R["forward_mean_spec"] = {k: dict(n=int((m & el).sum()), raw=r4(S49[m & el].mean()), excess=r4(X49[m & el].mean())) for k, m in (("tier1 LR8-positive", L), ("tier1 not LR8-positive", t1 & ~L))}
act = (g.rankable & g.per_day.between(1, 40)).to_numpy(); Lk = act & (tr > 0) & (va > 0); rj = act & ~Lk & el; k = Lk & el; w = np.bincount(cell[k], minlength=4)
R["G1a_with_LR8_labels"] = dict(kept=int(k.sum()), net_gap=r4(sum(w[c] * (X49[k & (cell == c)].mean() - X49[rj & (cell == c)].mean()) for c in range(4)) / w.sum()), cells=w.tolist())
# addendum A1 numbers
t = f[f.in_top50 & (f.run <= "2026-10-29")]; o = {}
for b in ("train", "valid"):
    a, c = (t[f"{b}_n"] / t[f"file_{b}_n"] - 1).abs() <= .02, (t[f"{b}_exp_r"] - t[f"file_{b}_exp"]).abs() <= .01; o[b] = [len(t), r4(a.mean()), r4(c.mean()), r4((a & c).mean()), r4(t[f"{b}_exp_r"].corr(t[f"file_{b}_exp"]))]
R["A1_rebuild_check"] = o
json.dump(R, open(HERE + "/lost.json", "w"), indent=1); print(json.dumps(R))
