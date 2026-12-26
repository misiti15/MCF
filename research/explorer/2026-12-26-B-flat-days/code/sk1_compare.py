"""B14 skeptic 1, step 2: my events against the study's (lib.events / attach are read here only as the STUDY'S OUTPUT). Writes results/sk1_compare.csv, sk1_mismatch.csv. Educational only - not financial advice."""
import json, numpy as np, pandas as pd, sk1_core as K, lib
rows, mis = [], []
for rg in ("old", "new"):
    a = np.load(K.X / f"arr_{rg}.npz", allow_pickle=True); s = np.load(lib.D / f"sig_{rg}.npz", allow_pickle=True); M = pd.read_pickle(lib.D / f"meta_{rg}.pkl"); assert (a["days"] == s["days"]).all(); w = s["tape"] >= 0
    print(rg, "SPY days", len(a["days"]), "label mismatches", (a["lab"] != s["tape"]).sum(), "of", a["lab"].size, "| max diff move/range", np.nanmax(abs(a["mv"] - s["spy_mv"])), np.nanmax(abs(a["sr"] - s["spy_rng"])))
    sym = list(a["sym"]); pos = {x: i for i, x in enumerate(M["sym"])}; ix = np.array([pos[x] for x in sym]); have = np.isfinite(a["beta"]).any(1); pick = np.random.default_rng(7).choice(np.flatnonzero(have), 40, replace=False); T0 = 60
    for lab, I in (("40 symbols (seed 7)", pick), ("all symbols", np.arange(len(sym)))):
        eb = a["base"][I]; es = s["elig"][ix[I]] & (lib.period(s["days"]) != "")[None, :, None] & (s["tape"] >= 0)[None]; rows.append(dict(rg=rg, scope=lab, item="eligible stock-slots", mine=eb.sum(), study=es.sum(), only_mine=(eb & ~es).sum(), only_study=(es & ~eb).sum())); el = eb & es
        for n in ("beta", "atr", "adv", "pc", "gap", "pf"):
            x, y = a[n][I], s[n][ix[I]]; k = el.any(2); dd = np.abs(x[k] / np.where(n == "gap", 1, y[k]) - (y[k] if n == "gap" else 1)) if n != "gap" else np.abs(x[k] - y[k]); rows.append(dict(rg=rg, scope=lab, item=n, mine=k.sum(), study=k.sum(), max_diff=np.nanmax(dd), n_over=(dd > 1e-3).sum(), nan_mine_or_study=(np.isfinite(x[k]) != np.isfinite(y[k])).sum()))
        for n, m in (("rng", "rng"), ("pos", "pos"), ("rvol", "rvol"), ("zA", "zA"), ("zP", "zP"), ("peer", "peer")):
            x, y = a[n][I][el], s[m][ix[I]][el]; dd = np.abs(x - y); rows.append(dict(rg=rg, scope=lab, item=n, mine=np.isfinite(x).sum(), study=np.isfinite(y).sum(), max_diff=np.nanmax(dd), n_over=(dd > 1e-3).sum(), nan_mine_or_study=(np.isfinite(x) != np.isfinite(y)).sum()))
    S = lib.events(rg); S = lib.attach(S, rg, opened=True).merge(S[["ev", "side", "symbol", "date", "slot"]], how="right", on=["ev", "side", "symbol", "date", "slot"], suffixes=("", "_")); S["k"] = S.slot.map({x: i for i, x in enumerate(lib.SLOT)})
    mine = pd.read_pickle(K.X / f"ev_{rg}.pkl"); e = mine[mine.livefilter == 1]; key = ["ev", "side", "symbol", "date", "k"]; j = e.merge(S[key + ["tape", "beta", "atr", "entry", "h60", "h55", "b60", "cost_h", "cost_u"]], on=key, how="outer", suffixes=("", "_s"), indicator=True); P40 = {sym[i] for i in pick}
    for lab, J in (("40 symbols (seed 7)", j[j.symbol.isin(P40)]), ("all symbols", j)):
        for v, d in J.groupby("ev"):
            b = d[d._merge == "both"]; r = dict(rg=rg, scope=lab, item=f"events {v}", mine=(d._merge != "right_only").sum(), study=(d._merge != "left_only").sum(), only_mine=(d._merge == "left_only").sum(), only_study=(d._merge == "right_only").sum())
            for n in ("tape", "entry", "h60", "h55", "b60", "cost_h"): x = (b[n] - b[n + "_s"]).abs(); r["maxdiff_" + n] = x.max(); r["n_nan_" + n] = (b[n].isna() != b[n + "_s"].isna()).sum() if n != "tape" else b.tape_s.isna().sum()
            rows.append(r)
    m = j[j._merge != "both"]; mis.append(m[key + ["_merge", "zA", "zP", "peer", "rvol", "rng", "pos"]].assign(rg=rg)); lf = mine[mine.livefilter == 0]; q = e.merge(lf, on=key, how="outer", indicator=True)._merge.value_counts(); print(rg, "print-in-last-15-min filter (not in PREREG): with / without", len(e), len(lf), q.to_dict())
    # peers
    mp, sp = pd.read_pickle(K.X / f"peers_{rg}.pkl"), pd.read_pickle(lib.D / f"peers_{rg}.pkl"); tot = same = 0
    for dt, (ok, pr, _) in sp.items():
        q = mp[dt[:7]]
        for x, row in zip(ok, pr): tot += 1; same += q.get(M["sym"][x]) == sorted(M["sym"][z] for z in row)
    print(rg, "peer lists identical", same, "of", tot, "| mine", sum(map(len, mp.values())))
o = pd.DataFrame(rows); o.round(6).to_csv(K.RES / "sk1_compare.csv", index=False); m = pd.concat(mis); m.head(1500).round(4).to_csv(K.RES / "sk1_mismatch.csv", index=False); pd.set_option("display.width", 300, "display.max_columns", 50, "display.max_rows", 200); print(o.round(5).to_string()); print(len(m), "event mismatches"); print(m.groupby(["rg", "ev", "_merge"], observed=True).size()); print(m.head(20).to_string())
