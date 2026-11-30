"""LOCKIN-1130 bench book engine (after research/primshorts_1126/booksim.py) with a per-minute MTM curve.
Primary book rules: <= 77 open lots, <= 30 per setup, <= 3 per setup-symbol, burst brake 30 entries / 10 min per setup,
-2R per-setup latch on realised R, -20R account halt on realised + open marks. Marks = 1-minute close path in R less the
lot's LIVE-L market exit cost (after costs). Lock mechanics are applied afterwards on the base book's taken lots
(mechanics.py); book feedback after a trigger (latch / caps) is ignored in both the mechanic and its controls.
Educational only - not financial advice."""
import numpy as np

M0, M1 = 570, 960  # 09:30 .. 16:00 (minute of day)


class Lots:
    """One day's candidate lots (sorted by em) with path access."""

    def __init__(self, g, PC, PA):
        self.si = g.si.to_numpy(); self.side = g.side.to_numpy(float); self.ent = g.entry.to_numpy(float)
        self.risk = g.risk.to_numpy(float); self.em = g.em.to_numpy(int); self.xm = np.minimum(g.xm.to_numpy(int), M1 - 1)
        self.r = g.r.to_numpy(float); self.xc = g.xc.to_numpy(float); self.off = g.off.to_numpy(int); self.n = g.n.to_numpy(int)
        self.sym = g.symbol.to_numpy(); self.PC, self.PA = PC, PA
        self.N = len(g)

    def marks(self, k):
        a = self.PC[self.off[k]: self.off[k] + self.n[k]].astype(float)
        return self.side[k] * (a - self.ent[k]) / self.risk[k] - self.xc[k]

    def adv(self, k):
        a = self.PA[self.off[k]: self.off[k] + self.n[k]].astype(float)
        return self.side[k] * (a - self.ent[k]) / self.risk[k] - self.xc[k]

    def mark_at(self, k, m):
        """after-cost exit-now value at minute m (em <= m < xm); at/after xm the original R."""
        if m >= self.xm[k]:
            return self.r[k]
        a = self.PC[self.off[k] + min(max(m - self.em[k], 0), self.n[k] - 1)]
        return self.side[k] * (float(a) - self.ent[k]) / self.risk[k] - self.xc[k]


def base_day(L, nset, cap=77, scap=30, symcap=3, H=20.0):
    """Returns taken mask and the per-minute MTM curve (index m - M0), realised part and open-lot count per minute."""
    taken = np.zeros(L.N, bool)
    curve = np.zeros(M1 - M0); rcurve = np.zeros(M1 - M0); nopen = np.zeros(M1 - M0, int); nshort = np.zeros(M1 - M0, int)
    if L.N == 0:
        return taken, curve, rcurve, nopen, nshort
    by_m = {}
    for k in range(L.N):
        by_m.setdefault(int(L.em[k]), []).append(k)
    realized = np.zeros(nset); latched = np.zeros(nset, bool); open_ = []; cnt = np.zeros(nset, int); symcnt = {}
    recent = [[] for _ in range(nset)]; halted = False
    MK = {}

    def realize(m):
        nonlocal open_
        keep = []
        for k in open_:
            if L.xm[k] <= m:
                realized[L.si[k]] += L.r[k]; cnt[L.si[k]] -= 1; symcnt[(L.si[k], L.sym[k])] -= 1
            else:
                keep.append(k)
        open_ = keep
    for m in range(min(by_m), M1):
        realize(m)
        latched[realized <= -2.0 + 1e-12] = True
        for k in by_m.get(m, ()):
            s = L.si[k]
            if halted or latched[s] or len(open_) >= cap or cnt[s] >= scap or symcnt.get((s, L.sym[k]), 0) >= symcap:
                continue
            recent[s] = [t for t in recent[s] if t > m - 10]
            if len(recent[s]) >= 30:
                continue
            recent[s].append(m); open_.append(k); cnt[s] += 1; taken[k] = True
            symcnt[(s, L.sym[k])] = symcnt.get((s, L.sym[k]), 0) + 1
            MK[k] = L.marks(k)
        realize(m)
        ur = 0.0; ns = 0
        for k in open_:
            a = MK[k]; ur += a[min(m - L.em[k], len(a) - 1)]; ns += L.side[k] < 0
        i = m - M0
        rcurve[i] = realized.sum(); curve[i] = rcurve[i] + ur; nopen[i] = len(open_); nshort[i] = ns
        if curve[i] <= -H + 1e-12:
            halted = True
    return taken, curve, rcurve, nopen, nshort
