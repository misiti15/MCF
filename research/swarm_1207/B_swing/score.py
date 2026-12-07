"""Lane B scoring: every pre-registered pattern (PREREG.md) through the harness standard.
Educational only - not financial advice. Research only.
python research/swarm_1207/B_swing/score.py base     -> scratch B_swing/raw_base.jsonl (F01-F20, F22)
python research/swarm_1207/B_swing/score.py layered  -> scratch B_swing/raw_layer.jsonl (F21, picks from T3 only)
python research/swarm_1207/B_swing/score.py final    -> reclassify all with the final N, write library.jsonl"""
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "harness"))
import swarmlib as S  # noqa: E402

LANE = "B_swing"
SCR = S.SCR / "B_swing"
WINS = ("T3", "T2", "X")
HZ = ("d1", "d2", "d3")
FOMC = ["2021-01-27", "2021-03-17", "2021-04-28", "2021-06-16", "2021-07-28", "2021-09-22", "2021-11-03", "2021-12-15",
        "2022-01-26", "2022-03-16", "2022-05-04", "2022-06-15", "2022-07-27", "2022-09-21", "2022-11-02", "2022-12-14",
        "2023-02-01", "2023-03-22", "2023-05-03", "2023-06-14", "2023-07-26", "2023-09-20", "2023-11-01", "2023-12-13",
        "2024-01-31", "2024-03-20", "2024-05-01", "2024-06-12", "2024-07-31", "2024-09-18",
        "2025-03-19", "2025-05-07", "2025-06-18", "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10",
        "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29", "2026-09-16", "2026-10-28"]


def add_earn(d: pd.DataFrame) -> pd.DataFrame:
    """per (symbol, date): sessions since the earnings react date (0,1,2), return since the pre-report close,
    this report's surprise, beats in the previous 4 reports. Point-in-time: actual EPS is public by the react day."""
    e = S.earnings()
    e = e[e.surprise_pct.notna() | e.eps_reported.notna()].sort_values(["symbol", "report_dt_et"]).copy()
    e["beat"] = (e.surprise_pct > 0).astype(float)
    e["prior_beats4"] = e.groupby("symbol").beat.transform(lambda s: s.shift(1).rolling(4, min_periods=4).sum())
    d = d.sort_values(["symbol", "date"]).copy()
    d["_i"] = d.groupby("symbol").cumcount()
    key = d[["symbol", "date", "_i", "pc"]].rename(columns={"date": "react_date", "_i": "_ri", "pc": "pre_c"})
    ee = e.merge(key, on=["symbol", "react_date"], how="inner").drop_duplicates(["symbol", "react_date"])
    rows = []
    for k in (0, 1, 2):
        x = ee[["symbol", "_ri", "pre_c", "surprise_pct", "beat", "prior_beats4"]].copy()
        x["_i"] = x._ri + k
        x["earn_k"] = k
        rows.append(x)
    x = pd.concat(rows).drop(columns="_ri")
    d = d.merge(x, on=["symbol", "_i"], how="left")
    d["earn_ret"] = d.c / d.pre_c - 1
    return d


def load(w):
    d = pd.read_parquet(SCR / f"feat_{w}.parquet")
    d = add_earn(d)
    sp = d.groupby("date").spy_ret_pct.first()
    d["fomc_pre"] = d.date.map(lambda x: False)
    dates = np.sort(d.date.unique())
    nxt = dict(zip(dates[:-1], dates[1:]))
    fset = set(FOMC)
    d["fomc_pre"] = d.date.map(lambda x: nxt.get(x) in fset)
    d["fomc_day"] = d.date.isin(fset)
    d["atr_tercile"] = d.atr_pct.groupby(d.date).rank(pct=True)
    return d


def P_(name):
    return lambda w, P: P.eval(name) if isinstance(name, str) else name(w, P)


def patterns():
    """yield (family, id, desc, side, trigger(P)->mask, mechanism, panel)"""
    M = {}

    def add(fam, pid, desc, side, fn, mech, panel="daily"):
        for h in HZ:
            yield dict(family=fam, pid=f"{pid}_{h}", desc=f"{desc} -> {'higher' if side > 0 else 'lower'} close {h[1]} session(s) later",
                       side=side, h=h, fn=fn, mech=mech, panel=panel)
    out = []
    m01 = "short-term overreaction / liquidity-provision reversal after runs of same-sign closes"
    for k in (3, 4, 5, 6):
        for tr in ("any", "trend"):
            out += add("F01", f"F01_lose{k}_{tr}", f"{k}+ down closes in a row" + (" while above the 200-day MA" if tr == "trend" else ""), 1,
                       (lambda k, tr: lambda P: (P.streak <= -k) & ((P.ma200_rel > 0) if tr == "trend" else True))(k, tr), m01)
            out += add("F01", f"F01_win{k}_{tr}", f"{k}+ up closes in a row" + (" while below the 200-day MA" if tr == "trend" else ""), -1,
                       (lambda k, tr: lambda P: (P.streak >= k) & ((P.ma200_rel < 0) if tr == "trend" else True))(k, tr), m01)
    m02 = "buy-the-dip: forced/impatient selling in a stock with persistent demand mean-reverts"
    for n in (1, 2, 3):
        for x in (3, 5, 8, 12):
            for f in ("up1y", "up1y_ma200"):
                out += add("F02", f"F02_r{n}_m{x}_{f}", f"{n}-day drop of {x}%+ in a stock up over 1 year" + (" and above its 200-day MA" if f != "up1y" else ""), 1,
                           (lambda n, x, f: lambda P: (P[f"r{n}"] <= -x / 100) & (P.r250 > 0) & ((P.ma200_rel > 0) if f != "up1y" else True))(n, x, f), m02)
    m03h = "anchoring at the 52-week high: breakouts to new highs keep drifting (George-Hwang)"
    m03l = "52-week lows: continuation (anchoring) vs capitulation bounce"
    vol = {"any": lambda P: True, "rv15": lambda P: P.rvol >= 1.5}
    for cnm, cf in (("new", lambda P: P.new52h == 1), ("near2", lambda P: P.hi52_rel >= -0.02), ("first60", lambda P: P.first52h == 1)):
        for vn, vf in vol.items():
            out += add("F03", f"F03_hi_{cnm}_{vn}", f"52-week high ({cnm})" + (" on 1.5x volume" if vn != "any" else ""), 1,
                       (lambda cf, vf: lambda P: cf(P) & vf(P))(cf, vf), m03h)
    for cnm, cf in (("new", lambda P: P.new52l == 1), ("near2", lambda P: P.lo52_rel <= 0.02), ("first60", lambda P: P.first52l == 1)):
        for vn, vf in vol.items():
            for sd in (1, -1):
                out += add("F03", f"F03_lo_{cnm}_{vn}_{'L' if sd > 0 else 'S'}", f"52-week low ({cnm})" + (" on 1.5x volume" if vn != "any" else ""), sd,
                           (lambda cf, vf: lambda P: cf(P) & vf(P))(cf, vf), m03l)
    m04 = "information gaps drift if the day holds them, fade if the day rejects them"
    for g in (1, 2, 3):
        for gd in ("up", "dn"):
            for hold in ("top", "bot"):
                for sd in (1, -1):
                    out += add("F04", f"F04_gap{gd}{g}_{hold}_{'L' if sd > 0 else 'S'}",
                               f"gap {'up' if gd == 'up' else 'down'} {g}+ ATR, closed in the {'top' if hold == 'top' else 'bottom'} half of the range", sd,
                               (lambda g, gd, hold: lambda P: ((P.gap_atr >= g) if gd == "up" else (P.gap_atr <= -g)) &
                                ((P.clpos >= 0.5) if hold == "top" else (P.clpos < 0.5)))(g, gd, hold), m04)
    m05 = "closes at the extreme of a wide-range day: continuation (late informed flow) or exhaustion"
    for loc in ("lo", "hi"):
        for r in (1, 1.5, 2):
            for sd in (1, -1):
                out += add("F05", f"F05_cl{loc}_rng{r}_{'L' if sd > 0 else 'S'}", f"closed in the {'bottom' if loc == 'lo' else 'top'} 10% of a {r}+ ATR range", sd,
                           (lambda loc, r: lambda P: ((P.clpos <= 0.1) if loc == "lo" else (P.clpos >= 0.9)) & (P.range_atr >= r))(loc, r), m05)
    m06 = "very high-volume big-move days mark either exhaustion (reversal) or news (drift)"
    for rv in (2, 3, 5):
        for mv in ("up", "dn"):
            for sd in (1, -1):
                out += add("F06", f"F06_rv{rv}_{mv}_{'L' if sd > 0 else 'S'}", f"{rv}x volume and a {'+' if mv == 'up' else '-'}1 ATR+ day", sd,
                           (lambda rv, mv: lambda P: (P.rvol >= rv) & ((P.ret_atr >= 1) if mv == "up" else (P.ret_atr <= -1)))(rv, mv), m06)
    m07 = "stretched prices revert to the moving average (or the trend persists)"
    for ma, ks in (("ma20", (2, 3, 4)), ("ma50", (3, 5, 7)), ("ma200", (5, 8, 12))):
        for k in ks:
            for pos in ("below", "above"):
                for sd in (1, -1):
                    out += add("F07", f"F07_{ma}_{pos}{k}_{'L' if sd > 0 else 'S'}", f"close {k}+ ATR {pos} the {ma[2:]}-day MA", sd,
                               (lambda ma, k, pos: lambda P: (P[f"{ma}_atr"] <= -k) if pos == "below" else (P[f"{ma}_atr"] >= k))(ma, k, pos), m07)
    m08 = "short-term oversold / overbought readings revert, especially with the longer trend"
    for col, lv, sd in (("rsi2", 5, 1), ("rsi2", 10, 1), ("rsi2", 90, -1), ("rsi2", 95, -1),
                        ("rsi14", 25, 1), ("rsi14", 30, 1), ("rsi14", 70, -1), ("rsi14", 75, -1)):
        for tr in ("any", "trend"):
            out += add("F08", f"F08_{col}_{lv}_{tr}", f"{col.upper()} {'<=' if sd > 0 else '>='} {lv}" + (" with the 200-day trend" if tr == "trend" else ""), sd,
                       (lambda col, lv, sd, tr: lambda P: ((P[col] <= lv) if sd > 0 else (P[col] >= lv)) &
                        (((P.ma200_rel > 0) if sd > 0 else (P.ma200_rel < 0)) if tr == "trend" else True))(col, lv, sd, tr), m08)
    m09 = "short-horizon weekly reversal (Lehmann 1990)"
    for x in (3, 5, 8):
        out += add("F09", f"F09_wkdn{x}", f"last session of the week, week down {x}%+", 1,
                   (lambda x: lambda P: (P.wk_last == 1) & (P.wk_ret <= -x / 100))(x), m09)
        out += add("F09", f"F09_wkup{x}", f"last session of the week, week up {x}%+", -1,
                   (lambda x: lambda P: (P.wk_last == 1) & (P.wk_ret >= x / 100))(x), m09)
    m10 = "a big move followed by quiet (range contraction) is consolidation before continuation"
    for n in (5, 10):
        for con in ("nr7", "rng3"):
            for dirn, sd in (("up", 1), ("dn", -1)):
                out += add("F10", f"F10_big{dirn}{n}_{con}", f"a {'+' if sd > 0 else '-'}2 ATR day in the last {n} sessions, then {'an NR7 day' if con == 'nr7' else 'a 3-day range <= 1.5 ATR'}", sd,
                           (lambda n, con, dirn: lambda P: (P[f"big{dirn}{n}"] == 1) & ((P.nr7 == 1) if con == "nr7" else (P.rng3_atr <= 1.5)))(n, con, dirn), m10)
    m11 = "cross-sectional momentum of rank changes; short-term rank extremes revert"
    for th in (0.4, 0.6):
        out += add("F11", f"F11_rkup{th}", f"20-day return rank up {th}+ in 5 sessions", 1, (lambda th: lambda P: P.rk20_chg5 >= th)(th), m11)
        out += add("F11", f"F11_rkdn{th}", f"20-day return rank down {th}+ in 5 sessions", -1, (lambda th: lambda P: P.rk20_chg5 <= -th)(th), m11)
    out += add("F11", "F11_top20_L", "top-decile 20-day return", 1, lambda P: P.rk20 >= 0.9, m11)
    out += add("F11", "F11_bot20_L", "bottom-decile 20-day return", 1, lambda P: P.rk20 <= 0.1, m11)
    out += add("F11", "F11_top5_S", "top-decile 5-day return", -1, lambda P: P.rk5 >= 0.9, m11)
    out += add("F11", "F11_bot5_L", "bottom-decile 5-day return", 1, lambda P: P.rk5 <= 0.1, m11)
    m12 = "turn-of-month flows (pension / payroll inflows)"
    for k in (3, 2, 1):
        for grp in ("all", "hibeta"):
            out += add("F12", f"F12_tom{k}_{grp}", f"close of trading day -{k} of the month" + (" (top-tercile ATR% names)" if grp != "all" else ""), 1,
                       (lambda k, grp: lambda P: (P.tom_k == k) & ((P.atr_tercile >= 2 / 3) if grp != "all" else True))(k, grp), m12)
    m13 = "pre-FOMC drift / post-announcement drift"
    for ev, f in (("pre", lambda P: P.fomc_pre), ("day", lambda P: P.fomc_day), ("daydn", lambda P: P.fomc_day & (P.spy_ret_pct < 0))):
        for grp in ("all", "hibeta"):
            out += add("F13", f"F13_{ev}_{grp}", f"FOMC {ev}" + (" (top-tercile ATR% names)" if grp != "all" else ""), 1,
                       (lambda f, grp: lambda P: f(P) & ((P.atr_tercile >= 2 / 3) if grp != "all" else True))(f, grp), m13)
    m15 = "owner's earnings bounce: a post-report drop in a stock with a strong earnings record and a 1-year uptrend is noise and bounces"
    for k in (0, 1, 2):
        for x in (3, 5, 8):
            for flt in ("none", "beat", "beat_rec_up1y"):
                out += add("F15", f"F15_bounce_k{k}_m{x}_{flt}", f"react day +{k}: down {x}%+ since the pre-report close" +
                           {"none": "", "beat": ", EPS beat", "beat_rec_up1y": ", EPS beat, >= 3 of last 4 beats, up over 1 year"}[flt], 1,
                           (lambda k, x, flt: lambda P: (P.earn_k == k) & (P.earn_ret <= -x / 100) &
                            ((P.surprise_pct > 0) if flt != "none" else True) &
                            (((P.prior_beats4 >= 3) & (P.r250 > 0)) if flt == "beat_rec_up1y" else True))(k, x, flt), m15)
    m15b = "post-earnings-announcement drift (PEAD): big beats keep drifting up"
    for s in (5, 10, 20):
        for gp in ("any", "gap1"):
            out += add("F15", f"F15_pead_s{s}_{gp}", f"react-day close, EPS surprise >= {s}%" + (" and gapped up 1+ ATR" if gp != "any" else ""), 1,
                       (lambda s, gp: lambda P: (P.earn_k == 0) & (P.surprise_pct >= s) & ((P.gap_atr >= 1) if gp != "any" else True))(s, gp), m15b)
    m16 = "heavy short-sale volume = market-maker liquidity provision (reversal) or informed shorting (lower returns); 1-day lag"
    for cnm, cf in (("svr65", lambda P: P.svr_l1 >= 0.65), ("svr75", lambda P: P.svr_l1 >= 0.75),
                    ("svrz2", lambda P: P.svr_z_l1 >= 2), ("svrzm2", lambda P: P.svr_z_l1 <= -2)):
        for sd in (1, -1):
            out += add("F16", f"F16_{cnm}_{'L' if sd > 0 else 'S'}", f"FINRA short-volume ratio ({cnm}, yesterday)", sd, cf, m16)
    m17 = "relative strength on market down days marks accumulation (and weakness on up days distribution)"
    for k in (1, 2):
        for sd in (1, -1):
            out += add("F17", f"F17_upvsdn{k}_{'L' if sd > 0 else 'S'}", f"stock +{k} ATR while SPY down 1%+", sd,
                       (lambda k: lambda P: (P.ret_atr >= k) & (P.spy_ret_pct <= -0.01))(k), m17)
            out += add("F17", f"F17_dnvsup{k}_{'L' if sd > 0 else 'S'}", f"stock -{k} ATR while SPY up 1%+", sd,
                       (lambda k: lambda P: (P.ret_atr <= -k) & (P.spy_ret_pct >= 0.01))(k), m17)
    m18 = "volatility contraction inside a trend resolves in the trend direction"
    for cnm, cf in (("nr7", lambda P: P.nr7 == 1), ("inside", lambda P: P.inside == 1)):
        out += add("F18", f"F18_{cnm}_up", f"{cnm} day in an uptrend (above 50-day MA, 20-day return > 0)", 1,
                   (lambda cf: lambda P: cf(P) & (P.ma50_rel > 0) & (P.r20_pct > 0))(cf), m18)
        out += add("F18", f"F18_{cnm}_dn", f"{cnm} day in a downtrend (below 50-day MA, 20-day return < 0)", -1,
                   (lambda cf: lambda P: cf(P) & (P.ma50_rel < 0) & (P.r20_pct < 0))(cf), m18)
    m19 = "panic days overshoot in the hardest-hit names"
    for vc in (15, 25):
        for k in (1, 2):
            out += add("F19", f"F19_vix{vc}_dn{k}", f"VIX up {vc}%+ and the stock down {k}+ ATR", 1,
                       (lambda vc, k: lambda P: (P.vix_chg >= vc / 100) & (P.ret_atr <= -k))(vc, k), m19)
    m20 = "rejected gaps trap the gap-side traders; the reversal continues (or snaps back)"
    for t in (1, 1.5):
        for sd in (1, -1):
            out += add("F20", f"F20_gapupfail{t}_{'L' if sd > 0 else 'S'}", f"gap up 1+ ATR, closed {t}+ ATR below the open", sd,
                       (lambda t: lambda P: (P.gap_atr >= 1) & (P.oc_atr <= -t))(t), m20)
            out += add("F20", f"F20_gapdnhold{t}_{'L' if sd > 0 else 'S'}", f"gap down 1+ ATR, closed {t}+ ATR above the open", sd,
                       (lambda t: lambda P: (P.gap_atr <= -1) & (P.oc_atr >= t))(t), m20)
    m22 = "late-day trend days carry into the next session (order splitting) or revert overnight"
    for k in (1, 2):
        for sd in (1, -1):
            out += add("F22", f"F22_strong{k}_{'L' if sd > 0 else 'S'}", f"15:00: {k}+ ATR above the open, in the top 10% of the day's range", sd,
                       (lambda k: lambda P: (P.r_open_atr >= k) & (P.pos >= 0.9))(k), m22, panel="snap1500")
            out += add("F22", f"F22_weak{k}_{'L' if sd > 0 else 'S'}", f"15:00: {k}+ ATR below the open, in the bottom 10% of the day's range", sd,
                       (lambda k: lambda P: (P.r_open_atr <= -k) & (P.pos <= 0.1))(k), m22, panel="snap1500")
    return out


def run_base(shard=0, nshard=1):
    pats = patterns()
    print("base patterns:", len(pats), flush=True)
    done = {json.loads(x)["pattern_id"] for f in SCR.glob("raw_base*.jsonl") for x in open(f)}
    pats = [p for i, p in enumerate(pats) if i % nshard == shard and p["pid"] not in done]
    daily = {w: load(w) for w in WINS}
    snap = {w: S.load_snap(w, tods=[1500]) for w in WINS} if any(p["panel"] != "daily" for p in pats) else {}
    outp = SCR / f"raw_base_{shard}.jsonl"
    for i, p in enumerate(pats):
        panels = daily if p["panel"] == "daily" else snap
        tods = [1600] if p["panel"] == "daily" else [1500]
        fn = p["fn"]
        rec = S.evaluate_all(lambda w, P: pd.Series(fn(P), index=P.index).fillna(False).astype(bool), lane=LANE, pattern_id=p["pid"],
                             family=p["family"], desc=p["desc"], side=p["side"], horizon=p["h"], outcome="dir", tods=tods,
                             n_tried=1000, mechanism=p["mech"], panels=panels)
        S.write_result(rec, outp)
        if i % 50 == 0:
            print(i, p["pid"], rec["windows"]["T3"].get("n"), rec["windows"]["T3"].get("z_dm"), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "base":
        run_base(int(sys.argv[2]), int(sys.argv[3]))


def _read(p):
    return [json.loads(x) for x in open(p)]


def run_layered():
    """F21: best T3 pattern per family (daily panel, n >= 100, by T3 z_dm), top 10 families, pairwise AND within the
    same side, scored at the horizon of the higher-z member. Selection uses T3 only."""
    recs = [r for f in sorted(SCR.glob("raw_base*.jsonl")) for r in _read(f)]
    pats = {p["pid"]: p for p in patterns()}
    best = {}
    for r in recs:
        p = pats[r["pattern_id"]]
        t3 = r["windows"]["T3"]
        if p["panel"] != "daily" or t3.get("n", 0) < 100 or t3.get("z_dm") is None:
            continue
        if p["family"] not in best or t3["z_dm"] > best[p["family"]][0]:
            best[p["family"]] = (t3["z_dm"], r["pattern_id"])
    top = sorted(best.values(), reverse=True)[:10]
    print("F21 parents (T3 z, id):", top, flush=True)
    pairs = []
    for i in range(len(top)):
        for j in range(i + 1, len(top)):
            a, b = pats[top[i][1]], pats[top[j][1]]
            if a["side"] == b["side"]:
                pairs.append((a, b, a["h"]))  # top[i] has the higher z
    per_side = {}
    pairs = [x for x in pairs if per_side.setdefault(x[0]["side"], []).append(1) or len(per_side[x[0]["side"]]) <= 45]
    daily = {w: load(w) for w in WINS}
    outp = SCR / "raw_layer.jsonl"
    outp.unlink(missing_ok=True)
    for a, b, h in pairs:
        fa, fb = a["fn"], b["fn"]
        pid = f"F21_{a['pid'][:-3]}__AND__{b['pid'][:-3]}_{h}"
        rec = S.evaluate_all(lambda w, P: (pd.Series(fa(P), index=P.index).fillna(False).astype(bool) &
                                           pd.Series(fb(P), index=P.index).fillna(False).astype(bool)),
                             lane=LANE, pattern_id=pid, family="F21", desc=f"[{a['desc'].split(' -> ')[0]}] AND [{b['desc'].split(' -> ')[0]}] -> "
                             f"{'higher' if a['side'] > 0 else 'lower'} close {h[1]} session(s) later", side=a["side"], horizon=h,
                             outcome="dir", tods=[1600], n_tried=1000, mechanism="stacked: " + a["mech"] + " + " + b["mech"], panels=daily)
        rec["layers"] = [a["pid"], b["pid"]]
        S.write_result(rec, outp)
    print("F21 pairs scored:", len(pairs), flush=True)


def slim(w):
    if w.get("n", 0) < 30:
        return {k: w.get(k) for k in ("n", "days", "base", "hit", "lift", "lift_dm", "z_dm", "mean_atr") if k in w} | {"slim": "n < 30: summary only"}
    return w


def run_final():
    recs = [r for f in sorted(SCR.glob("raw_base*.jsonl")) for r in _read(f)] + (_read(SCR / "raw_layer.jsonl") if (SCR / "raw_layer.jsonl").exists() else [])
    seen = {}
    for r in recs:
        seen.setdefault(r["pattern_id"], r)
    recs = list(seen.values())
    N = len(recs)
    out = HERE / "library.jsonl"
    out.unlink(missing_ok=True)
    mechs = {}
    for r in recs:
        r.update(S.classify(r["windows"], N))
        r["n_tried_lane"] = N
        r["windows"] = {k: slim(v) for k, v in r["windows"].items()}
        S.write_result(r, out)
    print("final N", N, "bar", S.deflated_bar(N))


if __name__ == "__main__" and sys.argv[1] == "layered":
    run_layered()
if __name__ == "__main__" and sys.argv[1] == "final":
    run_final()
