"""seqtest: replay sequential early-verdict rules through the Live record (pre-registered in PREREG.md).
Educational only - not financial advice."""
import sys, json, math
import numpy as np, pandas as pd
from math import erf, sqrt, log
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth")
import truth

Phi = lambda z: 0.5 * (1 + erf(z / sqrt(2)))
ss, tr = truth.load()
V = truth.verdicts().set_index("setup")
SP = truth.split()
CUT = SP["out_of_time"]["cutoff"]
meta = V[["family", "side"]]

def timelines(tr, ss, maxdate=None):
    t = tr if maxdate is None else tr[tr.date < maxdate]
    s = ss if maxdate is None else ss[ss.date < maxdate]
    day = t.groupby(["setup", "date"]).r.agg(["sum", "size"])
    seat = s[(s.seated == 1) | (s.trades > 0)][["setup", "date"]].drop_duplicates()
    out = {}
    dd = day.reset_index()
    for st, g in seat.groupby("setup"):
        dates = sorted(set(g.date) | set(dd[dd.setup == st].date))
        sub = day.loc[st] if st in day.index.get_level_values(0) else None
        rows = []
        for d in dates:
            if sub is not None and d in sub.index:
                rows.append((d, float(sub.loc[d, "sum"]), int(sub.loc[d, "size"])))
            else:
                rows.append((d, 0.0, 0))
        out[st] = rows
    return out

def hyper(t):
    """s2 (pooled within-setup per-trade variance), D (day design effect), tau2/m (MoM on setups >= 30 trades),
    side means. t = training trades."""
    g = t.groupby("setup").r
    mu = g.transform("mean")
    dev = t.r - mu
    n_s = g.size()
    s2 = float((dev ** 2).sum() / (len(t) - len(n_s)))
    t2 = t.assign(dev=dev)
    day = t2.groupby(["setup", "date"]).dev.agg(["sum", "size"])
    D = float((day["sum"] ** 2).sum() / (day["size"].sum() * s2))
    v = s2 * D
    rec = g.agg(["mean", "size"])
    rec = rec[rec["size"] >= 30]
    m = float(rec["mean"].mean())
    tau2 = max(float(rec["mean"].var() - (v / rec["size"]).mean()), 1e-4)
    sidem = {}
    for sd in ["long", "short", "both"]:
        r2 = rec[rec.index.map(lambda x: meta.side.get(x, "?")) == sd]
        sidem[sd] = float(r2["mean"].mean()) if len(r2) else m
    # between-family variance of family means (setups >=30 trades)
    fam = rec.assign(f=rec.index.map(lambda x: str(meta.family.get(x)) + "|" + str(meta.side.get(x))))
    fm = fam.groupby("f")["mean"].agg(["mean", "size"])
    fm = fm[fm["size"] >= 2]
    tauf2 = max(float(fm["mean"].var() - (tau2 / fm["size"]).mean()), 1e-4) if len(fm) > 2 else 1e-4
    return dict(s2=s2, D=D, v=v, m=m, tau2=tau2, sidem=sidem, tauf2=tauf2, n_setups_tau=int(len(rec)))

class FamPrior:
    """online family x side mean from training trades strictly before date d, excluding the setup itself."""
    def __init__(self, t):
        t = t.assign(f=t.setup.map(lambda x: str(meta.family.get(x)) + "|" + str(meta.side.get(x))))
        self.t = t.sort_values("date")
    def get(self, setup, d, H):
        f = str(meta.family.get(setup)) + "|" + str(meta.side.get(setup))
        side = meta.side.get(setup, "long")
        sm = H["sidem"].get(side, H["m"])
        x = self.t[(self.t.f == f) & (self.t.date < d) & (self.t.setup != setup)]
        if len(x) == 0:
            return sm, H["tau2"] + H["tauf2"]
        k = x.setup.nunique(); n = len(x)
        varf = H["tau2"] / k + H["v"] / n
        w = H["tauf2"] / (H["tauf2"] + varf)
        mf = w * float(x.r.mean()) + (1 - w) * sm
        postvar = 1 / (1 / H["tauf2"] + 1 / varf)
        return mf, H["tau2"] + postvar

def run_rule(rule, tl, H, famp=None):
    """returns dict setup -> (kill_index or None, kill_date, clear_index)"""
    res = {}
    kind = rule["kind"]
    for st, rows in tl.items():
        S = n = act = 0; daysums = []
        kill = None; clear = None
        LLR = 0.0
        for i, (d, s, k) in enumerate(rows):
            S += s; n += k
            if k > 0:
                act += 1; daysums.append((s, k))
            if kill is not None or clear is not None:
                break
            avg = S / n if n else 0
            def wo_best():
                if len(daysums) < 2: return float("nan")
                b = max(daysums, key=lambda x: x[0]); return (S - b[0]) / (n - b[1])
            if kind == "R0":
                if act >= 15 and n >= 30 and avg <= 0 and wo_best() <= 0: kill = i
                continue
            if kind == "R1":
                if act == rule["k"] and k > 0 and avg <= 0 and wo_best() <= 0: kill = i
                elif act >= 15 and n >= 30 and avg <= 0 and wo_best() <= 0: kill = i
                continue
            if kind == "B":
                if act >= rule["k"]: kill = i
                continue
            if kind == "R2" and k > 0:
                mu0, mu1 = rule["mu0"], rule["mu1"]
                LLR += (mu1 - mu0) / H["v"] * (s - k * (mu0 + mu1) / 2)
            burn = act >= 3 and n >= 8
            if not burn: continue
            if kind == "R2":
                a, b = rule["a"], 0.20
                if LLR >= log((1 - b) / a): kill = i
                elif LLR <= log(b / (1 - a)): clear = i
            elif kind == "R3":
                if rule["prior"] == "global":
                    m, t2 = H["m"], H["tau2"]
                else:
                    m, t2 = famp.get(st, d, H)
                pv = 1 / (1 / t2 + n / H["v"]); pm = pv * (m / t2 + S / H["v"])
                if Phi(pm / sqrt(pv)) < rule["p"]: kill = i
            elif kind == "R4":
                Vn = H["v"] * n; rho = H["v"] * 100; al = rule["a"]
                bnd = sqrt(2 * (Vn + rho) * log(sqrt((Vn + rho) / rho) / al))
                if (S + bnd) / n < 0: kill = i
        res[st] = dict(kill=kill, clear=clear, kill_date=rows[kill][0] if kill is not None else None,
                       kill_active=None)
        if kill is not None:
            res[st]["kill_active"] = sum(1 for r in rows[:kill + 1] if r[2] > 0)
    return res

RULES = {
 "R0": dict(kind="R0"),
 "R1a": dict(kind="R1", k=5), "R1b": dict(kind="R1", k=8),
 "B3": dict(kind="B", k=3), "B5": dict(kind="B", k=5), "B8": dict(kind="B", k=8),
 "R2a": dict(kind="R2", mu0=0.05, mu1=-0.10, a=0.05), "R2b": dict(kind="R2", mu0=0.05, mu1=-0.10, a=0.10),
 "R2c": dict(kind="R2", mu0=0.0, mu1=-0.15, a=0.05), "R2d": dict(kind="R2", mu0=0.0, mu1=-0.15, a=0.10),
 "R3a": dict(kind="R3", prior="global", p=0.10), "R3b": dict(kind="R3", prior="global", p=0.20),
 "R3c": dict(kind="R3", prior="fam", p=0.10), "R3d": dict(kind="R3", prior="fam", p=0.20),
 "R4a": dict(kind="R4", a=0.05), "R4b": dict(kind="R4", a=0.10),
}
