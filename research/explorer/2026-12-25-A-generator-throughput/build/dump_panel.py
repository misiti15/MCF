"""A10 build 1: 2-year screen panel -> .npy (B3 Panel layout) + gross R for recent months + SPY-free regimes as of 10-07.
Uses mcf.research.generator.data.build_month unchanged; its outcome functions are only wrapped to keep the gross R too.
Run from any folder: MCF_ROOT=<trunk> A10_PANEL=<out> python dump_panel.py. Educational only - not financial advice."""
import gc, os, sys, time
from multiprocessing import get_context
from pathlib import Path
import numpy as np, pandas as pd
ROOT, OUT = os.environ["MCF_ROOT"], Path(os.environ["A10_PANEL"])
sys.path.insert(0, ROOT)
GROSS_FROM = "2026-09"        # gross R is stored from here on (test month + forward), NaN before
END_SCREEN = "2026-10-07"


def job(m):
    from mcf.research.generator import data as D
    from mcf.research.arena import data as AD
    from mcf.research import gates
    cap = {"sim": []}
    f_out, f_sim, f_bl = AD.outcomes, D.sim, D._blackout

    def outcomes(df):
        cap["df"] = df[["tod", "atr_d"] + [f"r_{o}" for o in AD.OUTS]]
        return f_out(df)

    def sim(h, l, c, tod, dend, ent, Rv, cm, side, up, dn, trr, tra):
        if m >= GROSS_FROM:
            cap["sim"].append(f_sim(h, l, c, tod, dend, ent, Rv, np.zeros_like(cm), side, up, dn, trr, tra))
        return f_sim(h, l, c, tod, dend, ent, Rv, cm, side, up, dn, trr, tra)

    def bl(s, d):
        cap["bl"] = f_bl(s, d)
        return cap["bl"]

    AD.outcomes, D.sim, D._blackout = outcomes, sim, bl
    try:
        x = D.build_month(m)
    finally:
        AD.outcomes, D.sim, D._blackout = f_out, f_sim, f_bl
    n = len(x["tod"])
    df = cap.pop("df")
    tod = df["tod"].to_numpy()
    uni = (tod >= 950) & (tod <= 1500) & ~cap["bl"]
    assert uni.sum() == n
    if m >= GROSS_FROM:
        R = 0.25 * df["atr_d"].to_numpy(float)
        k = 0
        for s in D.SIDES:
            for g in AD.GEOMS_:
                x[f"g_{s}_{g}"] = (df[f"r_{s}_{g}"].to_numpy(float) + 2 * gates.SLIP_PS / R)[uni].astype(np.float16)
            for g in D.SIMG:
                x[f"g_{s}_{g}"] = cap["sim"][k][uni].astype(np.float16)
                k += 1
    return m, x


def main():
    t0 = time.time()
    from mcf.research.generator import data as D
    from mcf.research.arena import data as AD
    ms = AD.months("all")
    assert not set(ms) & set(AD.LOCKED_MONTHS)
    print("months", ms, flush=True)
    parts = {}
    with get_context("spawn").Pool(3, maxtasksperchild=4) as pool:
        for m, x in pool.imap_unordered(job, ms):
            parts[m] = x
            print(m, len(x["tod"]), f"{time.time() - t0:.0f}s", flush=True)
    gcols = [f"g_{o}" for o in D.OUTS]
    gross = {k: {m: parts[m].pop(k) for m in ms if k in parts[m]} for k in gcols}
    P = D.Panel([parts[m] for m in ms], ms)
    del parts
    gc.collect()
    assert not any("2024-11-01" <= d <= "2025-02-28" for d in P.days), "locked block"
    OUT.mkdir(parents=True, exist_ok=True)
    for k, v in P.a.items():
        np.save(OUT / f"a_{k}.npy", v)
    first = np.flatnonzero(P.days[P.day] >= GROSS_FROM + "-01")[0]      # rows are ordered by month
    assert (P.days[P.day[:first]] < GROSS_FROM + "-01").all()
    for k in gcols:
        v = np.concatenate([gross[k][m] for m in ms if m in gross[k]])
        assert len(v) == P.n - first
        np.save(OUT / f"{k}.npy", v)
    np.save(OUT / "gross_first_row.npy", np.array([first]))
    np.save(OUT / "sd.npy", P.sd); np.save(OUT / "sym_codes.npy", P.sym_codes.astype(np.int16))
    np.save(OUT / "day.npy", P.day); np.save(OUT / "split.npy", P.split)
    # regimes with the cut points a run on data to 10-07 had
    from mcf.research.gates import session_regimes
    lib = AD._lib()
    d = lib.daily()
    d = d[d["date"].astype(str) <= END_SCREEN]
    reg = session_regimes(d, dates=sorted(set(d["date"])))["regime"]
    rm = {str(k): {"down": 0, "flat": 1, "up": 2}.get(v, -1) for k, v in reg.items()}
    half = {"2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"}
    bad = {"2026-12-02": "partial bars", "2026-12-15": "partial bars", "2026-12-03": "wrong prior day", "2026-12-16": "wrong prior day"}
    pd.DataFrame({"date": P.days, "regime_1007": [rm.get(x, -1) for x in P.days],
                  "forward": [int(x > END_SCREEN) for x in P.days],
                  "flag": ["half day" if x in half else bad.get(x, "") for x in P.days]}).to_csv(OUT / "days.csv", index=False)
    pd.DataFrame({"symbol": P.sym_names}).to_csv(OUT / "syms.csv", index=False)
    print("DUMP-OK rows", P.n, "days", P.n_days, sorted(P.days)[0], sorted(P.days)[-1], f"{time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
