"""CTRLVAR core: factors, hierarchical ridge betas, adjusted avg R. Educational only - not financial advice.
Labels: Live = run-1 journals (LR8); Session replay = r1/livepath VA (r - 0.036); FASTSIG = r3/walkfwd runs (P1)."""
import json, os, re, sys
import numpy as np, pandas as pd

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.abspath(W + "/../..")
END = "2026-12-21"
MKT = ["F1", "F2", "F3", "F4", "F5", "F6"]
DT = ["dt_gapup", "dt_gapdn", "dt_up", "dt_dn"]
FSETS = {"MP": MKT + ["F7"], "M": MKT, "P": ["F7"], "DT": DT + ["F3", "F4", "F5", "F6", "F7"]}
LAMF = 20.0


def fam(s):
    t = s.split("-")[0]
    if t.startswith("GEN"): return "GEN"
    if t.startswith("CWT") or re.match(r"^L\d", t): return t
    u = re.sub(r"\d+$", "", t)
    return u or t


def load_live():
    L = pd.read_parquet(F + "/baseline/_all_live.parquet", columns=["setup", "symbol", "side", "date", "r", "account"])
    L["date"] = L.date.astype(str).str[:10]
    return L[L.date <= END].reset_index(drop=True)


def load_replay():
    P = pd.read_parquet(F + "/r1/livepath/replay_all_lots.parquet")
    sys.path.insert(0, F + "/r2/verdict/scripts")
    import common as C
    P = C.replay()
    P = P.assign(r=P.r - 0.036)
    return P[["setup", "side", "date", "r", "account"]]


def load_fastsig():
    P = pd.read_parquet(W + "/data/fastsig_lots.parquet")
    return P[["setup", "side", "date", "r", "account", "kind"]]


PANEL = pd.read_csv(F + "/baseline/setups.csv").setup.tolist()
FAC = pd.read_parquet(W + "/data/factors.parquet")
HIST = FAC[FAC.index <= "2026-10-05"]
MU = HIST.mean(); SD = HIST.std()


def daily(lots):
    """setup x date table: n lots, s = sum R, side, fam, slots (accounts)."""
    g = lots.groupby(["setup", "date"]).agg(n=("r", "size"), s=("r", "sum"), slots=("account", "nunique")).reset_index()
    side = lots.groupby("setup").side.agg(lambda x: int(np.sign(x.mean())) or 1)
    g["side"] = g.setup.map(side); g["fam"] = g.setup.map(fam)
    return g


def panel_tables(L):
    P = L[L.setup.isin(PANEL)].copy()
    P["fam"] = P.setup.map(fam)
    return P.groupby(["date", "side", "fam"]).r.agg(["size", "sum"]).reset_index()


def f7(dd, PT, cutoff, day_w=None):
    """F7 for rows of dd (setup, date, side, fam) using panel lots, leaving out the row's family; centred/scaled on
    panel days <= cutoff (simple day mean of the same leave-family-out series)."""
    out = np.zeros(len(dd))
    for (side, fm), idx in dd.groupby(["side", "fam"]).groups.items():
        q = PT[(PT.side == side) & (PT.fam != fm)].groupby("date")[["size", "sum"]].sum()
        ser = q["sum"] / q["size"]
        base = ser[ser.index <= cutoff]
        if len(base) < 3:
            continue
        c, s = base.mean(), base.std() or 1.0
        v = dd.loc[idx, "date"].map((ser - c) / s).fillna(0.0).values
        out[dd.index.get_indexer(idx)] = v
    return out


def design(dd, PT, cutoff, fset):
    X = pd.DataFrame(index=dd.index)
    for c in FSETS[fset]:
        if c == "F7":
            X[c] = f7(dd, PT, cutoff)
        else:
            X[c] = ((dd.date.map(FAC[c]) - MU[c]) / SD[c]).fillna(0.0).values
    return X.values.astype(float)


def _stats(X, y, w):
    sw = w.sum()
    xm = (w[:, None] * X).sum(0) / sw; ym = (w * y).sum() / sw
    Xc = X - xm; yc = y - ym
    return (Xc * w[:, None]).T @ Xc, (Xc * w[:, None]).T @ yc, sw, len(y)


def ridge(A, b, lam, prior):
    k = len(b)
    return np.linalg.solve(A + lam * np.eye(k), b + lam * prior)


class Betas:
    """Hierarchical betas from a daily table dd (with design X): side pooled -> family (leave-setup-out) -> setup."""

    def __init__(self, dd, X, day_w=None):
        self.dd, self.X = dd, X
        w = dd.n.values.astype(float) * (1.0 if day_w is None else dd.date.map(day_w).fillna(0).values)
        self.w = w
        self.k = X.shape[1]
        self.ST = {}
        for s, idx in dd.groupby("setup").indices.items():
            ww = w[idx]
            if (ww > 0).sum() < 2:
                continue
            A, b, sw, G = _stats(X[idx], dd.s.values[idx] / dd.n.values[idx], ww)
            self.ST[s] = (A, b, sw / max((ww > 0).sum(), 1), dd.side.values[idx[0]], dd.fam.values[idx[0]])
        self.side_sum = {}; self.fam_sum = {}
        for s, (A, b, nb, sd, fm) in self.ST.items():
            for key, D_ in ((sd, self.side_sum), ((sd, fm), self.fam_sum)):
                a0 = D_.get(key, (0, 0, 0))
                D_[key] = (a0[0] + A, a0[1] + b, a0[2] + 1)
        self.nbar = np.mean([v[2] for v in self.ST.values()]) if self.ST else 1.0

    def bfam(self, s, side, fm):
        k = self.k
        A_s, b_s, _ = self.side_sum.get(side, (np.zeros((k, k)), np.zeros(k), 0))
        A_f, b_f, nf = self.fam_sum.get((side, fm), (np.zeros((k, k)), np.zeros(k), 0))
        if s in self.ST:   # leave the setup itself out
            A_s = A_s - self.ST[s][0]; b_s = b_s - self.ST[s][1]
            A_f = A_f - self.ST[s][0]; b_f = b_f - self.ST[s][1]
        bside = ridge(A_s, b_s, 1.0 * self.nbar, np.zeros(k))
        return ridge(A_f, b_f, LAMF * self.nbar, bside)

    def bsetup(self, s, lam, side=None, fm=None):
        if s in self.ST:
            A, b, nb, side, fm = self.ST[s]
        else:
            A, b, nb = np.zeros((self.k, self.k)), np.zeros(self.k), self.nbar
        bf = self.bfam(s, side, fm)
        if lam == np.inf or s not in self.ST:
            return bf
        return ridge(A, b, lam * nb, bf)


def adjusted(y, n, X, b, w_day=None):
    """raw and adjusted trade-weighted avg R and day-clustered SEs (adjusted SE ignores beta noise)."""
    w = n * (1.0 if w_day is None else w_day)
    N = w.sum()
    raw = (w * y).sum() / N
    z = y - X @ b
    adj = (w * z).sum() / N
    G = float((w / n)[w > 0].sum())
    def se(v, m):
        e = w * (v - m) / N
        return float(np.sqrt((e ** 2 / np.where(w > 0, w / n, 1)).sum() * G / max(G - 1, 1))) if G > 1 else np.nan
    return raw, adj, se(y, raw), se(z, adj)
