"""Lane C scoring: every pre-registered pattern (PREREG.md) through swarmlib.evaluate_all -> library.jsonl.
Educational only - not financial advice. Research only.
python research/swarm_1207/C_earnings/score.py [FAMILY ...]"""
import sys
import time
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "harness"))
import swarmlib as S  # noqa: E402

LANE = "C_earnings"
N_TRIED = 740            # pre-registered plan (PREREG.md); the bar stays at the full plan even if a family is cut
OUT = S.SCR / LANE
WINS = ("T3", "T2", "X")
H4 = ["d1", "d2", "d3", "d5"]

MECH = {
    "C01": "after a good report in a stock with a strong record and an uptrend, a sharp drop is an overreaction (liquidity demand / de-risking); buyers who trust the record step in -> corrective bounce",
    "C02": "investors under-react to EPS surprises; prices drift in the surprise direction",
    "C03": "big information moves drift (under-reaction) or overshoot (liquidity) - side pre-registered both ways",
    "C04": "a report gap that holds its open is accepted (continuation); one that fails is rejected (fade)",
    "C05": "attention / anticipation lifts prices into reports; big run-ups get sold on the news",
    "C06": "a second day in the reaction direction confirms absorption by real holders; a day-2 reversal marks exhaustion",
    "C07": "an idiosyncratic reaction on an opposite market day is stock-specific information (drift); one with the market is partly beta (reverts)",
    "C08": "information in a reporter's numbers spills to correlated peers with a lag (slow cross-firm diffusion)",
    "C09": "early report-day flow overshoots; a VWAP reclaim against the gap shows rejection, a range extreme acceptance",
    "C10": "an outsized reaction vs the name's usual report move is likelier an overshoot; a tiny one leaves information to be priced later",
    "C11": "when price disagrees with the EPS surprise the disagreement resolves (toward fundamentals) or price knew better (guidance)",
    "C12": "consistent beaters keep being bought; a broken streak disappoints holders who expected more",
    "C13": "heavy short-sale volume into a post-report drop = crowded shorts / liquidity provision; covering lifts price",
    "C14": "a big reaction closing at its extreme shows persistent demand; closing away from it shows rejection",
    "C15": "new 52-week highs on news face no overhead supply (anchoring, George-Hwang) -> drift",
    "C16": "slow information diffusion continues after the first week",
    "C17": "a day-2 extension past the report close is follow-through; a day-2 reversal is exhaustion",
    "C18": "a big move on modest volume is fragile (reverts); on very heavy volume it is institutional repositioning (continues)",
    "C19": "control for C01: does a drop without a report bounce the same? (tests whether the earnings context matters)",
    "C20": "the owner's stacked conditions: more independent confirmations should raise the post-report bounce rate",
}


# ----------------------------------------------------------------------------------------------- data
def load():
    a = pd.read_parquet(OUT / "cpanel.parquet")
    r = pd.read_parquet(OUT / "reports.parquet").reset_index(drop=True)
    r["rep"] = np.arange(len(r))
    n = len(a); seg = a.seg.to_numpy(); c = a.c.to_numpy()
    rows = []
    for k in range(-10, 11):
        i = r._i.to_numpy() + k
        ok = (i >= 0) & (i < n)
        ok[ok] &= seg[i[ok]] == seg[r._i.to_numpy()[ok]]
        rows.append(pd.DataFrame({"_row": i[ok], "rep": r.rep.to_numpy()[ok], "k": k}))
    E = pd.concat(rows)
    # nearest report to each row (by |k|)
    E["ak"] = E.k.abs()
    E = E.sort_values(["_row", "ak"]).drop_duplicates("_row").drop(columns="ak")
    E = E.merge(r.drop(columns=["_i", "symbol"]), on="rep", how="left").set_index("_row")
    E["ret_since_pre"] = c[E.index.to_numpy()] / E.pre_c.to_numpy() - 1
    a = a.join(E)
    a["near10"] = a.k.notna()
    return a, r


def panels_for(a):
    P = {w: a[a.win == w].copy() for w in WINS}
    P5 = {}
    for w, d in P.items():
        d5 = d.copy()
        for c in ("f_d{}_pct", "f_d{}_atr", "mfe_d{}_atr", "mae_d{}_atr"):
            d5[c.format(3)] = d5[c.format(5)]
        P5[w] = d5
    return P, P5


# ----------------------------------------------------------------------------------------------- runner
RESULTS = {}
LIB = S.REPO / "research/swarm_1207" / LANE / "library.jsonl"


def run(pid, fam, desc, side, horizon, sel, panels, tods=(1600,), parent=None, params=None):
    """sel(P) -> boolean mask on P (point-in-time columns only)."""
    t0 = time.time()
    hz = "d3" if horizon == "d5" else horizon
    trig = lambda w, P: sel(P).fillna(False).astype(bool)  # noqa: E731
    rec = S.evaluate_all(trig, lane=LANE, pattern_id=pid, side=side, horizon=hz, outcome="dir", tods=list(tods),
                         n_tried=N_TRIED, family=fam, desc=desc, mechanism=MECH[fam], panels=panels)
    if horizon == "d5":
        rec["horizon"] = "d5"
        rec["note"] += "; d5 scored via the d3 slots (costs carry 3 borrow days, options view H=3 nights: approximate)"
    rec["params"] = params or {}
    if parent and parent in RESULTS:
        pr = RESULTS[parent]
        rec["layer_vs_parent"] = {"parent": parent, **{w: {"n": pr["windows"][w].get("n"), "hit": pr["windows"][w].get("hit"),
                                                         "stock_r_avg": (pr["windows"][w].get("stock_r") or {}).get("avg")}
                                                      for w in WINS}}
    # small-sample rows: summarise
    for w in WINS:
        ww = rec["windows"].get(w, {})
        if ww.get("n", 0) < 30 and "options" in ww:
            rec["windows"][w] = {k: ww[k] for k in ("n", "days", "base", "hit", "lift", "z_dm", "mean_atr") if k in ww}
            rec["windows"][w]["summarised"] = "n < 30"
    RESULTS[pid] = rec
    S.write_result(rec, LIB)
    x = rec["windows"]
    print(f"{pid:42s} {rec['verdict']:9s} " + " ".join(
        f"{w}:n{x[w].get('n',0)} h{x[w].get('hit') or 0:.2f} b{x[w].get('base') or 0:.2f} z{x[w].get('z_dm') or 0:+.1f}" for w in WINS)
        + f" ({time.time()-t0:.1f}s)", flush=True)
    return rec


# ----------------------------------------------------------------------------------------------- families
def c01(P, P5):
    ctx = {
        "L0": lambda d: pd.Series(True, index=d.index),
        "L1": lambda d: d.beat == 1,
        "L2": lambda d: (d.beat == 1) & (d.prior_beats4 >= 3),
        "L3": lambda d: (d.beat == 1) & (d.prior_beats4 >= 3) & (d.r250 > 0),
        "L4": lambda d: (d.beat == 1) & (d.prior_beats4 >= 3) & (d.r250 > 0) & (d.r5_pct >= -0.15),
        "L5": lambda d: (d.beat == 1) & (d.prior_beats4 >= 3) & (d.r250 > 0) & (d.react_rvol >= 2),
        "L6": lambda d: (d.prior_up4 >= 3) & (d.r250 > 0),
    }
    for x in (3, 5, 8, 12):
        for tm in ("react", "first3"):
            for L, f in ctx.items():
                for h in H4:
                    def sel(d, x=x, tm=tm, f=f):
                        if tm == "react":
                            return (d.k == 0) & (d.ret_since_pre <= -x / 100) & f(d)
                        m = d.k.between(0, 2) & (d.ret_since_pre <= -x / 100)
                        fk = d[m].groupby("rep").k.transform("min")
                        first = pd.Series(False, index=d.index); first.loc[fk.index[(d.loc[fk.index, "k"] == fk).to_numpy()]] = True
                        return first & f(d)
                    pid = f"C01_x{x}_{tm}_{L}_{h}"
                    desc = (f"owner scanner: close {'on the react day' if tm == 'react' else 'first within react..react+2'} "
                            f"<= -{x}% vs the pre-report close; context {L}" + (" (PROXY: prior reactions, no EPS)" if L == "L6" else ""))
                    run(pid, "C01", desc, 1, h, sel, P5 if h == "d5" else P,
                        parent=None if L == "L0" else f"C01_x{x}_{tm}_L0_{h}", params={"x": x, "timing": tm, "ctx": L})


def c02(P, P5):
    for s, sd in ((10, 1), (25, 1), (-10, -1), (-25, -1)):
        for agree in (False, True):
            for h in H4:
                def sel(d, s=s, sd=sd, agree=agree):
                    m = (d.k == 0) & ((d.surprise_pct >= s) if sd > 0 else (d.surprise_pct <= s))
                    return m & (np.sign(d.react_ret_pct) == sd) if agree else m
                run(f"C02_s{s}_{'agree' if agree else 'any'}_{h}", "C02", f"react close, EPS surprise {'>=' if sd > 0 else '<='} {s}%, reaction {'agrees' if agree else 'any'}",
                    sd, h, sel, P5 if h == "d5" else P, params={"surprise": s, "agree": agree})


def c03(P, P5):
    for t in (2, 3, 4):
        for dr in (1, -1):
            for sname, sd in (("cont", dr), ("rev", -dr)):
                for h in H4:
                    sel = lambda d, t=t, dr=dr: (d.k == 0) & (dr * d.react_atr >= t)  # noqa: E731
                    run(f"C03_{'up' if dr > 0 else 'dn'}{t}_{sname}_{h}", "C03", f"react close, reaction {'>= +' if dr > 0 else '<= -'}{t} ATR, {sname}",
                        sd, h, sel, P5 if h == "d5" else P, params={"t": t, "dir": dr, "side": sname})


def c06(P, P5):
    for t in (2, 3):
        for dr in (1, -1):
            for d2 in ("same", "opp"):
                for sname, sd in (("cont", dr), ("rev", -dr)):
                    for h in H4:
                        def sel(d, t=t, dr=dr, d2=d2):
                            s2 = np.sign(d.ret_pct) == (dr if d2 == "same" else -dr)
                            return (d.k == 1) & (dr * d.react_atr >= t) & s2
                        run(f"C06_{'up' if dr > 0 else 'dn'}{t}_d2{d2}_{sname}_{h}", "C06",
                            f"close of react+1, reaction {'>= +' if dr > 0 else '<= -'}{t} ATR, day-2 {d2} sign, {sname}", sd, h, sel,
                            P5 if h == "d5" else P, params={"t": t, "dir": dr, "day2": d2, "side": sname})


def c07(P, P5):
    for dr in (1, -1):
        for mk in ("spyup", "spydn"):
            for sname, sd in (("cont", dr), ("rev", -dr)):
                for h in H4:
                    sel = lambda d, dr=dr, mk=mk: (d.k == 0) & (dr * d.react_atr >= 2) & ((d.react_spy >= 0.005) if mk == "spyup" else (d.react_spy <= -0.005))  # noqa: E731
                    run(f"C07_{'up' if dr > 0 else 'dn'}2_{mk}_{sname}_{h}", "C07", f"react close, reaction {'>= +' if dr > 0 else '<= -'}2 ATR, SPY {'>= +0.5%' if mk == 'spyup' else '<= -0.5%'}, {sname}",
                        sd, h, sel, P5 if h == "d5" else P, params={"dir": dr, "mkt": mk, "side": sname})


def c10(P, P5):
    for b in ("ge2", "ge1.5", "le0.5", "le0.3"):
        for dr in (1, -1):
            for sname, sd in (("cont", dr), ("rev", -dr)):
                for h in ("d1", "d3"):
                    def sel(d, b=b, dr=dr):
                        ratio = d.react_atr.abs() / d.typ_move
                        bm = ratio >= float(b[2:]) if b.startswith("ge") else ratio <= float(b[2:])
                        return (d.k == 0) & (np.sign(d.react_atr) == dr) & bm
                    run(f"C10_{b}_{'up' if dr > 0 else 'dn'}_{sname}_{h}", "C10", f"react close, reaction {b} x the name's typical report move, {'up' if dr > 0 else 'down'}, {sname}",
                        sd, h, sel, P, params={"bin": b, "dir": dr, "side": sname})


def c11(P, P5):
    for s in (5, 15):
        for t in (1.5, 3):
            for kind in ("beatdrop", "missrise"):
                for sname in ("fund", "price"):
                    for h in ("d1", "d3", "d5"):
                        dr = -1 if kind == "beatdrop" else 1      # price direction
                        sd = -dr if sname == "fund" else dr
                        def sel(d, s=s, t=t, kind=kind):
                            if kind == "beatdrop":
                                return (d.k == 0) & (d.surprise_pct >= s) & (d.react_atr <= -t)
                            return (d.k == 0) & (d.surprise_pct <= -s) & (d.react_atr >= t)
                        run(f"C11_{kind}_s{s}_t{t}_{sname}_{h}", "C11", f"react close, {'beat >= ' if kind == 'beatdrop' else 'miss <= -'}{s}% but reaction {'<= -' if kind == 'beatdrop' else '>= +'}{t} ATR, side toward {'fundamentals' if sname == 'fund' else 'price'}",
                            sd, h, sel, P5 if h == "d5" else P, params={"s": s, "t": t, "kind": kind, "side": sname})


def c12(P, P5):
    specs = [("streak_any", 1, lambda d: (d.beat == 1) & (d.beat_streak_prior >= 3)),
             ("streak_up", 1, lambda d: (d.beat == 1) & (d.beat_streak_prior >= 3) & (d.react_atr > 0)),
             ("streak_dn", 1, lambda d: (d.beat == 1) & (d.beat_streak_prior >= 3) & (d.react_atr < 0)),
             ("break_any", -1, lambda d: (d.beat == 0) & (d.beat_streak_prior >= 4)),
             ("break_dn", -1, lambda d: (d.beat == 0) & (d.beat_streak_prior >= 4) & (d.react_atr < 0))]
    for nm, sd, f in specs:
        for h in H4:
            run(f"C12_{nm}_{h}", "C12", f"react close, {'>= 4 consecutive beats incl. now' if sd > 0 else '>= 4 prior beats then a miss'} ({nm})",
                sd, h, lambda d, f=f: (d.k == 0) & f(d), P5 if h == "d5" else P, params={"spec": nm})


def c13(P, P5):
    for x in (5, 10):
        for r in (0.5, 0.6):
            for h in H4:
                run(f"C13_x{x}_svr{r}_{h}", "C13", f"react close, drop <= -{x}% vs pre close, FINRA short-volume ratio (pre-report session) >= {r}",
                    1, h, lambda d, x=x, r=r: (d.k == 0) & (d.react_ret_pct <= -x / 100) & (d.pre_svr >= r), P5 if h == "d5" else P,
                    parent=f"C01_x{x}_react_L0_{h}" if x == 5 else None, params={"x": x, "svr": r})


def c14(P, P5):
    for dr in (1, -1):
        for cl in ("top", "bot"):
            for sname, sd in (("cont", dr), ("rev", -dr)):
                for h in ("d1", "d3"):
                    sel = lambda d, dr=dr, cl=cl: (d.k == 0) & (dr * d.react_atr >= 2) & ((d.react_clpos >= 0.8) if cl == "top" else (d.react_clpos <= 0.2))  # noqa: E731
                    run(f"C14_{'up' if dr > 0 else 'dn'}2_cl{cl}_{sname}_{h}", "C14", f"react close, reaction {'>= +' if dr > 0 else '<= -'}2 ATR, close in the {cl} 20% of the range, {sname}",
                        sd, h, sel, P, params={"dir": dr, "clpos": cl, "side": sname})


def c15(P, P5):
    for t in (2, 3):
        for hi in (True, False):
            for h in H4:
                sel = lambda d, t=t, hi=hi: (d.k == 0) & (d.react_atr >= t) & (((d.c >= d.hi52) if hi else (d.c < d.hi52)) & d.hi52.notna())  # noqa: E731
                run(f"C15_up{t}_{'hi52' if hi else 'nohi'}_{h}", "C15", f"react close, reaction >= +{t} ATR, close {'at' if hi else 'below'} a 52-week closing high",
                    1, h, sel, P5 if h == "d5" else P, params={"t": t, "hi52": hi})


def c16(P, P5):
    for dr in (1, -1):
        for sname, sd in (("cont", dr), ("rev", -dr)):
            for h in ("d3", "d5"):
                run(f"C16_{'up' if dr > 0 else 'dn'}3_{sname}_{h}", "C16", f"close of react+5, reaction {'>= +' if dr > 0 else '<= -'}3 ATR, {sname}",
                    sd, h, lambda d, dr=dr: (d.k == 5) & (dr * d.react_atr >= 3), P5 if h == "d5" else P, params={"dir": dr, "side": sname})


def c18(P, P5):
    for dr in (1, -1):
        for vb in ("lo", "hi"):
            for sname, sd in (("cont", dr), ("rev", -dr)):
                for h in ("d1", "d3", "d5"):
                    sel = lambda d, dr=dr, vb=vb: (d.k == 0) & (dr * d.react_atr >= 2) & ((d.react_rvol < 2) if vb == "lo" else (d.react_rvol >= 4))  # noqa: E731
                    run(f"C18_{'up' if dr > 0 else 'dn'}2_rvol{vb}_{sname}_{h}", "C18", f"react close, reaction {'>= +' if dr > 0 else '<= -'}2 ATR, react rvol {'< 2' if vb == 'lo' else '>= 4'}, {sname}",
                        sd, h, sel, P5 if h == "d5" else P, params={"dir": dr, "rvol": vb, "side": sname})


def c19(P, P5):
    for x in (5, 8):
        for h in H4:
            run(f"C19_nonearn_x{x}_{h}", "C19", f"CONTROL: 1-day drop <= -{x}%, no report within +-10 sessions, 1-year return > 0",
                1, h, lambda d, x=x: (~d.near10.astype(bool)) & (d.ret_pct <= -x / 100) & (d.r250 > 0), P5 if h == "d5" else P, params={"x": x})


def _first3(d, x):
    m = d.k.between(0, 2) & (d.ret_since_pre <= -x / 100)
    fk = d[m].groupby("rep").k.transform("min")
    first = pd.Series(False, index=d.index)
    first.loc[fk.index[(d.loc[fk.index, "k"] == fk).to_numpy()]] = True
    return first


def c20(P, P5):
    L3 = lambda d: (d.beat == 1) & (d.prior_beats4 >= 3) & (d.r250 > 0)  # noqa: E731
    st = {"spy5": lambda d: d.spy_r5_pct > 0, "lowvol": lambda d: d.react_rvol < 2, "clhalf": lambda d: d.clpos >= 0.5,
          "all3": lambda d: (d.spy_r5_pct > 0) & (d.react_rvol < 2) & (d.clpos >= 0.5)}
    for x in (5, 8):
        for nm, f in st.items():
            for h in H4:
                run(f"C20_x{x}_L3+{nm}_{h}", "C20", f"owner scanner L3 (first cross within 3 sessions, drop <= -{x}%) + {nm}",
                    1, h, lambda d, x=x, f=f: _first3(d, x) & L3(d) & f(d), P5 if h == "d5" else P,
                    parent=f"C01_x{x}_first3_L3_{h}", params={"x": x, "stack": nm})


def c05(P, P5):
    specs = [("all", lambda d: pd.Series(True, index=d.index)), ("beats", lambda d: d.prior_beats4 >= 3),
             ("r20up", lambda d: d.r20_pct > 0), ("r20dn", lambda d: d.r20_pct < 0)]
    for nm, f in specs:
        for h in ("d3", "d5"):
            run(f"C05a_{nm}_{h}", "C05", f"close 6 sessions before the react day ({nm}); d5 exits at the last pre-report close",
                1, h, lambda d, f=f: (d.k == -6) & f(d), P5 if h == "d5" else P, params={"spec": nm})
    for t, sd in ((10, -1), (20, -1), (-10, 1), (-20, 1)):
        for h in ("d1", "d3"):
            run(f"C05b_r20{t:+d}_{h}", "C05", f"pre-report close, 20-day return {'>= +' if t > 0 else '<= '}{t}%, {'S' if sd < 0 else 'L'} through the report",
                sd, h, lambda d, t=t: (d.k == -1) & ((d.r20_pct >= t / 100) if t > 0 else (d.r20_pct <= t / 100)), P, params={"r20": t})


# ---------------------------------------------------------------- peers (C08)
def c08(a, P, P5):
    rp = a[a.win != "OUT"].pivot_table(index="date", columns="symbol", values="ret_pct", aggfunc="first")
    rp_all = a.pivot_table(index="date", columns="symbol", values="ret_pct", aggfunc="first").sort_index()
    months = sorted(set(d[:7] for d in rp.index))
    peers = {}
    dates = rp_all.index.to_numpy()
    for mo in months:
        prior = rp_all[rp_all.index < mo + "-01"].tail(120)
        ok = prior.notna().sum() >= 100
        X = prior.loc[:, ok].fillna(0).to_numpy()
        if X.shape[1] < 10:
            continue
        X = (X - X.mean(0)) / (X.std(0) + 1e-12)
        C = X.T @ X / len(X)
        np.fill_diagonal(C, -9)
        syms = prior.columns[ok]
        top = np.argsort(-C, axis=1)[:, :5]
        peers[mo] = {syms[i]: list(syms[top[i]]) for i in range(len(syms))}
    a2 = a.reset_index(drop=True)
    key = {(s, d): i for i, (s, d) in enumerate(zip(a2.symbol.to_numpy(), a2.date.to_numpy()))}
    near3 = a2.k.between(-3, 3).to_numpy()
    rows = []
    for _, L in a2[(a2.k == 0) & (a2.react_atr.abs() >= 2)].iterrows():
        pm = peers.get(L.date[:7], {}).get(L.symbol)
        if not pm:
            continue
        for p in pm:
            i = key.get((p, L.date))
            if i is None or near3[i]:
                continue
            rows.append((i, L.react_atr))
    pe = pd.DataFrame(rows, columns=["_i", "lead_atr"])
    pe = pe.loc[pe.groupby("_i").lead_atr.apply(lambda s: s.abs().idxmax())]  # one leader per peer-day (largest)
    lead = pd.Series(pe.lead_atr.to_numpy(), index=pe._i.to_numpy())
    for D in list(P.values()) + list(P5.values()):
        D["lead_atr"] = lead.reindex(D.index).to_numpy()
    for t in (2, 3):
        for dr in (1, -1):
            for st in ("lag", "fol"):
                for sname, sd in (("lead", dr), ("against", -dr)):
                    for h in ("d1", "d3"):
                        def sel(d, t=t, dr=dr, st=st):
                            m = (dr * d.lead_atr >= t)
                            mv = dr * d.ret_atr
                            return m & ((mv < 0.25 * d.lead_atr.abs()) if st == "lag" else (mv >= 0.5 * d.lead_atr.abs()))
                        run(f"C08_lead{'up' if dr > 0 else 'dn'}{t}_{st}_{sname}_{h}", "C08",
                            f"peer close on a correlated leader's react day (leader {'>= +' if dr > 0 else '<= -'}{t} ATR), peer {'lagged' if st == 'lag' else 'followed'}, side {sname}",
                            sd, h, sel, P, params={"t": t, "dir": dr, "state": st, "side": sname})


# ---------------------------------------------------------------- intraday (C04, C09, C17)
def intraday(a):
    r = pd.read_parquet(OUT / "reports.parquet")
    nxt = a.date.shift(-1).where(a.seg.shift(-1) == a.seg)
    r["d2date"] = nxt.to_numpy()[r._i.to_numpy()]
    r["react_atr_"] = r.react_atr
    rd = r[["symbol", "rdate"]].rename(columns={"rdate": "date"}).assign(rk=0)
    r2 = r[["symbol", "d2date", "react_atr_"]].rename(columns={"d2date": "date"}).assign(rk=1).dropna(subset=["date"])
    tags = pd.concat([rd, r2]).drop_duplicates(["symbol", "date"])
    out = {}
    for w in WINS:
        Sn = S.load_snap(w, tods=[1000, 1030, 1100])
        Sn["symbol"] = Sn.symbol.astype(str)
        Sn = Sn.merge(tags, on=["symbol", "date"], how="left")
        out[w] = Sn
    return out


def c04(I):
    for g, dr in ((3, 1), (6, 1), (10, 1), (-3, -1), (-6, -1), (-10, -1)):
        for tod in (1000, 1030):
            for st in ("hold", "fail"):
                sd = dr if st == "hold" else -dr
                for h in ("rod", "d1"):
                    def sel(d, g=g, dr=dr, st=st):
                        m = (d.rk == 0) & (dr * d.gap_pct >= abs(g) / 100)
                        return m & ((dr * d.r_open_atr > 0) if st == "hold" else (dr * d.r_open_atr < 0))
                    run(f"C04_gap{g:+d}_{tod}_{st}_{h}", "C04", f"report day {tod}: gap {'>= +' if dr > 0 else '<= '}{g}%, {'holding' if st == 'hold' else 'failing'} the open, side {'cont' if st == 'hold' else 'fade'}",
                        sd, h, sel, I, tods=(tod,), params={"gap": g, "tod": tod, "state": st})


def c09(I):
    for dr in (1, -1):
        for tod in (1030, 1100):
            for st in ("vwapreclaim", "extreme"):
                sd = -dr if st == "vwapreclaim" else dr
                for h in ("rod", "60"):
                    def sel(d, dr=dr, st=st):
                        m = (d.rk == 0) & (dr * d.gap_atr >= 1)
                        if st == "vwapreclaim":
                            return m & (dr * d.vwap_atr < 0)
                        return m & ((d.pos >= 0.8) if dr > 0 else (d.pos <= 0.2))
                    run(f"C09_gap{'up' if dr > 0 else 'dn'}1_{tod}_{st}_{h}", "C09", f"report day {tod}: gap {'up' if dr > 0 else 'down'} >= 1 ATR, {st}, side {'fade' if st == 'vwapreclaim' else 'cont'}",
                        sd, h, sel, I, tods=(tod,), params={"dir": dr, "tod": tod, "state": st})


def c17(I):
    for dr in (1, -1):
        for st in ("ext", "rev"):
            sd = dr if st == "ext" else -dr
            for h in ("rod", "60"):
                def sel(d, dr=dr, st=st):
                    m = (d.rk == 1) & (dr * d.react_atr_ >= 2)
                    return m & ((dr * d.r_pc_atr >= 0.5) if st == "ext" else (dr * d.r_pc_atr <= -0.5))
                run(f"C17_{'up' if dr > 0 else 'dn'}2_{st}_{h}", "C17", f"day 2 at 10:00 after a {'>= +' if dr > 0 else '<= -'}2 ATR reaction, price {'extends' if st == 'ext' else 'reverses'} >= 0.5 ATR vs the react close",
                    sd, h, sel, I, tods=(1000,), params={"dir": dr, "state": st})


if __name__ == "__main__":
    fams = sys.argv[1:] or ["C01", "C02", "C03", "C05", "C06", "C07", "C10", "C11", "C12", "C13", "C14", "C15", "C16",
                            "C18", "C19", "C20", "C08", "C04", "C09", "C17"]
    a, r = load()
    P, P5 = panels_for(a)
    daily = {"C01": c01, "C02": c02, "C03": c03, "C05": c05, "C06": c06, "C07": c07, "C10": c10, "C11": c11, "C12": c12,
             "C13": c13, "C14": c14, "C15": c15, "C16": c16, "C18": c18, "C19": c19, "C20": c20}
    for f in fams:
        if f in daily:
            if f == "C20" and not any(k.startswith("C01_") for k in RESULTS):
                c01_needed = True
            daily[f](P, P5)
    if "C08" in fams:
        c08(a, P, P5)
    if any(f in fams for f in ("C04", "C09", "C17")):
        I = intraday(a)
        for f, fn in (("C04", c04), ("C09", c09), ("C17", c17)):
            if f in fams:
                fn(I)
    print("patterns scored:", len(RESULTS))
