"""GEN re-mine 1205 stage A: draw N specs (PREREG grammar) and score each on the T3 panel (frame-label screen, LIVE-L).
    python screen.py T3_PANEL.npz OUT_DIR [N] [workers]
Writes OUT_DIR/specs.jsonl (every scored spec, in draw order) and OUT_DIR/scores.jsonl.
Educational only - not financial advice."""
from __future__ import annotations
import json, os, sys, time
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from mcf.research.generator.spec import (CONTEXT, IND, QUANT_HI, QUANT_LO, WINDOWS, Spec, nice)  # noqa: E402

SEED = 20261205
GE = tuple(os.environ.get("RM_GEOMS", "t05s1,t1s1,t1s05").split(","))
SEED = int(os.environ.get("RM_SEED", SEED))
ADV = (20e6, 50e6, 95e6, 150e6)
P = None


def load_panel(path):
    z = np.load(path, allow_pickle=False)
    a = {k: z[k] for k in z.files}
    sym, date = a.pop("sym"), a.pop("date")
    no = pd.Series(np.unique(date))
    assert not ((no >= "2024-11-01") & (no <= "2025-02-28")).any()
    a["sd"] = pd.factorize(pd.Series(sym).str.cat(pd.Series(date), sep="|"))[0].astype(np.int32)
    day, days = pd.factorize(date)
    a["day"] = day.astype(np.int32)
    a["_days"] = np.asarray(days).astype(str)
    a["_sym"] = sym
    return a


def qtab(a, n=400_000):
    rng = np.random.default_rng(0)
    pick = np.sort(rng.choice(len(a["tod"]), size=min(n, len(a["tod"])), replace=False))
    out = {}
    for k in IND:
        v = a[k][pick].astype(np.float64); v = v[np.isfinite(v)]
        if len(v) < 1000:
            continue
        qs = np.quantile(v, QUANT_LO + QUANT_HI)
        out[k] = {q: float(x) for q, x in zip(QUANT_LO + QUANT_HI, qs)}
    return out


def draw(rng, qt):
    side = "short" if rng.random() < 0.60 else "long"
    window = str(rng.choice(list(WINDOWS)))
    geom = str(rng.choice(GE))
    adv = float(rng.choice(ADV))
    cn = str(rng.choice(list(CONTEXT)))
    op, v = CONTEXT[cn][rng.integers(len(CONTEXT[cn]))]
    conds = [(cn, op, float(v))]
    n_trig = int(rng.choice([1, 1, 2])); n_state = min(int(rng.choice([0, 1, 1, 2])), 4 - n_trig)
    used = set()
    trig = [k for k, x in IND.items() if x[0] == "trigger" and k in qt]
    state = [k for k, x in IND.items() if x[0] == "state" and k in qt]
    for pool, n in ((trig, n_trig), (state, n_state)):
        for _ in range(n):
            cands = [k for k in pool if IND[k][1] not in used]
            if not cands:
                break
            k = str(rng.choice(cands)); used.add(IND[k][1])
            kind = str(rng.choice(IND[k][3].split()))
            if kind in ("bin", "cat1"):
                conds.append((k, "==", 1.0))
            elif kind == "cat-1":
                conds.append((k, "==", -1.0))
            elif kind == "lo":
                conds.append((k, "<=", nice(qt[k][float(rng.choice(QUANT_LO))])))
            else:
                conds.append((k, ">=", nice(qt[k][float(rng.choice(QUANT_HI))])))
    if "atrd" not in used and rng.random() < 2 / 3:
        conds.append(("atr_d_pct", ">=", float(rng.choice([2.0, 3.0]))))
    return Spec(side, window, geom, adv, conds)


def _cmp(x, op, v):
    with np.errstate(invalid="ignore"):
        if op == "<=":
            return x <= v
        if op == "<":
            return x < v
        if op == ">=":
            return x >= v
        if op == ">":
            return x > v
        return x == v


def trades_idx(a, spec):
    lo, hi = WINDOWS[spec.window]
    tod = a["tod"]
    m = (tod >= lo) & (tod <= hi) & (a["adv20"] >= spec.min_adv)
    for c in spec.conds:
        if c[0] in CONTEXT:
            m &= _cmp(a[c[0]], c[1], np.float16(c[2]))
    idx = np.flatnonzero(m)
    for c in spec.conds:
        if c[0] in CONTEXT:
            continue
        idx = idx[_cmp(a[c[0]][idx].astype(np.float32), c[1], np.float32(c[2]))]
        if not len(idx):
            return idx
    s = a["sd"][idx]
    return idx[np.r_[True, s[1:] != s[:-1]]]


def dstats(r, day, n_days):
    n = len(r)
    if n < 3:
        return {"n": int(n)}
    S = np.bincount(day, r, minlength=n_days); N = np.bincount(day, minlength=n_days)
    act = N > 0
    d = S[act]; nd = len(d); tot = float(r.sum())
    o = {"n": int(n), "days": int(nd), "avg": round(float(r.mean()), 4), "tot": round(tot, 2)}
    if nd > 2 and d.std(ddof=1) > 0:
        o["day_t"] = round(float(d.mean() / (d.std(ddof=1) / np.sqrt(nd))), 3)
        b = int(np.argmax(S * act - (~act) * 1e9))
        nb = int(N[b]); o["wo_best"] = round((tot - S[b]) / max(n - nb, 1), 4)
        top2 = np.argsort(np.where(act, S, -1e9))[-2:]
        o["wo_top2"] = round((tot - S[top2].sum()) / max(n - int(N[top2].sum()), 1), 4)
        o["best_share"] = round(float(S[b] / tot), 3) if tot > 0 else None
        o["green"] = round(float((d > 0).mean()), 3); o["med_day"] = round(float(np.median(d)), 3)
    return o


def score(spec):
    a = P
    out = f"{spec.side}_{spec.geom}"
    idx = trades_idx(a, spec)
    r = a["rl_" + out][idx].astype(np.float64)
    ok = np.isfinite(r); idx, r = idx[ok], r[ok]
    nd = len(a["_days"])
    st = dstats(r, a["day"][idx], nd)
    if len(idx):
        st["lr8"] = round(float(np.nanmean(a["r8_" + out][idx])), 4)
        st["gross"] = round(float(np.nanmean(a["rg_" + out][idx])), 4)
    st["tps"] = round(len(idx) / nd, 3)
    return st


def gate(st):
    return (st.get("n", 0) >= 50 and st.get("tps", 0) >= 0.1 and st.get("avg", -1) > 0 and st.get("wo_best", -1) > 0
            and (st.get("best_share") or 1) < 0.5 and st.get("day_t") is not None)


def _job(i_spec):
    i, sp = i_spec
    return i, score(Spec(sp["side"], sp["window"], sp["geom"], sp["min_adv"], [tuple(c) for c in sp["conds"]]))


if __name__ == "__main__":
    panel, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    N = int(sys.argv[3]) if len(sys.argv) > 3 else 8000
    nw = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    t0 = time.time()
    P = load_panel(panel)
    print("panel", len(P["tod"]), "days", len(P["_days"]), f"{time.time()-t0:.0f}s", flush=True)
    qt = qtab(P)
    json.dump(qt, open(out / "qtab_t3.json", "w"))
    reg = {json.loads(l)["k"] for l in open(ROOT / "research/generator/registry.jsonl") if l.strip().startswith("{\"k\"")}
    EXCL = set()
    if os.environ.get("RM_EXCL"):
        EXCL = {json.loads(l)["key"] for l in open(os.environ["RM_EXCL"])}
    rng = np.random.default_rng(SEED)
    specs, seen, skipped = [], set(), 0
    while len(specs) < N:
        s = draw(rng, qt); k = s.key()
        if k in reg or k in seen or k in EXCL:
            skipped += 1; continue
        seen.add(k); specs.append(dict(s.canon(), key=k))
    with open(out / "specs.jsonl", "w") as f:
        for i, s in enumerate(specs):
            f.write(json.dumps(dict(s, i=i)) + "\n")
    print("drawn", len(specs), "skipped (registry/dup)", skipped, flush=True)
    from multiprocessing import get_context
    done = 0
    with get_context("fork").Pool(nw) as pool, open(out / "scores.jsonl", "w") as f:
        for i, st in pool.imap_unordered(_job, list(enumerate(specs)), chunksize=8):
            f.write(json.dumps(dict(st, i=i, key=specs[i]["key"], gate=bool(gate(st))), default=float) + "\n")
            done += 1
            if done % 250 == 0:
                f.flush(); print("scored", done, f"{time.time()-t0:.0f}s", flush=True)
    print("done", done, f"{time.time()-t0:.0f}s", flush=True)
