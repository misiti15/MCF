"""VERIFIER 1: sample + full agreement with yard.csv.gz, calibration, own gate scores (own yardstick and theirs), Holm, hurdles."""
import itertools, json, re
import numpy as np, pandas as pd
from scipy import stats
T = "/tmp/claude-0/-home-user-MCF/b03ec55f-b97e-5313-87fe-06ca5bec3d9b/scratchpad/ver1/"
A9 = "/home/user/MCF/research/explorer/2026-12-25-A-signal-funnel/"
SIX = ["SPREAD", "SPREAD-STOP", "COST", "DAILY-STOP", "BURST", "HELD"]
OUT = {}; NT = 0
r = pd.read_pickle(T + "my.pkl"); y = pd.read_csv(A9 + "t2_yardstick/yard.csv.gz")
first = r[r.kind == "first"]; r = r[r.kind == "main"].merge(y, left_on="oid", right_on="opp_id", how="left", suffixes=("", "_y"))
print("missing in yard", r.opp_id.isna().sum())
rng = 20261225
smp = pd.concat([g.sample(min(len(g), n), random_state=rng) for k, n in dict(TAKEN=600, SPREAD=250, COST=250, BURST=150, HELD=100, BORROW=100, **{"SPREAD-STOP": 200, "DAILY-STOP": 350}).items() for g in [r[r.gate == k]]])
def agree(d, lab):
    ok = d[(d.status == "ok") & (d.status_y == "ok")]; e = ok.r - ok.r_yard; g = ok.gross - ok.r_gross; same = (ok.bps - ok.spread_bps_used).abs() < .11
    v = dict(n=len(d), status_diff=int(((d.status == "ok") != (d.status_y == "ok")).sum()), both=len(ok), gross_diff_gt_1e3=int((g.abs() > 1e-3).sum()), max_gross=round(g.abs().max(), 4),
             reason_diff=int((ok.why != ok.exit_reason_y).sum()), same_spread=int(same.sum()), net_mean=round(e.mean(), 5), net_same_spread_maxabs=round(e[same].abs().max(), 4), net_gt_01=int((e.abs() > .01).sum()))
    print(lab, v); return v
OUT["sample"] = {"seed": rng, **agree(smp, "SAMPLE")}; OUT["by_gate"] = {k: agree(r[r.gate == k], k) for k in SIX + ["TAKEN"]}
print(pd.crosstab(r.status, r.status_y))

# ---- symbol-day statistics
try:
    import sys; sys.path.insert(0, "/home/user/MCF")
except Exception: pass
def sess(d, col, minsd=5):
    sd = d.groupby(["day", "symbol"])[col].mean(); n = sd.groupby("day").size(); m = sd.groupby("day").mean()
    return m[n >= minsd], len(sd), sd
def flip(x):
    x = np.asarray(x); n = len(x); s = np.array(list(itertools.product((1, -1), repeat=n))) @ x if n <= 15 else None
    return float((np.abs(s) >= abs(x.sum()) - 1e-12).mean())
def st(d, col, minsd=5, sub=0.0):
    global NT; NT += 1
    m, N, sd = sess(d.assign(_v=d[col] - sub), "_v", minsd); n = len(m)
    if n < 2: return dict(n=len(d), sd=N, sess=n)
    t = m.mean() / (m.std(ddof=1) / np.sqrt(n)); p = 2 * stats.t.sf(abs(t), n - 1)
    o = m.sort_values()
    return dict(n=len(d), sd=N, sess=n, mean=round(m.mean(), 4), t=round(t, 2), p=round(max(p, flip(m)), 5), pooled=round(sd.mean(), 4), wo_best=round(o[:-1].mean(), 4), wo_top2=round(o[:-2].mean(), 4), wo_worst=round(o[1:].mean(), 4), pos=round((m > 0).mean(), 2))
def holm(ps):
    k = sorted(ps, key=ps.get); m = len(k); out, run = {}, 0
    for i, g in enumerate(k): run = max(run, min(1, ps[g] * (m - i))); out[g] = round(run, 4)
    return out
# ---- calibration
cal = r[(r.gate == "TAKEN") & (r.status == "ok") & r.live.notna()].copy()
for ar, lab in ((True, "arena"), (False, "graveyard")):
    c = cal[cal.arena == ar].copy(); c["d"] = c.r - c.live
    dm = c.groupby("day").d.mean(); c["dl"] = c.r_late - c.live; NT += 2
    dl = c.dropna(subset="dl").groupby("day").dl.mean()
    OUT["calib_" + lab] = dict(n=len(c), sess=len(dm), bias=round(dm.mean(), 4), se=round(dm.std() / np.sqrt(len(dm)), 4), corr=round(c.r.corr(c.live), 4), tw=round(c.d.mean(), 4), long=round(c[c.side == 1].groupby("day").d.mean().mean(), 4), short=round(c[c.side == -1].groupby("day").d.mean().mean(), 4), reason_same=round((c.why == c.lx).mean(), 4), bias_entry_1bar_later=round(dl.mean(), 4), corr_late=round(c.r_late.corr(c.live), 4))
    print(lab, OUT["calib_" + lab])
# ---- masks: own (spread, spread-stop, cost, passed) and theirs
risk = (r.ref - r.stop).abs(); cost_r = (0.04 + 2 * r.ref * 1e-4) / risk
q = r.own.fillna(r.near)
frac = q * r.ref / 1e4 / risk
g = r.gate
mm = np.where(g == "SPREAD", (frac > .25) | (cost_r > .15), np.where(g == "SPREAD-STOP", cost_r > .15, np.where(g == "COST", False, (q > 30) | (frac > .25) | (cost_r > .15))))
r["mymask"] = mm.astype(bool)
r["known"] = q.notna()
k = pd.read_csv(A9 + "t4_mask/mask.csv.gz"); k = k[k.kind == "blocked"].set_index("opp_id")
r["tmask"] = r.oid.map(k.masked); r["tunk"] = r.oid.map(k.unknown)
b = r[r.gate.isin(SIX) & r.arena]
print("mask agreement arena:\n", b.groupby("gate").apply(lambda x: pd.Series(dict(n=len(x), mine=x.mymask.mean(), theirs=x.tmask.mean(), disagree=int((x.mymask != (x.tmask == 1)).sum())))))
for lab, v in (("my_yard_my_mask", ("r", "mymask")), ("my_yard_their_mask", ("r", "tmask")), ("their_yard_their_mask", ("r_yard", "tmask"))):
    for sub, bias in (("raw", 0.0), ("bias_added_back", -0.0103)):
        res = {}
        for G in SIX:
            d = r[r.arena & (r.gate == G) & (r[v[1]] == 0)]; d = d[d[v[0]].notna()]
            res[G] = st(d, v[0], sub=bias)
        h = holm({G: (res[G].get("p", 1.0) if res[G]["sess"] >= 10 and res[G]["sd"] >= 100 else 1.0) for G in SIX})
        for G in SIX: res[G]["holm"] = h[G]
        OUT[lab + "|" + sub] = res; print("\n", lab, sub); print(pd.DataFrame(res).T.to_string())
# ---- attempts to break the verdict
u = r[r.arena & r.gate.isin(SIX) & (r.tmask == 0) & (r.status == "ok")].copy()
c0 = lambda d: d.gross - (d.gross - d.r)                       # net
risk_u = (u.ref - u.stop).abs()
u["nospread"] = u.r + (u.bps / 2e4 * u.fill + np.where(u.why == "target", 0, u.bps / 2e4 * u.ex)) / risk_u
u["halfspread"] = (u.r + u.nospread) / 2; u["quarter"] = u.nospread - (u.nospread - u.r) * .25
u["reff"] = u.r * risk_u / (u.fill - u.stop).abs()
u["w3"] = u.r.clip(-1.5, 3)
br = {}
for G in SIX[:4]:
    d = u[u.gate == G]; e = {}
    e["entry_1bar_later"] = st(d.dropna(subset="r_late"), "r_late"); e["LR8_only_no_spread"] = st(d, "nospread"); e["half_the_spread_charge"] = st(d, "halfspread"); e["gross"] = st(d, "gross")
    e["R_on_fill_to_stop"] = st(d, "reff"); e["clipped"] = st(d, "w3"); e["no_1224"] = st(d[d.day != "2026-12-24"], "r"); e["min1_symday"] = st(d, "r", 1)
    top = d.setup.value_counts().index[0]; e["no_biggest_setup:" + top[:40]] = st(d[d.setup != top], "r")
    e["risk_ge_0.5pct"] = st(d[(d.ref - d.stop).abs() / d.ref >= .005], "r")
    e["long"] = st(d[d.side == 1], "r"); e["short"] = st(d[d.side == -1], "r")
    if G == "DAILY-STOP": e["known_quote"] = st(d[d.known], "r")
    ta = r[r.arena & (r.gate == "TAKEN") & (r.status == "ok")]
    x = sess(d, "r")[0]; z = sess(ta, "r")[0]; w = (x - z).dropna(); NT += 1
    e["minus_all_taken_same_day"] = dict(sess=len(w), mean=round(w.mean(), 4), t=round(w.mean() / (w.std() / np.sqrt(len(w))), 2), p=round(max(2 * stats.t.sf(abs(w.mean() / (w.std() / np.sqrt(len(w)))), len(w) - 1), flip(w)), 4))
    xg = sess(d, "gross")[0]; zg = sess(ta, "gross")[0]; w = (xg - zg).dropna(); NT += 1
    e["gross_minus_taken_gross"] = dict(sess=len(w), mean=round(w.mean(), 4), t=round(w.mean() / (w.std() / np.sqrt(len(w))), 2))
    br[G] = e; print("\n", G); print(pd.DataFrame(e).T.to_string())
OUT["break_tests"] = br
OUT["tests_computed"] = NT; print("tests", NT)
json.dump(OUT, open(A9 + "verify_score/results.json", "w"), indent=1, default=str)
smp[["oid", "gate", "status", "r", "gross", "bps", "src", "why", "status_y", "r_yard", "r_gross", "spread_bps_used", "spread_src", "exit_reason_y"]].round(5).to_csv(A9 + "verify_score/sample.csv.gz", index=False)
r.to_pickle(T + "joined.pkl")
