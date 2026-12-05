"""GEN re-mine 1205 stage B (PREREG): finalists -> own GEN modules -> exact engine (round-5 r5lib: WB-TOP30-1204 raw hits,
first-hit chain, 1-minute walk, testing-account book, LIVE-L latch) on T3, then T2, then 2024-26 (FIT + CHECK).
cwd = engine root (wbt/root). Env R5_T2 / R5_T3 = window roots (data/, cache/1Min).
    python stageb.py pick   T3_PANEL.npz SCREEN_DIR OUT       (gate passers -> ranked, T3-overlap-deduped candidates, modules)
    python stageb.py raw    OUT WIN [n]                       (WIN = T3 | T2 | T1; raw hits per month for candidates)
    python stageb.py roster OUT                               (roster overlap on 2024-26 -> the 40 finalists)
    python stageb.py score  OUT WIN [workers]                 (books per window)
    python stageb.py cards  OUT                               (cards, pass bar, pooled t)
Educational only - not financial advice."""
from __future__ import annotations
import json, math, os, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from mcf.research.generator.spec import CONTEXT, WINDOWS, Spec, setup_name, what  # noqa: E402

N_CAND, N_FINAL, OVL = 60, 40, 0.60
TSTAR = 4.14   # combined N = 30,128 (PREREG_ADD4; 4.133 rounded up)
TAG = os.environ.get("RM_TAG", "RM1205")
SESS = {"T3": 503, "T2": 427}


def _spec(d):
    return Spec(d["side"], d["window"], d["geom"], float(d["min_adv"]), [tuple(c) for c in d["conds"]])


def module_source(spec, name, st):
    lo, hi = WINDOWS[spec.window]
    ind = sorted({c[0] for c in spec.conds if c[0] not in CONTEXT})
    ctx = sorted({c[0] for c in spec.conds if c[0] in CONTEXT})
    cond_src = ",\n    ".join(f"({c[0]!r}, {c[1]!r}, {float(c[2])!r})" for c in spec.conds)
    return f'''"""{name} - GEN re-mine 2026-12-05 (research/generator/remine_1205, mined on T3 2021-01..2022-12 only).
{what(spec)}
T3 frame-label screen (LIVE-L, first qualifying bar per symbol-day; 8000 specs pre-registered): {st.get("n")} trades,
avg {st.get("avg")}R, day t {st.get("day_t")}. Verdict = the exact-engine cards (stageb.py). Educational only - not financial advice."""
import numpy as np

from mcf.research.arena.indicators import compute

SIDE = {spec.side!r}
GEOM = {spec.geom!r}
WINDOW = ({lo}, {hi})          # bar close lo <= tod <= hi (inclusive, as the YAML window)
MIN_ADV = {float(spec.min_adv)!r}
CONTEXT = {ctx!r}              # lab context columns (config `context:`), point-in-time per 5-minute bar
CONDS = [
    {cond_src},
]
LAYERS = {[f"{c[0]} {c[1]} {c[2]:g}" for c in spec.conds] + [f"window {lo}-{hi}"]!r}


def mask(df) -> np.ndarray:
    x = compute(df, names={ind!r}, context=False)
    tod = df["tod"].to_numpy(dtype=float)
    m = (tod >= WINDOW[0]) & (tod <= WINDOW[1])
    with np.errstate(invalid="ignore"):
        for nm, op, v in CONDS:
            if nm in CONTEXT:
                a = df[nm].to_numpy(dtype=float) if nm in df.columns else np.full(len(df), np.nan)
            else:
                a = x[nm].to_numpy(dtype=np.float32).astype(float)
                v = float(np.float32(v))
            if op == "<=":
                m &= a <= v
            elif op == "<":
                m &= a < v
            elif op == ">=":
                m &= a >= v
            elif op == ">":
                m &= a > v
            else:
                m &= a == v
    return np.asarray(m, dtype=bool)
'''


def block(spec, module):
    return {"type": "lab", "module": str(module), "context": sorted({c[0] for c in spec.conds if c[0] in CONTEXT}),
            "min_adv": int(spec.min_adv), "window": list(WINDOWS[spec.window]), "refire": False}


def ovl(a, b):
    return len(a & b) / max(1, min(len(a), len(b)))


def pick(panel, sdir, out):
    sys.path.insert(0, str(HERE))
    import screen as S
    specs = {json.loads(l)["i"]: json.loads(l) for l in open(sdir / "specs.jsonl")}
    sc = [json.loads(l) for l in open(sdir / "scores.jsonl")]
    g = sorted([s for s in sc if s["gate"]], key=lambda s: -s["day_t"])
    print("scored", len(sc), "gate passers", len(g), flush=True)
    S.P = S.load_panel(panel)
    chosen, sets = [], []
    for s in g:
        sp = _spec(specs[s["i"]])
        ix = S.trades_idx(S.P, sp)
        sdset = set(S.P["sd"][ix].tolist())
        if any(ovl(sdset, q) >= OVL for q in sets):
            continue
        chosen.append((s, sp)); sets.append(sdset)
        if len(chosen) >= N_CAND:
            break
    (out / "modules").mkdir(parents=True, exist_ok=True)
    cand = {}
    for j, (s, sp) in enumerate(chosen, 1):
        name = setup_name(sp, "2026-12-05", j).replace("GEN-261205-", f"GEN-{TAG}-")
        mp = out / "modules" / f"GEN-{TAG}-{j:02d}.py"
        mp.write_text(module_source(sp, name, s))
        cand[name] = {"rank": j, "i": s["i"], "key": s["key"], "spec": sp.canon(), "screen_t3": s, "block": block(sp, mp)}
    json.dump(cand, open(out / "candidates.json", "w"), indent=1)
    print("candidates", len(cand), flush=True)


def load_r():
    sys.path.insert(0, str(REPO / "research/pyramid_1124/round5_1205"))
    import r5lib as R
    return R


def raw(out, win, nmax=None):
    R = load_r()
    cand = json.load(open(out / "candidates.json"))
    fin = out / "finalists.json"
    names = json.load(open(fin)) if (fin.exists() and win != "T1") else list(cand)
    if nmax:
        names = names[:nmax]
    R.add_extra({k: cand[k]["block"] for k in cand})
    if win == "T1":
        import research.history2y.lib as lib
        lib.DATA = R.T1DATA
        ms = [m for m in lib.months() if m not in lib.LOCKED_MONTHS and m <= "2026-10"]
        data, head = R.T1DATA, None
    else:
        TT = R.T2 if win == "T2" else R.T3
        ms = sorted(p.name.split("=", 1)[1] for p in (TT / "data/frames").glob("month=*"))
        data, head = TT / "data", None
    d = out / f"raw_{win}"; d.mkdir(exist_ok=True)
    part = os.environ.get("RAW_PART")
    if part:
        k, K = map(int, part.split("/"))
        ms = ms[k::K]
    for m in ms:
        p = d / f"raw_{m}.parquet"
        if p.exists():
            continue
        h = R.raw_month(m, names, data, head)
        if len(h):
            h = h[["setup", "symbol", "date", "tod", "side", "entry", "stop", "tgt", "adv20", "atr_d", "gap"]]
            h["setup"] = h.setup.astype(str)
            if win == "T1":
                h = h[h.date <= "2026-10-08"]
        h.to_parquet(p)
        print(win, m, len(h), flush=True)


def first_sd(h):
    h = h.sort_values(["setup", "symbol", "date", "tod"])
    return {s: set((g.symbol + "|" + g.date).unique()) for s, g in h.groupby("setup")}


def roster(out):
    from glob import glob
    cand = json.load(open(out / "candidates.json"))
    H = pd.concat([pd.read_parquet(p) for p in sorted((out / "raw_T1").glob("raw_*.parquet"))], ignore_index=True)
    mine = first_sd(H)
    wbt = Path(os.environ.get("WBT", "/tmp/claude-0/s/804116598332/scratchpad/wbt"))
    rs = []
    for p in sorted(glob(str(wbt / "raw" / "raw_*.parquet"))):
        x = pd.read_parquet(p, columns=["setup", "symbol", "date"])
        x["setup"] = x.setup.astype(str)
        rs.append(x[x.date <= "2026-10-08"])
    Rr = pd.concat(rs, ignore_index=True)
    ros = {s: set((g.symbol + "|" + g.date).unique()) for s, g in Rr.groupby("setup")}
    fin, rep = [], {}
    for name in sorted(cand, key=lambda k: cand[k]["rank"]):
        a = mine.get(name, set())
        mx, who = 0.0, None
        for s, b in ros.items():
            o = ovl(a, b)
            if o > mx:
                mx, who = o, s
        rep[name] = {"roster_overlap": round(mx, 3), "with": who, "t1_signal_days": len(a)}
        if mx < OVL and len(fin) < N_FINAL:
            fin.append(name)
    json.dump(fin, open(out / "finalists.json", "w"), indent=1)
    json.dump(rep, open(out / "roster_overlap.json", "w"), indent=1)
    print("finalists", len(fin), "dropped", [k for k in rep if rep[k]["roster_overlap"] >= OVL], flush=True)


def score(out, win, nw=2):
    R = load_r()
    cand = json.load(open(out / "candidates.json"))
    fin = json.load(open(out / "finalists.json"))
    R.add_extra({k: cand[k]["block"] for k in cand})
    H = pd.concat([pd.read_parquet(p) for p in sorted((out / f"raw_{win}").glob("raw_*.parquet"))], ignore_index=True)
    H["setup"] = H.setup.astype(str)
    R.B.no_locked(H.date.unique())
    H = H[H.setup.isin(fin)].sort_values(["setup", "symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    T = pd.concat([R.E.build(H, {"parent": k}).assign(var=k) for k in fin if (H.setup == k).any()], ignore_index=True)
    print(win, "trades to walk", len(T), flush=True)
    b = R.score_trades(T, workers=nw, cache=win)
    pickle.dump(b, open(out / f"books_{win}.pkl", "wb"))
    print(win, "scored", len(b), flush=True)


def dayt(r, d):
    s = pd.Series(np.asarray(r, float)).groupby(np.asarray(d).astype(str)).sum()
    return float(s.mean() / (s.std(ddof=1) / math.sqrt(len(s)))) if len(s) > 2 and s.std(ddof=1) > 0 else None


def cards(out):
    R = load_r()
    cand = json.load(open(out / "candidates.json"))
    fin = json.load(open(out / "finalists.json"))
    books = {}
    for w in ("T3", "T2", "T1"):
        p = out / f"books_{w}.pkl"
        if p.exists():
            for k, v in pickle.load(open(p, "rb")).items():
                books.setdefault(k, {"L": [], "8": []})
                books[k]["L"].append(v["L"]); books[k]["8"].append(v["8"])
    books = {k: {c: pd.concat(v[c], ignore_index=True) for c in v} for k, v in books.items()}
    res = {}
    for k in fin:
        if k not in books:
            res[k] = {"status": "unscored or no trades"}; continue
        c = R.card(books, k, SESS)
        bl = books[k]["L"]
        sp = R.split_of(bl.date)
        pool = bl[np.isin(sp, ["T3", "T2"])]
        c["POOLED_T3T2"] = {"n": int(len(pool)), "avg": round(float(pool.rl.mean()), 4) if len(pool) else None,
                            "day_t": round(dayt(pool.rl, pool.date), 2) if len(pool) > 3 else None}
        for w in c:
            x = bl[sp == w] if w != "POOLED_T3T2" else pool
            if len(x):
                dd = x.groupby(x.date.astype(str)).rl.sum()
                c[w]["med_day"] = round(float(dd.median()), 3)
        t3, t2 = c.get("T3", {}), c.get("T2", {})
        fit = pd.concat([bl[np.isin(sp, ["FIT", "CHECK"])]])
        c["Y2426"] = {"n": int(len(fit)), "avg": round(float(fit.rl.mean()), 4) if len(fit) else None}
        conds = {
            "T3 avg>0": t3.get("avg", -1) > 0, "T2 avg>0": t2.get("avg", -1) > 0,
            "T3 wo_best>0": (t3.get("wo_best") or -1) > 0, "T2 wo_best>0": (t2.get("wo_best") or -1) > 0,
            "T3 best<50%": (t3.get("best_share") or 1) < 0.5, "T2 best<50%": (t2.get("best_share") or 1) < 0.5,
            "pooled t>=2": (c["POOLED_T3T2"]["day_t"] or 0) >= 2.0, f"T3 t>={TSTAR}": (t3.get("day_t") or 0) >= TSTAR,
            "2024-26 avg>=0": (c["Y2426"]["avg"] if c["Y2426"]["avg"] is not None else -1) >= 0,
            "T3 tps>=0.1": (t3.get("trades_per_session") or 0) >= 0.1, "T2 tps>=0.1": (t2.get("trades_per_session") or 0) >= 0.1}
        c["fails"] = [x for x, ok in conds.items() if not ok]
        c["PASS"] = not c["fails"]
        c["rank"] = cand[k]["rank"]; c["screen_t3"] = cand[k]["screen_t3"]
        res[k] = c
    json.dump(res, open(out / "cards.json", "w"), indent=1, default=float)
    ok = [k for k in res if res[k].get("PASS")]
    print("PASS", len(ok), ok, flush=True)
    top = sorted([k for k in res if "POOLED_T3T2" in res[k]], key=lambda k: -(res[k]["POOLED_T3T2"]["day_t"] or -99))[:10]
    for k in top:
        c = res[k]
        print(k, {w: (c[w].get("n"), c[w].get("avg"), c[w].get("lr8"), c[w].get("gross"), c[w].get("wo_best"),
                      c[w].get("best_share"), c[w].get("day_t"), c[w].get("green_days"), c[w].get("med_day"))
                  for w in ("T3", "T2", "FIT", "CHECK") if w in c}, c["POOLED_T3T2"], c["fails"], flush=True)


def deploy(out, dest):
    """deploy stubs for PASS cards only: GEN module + YAML block (config/account_gen.yaml format) under dest."""
    import shutil, yaml
    cand = json.load(open(out / "candidates.json")); res = json.load(open(out / "cards.json"))
    dest.mkdir(parents=True, exist_ok=True)
    blocks = {}
    for k, c in res.items():
        if not c.get("PASS"):
            continue
        sp = _spec(cand[k]["spec"])
        mod = dest / Path(cand[k]["block"]["module"]).name
        shutil.copy(cand[k]["block"]["module"], mod)
        blocks[k] = dict(block(sp, f"research/generator/remine_1205/deploy/{mod.name}"), enabled=True, scale_out_r=None,
                         tags=["generated", "gen-remine-1205"],
                         gen={"date": "2026-12-05", "spec": sp.canon(), "key": sp.key(),
                              "bench": {w: {x: c[w].get(x) for x in ("n", "avg", "lr8", "gross", "wo_best", "best_share", "day_t")}
                                        for w in ("T3", "T2", "FIT", "CHECK", "POOLED_T3T2") if w in c}})
    (dest / "blocks.yaml").write_text("# GEN re-mine 1205 BENCH PASS stubs for the Sunday 18:07 seat fill (admission rule applies; not placed).\n"
                                      "# Educational only - not financial advice.\n" + yaml.safe_dump(blocks, sort_keys=False, width=120))
    print("stubs", list(blocks))


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "pick":
        pick(sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]))
    elif mode == "raw":
        raw(Path(sys.argv[2]), sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else None)
    elif mode == "roster":
        roster(Path(sys.argv[2]))
    elif mode == "score":
        score(Path(sys.argv[2]), sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 2)
    elif mode == "deploy":
        deploy(Path(sys.argv[2]), Path(sys.argv[3]))
    elif mode == "cards":
        cards(Path(sys.argv[2]))
