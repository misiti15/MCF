"""Mismatch breakdown by cause for one configuration (calibration unless told). Educational only."""
import sys, json
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import method as MT
from common import *


def hm_of(ts):
    t = SM._utc(ts).dt.tz_convert(NY)
    return t.dt.hour * 60 + t.dt.minute


def classify(cfg, which="calibration", scope="all"):
    pr = MT.build(*cfg[:4], const=cfg[4] if len(cfg) > 4 else 0.0)
    names = SM.setups_for(which)
    L = MT.LIVE[MT.LIVE.setup.isin(names)].copy(); P = pr[pr.setup.isin(names)].copy()
    P["entry_utc"] = SM._utc(P.entry_time)
    L = L[SM._cover_mask(L, MT.COVER)]; P = P[SM._cover_mask(P, MT.COVER)]
    if scope == "clean":
        bad = SM.bound_setup_days()
        L = L[[(s, d) not in bad for s, d in zip(L.setup, L.date)]]; P = P[[(s, d) not in bad for s, d in zip(P.setup, P.date)]]
    L = L.reset_index(drop=True); P = P.reset_index(drop=True)
    pairs = SM._match(L, P)
    ml = L.drop(index=[a for a, _ in pairs]); xp = P.drop(index=[b for _, b in pairs])
    n = len(L)
    # live decision bucket of each live lot (from live signals bar_time); pred bucket from the candidate b
    LS = pd.read_parquet(BASE + "/live_signals.parquet")
    LS["bt"] = LS["info"].map(lambda x: json.loads(x).get("bar_time") if x else None)
    LS["date"] = LS.day.astype(str).str[:10]
    LS["bm"] = LS.bt.map(lambda b: int(b[:2]) * 60 + int(b[2:]) if isinstance(b, str) and len(b) == 4 else -1)
    # bucket end minute per live lot ~ entry decision poll: use live signal submitted nearest before entry
    sub = LS[LS.status == "submitted"]
    sk = {}
    for s, y, d, bm, st, rs in zip(LS.setup, LS.symbol, LS.date, LS.bm, LS.status, LS.reason):
        sk.setdefault((s, y, d), []).append((bm, st, str(rs)))
    # pred bucket: entry minute minus lag ~ decision; use the candidate table b for exactness
    C = MT.C0
    cb = {}
    for s, y, d, b, k in zip(C.setup, C.symbol, C.date, C.b, C.kind):
        cb.setdefault((s, y, d), []).append(int(b[:2]) * 60 + int(b[2:]))
    out = {"config": list(map(str, cfg)), "which": which, "scope": scope, "live": n, "pred": len(P), "matched": len(pairs),
           "missing": len(ml), "extra": len(xp)}
    # ---- missing live lots
    lb = hm_of(ml.signal_time) if "signal_time" in ml else None
    cnt = {}
    keyP = {}
    for s, y, d, t in zip(P.setup, P.symbol, P.date, P.entry_utc):
        keyP.setdefault((s, y, d), []).append(t)
    for i, r in ml.iterrows():
        k = (r.setup, r.symbol, r.date)
        # live bucket = live signal bm closest before the live submit time
        lm = hm_of(pd.Series([r.signal_time])).iloc[0]
        cands = [bm for bm, st, _ in sk.get(k, []) if st == "submitted" and bm <= lm]
        lbm = max(cands) if cands else None
        if k in keyP:
            dts = [abs((t - r.entry_utc).total_seconds()) for t in keyP[k]]
            rb = cb.get(k, [])
            if lbm is not None and lbm in rb:
                c = "timing_same_bucket_lag>2min"
            else:
                c = "timing_other_bucket"
        elif lbm is not None and lbm in cb.get(k, []):
            c = "replay_had_it_but_dropped_by_method(E/B/T)"
        else:
            c = "replay_never_took_this_bucket"
        cnt[c] = cnt.get(c, 0) + 1
    out["missing_by_cause_pct_of_live"] = {k: round(100 * v / n, 2) for k, v in sorted(cnt.items(), key=lambda x: -x[1])}
    # ---- extra pred lots
    keyL = {}
    for s, y, d in zip(L.setup, L.symbol, L.date):
        keyL[(s, y, d)] = keyL.get((s, y, d), 0) + 1
    cnt = {}
    Cb = {}
    for s, y, d, e_, b in zip(C.setup, C.symbol, C.date, C.ent0_s, C.b):
        Cb.setdefault((s, y, d), []).append(int(b[:2]) * 60 + int(b[2:]))
    for i, r in xp.iterrows():
        k = (r.setup, r.symbol, r.date)
        em = hm_of(pd.Series([r.entry_time])).iloc[0]
        pb = max([b for b in Cb.get(k, []) if b <= em] or [-1])
        ls = [x for x in sk.get(k, []) if x[0] == pb]
        if k in keyL:
            if any(st == "submitted" for _, st, _ in ls):
                c = "timing_same_bucket_lag>2min"
            elif ls:
                c = "live_skipped_same_bucket:" + _cat(ls[0][2])
            else:
                c = "timing_other_bucket"
        elif ls:
            sts = [x for x in ls if x[1] != "submitted"]
            c = "live_skipped_same_bucket:" + (_cat(sts[0][2]) if sts else "submitted_no_lot(no fill)")
        else:
            c = "live_never_signalled_bucket(data/universe)"
        cnt[c] = cnt.get(c, 0) + 1
    out["extra_by_cause_pct_of_live"] = {k: round(100 * v / n, 2) for k, v in sorted(cnt.items(), key=lambda x: -x[1])}
    return out


def _cat(r):
    r = r.lower()
    for k, v in (("shortable", "ETB"), ("etb", "ETB"), ("split-tape", "ETB"), ("spread", "spread/quote"), ("quote", "spread/quote"),
                 ("cost filter", "cost filter"), ("loss limit", "book:latch"), ("halted", "book:halt"), ("burst", "book:burst"),
                 ("max positions", "book:slots/caps"), ("lot cap", "book:slots/caps"), ("twin", "book:twin/opposite"),
                 ("opposite", "book:twin/opposite"), ("size", "size"), ("missed", "missed trigger")):
        if k in r:
            return v
    return "other:" + r[:30]


if __name__ == "__main__":
    cfg = tuple(json.loads(sys.argv[1]))
    which = sys.argv[2] if len(sys.argv) > 2 else "calibration"
    res = [classify(cfg, which, s) for s in ("all", "clean")]
    print(json.dumps(res, indent=1, default=str))
