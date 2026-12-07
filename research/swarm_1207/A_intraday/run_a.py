"""SWARM_1207 lane A runner: T3 screen of every pre-registered config, then T2 / X for T3 passes only.
Educational only - not financial advice.  python run_a.py  -> library.jsonl (+ scratch t3 records)"""
import json
import math
import pickle
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "harness"))
sys.path.insert(0, str(HERE))
import numpy as np  # noqa: E402
import swarmlib as S  # noqa: E402
import families as FM  # noqa: E402

LANE = "A_intraday"
SCR = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/swarm/A_intraday")
SCR.mkdir(parents=True, exist_ok=True)
FAMS = FM.fam()
NTRIG = sum(len(t) for _, _, t in FAMS)
N = NTRIG * 8 + len(FAMS) * 4
BAR = S.deflated_bar(N)


def umask(u):
    if u == "etf":
        return lambda P: S.default_universe(P) & P.symbol.astype(str).isin(FM.ETFS)
    return None


def load(win, tod):
    return FM.add_cols(S.load_snap(win, tods=[tod]))


def screen_t3():
    out = SCR / "t3.pkl"
    if out.exists():
        return pickle.load(open(out, "rb"))
    recs = []
    bytod = {}
    for f, mech, T in FAMS:
        for t in T:
            bytod.setdefault(t[2], []).append((f, mech, t))
    t0 = time.time()
    for tod, items in sorted(bytod.items()):
        P = load("T3", tod)
        for f, mech, (tid, desc, _, fn, u) in items:
            for hz, oc in FM.OUTCOMES:
                for sd in FM.SIDES:
                    pid = f"{tid}|{hz}|{oc}|{'L' if sd > 0 else 'S'}"
                    r = S.evaluate_all(lambda w, P, fn=fn: fn(P),
                                       lane=LANE, pattern_id=pid, family=f, desc=desc, side=sd, horizon=hz, outcome=oc,
                                       tods=[tod], n_tried=N, mechanism=mech, universe_mask=umask(u),
                                       group="ETF" if u == "etf" else "A", windows=("T3",), panels={"T3": P})
                    r["params"] = {"trigger": tid, "universe": u}
                    recs.append(r)
        print(f"T3 tod {tod}: {len(recs)} recs, {time.time() - t0:.0f}s", flush=True)
        del P
    # F22 layers on each family's best T3 config (n >= 100)
    lay = []
    for f, mech, T in FAMS:
        cand = [r for r in recs if r["family"] == f and r["windows"]["T3"].get("n", 0) >= 100 and r["windows"]["T3"].get("z_dm") is not None
                and not (isinstance(r["windows"]["T3"].get("z_dm"), float) and math.isnan(r["windows"]["T3"]["z_dm"]))]
        if not cand:
            continue
        b = max(cand, key=lambda r: r["windows"]["T3"]["z_dm"])
        trig = {t[0]: t for t in T}[b["params"]["trigger"]]
        for k, d, lf in FM.LAYERS:
            lay.append((b, trig, k, d, lf))
    bytod = {}
    for x in lay:
        bytod.setdefault(x[1][2], []).append(x)
    for tod, items in sorted(bytod.items()):
        P = load("T3", tod)
        for b, (tid, desc, _, fn, u), k, d, lf in items:
            sd = b["side"]
            pid = f"F22_{tid}+{k}|{b['horizon']}|{b['outcome']}|{'L' if sd > 0 else 'S'}"
            trg = (lambda fn, lf, sd: lambda w, P: (fn(P) & lf(P, sd)))(fn, lf, sd)
            r = S.evaluate_all(trg, lane=LANE, pattern_id=pid, family="F22_layers", desc=f"{desc} + {d}", side=sd,
                               horizon=b["horizon"], outcome=b["outcome"], tods=[tod], n_tried=N,
                               mechanism=b["mechanism"] + " Layer: " + d, universe_mask=umask(u),
                               group="ETF" if u == "etf" else "A", windows=("T3",), panels={"T3": P})
            r["params"] = {"trigger": tid, "universe": u, "layer": k, "parent": b["pattern_id"]}
            r["layers"] = [tid, k]
            recs.append(r)
        del P
    print(f"T3 done: {len(recs)} configs (pre-registered {N})", flush=True)
    pickle.dump(recs, open(out, "wb"))
    return recs


def confirm(recs):
    trig = {t[0]: (t, f, m) for f, m, T in FAMS for t in T}
    lay = {k: lf for k, _, lf in FM.LAYERS}
    passers = [r for r in recs if r["t3_pass"]]
    print(f"T3 passes: {len(passers)} / {len(recs)} at bar {BAR:.2f}", flush=True)
    bytod = {}
    for r in passers:
        bytod.setdefault(r["tods"][0], []).append(r)
    done = {}
    for tod, items in sorted(bytod.items()):
        PP = {"T3": load("T3", tod), "T2": load("T2", tod), "X": load("X", tod)}
        for r in items:
            (tid, desc, _, fn, u), f, m = trig[r["params"]["trigger"]]
            if "layer" in r["params"]:
                lf, sd = lay[r["params"]["layer"]], r["side"]
                tg = (lambda fn, lf, sd: lambda w, P: fn(P) & lf(P, sd))(fn, lf, sd)
            else:
                tg = (lambda fn: lambda w, P: fn(P))(fn)
            r2 = S.evaluate_all(tg, lane=LANE, pattern_id=r["pattern_id"], family=r["family"], desc=r["desc"], side=r["side"],
                                horizon=r["horizon"], outcome=r["outcome"], tods=[tod], n_tried=N, mechanism=r["mechanism"],
                                universe_mask=umask(u), group="ETF" if u == "etf" else "A", panels=PP)
            r2["params"] = r["params"]
            if "layers" in r:
                r2["layers"] = r["layers"]
            done[r["pattern_id"]] = r2
        print(f"confirm tod {tod}: {len(done)}", flush=True)
        del PP
    return done


if __name__ == "__main__":
    recs = screen_t3()
    done = confirm(recs)
    lib = HERE / "library.jsonl"
    if lib.exists():
        lib.unlink()
    small = []
    for r in recs:
        r = done.get(r["pattern_id"], r)
        if r["pattern_id"] not in done:
            r["note"] = "T3 screen only (did not pass T3 at the deflated bar; not taken to T2 / X)"
        if r["windows"]["T3"].get("n", 0) < 30:
            small.append({"pattern_id": r["pattern_id"], "n_T3": r["windows"]["T3"].get("n", 0)})
            continue
        S.write_result(r, lib)
    json.dump({"n_configs": len(recs), "prereg_N": N, "bar": BAR, "n_lt30_summarised": len(small), "rows_lt30": small},
              open(HERE / "small_n.json", "w"), indent=0)
    json.dump({k: v for k, v in done.items()}, open(SCR / "confirmed.json", "w"), default=str)
    print("written", lib, len(recs) - len(small), "rows;", len(small), "n<30 summarised")
