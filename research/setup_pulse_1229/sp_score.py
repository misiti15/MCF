"""SETUP PULSE scoring, exactly as PREREG.md (6 variants, 5 baselines, 2 sensitivity cells, confound check, per-setup
effect). Source: Live signals / closed Live trades (LR8 basis), SPY 1-min SIP bars, c2_lib W60 / V1-ANCHOR950.
    python sp_score.py <datadir from sp_extract + sp_fetch + c2_panel>  -> results.json, variants.csv, days.csv, setups.csv
Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "compass2_1216"))
import c2_lib as C2  # noqa: E402

D = Path(sys.argv[1])
HALF = {"2026-11-27", "2026-12-24"}
TS = {"1000": 600, "1030": 630, "1100": 660}
days = pd.read_parquet(D / "days.parquet")
days = days[~days.date.isin(HALF)].sort_values("date").reset_index(drop=True)
SESS = days.date.tolist()
USE = SESS[5:]
CHOOSE, SCORE = USE[:26], USE[26:]
assert len(SESS) == 57 and CHOOSE[0] == "2026-10-13" and CHOOSE[-1] == "2026-11-17" and SCORE[0] == "2026-11-18" and len(SCORE) == 26
PER = {"CHOOSE": CHOOSE, "SCORE": SCORE, "ALL": USE}
spy = {r.date: np.asarray(r.spy_c, float) for r in days.itertuples()}

sig_all = pd.read_parquet(D / "signals.parquet")
sig_all = sig_all[(sig_all.exposure != 0) & sig_all.date.isin(SESS)]
tr = pd.read_parquet(D / "trades.parquet")
tr = tr[(tr.account != "graveyard") & (tr.exposure != 0) & tr.date.isin(SESS)].copy()
tr["k"] = tr.strategy + "|" + tr.symbol + "|" + tr.entry_min.astype(int).astype(str)
tr = tr.drop_duplicates(["date", "k"])


def dedup(s):
    return s.assign(k=s.strategy + "|" + s.symbol + "|" + s.minute.astype(int).astype(str)).drop_duplicates(["date", "k"])


def feats(s, T):
    w = s[(s.minute >= 590) & (s.minute < T)]
    f = pd.DataFrame(index=SESS)
    f["sh"] = w[w.exposure < 0].groupby("date").size().reindex(SESS).fillna(0)
    f["lg"] = w[w.exposure > 0].groupby("date").size().reindex(SESS).fillna(0)
    f["share"] = f.sh / (f.sh + f.lg).where((f.sh + f.lg) > 0)
    f["nS"] = w[w.exposure < 0].groupby("date").strategy.nunique().reindex(SESS).fillna(0)
    f["nL"] = w[w.exposure > 0].groupby("date").strategy.nunique().reindex(SESS).fillna(0)
    for c in ("share", "nS"):
        f[c + "_med"] = f[c].shift(1).rolling(10, min_periods=5).median()
    f["rS"] = f.nS / f.nS_med.where(f.nS_med > 0)
    f["A"] = np.sign(f.share_med - f.share).fillna(0)                      # share above trailing -> DOWN (-1)
    f["B"] = np.where(f.rS >= 1.25, -1, np.where(f.rS <= 0.75, 1, 0)); f.loc[f.rS.isna(), "B"] = 0
    f["xA"] = f.share - f.share_med
    f["xB"] = np.log(((f.nS + 0.5) / (f.nS_med + 0.5)).where(f.nS_med.notna()))   # ln rS, +0.5 so nS = 0 is finite
    return f


def stats(x):
    x = np.asarray(x, float); n = len(x); tot = x.sum(); sd = x.std(ddof=1) if n > 1 else np.nan
    t = x.mean() / (sd / np.sqrt(n)) if sd and sd > 0 else np.nan
    best = x.max() / tot if tot > 0 else None
    wo2 = np.sort(x)[:-2].mean() if n > 2 else np.nan
    return dict(sum=round(tot, 2), mean=round(x.mean(), 3), t=None if not np.isfinite(t) else round(t, 2),
                best_share=None if best is None else round(best, 2), mean_wo_top2=round(wo2, 3))


# per session x T facts
fact = {}
for tk, T in TS.items():
    i = T - 571
    f = pd.DataFrame(index=SESS)
    f["ret"] = [spy[d][389] / spy[d][i] - 1 for d in SESS]
    f["mom"] = [spy[d][i] / spy[d][19] - 1 for d in SESS]
    a = tr[tr.entry_min >= T]
    f["L"] = a[a.exposure > 0].groupby("date").R.sum().reindex(SESS).fillna(0)
    f["S"] = a[a.exposure < 0].groupby("date").R.sum().reindex(SESS).fillna(0)
    fact[tk] = f

# baselines: W60 / V1 gate side at T (last confirmed reading at marks <= T)
panel = pd.read_parquet(D / "panel.parquet")
drow = days.set_index("date")
gate = {"W60": {}, "V1-ANCHOR950": {}}
for d, g in panel.groupby("date"):
    if d not in drow.index:
        continue
    g = g.sort_values("T")
    for nm, lv in (("W60", C2.w60(g)), ("V1-ANCHOR950", C2.v_anchor(g, drow.loc[d].to_dict()))):
        for tk, T in TS.items():
            conf = [np.sign(l) for t, l in zip(g["T"], lv) if t <= T and abs(l) == 2]
            gate[nm][(d, tk)] = int(conf[-1]) if conf else 0


def score(call, tk, per):
    f = fact[tk].loc[per]; c = call.reindex(per).fillna(0).astype(int).values
    cap = c * f.ret.values * 1e4; al = f.ret.values * 1e4; mo = np.sign(f.mom.values) * f.ret.values * 1e4
    called = c != 0
    hit = float(np.mean(np.sign(f.ret.values[called]) == c[called])) if called.any() else None
    W = c * (f.L.values - f.S.values)
    sw = np.where(c > 0, -f.S.values, np.where(c < 0, -f.L.values, 0.0))
    return dict(n=len(per), called=int(called.sum()), up=int((c > 0).sum()), down=int((c < 0).sum()),
                hit=None if hit is None else round(hit, 3), cap_bp=round(cap.mean(), 2), cap=stats(cap),
                d_vs_long=stats(cap - al), d_vs_mom=stats(cap - mo), W=stats(W), switch=stats(sw),
                removed_trades_R=round(-sw.sum(), 1))


calls, F = {}, {}
sig = dedup(sig_all[sig_all.account != "graveyard"])
for tk, T in TS.items():
    F[tk] = feats(sig, T)
    calls["A-" + tk] = (F[tk].A, tk); calls["B-" + tk] = (F[tk].B, tk)
base = {}
for tk in TS:
    ix = pd.Index(SESS)
    base["always-long@" + tk] = (pd.Series(1, ix), tk); base["always-short@" + tk] = (pd.Series(-1, ix), tk)
    base["momentum@" + tk] = (np.sign(fact[tk].mom), tk)
    for nm in gate:
        base[nm + "@" + tk] = (pd.Series([gate[nm][(d, tk)] for d in SESS], ix), tk)

out = {"sessions": dict(full=len(SESS), warmup=SESS[:5], choose=[CHOOSE[0], CHOOSE[-1]], score=[SCORE[0], SCORE[-1]]),
       "variants": {}, "baselines": {}}
rows = []
for grp, dd in (("variants", calls), ("baselines", base)):
    for k, (c, tk) in dd.items():
        out[grp][k] = {p: score(c, tk, PER[p]) for p in PER}
        for p in PER:
            s = out[grp][k][p]
            rows.append(dict(kind=grp, id=k, period=p, called=s["called"], up=s["up"], down=s["down"], hit=s["hit"], cap_bp=s["cap_bp"],
                             d_long_bp=s["d_vs_long"]["mean"], d_long_t=s["d_vs_long"]["t"], d_mom_bp=s["d_vs_mom"]["mean"],
                             W_sum=s["W"]["sum"], W_t=s["W"]["t"], W_best=s["W"]["best_share"], W_wo2=s["W"]["mean_wo_top2"],
                             switch_sum=s["switch"]["sum"], switch_t=s["switch"]["t"], switch_best=s["switch"]["best_share"]))
pd.DataFrame(rows).to_csv(HERE / "variants.csv", index=False)

# pick rule
al = {tk: out["baselines"]["always-long@" + tk]["CHOOSE"]["cap_bp"] for tk in TS}
rank = sorted(calls, key=lambda k: (-out["variants"][k]["CHOOSE"]["cap_bp"], k[2:]))
elig = [k for k in rank if out["variants"][k]["CHOOSE"]["cap_bp"] > 0 and out["variants"][k]["CHOOSE"]["cap_bp"] > al[k[2:]]]
best = elig[0] if elig else rank[0]
out["pick"] = dict(chosen=elig[0] if elig else None, shown=best, choose_rank=rank)

# confound: ret ~ mom + x (all usable sessions), bp
def ols(y, X):
    X = np.column_stack([np.ones(len(y))] + X); b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b; s2 = e @ e / (len(y) - X.shape[1]); se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    return [round(v, 3) for v in b], [round(v, 2) for v in b / se]


out["confound"] = {}
for k, (c, tk) in calls.items():
    f = fact[tk].loc[USE]; x = F[tk]["x" + k[0]].loc[USE]; ok = x.notna().values
    y = f.ret.values[ok] * 1e4; m = f.mom.values[ok] * 1e4; xv = x.values[ok]; xs = xv / xv.std()
    b1, t1 = ols(y, [xs]); b2, t2 = ols(y, [m, xs]); cc = c.loc[USE].values[ok]
    dis = (cc != 0) & (np.sign(m) != 0) & (cc != np.sign(m)); agr = (cc != 0) & (cc == np.sign(m))
    out["confound"][k] = dict(n=int(ok.sum()), corr_x_mom=round(float(np.corrcoef(xs, m)[0, 1]), 2),
                              alone_b_per_sd=b1[1], alone_t=t1[1], with_mom_b_per_sd=b2[2], with_mom_t=t2[2], mom_t=t2[1],
                              disagree_n=int(dis.sum()), disagree_hit=None if not dis.any() else round(float(np.mean(np.sign(y[dis]) == cc[dis])), 3),
                              agree_n=int(agr.sum()), agree_hit=None if not agr.any() else round(float(np.mean(np.sign(y[agr]) == cc[agr])), 3))

# pass bar on SCORE for the shown variant
s = out["variants"][best]["SCORE"]; tk = best[2:]; cf = out["confound"][best]
checks = dict(spy_delta_pos_t15=bool(s["d_vs_long"]["mean"] > 0 and (s["d_vs_long"]["t"] or 0) >= 1.5),
              hit_ge_55=bool((s["hit"] or 0) >= 0.55), above_momentum=bool(s["cap_bp"] > out["baselines"]["momentum@" + tk]["SCORE"]["cap_bp"]),
              W_pos_t15=bool(s["W"]["sum"] > 0 and (s["W"]["t"] or 0) >= 1.5),
              W_best_lt_50=bool(s["W"]["best_share"] is not None and s["W"]["best_share"] < 0.5),
              confound_neg_t15=bool(cf["with_mom_b_per_sd"] < 0 and abs(cf["with_mom_t"]) >= 1.5))
out["pass"] = dict(variant=best, chosen_by_rule=bool(elig), checks=checks, verdict="PASS" if (elig and all(checks.values())) else "FAIL")

# sensitivity cells on the shown variant
sens = {"fired-only": dedup(sig_all[(sig_all.account != "graveyard") & (sig_all.status == "submitted")]),
        "graveyard-only": dedup(sig_all[sig_all.account == "graveyard"])}
out["sensitivity"] = {}
for nm, sx in sens.items():
    fx = feats(sx, TS[tk]); c = fx[best[0]]
    out["sensitivity"][nm] = {p: score(c, tk, PER[p]) for p in PER}
    out["sensitivity"][nm]["agree_with_main"] = round(float((c.loc[USE] == calls[best][0].loc[USE]).mean()), 2)

# per-setup effect of the hypothetical switch (shown variant)
c = calls[best][0]; T = TS[tk]
a = tr[(tr.entry_min >= T) & tr.date.isin(USE)].copy()
a["call"] = a.date.map(c).astype(int)
a["removed"] = ((a.call > 0) & (a.exposure < 0)) | ((a.call < 0) & (a.exposure > 0))
a["per"] = np.where(a.date.isin(CHOOSE), "CHOOSE", "SCORE")
g = a.groupby("strategy")
st = pd.DataFrame(dict(trades=g.size(), side=np.sign(g.exposure.mean()), R=g.R.sum(), days=g.date.nunique()))
rm = a[a.removed]
st["removed_trades"] = rm.groupby("strategy").size().reindex(st.index).fillna(0).astype(int)
st["effect_R"] = -rm.groupby("strategy").R.sum().reindex(st.index).fillna(0)
for p in ("CHOOSE", "SCORE"):
    st["effect_" + p] = -rm[rm.per == p].groupby("strategy").R.sum().reindex(st.index).fillna(0)
st["kept_avg"] = (st.R + st.effect_R) / (st.trades - st.removed_trades).where(st.trades > st.removed_trades)
st["avg"] = st.R / st.trades
top = pd.concat([st[st.side > 0].nlargest(10, "trades"), st[st.side < 0].nlargest(10, "trades")])
top.round(3).to_csv(HERE / "setups.csv")
def bw(x, col="effect_R"):
    return dict(better=int((x[col] > 0.005).sum()), worse=int((x[col] < -0.005).sum()), same=int((x[col].abs() <= 0.005).sum()),
                gain=round(x[col][x[col] > 0].sum(), 1), loss=round(x[col][x[col] < 0].sum(), 1))
out["setups"] = dict(variant=best, top10_long={p: bw(top[top.side > 0], c) for p, c in (("ALL", "effect_R"), ("CHOOSE", "effect_CHOOSE"), ("SCORE", "effect_SCORE"))},
                     top10_short={p: bw(top[top.side < 0], c) for p, c in (("ALL", "effect_R"), ("CHOOSE", "effect_CHOOSE"), ("SCORE", "effect_SCORE"))},
                     all_setups={p: bw(st, c) for p, c in (("ALL", "effect_R"), ("CHOOSE", "effect_CHOOSE"), ("SCORE", "effect_SCORE"))}, n_setups=len(st))

# day file
dd = pd.DataFrame(index=USE)
dd["period"] = ["CHOOSE" if d in CHOOSE else "SCORE" for d in USE]
for tk in TS:
    dd["ret_bp_" + tk] = (fact[tk].ret.loc[USE] * 1e4).round(1); dd["mom_bp_" + tk] = (fact[tk].mom.loc[USE] * 1e4).round(1)
    dd["L_" + tk] = fact[tk].L.loc[USE].round(1); dd["S_" + tk] = fact[tk].S.loc[USE].round(1)
    for c_ in ("sh", "lg", "nS", "nL"):
        dd[c_ + "_" + tk] = F[tk][c_].loc[USE].astype(int)
    dd["share_" + tk] = F[tk].share.loc[USE].round(3); dd["rS_" + tk] = F[tk].rS.loc[USE].round(2)
    dd["A_" + tk] = F[tk].A.loc[USE].astype(int); dd["B_" + tk] = F[tk].B.loc[USE].astype(int)
    dd["W60_" + tk] = [gate["W60"][(d, tk)] for d in USE]; dd["V1_" + tk] = [gate["V1-ANCHOR950"][(d, tk)] for d in USE]
dd.to_csv(HERE / "days.csv", index_label="date")
# composition (descriptive): fired vs blocked share of the signal rows used
s0 = sig[sig.date.isin(USE)]
out["composition"] = dict(signals=len(s0), fired=int((s0.status == "submitted").sum()), blocked=int((s0.status != "submitted").sum()),
                          short=int((s0.exposure < 0).sum()), long=int((s0.exposure > 0).sum()), setups=int(s0.strategy.nunique()),
                          trades_after_0950=len(tr[tr.date.isin(USE)]))
(HERE / "results.json").write_text(json.dumps(out, indent=1, default=float))
print(json.dumps(out["pick"])); print(json.dumps(out["pass"]))
v = pd.DataFrame(rows); pd.set_option("display.width", 250)
print(v[v.period != "ALL"].to_string(index=False))
print(pd.DataFrame(out["confound"]).T.to_string())
print(json.dumps(out["sensitivity"], default=float)[:1500]); print(json.dumps(out["setups"])); print(top.round(2).to_string()); print(out["composition"])
