"""B17 skeptic 1: match rates, biggest mismatches, re-detection, stop-fill variants, hand trace, and the headline rows recomputed from every recorded trade.
python sk1_match.py match|variants|trace|full . Educational only - not financial advice."""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd
import sk1_rebuild as K
RES = Path(__file__).resolve().parents[1] / "results"; D, T = K.D, K.TMP; SRC = {0: "events", 1: "pool", 2: "random"}; pd.set_option("display.width", 250, "display.max_columns", 60, "display.max_rows", 200)
def get(n, cols=None): return pd.concat([pd.read_parquet(f, columns=cols) for f in sorted(T.glob(f"{n}_[0-7].parquet"))], ignore_index=True)
def save(n, r): r = pd.DataFrame(r); r.to_csv(RES / f"sk1_{n}.csv", index=False, float_format="%.5f"); print(r.round(4).to_string())
def dt(v, day): g = pd.DataFrame(dict(v=v - v.mean(), d=day)).groupby("d").v.sum(); return v.mean() / (np.sqrt((g ** 2).sum()) / len(v))
def match():
    R, X, E = [], [], []
    for rg in ("old", "new"):
        a = get(rg); m = pd.concat([pd.read_csv(f) for f in sorted(T.glob(f"meta_{rg}_*.csv"))]); print(rg, "symbols", len(m), "with trades", (m.n > 0).sum(), "control share of eligible days", m.ctrl.sum() / m.eligible_days.sum(), "symbols with a split", (m.splits > 0).sum()); a["net_err"] = 0.
        for s, n in SRC.items():
            y = a[a.src == s]
            if not len(y): continue
            ok = ~y.nof
            for x in "HT":
                for st in ("25", "50", "100"):
                    u = K.STOPS[st]; g, gm = y[f"g{x}{st}"], y[f"g{x}{st}_m"]; d = (g - gm).abs(); c = K.cost(y[f"k{x}{st}"], y.k, y.cent, y.gap3); cm = K.cost(y[f"k{x}{st}_m"], y.k, y.cent_m, y.gap3_m); net, nm = (g - c) / (u * y.atrbp), (gm - cm) / (u * y.atr_m)
                    R.append(dict(range=rg, src=n, exit=x, stop=st, trades=len(y), symbols=y.i.nunique(), days=y.t.nunique(), eligible_mine=y.elig.mean(), within_001bp=((d < .01) | ~ok).mean(), max_abs_bp=d.max(), same_exit_kind=(y[f"k{x}{st}"] == y[f"k{x}{st}_m"]).mean(), same_exit_bar=((y[f"j{x}{st}"] == y[f"j{x}{st}_m"]) | ~ok).mean(), hedged_max_abs_bp=(y[f"h{x}{st}"] - y[f"h{x}{st}_m"]).abs().max(), price_mine=np.nan if st == "25" else (gm - y[f"g{x}25_m"]).mean(), price_rec=np.nan if st == "25" else (g - y[f"g{x}25"]).mean(), netR_mine=nm.mean(), netR_rec=net.mean(), max_net_R_err=(net - nm).abs().max()))
            y = y[ok]; X.append(dict(range=rg, src=n, no_entry_print=(~ok).sum(), no_entry_both=int((a[a.src == s].nof == a[a.src == s].late_entry).all()), cent_max_rel=(y.cent / y.cent_m - 1).abs().max(), atr_max_rel=(y.atrbp / y.atr_m - 1).abs().max(), gap3_diff=int((y.gap3 != y.gap3_m).sum()), split_day_trades=int(y.splitday.sum()), split_day_max_bp=(y.gH25 - y.gH25_m)[y.splitday].abs().max(), within21_of_split=int(y.split21.sum()), missing_bars_after_entry=(y.gapbars > 0).mean()))
        # re-detection
        ev = get(f"ev_{rg}"); rec = a[(a.src == 0) & (a["style"] == 1)]
        for e in (1, 3, 5, 10):
            for s in (1, -1): p = ev[(ev.ev == e) & (ev.side == s)].set_index(["i", "t"]).k; q = rec[rec.fam == e * 10 + (s > 0)].set_index(["i", "t"]).k; j = pd.concat([p, q], axis=1, keys=["m", "r"]); E.append(dict(range=rg, what=f"event {e} {'up' if s > 0 else 'down'}", mine=len(p), recorded=len(q), same_day=int(j.notna().all(axis=1).sum()), same_bar=int((j.m == j.r).sum()), share_same=(j.m == j.r).mean()))
        if rg == "old":
            po = get("pool_old"); rec = a[a.src == 1]
            for r in K.RULES: p = po[po.rule == r].set_index(["i", "t"]).k; q = rec[rec.fam == r].set_index(["i", "t"]).k; j = pd.concat([p, q], axis=1, keys=["m", "r"]); E.append(dict(range=rg, what=f"pool rule {r + 1:03d}", mine=len(p), recorded=len(q), same_day=int(j.notna().all(axis=1).sum()), same_bar=int((j.m == j.r).sum()), share_same=(j.m == j.r).mean())); w = j[j.m != j.r]; print(r, w.head(3).to_string() if len(w) else "all same")
        big = a.assign(d=sum((a[f"g{x}{s}"] - a[f"g{x}{s}_m"]).abs().fillna(0) for x in "HT" for s in ("25", "50", "100"))).nlargest(5, "d"); print("biggest", big[["src", "fam", "i", "t", "k", "side", "gH25", "gH25_m", "gH50", "gH50_m", "d", "splitday", "gapbars"]].to_string())
    save("match", R); save("match_inputs", X); save("redetect", E)
def variants():
    """price part under other fill assumptions, SAME sampled trades. Row average per trade"""
    R = []
    for rg in ("old", "new"):
        a = get(rg); a = a[~a.nof & a.gH100_m.notna()]
        for s, n in SRC.items():
            y = a[a.src == s]
            if not len(y): continue
            for md in ("base", "thru", "close", "worst"):
                f = lambda st: y[f"gH{st}_m"] if md == "base" else y[f"{md}{st}"]
                for st in ("50", "100"): v = f(st) - f("25"); k = v.notna(); R.append(dict(range=rg, src=n, fill=md, stop=st, trades=int(k.sum()), days=y.t[k].nunique(), avg_at_25=f("25").mean(), price_part_bp=v.mean(), day_t=dt(v[k], y.t[k])))
    save("fill_variants", R)
def trace():
    g = np.random.default_rng(7); a = get("old"); L, ix = K.sample("old"); nm = {i: s for s, i in ix.items()}; cal, use, S, mk, fac = K.ctx("old"); days = np.array(cal)[use]; b = a[~a.nof & (a.kH25 == 2)]; pick = [b[(b.src == 0) & (b.kH50 == 0)].sample(1, random_state=1), b[(b.src == 0) & (b["style"] == -1) & (b.kH100 == 2)].sample(1, random_state=2), b[(b.src == 1) & (b.kH50 == 2)].sample(1, random_state=3), b[(b.src == 2) & b.splitday].sample(1, random_state=4), a[~a.nof & (a.src == 1) & (a.kT50 == 1) & (a.gapbars > 0)].sample(1, random_state=5)]; R = []
    for r in pd.concat(pick).itertuples():
        s = nm[r.i]; d = K.raw(s, "old"); day = days[r.t]; z = K.facts(d, cal, fac[fac.symbol == s].set_index("date").f).loc[day]; x = d[d.date == day].set_index("m"); m0 = 570 + 5 * (r.k + 1); e = float(x.open[m0]); print(f"\n{s} {day} src {SRC[r.src]} fam {r.fam} side {r.side} signal bar starts {(m0-5)//60}:{(m0-5)%60:02d} entry {m0//60}:{m0%60:02d} open {e:.4f} ATR {z.atr:.4f} factor {z.f:.4f} raw {e*z.f:.3f}")
        for st in (.25, .5, 1.):
            lv = e - r.side * st * z.atr; y = x[(x.index >= m0) & (x.index < 955)]; h = y[(y.low <= lv) if r.side > 0 else (y.high >= lv)]; n_ = {.25: "25", .5: "50", 1.: "100"}[st]
            if len(h): q = h.iloc[0]; o = float(q.open); fill = o if h.index[0] > m0 and r.side * (o - lv) < 0 else lv; w = h.index[0]; kind = 2
            else: w = 955; fill = float(x.open[955]) if 955 in x.index else np.nan; kind = 2 if r.side * (fill - lv) <= 0 else 0
            c = K.cost(np.array([kind]), np.array([r.k]), np.array([1e4 * .01 / (e * z.f)]), np.array([z.jump >= .2]))[0]; gr = r.side * (fill / e - 1) * 1e4; u = st * z.atr / e * 1e4; rec = getattr(r, f"gH{n_}"); R.append(dict(symbol=s, date=day, src=SRC[r.src], fam=r.fam, side=r.side, entry_time=f"{m0//60}:{m0%60:02d}", entry=e, atr=z.atr, raw_factor=z.f, stop=st, level=lv, exit_time=f"{w//60}:{w%60:02d}", exit=fill, exit_kind={0: "15:55", 2: "stop"}[kind], hand_bp=gr, recorded_bp=rec, cost_bp=c, net_R=(gr - c) / u, exit_bar_ohlc="/".join(f"{float(v):.3f}" for v in x.loc[w, ["open", "high", "low", "close"]]) if w in x.index else ""))
    save("hand", R)
def full():
    """my own scorer on ALL recorded trades: per-cell averages, equal weight per cell; pool cells = mechanism class x side"""
    p = pd.read_csv(K.REPO / "research/gen_pool_1222/pool.csv"); grp = np.unique((p.mechanism_class + " " + p.side).to_numpy(str), return_inverse=True)[1]; import pyarrow.parquet as pq; O = []
    for rg in ("old", "new"):
        cal, use, *_ = K.ctx(rg); days = np.array(cal)[use]; lo, hi = K.SPAN[rg]; Z = {}; f = pq.ParquetFile(D / f"trades_{rg}.parquet")
        for q in range(0, f.num_row_groups, 60):
            e = f.read_row_groups(range(q, min(q + 60, f.num_row_groups)), columns=["src", "fam", "t", "k", "side", "style", "cent", "atrbp", "gap3"] + [f"{a}{s}" for a in ("gH", "kH", "gT") for s in ("25", "50", "100")]).to_pandas(); e = e[(days[e.t] >= lo) & (days[e.t] <= hi)]; e = e[e.filter(like="g").notna().all(axis=1)]; e["cell"] = np.where(e.src == 0, e.fam * 10 + (e["style"] > 0), np.where(e.src == 1, 10000 + grp[np.where(e.src == 1, e.fam, 0)], np.where(e.side > 0, 1, 0)))
            v = pd.DataFrame(dict(cell=e.cell, n=1.)); net = {}
            for s in ("25", "50", "100"): c = K.cost(e[f"kH{s}"], e.k, e.cent.astype(float), e.gap3); net[s] = e[f"gH{s}"] - c; v[f"R{s}"] = net[s] / (K.STOPS[s] * e.atrbp)
            for s in ("50", "100"): v[f"P{s}"] = e[f"gH{s}"].astype(float) - e.gH25; v[f"B{s}"] = net[s] - net["25"]; v[f"PT{s}"] = e[f"gT{s}"].astype(float) - e.gT25
            Z[q] = v.groupby("cell").sum()
        z = pd.concat(Z.values()).groupby(level=0).sum(); m = z.div(z.n, axis=0); ref = pd.read_csv(RES / ("main.csv" if rg == "old" else "recent.csv")); ref = ref[ref.exit == "H"].pivot(index="c", columns="stop", values=["n", "netR", "price_bp", "effect_bp"]); an = pd.read_csv(RES / ("main_answer.csv" if rg == "old" else "recent_answer.csv"))
        print(rg, "cells", len(z), len(ref), "n max diff", (z.n - ref[("n", .5)]).abs().max(), "price", max((m[f"P{s}"] - ref[("price_bp", b)]).abs().max() for s, b in (("50", .5), ("100", 1.))), "effect", max((m[f"B{s}"] - ref[("effect_bp", b)]).abs().max() for s, b in (("50", .5), ("100", 1.))), "netR", max((m[f"R{s}"] - ref[("netR", b)]).abs().max() for s, b in (("25", .25), ("50", .5), ("100", 1.))))
        for nm, k in (("events", (z.index >= 100) & (z.index < 10000)), ("pool", z.index >= 10000)):
            if not k.any(): continue
            for x, w in (("H", "P"), ("T", "PT")):
                for s, b in (("50", .5), ("100", 1.)): r = an[(an.what == nm) & (an.exit == x) & (an.stop == b)].iloc[0]; O.append(dict(range=rg, what=nm, exit=x, stop=b, cells=int(k.sum()), trades=int(z.n[k].sum()), price_mine=m[f"{w}{s}"][k].mean(), price_recorded=r.price_bp, netR_mine=m[f"R{s}"][k].mean() if x == "H" else np.nan, netR_recorded=r.netR, netR_25_mine=m.R25[k].mean() if x == "H" else np.nan, trade_weighted_price=z[f"{w}{s}"][k].sum() / z.n[k].sum(), cells_net_positive=int((m[f"R{s}"][k] > 0).sum()) if x == "H" else -1))
        r = m.loc[[0, 1]]; print("random P50 pooled", z.P50[[0, 1]].sum() / z.n[[0, 1]].sum(), an[an.what == "random minutes"].price_bp.tolist())
    save("full_recount", O)
if __name__ == "__main__": globals()[sys.argv[1]]()
