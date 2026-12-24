"""T4: score the pre-registered arms on TEST (once, all arms together). fastval scorer, scope all, unrounded pooled match / extra.
Main cover = setup-sessions FASTSIG can run (PREREG population); second cover counts the live lots of the non-runnable setups as missed.
usage: score_test_arms.py  -> ../test_scores.json, ../test_daily.csv, <scratch>/t4_lots/<arm>_{lots,signals}.csv.gz
Educational only - not financial advice."""
import glob, json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
import ka_score as K
import score_method as SM
S = K.ENG.parent; H = Path(__file__).resolve().parents[1]; R = K.ENG / "roots/cap"; LO = S / "t4_lots"; LO.mkdir(exist_ok=True)
DAYS = sorted(K.TEST); FRESH = DAYS[2:]
ARMS = sys.argv[1].split(",") if len(sys.argv) > 1 else ["K0", "K1", "K2", "LEAK", "LEAKSIP", "K3a", "K3b"]
OUTN = sys.argv[2] if len(sys.argv) > 2 else "test_scores"
WIN = {"TEST": DAYS, "TEST-FRESH": FRESH, "TEST w/o 12-02": DAYS[1:], **{d: [d] for d in DAYS}, **{f"LOO w/o {d}": [x for x in DAYS if x != d] for d in DAYS[1:]}}
KEEP = ("live_trades", "pred_trades", "matched", "match", "extra", "r_bias", "r_bias_ci", "trade_r_corr", "level_bias_trade_weighted", "setup_n", "setup_pearson", "setup_sign_agree")


def anchors():
    """polls that carry a quoted row, per (account, second) -> set of families"""
    A = {}
    for f in glob.glob(str(R / "2026-12-*/quotes/*.jsonl")):
        a = Path(f).stem
        if a == "graveyard": continue
        for l in open(f):
            x = json.loads(l)
            if x.get("bid") and x.get("ask") and x["bid"] > 0 and x["ask"] >= x["bid"] and x.get("qts"):
                A.setdefault((a, pd.Timestamp(x["t"]).tz_convert("UTC").floor("s")), set()).add(K.root(x["strat"]))
    return A


_PL, _PE = {}, {}


def _grp(x):
    x = x.assign(t=pd.to_datetime(x.ts, utc=True, format="ISO8601")).sort_values("t"); return {str(k): list(g.t) for k, g in x.groupby("symbol")}


def POLL_L(a, d, s):
    if (a, d) not in _PL:
        _PL[a, d] = K.journal(R / d)[1].pipe(lambda x: x[x.account == a])
    if (a, d, s) not in _PL: _PL[a, d, s] = _grp(_PL[a, d][_PL[a, d].strategy == s])
    return _PL[a, d, s]


def POLL_E(runs, a, d, s):
    k = (runs.name, a, d, s)
    if k not in _PE: _PE[k] = _grp(pd.read_csv(runs / a / d / f"{s}.signals.csv.gz", keep_default_na=False, na_values=[""], dtype={"symbol": str}))
    return _PE[k]


def tci(d):
    d = np.array(d, float); n = len(d); se = d.std(ddof=1) / n ** .5; t = stats.t.ppf(.975, n - 1)
    return [float(d.mean()), float(d.mean() - t * se), float(d.mean() + t * se)]


def main():
    tasks = [tuple(x) for x in json.load(open(H / "data/tasks_test.json"))]; A = anchors()
    out = {"note": "Educational only - not financial advice. FASTSIG-KA / FASTSIG-LEAK vs Live (run 1), LR8, fastval scorer, scope all.", "arms": {}}; rows = []
    for arm in ARMS:
        runs = K.ENG / f"runs/test_{arm}"; errs = [json.loads(l) for l in open(runs / "errors.jsonl")]
        assert all("not a lab setup" in e["error"] for e in errs), [e["error"] for e in errs if "not a lab" not in e["error"]][:3]
        ok = [t for t in tasks if (runs / t[1] / t[2] / f"{t[0]}.stats.json").exists()]; assert len(ok) + len(errs) == len(tasks)
        o, P, L, mk, ps = K.run(str(runs), str(R), ok, allow_test=True)
        oa, Pa, La, _, _ = K.run(str(runs), str(R), tasks, allow_test=True)
        nm = sorted({t[0] for t in ok}); nma = sorted({t[0] for t in tasks}); acc = sorted({t[1] for t in tasks}); r = {"setup_sessions": len(ok), "not_runnable": len(errs), "windows": {}, "windows_nonrunnable_as_missed": {}}
        for w, ds in WIN.items():
            cov = pd.DataFrame([(a, d) for a in acc for d in ds], columns=["account", "date"])
            m = K.lots(P, L, nm, cov); x = {k: m.get(k) for k in KEEP}; x["match_minus_extra"] = x["match"] - x["extra"]
            x["avg_r_live"], x["avg_r_engine"] = float(L[L.date.isin(ds)].r.mean()), float(P[P.date.isin(ds)].r.mean())
            x["total_r_live"], x["total_r_engine"] = float(L[L.date.isin(ds)].r.sum()), float(P[P.date.isin(ds)].r.sum())
            r["windows"][w] = x; m = K.lots(Pa, La, nma, cov); r["windows_nonrunnable_as_missed"][w] = {k: m.get(k) for k in KEEP[:5]}
        sg = lambda ds: {k: v for k, v in K.sig_identity(*[mk_[mk_.date.isin(ds)] for mk_ in SIG(mk)])[0].items()}
        r["signals"] = {w: sg(ds) for w, ds in WIN.items() if not w.startswith("LOO")}
        # all-trade R bias with a session-t interval (daily mean engine - daily mean live)
        r["all_trade_bias_daily_t"] = tci([P[P.date == d].r.mean() - L[L.date == d].r.mean() for d in DAYS])
        # lots table
        P = P.reset_index(drop=True); L = L.reset_index(drop=True); P["entry_utc"] = SM._utc(P.entry_time); L["entry_utc"] = SM._utc(L.entry_time)
        pr = SM._match(L, P); li, pi = dict(pr), {b: a for a, b in pr}; assert len(pr) == r["windows"]["TEST"]["matched"]
        T = []
        f = lambda x, p: {f"{k}_{p}": x[k] for k in ("side", "signal_time", "entry_time", "r")}
        for i, x in L.iterrows():
            y = P.loc[li[i]] if i in li else None
            T.append({"arm": arm, "status": "matched" if y is not None else "missing", **{k: x[k] for k in ("account", "date", "setup", "symbol")}, **f(x, "live"), "exit_live": x.exit_reason, **(f(y, "eng") if y is not None else {}), "kind_eng": y.kind if y is not None else None})
        for j, y in P.iterrows():
            if j not in pi: T.append({"arm": arm, "status": "extra", **{k: y[k] for k in ("account", "date", "setup", "symbol")}, **f(y, "eng"), "kind_eng": y.kind})
        T = pd.DataFrame(T); st = []          # decision poll of the lot: last signal row of setup+symbol at or before the order (live rows for live lots, engine rows for extras)
        for x in T.itertuples():
            e = x.status == "extra"; q = (POLL_E(runs, x.account, x.date, x.setup) if e else POLL_L(x.account, x.date, x.setup)).get(x.symbol, [])
            lim = pd.Timestamp(str(x.signal_time_eng if e else x.signal_time_live)).tz_convert("UTC") + pd.Timedelta(seconds=1)
            q = [t for t in q if t <= lim and lim - t < pd.Timedelta(seconds=300)]; st.append(q[-1].floor("s") if q else None)
        r["lots_without_poll"] = sum(t is None for t in st); T["poll_utc"] = st
        T["anchored"] = [bool(A.get((a, t), set()) - {K.root(s)}) for a, t, s in zip(T.account, st, T.setup)]
        T.to_csv(LO / f"{arm}_lots.csv.gz", index=False); mk.to_csv(LO / f"{arm}_signals.csv.gz", index=False)
        for q, g in T.groupby("anchored"):
            c = g.status.value_counts(); nl = c.get("matched", 0) + c.get("missing", 0)
            r.setdefault("by_anchor", {})["anchored" if q else "fallback"] = {"live": int(nl), "share_of_live": nl / len(L), "match": c.get("matched", 0) / nl, "extra": c.get("extra", 0) / nl}
        ks = {}
        for t in ok:
            q = json.loads((runs / t[1] / t[2] / f"{t[0]}.stats.json").read_text()); r["cpu_s"] = r.get("cpu_s", 0) + q.get("cpu", 0)
            for k, v in (q.get("ka_quotes") or {}).items():
                if isinstance(v, (int, float)): ks[k] = ks.get(k, 0) + v
        r["quote_use"] = ks; r["per_setup"] = ps; out["arms"][arm] = r
        for d in DAYS: rows.append({"arm": arm, "date": d, **{k: r["windows"][d][k] for k in ("live_trades", "pred_trades", "matched", "match", "extra", "match_minus_extra", "r_bias", "avg_r_live", "avg_r_engine")}})
    W = {a: v["windows"] for a, v in out["arms"].items()}; out["compare"] = {}
    for a, b in (("K1", "K0"), ("K2", "K0"), ("K2", "K1"), ("K3a", "K0"), ("K3b", "K0"), ("K3a", "K2"), ("K3b", "K3a"), ("LEAK", "K2"), ("LEAKSIP", "K2")):
        if a in W and b in W:
            g = lambda w: 100 * (W[a][w]["match_minus_extra"] - W[b][w]["match_minus_extra"]); dd = [g(d) for d in DAYS]
            out["compare"][f"{a}-{b}"] = {"TEST": g("TEST"), "FRESH": g("TEST-FRESH"), "w/o 12-02": g("TEST w/o 12-02"), "daily": dd, "days_better": sum(x > 0 for x in dd), "mean_t_ci": tci(dd), "LOO": {w: g(w) for w in WIN if w.startswith("LOO") or w == "TEST w/o 12-02"}}
    (H / f"{OUTN}.json").write_text(json.dumps(out, indent=1, default=float)); pd.DataFrame(rows).round(5).to_csv(H / f"{OUTN.replace('scores', 'daily')}.csv", index=False)
    for a, w in W.items():
        for k in WIN: x = w[k]; print(f"{a:8s}{k:18s} live {x['live_trades']} eng {x['pred_trades']} hit {x['matched']} match {100*x['match']:.2f} extra {100*x['extra']:.2f} m-e {100*x['match_minus_extra']:.2f} bias {x['r_bias']:.4f} all {x['level_bias_trade_weighted']:.4f} n {x['setup_n']} rho {x['setup_pearson']:.3f} sign {x['setup_sign_agree']:.3f}")
    print(json.dumps(out["compare"], indent=0))


def SIG(mk):
    """split the merged signal-key table back into (engine, live) tables for sub-windows"""
    e = mk[mk._merge != "left_only"].rename(columns={"cls_e": "cls"})[K.KEY + ["cls"]]; l = mk[mk._merge != "right_only"].rename(columns={"cls_l": "cls"})[K.KEY + ["cls"]]
    return e, l


if __name__ == "__main__":
    main()
