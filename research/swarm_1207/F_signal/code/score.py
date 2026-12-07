"""Lane F scoring: single cells (504 x 2 outcomes), layers, likelihood models. Pre-registered in ../PREREG.md.
Educational only - not financial advice."""
import json, math, sys, time
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
LANE = HERE.parent
sys.path.insert(0, str(HERE.parents[1] / "harness"))
import swarmlib as S  # noqa
SCR = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/swarm/F_signal")
WINS = ["T3", "T2", "X", "LIVE"]
N_TRIED = 1671
CONT = {  # feature: (family, plain name, mechanism)
    "day_a": ("F02", "move from today's open in the trade's direction (ATR)", "a stock already running with the trade has momentum / less fuel left"),
    "gap_a": ("F03", "opening gap in the trade's direction (ATR)", "gap fills vs gap-and-go change follow-through"),
    "vwap_a": ("F04", "distance from VWAP in the trade's direction (ATR)", "stretched from VWAP = mean-reversion pull against the trade"),
    "or_a": ("F05", "place vs the 09:30-10:00 range in the trade's direction (range widths from its middle)", "breakouts beyond the opening range vs inside-range chop"),
    "pos_a": ("F06", "place in today's range in the trade's direction (0 = far side, 1 = trade-side end)", "entering at the far end of the range in the trade's direction vs the near end"),
    "m_with": ("F07", "minutes since the day's extreme in the trade's direction", "a fresh extreme with the trade = live momentum"),
    "m_against": ("F07", "minutes since the day's extreme against the trade", "a fresh opposite extreme = the trade fights fresh pressure"),
    "mom30_a": ("F08", "last-30-min move in the trade's direction (ATR)", "short-term thrust behind or against the entry"),
    "rvol": ("F09", "volume so far vs its 10-day norm at the same minute", "busy names move further"),
    "atrp": ("F10", "ATR as % of price", "low-ATR names cannot pay their costs"),
    "rng_atr": ("F11", "today's range so far / ATR", "a day that already used its range has less left"),
    "adv20": ("F13", "20-day average dollar volume", "thin names = worse fills, more noise"),
    "stop_atr": ("F14", "stop distance / ATR", "tight stops get hit by noise; wide stops are hard to reach 1R"),
    "spy_a": ("F15", "SPY move from its open in the trade's direction (%)", "trades with the index tide vs against it"),
    "spy30_a": ("F16", "SPY last-30-min move in the trade's direction (%)", "short-term index thrust"),
    "sec_a": ("F17", "sector ETF move from its open in the trade's direction (%)", "sector tide"),
    "rel_a": ("F17", "stock minus SPY from the open in the trade's direction (ATR)", "idiosyncratic strength"),
    "crowd_all": ("F18", "signals from ALL setups earlier today", "a flood of signals = one market-wide bet, correlated losers"),
    "form_r": ("F19", "setup's average final R over its prior 5 traded sessions", "setup regimes persist (hot/cold hands) - or not"),
    "form_hit": ("F19", "setup's 1R-first rate over its prior 5 traded sessions", "setup regimes persist (hot/cold hands) - or not"),
    "pd_a": ("F21", "prior-day move in the trade's direction (ATR)", "yesterday's direction continues or reverses"),
}
CAT = {  # feature: (family, name, mechanism, [(label, lo, hi)])  lo <= x < hi
    "k": ("F01", "minutes since 09:30", "early tape is noisy and costlier; late signals have less room to reach 1R",
          [("0-30", 0, 30), ("30-60", 30, 60), ("60-120", 60, 120), ("120-240", 120, 240), ("240+", 240, 999)]),
    "entry": ("F12", "entry price ($)", "cents-based costs and tick size",
              [("<10", 0, 10), ("10-20", 10, 20), ("20-50", 20, 50), ("50-100", 50, 100), ("100-250", 100, 250), ("250+", 250, 1e9)]),
    "crowd_setup": ("F18", "earlier signals of the same setup today", "a flood of one setup's signals = one correlated bet",
                    [("0", 0, 1), ("1", 1, 2), ("2-4", 2, 5), ("5+", 5, 1e9)]),
    "sym_prior": ("F20", "earlier signals on the same symbol today (any setup)", "names that already triggered repeat / revert",
                  [("0", 0, 1), ("1", 1, 2), ("2+", 2, 1e9)]),
    "sym_last": ("F20", "latest closed earlier signal on the symbol within 5 sessions (1 win, -1 loss, 0 none)", "names that just paid or just stopped out repeat / revert",
                 [("loss", -1.5, -0.5), ("none", -0.5, 0.5), ("win", 0.5, 1.5)]),
}
OUTC = {"hit1R": "hit1R", "win": "win", "dir1R": "dir1R"}


def derive(T):
    T = T.copy()
    T["win"] = np.where(T.r8.notna(), (T.r8 > 0).astype(float), np.nan)
    T["dir1R"] = np.where(T.first1R == 1, 1.0, np.where(T.first1R == -1, 0.0, np.nan))
    T["k"] = T.k.astype(int)
    dates = np.sort(T.date.unique()); drank = pd.Series(np.arange(len(dates)), index=dates)
    T["dr"] = T.date.map(drank).to_numpy()
    T = T.sort_values(["date", "k"], kind="mergesort").reset_index(drop=True)
    # crowding: signals strictly earlier (minute) today
    T["crowd_all"] = T.groupby("date").k.rank(method="min") - 1
    T["crowd_setup"] = T.groupby(["date", "setup"]).k.rank(method="min") - 1
    T["sym_prior"] = T.groupby(["date", "symbol"]).k.rank(method="min") - 1
    # setup form: prior 5 traded sessions (strictly earlier dates)
    g = T.groupby(["setup", "date"]).agg(r=("r8", "sum"), n=("r8", "size"), h=("hit1R", "sum"), hn=("hit1R", "count")).reset_index()
    g = g.sort_values(["setup", "date"])
    rs = g.groupby("setup")[["r", "n", "h", "hn"]].transform(lambda s: s.shift(1).rolling(5, min_periods=1).sum())
    g["form_r"] = rs.r / rs.n; g["form_hit"] = rs.h / rs.hn
    T = T.merge(g[["setup", "date", "form_r", "form_hit"]], on=["setup", "date"], how="left")
    # symbol last closed outcome within 5 sessions (closed before this signal's minute when same day)
    T["sym_last"] = 0.0
    T = T.sort_values(["symbol", "date", "k"], kind="mergesort").reset_index(drop=True)
    sy = T.symbol.to_numpy(); dr = T.dr.to_numpy(); k = T.k.to_numpy(); xk = T.xk.to_numpy(float); w = T.win.to_numpy()
    out = np.zeros(len(T))
    start = 0
    for s_, idx in T.groupby("symbol", sort=False).indices.items():
        idx = np.asarray(idx)
        for jpos, j in enumerate(idx):
            best = None
            for q in idx[max(0, jpos - 60):jpos][::-1]:
                if dr[j] - dr[q] > 5:
                    break
                if dr[q] < dr[j] or (xk[q] < k[j]):
                    best = q; break
            if best is not None and not np.isnan(w[best]):
                out[j] = 1.0 if w[best] > 0 else -1.0
    T["sym_last"] = out
    return T


def universe(T):
    return (T.entry >= 5) & T.atr.notna() & (T.adv20.fillna(0) >= 2e6) & (T.atrp >= 0.003) & (T.atrp <= 0.25) & T.hit1R.notna()


def load():
    D = {}
    for w in WINS:
        p = SCR / f"sig_{w}.parquet"
        if not p.exists():
            continue
        T = derive(pd.read_parquet(p))
        T = T[universe(T)].reset_index(drop=True)
        for o in OUTC:
            sb = T.groupby("setup")[o].transform("mean")
            T[f"res_{o}"] = T[o] - sb
            T[f"base_{o}"] = sb
            T[f"dres_{o}"] = T.groupby("date")[f"res_{o}"].transform("mean")
        T["base_r8"] = T.groupby("setup").r8.transform("mean")
        D[w] = T
    return D


def rstats(ev):
    r = ev.r8.to_numpy(float); d = ev.date.to_numpy()
    rd = pd.Series(r).groupby(d).sum(); tot = float(rd.sum())
    zr, _ = S.day_z(r, d)
    top2 = rd.nlargest(2).index; kt = ~np.isin(d, top2)
    bd = rd.idxmax() if len(rd) else None
    return {"avg": round(float(r.mean()), 4), "total": round(tot, 1), "day_t": round(zr, 2),
            "avg_wo_best_day": round(float(r[d != bd].mean()), 4) if len(rd) > 1 else None,
            "avg_wo_top2_days": round(float(r[kt].mean()), 4) if kt.any() else None,
            "best_day_share": round(float(rd.max()) / tot, 3) if tot > 0 else None,
            "stopped_share": round(float((ev.kname == "stop").mean()), 3),
            "lift_vs_setup_avg": round(float((ev.r8 - ev.base_r8).mean()), 4),
            "liveL_avg": round(float(ev.rl.mean()), 4) if "rl" in ev else None,
            "basis": "trade's own setup exits; LR8 research basis (bench10 add_r / mcf.costs with_cost_r for live)"}


def cell(T, m, o, full=True):
    ev = T[m]
    ev = ev[ev[o].notna()]
    res = {"n": int(len(ev)), "days": int(ev.date.nunique())}
    if len(ev) < 5:
        return res
    hit = float(ev[o].mean()); base = float(ev[f"base_{o}"].mean())
    e = ev[f"res_{o}"] - ev[f"dres_{o}"]
    z, _ = S.day_z(e.to_numpy(), ev.date.to_numpy())
    res.update({"base": round(base, 4), "hit": round(hit, 4), "lift": round(hit - base, 4), "lift_dm": round(float(e.mean()), 4),
                "z_dm": round(z, 2), "pooled_base": round(float(T[o].mean()), 4),
                "first_touch": {"plus1R_first": round(float((ev.first1R == 1).mean()), 4), "minus1R_first": round(float((ev.first1R == -1).mean()), 4),
                                "neither": round(float((ev.first1R == 0).mean()), 4), "same_minute": round(float((ev.first1R == 2).mean()), 4)}})
    if not full:
        return res
    fa = ev.f_rod_atr.to_numpy(float)
    win = fa[fa > 0]; los = fa[fa <= 0]
    res.update({"mean_atr": round(float(np.nanmean(fa)), 4), "median_atr": round(float(np.nanmedian(fa)), 4),
                "mean_pct": round(float(np.nanmean(fa * ev.atrp)) * 100, 3), "median_pct": round(float(np.nanmedian(fa * ev.atrp)) * 100, 3),
                "avg_win_atr": round(float(win.mean()), 3) if len(win) else None, "avg_loss_atr": round(float(los.mean()), 3) if len(los) else None,
                "stock_r": rstats(ev)})
    try:
        res["options"] = S.options_view(ev.assign(f_rod_atr=fa), 1, "rod")
        res["options"]["note"] += "; move = side-signed entry -> 15:55 close"
    except Exception as ex:  # noqa
        res["options"] = {"note": f"n/a ({ex})"}
    return res


def live_check(L, ref):
    return bool(L.get("n", 0) >= 100 and np.sign(L.get("lift", 0)) == ref and L.get("lift", 0) * ref >= 0.05)


def per_setup(T, m):
    a = T.assign(_in=m)
    g = a.groupby("setup")
    rows = []
    for s, x in g:
        xi = x[x._in]
        if len(xi) >= 10:
            rows.append(xi.r8.mean() - x.r8.mean())
    rows = np.array(rows)
    if not len(rows):
        return {"setups": 0}
    return {"setups": int(len(rows)), "improve": int((rows > 0).sum()), "worse": int((rows <= 0).sum()),
            "mean_gain": round(float(rows[rows > 0].mean()), 4) if (rows > 0).any() else None,
            "mean_loss": round(float(rows[rows <= 0].mean()), 4) if (rows <= 0).any() else None}


SCOPES = {"all": None, "long": 1, "short": -1}


def single_cells(T3):
    """list of (pid, family, feature, desc, mech, fn(T)->mask). Thresholds fixed on T3."""
    out = []
    for f, (fam, name, mech) in CONT.items():
        x = T3[f].dropna()
        q = {p: float(x.quantile(p / 100)) for p in (10, 20, 40, 60, 80, 90)}
        b = [("Q1", -np.inf, q[20]), ("Q2", q[20], q[40]), ("Q3", q[40], q[60]), ("Q4", q[60], q[80]), ("Q5", q[80], np.inf),
             ("D1", -np.inf, q[10]), ("D10", q[90], np.inf)]
        for lab, lo, hi in b:
            out.append((fam, f, lab, f"{name} in [{lo:.4g}, {hi:.4g})", mech, lo, hi))
    for f, (fam, name, mech, bins) in CAT.items():
        for lab, lo, hi in bins:
            out.append((fam, f, lab, f"{name} = {lab}", mech, lo, hi))
    return out


def mask(T, f, lo, hi, scope):
    m = (T[f] >= lo) & (T[f] < hi)
    if SCOPES[scope] is not None:
        m &= T.side == SCOPES[scope]
    return m.to_numpy()


def record(pid, fam, desc, mech, o, wins, extra=None):
    w3 = {k: v for k, v in wins.items() if k in ("T3", "T2", "X")}
    rec = {"lane": "F_signal", "pattern_id": pid, "family": fam, "desc": desc, "side": 1, "horizon": "rod",
           "outcome": o, "tods": [], "n_tried_lane": N_TRIED, "mechanism": mech, "windows": wins,
           "ts": pd.Timestamp.utcnow().strftime("%Y-%m-%dT%H:%MZ"), "disclaimer": "Educational only - not financial advice."}
    # direction: a cell can mark signals that win MORE often ("higher") or LESS often ("lower", a skip candidate).
    # The harness classify() only passes positive T3 z, so "lower" cells are classified on the mirrored outcome
    # (miss instead of hit: hit -> 1-hit, base -> 1-base, lift/z negated). Stored windows stay in win-rate terms.
    sg = -1 if (wins.get("T3", {}).get("z_dm") or 0) < 0 else 1
    if sg < 0:
        def fl(w):
            w = dict(w)
            for k in ("hit", "base"):
                if w.get(k) is not None: w[k] = 1 - w[k]
            for k in ("lift", "lift_dm", "z_dm"):
                if w.get(k) is not None: w[k] = -w[k]
            return w
        w3 = {k: fl(v) for k, v in w3.items()}
    rec.update(S.classify(w3, N_TRIED))
    rec["direction"] = "higher" if sg > 0 else "lower"
    rec["headline_hit_X"] = wins.get("X", {}).get("hit")
    rec["high_confidence"] = bool(sg > 0 and rec["high_confidence"])
    rec["live_check"] = live_check(wins.get("LIVE", {}), sg)
    rec["unit"] = ("event = one MCF setup signal (58-setup roster bench replay on T3/T2/X; live paper trades on LIVE); "
                   "side = the signal's own side; base = setup-matched rate; hit1R = +1R touched before -1R by 15:55; "
                   "win = final R after LR8 costs > 0")
    if extra:
        rec.update(extra)
    return rec


def run():
    t0 = time.time()
    D = load()
    print({w: len(t) for w, t in D.items()}, round(time.time() - t0), flush=True)
    out = []
    cells = single_cells(D["T3"])
    for scope in SCOPES:
        for fam, f, lab, desc, mech, lo, hi in cells:
            for o in OUTC:
                wins = {w: cell(T, mask(T, f, lo, hi, scope), o) for w, T in D.items()}
                pid = f"{scope}|{f}|{lab}|{o}"
                rec = record(pid, fam, f"[{scope} signals] {desc}", mech, o, wins,
                             {"params": {"feature": f, "cell": lab, "lo": lo, "hi": hi, "scope": scope}})
                if rec["verdict"] != "NOISE" or rec["t3_pass"]:
                    rec["per_setup"] = {w: per_setup(T, mask(T, f, lo, hi, scope)) for w, T in D.items()}
                out.append(rec)
    print("singles", len(out), round(time.time() - t0), flush=True)
    # ---- layers
    sing = [r for r in out if r["outcome"] == "hit1R" and r["windows"]["T3"].get("n", 0) >= 100]
    sing.sort(key=lambda r: -abs(r["windows"]["T3"].get("z_dm") or 0))
    top, seen = [], set()
    for r in sing:
        if r["params"]["feature"] in seen:
            continue
        top.append(r); seen.add(r["params"]["feature"])
        if len(top) == 10:
            break
    print("top10", [(r["pattern_id"], r["windows"]["T3"]["z_dm"]) for r in top], flush=True)

    def tm(T, r):
        p = r["params"]; return mask(T, p["feature"], p["lo"], p["hi"], p["scope"])
    for i in range(len(top)):
        for j in range(i + 1, len(top)):
            a, b = top[i], top[j]
            for o in OUTC:
                wins = {w: cell(T, tm(T, a) & tm(T, b), o) for w, T in D.items()}
                rec = record(f"L1|{a['pattern_id'].rsplit('|',1)[0]}&{b['pattern_id'].rsplit('|',1)[0]}|{o}", "L1",
                             f"{a['desc']} AND {b['desc']}", f"{a['mechanism']} + {b['mechanism']}", o, wins,
                             {"layers": [a["pattern_id"], b["pattern_id"]]})
                if rec["verdict"] != "NOISE" or rec["t3_pass"]:
                    rec["per_setup"] = {w: per_setup(T, tm(T, a) & tm(T, b)) for w, T in D.items()}
                out.append(rec)
    pos = [r for r in top if (r["windows"]["T3"].get("z_dm") or 0) > 0]
    for w, T in D.items():
        T["_stack"] = sum(tm(T, r).astype(int) for r in pos) if pos else 0
    for lab, lo, hi in (("0", 0, 1), ("1", 1, 2), ("2", 2, 3), ("3+", 3, 99)):
        for o in OUTC:
            wins = {w: cell(T, ((T["_stack"] >= lo) & (T["_stack"] < hi)).to_numpy(), o) for w, T in D.items()}
            out.append(record(f"L2|stack={lab}|{o}", "L2", f"signal meets {lab} of the {len(pos)} positive top-10 T3 cells",
                              "several independent favourable conditions at once", o, wins, {"layers": [r["pattern_id"] for r in pos]}))
    print("layers done", len(out), round(time.time() - t0), flush=True)
    # ---- likelihood models
    mods = models(D)
    for mname, (pred, cuts) in mods.items():
        for cut, q in (("top20", 0.8), ("top10", 0.9)):
            thr = float(np.quantile(pred["T3"], q))
            for o in OUTC:
                wins = {w: cell(T, pred[w] >= thr, o) for w, T in D.items()}
                rec = record(f"M|{mname}|{cut}|{o}", "SCORE", f"likelihood score {mname} in its T3 {cut} (p >= {thr:.3f})",
                             "combines all point-in-time families into one fitted probability (fit on T3 only)", o, wins,
                             {"calibration": cuts, "per_setup": {w: per_setup(T, pred[w] >= thr) for w, T in D.items()}})
                out.append(rec)
    n = len(out)
    print("total configs scored", n, round(time.time() - t0), flush=True)
    lib = LANE / "library.jsonl"
    if lib.exists():
        lib.unlink()
    for r in out:
        r["n_tried_lane"] = N_TRIED
        S.write_result(r, lib)
    json.dump({"n_scored": n, "n_tried": N_TRIED, "top10": [r["pattern_id"] for r in top]}, open(SCR / "run_meta.json", "w"))
    return out


MF = ["k", "entry", "atrp", "adv20", "gap_a", "day_a", "vwap_a", "or_a", "pos_a", "m_with", "m_against", "mom30_a", "rvol",
      "rng_atr", "stop_atr", "pd_a", "spy_a", "spy30_a", "sec_a", "rel_a", "crowd_setup", "crowd_all", "form_r", "form_hit",
      "sym_prior", "sym_last", "side"]


def design(T, ref=None):
    X = T[MF].astype(float).copy()
    for c in ("entry", "adv20", "rvol"):
        X[c] = np.log(X[c].clip(lower=1e-6))
    if ref is None:
        ref = {c: (X[c].quantile(0.01), X[c].quantile(0.99)) for c in MF}
    for c in MF:
        X[c] = X[c].clip(*ref[c])
    return X, ref


def models(D):
    from sklearn.linear_model import LogisticRegression
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.metrics import roc_auc_score
    X3, ref = design(D["T3"]); y3 = D["T3"].hit1R.to_numpy(int)
    mu = X3.mean(); sd = X3.std().replace(0, 1)
    def lin(X):
        Z = ((X - mu) / sd)
        miss = X[["or_a", "sec_a", "form_r", "form_hit", "mom30_a"]].isna().astype(float).add_suffix("_na")
        return pd.concat([Z.fillna(0), miss], axis=1).to_numpy()
    lr = LogisticRegression(C=0.1, max_iter=2000).fit(lin(X3), y3)
    gb = HistGradientBoostingClassifier(max_depth=3, max_iter=200, learning_rate=0.05, min_samples_leaf=200, random_state=7).fit(X3.to_numpy(), y3)
    res = {}
    for name, f in (("M1-logistic", lambda X: lr.predict_proba(lin(X))[:, 1]), ("M2-gbm", lambda X: gb.predict_proba(X.to_numpy())[:, 1])):
        pred, cal = {}, {}
        for w, T in D.items():
            X, _ = design(T, ref); p = f(X); pred[w] = p
            y = T.hit1R.to_numpy(int)
            dec = pd.qcut(pd.Series(p).rank(method="first"), 10, labels=False)
            tab = pd.DataFrame({"p": p, "y": y, "r8": T.r8.to_numpy(), "d": dec}).groupby("d").agg(pred=("p", "mean"), actual=("y", "mean"), avg_r8=("r8", "mean"), n=("y", "size"))
            cal[w] = {"auc": round(float(roc_auc_score(y, p)), 4), "brier": round(float(np.mean((p - y) ** 2)), 4),
                      "base_rate": round(float(y.mean()), 4), "mean_pred": round(float(p.mean()), 4),
                      "deciles": [{k: (round(float(v), 4) if k != "n" else int(v)) for k, v in r.items()} for _, r in tab.iterrows()]}
        res[name] = (pred, cal)
        print(name, {w: (cal[w]["auc"], cal[w]["base_rate"], cal[w]["mean_pred"]) for w in cal}, flush=True)
    if hasattr(lr, "coef_"):
        names = MF + ["or_a_na", "sec_a_na", "form_r_na", "form_hit_na", "mom30_a_na"]
        json.dump(dict(zip(names, [round(float(c), 4) for c in lr.coef_[0]])), open(SCR / "lr_coef.json", "w"), indent=1)
    return res


if __name__ == "__main__":
    run()
