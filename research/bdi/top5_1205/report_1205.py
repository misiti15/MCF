"""top5_1205 report: parity vs round-5 lane 6, Part B grid table + PLAN.md section 4 pass rule, Part A 2-year (T3 + T2)
buckets for the 8 deep setups. LIVE-L R decides; LR8 and gross shown.
    python report_1205.py OUTDIR      (books_T3.pkl / books_T2.pkl from bench_1205.py)
Educational only - not financial advice."""
import json, math, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd

S = Path(sys.argv[1]); HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
from bench_1205 import KIND, PARTA, PARTB  # noqa: E402  (cwd = engine root)

BK = {w: pickle.load(open(S / f"books_{w}.pkl", "rb")) for w in ("T3", "T2")}
LANE6 = json.load(open(ROOT / "research/pyramid_1124/round5_1205/out/lane6_roster.json"))["setups"]
NCONF = 60
BAR = max(1.5, math.sqrt(2 * math.log(NCONF))); BAR_SETUP = max(1.5, math.sqrt(2 * math.log(12)))


def st(t, col="rl"):
    if t is None or not len(t):
        return dict(n=0, days=0, avg=np.nan, wo=np.nan, wo2=np.nan, share=np.nan, t=np.nan, lr8=np.nan, gross=np.nan, win=np.nan)
    day = t.groupby("date")[col].agg(["sum", "size", "mean"])
    tot = day["sum"].sum(); n = len(t)
    o = day.sort_values("sum", ascending=False)
    wo = (tot - o["sum"].iloc[0]) / max(n - o["size"].iloc[0], 1) if len(o) > 1 else np.nan
    wo2 = (tot - o["sum"].iloc[:2].sum()) / max(n - o["size"].iloc[:2].sum(), 1) if len(o) > 2 else np.nan
    m = day["mean"]
    tt = m.mean() / (m.std(ddof=1) / math.sqrt(len(m))) if len(m) > 2 and m.std(ddof=1) > 0 else np.nan
    return dict(n=n, days=len(day), avg=t[col].mean(), wo=wo, wo2=wo2, share=o["sum"].iloc[0] / tot if tot > 0 else np.nan,
                t=tt, lr8=t["r8"].mean() if "r8" in t else np.nan, gross=t["rg"].mean() if "rg" in t else np.nan,
                win=(t[col] > 0).mean())


def book(w, v):
    x = BK[w].get(v)
    return None if x is None else x["L"]


def parity():
    rows = []
    for p in PARTA:
        for w in ("T3", "T2"):
            a = st(book(w, f"{p}|P00")); ref = (LANE6.get(p) or {}).get(w) or {}
            rows.append(dict(setup=p, win=w, n=a["n"], ref_n=ref.get("n"), avg=round(a["avg"], 4), ref_avg=ref.get("avg"),
                             ok=(a["n"] == ref.get("n")) and abs(a["avg"] - (ref.get("avg") or 9)) <= 0.002))
    return pd.DataFrame(rows)


def rand_pct(pool, sub_n, sub_avg, k=200, seed=7):
    rng = np.random.default_rng(seed); r = pool.to_numpy(float)
    if sub_n >= len(r) or sub_n == 0:
        return np.nan
    sims = np.array([rng.choice(r, sub_n, replace=False).mean() for _ in range(k)])
    return float((sims < sub_avg).mean() * 100)


def partb():
    rows = []
    for p in PARTB:
        P = {w: st(book(w, f"{p}|P00")) for w in ("T3", "T2")}
        pool = pd.concat([book(w, f"{p}|P00") for w in ("T3", "T2")])
        top = pool.rl >= pool.rl.quantile(0.9)
        topkeys = set(zip(pool.symbol[top], pool.date[top], pool.tod[top]))
        for k in ["P00"] + [f"K{i:02d}" for i in range(1, 13)]:
            v = f"{p}|{k}"
            X = {w: st(book(w, v)) for w in ("T3", "T2")}
            both = pd.concat([b for b in (book("T3", v), book("T2", v)) if b is not None])
            pooled = st(both)
            kept = len(both) / len(pool)
            kk = set(zip(both.symbol, both.date, both.tod))
            top_kept = len(topkeys & kk) / max(len(topkeys), 1)
            filt = k in {f"K{i:02d}" for i in range(5, 13)}
            rp = rand_pct(pool.rl, len(both), both.rl.mean()) if filt and kept < 1 else np.nan
            c = dict(setup=p, cfg=k)
            for w in ("T3", "T2"):
                for f in ("n", "avg", "wo", "wo2", "share", "t", "lr8", "gross", "win"):
                    c[f"{w}_{f}"] = X[w][f]
            c.update(pooled_avg=pooled["avg"], pooled_t=pooled["t"], kept=kept, top_kept=top_kept, rand_pct=rp,
                     d_T3=X["T3"]["avg"] - P["T3"]["avg"], d_T2=X["T2"]["avg"] - P["T2"]["avg"])
            c["beats_both"] = k != "P00" and c["d_T3"] > 0 and c["d_T2"] > 0
            ok = (k != "P00" and all(X[w]["n"] >= 30 and X[w]["avg"] > 0 and X[w]["wo"] > 0 and (X[w]["share"] < 0.5)
                                     for w in ("T3", "T2"))
                  and pooled["t"] >= BAR and c["beats_both"]
                  and (not filt or (kept >= 0.70 and top_kept >= 0.90 and (rp or 0) >= 95)))
            c["pass"] = bool(ok)
            rows.append(c)
    return pd.DataFrame(rows)


def b2y():
    """Part A 2-year buckets (descriptive)."""
    out = []
    for p in PARTA:
        t = pd.concat([book(w, f"{p}|P00").assign(win=w) for w in ("T3", "T2")], ignore_index=True)
        t["spyb"] = np.where(t.spy_fo > 0.10, "above", np.where(t.spy_fo < -0.10, "below", "flat"))
        t["todb"] = pd.cut(t.tod, [0, 1030, 1130, 1300, 1400, 1700], right=False,
                           labels=["0950-1030", "1030-1130", "1130-1300", "1300-1400", "1400-1600"]).astype(str)
        t["gapb"] = pd.cut(t.gap, [-1e9, -3, -1, 1, 3, 1e9], labels=["<-3", "-3..-1", "-1..+1", "+1..+3", ">+3"]).astype(str)
        t["advb"] = pd.cut(t.adv20, [0, 1e8, 3e8, 1e9, 1e15], right=False, labels=["<100M", "100-300M", "300M-1B", ">=1B"]).astype(str)
        t["pxb"] = pd.cut(t.entry, [0, 20, 50, 150, 1e9], right=False, labels=["<20", "20-50", "50-150", ">=150"]).astype(str)
        t["atrb"] = pd.cut(t.atr_d_pct, [0, 2, 3.5, 5, 1e9], right=False, labels=["<2", "2-3.5", "3.5-5", ">=5"]).astype(str)
        t["kind"] = t.symbol.map(KIND).fillna("stock")
        for dim, lab in (("spyb", "SPY vs open at signal"), ("todb", "time"), ("gapb", "gap %"), ("advb", "ADV"),
                         ("pxb", "price"), ("atrb", "ATR%"), ("kind", "type")):
            for k, g in t.groupby(dim):
                a3 = g[g.win == "T3"].rl; a2 = g[g.win == "T2"].rl
                out.append(dict(setup=p, dim=lab, bucket=k, n=len(g), share=len(g) / len(t), avg=g.rl.mean(),
                                T3=a3.mean() if len(a3) else np.nan, T2=a2.mean() if len(a2) else np.nan,
                                gross=g.rg.mean(), n_T3=len(a3), n_T2=len(a2)))
    return pd.DataFrame(out)


if __name__ == "__main__":
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60)
    pr = parity(); print(pr.to_string()); pr.to_csv(HERE / "parity.csv", index=False)
    R = partb(); R.round(4).to_csv(HERE / "results.csv", index=False)
    cols = ["setup", "cfg", "T3_n", "T3_avg", "T3_wo", "T2_n", "T2_avg", "T2_wo", "pooled_avg", "pooled_t", "kept", "top_kept",
            "rand_pct", "d_T3", "d_T2", "T3_gross", "T2_gross", "beats_both", "pass"]
    print(R[cols].round(3).to_string())
    print("bars: study", round(BAR, 2), "per setup", round(BAR_SETUP, 2), "| pass", int(R["pass"].sum()),
          "| beats parent on both", int(R.beats_both.sum()), "| positive on both", int(((R.T3_avg > 0) & (R.T2_avg > 0) & (R.cfg != "P00")).sum()))
    Z = b2y(); Z.round(4).to_csv(HERE.parents[0] / "top20/hist_bench_buckets_1205.csv", index=False)
    for p in PARTA:
        z = Z[(Z.setup == p) & (Z.share >= 0.10) & (Z.n >= 30)]
        both = z[(z.T3 > 0) & (z.T2 > 0)]
        hi = z.loc[z.avg.idxmax()]; lo = z.loc[z.avg.idxmin()]
        print(f"{p}: best {hi.dim} {hi.bucket} {hi.avg:+.3f} (T3 {hi.T3:+.3f} / T2 {hi.T2:+.3f}, n {hi.n}) | worst {lo.dim} {lo.bucket} "
              f"{lo.avg:+.3f} (T3 {lo.T3:+.3f} / T2 {lo.T2:+.3f}, n {lo.n}) | buckets positive on both: "
              + "; ".join(f"{r.dim} {r.bucket} {r.T3:+.3f}/{r.T2:+.3f} n{r.n}" for r in both.itertuples()))
    json.dump(dict(configs=NCONF, bar=round(BAR, 2), passes=int(R["pass"].sum()), beats_both=int(R.beats_both.sum()),
                   parity_ok=bool(pr.ok.all())), open(HERE / "summary.json", "w"), indent=1)
