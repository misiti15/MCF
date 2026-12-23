"""MECHPLATEAU step 1 (+ rows for step 3): nested empirical-Bayes mechanism posterior, token secondary, own-live and
own-FASTSIG predictors, forward targets. Educational only - not financial advice. Research only.
Sources: Live (run 1, baseline/_all_live.parquet, LR8), Shadow (run 3, r3/anchor/data/shadow_lots.parquet, LR8),
FASTSIG v1.1 (r3/walkfwd runs, P1)."""
import math
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
FV = HERE.parent.parent
sys.path.insert(0, str(FV / "r2/verdict/scripts"))
import lib as VL  # noqa: E402

END = "2026-12-21"
SE_FLOOR = 0.05
LOT_SD = 1.0
SH_W, SH_ADD = 0.35, 0.034
TAU_REP = {True: 0.075, False: 0.029}
CTXC = {"SPY", "QQQ", "BRvw", "BRop"}
WINS = {"OPEN", "AM", "LAM", "MID", "LUNCH", "PM", "LATE"}
GEOMS = {"t05s1", "t1s1", "t1s05", "t05s05", "hold", "holdtr"}


def root(s):
    x = s
    while True:
        y = re.sub(r"-(WB\d+|FD)$", "", x)
        if y == x:
            return x
        x = y


def gen_tokens(s):
    """GEN name -> (indicator:dir codes, window, context code, geom)."""
    parts = root(s).split("-")[3:]
    ind, win, ctx, geom = [], None, None, None
    for p in parts:
        if p in WINS:
            win = p
        elif p in GEOMS:
            geom = p
        elif p in ("long", "short"):
            continue
        elif any(p.startswith(c) for c in CTXC):
            c = [c for c in CTXC if p.startswith(c)][0]
            ctx = c + ":" + ("up" if re.search(r"(gt|up)", p[len(c):]) else "dn")
        else:
            m = re.match(r"^([A-Za-z0-9]*?[A-Za-z])(le|ge)(m?[0-9p]+)$", p)
            if m:
                ind.append(m.group(1) + ":" + m.group(2))
            else:
                ind.append(p)          # binary trigger (NewLOD, ORBfailUp, VWAPxDn, BearDiv, ...)
    return sorted(ind), win, ctx, geom


def mech_key(s, side):
    if s.startswith("GEN"):
        ind, *_ = gen_tokens(s)
        return f"{side}|GEN|" + "|".join(ind)
    return f"{side}|" + "-".join(root(s).split("-")[:2])


def tokens(s, side):
    t = {f"side:{side}", f"fam:{VL.fam(s)}"}
    if s.startswith("GEN"):
        ind, win, ctx, geom = gen_tokens(s)
        t |= {f"ind:{x}" for x in ind}
        t |= {f"win:{win}", f"ctx:{ctx}", f"geom:{geom}"}
    else:
        t |= {f"w:{w.lower()}" for w in root(s).split("-")[1:] if not re.match(r"^[0-9p.]+$", w)}
    return t


def load():
    L = pd.read_parquet(FV / "baseline/_all_live.parquet", columns=["setup", "symbol", "side", "date", "r", "account"])
    L["date"] = L.date.astype(str).str[:10]
    L = L[(L.date <= END) & L.r.notna()].copy()
    L["w"] = 1.0
    L["src"] = "live"
    Sh = pd.read_parquet(FV / "r3/anchor/data/shadow_lots.parquet")
    Sh["date"] = Sh.date.astype(str).str[:10]
    live_days = set(zip(L.setup, L.date))
    Sh = Sh[np.array([k not in live_days for k in zip(Sh.setup, Sh.date)]) & Sh.r.notna().to_numpy()].copy()
    Sh["r"] = Sh.r + SH_ADD
    Sh["w"] = SH_W
    Sh["src"] = "shadow"
    side = L.groupby("setup").side.agg(lambda x: "long" if (x > 0).mean() >= 0.5 else "short").to_dict()
    side.update({s: ("long" if (g.side > 0).mean() >= 0.5 else "short") for s, g in Sh.groupby("setup") if s not in side})
    return L, Sh[["setup", "symbol", "side", "date", "r", "account", "w", "src"]], side


def summ(D):
    """weighted avg and day-clustered SE (floor) from lots with weights w."""
    if not len(D):
        return np.nan, np.nan, 0.0
    dd = D.assign(wr=D.w * D.r).groupby("date")[["wr", "w"]].sum()
    W = dd.w.sum()
    y = dd.wr.sum() / W
    se = math.sqrt(((dd.wr - dd.w * y) ** 2).sum()) / W if len(dd) > 1 else SE_FLOOR * 2
    return y, max(se, SE_FLOOR, LOT_SD / math.sqrt(W)), W   # Addendum C small-sample floor


def rec(D):
    """record stats (unweighted live lots)."""
    if not len(D):
        return dict(n=0, avg=np.nan, wo=np.nan, G=0, best_share=np.nan, t_day=np.nan, shrunk=np.nan, tot=0.0, slots=0)
    dd = D.groupby("date").r.agg(["count", "sum"])
    n = int(dd["count"].sum()); tot = float(dd["sum"].sum()); avg = tot / n
    b = dd["sum"].idxmax()
    wo = (tot - dd.loc[b, "sum"]) / (n - dd.loc[b, "count"]) if n > dd.loc[b, "count"] else np.nan
    means = (dd["sum"] / dd["count"]).values
    t = means.mean() / (means.std(ddof=1) / math.sqrt(len(means))) if len(means) > 2 and means.std(ddof=1) > 0 else np.nan
    return dict(n=n, avg=avg, wo=wo, G=len(dd), best_share=dd.loc[b, "sum"] / tot if tot > 0 else np.nan, t_day=t,
                shrunk=n / (n + 150) * avg + 150 / (n + 150) * (-0.10), tot=tot,
                slots=int(D.groupby(["account", "date"]).ngroups))


# ------------------------------------------------------------------------------------------------ hierarchy
LEVELS = ["side", "fam", "mech", "parent"]


def dl_tau2(groups):
    """pooled DerSimonian-Laird between-child variance; groups: list of arrays of (y, v)."""
    Q = dfs = Cc = 0.0
    for g in groups:
        if len(g) < 2:
            continue
        y, v = np.array([a for a, _ in g]), np.array([b for _, b in g])
        w = 1 / v
        yb = (w * y).sum() / w.sum()
        Q += (w * (y - yb) ** 2).sum(); dfs += len(g) - 1; Cc += w.sum() - (w ** 2).sum() / w.sum()
    return max(0.0, (Q - dfs) / Cc) if Cc > 0 else 0.0


def comb(msgs):
    """precision-weighted combination of (m, V) messages; empty -> (nan, inf)."""
    msgs = [(m, V) for m, V in msgs if np.isfinite(m) and np.isfinite(V) and V > 0]
    if not msgs:
        return np.nan, np.inf
    P = sum(1 / V for _, V in msgs)
    return sum(m / V for m, V in msgs) / P, 1 / P


class Hier:
    def __init__(self, summ_df):
        """summ_df: setup, y, v, path tuple (side, fam, mech, parent)."""
        self.S = summ_df.set_index("setup")
        self.path = {s: (r.side, r.fam, r.mech, r.parent) for s, r in self.S.iterrows()}
        # children maps per level: node key = path prefix tuple
        self.kids = {}
        for s, p in self.path.items():
            for L in range(4):
                self.kids.setdefault(p[:L], set()).add(p[:L + 1])
            self.kids.setdefault(p, set()).add(("leaf", s))
        self.tau2 = {}
        # bottom-up tau2 per level (DL), messages without exclusion
        msg = {("leaf", s): (r.y, r.v) for s, r in self.S.iterrows()}
        # leaf level: setups grouped by parent (depth-4 nodes)
        for depth in (4, 3, 2, 1, 0):
            nodes = [k for k in self.kids if len(k) == depth and k and k[0] != "leaf"] if depth else [()]
            groups = [[msg[c] for c in self.kids[n] if np.isfinite(msg[c][0])] for n in nodes]
            t2 = dl_tau2(groups)
            self.tau2[depth + 1] = t2                     # variance of children (depth+1) around node (depth)
            for n in nodes:
                msg[n] = comb([(m, V + t2) for m, V in (msg[c] for c in self.kids[n])])
        self.msg = msg

    def predict(self, s_path, exclude=None):
        """posterior for the parent node of a (possibly new) setup with path s_path, excluding `exclude` leaf.
        returns (mean, var of theta_parent, predictive var incl. tau2_setup)."""
        def sub(node):
            """subtree message for node excluding `exclude` (recomputed only on the path)."""
            if node not in self.kids:
                return np.nan, np.inf
            on_path = node == s_path[:len(node)]
            if not on_path:
                return self.msg[node]
            d = len(node)
            t2 = self.tau2[d + 1]
            ms = []
            for c in self.kids[node]:
                if c == ("leaf", exclude):
                    continue
                m, V = (self.msg[c] if c[0] == "leaf" else sub(c))
                ms.append((m, V + t2))
            return comb(ms)

        # top-down: above-message for each path node
        above = (np.nan, np.inf)          # flat prior at root
        for d in range(0, 5):
            node = s_path[:d]
            if d == 4:
                post = comb([above, sub(node)])
                return post[0], post[1], post[1] + self.tau2[5]
            # message about child on path from node's above + node's other children
            t2c = self.tau2[d + 1]
            child = s_path[:d + 1]
            ms = [above] if np.isfinite(above[0]) else []
            for c in self.kids.get(node, ()):
                if c == child:
                    continue
                m, V = (self.msg[c] if c[0] == "leaf" else sub(c))
                ms.append((m, V + t2c))
            m_node, V_node = comb(ms)            # info about theta_node from outside child subtree
            above = (m_node, V_node + t2c) if np.isfinite(m_node) else (np.nan, np.inf)
        raise RuntimeError


def token_model(summ_df, s_tok, lam_sd=0.05):
    """ridge-EB additive token model (iii-T)."""
    toks = sorted(set().union(*summ_df.tok))
    ix = {t: i for i, t in enumerate(toks)}
    X = np.zeros((len(summ_df), len(toks) + 1)); X[:, -1] = 1
    for r, tk in enumerate(summ_df.tok):
        for t in tk:
            X[r, ix[t]] = 1
    y, v = summ_df.y.to_numpy(), summ_df.v.to_numpy()
    tau2 = 0.0
    for _ in range(3):
        w = 1 / (v + tau2)
        Pm = np.eye(X.shape[1]) / lam_sd ** 2; Pm[-1, -1] = 1e-6
        A = X.T @ (X * w[:, None]) + Pm
        Ai = np.linalg.inv(A)
        b = Ai @ (X.T @ (w * y))
        res = y - X @ b
        tau2 = max(0.0, float(np.average(res ** 2 - v, weights=w)))
    x = np.zeros(X.shape[1]); x[-1] = 1
    for t in s_tok:
        if t in ix:
            x[ix[t]] = 1
    return float(x @ b), float(x @ Ai @ x) + tau2
