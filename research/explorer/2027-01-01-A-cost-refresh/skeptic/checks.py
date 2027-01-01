"""A22 cost refresh - adversarial skeptic. Every check here is [added]: beyond the PREREG plan, counted, NO verdict.
Live (paper, run 1), 10 journals, costs in. Research only: reads the pack, writes skeptic/checks.json + small csv.
Usage: python checks.py [PACK_DIR]. Educational only - not financial advice."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(HERE + "/../../../..")
PACK = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/-home-user-MCF/2d099b3b-c492-519d-ae2f-4a83d6a91648/scratchpad/pack"
CELLS = json.load(open(ROOT + "/research/primshorts_1126/cells_live.json"))
PB = [5, 10, 20, 50, 100, 1e9]; PBL = ["5-10", "10-20", "20-50", "50-100", "100+"]
BORROW = 1.2e-4
OUT = {}; CONFIGS = []
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60); pd.set_option("display.max_rows", 200)


def cfg(name):
    CONFIGS.append(name); print(f"\n=== [added] #{len(CONFIGS)} {name} ===")


def pbucket(p): return pd.cut(np.asarray(p, float), PB, labels=PBL, right=False).astype(str)


def predict(cells, price, risk, kind):
    pb = pbucket(price); w = np.asarray(risk, float) / np.asarray(price, float) * 1e4
    ab = np.array([cells.get(f"{a}|{k}", cells[f"*|{k}"])[:2] for a, k in zip(pb, np.asarray(kind).astype(str))])
    return ab[:, 0] / w + ab[:, 1]


def fit(g, lo=None, hi=None):
    """spec v1 (calib_live.fit): cost_R = a / width_bps + b per price bucket x kind, kind fallback under 50 trades."""
    if lo is None: lo, hi = g.real_R.quantile([0.01, 0.99])
    g = g.assign(y=g.real_R.clip(lo, hi)); cells = {}
    def ols(q):
        X = np.c_[1.0 / q.w_bps.to_numpy(), np.ones(len(q))]
        a, b = np.linalg.lstsq(X, q.y.to_numpy(), rcond=None)[0]; return [float(a), float(b), int(len(q))]
    for k, q in g.groupby("kind"): cells[f"*|{k}"] = ols(q)
    for (pb, k), q in g.groupby(["pb", "kind"]):
        if len(q) >= 50: cells[f"{pb}|{k}"] = ols(q)
    return cells


S = pd.read_parquet(PACK + "/scored.parquet")
LO, HI = S.loc[S.window == "FIT", "real_R"].quantile([0.01, 0.99])
S["y"] = S.real_R.clip(LO, HI); S["E"] = S.liveL_R - S.y
S["cell"] = S.pb + "|" + S.kind
S["fam"] = np.where(S.strategy.str.contains("holdtr"), "holdtr", "other")
T = S[S.window == "TEST"].copy(); F = S[S.window == "FIT"].copy(); G = S[S.window == "GAP"].copy()
DATES = np.array(sorted(T.date.unique())); ND = len(DATES)
RNG = np.random.default_rng(20270101); DRAWS = RNG.integers(0, ND, (2000, ND))
W = np.stack([np.bincount(d, minlength=ND) for d in DRAWS]).astype(float)      # 2000 x 21 date weights (A3 draws)
print("bounds", round(LO, 5), round(HI, 5), "TEST", len(T), "FIT", len(F), "sessions", ND)


def boot(df, col="E", dates=DATES, w=W):
    """session-clustered mean of col with the A3 draws -> (mean, lo5, hi95, session t, n)."""
    g = df.groupby("date")[col].agg(["sum", "count"]).reindex(dates).fillna(0.0)
    s, c = g["sum"].to_numpy(), g["count"].to_numpy()
    m = (w @ s) / np.maximum(w @ c, 1e-12)
    sm = (s[c > 0] / c[c > 0]); t = sm.mean() / (sm.std(ddof=1) / np.sqrt(len(sm))) if len(sm) > 2 else np.nan
    return dict(E=float(s.sum() / c.sum()), lo=float(np.percentile(m, 5)), hi=float(np.percentile(m, 95)), t=float(t), n=int(c.sum()))


def show(d, nd=4): return {k: (round(v, nd) if isinstance(v, float) else v) for k, v in d.items()}


base = boot(T); print("pooled", show(base)); stops = boot(T[T.kind == "stop"]); print("stops", show(stops))
OUT["reference"] = dict(pooled=base, stops=stops, lo=float(LO), hi=float(HI))

# ---------------------------------------------------------------------------------------------------------------------
cfg("spot-check: 10 TEST trades rebuilt by hand from live.parquet + exitbars.parquet + cells_live.json")
RAW = pd.read_parquet(PACK + "/live.parquet"); XB = pd.read_parquet(PACK + "/exitbars.parquet").drop_duplicates("k")
rs = np.random.default_rng(7)
pick = []
for kind, n in [("stop", 4), ("market", 3), ("target", 3)]:
    q = T[T.kind == kind]; pick += list(q.k.iloc[rs.choice(len(q), n, replace=False)])
rows = []
for k in pick:
    r = RAW[RAW.k == k].iloc[0]; xb = XB[XB.k == k]; xo = float(xb.x_open.iloc[0]) if len(xb) else np.nan
    s = int(r.side); sh = abs(int(r.shares)); p = float(r.ref_price); risk = abs(p - float(r.stop))
    kind = {"stop": "stop", "target": "target", "flatten": "market", "timestop": "market", "spy_exit": "market"}[r.exit_reason]
    ent_slip = s * (float(r.entry) - p)                                    # paid vs decision-bar close, $/share
    if kind == "stop":
        eng = min(xo, float(r.stop)) if s > 0 else max(xo, float(r.stop)); x_slip = s * (eng - float(r.exit))
    elif kind == "market": x_slip = s * (xo - float(r.exit))
    else: x_slip = 0.0
    fees_ps = float(r.lr8_usd) / sh; borrow = BORROW * p if s < 0 else 0.0
    real_ps = ent_slip + x_slip + fees_ps + borrow; real_R = real_ps / risk
    # independent rebuild of the LR8 charge (entry 1 bp; stop max(2c, 4 bp); market max(1c, 1 bp); target 0) - fees excluded
    lr8_min = 1e-4 * float(r.entry) + (max(0.02, 4e-4 * float(r.exit)) if kind == "stop" else max(0.01, 1e-4 * float(r.exit)) if kind == "market" else 0.0)
    w = risk / p * 1e4; pb = pbucket([p])[0]; a, b = CELLS.get(f"{pb}|{kind}", CELLS[f"*|{kind}"])[:2]
    pred = a / w + b; E = pred - min(max(real_R, LO), HI)
    sc = T[T.k == k].iloc[0]
    rows.append(dict(k=k[:48], kind=kind, side=s, ref=p, entry=float(r.entry), stop=round(float(r.stop), 4), exit=float(r.exit), x_open=xo,
                     sh=sh, ent_slip_c=round(100 * ent_slip, 2), x_slip_c=round(100 * x_slip, 2), lr8_c=round(100 * fees_ps, 2),
                     lr8_min_c=round(100 * lr8_min, 2), real_R=round(real_R, 4), pred_R=round(pred, 4), E=round(E, 4),
                     E_scored=round(float(sc.E), 4), diff=round(E - float(sc.E), 6)))
sp = pd.DataFrame(rows); print(sp.to_string()); sp.to_csv(HERE + "/spotcheck.csv", index=False)
OUT["spotcheck"] = dict(n=len(sp), max_abs_diff=float(sp["diff"].abs().max()), fees_below_min=int((sp.lr8_c < sp.lr8_min_c - 0.01).sum()))

# ---------------------------------------------------------------------------------------------------------------------
cfg("leave-one-session-out, pooled E and stop E")
def loo(df, key, col="E"):
    tot = df[col].sum(); n = len(df); g = df.groupby(key)[col].agg(["sum", "count"])
    return ((tot - g["sum"]) / (n - g["count"])).sort_values()
l1 = loo(T, "date"); l2 = loo(T[T.kind == "stop"], "date")
print("pooled LOSO min/max", l1.round(4).iloc[[0, -1]].to_dict(), "| n beyond -0.015:", int((l1 < -0.015).sum()), "of", len(l1))
print("stops LOSO min/max", l2.round(4).iloc[[0, -1]].to_dict())
OUT["loso"] = dict(pooled_min=float(l1.min()), pooled_max=float(l1.max()), pooled_min_date=l1.idxmin(), pooled_max_date=l1.idxmax(),
                   n_beyond_015=int((l1 < -0.015).sum()), stops_min=float(l2.min()), stops_max=float(l2.max()))
cfg("leave-one-account-out, pooled E and stop E")
l1 = loo(T, "account"); l2 = loo(T[T.kind == "stop"], "account")
print(pd.DataFrame({"pooled_without": l1, "stops_without": l2, "n": T.groupby("account").size(), "E_acct": T.groupby("account").E.mean(),
                    "stopE_acct": T[T.kind == "stop"].groupby("account").E.mean(), "n_stop": T[T.kind == "stop"].groupby("account").size()}).round(4).to_string())
OUT["loao"] = dict(pooled_min=float(l1.min()), pooled_max=float(l1.max()), stops_min=float(l2.min()), stops_max=float(l2.max()),
                   stopE_by_account=T[T.kind == "stop"].groupby("account").E.mean().round(4).to_dict())
cfg("equal weights: mean of session means, mean of account means")
es = T.groupby("date").E.mean(); ea = T.groupby("account").E.mean()
print("session-mean E", round(es.mean(), 4), "median", round(es.median(), 4), "| account-mean E", round(ea.mean(), 4), "accounts negative", int((ea < 0).sum()), "of", len(ea))
OUT["equal_weight"] = dict(session_mean=float(es.mean()), session_median=float(es.median()), account_mean=float(ea.mean()), accounts_negative=int((ea < 0).sum()))

# ---------------------------------------------------------------------------------------------------------------------
cfg("clip variants and medians for stop E (is the stop miss a tail or a location shift?)")
res = {}
for nm, (a, b) in {"0.5/99.5": (0.005, 0.995), "1/99 (A1)": (0.01, 0.99), "2.5/97.5": (0.025, 0.975), "5/95": (0.05, 0.95), "10/90": (0.10, 0.90)}.items():
    lo, hi = F.real_R.quantile([a, b])
    res[nm] = dict(pooled=float((T.liveL_R - T.real_R.clip(lo, hi)).mean()), stops=float((T.liveL_R - T.real_R.clip(lo, hi))[T.kind == "stop"].mean()),
                   fit_pooled=float((F.liveL_R - F.real_R.clip(lo, hi)).mean()), fit_stops=float((F.liveL_R - F.real_R.clip(lo, hi))[F.kind == "stop"].mean()))
res["median real cost, stops (R)"] = dict(FIT=float(F[F.kind == "stop"].real_R.median()), TEST=float(T[T.kind == "stop"].real_R.median()))
res["median E, stops"] = dict(FIT=float((F.liveL_R - F.real_R)[F.kind == "stop"].median()), TEST=float((T.liveL_R - T.real_R)[T.kind == "stop"].median()))
print(pd.DataFrame(res).T.round(4).to_string()); OUT["clip_variants"] = res

# ---------------------------------------------------------------------------------------------------------------------
cfg("timeline of stop E and its parts by period (when did the stop gap open: 11-20 rounding rule, GAP week, 12-02 ARENA?)")
def period(d):
    return np.where(d < "2026-11-20", "1 FIT to 11-19", np.where(d <= "2026-11-25", "2 FIT 11-20..11-25", np.where(d <= "2026-12-01", "3 GAP",
           np.where(d <= "2026-12-16", "4 TEST 12-02..12-16", "5 TEST 12-17..12-31"))))
S["period"] = period(S.date.to_numpy().astype(str))
st = S[S.kind == "stop"].copy()
# stop exit slip against the modelled stop, and against the broker stop under the rounding rule in force on the day
cents = st.stop * 100
old_px = np.round(cents) / 100                                        # round(x, 2) up to 11-19
new_px = np.where(st.side > 0, np.floor(cents + 1e-6), np.ceil(cents - 1e-6)) / 100   # away from price from 11-20
st["broker_stop"] = np.where(st.date < "2026-11-20", old_px, new_px)
st["round_c"] = 100 * st.side * (st.stop - st.broker_stop)            # cents the broker stop sits beyond the modelled stop (+ = cost)
st["round_new_c"] = 100 * st.side * (st.stop - new_px); st["round_old_c"] = 100 * st.side * (st.stop - old_px)
gap = np.where(st.side > 0, st.x_open < st.stop, st.x_open > st.stop)
st["gapped"] = gap
st["slip_c"] = 100 * st.side * (np.where(st.side > 0, np.minimum(st.x_open, st.stop), np.maximum(st.x_open, st.stop)) - st.exit)
st["slip_net_c"] = st.slip_c - np.where(gap, 0.0, st.round_c)          # slip beyond the broker stop (no rounding part)
st["round_R"] = np.where(gap, 0.0, st.round_c) / 100 / st.risk_ps
st["slip_R"] = st.slip_c / 100 / st.risk_ps; st["slip_net_R"] = st.slip_net_c / 100 / st.risk_ps
st["fee_R"] = st.ext_R - st.slip_R
tl = st.groupby("period").agg(n=("E", "size"), sessions=("date", "nunique"), E=("E", "mean"), real_R=("y", "mean"), pred_R=("liveL_R", "mean"),
                              ent_R=("ent_R", "mean"), slip_R=("slip_R", "mean"), round_R=("round_R", "mean"), slip_net_R=("slip_net_R", "mean"),
                              fee_R=("fee_R", "mean"), slip_c_med=("slip_c", "median"), slip_net_c_med=("slip_net_c", "median"),
                              round_c=("round_c", "mean"), gapped=("gapped", "mean"), w_bps_med=("w_bps", "median"))
print(tl.round(4).to_string()); tl.round(5).to_csv(HERE + "/timeline_stops.csv")
OUT["timeline_stops"] = tl.round(5).reset_index().to_dict("records")
# mechanical size of the rounding rule on TEST stops: (floor/ceil away) minus round(x, 2), in R
tt = st[st.window == "TEST"]
mech = ((tt.round_new_c - tt.round_old_c) / 100 / tt.risk_ps)
ff = st[st.window == "FIT"]; share_new = float((ff.date >= "2026-11-20").mean())
OUT["rounding"] = dict(mech_R_per_stop_TEST=float(mech.mean()), mech_c=float((tt.round_new_c - tt.round_old_c).mean()),
                       fit_stops_under_new_rule_share=share_new,
                       unmodelled_in_frozen_cells_R=float(mech.mean() * (1 - share_new)))
print("rounding rule: mechanical +%.4fR per TEST stop (%.2fc); share of FIT stops already under it %.1f%% -> not in the frozen cells: %.4fR"
      % (mech.mean(), (tt.round_new_c - tt.round_old_c).mean(), 100 * share_new, mech.mean() * (1 - share_new)))
# same by weeks, all kinds, for the per-kind E series
S["week"] = pd.to_datetime(S.date).dt.to_period("W-FRI").astype(str).str[-10:]
wk = S.pivot_table(index="week", columns="kind", values="E", aggfunc="mean").round(4); wk["n"] = S.groupby("week").size(); wk["sessions"] = S.groupby("week").date.nunique()
print(wk.to_string()); wk.to_csv(HERE + "/weeks_kind.csv")

# ---------------------------------------------------------------------------------------------------------------------
cfg("entry leg by exit kind: is the stop miss an execution cost or a re-sorting of the decision-to-fill drift between exit kinds?")
S["hold_min"] = (pd.to_datetime(S.exit_time.astype(str), utc=True, format="mixed") - pd.to_datetime(S.entry_time.astype(str), utc=True, format="mixed")).dt.total_seconds() / 60
bt = pd.to_numeric(S.bar_time); dec = pd.to_datetime(S.date) + pd.to_timedelta((bt // 100) * 60 + bt % 100 + 1, unit="m")
et = pd.to_datetime(S.entry_time.astype(str), utc=True, format="mixed").dt.tz_convert("America/New_York").dt.tz_localize(None)
S["delay_s"] = (et - dec).dt.total_seconds()
S["ent_slip_bps"] = S.side * (S.entry - S.ref_price) / S.ref_price * 1e4
S["half_spread_bps"] = S.spread_bps / 2
S["drift_bps"] = S.ent_slip_bps - S.half_spread_bps            # entry fill vs decision close beyond half the quoted spread at the signal
S["drift_R"] = S.drift_bps / S.w_bps; S["hs_R"] = S.half_spread_bps / S.w_bps
S["W2"] = np.where(S.window == "FIT", "FIT", np.where(S.window == "TEST", "TEST", "GAP"))
a = S[S.W2 != "GAP"].groupby(["kind", "W2"]).agg(n=("E", "size"), ent_R=("ent_R", "mean"), ext_R=("ext_R", "mean"), ent_slip_bps=("ent_slip_bps", "mean"),
        half_spread_bps=("half_spread_bps", "mean"), drift_bps=("drift_bps", "mean"), drift_R=("drift_R", "mean"), hs_R=("hs_R", "mean"),
        delay_s=("delay_s", "median"), hold_med=("hold_min", "median"), spread_na=("spread_bps", lambda x: x.isna().mean()))
al = S[S.W2 != "GAP"].groupby("W2").agg(n=("E", "size"), ent_R=("ent_R", "mean"), ext_R=("ext_R", "mean"), ent_slip_bps=("ent_slip_bps", "mean"),
        half_spread_bps=("half_spread_bps", "mean"), drift_bps=("drift_bps", "mean"), drift_R=("drift_R", "mean"), hs_R=("hs_R", "mean"),
        delay_s=("delay_s", "median"), hold_med=("hold_min", "median"), spread_na=("spread_bps", lambda x: x.isna().mean()))
al.index = pd.MultiIndex.from_product([["ALL"], al.index]); a = pd.concat([a, al])
print(a.round(4).to_string()); a.round(5).to_csv(HERE + "/entry_leg_by_kind.csv")
OUT["entry_leg_by_kind"] = {f"{k[0]}|{k[1]}": v for k, v in a.round(5).to_dict("index").items()}
# spread between target and stop entry leg = how strongly the first ~80 s sort trades into outcomes
sp_f = a.loc[("target", "FIT"), "ent_R"] - a.loc[("stop", "FIT"), "ent_R"]; sp_t = a.loc[("target", "TEST"), "ent_R"] - a.loc[("stop", "TEST"), "ent_R"]
print("target-minus-stop entry leg: FIT %.4fR -> TEST %.4fR" % (sp_f, sp_t))
# stop trades: entry leg by holding time
S["hb"] = pd.cut(S.hold_min, [0, 5, 15, 60, 180, 1e9], labels=["<5m", "5-15m", "15-60m", "1-3h", "3h+"], right=False).astype(str)
h = S[(S.kind == "stop") & (S.W2 != "GAP")].pivot_table(index="hb", columns="W2", values=["ent_R", "ext_R", "E"], aggfunc="mean")
h[("share", "FIT")] = S[(S.kind == "stop") & (S.W2 == "FIT")].groupby("hb").size() / (F.kind == "stop").sum()
h[("share", "TEST")] = S[(S.kind == "stop") & (S.W2 == "TEST")].groupby("hb").size() / (T.kind == "stop").sum()
print(h.round(4).to_string())
OUT["stops_by_hold"] = {str(k): v for k, v in h.round(4).to_dict().items()}
# all kinds pooled by holding time (no conditioning on the exit kind)
h2 = S[S.W2 != "GAP"].pivot_table(index="hb", columns="W2", values=["ent_R", "ext_R", "E"], aggfunc="mean")
h2[("share", "FIT")] = F.assign(hb=S.loc[F.index, "hb"]).groupby("hb").size() / len(F); h2[("share", "TEST")] = T.assign(hb=S.loc[T.index, "hb"]).groupby("hb").size() / len(T)
print(h2.round(4).to_string())
OUT["all_by_hold"] = {str(k): v for k, v in h2.round(4).to_dict().items()}

# ---------------------------------------------------------------------------------------------------------------------
cfg("setup mix: E inside setups that traded in both windows (TEST setup weights), pooled and stops")
def common(df_f, df_t, key, floor):
    nf = df_f.groupby(key).size(); nt = df_t.groupby(key).size(); ks = nf.index[nf >= floor].intersection(nt.index[nt >= floor])
    return ks
res = {}
for nm, sel_f, sel_t, floor in [("all kinds, setup", F, T, 30), ("stops, setup", F[F.kind == "stop"], T[T.kind == "stop"], 20),
                                ("stops, setup x price bucket", F[F.kind == "stop"], T[T.kind == "stop"], 15)]:
    key = ["strategy", "pb"] if "price" in nm else ["strategy"]
    ff = sel_f.assign(key=sel_f[key].agg("|".join, axis=1)); tt = sel_t.assign(key=sel_t[key].agg("|".join, axis=1))
    ks = common(ff, tt, "key", floor); tc = tt[tt.key.isin(ks)]; fc = ff[ff.key.isin(ks)]
    wt = tc.groupby("key").size() / len(tc); ef = fc.groupby("key").E.mean()
    cols = {}
    for c in ["E", "ent_R", "ext_R"]:
        cols[c + "_FIT_at_TEST_w"] = float((fc.groupby("key")[c].mean() * wt).sum()); cols[c + "_TEST"] = float(tc[c].mean())
    b = boot(tc)
    # range of the within-setup change, session-clustered on TEST dates (FIT side held fixed)
    dlt = tc.assign(d=tc.E - tc.key.map(ef)); bd = boot(dlt, "d")
    res[nm] = dict(n_keys=len(ks), share_of_TEST=float(len(tc) / len(tt)), **cols, E_TEST_lo=b["lo"], E_TEST_hi=b["hi"],
                   within_change=bd["E"], within_lo=bd["lo"], within_hi=bd["hi"], E_TEST_not_common=float(tt[~tt.key.isin(ks)].E.mean()),
                   E_FIT_all=float(ff.E.mean()), keys_worse=int(((tc.groupby("key").E.mean() - ef.reindex(ks)) < 0).sum()))
print(pd.DataFrame(res).T.round(4).to_string()); OUT["setup_common"] = res

cfg("how setup-specific is the cost? spread of per-setup E inside FIT (in-sample, so pure heterogeneity), setups with >= 200 trades")
g = F.groupby("strategy").E.agg(["mean", "count", "std"]); g = g[g["count"] >= 200]
noise = (g["std"] ** 2 / g["count"]).mean(); sd_true = float(np.sqrt(max(g["mean"].var(ddof=1) - noise, 0)))
gs = F[F.kind == "stop"].groupby("strategy").E.agg(["mean", "count", "std"]); gs = gs[gs["count"] >= 100]
noise_s = (gs["std"] ** 2 / gs["count"]).mean(); sd_true_s = float(np.sqrt(max(gs["mean"].var(ddof=1) - noise_s, 0)))
from math import erf, sqrt
def exp_beyond(q, thr=0.03):                      # setups expected beyond +/-thr from sampling noise alone (true E = 0, normal)
    se = q["std"] / np.sqrt(q["count"]); return float(sum(1 - erf(thr / (x * sqrt(2))) for x in se))
xb_all, xb_stop = exp_beyond(g), exp_beyond(gs)
print("setups >=200 FIT trades: %d, per-setup E p10 %.4f p50 %.4f p90 %.4f; beyond +/-0.03R: %d (noise alone would give %.1f)"
      % (len(g), g["mean"].quantile(.1), g["mean"].median(), g["mean"].quantile(.9), int((g["mean"].abs() > 0.03).sum()), xb_all))
print("stops, setups >=100 FIT stops: %d, p10 %.4f p50 %.4f p90 %.4f; beyond +/-0.03R: %d (noise alone would give %.1f)"
      % (len(gs), gs["mean"].quantile(.1), gs["mean"].median(), gs["mean"].quantile(.9), int((gs["mean"].abs() > 0.03).sum()), xb_stop))
OUT["setup_heterogeneity_FIT"] = dict(n_setups=len(g), p10=float(g["mean"].quantile(.1)), p90=float(g["mean"].quantile(.9)),
                                      n_beyond_003=int((g["mean"].abs() > 0.03).sum()), expected_from_noise=xb_all,
                                      stops=dict(n_setups=len(gs), p10=float(gs["mean"].quantile(.1)), p90=float(gs["mean"].quantile(.9)),
                                                 n_beyond_003=int((gs["mean"].abs() > 0.03).sum()), expected_from_noise=xb_stop))

cfg("stop E on TEST with the SETUP as the cluster (and how many setups carry it)")
ts = T[T.kind == "stop"]; gg = ts.groupby("strategy").E.agg(["sum", "count"]); rs2 = np.random.default_rng(20270101)
idx = rs2.integers(0, len(gg), (2000, len(gg))); m = gg["sum"].to_numpy()[idx].sum(1) / gg["count"].to_numpy()[idx].sum(1)
big = gg[gg["count"] >= 20]; top = gg.sort_values("count", ascending=False)
wo_top5 = float((gg["sum"].sum() - top["sum"].iloc[:5].sum()) / (gg["count"].sum() - top["count"].iloc[:5].sum()))
pool = T.groupby("strategy").E.agg(["sum", "count"]); idx = rs2.integers(0, len(pool), (2000, len(pool)))
mp = pool["sum"].to_numpy()[idx].sum(1) / pool["count"].to_numpy()[idx].sum(1)
print("stops: setups %d; setup-clustered range %.4f..%.4f; setups >=20 stops: %d, negative %d; without the 5 busiest %.4f; top-5 share %.1f%%"
      % (len(gg), np.percentile(m, 5), np.percentile(m, 95), len(big), int((big["sum"] < 0).sum()), wo_top5, 100 * top["count"].iloc[:5].sum() / gg["count"].sum()))
print("pooled: setups %d; setup-clustered range %.4f..%.4f" % (len(pool), np.percentile(mp, 5), np.percentile(mp, 95)))
OUT["setup_cluster"] = dict(stops_lo=float(np.percentile(m, 5)), stops_hi=float(np.percentile(m, 95)), n_setups_stop=len(gg), n_big=len(big),
                            n_big_negative=int((big["sum"] < 0).sum()), stops_without_top5=wo_top5, pooled_lo=float(np.percentile(mp, 5)), pooled_hi=float(np.percentile(mp, 95)),
                            n_setups=len(pool))

# ---------------------------------------------------------------------------------------------------------------------
cfg("placebo drift inside FIT: spec-v1 fit on 11 sessions, scored on the next 10 (rolling), how big is an ordinary 'stale' error?")
FD = np.array(sorted(F.date.unique())); PRIM = json.load(open(HERE + "/../build/cells_primary.json"))
def score_cells(df, pred, floor=100):
    """trade-weighted mean |E| over price x kind cells with >= floor trades, plus pooled and stop E."""
    e = pred - df.y; g = pd.DataFrame({"e": e, "cell": df.cell}).groupby("cell").e.agg(["mean", "count"]); g = g[g["count"] >= floor]
    return dict(mabs=float((g["mean"].abs() * g["count"]).sum() / g["count"].sum()), pooled=float(e.mean()), stops=float(e[df.kind == "stop"].mean()),
                worst=float(g["mean"].abs().max()), n_miss=int((g["mean"].abs() > 0.03).sum()), n_cells=len(g))
rows = []
for i in range(0, len(FD) - 20):
    fd, sd = FD[i:i + 11], FD[i + 11:i + 21]; a = F[F.date.isin(fd)]; b = F[F.date.isin(sd)]
    c = fit(a); r = score_cells(b, predict(c, b.ref_price, b.risk_ps, b.kind)); rows.append(dict(fit_from=fd[0], score_from=sd[0], score_to=sd[-1], n_fit=len(a), n_score=len(b), **r))
pl = pd.DataFrame(rows); print(pl.round(4).to_string()); pl.round(5).to_csv(HERE + "/placebo_fit_windows.csv", index=False)
tst = score_cells(T, T.liveL_R.to_numpy(), floor=100)
print("TEST under the frozen cells (31-session fit):", show(tst))
OUT["placebo"] = dict(n_windows=len(pl), mabs_median=float(pl.mabs.median()), mabs_min=float(pl.mabs.min()), mabs_max=float(pl.mabs.max()),
                      pooled_min=float(pl.pooled.min()), pooled_max=float(pl.pooled.max()), stops_min=float(pl.stops.min()), stops_max=float(pl.stops.max()),
                      n_miss_median=float(pl.n_miss.median()), windows_with_abs_pooled_ge_TEST=int((pl.pooled.abs() >= abs(tst["pooled"])).sum()),
                      windows_with_abs_stops_ge_TEST=int((pl.stops.abs() >= abs(tst["stops"])).sum()),
                      windows_with_mabs_ge_TEST=int((pl.mabs >= tst["mabs"]).sum()), TEST_frozen=tst)
# non-overlapping version: fit on the first 16 FIT sessions, score on the last 15 (one split, the cleanest analogue of FIT -> TEST)
a = F[F.date.isin(FD[:16])]; b = F[F.date.isin(FD[16:])]; c = fit(a); r16 = score_cells(b, predict(c, b.ref_price, b.risk_ps, b.kind))
print("fit on first 16 FIT sessions, scored on last 15:", show(r16)); OUT["placebo"]["first16_last15"] = r16

# ---------------------------------------------------------------------------------------------------------------------
cfg("refit holdout: is the 36-number refit better than ONE number? frozen cells + a flat stop add-on learnt on 12-02..12-16")
H1 = T[T.date <= "2026-12-16"]; H2 = T[T.date > "2026-12-16"]; D2 = np.array(sorted(H2.date.unique()))
lo1, hi1 = H1.real_R.quantile([0.01, 0.99]); c_ref = fit(H1)
p_frozen = H2.liveL_R.to_numpy(); p_refit = predict(c_ref, H2.ref_price, H2.risk_ps, H2.kind)
add_stop = -float(H1[H1.kind == "stop"].E.mean())                                   # one number, learnt on the fit half
kind_add = (-H1.groupby("kind").E.mean()).to_dict()                                # three numbers
p_add1 = p_frozen + np.where(H2.kind == "stop", add_stop, 0.0)
p_add3 = p_frozen + H2.kind.map(kind_add).to_numpy()
p_flat = p_frozen - float(H1.E.mean())
p_half = 0.5 * p_frozen + 0.5 * p_refit
cellsP = [c for c in PRIM["primary_cells"] if "|" in c] if isinstance(PRIM, dict) and "primary_cells" in PRIM else None
def prim_score(df, pred):
    e = pd.Series(pred - df.y.to_numpy(), index=df.index); parts = []
    g = pd.DataFrame({"e": e, "cell": df.cell}).groupby("cell").e.agg(["mean", "count"])
    g = g[(g["count"] >= 100) & ~g.index.str.startswith("5-10|stop") & ~g.index.str.startswith("5-10|target")]
    sd = pd.DataFrame({"e": e, "cell": np.where(df.side > 0, "long", "short")}).groupby("cell").e.agg(["mean", "count"])
    a13 = pd.concat([g, sd]); 
    return dict(mabs13=float((a13["mean"].abs() * a13["count"]).sum() / a13["count"].sum()), mabs11=float((g["mean"].abs() * g["count"]).sum() / g["count"].sum()),
                pooled=float(e.mean()), stops=float(e[df.kind == "stop"].mean()), market=float(e[df.kind == "market"].mean()), target=float(e[df.kind == "target"].mean()),
                n_over_003=int((g["mean"].abs() > 0.03).sum()), worst=float(g["mean"].abs().max()))
models = {"frozen": p_frozen, "refit (T3, 36 numbers)": p_refit, "frozen + stop add-on (1 number)": p_add1, "frozen + per-kind add-on (3 numbers)": p_add3,
          "frozen + flat add-on (1 number)": p_flat, "half frozen / half refit": p_half}
hr = pd.DataFrame({k: prim_score(H2, v) for k, v in models.items()}).T
hr["fall_vs_frozen_13"] = 1 - hr.mabs13 / hr.mabs13.iloc[0]; hr["fall_vs_frozen_11"] = 1 - hr.mabs11 / hr.mabs11.iloc[0]
print("stop add-on learnt on the fit half: +%.4fR; per-kind %s" % (add_stop, {k: round(v, 4) for k, v in kind_add.items()}))
print(hr.round(4).to_string()); hr.round(5).to_csv(HERE + "/holdout_alternatives.csv")
OUT["holdout_alternatives"] = dict(add_stop=add_stop, kind_add=kind_add, table=hr.round(5).to_dict("index"))

cfg("refit holdout, halves swapped: fit on 12-17..12-31, score on 12-02..12-16 (does 'better' hold in reverse?)")
c_rev = fit(H2); pr = {"frozen": H1.liveL_R.to_numpy(), "refit on second half": predict(c_rev, H1.ref_price, H1.risk_ps, H1.kind),
                        "frozen + stop add-on from second half": H1.liveL_R.to_numpy() + np.where(H1.kind == "stop", -float(H2[H2.kind == "stop"].E.mean()), 0.0)}
rv = pd.DataFrame({k: prim_score(H1, v) for k, v in pr.items()}).T; rv["fall_vs_frozen_13"] = 1 - rv.mabs13 / rv.mabs13.iloc[0]
print(rv.round(4).to_string()); OUT["holdout_reversed"] = rv.round(5).to_dict("index")

# ---------------------------------------------------------------------------------------------------------------------
cfg("pooled cost split three ways: quoted half-spread at entry, decision-to-fill drift, exit leg; change FIT -> TEST with ranges")
FDs = np.array(sorted(F.date.unique())); rf = np.random.default_rng(20270102); WF = np.stack([np.bincount(d, minlength=len(FDs)) for d in rf.integers(0, len(FDs), (2000, len(FDs)))]).astype(float)
S["lr8_ent_R"] = S.lr8_entry_usd / S.shares.abs() / S.risk_ps
S["assumed_R"] = S.lr8_usd / S.shares.abs() / S.risk_ps + np.where(S.side < 0, BORROW * S.ref_price / S.risk_ps, 0.0)   # LR8 charges + fees + borrow: modelled, not observed
S["observed_R"] = S.real_R - S.assumed_R                                                                           # paper fill vs decision close / engine fill
def chg(col, sel=None):
    a = S[S.window == "FIT"]; b = S[S.window == "TEST"]
    if sel is not None: a = a[sel(a)]; b = b[sel(b)]
    ga = a.groupby("date")[col].agg(["sum", "count"]).reindex(FDs).fillna(0); gb = b.groupby("date")[col].agg(["sum", "count"]).reindex(DATES).fillna(0)
    ma = (WF @ ga["sum"].to_numpy()) / (WF @ ga["count"].to_numpy()); mb = (W @ gb["sum"].to_numpy()) / (W @ gb["count"].to_numpy()); d = mb - ma
    return dict(FIT=float(a[col].mean()), TEST=float(b[col].mean()), change=float(b[col].mean() - a[col].mean()), lo=float(np.percentile(d, 5)), hi=float(np.percentile(d, 95)))
res = {}
for nm, col in [("half-spread at entry (R)", "hs_R"), ("decision-to-fill drift (R)", "drift_R"), ("LR8 entry charge (R)", "lr8_ent_R"), ("exit leg (R)", "ext_R"),
                ("assumed part: LR8 + fees + borrow (R)", "assumed_R"), ("observed part: paper fill vs model prices (R)", "observed_R"), ("total, unclipped (R)", "real_R"),
                ("quoted half-spread (bps)", "half_spread_bps"), ("drift (bps)", "drift_bps")]:
    res[nm + " | all"] = chg(col)
    if col in ("hs_R", "drift_R", "ext_R", "observed_R"): res[nm + " | stops"] = chg(col, lambda d: d.kind == "stop")
print(pd.DataFrame(res).T.round(4).to_string()); OUT["three_way_split"] = res

cfg("decision-to-fill drift inside setups that traded in both windows (is the drift a setup property?)")
g = F.assign(drift_R=S.loc[F.index, "drift_R"]).groupby("strategy").drift_R.agg(["mean", "count"]); g = g[g["count"] >= 200]
tt = T.assign(drift_R=S.loc[T.index, "drift_R"]); ks = g.index.intersection(tt.groupby("strategy").size()[lambda x: x >= 30].index)
wt = tt[tt.strategy.isin(ks)].groupby("strategy").size(); wt = wt / wt.sum()
dr = dict(n_setups_FIT=len(g), drift_p10=float(g["mean"].quantile(.1)), drift_p50=float(g["mean"].median()), drift_p90=float(g["mean"].quantile(.9)),
          common=len(ks), FIT_at_TEST_w=float((g["mean"].reindex(ks) * wt).sum()), TEST_common=float(tt[tt.strategy.isin(ks)].drift_R.mean()),
          FIT_all=float(S.loc[F.index, "drift_R"].mean()), TEST_all=float(tt.drift_R.mean()),
          corr_FIT_TEST=float(np.corrcoef(g["mean"].reindex(ks), tt[tt.strategy.isin(ks)].groupby("strategy").drift_R.mean().reindex(ks))[0, 1]))
print(show(dr)); OUT["drift_by_setup"] = dr

# ---------------------------------------------------------------------------------------------------------------------
cfg("backcast: the all-TEST candidate cells scored on FIT and GAP (what a December refit would do to Oct-Nov style trades)")
CAND = json.load(open(HERE + "/../t3_refit/cells_candidate_UNVALIDATED.json")); CAND = CAND.get("cells", CAND)
rows = {}
for nm, df in [("FIT to 11-19", F[F.date < "2026-11-20"]), ("FIT 11-20..11-25", F[F.date >= "2026-11-20"]), ("FIT all", F), ("GAP", G), ("TEST (in-sample)", T)]:
    pc = predict(CAND, df.ref_price, df.risk_ps, df.kind); e = pc - df.y; ef = df.E
    rows[nm] = dict(n=len(df), frozen_pooled=float(ef.mean()), cand_pooled=float(e.mean()), frozen_stops=float(ef[df.kind == "stop"].mean()), cand_stops=float(e[df.kind == "stop"].mean()),
                    cand_market=float(e[df.kind == "market"].mean()), cand_target=float(e[df.kind == "target"].mean()),
                    addon_stops=float((ef + np.where(df.kind == "stop", 0.046, 0.0))[df.kind == "stop"].mean()), addon_pooled=float((ef + np.where(df.kind == "stop", 0.046, 0.0)).mean()))
print(pd.DataFrame(rows).T.round(4).to_string()); OUT["backcast_candidate"] = rows

# ---------------------------------------------------------------------------------------------------------------------
cfg("paper-fill diagnostics: stop / market fills outside the exit-minute SIP bar, stop fill vs quoted spread")
sm = S[S.kind.isin(["stop", "market"])].copy()
sm["outside"] = (sm.exit < sm.x_low - 1e-9) | (sm.exit > sm.x_high + 1e-9)
sm["worse_than_bar"] = np.where(sm.side > 0, sm.exit < sm.x_low - 1e-9, sm.exit > sm.x_high + 1e-9)
pf = sm.groupby(["kind", "W2"]).agg(n=("E", "size"), outside=("outside", "mean"), worse_than_bar=("worse_than_bar", "mean")).round(4)
print(pf.to_string()); OUT["paper_fill_outside_bar"] = {f"{k[0]}|{k[1]}": v for k, v in pf.to_dict("index").items()}
stt = st.copy(); stt["spread_c"] = stt.spread_bps / 1e4 * stt.ref_price * 100
stt["net_over_spread"] = stt.slip_net_c / stt.spread_c.clip(lower=1.0)
q = stt.groupby("period").agg(spread_c_med=("spread_c", "median"), slip_net_c_med=("slip_net_c", "median"), ratio_med=("net_over_spread", "median"),
                              at_or_better=("slip_net_c", lambda x: (x <= 0).mean())).round(3)
print(q.to_string()); OUT["stop_slip_vs_spread"] = q.reset_index().to_dict("records")

# ---------------------------------------------------------------------------------------------------------------------
cfg("how much exit mix it takes to change the pooled class (per-kind TEST E, varying the stop share)")
ek = T.groupby("kind").E.mean(); rest = T[T.kind != "stop"].E.mean()
thr015 = float((-0.015 - rest) / (ek["stop"] - rest)); thr03 = float((-0.03 - rest) / (ek["stop"] - rest))
mixes = {"TEST (27% stops)": float(T.E.mean()), "FIT mix 36/28/36": float(0.357 * ek["stop"] + 0.283 * ek["market"] + 0.360 * ek["target"]),
         "50% stops, rest as FIT": float(0.5 * ek["stop"] + 0.5 * (0.283 * ek["market"] + 0.360 * ek["target"]) / 0.643),
         "70% stops, rest as FIT": float(0.7 * ek["stop"] + 0.3 * (0.283 * ek["market"] + 0.360 * ek["target"]) / 0.643)}
print({k: round(v, 4) for k, v in mixes.items()}, "| stop share where |E| passes 0.015R: %.0f%% (rest = TEST non-stop mix), 0.03R: %.0f%%" % (100 * thr015, 100 * thr03))
OUT["mix_threshold"] = dict(mixes=mixes, stop_share_for_015=thr015, stop_share_for_03=thr03)
fs = F.groupby("strategy").apply(lambda d: (d.kind == "stop").mean()); fn = F.groupby("strategy").size(); big = fn[fn >= 200].index
OUT["mix_threshold"]["fit_setups_ge200"] = int(len(big)); OUT["mix_threshold"]["fit_setups_stop_share_over_thr"] = int((fs.reindex(big) > thr015).sum())
print("FIT setups with >= 200 trades: %d; with a stop share above that threshold: %d; stop share p10/p50/p90 %.2f/%.2f/%.2f"
      % (len(big), int((fs.reindex(big) > thr015).sum()), fs.reindex(big).quantile(.1), fs.reindex(big).median(), fs.reindex(big).quantile(.9)))

# ---------------------------------------------------------------------------------------------------------------------
cfg("parity-gate materiality: TEST scored with cells REBUILT on today's FIT pack instead of the frozen file")
RB = fit(F); pr = predict(RB, T.ref_price, T.risk_ps, T.kind); Tr = T.assign(E=pr - T.y)
rb = dict(pooled=boot(Tr), stops=boot(Tr[Tr.kind == "stop"]))
cellrows = {}
for c in ["5-10|stop", "10-20|stop", "20-50|stop", "50-100|stop", "100+|stop"]:
    cellrows[c] = dict(frozen=boot(T[T.cell == c]), rebuilt=boot(Tr[Tr.cell == c]))
    print(c, "frozen", show(cellrows[c]["frozen"]), "| rebuilt", show(cellrows[c]["rebuilt"]))
mx = float(np.abs(pr - T.liveL_R).max()); print("pooled rebuilt", show(rb["pooled"]), "| largest per-trade prediction change %.4fR, mean %.5fR" % (mx, float((pr - T.liveL_R).mean())))
OUT["parity_materiality"] = dict(pooled=rb["pooled"], stops=rb["stops"], cells=cellrows, max_pred_change=mx, mean_pred_change=float((pr - T.liveL_R).mean()))

cfg("stops: how much of the entry-leg rise is the holding-time mix (fewer quick stop-outs)?")
sf = S[(S.kind == "stop") & (S.window == "FIT")]; stt2 = S[(S.kind == "stop") & (S.window == "TEST")]
shf, sht = sf.groupby("hb").size() / len(sf), stt2.groupby("hb").size() / len(stt2)
ef_, et_ = sf.groupby("hb").ent_R.mean(), stt2.groupby("hb").ent_R.mean(); xf_, xt_ = sf.groupby("hb").ext_R.mean(), stt2.groupby("hb").ext_R.mean()
hm = dict(ent_FIT=float((shf * ef_).sum()), ent_FIT_at_TEST_hold_mix=float((sht * ef_).sum()), ent_TEST=float((sht * et_).sum()),
          ext_FIT=float((shf * xf_).sum()), ext_FIT_at_TEST_hold_mix=float((sht * xf_).sum()), ext_TEST=float((sht * xt_).sum()),
          quick_under_15m_FIT=float(shf.get("<5m", 0) + shf.get("5-15m", 0)), quick_under_15m_TEST=float(sht.get("<5m", 0) + sht.get("5-15m", 0)))
print(show(hm)); OUT["stops_hold_mix"] = hm
# and the same for the first 10:30 entries share (the entry-time mix behind it)
OUT["stops_hold_mix"]["entries_before_1030_FIT"] = float((F.tod < 1030).mean()); OUT["stops_hold_mix"]["entries_before_1030_TEST"] = float((T.tod < 1030).mean())

cfg("the four MISS cells: leave-one-account-out, without the largest setup (A6c, not done by T1), Testing vs Graveyard, within-setup change")
rows = {}
for c in ["10-20|stop", "20-50|stop", "50-100|stop", "100+|stop"]:
    q = T[T.cell == c]; la = loo(q, "account"); ls = loo(q, "date"); top = q.groupby("strategy").size().sort_values(ascending=False)
    fq = F[F.cell == c]; ks = common(fq, q, "strategy", 10); qc = q[q.strategy.isin(ks)]; wt = qc.groupby("strategy").size() / max(len(qc), 1)
    rows[c] = dict(n=len(q), E=float(q.E.mean()), loao_closest_to_zero=float(la.max()), loao_account=la.idxmax(), loso_closest_to_zero=float(ls.max()),
                   n_setups=int(q.strategy.nunique()), top_setup_share=float(top.iloc[0] / len(q)), E_without_top_setup=float(q[q.strategy != top.index[0]].E.mean()),
                   E_testing=float(q[q.group == "Testing"].E.mean()), E_graveyard=float(q[q.group == "Graveyard"].E.mean()),
                   common_setups=len(ks), common_share=float(len(qc) / len(q)), E_common_TEST=float(qc.E.mean()) if len(qc) else np.nan,
                   E_common_FIT_at_TEST_w=float((fq[fq.strategy.isin(ks)].groupby("strategy").E.mean() * wt).sum()) if len(qc) else np.nan,
                   FIT_med_price=float(fq.ref_price.median()), TEST_med_price=float(q.ref_price.median()), FIT_med_w=float(fq.w_bps.median()), TEST_med_w=float(q.w_bps.median()))
mc = pd.DataFrame(rows).T; print(mc.to_string()); mc.to_csv(HERE + "/miss_cells.csv"); OUT["miss_cells"] = rows

json.dump(dict(label="Live (paper, run 1), 10 journals, costs in. Every check is [added]: counted, no verdict. Educational only - not financial advice",
               configs=CONFIGS, n_configs=len(CONFIGS), results=OUT), open(HERE + "/checks.json", "w"), indent=1, default=str)
print("\nconfigs tried:", len(CONFIGS))
