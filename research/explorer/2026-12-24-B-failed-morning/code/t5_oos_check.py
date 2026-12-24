"""Independent recheck from raw panel opens: SPY return and mean common-stock return on every event day vs the t5_oos numbers; clipping, missing-exit and look-ahead-drop counts.
Educational only - not financial advice"""
import lib, numpy as np, pandas as pd
E = pd.read_csv(lib.RES + "/events.csv"); X = pd.read_csv(lib.RES + "/t5_oos_days.csv", index_col=0); T = pd.concat([pd.read_parquet(f"{lib.DATA}/ev_{p}.parquet") for p in ("FIT", "TEST")]); out = []
for r in E.itertuples():
    z = lib.day(r.day); i = list(z["sym"]).index("SPY"); o, c = z["o"], z["c"]; e = r.k + 2; g = T[(T.day == r.day) & (T.grp == "common")]
    m = (c[i] - o[i, 4]) / z["atr"][i]; seg = m[4:min(17, r.k - 1) + 1]; x = seg[np.argmax(abs(seg))]; s = -np.sign(x)
    ok = abs(x) >= .2 and m[r.k] * -s <= -.05 < m[r.k - 1] * -s and s == X.s[r.day]
    ix = pd.Index(z["sym"]).get_indexer(g.sym); raw = (o[ix, 77] / o[ix, e] - 1) * 1e4; f = np.isfinite(raw)
    out.append(dict(day=r.day, event_ok=ok, spy_diff=s * (o[i, 77] / o[i, e] - 1) * 1e4 - (X.SPY[r.day] + 2.3 + lib.fees_bp(r.day, o[i, e]) + 1.2 * (s < 0)),
        max_diff=np.nanmax(abs(raw[f] - g.rc.to_numpy()[f]) * (abs(raw[f]) < 2000)), clipped=(abs(raw[f]) > 2000).sum(), no_exit_print=(~f).sum(), no_entry_print=np.isnan(o[:, e]).sum(), etb=g.etb.mean(), n=len(g)))
Q = pd.DataFrame(out).set_index("day"); print("events", len(Q), "ok", Q.event_ok.sum()); print(Q.drop(columns="event_ok").astype(float).describe().loc[["mean", "min", "max"]].round(3).to_string())
