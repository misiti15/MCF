"""A10 skeptic 2: is the T3 correlation more than market direction; LR8 labels; G5 power. Live and 2-year screen kept in separate columns. Educational only."""
import json, os
import numpy as np, pandas as pd
P = os.environ["A10_PANEL"]; HERE = os.path.dirname(os.path.abspath(__file__)); R = {}; r4 = lambda x: round(float(x), 4)
d = pd.read_csv(P + "/t3_matched.csv"); k = d.groupby("setup").r.transform("size") >= 15; d = d[k]
d["lx"], d["sx"] = d.r - d.base, d.scr - d.base
def c(q, a, b):
    m = q.groupby(["setup", "side"])[[a, b]].mean().reset_index(); m[[a, b]] -= m.groupby("side")[[a, b]].transform("mean"); return m[a].corr(m[b])
def boot(q, a, b, by, n=1000):
    rng = np.random.default_rng(1); u = q[by].unique(); G = {x: y for x, y in q.groupby(by)}; o = []
    for _ in range(n):
        s = pd.concat([G[x].assign(setup=G[x].setup + (f"#{i}" if by == "setup" else "")) for i, x in enumerate(rng.choice(u, len(u)))]); s = s[s.groupby("setup").r.transform("size") >= 8]; o.append(c(s, a, b))
    return [r4(np.nanpercentile(o, 2.5)), r4(np.nanpercentile(o, 97.5))]
nm = d[~((d.symbol == "MP") & (d.date == "2026-11-18") & (d.r > 10))]
R["T3"] = dict(setups=int(d.setup.nunique()), trades=len(d), frozen=r4(c(d, "scr", "r")), frozen_range_days_resampled=boot(d, "scr", "r", "date", 300), live_v_average_stock_only=r4(c(d, "base", "r")),
    stock_specific_part=r4(c(d, "sx", "lx")), stock_specific_part_without_MP=r4(c(nm, "sx", "lx")), frozen_without_MP=r4(c(nm, "scr", "r")), live_best_trades=d.nlargest(4, "r")[["setup", "date", "symbol", "r", "scr", "exit_reason"]].assign(setup=lambda x: x.setup.str[:13]).values.tolist())
f = pd.read_parquet(P + "/specs.parquet"); fl = pd.read_csv(P + "/days.csv", dtype=str, keep_default_na=False).set_index("date")["flag"]
m = (f.in_registry & ~f.lab_seed & f.rankable & f.per_day.between(1, 40)).to_numpy(); ix = np.flatnonzero(m); ix = ix[~f.key.iloc[ix].duplicated().to_numpy()]; g = f.iloc[ix].reset_index(drop=True); assert len(g) == 28450
def ld(n, ks):
    z = np.load(f"{P}/{n}.npz"); q = (fl.loc[z["days"]] == "").to_numpy(); return z["days"][q], {a: z[a][ix][:, q].astype(np.float32) for a in ks}
hz = np.load(P + "/history.npz"); hd = hz["days"]; v26 = hd >= "2026-01-01"; HN, HS = hz["N"][ix], hz["S"][ix]
va = HS[:, v26].sum(1) / np.maximum(HN[:, v26].sum(1), 1); tr = HS[:, ~v26].sum(1) / np.maximum(HN[:, ~v26].sum(1), 1); assert (HN[:, v26].sum(1) == g.valid_n).all()
t1 = ((g.train_exp_r > 0) & (g.valid_exp_r > 0)).to_numpy()
R["LR8_labels"] = dict(tier1=int(t1.sum()), valid_block_still_above_0_same_trades=int((t1 & (va > 0)).sum()), both_blocks_above_0=int((t1 & (va > 0) & (tr > 0)).sum()), median_valid_lr8_cost=r4(np.median((g.valid_exp_r - va)[t1])))
_, F = ld("forward", ["N", "S", "G", "C", "CG"]); n = F["N"].sum(1); el = (n >= 15) & ((F["N"] > 0).sum(1) >= 5); cell = ((g.side == "short") * 2 + g.geom.isin(["hold", "holdtr"]) * 1).to_numpy()
V = dict(net=F["S"] - F["C"], gross=F["G"] - F["CG"], raw=F["S"])
def gp(k, r, sel=slice(None)):
    nn = np.maximum(F["N"][:, sel].sum(1), 1); w = np.bincount(cell[k], minlength=4); return {a: r4(sum(w[q] * ((x[:, sel].sum(1) / nn)[k & (cell == q)].mean() - (x[:, sel].sum(1) / nn)[r & (cell == q)].mean()) for q in range(4)) / w.sum()) for a, x in V.items()} | {"kept": int(k.sum())}
L = (va > 0) & (tr > 0); R["gap_LR8_labels_valid_only_changed"] = gp(el & t1 & (va > 0), el & ~(t1 & (va > 0))); R["gap_LR8_labels_both"] = gp(el & L, el & ~L)
S = F["S"]; kk = el & L; w = np.bincount(cell[kk], minlength=4)
def rec(kk):
    A = lambda dr: np.mean((np.delete(S[kk], dr, 1).sum(1) / np.maximum(np.delete(F["N"][kk], dr, 1).sum(1), 1)))
    one = [A([j]) for j in range(49)]; o = np.argsort(one); dm = np.array([(S[kk][:, j] / np.maximum(n[kk], 1)).sum() / (F["N"][kk][:, j] / np.maximum(n[kk], 1)).sum() for j in range(49)])
    return dict(n=int(kk.sum()), raw=r4(A([])), wo_best=r4(min(one)), wo_top2=r4(A(o[:2])), day_t=r4(dm.mean() / dm.std(ddof=1) * 7))
R["LR8_kept_record"] = rec(kk); R["tier1_record_check_plain_spec_mean"] = rec(el & t1)
json.dump(R, open(HERE + "/t3x.json", "w"), indent=1); print(json.dumps(R, indent=0))
