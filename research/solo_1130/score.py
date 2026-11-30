"""SOLO-1130 scoring: each candidate alone in one Primary-size account (VP-book, research/vprimary_1130/vpbook.py run()
unchanged), per split; then pairs / triples of the 4 best solos (PREREG.md). Locked block never read.
Usage (cwd = repo checkout): python research/solo_1130/score.py WORK OUTDIR. Educational only - not financial advice."""
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.dataset as pads

sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path.cwd() / "research/ultimate_1119/top10"))
sys.path.insert(0, str(Path.cwd() / "research/vprimary_1130"))
import bench10 as B  # noqa: E402
import vpbook as V  # noqa: E402

W, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
HERE = Path(__file__).resolve().parent
TZ = "America/New_York"
NOTE = "Educational only - not financial advice."
CAND = pd.read_csv(HERE / "candidates.csv", comment="#", index_col=0)
SETUPS = list(CAND.index)
SPLITS = ["EARLY", "T2", "FIT", "CHECK"]
N_CAND = len(SETUPS)
TBAR = max(1.5, math.sqrt(2 * math.log(N_CAND)))
SLOT_USD = 100000 * 3.2 / 77


def split_of(d):
    d = pd.Series(d).astype(str)
    fit = ((d >= "2024-10-01") & (d <= "2024-10-31")) | ((d >= "2025-03-01") & (d <= "2025-09-30"))
    return np.select([fit, (d >= "2025-10-01") & (d <= "2026-11-04"), (d >= "2023-01-03") & (d <= "2024-09-13"),
                      (d >= "2022-11-01") & (d <= "2022-12-30")], ["FIT", "CHECK", "T2", "EARLY"], "none")


# ------------------------------------------------------------------------------------------------ SPY daily closes
def spy_daily():
    f = pads.field("__index_level_0__")
    b = pads.dataset(str(B.CACHE / "SPY.parquet"), format="parquet").to_table(
        filter=(f < pd.Timestamp(B.LOCK[0], tz=TZ)) | (f >= pd.Timestamp("2025-03-01", tz=TZ))).to_pandas()
    if "__index_level_0__" in b.columns:
        b = b.set_index("__index_level_0__")
    b2 = pd.read_parquet(B.FRESH / "1Min" / "SPY.parquet")
    out = []
    for x in (b2, b):
        x.index = pd.DatetimeIndex(x.index).tz_convert(TZ)
        hm = x.index.hour * 100 + x.index.minute
        x = x[(hm >= 930) & (hm < 1600)]
        g = x.groupby(x.index.date.astype(str)).agg(o=("open", "first"), c=("close", "last"))
        out.append(g)
    g = pd.concat(out)
    g = g[~g.index.duplicated()].sort_index()
    B.no_locked(g.index)
    g["split"] = split_of(g.index)
    return g[g.split != "none"]


SPYD = spy_daily()
SESS = {s: sorted(SPYD.index[SPYD.split == s]) for s in SPLITS}
wk = lambda d: pd.Timestamp(d).to_period("W-FRI").strftime("%Y-%m-%d")


def spy_weeks(split):
    g = SPYD[SPYD.split == split].copy()
    g["w"] = [wk(d) for d in g.index]
    rows = []
    prev_c, prev_w = None, None
    for w, x in g.groupby("w", sort=True):
        base = prev_c if prev_c is not None and (pd.Period(w, "W-FRI") - pd.Period(prev_w, "W-FRI")).n == 1 else x.o.iloc[0]
        rows.append((w, (x.c.iloc[-1] / base - 1) * 100))
        prev_c, prev_w = x.c.iloc[-1], w
    return pd.Series(dict(rows))


SPYW = {s: spy_weeks(s) for s in SPLITS}


# ------------------------------------------------------------------------------------------------ lots + grids
def load():
    etb = pd.read_parquet(W / "etb_rate.parquet").rate
    T = []
    for tag in ("t1", "t2"):
        t = B.add_r(pd.read_parquet(W / f"trades_{tag}.parquet"))
        t["split"] = split_of(t.date)
        T.append(t[t.split != "none"])
    t = pd.concat(T, ignore_index=True)
    B.no_locked(t.date.unique())
    t = t[t.entry >= 5.0]
    t = t[(t.side > 0) | t.symbol.map(etb).fillna(0).ge(0.9)].copy()
    t["strategy"] = t.setup
    t["rps"] = t.risk
    t["cost"] = t.r_gross - t.r
    sh = np.minimum(250.0 / t.rps, SLOT_USD / t.entry)
    t["acct_w"] = sh * t.rps / 250.0
    t["usd"] = t.r * t.rps * sh
    grids = {}
    for tag in ("t1", "t2"):
        a = np.load(W / f"grids_{tag}.npy")
        k = pd.read_parquet(W / f"grids_{tag}.parquet")
        for i, (s, d) in enumerate(zip(k.symbol, k.date)):
            grids[(s, d)] = a[i]
    return t.reset_index(drop=True), grids


T, GR = load()
DAYS = {d: g for d, g in T.groupby("date")}


def book(setups, tag=None):
    """VP-book on the union of these setups' lots, one account. Returns taken lots and skip counts."""
    sel = T[T.setup.isin(setups)]
    taken, skips = [], {}
    for d, g in sel.groupby("date"):
        day = V.Day(g, GR)
        tk, sk = V.run(day, list(setups))
        taken.append(day.g[tk])
        for k, v in sk.items():
            skips[k] = skips.get(k, 0) + v
    x = pd.concat(taken, ignore_index=True) if taken else sel.iloc[:0]
    return x, skips


def clustered_t(r, dates):
    if len(r) < 3:
        return float("nan")
    m = r.mean()
    e = (r - m).groupby(dates).sum()
    se = math.sqrt(float((e ** 2).sum())) / len(r)
    return float(m / se) if se > 0 else float("nan")


def stats(x, split):
    ses = SESS[split]
    weeks = sorted({wk(d) for d in ses})
    dr = x.groupby("date").r.sum().reindex(ses, fill_value=0.0)
    du = x.groupby("date").usd.sum().reindex(ses, fill_value=0.0)
    wr = dr.groupby([wk(d) for d in dr.index]).sum().reindex(weeks, fill_value=0.0)
    wu = du.groupby([wk(d) for d in du.index]).sum().reindex(weeks, fill_value=0.0)
    traded_w = x.groupby([wk(d) for d in x.date]).size().reindex(weeks, fill_value=0) > 0
    tdays = x.groupby("date").r.sum().sort_index()
    v = tdays.to_numpy()
    g3 = [v[i:i + 3].sum() > 0 for i in range(len(v) - 2)]
    tot = float(x.r.sum())
    n = len(x)
    cum = dr.cumsum()
    dd = float((cum - cum.cummax().clip(lower=0)).min()) if len(cum) else 0.0
    bd = tdays.idxmax() if len(tdays) else None
    nbd = int((x.date == bd).sum()) if bd else 0
    bw = float(wr.max()) if len(wr) else 0.0
    spy = SPYW[split].reindex(weeks)
    spy_tot = float((np.prod(1 + spy.fillna(0) / 100) - 1) * 100)
    book_pct = float(wu.sum() / 1000.0)
    return dict(sessions=len(ses), weeks=len(weeks), trades=n, trades_wk=round(n / len(weeks), 2), total_r=round(tot, 1),
                r_wk=round(tot / len(weeks), 2), avg_r=round(tot / n, 4) if n else None,
                green_wk=round(float((wr > 0).sum() / max(traded_w.sum(), 1)), 3), green_wk_all=round(float((wr > 0).mean()), 3),
                traded_wk=int(traded_w.sum()), green_3s=round(float(np.mean(g3)), 3) if g3 else None,
                green_day=round(float((v > 0).mean()), 3) if len(v) else None,
                worst_wk=round(float(wr.min()), 1), best_wk=round(bw, 1), r_wo_best_wk=round(tot - max(bw, 0.0), 1),
                max_dd=round(dd, 1), avg_r_wobd=round((tot - float(tdays.max())) / (n - nbd), 4) if n > nbd else None,
                best_day_share=round(float(tdays.max()) / tot, 3) if tot > 0 else None,
                one_day=bool(tot > 0 and float(tdays.max()) / tot >= 0.5), t_day=round(clustered_t(x.r, x.date), 2),
                book_pct=round(book_pct, 2), book_pct_yr=round(book_pct * 52 / len(weeks), 2), spy_pct=round(spy_tot, 2),
                spy_pct_yr=round(((1 + spy_tot / 100) ** (52 / len(weeks)) - 1) * 100, 2),
                beats_spy=bool(book_pct > spy_tot), acct_r=round(float((x.r * x.acct_w).sum()), 1),
                n_symbols=int(x.symbol.nunique()) if n else 0)


def weekly(x, splits):
    out = []
    for sp in splits:
        ses = SESS[sp]
        dr = x.groupby("date").r.sum().reindex(ses, fill_value=0.0)
        out.append(dr.groupby([wk(d) for d in dr.index]).sum())
    return pd.concat(out)


def boot_p(w, n=2000, seed=7):
    w = np.asarray(w, float)
    if len(w) < 5 or w.std() == 0:
        return float("nan")
    rng = np.random.default_rng(seed)
    c = w - w.mean()
    bm = c[rng.integers(0, len(w), (n, len(w)))].mean(1)
    return float((bm >= w.mean()).mean())


def holm(p):
    p = pd.Series(p).dropna().sort_values()
    m = len(p); adj = {}; run = 0.0
    for i, (k, v) in enumerate(p.items()):
        run = max(run, min(1.0, (m - i) * v)); adj[k] = run
    return adj


# ------------------------------------------------------------------------------------------------ parity vs live
def parity(lots):
    from mcf.report.footrace import live_trades
    L = live_trades()
    L = L[(L.account != "graveyard") & (L.date >= "2026-10-13") & (L.date <= "2026-11-04")]
    rows = []
    for s in SETUPS:
        a = lots[s]; a = a[(a.date >= "2026-10-13") & (a.date <= "2026-11-04")]
        b = L[L.strategy == s]
        if not len(b):
            continue
        days = sorted(b.date.unique())
        a = a[a.date.isin(days)]
        k = set(zip(a.symbol, a.date)) & set(zip(b.symbol, b.date))
        rows.append(dict(setup=s, live_days=len(days), live_n=len(b), engine_n=len(a), live_avg_r=round(b.r.mean(), 3),
                         engine_avg_r=round(a.r.mean(), 3) if len(a) else None, live_total=round(b.r.sum(), 1),
                         engine_total=round(a.r.sum(), 1), symday_overlap=round(len(k) / max(len(set(zip(b.symbol, b.date))), 1), 2)))
    return pd.DataFrame(rows)


def short(s):
    p = s.split("-")
    k = p[1] if p[0] == "NM" else p[0] + "-" + p[1]
    return k + ("-" + p[-1] if p[-1].startswith("WB") else "")


def main():
    res, lots, skips = {}, {}, {}
    for s in SETUPS:
        x, sk = book([s])
        lots[s] = x; skips[s] = sk
        res[s] = {sp: stats(x[x.split == sp], sp) for sp in SPLITS}
        raw = T[T.setup == s]
        res[s]["raw_signals"] = {sp: int((raw.split == sp).sum()) for sp in SPLITS}
        res[s]["skips"] = sk
        print(s[:44], {sp: (res[s][sp]["trades"], res[s][sp]["r_wk"], res[s][sp]["green_wk"]) for sp in SPLITS}, flush=True)
    # bar
    pv = {}
    for s in SETUPS:
        x = lots[s]; ct = x[x.split.isin(["CHECK", "T2"])]
        w = weekly(x, ["CHECK", "T2"])
        pv[s] = boot_p(w.to_numpy())
        c, t2 = res[s]["CHECK"], res[s]["T2"]
        res[s]["bar"] = dict(
            pos_check=c["r_wk"] > 0, pos_t2=t2["r_wk"] > 0, green_check=c["green_wk"] >= 0.55, green_t2=t2["green_wk"] >= 0.55,
            wobw_check=c["r_wo_best_wk"] > 0, wobw_t2=t2["r_wo_best_wk"] > 0,
            t_ct=round(clustered_t(ct.r, ct.date), 2), t_bar=round(TBAR, 2), boot_p=round(pv[s], 4))
        b = res[s]["bar"]; b["t_pass"] = bool(b["t_ct"] == b["t_ct"] and b["t_ct"] >= TBAR)
        b["viable"] = bool(all(b[k] for k in ("pos_check", "pos_t2", "green_check", "green_t2", "wobw_check", "wobw_t2", "t_pass")))
        b["n_pass"] = int(sum(b[k] for k in ("pos_check", "pos_t2", "green_check", "green_t2", "wobw_check", "wobw_t2", "t_pass")))
    for k, v in holm(pv).items():
        res[k]["bar"]["holm_p"] = round(v, 4)
    # pairs / triples of the 4 best by min(CHECK, T2) R/week
    rank = sorted(SETUPS, key=lambda s: -min(res[s]["CHECK"]["r_wk"], res[s]["T2"]["r_wk"]))
    best4 = rank[:4]
    combos = {}
    for k in (2, 3):
        for cmb in itertools.combinations(best4, k):
            one, sk = book(list(cmb))
            sep = pd.concat([lots[s] for s in cmb], ignore_index=True)
            e = {"setups": list(cmb), "skips_one": sk}
            for name, x in (("one", one), ("sep", sep)):
                e[name] = {sp: stats(x[x.split == sp], sp) for sp in ("T2", "FIT", "CHECK")}
                e[name]["CHECK_T2_wk_green"] = round(float((weekly(x, ["CHECK", "T2"]) > 0).mean()), 3)
            for sp in ("T2", "FIT", "CHECK"):
                e["sep"][sp]["r_wk_per_100k"] = round(e["sep"][sp]["r_wk"] / k, 2)
            # conflicts and correlation (solo lots, CHECK + T2)
            ses = SESS["CHECK"] + SESS["T2"]
            D = pd.DataFrame({s: lots[s].groupby("date").r.sum().reindex(ses, fill_value=0.0) for s in cmb})
            pr = []
            for a, b in itertools.combinations(cmb, 2):
                A = lots[a][lots[a].split.isin(["CHECK", "T2"])]; Bb = lots[b][lots[b].split.isin(["CHECK", "T2"])]
                ka = set(zip(A.symbol, A.date)); kb = set(zip(Bb.symbol, Bb.date))
                sa = dict(zip(zip(A.symbol, A.date), A.side)); sb = dict(zip(zip(Bb.symbol, Bb.date), Bb.side))
                both = ka & kb
                opp = sum(1 for q in both if sa[q] != sb[q])
                act = (D[a] != 0) & (D[b] != 0)
                pr.append(dict(a=a, b=b, shared_symday=len(both), shared_rate=round(len(both) / max(min(len(ka), len(kb)), 1), 3),
                               opposite=opp, corr_all=round(float(D[a].corr(D[b])), 3),
                               corr_codays=round(float(D[a][act].corr(D[b][act])), 3) if act.sum() > 5 else None,
                               codays=int(act.sum())))
            e["pairs"] = pr
            combos["+".join(short(s) for s in cmb)] = e
    par = parity(lots)
    out = {"note": NOTE + " SOLO-1130: each candidate alone in one Primary-size account (VP-book), LIVE-L costs.",
           "t_bar": TBAR, "n_candidates": N_CAND, "sessions": {s: len(SESS[s]) for s in SPLITS},
           "weeks": {s: len({wk(d) for d in SESS[s]}) for s in SPLITS}, "spy_pct": {s: round(float((np.prod(1 + SPYW[s] / 100) - 1) * 100), 2) for s in SPLITS},
           "solo": res, "best4": best4, "combos": combos, "t2_status": json.load(open(W / "t2_status.json"))}
    (OUT / "results.json").write_text(json.dumps(out, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    open(OUT / "parity.csv", "w").write("# " + NOTE + " engine vs live on live-traded days 2026-10-13..11-04\n" + par.to_csv(index=False))
    rows = []
    for s in SETUPS:
        r = {"setup": s, "group": CAND.loc[s, "group"]}
        for sp in SPLITS:
            for k in ("trades_wk", "r_wk", "green_wk", "green_3s", "worst_wk", "max_dd", "avg_r_wobd", "best_day_share", "r_wo_best_wk", "book_pct", "spy_pct", "beats_spy"):
                r[f"{sp}_{k}"] = res[s][sp][k]
        r.update({f"bar_{k}": v for k, v in res[s]["bar"].items()})
        rows.append(r)
    open(OUT / "solo_summary.csv", "w").write("# " + NOTE + "\n" + pd.DataFrame(rows).to_csv(index=False))
    # weekly R per setup (CHECK + T2 + FIT + EARLY) for the report
    WK = pd.DataFrame({s: weekly(lots[s], SPLITS) for s in SETUPS})
    open(OUT / "weekly_r.csv", "w").write("# " + NOTE + " weekly R per solo book (EARLY, T2, FIT, CHECK weeks)\n" + WK.round(2).to_csv())
    pd.concat([lots[s].assign(setup=s)[["setup", "symbol", "date", "split", "side", "em", "xm", "r", "usd"]] for s in SETUPS]).to_parquet(W / "solo_lots.parquet")
    print("best4", best4)
    print(par.to_string(index=False))


if __name__ == "__main__":
    main()
