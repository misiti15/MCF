"""VPRIMARY-1130 book engine (E4 "VP-book", a direct extension of research/lockin_1130/engine.py base_day, itself after
research/primshorts_1126/booksim.py; rule 31: same engine lineage, label E4 on every number).
Adds what base_day lacks for a cross-setup account: account-wide <= 3 lots per symbol (same side only), the netting rule
(opposite side held -> skip), lot-level rank ties, LATCH-OPEN, and skip accounting per rule.
Only new entries are blocked by the halt / latch / caps, so they are evaluated at each entry from the exact per-minute
curve of the lots already taken (lots entered later contribute 0 before their entry minute).
Educational only - not financial advice."""
import numpy as np

M0, M1 = 570, 960
NM = M1 - M0
SLOT_USD = 100000 * 3.2 / 77  # Primary capital per slot


class Day:
    """One session's lots (DataFrame rows with strategy, symbol, side, em, xm, r, cost, entry, rps) + mark matrix."""

    def __init__(self, g, grids):
        g = g.sort_values(["em"]).reset_index(drop=True)
        self.g = g; self.N = len(g)
        self.em = np.clip(g.em.to_numpy(float), M0, M1 - 1); self.xm = np.clip(np.maximum(g.xm.to_numpy(float), self.em), M0, M1)
        self.ei = (np.floor(self.em) - M0).astype(int); self.xi = np.minimum((np.ceil(self.xm) - M0).astype(int), NM)
        self.r = g.r.to_numpy(float); self.side = g.side.to_numpy(int); self.sym = g.symbol.to_numpy(); self.st = g.strategy.to_numpy()
        self.acct_w = g.acct_w.to_numpy(float)
        M = np.zeros((self.N, NM), np.float32); C = np.zeros((self.N, NM), np.float32); self.nomark = 0
        for k in range(self.N):
            a, b = self.ei[k], self.xi[k]
            gr = grids.get((self.sym[k], g.date.iat[0]))
            if gr is not None and b > a:
                mk = self.side[k] * (gr[a:b] - g.entry.iat[k]) / g.rps.iat[k] - g.cost.iat[k]
                M[k, a:b] = np.clip(mk, -1.5, 3.0)
            elif b > a:
                self.nomark += 1
            M[k, b:] = self.r[k]; C[k, b:] = self.r[k]
        self.M, self.C = M, C


def run(day, setups, latch_open=False, cap=77, scap=30, symcap=3, H=20.0, L=2.0, brake=30):
    """setups: ordered list (rank order) of setup names in this account. Returns (taken mask, skip counts)."""
    rank = {s: i for i, s in enumerate(setups)}
    sel = np.array([s in rank for s in day.st]) if day.N else np.zeros(0, bool)
    idx = [k for k in np.flatnonzero(sel)]
    idx.sort(key=lambda k: (day.em[k], rank[day.st[k]]))
    taken = np.zeros(day.N, bool); skip = dict(halt=0, latch=0, slots=0, setup_cap=0, sym_cap=0, netting=0, brake=0)
    cur = np.zeros(NM); sopen = {s: np.zeros(NM) for s in setups}; sclosed = {s: np.zeros(NM) for s in setups}
    tk = []; recent = {s: [] for s in setups}
    for k in idx:
        t = day.ei[k]; s = day.st[k]; m = day.em[k]
        if t > 0 and cur[:t].min() <= -H + 1e-12:
            skip["halt"] += 1; continue
        if t > 0:
            v = sopen[s][:t].min() if latch_open else sclosed[s][:t].min()
            if v <= -L + 1e-12:
                skip["latch"] += 1; continue
        op = [j for j in tk if day.em[j] <= m < day.xm[j]]
        if len(op) >= cap:
            skip["slots"] += 1; continue
        if sum(day.st[j] == s for j in op) >= scap:
            skip["setup_cap"] += 1; continue
        same = [j for j in op if day.sym[j] == day.sym[k]]
        if any(day.side[j] != day.side[k] for j in same):
            skip["netting"] += 1; continue
        if len(same) >= symcap:
            skip["sym_cap"] += 1; continue
        recent[s] = [x for x in recent[s] if x > m - 10]
        if len(recent[s]) >= brake:
            skip["brake"] += 1; continue
        recent[s].append(m); tk.append(k); taken[k] = True
        cur += day.M[k]; sopen[s] += day.M[k]; sclosed[s] += day.C[k]
    return taken, skip
