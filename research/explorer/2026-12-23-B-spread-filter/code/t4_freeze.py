"""B3 Task 4a: freeze ten finalists and ten placebos from FIT data only (ADDENDUM 1, POST HOC). No 2026 day is read here.
Educational only - not financial advice.   t4_freeze.py <score dir> <results dir>
Conventions the ADDENDUM left open, fixed here before any VALID number: top third = floor(n/3) of the cell by mean rank (ties: lower best-day share);
"exit type" = capped / open as in the PREREG cells; placebos drawn without replacement in finalist order; overlap checked against every finalist already taken."""
import sys, json
from scipy.stats import rankdata
from t4_common import *
OUT = Path(sys.argv[2]); z, o, days, specs = load(sys.argv[1]); o = o[days <= "2025-12-31"]
assert (z["days"][o] <= "2025-12-31").all() and not (OUT / "finalists_frozen.csv").exists()
N, S = z["N"][:, o], z["S"][:, o]; fs = day_stats(N, S); nf = len(o)
el = (fs.n >= 60) & (fs.days >= 20) & (fs.n / nf >= 1) & (fs.n / nf <= 40); base = (el & (fs.avg > 0)).to_numpy()
side = np.array([s[1]["side"] for s in specs]); cap = np.array(["capped" if s[4] in ("t05s1", "t1s1", "t05s05") else "open" for s in specs])
ctx = np.array([next("up" if c[1] == ">" else "dn" for c in s[1]["conds"] if c[0] in CONTEXT) for s in specs])
cell = np.array([f"{a}-{b}-{c}" for a, b, c in zip(side, cap, ctx)]); r6 = np.zeros(len(base), bool); rk = np.full(len(base), np.nan)
for c in np.unique(cell):
    i = np.flatnonzero(base & (cell == c)); q = fs.iloc[i]
    m = (rankdata(q["share"]) + rankdata(-q["eff"]) + rankdata(-q["eq"])) / 3; rk[i] = m; k = len(i) // 3
    r6[i[np.lexsort((q["share"], m))[:k]]] = True; print(c, len(i), "R6", k)
print("eligible", el.sum(), "BASE", base.sum(), "R6", r6.sum(), "FIT sessions", nf)
P = Panel(); fam, taken, pick, log = set(), [], [], []
for i in sorted(np.flatnonzero(r6), key=lambda i: -fs.eq_t[i]):
    f = specs[i][3]
    if f in fam: log.append((i, "same family")); continue
    s = spec(specs[i][1]); ix = trades(P, s, P.fit); assert len(ix) == fs.n[i], (len(ix), fs.n[i])
    ov = [len(np.intersect1d(P.sd[ix], a)) / min(len(ix), len(a)) for a in taken]; m = max(ov, default=0)
    if m > .60: log.append((i, f"overlap {m:.2f}")); continue
    fam.add(f); taken.append(np.asarray(P.sd[ix])); pick.append((i, m))
    if len(pick) == 10: break
print("skipped", log); rows = []; used = set()
def row(tag, i, **k): return dict(id=tag, spec=int(i), key=specs[i][2], seed=specs[i][0], cell=cell[i], family=specs[i][3], canon=json.dumps(specs[i][1]), **{c: fs[c][i] for c in fs}, mean_rank=rk[i], **k)
for j, (i, m) in enumerate(pick): rows.append(row(f"F{j+1:02d}", i, max_overlap=m))
pool = base & ~r6
for j, (i, _) in enumerate(pick):
    c = np.array([q for q in np.flatnonzero(pool & (side == side[i]) & (cap == cap[i])) if q not in used]); q = c[np.abs(fs.eq_t.to_numpy()[c] - fs.eq_t[i]).argmin()]; used.add(q)
    rows.append(row(f"P{j+1:02d}", q, max_overlap=np.nan))
T = pd.DataFrame(rows); T.to_csv(OUT / "finalists_frozen.csv", index=False)
pd.set_option("display.width", 250, "display.max_columns", 40); print(T.drop(columns=["family", "canon", "key", "seed"]).round(3).to_string()); print(T[["id", "canon"]].to_string(max_colwidth=400) if 0 else "\n".join(T.id + " " + T.canon))
