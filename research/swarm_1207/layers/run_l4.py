"""SWARM_1207 lane 'layers' L4: lane-F MCF signals x market context (10:00 SPY range, 10:00 dispersion).
Pre-registered in PREREG.md (38 of the N = 313 configs). Educational only - not financial advice. Research only."""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "harness"))
sys.path.insert(0, str(HERE.parent / "F_signal" / "code"))
import swarmlib as S  # noqa: E402
import score as F  # noqa: E402

N_TRIED = 313
LANE = "layers"
OUT = HERE / "library.jsonl"
ETFS = set("SPY QQQ IWM DIA SMH SOXX SOXL TQQQ SQQQ SPXL XLK XLF XLE XLV XLI XLY XLP XLU XLB XLRE XLC TLT IEF USO GLD "
           "SLV UUP HYG KRE XBI XRT ITB VXX UVXY XOP GDX ARKK EEM FXI".split())


def ctx(w):
    P = S.load_snap(w, tods=[1000], cols=["symbol", "date", "tod", "px", "atr", "adv20", "r_open_atr", "spy_rng_atr"])
    P["symbol"] = P.symbol.astype(str)
    st = P[~P.symbol.isin(ETFS) & S.default_universe(P)]
    d = st.groupby("date").r_open_atr.std().rename("disp")
    s = P.groupby("date").spy_rng_atr.first().rename("spyrng10")
    return pd.concat([d, s], axis=1)


def cellz(T, m, o):
    res = F.cell(T, m, o, full=True)
    ev = T[m]; ev = ev[ev[o].notna()]
    if len(ev) >= 5:
        z, _ = S.day_z(ev[f"res_{o}"].to_numpy(), ev.date.to_numpy())
        res["z_daydemeaned"] = res.get("z_dm")
        res["z_dm"] = round(z, 2)
        res["z_kind"] = "z_res = day-clustered t of the setup-matched residual (market condition: day-demeaning degenerate)"
    return res


def classify(wins):
    w3 = {k: v for k, v in wins.items() if k in ("T3", "T2", "X")}
    sg = -1 if (w3.get("T3", {}).get("z_dm") or 0) < 0 else 1
    if sg < 0:
        def fl(w):
            w = dict(w)
            for k in ("hit", "base"):
                if w.get(k) is not None:
                    w[k] = 1 - w[k]
            for k in ("lift", "lift_dm", "z_dm"):
                if w.get(k) is not None:
                    w[k] = -w[k]
            return w
        w3 = {k: fl(v) for k, v in w3.items()}
    c = S.classify(w3, N_TRIED)
    c["direction"] = "higher" if sg > 0 else "lower"
    c["headline_hit_X"] = wins.get("X", {}).get("hit")
    c["high_confidence"] = bool(sg > 0 and c["high_confidence"])
    c["live_check"] = F.live_check(wins.get("LIVE", {}), sg)
    return c


def main():
    t0 = time.time()
    D = F.load()
    print("loaded", {w: len(T) for w, T in D.items()}, round(time.time() - t0), flush=True)
    C = {w: ctx(w) for w in ("T3", "T2", "X")}
    C["LIVE"] = C["X"]
    for w in D:
        T = D[w].join(C[w], on="date")
        D[w] = T[(T.k >= 30) & T.disp.notna() & T.spyrng10.notna()].reset_index(drop=True)
    print({w: len(T) for w, T in D.items()}, flush=True)
    T3 = D["T3"]
    q = lambda f, p: float(T3[f].quantile(p))  # noqa: E731
    cells = {"rng_D10": ("today's range so far in its T3 top decile", lambda T, v=q("rng_atr", .9): T.rng_atr >= v),
             "rvol_D10": ("volume so far in its T3 top decile", lambda T, v=q("rvol", .9): T.rvol >= v),
             "mom30a_D1": ("last-30-min move against the trade in its T3 bottom decile", lambda T, v=q("mom30_a", .1): T.mom30_a < v),
             "rng_D1": ("today's range so far in its T3 bottom decile", lambda T, v=q("rng_atr", .1): T.rng_atr < v),
             "rvol_D1": ("volume so far in its T3 bottom decile", lambda T, v=q("rvol", .1): T.rvol < v)}
    mkt = {"SPYRNG_HI": ("busy SPY first 30 min (range >= 0.386 ATR)", lambda T: T.spyrng10 >= 0.386),
           "SPYRNG_LO": ("quiet SPY first 30 min (range <= 0.268 ATR)", lambda T: T.spyrng10 <= 0.268),
           "DISPHI": ("high 10:00 dispersion (>= 0.395)", lambda T: T.disp >= 0.395),
           "DISPLO": ("low 10:00 dispersion (<= 0.252)", lambda T: T.disp <= 0.252)}
    combos = [(m,) for m in mkt] + [(c, m) for c in ("rng_D10", "rvol_D10", "mom30a_D1") for m in ("SPYRNG_HI", "DISPHI")] + \
             [(c, m) for c in ("rng_D1", "rvol_D1") for m in ("SPYRNG_LO", "DISPLO")]
    allc = {**cells, **mkt}
    mech = ("Market-level volatility (busy SPY morning, high dispersion) and stock-level volatility at the signal both mean "
            "more travel left in the day; stacked, a signal should reach 1R (either way) more often. Size, not direction.")
    recs = []
    for o in ("hit1R", "win"):
        single = {}
        for combo in combos:
            wins = {}
            for w, T in D.items():
                m = np.logical_and.reduce([allc[k][1](T).to_numpy() for k in combo])
                wins[w] = cellz(T, m, o)
                if len(combo) == 2:
                    mc = allc[combo[0]][1](T).to_numpy()
                    wins[w]["component_cell_hit"] = cellz(T, mc, o).get("hit")
            r = {"lane": LANE, "pattern_id": f"L4|{'+'.join(combo)}|{o}", "family": "L4_signal_x_market",
                 "desc": "MCF signal (>= 10:00) with " + " AND ".join(allc[k][0] for k in combo), "side": 1, "horizon": "rod",
                 "outcome": o, "tods": [], "n_tried_lane": N_TRIED, "mechanism": mech, "windows": wins, "layers": list(combo),
                 "ts": pd.Timestamp.utcnow().strftime("%Y-%m-%dT%H:%MZ"), "disclaimer": "Educational only - not financial advice.",
                 "unit": "event = one MCF setup signal (lane-F bench replay T3/T2/X; LIVE paper trades); base = setup-matched rate"}
            if len(combo) == 2:
                r["stack_adds_over_cell"] = {w: (round(v["hit"] - v["component_cell_hit"], 4) if v.get("hit") is not None and v.get("component_cell_hit") is not None else None) for w, v in wins.items()}
            r.update(classify(wins)); recs.append(r)
        cnt = {w: sum(allc[k][1](T).to_numpy().astype(int) for k in ("rng_D10", "rvol_D10", "mom30a_D1", "SPYRNG_HI", "DISPHI")) for w, T in D.items()}
        for lab, lo, hi in (("0", 0, 0), ("1", 1, 1), ("2", 2, 2), ("3", 3, 3), ("4+", 4, 9)):
            wins = {w: cellz(T, (cnt[w] >= lo) & (cnt[w] <= hi), o) for w, T in D.items()}
            r = {"lane": LANE, "pattern_id": f"L4|count={lab}|{o}", "family": "L4_signal_count",
                 "desc": f"MCF signal with {lab} of [rng_D10, rvol_D10, mom30a_D1, SPYRNG_HI, DISPHI] aligned", "side": 1,
                 "horizon": "rod", "outcome": o, "tods": [], "n_tried_lane": N_TRIED, "mechanism": mech, "windows": wins,
                 "count_bucket": lab, "ts": pd.Timestamp.utcnow().strftime("%Y-%m-%dT%H:%MZ"),
                 "disclaimer": "Educational only - not financial advice."}
            r.update(classify(wins)); recs.append(r)
        print(o, len(recs), round(time.time() - t0), flush=True)
    for r in recs:
        S.write_result(r, OUT)
    print("done", len(recs))


if __name__ == "__main__":
    main()
