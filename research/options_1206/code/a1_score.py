"""A1 scoring: apply costs (mid + half the measured full spread per leg per side, x1.0 and x1.5, + $0.05/contract/side)
to the priced legs, then per structure x signal set: return on risk capital, win %, worst day, w/o best day, best-day
share, day-clustered t, FLIP control, equal-risk stock comparison (LR8 R of the same trades). Educational only - not financial advice.
usage: python -I a1_score.py <a1 dir> <spread_table.csv> <live.parquet> <out dir>"""
import sys, json, math
from pathlib import Path
import numpy as np, pandas as pd
A = Path(sys.argv[1]); SP = pd.read_csv(sys.argv[2]); live = pd.read_parquet(sys.argv[3]); OUT = Path(sys.argv[4]); OUT.mkdir(exist_ok=True, parents=True)
P = pd.read_parquet(A / "priced.parquet"); TR = pd.read_parquet(A / "trades_in.parquet")
TOP20 = ["NM-RWN5-ns3-mon-weakrs-short-WB3", "NM-RWR4-ns2-up3-qqqup-slopedn-short", "NM-RWN3-ns3-spyup-early-short",
         "NM-RWN4-ns2-spyup05-notfri-short", "NM-RWN5-ns3-mon-weakrs-short", "CWT09-gapdn-vwaploss-g10-short",
         "RW3-gapdn-rsi5pop-flowsell-short-FD", "CWT14-failbrk-orl-p10-long-WB5", "RW5-heat30-flowsell-rsi5pop-gapdn-short-FD",
         "ST3-rsi5up-short-pm-t1s1-FD", "L3-gap-slope-fromopen-FD", "NS1-rsidip-rsi5pop-long", "NM-MF3-qqqdn-gapdn-FD",
         "CWT05-flush-m05-v5-long", "CWT12-flag-s1-long", "ULT-05-withgap-cont-long", "NS4-pm-vwap-reclaim-oversold-short-FD",
         "CWT14-failbrk-pdl-p05-R2A-short", "NM-ETF-late-dip-di-long"]
top20 = set(TOP20) | {s for s in live.strategy.unique() if s.startswith("RW5-heat30") and s.endswith("-FD-WB4")}
L1 = live.drop_duplicates("k")
st = L1.groupby("strategy").agg(n=("r_lr8", "size"), avg=("r_lr8", "mean"))
def wobd(g):
    ds = g.groupby("date").r_lr8.sum(); b = ds.idxmax(); r = g[g.date != b].r_lr8
    return r.mean() if len(r) else np.nan
st["wobd"] = L1.groupby("strategy").apply(wobd)
POS = set(st[(st.n >= 30) & (st.avg > 0) & (st.wobd > 0)].index)
json.dump(sorted(POS), open(OUT / "a1_pos_setups.json", "w"), indent=0)
SPd = {(r.under, r.eb, str(r.db)): r.spr for r in SP.itertuples()}
def full_spread(n, eb, tgt):
    eb2 = "W" if eb in ("0D", "W") else "M"
    db = {0.15: "0.15", 0.3: "0.3", 0.5: "0.5", 0.7: "0.7"}[tgt]
    for key in [(n, eb2, db), (n, "M" if eb2 == "W" else "W", db)]:
        if key in SPd: return SPd[key], "own"
    if (n, eb2, "0.5") in SPd: return SPd[(n, eb2, "0.5")] * 1.3, "atm x1.3"
    return 10.0, "default 10%"
FEE = 0.0005  # $0.05 per contract = $0.0005 per share-equivalent
def ret_row(r, stress):
    legs = json.loads(r.legs); n = r.symbol
    FEE = 0.0005 if stress > 0 else 0.0
    hs = [full_spread(n, r.exp_b, l["tgt"])[0] * stress / 200 for l in legs]
    if r.shape in ("L50", "L70"):
        l = legs[0]; cin = l["ep"] * (1 + hs[0]) + FEE; out = l["xp"] * (1 - hs[0]) - FEE
        return out / cin - 1
    # no-arbitrage clamp (fix 1, disclosed): a vertical is worth between 0 and its strike width
    if r.shape in ("DV", "CV"):
        w_ = abs(legs[0]["K"] - legs[1]["K"])
        for px in ("ep", "xp"):
            a, b = (legs[0], legs[1])
            v = a[px] - b[px]
            if v > w_: b[px] = a[px] - w_
            if v < 0: b[px] = a[px]
    if r.shape == "DV":
        lo, sh = legs  # long 0.5 then short 0.3
        deb = lo["ep"] * (1 + hs[0]) - sh["ep"] * (1 - hs[1]) + 2 * FEE
        val = lo["xp"] * (1 - hs[0]) - sh["xp"] * (1 + hs[1]) - 2 * FEE
        if deb <= 0: return np.nan
        return max(val / deb - 1, -1.0 - 4 * FEE / deb) if True else val / deb - 1
    if r.shape == "CV":
        sh, lo = legs  # short 0.3 then long 0.15
        cred = sh["ep"] * (1 - hs[0]) - lo["ep"] * (1 + hs[1]) - 2 * FEE
        w = abs(sh["K"] - lo["K"]); risk = w - cred
        if cred <= 0 or risk <= 0: return np.nan
        cost = sh["xp"] * (1 + hs[0]) - lo["xp"] * (1 - hs[1]) + 2 * FEE
        return (cred - cost) / risk
P = P.merge(TR[["k", "symbol", "strategy", "acct", "date", "side", "r_lr8"]], on="k")
for s in (0.0, 0.5, 1.0, 1.5):
    P[f"ret{s}"] = [ret_row(r, s) for r in P.itertuples()]
P["fb"] = [max(l["fb"] for l in json.loads(x)) for x in P.legs]
P["act"] = [min(l["act"] for l in json.loads(x)) for x in P.legs]
P["hl"] = [json.loads(x)[0]["hl"] for x in P.legs]
P["prem"] = [json.loads(x)[0]["ep"] for x in P.legs]
P["src"] = [full_spread(n, e, json.loads(x)[0]["tgt"])[1] for n, e, x in zip(P.symbol, P.exp_b, P.legs)]
P.drop(columns=["legs"]).to_parquet(OUT / "a1_rows.parquet")

def ct(x, cl):
    x = np.asarray(x, float); cl = np.asarray(cl); n = len(x)
    if n < 3: return np.nan
    m = x.mean(); g = pd.Series(x - m).groupby(cl).sum().to_numpy(); G = len(g)
    if G < 3: return np.nan
    se = math.sqrt((g ** 2).sum() * G / (G - 1)) / n
    return m / se if se > 0 else np.nan
def stats(df, col):
    x = df[col].dropna(); d = df.loc[x.index, "date"]
    if len(x) < 5: return None
    day = x.groupby(d).mean(); dsum = x.groupby(d).sum()
    b = dsum.idxmax(); tot = dsum.sum()
    w = x[x > 0]; l = x[x <= 0]
    return dict(n=int(len(x)), days=int(d.nunique()), avg=round(x.mean() * 100, 1), median=round(x.median() * 100, 1),
                win=round((x > 0).mean() * 100, 0), avg_win=round(w.mean() * 100, 1) if len(w) else None,
                avg_loss=round(l.mean() * 100, 1) if len(l) else None, worst_day=round(day.min() * 100, 1),
                wobd=round(x[d != b].mean() * 100, 1), best_day_share=round(dsum.max() / tot * 100, 0) if tot > 0 else None,
                day_t=round(ct(x, d), 2))
SETS = {"ALL": lambda t: t.index == t.index, "H": lambda t: t.acct == "primary", "TOP20": lambda t: t.strategy.isin(top20),
        "POS": lambda t: t.strategy.isin(POS)}
rows = []
for sname, fn in SETS.items():
    for (eb, shape), g in P.groupby(["exp_b", "shape"]):
        sig = g[g.dirn == "sig"]; sig = sig[fn(sig)]
        flp = g[g.dirn == "flip"].set_index("k")
        if len(sig) < 5: continue
        r = dict(set=sname, structure=f"{shape}-{eb}")
        s15 = stats(sig, "ret1.5"); s10 = stats(sig, "ret1.0")
        if s15 is None: continue
        r.update({f"{k}": v for k, v in s15.items()}); r["avg_x1.0"] = s10["avg"]; r["avg_gross"] = round(sig["ret0.0"].mean() * 100, 1); r["avg_x0.5"] = round(sig["ret0.5"].mean() * 100, 1)
        r["hl_proxy_spread_med"] = round(sig.hl.median(), 2); r["prem_med"] = round(sig.prem.median(), 2)
        both = sig[sig.k.isin(flp.index)].dropna(subset=["ret1.5"])
        fl = flp.loc[both.k, "ret1.5"].to_numpy()
        ok = ~np.isnan(fl)
        r["flip_avg"] = round(np.nanmean(fl) * 100, 1) if ok.any() else None
        dif = both["ret1.5"].to_numpy()[ok] - fl[ok]
        r["sig_minus_flip"] = round(dif.mean() * 100, 1) if ok.any() else None
        r["sig_minus_flip_t"] = round(ct(dif, both.date.to_numpy()[ok]), 2) if ok.sum() > 5 else None
        r["fallback_pct"] = round(sig.fb.mean() * 100, 0)
        tr = sig[sig.fb == 0]; r["avg_traded_only"] = round(tr["ret1.5"].mean() * 100, 1) if len(tr) else None
        r["stock_R_same_trades"] = round(sig.r_lr8.mean(), 3); r["stock_R_t"] = round(ct(sig.r_lr8, sig.date), 2)
        r["avg_dte"] = round(sig.dte.mean(), 1)
        half = sig.date <= "2026-11-04"
        r["avg_first_half"] = round(sig.loc[half, "ret1.5"].mean() * 100, 1); r["avg_second_half"] = round(sig.loc[~half, "ret1.5"].mean() * 100, 1)
        r["verdict"] = "WORKS" if (s15["avg"] > 0 and s15["wobd"] > 0 and (s15["best_day_share"] or 100) < 50 and (s15["day_t"] or 0) >= 2
                                   and (r["sig_minus_flip"] or -1) > 0) else "FAIL"
        rows.append(r)
R = pd.DataFrame(rows); R.to_csv(OUT / "a1_results.csv", index=False)
print(R[R.set == "ALL"][["structure", "n", "days", "avg", "avg_x1.0", "median", "win", "avg_win", "avg_loss", "worst_day", "wobd", "best_day_share",
                          "day_t", "flip_avg", "sig_minus_flip", "sig_minus_flip_t", "fallback_pct", "avg_traded_only", "stock_R_same_trades", "verdict"]].to_string())
print(R.groupby("set").verdict.value_counts())
for s in ["H", "TOP20", "POS"]:
    print(s); print(R[R.set == s][["structure", "n", "days", "avg", "wobd", "best_day_share", "day_t", "sig_minus_flip", "stock_R_same_trades", "verdict"]].to_string())
# underlying-only check: stock R by set on all priced trades (one row per trade)
u = P.drop_duplicates("k")
print("stock R all priced trades", round(u.r_lr8.mean(), 3), len(u), "POS setups", len(POS))
# spread source shares
print(P.src.value_counts(normalize=True).round(3).to_dict())
print("hl-proxy median by exp_b/shape (first leg, %):", P.groupby("exp_b").hl.median().round(2).to_dict())
