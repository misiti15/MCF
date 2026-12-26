"""B14 skeptic 1, step 5: look-ahead test. For random events and random non-event eligible slots every raw bar after the decision (same day after c, and all later days) is deleted for the stock, SPY and (event B) its peers; the STUDY'S stored signal values must come out the same. Also shows the split-factor days. Educational only - not financial advice."""
import sys, warnings; from multiprocessing import Pool
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, sk1_core as K, lib
FAC = K.factors(); NM = {"rng": "rng", "pos": "pos", "rvol": "rvol", "zA": "zA", "zP": "zP"}
def one(a):
    rg, s, day, c, ev, side, want, peers = a; k = int(np.flatnonzero(K.CS == c)[0]); cut = (day, c); SP = K.spy_state(rg, cut); t = len(SP["days"]) - 1; assert SP["days"][t] == day; r = K.symbol(s, rg, SP, FAC[s], cut); g = {n: r[n][t, k] for n in NM} | {n: r[n][t] for n in ("beta", "atr", "adv", "gap", "pf")} | dict(tape=SP["lab"][t, k], elig=float(r["el"][t] and r["live"][t, k])); assert np.isnan(r["r60"][t, k]) and np.isnan(r["entry"][t, k])
    if peers:
        R = [K.symbol(p, rg, SP, FAC[p], cut) for p in peers]; w = np.array([x["rp"][t - 60:t + 1, k] for x in R]); n = np.isfinite(w).sum(0); comp = np.where(n >= 7, np.nansum(w, 0) / np.maximum(n, 1), np.nan); b = np.nanmean([x["beta"][t] for x in R]); M = SP["P"]; m = ((M.last(c) / (M.last(c - 60) if c > 630 else M.o930) - 1)[SP["use"]])[t - 60:]; e = comp - b * m; h = e[:60][np.isfinite(e[:60])]; g["peer"] = e[60] / np.sqrt((h ** 2).mean())
    return dict(rg=rg, ev=ev, symbol=s, date=day, c=c, **{"d_" + n: abs(g[n] - want[n]) / (abs(want[n]) if n in ("adv", "atr") else 1) for n in g})
if __name__ == "__main__":
    J = []
    for rg in ("new", "old"):
        s = lib.sig(rg); PE = pd.read_pickle(lib.D / f"peers_{rg}.pkl"); e = lib.events(rg); q = pd.concat([d.sample(25, random_state=7) for _, d in e.groupby("ev")]); g = np.random.default_rng(7); I, T, C = np.nonzero(s["elig"][:, 60:] & (s["tape"][60:] >= 0)[None]); z = g.choice(len(I), 25, replace=False); q = pd.concat([q[["ev", "side", "i", "t", "k"]], pd.DataFrame(dict(ev="none", side=1, i=I[z], t=T[z] + 60, k=C[z]))])
        for r in q.itertuples():
            want = {n: float(s[n][r.i, r.t, r.k]) for n in NM} | {n: float(s[n][r.i, r.t]) for n in ("beta", "atr", "adv", "gap", "pf")} | dict(tape=float(s["tape"][r.t, r.k]), elig=float(s["elig"][r.i, r.t, r.k])); day = str(s["days"][r.t]); pr = None
            if r.ev == "B": ok, P, _ = PE[max(x for x in PE if x <= day)]; pr = [s["sym"][j] for j in P[list(ok).index(r.i)]]; want["peer"] = float(s["peer"][r.i, r.t, r.k])
            J.append((rg, s["sym"][r.i], day, int(K.CS[r.k]), r.ev, r.side, want, pr))
        del s
    with Pool(2) as p: o = pd.DataFrame(p.map(one, J, chunksize=4))
    c = [x for x in o if x.startswith("d_")]; w = o.groupby(["rg", "ev"])[c].max(); w.insert(0, "n", o.groupby(["rg", "ev"]).size()); w.round(6).to_csv(K.RES / "sk1_lookahead.csv"); print(w.T.round(6).to_string())
    for rg in ("old", "new"):                                                       # split factor: events whose factor changes between the prior session and the event day (cost uses the prior day's)
        e = lib.events(rg); f = pd.read_parquet(K.D / "factor.parquet").rename(columns={"f": "f_today"}); m = e.merge(f, on=["symbol", "date"], how="left"); x = m[(m.f_today / m.pf - 1).abs() > .02]; print(rg, "events", len(m), "factor missing", m.pf.isna().sum(), "events on a split day", len(x), "symbol-days", x[["symbol", "date"]].drop_duplicates().shape[0], x.f_today.div(x.pf).describe().round(3).to_dict())
