"""SWARM_1207 lane 'layers': multi-condition stacks on the harness panels (L1 SIZE 10:00, L1b SIZE 11:00, L2 DIRECTION).
Pre-registered in PREREG.md (N = 313 incl. L4 in run_l4.py). Educational only - not financial advice. Research only."""
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "harness"))
import swarmlib as S  # noqa: E402

LANE = "layers"
N_TRIED = 313
WINS = ["T3", "T2", "X"]
OUT = HERE / "library.jsonl"
CAL = {}
ETFS = set("SPY QQQ IWM DIA SMH SOXX SOXL TQQQ SQQQ SPXL XLK XLF XLE XLV XLI XLY XLP XLU XLB XLRE XLC TLT IEF USO GLD "
           "SLV UUP HYG KRE XBI XRT ITB VXX UVXY XOP GDX ARKK EEM FXI TNA TZA UPRO SDS SH SSO QLD PSQ SOXS LABU LABD "
           "TSLL NVDL MDY VTI VOO IVV XHB JETS OIH KWEB FAS FAZ TECL FNGU BITO IBIT UNG SVXY EFA EWZ SLV SPXS".split())
DISP_HI, DISP_LO, SPYRNG_HI, SPYRNG_LO = 0.395, 0.252, 0.386, 0.268


def prep(w, tod, ctx=None):
    P = S.load_snap(w, tods=[tod])
    P["symbol"] = P.symbol.astype(str)
    P["is_etf"] = P.symbol.isin(ETFS)
    if tod == 1000:
        st = P[~P.is_etf & S.default_universe(P)]
        d = st.groupby("date").r_open_atr.std().rename("disp")
        P = P.join(d, on="date")
        P["spyrng10"] = P.spy_rng_atr
    else:
        P = P.join(ctx, on="date")
    mf, ma = P.mfe_rod_atr.to_numpy(float), P.mae_rod_atr.to_numpy(float)
    bad = np.isnan(mf) | np.isnan(ma)
    P["o_t05"] = np.where(bad, np.nan, ((mf >= 0.5) | (ma <= -0.5)).astype(float))
    P["o_t10"] = np.where(bad, np.nan, ((mf >= 1.0) | (ma <= -1.0)).astype(float))
    P["rng_fwd"] = np.where(bad, np.nan, mf - ma)
    return P


# ------------------------------------------------------------------------------------------------ conditions
BUSY = {
    "BIGOPEN": ("s", "moved >= 1 ATR from the open by 10:00 (either way)", lambda P: P.r_open_atr.abs() >= 1),
    "RVOL15": ("s", "volume so far >= 1.5x normal", lambda P: P.rvol_t >= 1.5),
    "GAPBIG": ("s", "opening gap >= 0.84 ATR (either way)", lambda P: P.gap_atr.abs() >= 0.84),
    "RNGWIDE": ("s", "today's range so far >= 1.5 ATR", lambda P: P.rng_atr >= 1.5),
    "SPYRNG_HI": ("m", f"SPY 09:30-10:00 range >= {SPYRNG_HI} ATR (busy index morning)", lambda P: P.spyrng10 >= SPYRNG_HI),
    "DISPHI": ("m", f"10:00 dispersion of stock moves >= {DISP_HI} ATR", lambda P: P.disp >= DISP_HI),
}
QUIET = {
    "SPYRNG_LO": ("m", f"SPY 09:30-10:00 range <= {SPYRNG_LO} ATR (quiet index morning)", lambda P: P.spyrng10 <= SPYRNG_LO),
    "DISPLO": ("m", f"10:00 dispersion <= {DISP_LO} ATR", lambda P: P.disp <= DISP_LO),
    "RNGQUIET": ("s", "today's range so far < 0.47 ATR", lambda P: P.rng_atr < 0.47),
    "RVOLLO": ("s", "volume so far < 0.63x normal", lambda P: P.rvol_t < 0.63),
}
B11 = {
    "SHOCKHR": ("s", "moved >= 1 ATR (either way) between 10:00 and 11:00", lambda P: P.r60_atr.abs() >= 1),
    "EXT": ("s", ">= 2 ATR from the prior close at 11:00 (either way)", lambda P: P.r_pc_atr.abs() >= 2),
    "RVOL15": ("s", "volume so far >= 1.5x normal", lambda P: P.rvol_t >= 1.5),
    "SPYRNG_HI10": ("m", "SPY 09:30-10:00 range >= 0.386 ATR", lambda P: P.spyrng10 >= SPYRNG_HI),
    "DISPHI10": ("m", "10:00 dispersion >= 0.395 ATR", lambda P: P.disp >= DISP_HI),
}
SIZE_OUT = {"t05": "touch +-0.5 ATR either way by 15:55", "t10": "touch +-1 ATR either way by 15:55",
            "rngmed": "rest-of-day range above the T3 10:00 median"}
MECH_SIZE = ("Volatility clusters: stock-level (big open move, heavy volume, gap, wide range) and market-level (busy SPY "
             "morning, high dispersion) readings of how much information is arriving each predict a wider rest of day; "
             "if they measure partly different things, stacking them should raise the chance of a big afternoon range.")
MECH_QUIET = "Quiet tapes and quiet names stay quiet (volatility clustering, low information flow)."


def straddle(f):
    out = {}
    f = f[~np.isnan(f)]
    for exp in (2, 7):
        xs, ys = zip(*S.option_ret_curve("A", 0.5, 0, exp))
        v = (np.interp(np.clip(f, xs[0], xs[-1]), xs, ys) + np.interp(np.clip(-f, xs[0], xs[-1]), xs, ys)) / 2
        out[f"straddle_{exp}dte_est_mean_pct"] = round(float(v.mean()), 1) if len(v) else None
    out["note"] = "rough same-day 0.50-delta straddle from the chooser cube (lane A method); OPTIMISTIC: no IV repricing"
    return out


def size_eval(U, m, ocol, mirror, kind, rng_med=None):
    """U = universe rows (one window, one tod); m = event mask; ocol in t05 / t10 / rngmed; mirror = quiet (stays inside)."""
    if ocol == "rngmed":
        h = np.where(np.isnan(U.rng_fwd), np.nan, (U.rng_fwd > rng_med).astype(float))
    else:
        h = U[f"o_{ocol}"].to_numpy(float)
    if mirror:
        h = 1 - h
    ok = ~np.isnan(h)
    U = U.assign(_h=h)[ok]
    m = np.asarray(m)[ok]
    ev = U[m]
    res = {"n": int(len(ev)), "days": int(ev.date.nunique())}
    if len(ev) < 5:
        return res
    base = float(U._h.mean()); hit = float(ev._h.mean())
    db = U.groupby("date")._h.mean().rename("_b")
    e2 = ev.join(db, on="date")
    zdm, _ = S.day_z(e2._h - e2._b, e2.date)
    zsl, _ = S.day_z(ev._h - base, ev.date)
    z = zsl if kind == "m" else zdm
    fa = ev.f_rod_atr.to_numpy(float)
    res.update({"base": round(base, 4), "hit": round(hit, 4), "lift": round(hit - base, 4),
                "lift_dm": round(float((e2._h - e2._b).mean()), 4), "z_dm": round(z, 2),
                "z_kind": "z_slot (market condition in stack)" if kind == "m" else "day-matched",
                "z_daymatched": round(zdm, 2) if zdm == zdm else None, "z_slot": round(zsl, 2),
                "mean_atr": round(float(np.nanmean(np.abs(fa))), 4), "base_mean_abs_atr": round(float(np.nanmean(np.abs(U.f_rod_atr))), 4),
                "mean_pct": round(float(np.nanmean(np.abs(ev.f_rod_pct))) * 100, 3),
                "median_atr": round(float(np.nanmedian(np.abs(fa))), 4),
                "mean_rng_fwd_atr": round(float(np.nanmean(ev.rng_fwd)), 4), "base_rng_fwd_atr": round(float(np.nanmean(U.rng_fwd)), 4),
                "stock_r": None, "options": straddle(fa), "base_options": None})
    if S.window_of(ev.date[:1])[0] == "X":
        sub = S.x_sub(ev.date)
        res["x_sub_hit"] = {k: round(float(g.mean()), 4) for k, g in pd.Series(ev._h.to_numpy()).groupby(sub)}
    return res


def rec_base(pid, fam, desc, side, horizon, outcome, tods, mech, wins, extra=None):
    rec = {"lane": LANE, "pattern_id": pid, "family": fam, "desc": desc, "side": side, "horizon": horizon,
           "outcome": outcome, "tods": tods, "n_tried_lane": N_TRIED, "mechanism": mech, "windows": wins,
           "ts": pd.Timestamp.utcnow().strftime("%Y-%m-%dT%H:%MZ"), "disclaimer": "Educational only - not financial advice."}
    rec.update(S.classify(wins, N_TRIED))
    if extra:
        rec.update(extra)
    return rec


def run_size(PP, conds, fam, tod, outs, mirror, mech, with_counts=True, count_bins=None):
    names = list(conds)
    recs = []
    rng_med = float(np.nanmedian(PP["T3"]["U_all"].rng_fwd)) if "rngmed" in outs else None
    masks = {w: {k: conds[k][2](PP[w]["U_stk"]).to_numpy() for k in names} for w in WINS}
    masks_all = {w: {k: conds[k][2](PP[w]["U_all"]).to_numpy() for k in names} for w in WINS}
    singles = {}
    combos = [c for r in (1, 2, 3) for c in itertools.combinations(names, r)]
    for combo in combos:
        kind = "m" if any(conds[k][0] == "m" for k in combo) else "s"
        for o in outs:
            wins = {}
            for w in WINS:
                if kind == "m":
                    U = PP[w]["U_stk"]; m = np.logical_and.reduce([masks[w][k] for k in combo])
                else:
                    U = PP[w]["U_all"]; m = np.logical_and.reduce([masks_all[w][k] for k in combo])
                wins[w] = size_eval(U, m, o, mirror, kind, rng_med)
            if len(combo) == 1:
                singles[(combo[0], o)] = wins
            add = {}
            if len(combo) > 1:
                for w in WINS:
                    hs = [singles[(k, o)][w].get("hit") for k in combo]
                    if wins[w].get("hit") is not None and all(x is not None for x in hs):
                        add[w] = round(wins[w]["hit"] - max(hs), 4)
            desc = " AND ".join(conds[k][1] for k in combo) + f" -> {('stays inside: NOT ' if mirror else '')}{SIZE_OUT[o]}"
            r = rec_base(f"{fam}|{'+'.join(combo)}|{o}", fam, desc, 1, "rod", f"size:{o}{':mirror' if mirror else ''}", [tod],
                         mech, wins, {"layers": list(combo), "n_conditions": len(combo), "stack_adds_over_best_part": add,
                                      "note": "SIZE (either-way) outcome: stock_r not applicable; options = rough straddle"})
            recs.append(r)
    if with_counts:
        for o in outs:
            cnt = {w: sum(masks[w][k].astype(int) for k in names) for w in WINS}
            for lab, lo, hi in count_bins:
                wins = {w: size_eval(PP[w]["U_stk"], (cnt[w] >= lo) & (cnt[w] <= hi), o, mirror, "m", rng_med) for w in WINS}
                r = rec_base(f"{fam}|count={lab}|{o}", fam + "_count", f"{lab} of [{', '.join(names)}] aligned -> {SIZE_OUT[o]}"
                             + (" (mirrored: stays inside)" if mirror else ""), 1, "rod", f"size:{o}{':mirror' if mirror else ''}",
                             [tod], mech, wins, {"layers": names, "count_bucket": lab})
                recs.append(r)
    return recs


# ------------------------------------------------------------------------------------------------ logistic models
SZ_FEATS = ["a_ropen", "a_gap", "rng_atr", "lrvol", "a_r30", "a_vwap", "pos", "pd_range_atr", "a_pdret", "atr_pct",
            "spyrng10", "disp", "a_spyopen", "br_dist"]
DIR_FEATS = ["r_open_atr", "gap_atr", "vwap_atr", "r30_atr", "pos", "pd_ret_atr", "r5_pct", "r20_pct", "streak",
             "spy_r_open_atr", "br_open", "rs_spy", "orh_atr", "orl_atr", "lrvol", "rng_atr"]


def feats(P):
    P = P.copy()
    P["a_ropen"] = P.r_open_atr.abs(); P["a_gap"] = P.gap_atr.abs(); P["lrvol"] = np.log(P.rvol_t.clip(0.01, 100))
    P["a_r30"] = P.r30_atr.abs(); P["a_vwap"] = P.vwap_atr.abs(); P["a_pdret"] = P.pd_ret_atr.abs()
    P["a_spyopen"] = P.spy_r_open_atr.abs(); P["br_dist"] = (P.br_open - 0.5).abs()
    P["rs_spy"] = P.r_pc_pct - P.spy_r_pc_pct
    return P


class Prep:
    def __init__(self, X3, cols):
        self.cols = cols
        self.lo = X3[cols].quantile(0.01); self.hi = X3[cols].quantile(0.99)
        Z = X3[cols].clip(self.lo, self.hi, axis=1)
        self.mu = Z.mean(); self.sd = Z.std().replace(0, 1)

    def __call__(self, X):
        Z = X[self.cols].clip(self.lo, self.hi, axis=1)
        return ((Z - self.mu) / self.sd).fillna(0).to_numpy()


def calib_table(U, score, y, cuts):
    b = np.digitize(score, cuts)
    df = pd.DataFrame({"b": b, "p": score, "y": y}).dropna()
    return [{"decile": int(k) + 1, "pred": round(float(g.p.mean()), 4), "real": round(float(g.y.mean()), 4), "n": int(len(g))}
            for k, g in df.groupby("b")]


def main():
    t0 = time.time()
    if OUT.exists():
        OUT.unlink()
    recs = []
    # ---------------- L1 10:00
    PP = {}
    for w in WINS:
        P = prep(w, 1000)
        um = S.default_universe(P)
        PP[w] = {"U_all": P[um].reset_index(drop=True), "U_stk": P[um & ~P.is_etf].reset_index(drop=True)}
        PP[w]["ctx"] = P[["date", "disp", "spyrng10"]].drop_duplicates("date").set_index("date")
        print(w, len(PP[w]["U_all"]), round(time.time() - t0), flush=True)
    recs += run_size(PP, BUSY, "L1_busy", 1000, ["t05", "t10", "rngmed"], False, MECH_SIZE, True,
                     [("0", 0, 0), ("1", 1, 1), ("2", 2, 2), ("3", 3, 3), ("4+", 4, 9)])
    recs += run_size(PP, QUIET, "L1_quiet", 1000, ["t05", "t10", "rngmed"], True, MECH_QUIET, True,
                     [("0", 0, 0), ("1", 1, 1), ("2", 2, 2), ("3+", 3, 9)])
    print("L1", len(recs), round(time.time() - t0), flush=True)
    # ---------------- logistic SIZE
    from sklearn.linear_model import LogisticRegression
    from sklearn.ensemble import HistGradientBoostingClassifier
    F = {w: feats(PP[w]["U_stk"]) for w in WINS}
    tr = F["T3"][F["T3"].o_t05.notna()]
    pz = Prep(tr, SZ_FEATS)
    lr = LogisticRegression(max_iter=500, C=1.0).fit(pz(tr), tr.o_t05.to_numpy())
    sc = {w: lr.predict_proba(pz(F[w]))[:, 1] for w in WINS}
    cuts = np.quantile(sc["T3"], np.arange(0.1, 1.0, 0.1))
    CAL["size_logistic_t05"] = {"coef": dict(zip(SZ_FEATS, np.round(lr.coef_[0], 4).tolist())),
                                "deciles": {w: calib_table(F[w], sc[w], F[w].o_t05.to_numpy(float), cuts) for w in WINS}}
    rng_med = float(np.nanmedian(PP["T3"]["U_all"].rng_fwd))
    for lab, mfn, mirror in (("top10", lambda s: s >= cuts[-1], False), ("bottom10", lambda s: s < cuts[0], True)):
        for o in ("t05", "t10", "rngmed"):
            wins = {w: size_eval(F[w], mfn(sc[w]), o, mirror, "m", rng_med) for w in WINS}
            recs.append(rec_base(f"L1_logit|{lab}|{o}", "L1_logit", f"SIZE logistic score (14 features, fit on T3) {lab} decile -> "
                                 f"{'NOT ' if mirror else ''}{SIZE_OUT[o]}", 1, "rod", f"size:{o}{':mirror' if mirror else ''}", [1000],
                                 MECH_SIZE, wins, {"note": "score uses market features -> z_slot"}))
    print("L1 logit", len(recs), round(time.time() - t0), flush=True)
    # ---------------- L1b 11:00
    ctx = {w: PP[w]["ctx"] for w in WINS}
    PP11 = {}
    for w in WINS:
        P = prep(w, 1100, ctx[w])
        um = S.default_universe(P)
        PP11[w] = {"U_all": P[um].reset_index(drop=True), "U_stk": P[um & ~P.is_etf].reset_index(drop=True)}
    recs += run_size(PP11, B11, "L1b_busy11", 1100, ["t05"], False, MECH_SIZE, True,
                     [("0", 0, 0), ("1", 1, 1), ("2", 2, 2), ("3+", 3, 9)])
    del PP11
    print("L1b", len(recs), round(time.time() - t0), flush=True)
    # ---------------- L2 direction (harness evaluate, full payoff)
    VOTES = {
        "S1": (-1, "gap down >= 1% and still below the open", lambda P: (P.gap_pct <= -0.01) & (P.r_open_pct < 0)),
        "S2": (-1, "gap up >= 1%, fully filled (below prior close)", lambda P: (P.gap_pct >= 0.01) & (P.r_pc_pct < 0)),
        "S3": (-1, "SPY down >= 0.3 ATR from open, stock up >= 0.5 ATR (green on red)", lambda P: (P.spy_r_open_atr <= -0.3) & (P.r_open_atr >= 0.5)),
        "S4": (-1, "SPY up >= 0.3 ATR from open, stock down >= 0.5 ATR (red on green)", lambda P: (P.spy_r_open_atr >= 0.3) & (P.r_open_atr <= -0.5)),
        "S5": (-1, "stock up >= 1 ATR from the open", lambda P: P.r_open_atr >= 1),
        "L1": (1, "gap up >= 1% and still above the open", lambda P: (P.gap_pct >= 0.01) & (P.r_open_pct > 0)),
    }
    MECH_DIR = ("Directional readings from lanes A / D (gap follow-through, fades of moves against the tape). If each "
                "carries a small real edge, agreeing votes should add up.")
    D = {w: feats(PP[w]["U_all"]) for w in WINS}
    vm = {w: {k: v[2](D[w]).to_numpy() for k, v in VOTES.items()} for w in WINS}
    for h in ("rod", "60"):
        for k, (sd, d, fn) in VOTES.items():
            r = S.evaluate_all(lambda w, P, k=k: vm[w][k], lane=LANE, pattern_id=f"L2|{k}|{h}", family="L2_dir_single", side=sd,
                               horizon=h, outcome="dir", tods=[1000], n_tried=N_TRIED, desc=d, mechanism=MECH_DIR, panels=D)
            r["layers"] = [k]; recs.append(r)
        for a, b in itertools.combinations(["S1", "S2", "S3", "S4", "S5"], 2):
            r = S.evaluate_all(lambda w, P, a=a, b=b: vm[w][a] & vm[w][b], lane=LANE, pattern_id=f"L2|{a}+{b}|{h}",
                               family="L2_dir_pair", side=-1, horizon=h, outcome="dir", tods=[1000], n_tried=N_TRIED,
                               desc=VOTES[a][1] + " AND " + VOTES[b][1], mechanism=MECH_DIR, panels=D)
            r["layers"] = [a, b]; recs.append(r)
        net = {w: vm[w]["L1"].astype(int) - sum(vm[w][k].astype(int) for k in ["S1", "S2", "S3", "S4", "S5"]) for w in WINS}
        for lab, lo, hi, sd in (("<=-2", -9, -2, -1), ("-1", -1, -1, -1), ("0", 0, 0, 1), ("+1", 1, 9, 1)):
            r = S.evaluate_all(lambda w, P, lo=lo, hi=hi: (net[w] >= lo) & (net[w] <= hi), lane=LANE, pattern_id=f"L2|net={lab}|{h}",
                               family="L2_dir_count", side=sd, horizon=h, outcome="dir", tods=[1000], n_tried=N_TRIED,
                               desc=f"net direction vote {lab} (long votes minus short votes)", mechanism=MECH_DIR, panels=D)
            r["count_bucket"] = lab; recs.append(r)
        # models
        y3 = (D["T3"][f"f_{h}_atr"] > 0).astype(float).where(D["T3"][f"f_{h}_atr"].notna())
        tr = D["T3"][y3.notna()]; ytr = y3[y3.notna()].to_numpy()
        pd_ = Prep(tr, DIR_FEATS)
        models = {"logit": LogisticRegression(max_iter=500).fit(pd_(tr), ytr),
                  "gbm": HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=31,
                                                        min_samples_leaf=500, random_state=7).fit(pd_(tr), ytr)}
        for mn, mdl in models.items():
            s = {w: mdl.predict_proba(pd_(D[w]))[:, 1] for w in WINS}
            c = np.quantile(s["T3"], np.arange(0.1, 1.0, 0.1))
            CAL[f"dir_{mn}_{h}"] = {"deciles": {w: calib_table(D[w], s[w], (D[w][f"f_{h}_atr"] > 0).astype(float).where(D[w][f"f_{h}_atr"].notna()).to_numpy(), c) for w in WINS}}
            if mn == "logit":
                CAL[f"dir_{mn}_{h}"]["coef"] = dict(zip(DIR_FEATS, np.round(mdl.coef_[0], 4).tolist()))
            for lab, sd, fm in (("top10", 1, lambda x: x >= c[-1]), ("bottom10", -1, lambda x: x < c[0])):
                r = S.evaluate_all(lambda w, P, fm=fm: fm(s[w]), lane=LANE, pattern_id=f"L2|{mn}|{lab}|{h}", family="L2_dir_model",
                                   side=sd, horizon=h, outcome="dir", tods=[1000], n_tried=N_TRIED,
                                   desc=f"direction {mn} score (16 features, fit on T3) {lab} decile, traded {'long' if sd > 0 else 'short'}",
                                   mechanism=MECH_DIR, panels=D)
                recs.append(r)
        print("L2", h, len(recs), round(time.time() - t0), flush=True)
    for r in recs:
        S.write_result(r, OUT)
    json.dump(CAL, open(HERE / "calibration_models.json", "w"), indent=1)
    print("done", len(recs), round(time.time() - t0))


if __name__ == "__main__":
    main()
