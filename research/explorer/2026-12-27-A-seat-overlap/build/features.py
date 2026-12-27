"""A14 pre-seat features for every pair of lab setups (no Live result is read; only first-seat dates). Educational only.   python features.py <work dir>"""
import sys, ast, json, itertools, subprocess; sys.path[:0] = ["/home/user/MCF"]
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
W = sys.argv[1]; R = "/home/user/MCF"
import signals as S
from mcf.research.arena.indicators import INDICATORS
from mcf.strategies.setups import LabStrategy
cf, miss = S.configs(); lib = S.AD._lib(); fcols = set(lib.load_month("2026-09").columns) | {"spy_fo", "qqq_fo", "breadth", "breadth_open", "qqq_vwap", "disp_prev", "spy_prng"}
KNOWN = (fcols | set(INDICATORS)) - {"symbol", "date", "tod", "ts"}
gm = {}
for k, v in json.loads(subprocess.run(["git", "-C", R, "show", "origin/claude/charming-mccarthy-i3rhhr:research/explorer/2026-12-26-A-gen-parity/build/t1_classes/gate_map.json"], capture_output=True, text=True).stdout).items():
    gm[k.split("||")[0]] = {c for x in v for c in x[2]}
def rulecols(k, v):
    t = ast.parse(open(f"{R}/{v['module']}").read()); docs = {id(n.value) for n in ast.walk(t) if isinstance(n, ast.Expr)}
    c = {n.value for n in ast.walk(t) if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs and n.value in KNOWN}
    return (c, "source") if c else (gm.get(k, set()), "gate_map")
meta = {}
sess = pd.read_csv(f"{W}/setup_sessions.csv.gz", low_memory=False); first = sess.groupby("setup").date.min(); fam = sess.drop_duplicates("setup").set_index("setup").family
WIN = {"OPEN", "AM", "LAM", "MID", "LUNCH", "PM", "LATE"}
for k, v in cf.items():
    st = LabStrategy(k, v["module"], window=v.get("window"), symbols=v.get("symbols"), geom=v.get("geom")); c, src = rulecols(k, v); w = v.get("window") or (950, 1500)
    sd = "long" if st.side == 1 else "short"
    f = fam[k] if not k.startswith("GEN") else f"GEN {next((x for x in k.split('-') if x in WIN), 'NA')} {sd}"
    meta[k] = dict(setup=k, side=st.side, geom=st.geom, lo=max(950, w[0]), hi=min(1500, w[1]), cols="+".join(sorted(c)), cols_from=src, first=first[k], label=f, gen=k.startswith("GEN"), min_adv=v.get("min_adv") or 0, symbols=0 if st.symbols is None else len(st.symbols))
M = pd.DataFrame(meta.values()); M.to_csv(f"{W}/meta.csv", index=False)
x = pd.read_parquet(f"{W}/sig.parquet"); keys = {k: set(zip(g.symbol, g.date)) for k, g in x.groupby("setup")}; n = {k: len(keys.get(k, ())) for k in meta}
dr = x.pivot_table(index="date", columns="setup", values="r", aggfunc="mean").reindex(columns=list(meta)); V = dr.to_numpy(); ok = np.isfinite(V)
mins = lambda t: t // 100 * 60 + t % 100
rows = []; _R = M.to_dict("records")
for i, j in itertools.combinations(range(len(_R)), 2):
    a, b = _R[i], _R[j]; A, B = keys.get(a["setup"], set()), keys.get(b["setup"], set()); I = len(A & B) if A and B else 0
    ov = I / min(len(A), len(B)) if A and B else 0.; jac = I / (len(A) + len(B) - I) if A and B else 0.; s = a["side"] * b["side"]
    m = ok[:, i] & ok[:, j]; q = int(m.sum()); r = np.corrcoef(V[m, i], V[m, j])[0, 1] if q >= 5 and V[m, i].std() > 0 and V[m, j].std() > 0 else np.nan
    ca, cb = set(filter(None, a["cols"].split("+"))), set(filter(None, b["cols"].split("+"))); lo, hi = max(a["lo"], b["lo"]), min(a["hi"], b["hi"])
    w = max(0, mins(hi) - mins(lo) + 5) / (mins(max(a["hi"], b["hi"])) - mins(min(a["lo"], b["lo"])) + 5); cj = len(ca & cb) / len(ca | cb) if ca | cb else 0.
    rows.append((a["setup"], b["setup"], s, len(A), len(B), I, ov, jac, s * ov, q, r, (r * q / (q + 10)) if np.isfinite(r) else 0., cj, w, s * cj * w, int(a["label"] == b["label"])))
P = pd.DataFrame(rows, columns="a b same_side n_a n_b n_ab overlap jaccard x1 screen_days screen_r x2 rule_jac window_jac x3 label".split())
P.to_parquet(f"{W}/pairs.parquet", index=False); print(len(M), len(P), M.cols_from.value_counts().to_dict(), "no rule columns", (M.cols == "").sum(), "zero-signal setups", sum(v == 0 for v in n.values()), "not run", len(miss))
