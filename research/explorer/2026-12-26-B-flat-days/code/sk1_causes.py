"""B14 skeptic 1, step 6: causes of the event-B differences (zero-filled against pairwise correlation), trade-by-trade Part 3 match, SPY bar completeness, events with no 60-minute exit. Educational only - not financial advice."""
import numpy as np, pandas as pd, sk1_core as K, lib
S, _ = K.classes()
for rg in ("old", "new"):
    SP = K.spy_state(rg); P = SP["P"]; u = SP["use"]; n = np.isfinite(P.c).sum(1); print(rg, "usable SPY days with a missing bar:", [(d, int(x)) for d, x in zip(np.array(SP["cal"])[u], n[u]) if x < 78], "| first", SP["days"][0], "60th", SP["days"][59], "first labelled", SP["days"][60])
    s = lib.sig(rg); z_ = np.load(K.X / f"arr_{rg}.npz", allow_pickle=True); a = {q: z_[q] for q in ("days", "sym", "peer", "base", "beta")}; mine, st = pd.read_pickle(K.X / f"peers_{rg}.pkl"), pd.read_pickle(lib.D / f"peers_{rg}.pkl"); ix = np.array([s["sym"].index(x) for x in a["sym"]]); mon = pd.Series(a["days"]).str[:7].to_numpy(); inv = {x: i for i, x in enumerate(a["sym"])}; same = np.zeros(a["peer"].shape, bool); un = 0
    for dt, (ok, pr, _) in st.items():
        t = mon == dt[:7]
        for x, row in zip(ok, pr):
            y = s["sym"][x]
            if mine[dt[:7]].get(y) == sorted(s["sym"][z] for z in row): same[np.ix_([inv[y]], np.flatnonzero(t))] = True
    d = np.abs(a["peer"] - s["peer"][ix]); d = np.where(a["base"], d, np.nan); print(rg, "peer z: max diff where the 10 peers are the same", np.nanmax(np.where(same, d, np.nan)), "| slots with a diff > 0.001 and the same peers", int(np.nansum(np.where(same, d > 1e-3, 0))), "| different peers", int((~same & (d > 1e-3)).sum()))
    # one-month check with zero-filled correlation (the study's choice): do the lists become identical?
    M = SP["P"]; F = K.factors(); allm = sorted(st); tot = eq = pts = 0
    for dt in (allm[len(allm) // 3], allm[-2]):
        t0 = int(np.flatnonzero(a["days"] == dt)[0]); ok, pr, _ = st[dt]; m30 = np.column_stack([M.o930] + [M.last(x) for x in range(600, 961, 30)]); m30 = (m30[:, 1:] / m30[:, :-1] - 1)[u][t0 - 60:t0]; R = []
        for i in ok:
            y = s["sym"][i]; p = K.Px(K.raw(y, rg), SP["cal"]); q = np.column_stack([p.o930] + [p.last(x) for x in range(600, 961, 30)]); q = q[:, 1:] / q[:, :-1] - 1; q[~(np.abs(p.o930 / p.pc - 1) <= .4)] = np.nan; R.append(q[u][t0 - 60:t0] - a["beta"][inv[y], t0] * m30)
        R = np.array(R).reshape(len(ok), -1); gap = np.isnan(R).any(1); C = np.corrcoef(np.nan_to_num(R)); np.fill_diagonal(C, -9); top = np.argsort(-C, 1)[:, :10]; e = np.array([set(ok[t]) == set(p) for t, p in zip(top, pr)]); m = np.array([mine[dt[:7]][s["sym"][x]] == sorted(s["sym"][z] for z in p) for x, p in zip(ok, pr)]); print(rg, dt, "stocks", len(ok), "lists identical with zero-fill", e.sum(), "| with pairwise", m.sum(), "| stocks with missing 30-minute returns", gap.sum())
    e = pd.read_pickle(K.X / f"ev_{rg}.pkl"); e = e[(e.livefilter == 1) & (e.tape == 0)]; b = e[e.entry.notna() & e.r60.isna()]; print(rg, "quiet events", len(e), "no entry bar", int(e.entry.isna().sum()), "entry but no exit bar", len(b), "their 15:55 hedged move", b.h55.mean().round(1), "bp, median", b.h55.median().round(1))
x = pd.read_pickle(K.D.parent / "t3_check_trades.pkl"); y = pd.concat([pd.read_pickle(K.X / f"t3_{r}.pkl") for r in ("old", "new")]); y = y[y.per != "FIT"]; y = y[y.r.notna()]; j = y.merge(x[["ev", "side", "symbol", "date", "k", "g", "c", "kind", "ca", "dif"]], on=["ev", "side", "symbol", "date", "k"], how="outer", suffixes=("", "_s"), indicator=True)
for v, d in j.groupby("ev"):
    b = d[d._merge == "both"]; print("T3", v, d._merge.value_counts().to_dict(), "max diff gross", (b.g - b.g_s).abs().max(), "cost", (b.c - b.c_s).abs().max(), "over 0.001:", ((b.g - b.g_s).abs() > 1e-3).sum(), "kind differs", (b.kind != b.kind_s).sum(), "avg-stock diff max", (b.dif - b.dif_s).abs().max())
# split days: cost with today's factor instead of the prior day's
f = pd.read_parquet(K.D / "factor.parquet").rename(columns={"f": "ft"})
for rg in ("old", "new"):
    e = pd.read_pickle(K.X / f"ev_{rg}.pkl"); e = e[(e.livefilter == 1) & (e.tape == 0) & e.h60.notna()].merge(f, on=["symbol", "date"], how="left"); c = np.where(e.gap.abs() >= .2, 3, 1) * 2 * (.01 / (e.entry * e.ft) * 1e4 + 1) + 1.4 + 2.2 * e.beta; print(rg, "quiet split-day events", ((e.ft / e.pf - 1).abs() > .02).sum(), "mean cost change if today's factor is used, bp", (c - e.cost_h).groupby(e.ev).mean().round(4).to_dict(), "max", float((c - e.cost_h).abs().max()))
