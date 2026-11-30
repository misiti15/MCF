"""LOCKIN-1130 Part 2 live replay (descriptive, never a pass input): the 11 mechanics on each account's live journal,
10-23..11-27, at poll (~1 min) resolution or bar resolution on days without poll marks. X = k x the account's expanding
daily sd (>= 5 prior days, shifted one day); days without 5 prior days are not eligible (kept as is). Early exits use the
lot's mark at the next minute less an extra half of the lot's LR8 cost. Controls: C2 constant cut (exposure ratio), C1
same-day random (entry rules: random lot removal; exit rules: same action at a random minute), 100 draws.
Usage: python live_replay.py LIVE_DIR OUTDIR. Educational only - not financial advice."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
LIVE, OUT = sys.argv[1], sys.argv[2]
os.environ["LOCKIN_LIVE"] = LIVE
from live_common import NAMES, curves  # noqa: E402

rng = np.random.default_rng(11301)
NDR = 100


class Day:
    def __init__(self, dd):
        self.j = dd["j"].sort_values("em"); self.cu = dd["cu"]; self.lm = dd["lotmark"]
        self.ids = list(self.j.index); self.em = self.j.em.to_numpy(); self.xm = self.j.xm.to_numpy()
        self.r = self.j.r.to_numpy(); self.side = self.j.side.to_numpy(); self.xc = 0.5 * self.j.cost.fillna(0).to_numpy()
        self.ser = {}
        if self.lm is None:
            pos = dd["pos"]; jj = self.j.reset_index().rename(columns={"index": "lid"})
            if len(pos):
                m = pos.reset_index().merge(jj[["lid", "symbol", "strategy", "side", "entry", "em", "xm"]], on=["symbol", "strategy", "side"],
                                            suffixes=("", "_j"))
                m = m[(m.tm >= m.em - 1.5) & (m.tm <= m.xm + 1.5)].copy()
                m["de"] = (m.entry - m.entry_j).abs()
                m = m.sort_values("de").drop_duplicates("index").sort_values("tm")
                for lid, g in m.groupby("lid"):
                    self.ser[lid] = (g.tm.to_numpy(), g.ur.to_numpy() - dd["cbar"])
        else:
            for lid, mk in self.lm.items():
                ok = np.isfinite(mk)
                self.ser[lid] = (np.arange(570, 960)[ok].astype(float), mk[ok])

    def mark(self, i, m):
        """after-cost exit value of lot i at minute m (next mark at or after m); original R if closed by then."""
        if self.xm[i] <= m + 1:
            return self.r[i]
        s = self.ser.get(self.ids[i])
        if s is None:
            return self.r[i]
        k = np.searchsorted(s[0], m, side="left")
        if k >= len(s[0]):
            return self.r[i]
        return s[1][k] - self.xc[i]

    def path_after(self, i, m):
        s = self.ser.get(self.ids[i])
        if s is None:
            return np.array([]), np.array([])
        ok = (s[0] > m) & (s[0] < self.xm[i])
        return s[0][ok], s[1][ok] - self.xc[i]


def first_cross(cu, X):
    w = np.flatnonzero(cu >= X)
    return 570 + int(w[0]) if len(w) else None


def l3_fire(cu, X, frac=0.5):
    armed, pk = False, -np.inf
    for k, v in enumerate(cu):
        pk = max(pk, v); armed = armed or v >= X
        if armed and v <= frac * pk:
            return 570 + k
    return None


def act_block(D, t):
    R = D.r.copy(); w = np.ones(len(R)); cut = D.em >= t + 1; R[cut] = 0; w[cut] = 0
    return R, w


def act_flat(D, t, win=None, block=True):
    R = D.r.copy(); w = np.ones(len(R))
    for i in range(len(R)):
        if D.em[i] <= t + 0.999 and D.xm[i] > t + 1:
            if win is not None and D.mark(i, t) < win:
                continue
            R[i] = D.mark(i, t + 1)
        elif block and win is None and D.em[i] >= t + 1:
            R[i] = 0; w[i] = 0
    return R, w


def act_be(D, t):
    R = D.r.copy(); w = np.ones(len(R))
    for i in range(len(R)):
        if D.em[i] <= t + 0.999 and D.xm[i] > t + 1 and D.mark(i, t) > 0:
            tm, v = D.path_after(i, t)
            h = np.flatnonzero(v <= 0)
            if len(h):
                R[i] = min(0.0, v[h[0]]) if v[h[0]] < 0 else 0.0
    return R, w


def p1(D):
    R = D.r.copy(); w = np.ones(len(R))
    for i in range(len(R)):
        tm, v = D.path_after(i, D.em[i] - 0.001)
        h = np.flatnonzero(v >= 0.5)
        if not len(h):
            continue
        v1 = v[h[0] + 1] if h[0] + 1 < len(v) else D.r[i]
        rest = v[h[0] + 2:]; hh = np.flatnonzero(rest <= 0)
        v2 = (0.0 if rest[hh[0]] >= -0.05 else rest[hh[0]]) if len(hh) else D.r[i]
        R[i] = 0.5 * v1 + 0.5 * v2
    return R, w


def closed_at(D, w, m, upto):
    return float(sum(w[q] * D.r[q] for q in range(upto) if D.xm[q] <= m))


def h1(D, t):
    R = D.r.copy(); w = np.ones(len(R)); post = []
    for i in range(len(R)):
        if D.em[i] <= t + 0.999:
            continue
        m = D.em[i]; banked = closed_at(D, w, m, i)
        nopen = sum(1 for q in post if D.xm[q] > m)
        if nopen + 1 <= banked:
            post.append(i)
        else:
            R[i] = 0; w[i] = 0
    return R, w


def h2(D):
    R = D.r.copy(); w = np.ones(len(R))
    for i in range(len(R)):
        if D.em[i] < 600:
            continue
        if not closed_at(D, w, D.em[i], i) > 0:
            w[i] = 0.5; R[i] = 0.5 * D.r[i]
    return R, w


def s1(D, t):
    R = D.r.copy(); w = np.ones(len(R))
    for i in range(len(R)):
        if D.em[i] <= t + 0.999:
            continue
        op = [q for q in range(i) if w[q] > 0 and D.xm[q] > D.em[i]]
        if op and sum(1 for q in op if D.side[q] == D.side[i]) / len(op) >= 0.8:
            R[i] = 0; w[i] = 0
    return R, w


CFGS = ["L1-k0.25", "L1-k0.5", "L2-k0.25", "L2-k0.5", "L3-k0.25-50", "T1-1015", "T1-1100", "P1", "H1", "H2", "S1"]


def run_cfg(c, D, X25, X50):
    X = X50 if "k0.5" in c else X25
    if c.startswith("L1"):
        t = first_cross(D.cu, X); return (act_block(D, t) if t else (D.r.copy(), np.ones(len(D.r)))), t, "entry"
    if c.startswith("L2"):
        t = first_cross(D.cu, X); return (act_be(D, t) if t else (D.r.copy(), np.ones(len(D.r)))), t, "be"
    if c.startswith("L3"):
        t = l3_fire(D.cu, X); return (act_flat(D, t) if t else (D.r.copy(), np.ones(len(D.r)))), t, "flat"
    if c.startswith("T1"):
        t = 615 if c.endswith("1015") else 660; return act_flat(D, t, win=0.5, block=False), t, "win"
    if c == "P1":
        return p1(D), None, "p1"
    if c == "H1":
        t = first_cross(D.cu, X25); return (h1(D, t) if t else (D.r.copy(), np.ones(len(D.r)))), t, "entry"
    if c == "H2":
        return h2(D), None, "entry_w"
    if c == "S1":
        t = first_cross(D.cu, X25); return (s1(D, t) if t else (D.r.copy(), np.ones(len(D.r)))), t, "entry"


rows = []
for a, nm in NAMES.items():
    CV = curves(a)
    dates = sorted(CV); dayR = pd.Series({d: CV[d]["cu"][-1] for d in dates})
    for n, d in enumerate(dates):
        prior = dayR.iloc[:n]
        D = Day(CV[d]); base = D.r.sum(); peak = float(D.cu.max())
        row = dict(acct=nm, date=d, base=base, peak=peak, eligible=len(prior) >= 5, lots=len(D.r))
        if len(prior) >= 5:
            sd = prior.std(); X25, X50 = 0.25 * sd, 0.5 * sd
            row["X25"] = X25
            mins = np.arange(int(D.em.min()), int(D.xm.max())) if len(D.r) else np.array([570])
            for c in CFGS:
                (R, w), t, kind = run_cfg(c, D, X25, X50)
                row[c] = R.sum(); row[c + "_w"] = w.sum(); row[c + "_fired"] = t is not None and kind not in ("win", "p1", "entry_w")
                dr = np.zeros(NDR)
                if c in ("L1-k0.25", "L3-k0.25-50", "S1") and row[c + "_fired"]:
                    nrem = int((w == 0).sum())
                    for k in range(NDR):
                        if c == "L3-k0.25-50":
                            Rr, _ = act_flat(D, int(rng.choice(mins))); dr[k] = Rr.sum() - base
                        elif nrem:
                            dr[k] = -D.r[rng.choice(len(D.r), nrem, replace=False)].sum()
                row[c + "_c1"] = dr
        rows.append(row)
    print(nm, len(dates), flush=True)

T = pd.DataFrame(rows)
E = T[T.eligible].copy()
out = []
for grp, x in [("Primary", E[E.acct == "Primary"]), ("All 8 accounts", E)] + [(nm, E[E.acct == nm]) for nm in list(NAMES.values())[1:]]:
    if not len(x):
        continue
    for c in CFGS:
        dd = x[c] - x.base; f = x[c + "_w"].sum() / x.lots.sum()
        pk = x.peak >= x.X25
        best = dd.max() / dd.sum() if dd.sum() > 0 else np.nan
        r = dict(group=grp, cfg=c, days=len(x), fired=int(x[c + "_fired"].sum()), dR=dd.sum(), dR_day=dd.mean(),
                 best_share=best, dR_wo_best=dd.sum() - dd.max(), c2_dR=((f - 1) * x.base).sum() if c in ("L1-k0.25", "L1-k0.5", "H1", "H2", "S1", "L3-k0.25-50") else np.nan,
                 red_b=int((x.base <= 0).sum()), red_n=int((x[c] <= 0).sum()), pk_days=int(pk.sum()),
                 pk_close_b=x.base[pk].mean(), pk_close_n=x[c][pk].mean(), w5_b=np.sort(x.base)[:5].sum(), w5_n=np.sort(x[c])[:5].sum())
        if c in ("L1-k0.25", "L3-k0.25-50", "S1"):
            C1 = np.vstack([v if isinstance(v, np.ndarray) else np.zeros(NDR) for v in x[c + "_c1"]])
            tot = C1.sum(0); r["c1_pct"] = float((tot < dd.sum()).mean() * 100)
            r["red_c1_mean"] = float(np.mean([((x.base.to_numpy() + C1[:, k]) <= 0).sum() for k in range(NDR)]))
        out.append(r)
O = pd.DataFrame(out)
os.makedirs(OUT, exist_ok=True)
T.drop(columns=[c for c in T.columns if c.endswith("_c1")]).to_csv(f"{OUT}/live_replay_days.csv", index=False)
O.to_csv(f"{OUT}/live_replay.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
txt = "LIVE REPLAY (descriptive; eligible days only = >= 5 prior days per account)\n" + O.round(2).to_string(index=False)
open(f"{OUT}/live_replay_out.txt", "w").write(txt + "\n\nEducational only - not financial advice.\n"); print(txt)
