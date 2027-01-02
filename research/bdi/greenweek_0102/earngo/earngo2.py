"""GW7 EARN-GO-2 (PREREG.md): earnings reaction day, 1-minute triggers vs the 09:30-09:50 range and VWAP, structural
stop, flat by 15:55. Costs: ULT-28 round-4 chassis cost_R (LR8 basis) imported unchanged. Rule-201-aware short fills.
    python earngo2.py OUTDIR build   -> trades.parquet (signals, random, population)
    python earngo2.py OUTDIR score   -> scores.json
Locked block 2024-11-01..2025-02-28 never read. Educational only - not financial advice."""
from __future__ import annotations

import importlib.util
import json
import zlib
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.dataset as pads

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
CACHE = Path("/tmp/claude-0/s/804116598332/scratchpad/wbt/root/data/cache_hist/1Min")
DAILY = Path("/home/user/MCF/research/history2y/data/daily.parquet")
EARN = Path("/home/user/MCF/research/bdi/earnings/data/earnings_yf.parquet")
LOCK = ("2024-11-01", "2025-02-28")
END = "2026-12-03"
SEED = 20270102


def _load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s); sys.modules[name] = m; s.loader.exec_module(m)
    return m


MOD = _load("ult28mod", ROOT / "research/ultimate_1119/modules/ULT-28.py")
BT = _load("ult28bt", ROOT / "research/ultimate_1119/round4/ULT-28/bt.py")
cost_R = BT.cost_R


def no_locked(dates):
    s = pd.Series(list(dates), dtype=str)
    assert not ((s >= LOCK[0]) & (s <= LOCK[1])).any(), "locked block row found"


def m2(t):
    t = np.asarray(t); return (t // 100) * 60 + t % 100


def hhmm(m):
    m = np.asarray(m); return (m // 60) * 100 + m % 60


# ------------------------------------------------------------------ events + eligibility (known before 09:30)
def events():
    e = pd.read_parquet(EARN)
    d = pd.to_datetime(e["date"]).dt.strftime("%Y-%m-%d")
    e = e[(d >= "2024-08-01") & (d <= END)]
    sess = MOD.sessions("2024-08-01", "2027-03-31")
    ev = MOD.reaction_days(e, sess)
    ev = ev[(ev.rd >= "2024-09-16") & (ev.rd <= END) & ~ev.rd.between(*LOCK)].reset_index(drop=True)
    no_locked(ev.rd)
    dl = pd.read_parquet(DAILY)
    dl["date"] = dl["date"].astype(str)
    dl = dl[~dl.date.between(*LOCK)].sort_values(["symbol", "date"]).reset_index(drop=True)
    no_locked(dl.date)
    dl["seg"] = (dl.date > LOCK[1]).astype(int)          # never bridge the locked gap
    g = dl.groupby(["symbol", "seg"], sort=False)
    pc = g.close.shift(1)
    tr = np.maximum(dl.high, pc.fillna(dl.high)) - np.minimum(dl.low, pc.fillna(dl.low))
    dl["atr_prev"] = tr.groupby([dl.symbol, dl.seg]).transform(lambda x: x.rolling(14, min_periods=10).mean().shift(1))
    dl["dv"] = dl.close * dl.volume
    dl["adv_prev"] = dl.dv.groupby([dl.symbol, dl.seg]).transform(lambda x: x.rolling(20, min_periods=15).mean().shift(1))
    dl["pclose"] = pc
    dl["plow"] = g.low.shift(1)
    dl["ppclose"] = g.close.shift(2)
    ev = ev.merge(dl[["symbol", "date", "atr_prev", "adv_prev", "pclose", "plow", "ppclose"]],
                  left_on=["symbol", "rd"], right_on=["symbol", "date"], how="inner").drop(columns="date")
    ev = ev[(ev.pclose >= 10) & (ev.adv_prev >= 30e6) & ev.atr_prev.notna()]
    u = pd.read_csv("/home/user/MCF/data/universe.csv")
    etb = set(u.loc[u.easy_to_borrow.astype(str).str.lower() == "true", "symbol"].astype(str))
    ev["etb"] = ev.symbol.isin(etb)
    ev["ssr_prev"] = ev.plow <= 0.9 * ev.ppclose
    ev = ev[[(CACHE / f"{s}.parquet").exists() for s in ev.symbol]]
    return ev.reset_index(drop=True), dl


# ------------------------------------------------------------------ 1-minute scan + walk
def walk(H, L, C, O, hm, j, side, stop):
    """Stop-first walk from entry bar j to the 15:54 bar; returns (px, kd, exit_hhmm)."""
    last = None
    for q in range(j, len(hm)):
        if hm[q] > 1554:
            break
        if (side > 0 and L[q] <= stop) or (side < 0 and H[q] >= stop):
            return (min(O[q], stop) if side > 0 else max(O[q], stop)), 1, int(hm[q])
        last = q
    if last is None:
        return None
    return C[last], 0, int(hm[last])


def sym_job(args):
    sym, E = args
    tz = "America/New_York"
    d = pads.dataset(str(CACHE / f"{sym}.parquet"), format="parquet")
    fld = pads.field("__index_level_0__")
    L0, L1 = pd.Timestamp(LOCK[0], tz=tz), pd.Timestamp("2025-03-01", tz=tz)
    dates = sorted(E.rd)
    dmin, dmax = pd.Timestamp(dates[0], tz=tz), pd.Timestamp(dates[-1], tz=tz) + pd.Timedelta(days=1)
    b = d.to_table(filter=((fld < L0) | (fld >= L1)) & (fld >= dmin) & (fld < dmax)).to_pandas()
    if "__index_level_0__" in b.columns:
        b = b.set_index("__index_level_0__")
    b.index = pd.DatetimeIndex(b.index).tz_convert(tz)
    b = b.sort_index()
    no_locked(np.unique(b.index.date.astype(str)))
    day = b.index.date.astype(str)
    rng = np.random.default_rng(zlib.crc32(sym.encode()) ^ SEED)
    out = []
    for ev in E.itertuples():
        m = day == ev.rd
        x = b[m]
        hm = (x.index.hour * 100 + x.index.minute).to_numpy()
        keep = (hm >= 930) & (hm <= 1559)
        x, hm = x[keep], hm[keep]
        if len(x) < 200 or hm[0] != 930:
            continue
        O, H, L, C, V = (x[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))
        orm = hm < 950
        if orm.sum() < 15:
            continue
        orh, orl = H[orm].max(), L[orm].min()
        ormid = (orh + orl) / 2
        gap = (O[0] / ev.pclose - 1) * 100
        if not (3 <= abs(gap) < 25):
            continue
        tp = (H + L + C) / 3
        vw = np.cumsum(tp * V) / np.maximum(np.cumsum(V), 1)
        ssr_cum = np.minimum.accumulate(L) <= 0.9 * ev.pclose
        atr = ev.atr_prev
        gs = 1 if gap > 0 else -1
        base = dict(symbol=sym, date=ev.rd, gap=gap, atr=atr, etb=bool(ev.etb), surp=ev.surprise_pct)

        def entry(j, side, stop, rule, kind, trig_i):
            if j >= len(hm) or hm[j] > (1201 if rule == "B" else 1131):
                return None
            ssr = bool(side < 0 and (ev.ssr_prev or ssr_cum[max(trig_i, 0)]))
            e = H[j] if ssr else O[j]
            risk = abs(e - stop)
            if side * (e - stop) <= 0 or risk < 0.15 * atr or risk > 1.5 * atr:
                return None
            w = walk(H, L, C, O, hm, j, side, stop)
            if w is None:
                return None
            px, kd, xt = w
            r = float(cost_R(np.array([side]), np.array([hm[j]]), np.array([e]), np.array([px]), np.array([kd]),
                             np.array([risk]), np.array([1]), np.array([xt]))[0])
            rg = side * (px - e) / risk
            return dict(base, rule=rule, kind=kind, side=side, tod=int(hm[j]), e=e, stop=stop, px=px, kd=kd, xt=xt,
                        r=r, r_gross=rg, ssr=ssr, risk_atr=risk / atr)

        idx = np.flatnonzero((hm >= 950) & (hm <= 1130))
        idxB = np.flatnonzero((hm >= 950) & (hm <= 1200))
        sigs = []
        # A: with the gap, ORB + VWAP, stop ORmid.  C: against the gap.
        for rule, side in (("A", gs), ("C", -gs)):
            if side < 0 and not ev.etb:
                continue
            for i in idx:
                if (side > 0 and C[i] > orh and C[i] > vw[i]) or (side < 0 and C[i] < orl and C[i] < vw[i]):
                    t = entry(i + 1, side, ormid, rule, "sig", i)
                    if t:
                        sigs.append(t)
                    break
        # B: failed fade, with the gap
        side = gs
        if side > 0 or ev.etb:
            armed = False
            for i in idxB:
                if not armed:
                    if (side > 0 and L[i] < orl and C[i] < vw[i]) or (side < 0 and H[i] > orh and C[i] > vw[i]):
                        armed = True
                    continue
                if (side > 0 and C[i] > vw[i]) or (side < 0 and C[i] < vw[i]):
                    seg = slice(np.searchsorted(hm, 950), i + 1)
                    stop = L[seg].min() if side > 0 else H[seg].max()
                    t = entry(i + 1, side, stop, "B", "sig", i)
                    if t:
                        sigs.append(t)
                    break
        out += sigs
        # RANDOM twin per signal: random entry minute 09:51..11:31, same stop distance
        for s in sigs:
            cand = np.flatnonzero((hm >= 951) & (hm <= 1131))
            j = int(rng.choice(cand))
            sd = s["side"]
            ssr = bool(sd < 0 and (ev.ssr_prev or ssr_cum[j - 1]))
            e = H[j] if ssr else O[j]
            risk = abs(s["e"] - s["stop"])
            stop = e - sd * risk
            w = walk(H, L, C, O, hm, j, sd, stop)
            if w:
                px, kd, xt = w
                r = float(cost_R(np.array([sd]), np.array([hm[j]]), np.array([e]), np.array([px]), np.array([kd]),
                                 np.array([risk]), np.array([1]), np.array([xt]))[0])
                out.append(dict(base, rule=s["rule"], kind="rand", side=sd, tod=int(hm[j]), e=e, stop=stop, px=px,
                                kd=kd, xt=xt, r=r, r_gross=sd * (px - e) / risk, ssr=ssr, risk_atr=risk / atr))
        # POPULATION: 09:51 open, stop ORmid, with the gap (AB) and against it (C)
        j951 = int(np.searchsorted(hm, 951))
        for rule, side in (("popAB", gs), ("popC", -gs)):
            if side < 0 and not ev.etb:
                continue
            t = entry(j951, side, ormid, rule, "pop", j951 - 1)
            if t:
                out.append(t)
    return out


def build(W):
    ev, _ = events()
    print("eligible events (pre-gap)", len(ev), flush=True)
    jobs = [(s, g) for s, g in ev.groupby("symbol")]
    rows = []
    with Pool(3) as p:
        for i, r in enumerate(p.imap_unordered(sym_job, jobs, chunksize=4)):
            rows += r
            if i % 100 == 0:
                print(i, len(rows), flush=True)
    T = pd.DataFrame(rows)
    no_locked(T.date)
    T.to_parquet(W / "trades.parquet")
    ev.to_parquet(W / "events.parquet")
    print("rows", len(T), T.groupby(["rule", "kind"]).size().to_dict())


# ------------------------------------------------------------------ scoring
FIT = lambda d: (d <= "2024-10-31") | ((d >= "2025-03-01") & (d <= "2025-09-30"))
SEASONS = [("Oct-24", "2024-09-16", "2024-10-31"), ("Apr-May-25", "2025-04-01", "2025-05-31"),
           ("Jul-Aug-25", "2025-07-01", "2025-08-31"), ("Oct-Nov-25", "2025-10-01", "2025-11-30"),
           ("Jan-Feb-26", "2026-01-15", "2026-02-28"), ("Apr-May-26", "2026-04-01", "2026-05-31"),
           ("Jul-Aug-26", "2026-07-01", "2026-08-31"), ("Oct-Nov-26", "2026-10-01", "2026-12-03")]


def st(t, nsess, col="r"):
    if not len(t):
        return {"n": 0}
    from mcf.analytics.robust import day_t
    day = t.groupby("date")[col].agg(["sum", "count", "mean"])
    tot = float(t[col].sum()); avg = float(t[col].mean())
    best = day["sum"].idxmax()
    top2 = day["sum"].nlargest(2).index
    rest = t[~t.date.isin(top2)]
    return {"n": int(len(t)), "per_session": round(len(t) / nsess, 3), "sessions_traded": int(len(day)),
            "win": round(float((t[col] > 0).mean()), 3), "avg_r": round(avg, 4),
            "avg_r_wo_best_day": round(float(t.loc[t.date != best, col].mean()), 4) if (t.date != best).any() else None,
            "best_day": best, "best_day_r": round(float(day["sum"].max()), 2),
            "best_day_share": round(float(day["sum"].max()) / tot, 3) if tot > 0 else None,
            "avg_r_wo_top2_days": round(float(rest[col].mean()), 4) if len(rest) else None,
            "day_t": round(float(day_t(day["mean"].tolist())), 2), "total_r": round(tot, 2),
            "total_r_per_session": round(tot / nsess, 4), "worst_day_r": round(float(day["sum"].min()), 2)}


def score(W):
    T = pd.read_parquet(W / "trades.parquet")
    no_locked(T.date)
    sess = [s for s in MOD.sessions("2024-09-16", END) if not (LOCK[0] <= s <= LOCK[1])]
    nF = sum(1 for s in sess if FIT(np.array([s]))[0]); nC = len(sess) - nF
    out = {"note": "Educational only - not financial advice. 2-year backtest (1-minute bars, ULT-28 cost chassis).",
           "sessions": {"fit": nF, "check": nC}, "configs_counted": 6, "lineage_n": 292,
           "t_bar_lineage": round(float(np.sqrt(2 * np.log(292))), 2)}
    res = {}
    for rule in ("A", "B", "C"):
        for side, nm in ((1, "long"), (-1, "short")):
            k = f"{rule}-{nm}"
            s = T[(T.rule == rule) & (T.kind == "sig") & (T.side == side)]
            rd = T[(T.rule == rule) & (T.kind == "rand") & (T.side == side)]
            f, c = FIT(s.date.to_numpy()), ~FIT(s.date.to_numpy())
            fr, cr = FIT(rd.date.to_numpy()), ~FIT(rd.date.to_numpy())
            o = {"pooled": st(s, nF + nC), "fit": st(s[f], nF), "check": st(s[c], nC),
                 "gross_pooled_avg_r": round(float(s.r_gross.mean()), 4) if len(s) else None,
                 "random": {"pooled": round(float(rd.r.mean()), 4) if len(rd) else None,
                            "fit": round(float(rd[fr].r.mean()), 4) if fr.any() else None,
                            "check": round(float(rd[cr].r.mean()), 4) if cr.any() else None},
                 "stop_share": round(float((s.kd == 1).mean()), 3) if len(s) else None,
                 "median_risk_atr": round(float(s.risk_atr.median()), 3) if len(s) else None,
                 "max_per_session": int(s.groupby("date").size().max()) if len(s) else 0,
                 "by_season": {nm_: st(s[s.date.between(a, b)], 1) for nm_, a, b in SEASONS}}
            if side < 0 and len(s):
                o["ssr"] = {"ssr_active": st(s[s.ssr], nF + nC), "no_ssr": st(s[~s.ssr], nF + nC)}
            o["signal_minus_random"] = {h: (round(o[h]["avg_r"] - o["random"][h], 4)
                                            if o[h].get("n") and o["random"][h] is not None else None)
                                        for h in ("pooled", "fit", "check")}
            p, F, Cc = o["pooled"], o["fit"], o["check"]
            smr = o["signal_minus_random"]
            edge = bool(p.get("n", 0) >= 60 and p["avg_r"] > 0 and F.get("avg_r", -1) > 0 and Cc.get("avg_r", -1) > 0
                        and (p["avg_r_wo_best_day"] or -1) > 0 and (p["best_day_share"] or 9) < 0.5
                        and p["day_t"] >= 1.5 and (smr["fit"] or -1) > 0 and (smr["check"] or -1) > 0)
            std = bool(p.get("n", 0) and Cc.get("n", 0) >= 20 and p["avg_r"] >= -0.0383 and Cc["avg_r"] >= -0.0464
                       and (p["avg_r_wo_best_day"] or -9) >= -0.0674 and (Cc["avg_r_wo_best_day"] or -9) >= -0.0781
                       and p["total_r_per_session"] >= -0.4862 and Cc["total_r_per_session"] >= -0.5218)
            bad = bool(p.get("n", 0) and ((p["avg_r"] <= -0.05 and p["day_t"] <= -2) or
                                           (F.get("avg_r", 0) < -0.03 and Cc.get("avg_r", 0) < -0.03)))
            o["verdict"] = {"EDGE": edge, "meets_top10_standard_T1_only": std, "really_bad": bad}
            res[k] = o
            print(k, p.get("n"), p.get("avg_r"), p.get("avg_r_wo_best_day"), p.get("day_t"), "fit", F.get("avg_r"),
                  "chk", Cc.get("avg_r"), "rand", o["random"]["pooled"], "gross", o["gross_pooled_avg_r"], o["verdict"], flush=True)
    out["configs"] = res
    pops = {}
    for rule in ("popAB", "popC"):
        for side, nm in ((1, "long"), (-1, "short")):
            s = T[(T.rule == rule) & (T.side == side)]
            pops[f"{rule}-{nm}"] = {"pooled": st(s, nF + nC), "fit": st(s[FIT(s.date.to_numpy())], nF),
                                    "check": st(s[~FIT(s.date.to_numpy())], nC)}
    out["population_controls"] = pops
    (W / "scores.json").write_text(json.dumps(out, indent=1, default=str))
    T[T.kind == "sig"][["rule", "side", "symbol", "date", "tod", "gap", "e", "stop", "px", "kd", "xt", "r", "r_gross", "ssr",
                        "risk_atr"]].to_csv(HERE / "signal_trades.csv.gz", index=False)


if __name__ == "__main__":
    W = Path(sys.argv[1]); W.mkdir(parents=True, exist_ok=True)
    {"build": build, "score": score}[sys.argv[2]](W)
