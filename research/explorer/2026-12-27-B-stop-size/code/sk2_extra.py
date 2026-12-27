"""B17 skeptic 2, step 4: difference to the study's files, SPY-removed rows, smallest margin, gates that do not matter. POST HOC. Educational only - not financial advice."""
import io, contextlib, numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()): import sk2_stats as K
out = []
for r, f in (("old", "main"), ("new", "recent")):
    z = K.Z[r]; c = z["cell"]; code = np.where(c < 400, c // 20 * 100 + c % 20 // 2 * 10 + c % 2, np.where(c < 500, 10000 + c - 400, c - 500)); o = pd.read_csv(K.RES / f"{f}.csv"); mx = {}
    for x in "HT":
        for s, a in (("25", .25), ("50", .5), ("100", 1.)):
            q = o[(o.exit == x) & (o.stop == a)].set_index("c").reindex(code); n = z["n"].sum(1); mx["n"] = max(mx.get("n", 0), np.abs(q.n - n).max())
            for col, k in (("netR", "N"),) + ((("price_bp", "P"), ("effect_bp", "B"), ("dR", "D"), ("price_nospy", "Q")) if a > .25 else ()): mx[col] = max(mx.get(col, 0), np.abs(q[col] - z[f"{k}{x}{s}"].sum(1) / n).max())
    print(f, "largest difference to my rebuild", {k: round(float(v), 6) for k, v in mx.items()}); w = o[(o.stop > .25) & (o.c >= 100)]; print("  cells over the net R line", int((w.day_t > w.crit_R).sum()), "; max day_t", round(w.day_t.max(), 2), "line", round(w.crit_R.max(), 2), "; over the stop-effect line", int((w.effect_t > w.crit_B).sum()), "max", round(w.effect_t.max(), 2), "; one-sided nominal 1.645 net R:", int((w.day_t > 1.645).sum()), "; all other gates but the two lines:", int(((w.dR > 0) & (w.day_eq > 0) & (w.wo_best > 0) & (w.best_share < .5) & (w.up_days > 0) & (w.down_days > 0) & w.eligible).sum()), "; same without up/down-day gate:", w[(w.dR > 0) & (w.day_eq > 0) & (w.wo_best > 0) & (w.best_share < .5) & w.eligible].name.tolist())
    for g, k in zip(("events", "pool"), K.kind(z)):
        if not k.any(): continue
        for s in ("50", "100"):
            for w_, key in (("raw", "P"), ("SPY removed", "Q")):
                m, u = K.mi(z[f"{key}H{s}"][k], z["n"][k]); T = u.shape[1]; S = max((u.mean(0) @ K.boot(T, b).T).std() for b in (1, 5, 10, 20)); m = m.mean(); out.append(dict(period=r, group=g, stop=s, what=w_, bp=m, se=S, lo95=m - 1.96 * S, hi95=m + 1.96 * S, smallest_margin_tost5=abs(m) + 1.645 * S, smallest_margin_family=abs(m) + 2.6 * S))
o = pd.DataFrame(out); print(o.round(2).to_string()); o.to_csv(K.RES / "sk2_margin.csv", index=False, float_format="%.3f")
