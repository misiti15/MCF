"""B23 step 3: frozen inputs, eligibility, matched recent-IPO controls and placebo windows. NO requests, NO minute bar, NO return on or
around any lock-up day is computed, stored or printed: only daily bars dated D-11 or earlier feed the numbers; the one thing read
after D-11 is the corporate-action FLAG (raw vs split-adjusted daily return differ), kept as a session offset only.

  python s3_match.py inputs    after s2_bars.py daily   -> inputs.parquet (one row per event x kind: main, p150, p210) + results/input_counts.csv
  python s3_match.py match     after inputs             -> controls.parquet, extra.parquet (windows for s2_bars.py extra),
                                                           results/controls.csv, results/controls_meta.json
PREREG sections 2-3 and the "Pre-scoring review" pin every rule used here.
Educational only - not financial advice."""
import json, os, re, sys
import numpy as np, pandas as pd, lib

PX_MIN, DV_MIN, N25_MIN = 5.0, 10e6, 20                    # eligibility at the close of D-11
BANDS = [(75, 100), (150, 175)]; WIDE = [(35, 100), (150, 250)]     # control age in sessions on the event's D0 (narrow first; wide = fallback rule)
CAL_DV, CAL_ATR, NCTL = 4.0, 2.0, 3
KINDS = {"main": 180, "p150": 150, "p210": 210}
FIT = ("2016-07-01", "2020-12-31"); CHECK0 = "2021-01-01"
ICOL = ["sym", "seg", "kind", "first_day", "lock_day", "d0", "d11", "cls", "period", "etb_today", "gone", "adr", "name", "px11", "atr20", "atrp", "dv20", "beta", "n25",
        "elig", "runup", "ca_rel", "fundlike", "drop", "pull"]


def period(d0):
    return "FIT" if FIT[0] <= d0 <= FIT[1] else "CHECK" if d0 >= CHECK0 else "early"


def roll(g, spy, cal):
    """One run's daily rows -> the same rows with rolling inputs AS OF each row's close, computed inside one side of the locked block
    only (a 2025 value never uses a 2024 bar). Columns: si (calendar index), b (side), atr20, dv20, n25, beta, act (corporate action or
    unrecorded-split suspect ON that session), prc (prior raw close), ssr (that session's low <= 0.90 x its prior raw close)."""
    g = g.sort_values("day").copy(); g["si"] = [cal.ix[d] for d in g.day]; g["b"] = cal.b[g.si.to_numpy()]; out = []
    for _, q in g.groupby("b", sort=True):
        q = q.copy(); pc = q.c.shift(1); prc = q.rc.shift(1); pday = q.day.shift(1)
        tr = np.maximum(q.h - q.l, np.maximum((q.h - pc).abs(), (q.l - pc).abs())); q["atr20"] = tr.rolling(20).mean()
        dv = q.rc * q.rv; q["dv20"] = dv.rolling(20).median(); si = q.si.to_numpy(); q["n25"] = np.arange(len(q)) - np.searchsorted(si, si - 25, side="right") + 1
        r = q.c / pc - 1; sr = q.day.map(spy) / pday.map(spy) - 1; ok = r.notna() & sr.notna(); r = r.where(ok); sr = sr.where(ok)
        b = r.rolling(60, min_periods=20).cov(sr) / sr.rolling(60, min_periods=20).var(); q["beta"] = (2 / 3 * b + 1 / 3).clip(0.2, 3.0)
        rr = q.rc / prc - 1; rec = (rr - r).abs() > 0.05; k = q.rc / prc; dvr = dv / dv.shift(1).rolling(5, min_periods=3).median()
        sus = ((k >= 2) | (k <= 0.5)) & (dvr >= 1 / 3) & (dvr <= 3)          # price doubled / halved while dollar volume stayed put: a split nobody recorded
        q["act"] = np.where(rec.fillna(False), 1, np.where(sus.fillna(False), 2, 0)); q["prc"] = prc; q["ssr"] = (q.rl <= 0.90 * prc).fillna(False); q["ret"] = r; q["sret"] = sr
        out.append(q)
    return pd.concat(out)


def asof(q, cal, day, stale=4):
    """The run's last row at or before session `day`, on the same side of the block and at most `stale` sessions old; else None."""
    i = cal.ix[day]; si = q.si.to_numpy(); j = int(np.searchsorted(si, i, side="right")) - 1
    if j < 0 or si[j] < i - stale or q.b.iloc[j] != cal.b[i]: return None
    return q.iloc[j]


NOF = dict(px11=np.nan, atr20=np.nan, atrp=np.nan, dv20=np.nan, beta=np.nan, n25=0, elig=False)


def frozen(q, cal, day):
    """Inputs frozen at the close of `day` (D-11): raw close, ATR20, ATR%, DV20, beta, sessions traded of the last 25, eligibility."""
    r = asof(q, cal, day)
    if r is None: return dict(NOF, cadj=np.nan)
    o = dict(px11=float(r.rc), atr20=float(r.atr20), atrp=float(r.atr20 / r.c), dv20=float(r.dv20), beta=float(r.beta), n25=int(r.n25), cadj=float(r.c))
    o["elig"] = bool(o["px11"] >= PX_MIN and o["dv20"] >= DV_MIN and o["n25"] >= N25_MIN and np.isfinite(o["atr20"]) and np.isfinite(o["beta"]) and o["atrp"] > 0); return o


def first_act(q, lo, hi):
    """(session index of the first action flag inside calendar indices lo..hi, its type) or (None, 0)."""
    m = q[(q.si >= lo) & (q.si <= hi) & (q.act > 0)]
    return (int(m.si.iloc[0]), int(m.act.iloc[0])) if len(m) else (None, 0)


def fundlike(q):
    """Filter 1: sessions 2-60 of the run: correlation of daily returns with SPY >= 0.85 AND median daily range < 1.5%."""
    h = q.iloc[1:60]; ok = h.ret.notna() & h.sret.notna()
    if ok.sum() < 20: return False
    return bool(np.corrcoef(h.ret[ok], h.sret[ok])[0, 1] >= 0.85 and ((h.rh - h.rl) / h.rc).median() < 0.015)


def company(name, sym):
    """Key for 'the same company': first two words of the name; without a name, the ticker root (class letter / .X dropped)."""
    w = re.findall(r"[a-z0-9]+", (name or "").lower())
    return " ".join(w[:2]) if len(w) >= 2 else "sym:" + sym.split(".")[0]


def load():
    cal = lib.Cal(); d = pd.read_parquet(lib.D + "/daily.parquet"); lib.guard_dates(d.day); spy = d[d.seg == -1].set_index("day").c; d = d[d.seg >= 0]
    return cal, {k: roll(g, spy, cal) for k, g in d.groupby(["sym", "seg"])}


def inputs():
    cal, R = load(); e = pd.read_parquet(lib.D + "/events.parquet"); e = e[e["drop"].eq("") & e.cls.isin(["ipo", "direct", "despac"])]; out = []
    for r in e.itertuples():
        q = R.get((r.sym, r.seg))
        for kind, nd in KINDS.items():
            d0 = r.lock_day if kind == "main" else lib.lockup_day(r.first_day, cal, nd)[0]; o = dict(sym=r.sym, seg=r.seg, kind=kind, first_day=r.first_day, lock_day=r.lock_day, d0=d0, cls=r.cls,
                etb_today=bool(r.etb_today), gone=bool(r.gone), adr=bool(r.adr), name=r.name, drop="", ca_rel=99, fundlike=False, runup=np.nan, d11=None, period="")
            w = cal.window(d0, -32, 8 if kind == "main" else 4) if d0 else None
            if w is None: o["drop"] = "window D-32.. crosses the locked block or the end of data"
            elif q is None: o["drop"] = "no daily bars"
            if o["drop"]: out.append({**NOF, **o}); continue
            i0 = cal.ix[d0]; o["d11"] = cal.d[i0 - 11]; o["period"] = period(d0); f = frozen(q, cal, o["d11"]); f0 = q.iloc[0]
            if q.b.iloc[0] == cal.b[i0] and f0.c > 0 and np.isfinite(f.get("cadj", np.nan)): o["runup"] = f["cadj"] / f0.c       # C06: never across the block
            a, typ = first_act(q, i0 - 31, i0 + (8 if kind == "main" else 4)); o["fundlike"] = fundlike(q)
            if a is not None: o["ca_rel"] = a - i0
            if o["fundlike"]: o["drop"] = "fund-like (filter 1)"
            elif a is not None and a - i0 <= -1: o["drop"] = "corporate action D-31..D-1" if typ == 1 else "unrecorded split suspect D-31..D-1"
            elif not np.isfinite(f["atr20"]) or not np.isfinite(f["beta"]): o["drop"] = "rolling inputs: fewer than 21 daily bars on this side of the block by D-11"
            f.pop("cadj", None); out.append({**f, **o})
    x = pd.DataFrame(out); x["co"] = [company(n, s) for n, s in zip(x.name, x.sym)]
    ok = x[(x["drop"] == "") & x.elig]                                              # filter 5: one share class per company per first day (larger DV20 stays)
    for (_, _, _), g in ok.groupby(["kind", "first_day", "co"]):
        if len(g) > 1: x.loc[g.sort_values(["dv20", "sym"], ascending=[False, True]).index[1:], "drop"] = "second share class of the same company"
    x["pull"] = (x["drop"] == "") & x.elig; m = x[x.kind == "main"].set_index(["sym", "seg", "lock_day"]).pull
    x["pull"] &= np.array([bool(m.get(k, False)) for k in zip(x.sym, x.seg, x.lock_day)], bool)       # a placebo day is pulled only for events that are in C01's pull set
    x[ICOL].to_parquet(lib.D + "/inputs.parquet"); os.makedirs(lib.RES, exist_ok=True)
    t = x.assign(state=np.where(x["drop"] != "", x["drop"], np.where(x.elig, "ELIGIBLE", "not eligible at D-11 (price < $5, DV20 < $10M or < 20 of 25 sessions traded)")))
    c = pd.crosstab([t.kind, t.state], [t.cls, t.period]); c.to_csv(lib.RES + "/input_counts.csv"); print(c.to_string())
    k = x[(x.kind == "main") & x.pull & (x.cls == "ipo")]; print("C01 candidates (eligible ipo events):", k.period.value_counts().to_dict(), "| easy to borrow today:", int(k.etb_today.sum()),
        "| not easy to borrow ONLY because the name no longer trades:", int((k.gone & ~k.etb_today).sum()), "| ADR by name:", int(k.adr.sum()), "| C06 run-up across the block (not in C06):", int(k.runup.isna().sum()),
        "| action on D0..D+8 (that day and later not traded):", int((k.ca_rel < 99).sum()))
    return x


def pick(ev, R, P, cal, bands):
    """Controls of one event: other ipo runs whose age on D0 is inside `bands`, eligible on the event's D-11 by the same rule, no
    action flag in D-31..D-11, inside the caliper; the 3 nearest, ties by ticker."""
    i0 = cal.ix[ev.d0]; out = []
    for lo, hi in bands:
        a, b = np.searchsorted(P.fi.to_numpy(), [i0 - hi, i0 - lo + 1])
        for c in P.iloc[a:b].itertuples():
            if c.co == ev.co or c.sym == ev.sym or c.fb != cal.b[i0] or c.fundlike or c.second: continue
            q = R[c.sym, c.seg]; f = frozen(q, cal, ev.d11)
            if not f["elig"] or first_act(q, i0 - 31, i0 - 11)[0] is not None: continue
            rd, ra = abs(np.log(f["dv20"] / ev.dv20)), abs(np.log(f["atrp"] / ev.atrp))
            if rd > np.log(CAL_DV) or ra > np.log(CAL_ATR): continue
            out.append((float(np.hypot(rd / 1.5, ra / 0.5)), c.sym, c.seg, c.first_day, i0 - c.fi, f))
    return sorted(out, key=lambda z: z[:3])[:NCTL]


def merge_windows(rows, cal, cap=30):
    """(sym, seg, asof, first index, last index) -> merged windows per run (overlapping or touching, at most `cap` sessions each)."""
    out = []
    for (sym, seg, asof), g in pd.DataFrame(rows, columns=["sym", "seg", "asof", "a", "b"]).sort_values(["sym", "seg", "a"]).groupby(["sym", "seg", "asof"], sort=False):
        cur = None
        for a, b in zip(g.a, g.b):
            if cur and a <= cur[1] + 1 and max(b, cur[1]) - cur[0] < cap: cur[1] = max(cur[1], b)
            else:
                if cur: out.append((sym, seg, asof, cal.d[cur[0]], cal.d[cur[1]]))
                cur = [a, b]
        out.append((sym, seg, asof, cal.d[cur[0]], cal.d[cur[1]]))
    return pd.DataFrame(out, columns=["sym", "seg", "asof", "d0", "d1"])


def match():
    cal, R = load(); I = pd.read_parquet(lib.D + "/inputs.parquet"); I["co"] = [company(n, s) for n, s in zip(I.name, I.sym)]
    L = pd.read_parquet(lib.D + "/ipo_list.parquet"); P = L[L.cls == "ipo"].copy(); P = P[[(s, g) in R for s, g in zip(P.sym, P.seg)]]
    P["fi"] = [cal.ix[d] for d in P.first_day]; P["fb"] = cal.b[P.fi.to_numpy()]; P["co"] = [company(n, s) for n, s in zip(P.name, P.sym)]; P["fundlike"] = [fundlike(R[s, g]) for s, g in zip(P.sym, P.seg)]
    sec = set(zip(*[I[I["drop"].str.startswith("second share")][c] for c in ("sym", "seg")])); P["second"] = [(s, g) in sec for s, g in zip(P.sym, P.seg)]; P = P.sort_values(["fi", "sym"]).reset_index(drop=True)
    E = I[(I.kind == "main") & I.pull & (I.cls == "ipo")]; M = {}
    for name, bands in (("narrow 75-100 / 150-175", BANDS), ("wide 35-100 / 150-250", WIDE)):
        M[name] = {(e.sym, e.seg, e.lock_day): pick(e, R, P, cal, bands) for e in E.itertuples()}; thin = float(np.mean([len(v) < 2 for v in M[name].values()])) if len(E) else 0.0
        print(f"control pool {name}: events with fewer than 2 controls = {thin:.1%}")
        if thin <= 0.30: break
    used = name; rows = []; win = []
    for e in E.itertuples():
        w = next((cal.window(e.d0, -3, h) for h in (9, 8) if cal.window(e.d0, -3, h)), None)
        for j, (dist, cs, cg, cf, age, f) in enumerate(M[used][e.sym, e.seg, e.lock_day]):
            rows.append(dict(sym=e.sym, seg=e.seg, lock_day=e.lock_day, d0=e.d0, period=e.period, j=j, csym=cs, cseg=cg, cfirst=cf, age=int(age), band="young" if age < 125 else "old", dist=round(dist, 4),
                             beta=f["beta"], atrp=f["atrp"], atr20=f["atr20"], dv20=f["dv20"], px11=f["px11"]))
            win.append((cs, cg, cf, cal.ix[w[0]], cal.ix[w[-1]]))
    C = pd.DataFrame(rows); C.to_parquet(lib.D + "/controls.parquet"); os.makedirs(lib.RES, exist_ok=True)
    C[["sym", "seg", "lock_day", "d0", "period", "j", "csym", "cseg", "cfirst", "age", "band", "dist"]].to_csv(lib.RES + "/controls.csv", index=False)
    for r in I[(I.kind != "main") & I.pull].itertuples():                             # placebo days: fake D-10 .. fake D+4 (own control, the 4 days, one more for a halted exit)
        i0 = cal.ix[r.d0]; win.append((r.sym, r.seg, r.first_day, i0 - 10, i0 + 4))
    X = merge_windows(win, cal) if win else pd.DataFrame(columns=["sym", "seg", "asof", "d0", "d1"])
    for a, b in zip(X.d0, X.d1): lib.guard(a, b)
    X.to_parquet(lib.D + "/extra.parquet"); n = C.groupby(["sym", "seg", "lock_day"]).size() if len(C) else pd.Series(dtype=int)
    cnt = E.assign(n=[int(n.get(k, 0)) for k in zip(E.sym, E.seg, E.lock_day)]); tab = pd.crosstab(cnt.period, cnt.n, normalize="index").round(3)
    nd = C.assign(k=1).merge(pd.DataFrame(dict(k=1, rel=range(4))), on="k") if len(C) else C
    if len(nd): nd["day"] = [cal.d[cal.ix[d] + k] for d, k in zip(nd.d0, nd.rel)]; share = nd.groupby(["csym", "cseg", "day"]).size()
    meta = dict(pool=used, events=len(E), share_by_controls={p: {str(k): float(v) for k, v in r.items()} for p, r in tab.iterrows()}, control_rows=len(C),
                distinct_control_name_days=int(len(share)) if len(nd) else 0, max_events_sharing_one_control_name_day=int(share.max()) if len(nd) else 0,
                band_counts=C.band.value_counts().to_dict() if len(C) else {}, extra_windows=len(X), wide_fallback=used.startswith("wide"))
    json.dump(meta, open(lib.RES + "/controls_meta.json", "w"), indent=1); print(json.dumps(meta, indent=1)); print("share of events by number of controls:\n" + tab.to_string())
    return C


if __name__ == "__main__":
    {"inputs": inputs, "match": match}[sys.argv[1]]()
