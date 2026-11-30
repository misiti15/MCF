"""VPRIMARY-1130 Parts 1-2 + small books: weekly frozen selections (PREREG.md) replayed as Primary-rules accounts (E4 VP-book).
Usage: python simulate.py WORK OUTDIR. Educational only - not financial advice."""
import itertools, json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vpbook import Day, run, M0, NM, SLOT_USD  # noqa: E402

W, OUT = sys.argv[1], sys.argv[2]
NDRAW = int(os.environ.get("VP_NDRAW", "500"))
rng = np.random.default_rng(20261130)
J = pd.read_parquet(f"{W}/lots.parquet")
J["rps"] = (J.entry - J.stop).abs()
J["gross_r"] = J.pnl / (J.rps * J.shares.abs())
J["cost"] = (J.gross_r - J.r).fillna(0.0)
# Primary-size account weight: $ risk at Primary size / $250
sh = np.minimum(250.0 / J.rps, SLOT_USD / J.entry)
J["acct_w"] = (sh * J.rps / 250.0).clip(upper=1.0)
WEEKS = {"W2": ("2026-11-02", "2026-11-06"), "W3": ("2026-11-09", "2026-11-13"), "W4": ("2026-11-16", "2026-11-20"),
         "W5": ("2026-11-23", "2026-11-27")}
SESS = sorted(J[J.date >= "2026-11-02"].date.unique())
B = pd.read_parquet(f"{W}/bars.parquet")
grids = {}
for (s, d), x in B.groupby(["symbol", "date"]):
    g = np.full(NM, np.nan); m = x.m.to_numpy() - M0; ok = (m >= 0) & (m < NM)
    g[m[ok]] = x.close.to_numpy()[ok]
    grids[(s, d)] = pd.Series(g).ffill().bfill().to_numpy()
DAYS = {d: Day(J[J.date == d], grids) for d in SESS}
print("lots without marks", sum(D.nomark for D in DAYS.values()), "of", sum(D.N for D in DAYS.values()), flush=True)


def daily(x):
    return x.groupby("date").r.sum()


def scores(hist):
    out = []
    for s, x in hist.groupby("strategy"):
        n = len(x)
        if n < 20:
            continue
        dr = daily(x); bd = dr.max(); tot = dr.sum()
        wobd = (tot - bd) / (n - (x.date == dr.idxmax()).sum()) if n > (x.date == dr.idxmax()).sum() else 0.0
        sh_ = n / (n + 150) * wobd + 150 / (n + 150) * (-0.10)
        v = dr.to_numpy(); g3 = np.mean([v[i:i + 3].sum() > 0 for i in range(len(v) - 2)]) if len(v) >= 3 else 0.0
        out.append(dict(strategy=s, n=n, SH=sh_, TOT=tot - bd, G3=g3, side=int(np.sign(x.side.mean()))))
    return pd.DataFrame(out)


SEL = {}
for w, (a, b) in WEEKS.items():
    hist = J[J.date < a]
    sc = scores(hist)
    SEL[w] = dict(pool=sc.strategy.tolist(),
                  SH=sc.sort_values(["SH", "TOT"], ascending=False).strategy.tolist(),
                  TOT=sc.sort_values(["TOT", "SH"], ascending=False).strategy.tolist(),
                  G3=sc.sort_values(["G3", "SH"], ascending=False).strategy.tolist(),
                  side=dict(zip(sc.strategy, sc.side)), hist=hist)


def conflict_parts(hist, setups):
    """pairwise (pre-week) shared symbol-day rate, opposite-side symbol-day rate, daily R corr, basket co-occurrence."""
    h = hist[hist.strategy.isin(setups)]
    sd = {s: set(zip(x.symbol, x.date)) for s, x in h.groupby("strategy")}
    sdside = {s: set(zip(x.symbol, x.date, x.side)) for s, x in h.groupby("strategy")}
    piv = h.groupby(["date", "strategy"]).r.sum().unstack().reindex(columns=setups)
    cnt = h.groupby(["date", "strategy"]).size().unstack().reindex(columns=setups).fillna(0)
    res = {}
    for a, b in itertools.combinations(setups, 2):
        A, Bs = sd.get(a, set()), sd.get(b, set())
        sh_ = len(A & Bs) / max(1, min(len(A), len(Bs)))
        opp = len({(s, d) for (s, d, sd_) in sdside.get(a, set()) if (s, d, -sd_) in sdside.get(b, set())}) / max(1, min(len(A), len(Bs)))
        both = piv[[a, b]].dropna()
        c = both[a].corr(both[b]) if len(both) >= 5 else 0.0
        bk = ((cnt[a] > 10) & (cnt[b] > 10)).sum()
        res[(a, b)] = dict(shared=sh_, opp=opp, corr=0.0 if pd.isna(c) else c, basket=int(bk), ndays=len(both))
    return res


def split_min(hist, setups):
    P = conflict_parts(hist, setups); best = None
    for c in itertools.combinations(setups[1:], 4):
        A = [setups[0], *c]; Bk = [s for s in setups if s not in A]
        cost = sum(P[tuple(sorted((x, y), key=setups.index))]["shared"] + 2 * P[tuple(sorted((x, y), key=setups.index))]["opp"]
                   + max(0.0, P[tuple(sorted((x, y), key=setups.index))]["corr"]) for bk in (A, Bk) for x, y in itertools.combinations(bk, 2))
        if best is None or cost < best[0]:
            best = (cost, A, Bk)
    return best[1], best[2]


def book_days(accounts, lo_latch=False):
    """accounts: {week: [list of setup lists]} -> per-session R, account R, per-setup R, skips, lots taken, naive R."""
    rows, per, sk = [], {}, {}
    for w, (a, b) in WEEKS.items():
        for d in [s for s in SESS if a <= s <= b]:
            D = DAYS[d]; R = AR = NV = 0.0; nt = 0
            for setups in accounts[w]:
                tkn, skp = run(D, setups, latch_open=lo_latch)
                R += D.r[tkn].sum(); AR += (D.r * D.acct_w)[tkn].sum(); nt += tkn.sum()
                NV += D.r[np.isin(D.st, setups)].sum()
                for k, v in skp.items():
                    sk[k] = sk.get(k, 0) + v
                for s in setups:
                    per[s] = per.get(s, 0.0) + D.r[tkn & (D.st == s)].sum()
            rows.append(dict(date=d, week=w, R=R, acctR=AR, naive=NV, lots=int(nt)))
    return pd.DataFrame(rows), per, sk


def metrics(s, nacc=1):
    v = s.to_numpy(float); n = len(v); tot = v.sum(); bd = v.max()
    wk = s.groupby(DF_WEEK).sum()
    cum = np.cumsum(v); dd = float((cum - np.maximum.accumulate(np.r_[0, cum])[1:]).min())
    g3 = [v[i:i + 3].sum() > 0 for i in range(n - 2)]
    return dict(R=round(tot, 1), R_day=round(tot / n, 2), R_week=round(wk.mean(), 1), green_days=f"{(v > 0).sum()}/{n}",
                green_3s=f"{sum(g3)}/{len(g3)}", green_weeks=f"{(wk > 0).sum()}/{len(wk)}",
                worst5=round(np.sort(v)[:5].sum(), 1), maxdd=round(dd, 1),
                wobd_day=round((tot - bd) / (n - 1), 2), best_share=round(bd / tot, 2) if tot > 0 else None,
                per100k=round(tot / nacc, 1))


DF_WEEK = pd.Series({d: w for w, (a, b) in WEEKS.items() for d in SESS if a <= d <= b})


def ser(df, col="R"):
    x = df.set_index("date")[col]; x.index.name = None
    return x.reindex(SESS).fillna(0.0)


CONF = {}
def acc_for(code):
    out = {}
    for w in WEEKS:
        S = SEL[w]
        if code in ("T5-SH", "T5-SH-LO"): out[w] = [S["SH"][:5]]
        elif code in ("T10-SH", "T10-SH-LO"): out[w] = [S["SH"][:10]]
        elif code in ("T5-TOT", "T5-TOT-LO"): out[w] = [S["TOT"][:5]]
        elif code in ("T10-TOT", "T10-TOT-LO"): out[w] = [S["TOT"][:10]]
        elif code == "T10-SH-2B-MIN": out[w] = list(split_min(S["hist"], S["SH"][:10]))
        elif code == "T10-SH-2B-SIDE":
            t = S["SH"][:10]; L_ = [s for s in t if S["side"][s] > 0]; Sh = [s for s in t if S["side"][s] <= 0]
            out[w] = [x for x in (L_, Sh) if x]
        elif code == "SB1": out[w] = [S["SH"][:1]]
        elif code == "SB2-SEP": out[w] = [[s] for s in S["SH"][:2]]
        elif code == "SB3-SEP": out[w] = [[s] for s in S["SH"][:3]]
        elif code == "SB2-ONE": out[w] = [S["SH"][:2]]
        elif code == "SB3-ONE": out[w] = [S["SH"][:3]]
        elif code == "SB3-G3-SEP": out[w] = [[s] for s in S["G3"][:3]]
    return out


CODES = ["T5-SH", "T10-SH", "T5-TOT", "T10-TOT", "T5-SH-LO", "T10-SH-LO", "T5-TOT-LO", "T10-TOT-LO", "T10-SH-2B-MIN",
         "T10-SH-2B-SIDE", "SB1", "SB2-SEP", "SB3-SEP", "SB2-ONE", "SB3-ONE", "SB3-G3-SEP"]


def random_ctrl(code, A, draws):
    """same structure (number of accounts x setups per account) with setups drawn from the week's eligible pool."""
    vals = []
    for _ in range(draws):
        acc = {}
        for w in WEEKS:
            pool = SEL[w]["pool"]; shape = [len(x) for x in A[w]]
            pick = list(rng.choice(pool, size=sum(shape), replace=False)); acc[w], i = [], 0
            for n in shape:
                acc[w].append(pick[i:i + n]); i += n
        df, _, _ = book_days(acc, lo_latch=code.endswith("-LO"))
        vals.append((df.R.sum(), df.R.sum() / max(1, df.lots.sum())))
    return np.array(vals)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    prim = J[(J.acct == "primary") & (J.date >= "2026-11-02")].groupby("date").r.sum().reindex(SESS).fillna(0.0)
    res = {"actual_primary": metrics(prim), "selections": {w: dict(SH=SEL[w]["SH"][:10], TOT=SEL[w]["TOT"][:10], G3=SEL[w]["G3"][:3],
                                                                    pool=len(SEL[w]["pool"])) for w in WEEKS}, "configs": {}}
    daily_out = {"actual_primary": prim.round(2).tolist(), "sessions": SESS}
    rand_cache = {}
    for code in CODES:
        A = acc_for(code); nacc = len(A["W2"])
        df, per, sk = book_days(A, lo_latch=code.endswith("-LO"))
        r = ser(df); m = metrics(r, nacc)
        m["acctR"] = round(df.acctR.sum(), 1); m["naive"] = metrics(ser(df, "naive"), nacc); m["skips"] = sk
        m["lots"] = int(df.lots.sum()); m["accounts"] = nacc
        m["per_setup"] = {k: round(v, 1) for k, v in sorted(per.items(), key=lambda kv: -kv[1])}
        key = (code.replace("-LO", ""), code.endswith("-LO"))
        rr = random_ctrl(code, A, NDRAW); rv = rr[:, 0]; rl = rr[:, 1]; perlot = df.R.sum() / max(1, df.lots.sum())
        m["random_per_lot"] = dict(rule=round(perlot, 3), mean=round(rl.mean(), 3), pct=round(100 * (rl < perlot).mean(), 1))
        m["random"] = dict(mean=round(rv.mean(), 1), p5=round(np.percentile(rv, 5), 1), p95=round(np.percentile(rv, 95), 1),
                           pct=round(100 * (rv < df.R.sum()).mean(), 1), draws=NDRAW)
        wk = r.groupby(DF_WEEK).sum()
        m["leader"] = bool(r.mean() > 0 and m["wobd_day"] > 0 and (m["best_share"] or 1) < 0.5 and (wk > 0).sum() >= 3 and m["random"]["pct"] >= 95)
        m["books"] = {w: A[w] for w in WEEKS}
        res["configs"][code] = m; daily_out[code] = r.round(2).tolist(); daily_out[code + "|naive"] = ser(df, "naive").round(2).tolist()
        print(code, {k: m[k] for k in ("R", "R_day", "green_days", "green_3s", "green_weeks", "worst5", "maxdd", "wobd_day", "best_share", "per100k")},
              "naive", m["naive"]["R"], "rand pct", m["random"]["pct"], "skips", sk, flush=True)
    # Part 2 conflict table: the weekly top 10 (SH) pairwise, pre-week data; plus whole-window for the final (11-27) top 10
    conf = {}
    for w in WEEKS:
        P = conflict_parts(SEL[w]["hist"], SEL[w]["SH"][:10])
        conf[w] = {f"{a} || {b}": v for (a, b), v in P.items()}
    fin = scores(J); top = fin.sort_values(["SH", "TOT"], ascending=False).strategy.tolist()[:10]
    P = conflict_parts(J, top); conf["final_top10_1127"] = {"setups": top, "pairs": {f"{a} || {b}": v for (a, b), v in P.items()}}
    conf["final_split_min"] = split_min(J, top)
    json.dump(res, open(f"{OUT}/results.json", "w"), indent=1, default=str)
    json.dump(daily_out, open(f"{OUT}/daily.json", "w"), default=str)
    json.dump(conf, open(f"{OUT}/conflicts.json", "w"), indent=1, default=str)
    print("actual primary", res["actual_primary"])
