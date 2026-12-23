"""T5: how much independent information an active day carries. Live, ARENA 2026-12-02..12-22, LR8 costs in.
Educational only - not financial advice. Research only.  python3 t5_newinfo.py"""
import json, os, re
import numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(H)
SEED, DRAWS, MINC = 1223, 10000, 5
rng = np.random.default_rng(SEED)
s = pd.read_csv(f"{B}/data/setup_sessions.csv.gz", low_memory=False)
t = pd.read_csv(f"{B}/data/trades.csv.gz", low_memory=False)
s = s[(s.arena == 1) & (s.account != "graveyard") & (s.seat_inferred == 0)].copy()
t = t[(t.date >= "2026-12-02") & (t.account != "graveyard")].copy()
WIN = {"OPEN", "AM", "LAM", "MID", "LUNCH", "PM", "LATE"}
def fam(k, f):
    if not k.startswith("GEN"): return f
    p = k.split("-"); side = [x for x in re.split(r"[-_]", k) if x in ("long", "short")]
    return f"GEN {next((x for x in p if x in WIN), 'NA')} {side[-1] if side else 'both'}"
s["fam"] = [fam(k, f) for k, f in zip(s.setup, s.family)]
fmap = s.drop_duplicates("setup").set_index("setup").fam
days = np.array(sorted(s.date.unique())); nD = len(days)
act = s[s.active == 1]
assert not act.duplicated(["setup", "date"]).any()
act = act.assign(m=act.r / act.trades)
X = act.pivot(index="date", columns="setup", values="m").reindex(days)
setups = X.columns.to_numpy(); F = fmap.reindex(setups).to_numpy()
fams = np.array(sorted(s.fam.unique())); fi = pd.Series(range(len(fams)), index=fams)
code = fi[F].to_numpy(); nS = len(setups)
V = X.to_numpy(); M = (~np.isnan(V)).astype(float)
Vd = V - np.nanmean(V, axis=1, keepdims=True)                  # day-demeaned (minus the arena mean that day)
iu = np.triu_indices(nS, 1); common = (M.T @ M)
ok = common[iu] >= MINC; I, J = iu[0][ok], iu[1][ok]; same = code[I] == code[J]

def paircorr(Z, w):                                             # weighted Pearson on common active days
    Z = np.nan_to_num(Z); wM = M * w[:, None]; wZ = Z * w[:, None]
    n = wM.T @ M; a = wZ.T @ M; c = wZ.T @ Z; q = (wZ * Z).T @ M
    n, sa, sb, c, qa, qb = n[I, J], a[I, J], a[J, I], c[I, J], q[I, J], q[J, I]
    with np.errstate(all="ignore"):
        va, vb = qa - sa**2 / n, qb - sb**2 / n
        r = (c - sa * sb / n) / np.sqrt(va * vb)
    r[(va < 1e-9) | (vb < 1e-9)] = np.nan
    return np.clip(r, -1, 1)
def wmean(r, w):
    k = ~np.isnan(r) & (w > 0); return float((r[k] * w[k]).sum() / w[k].sum()) if k.any() else np.nan

# seat-session tables, day x family
seat = s.pivot_table(index="date", columns="fam", values="seated", aggfunc="sum", fill_value=0).reindex(index=days, columns=fams).to_numpy(float)
actv = s.pivot_table(index="date", columns="fam", values="active", aggfunc="sum", fill_value=0).reindex(index=days, columns=fams).to_numpy(float)
msetup = s.groupby("fam").setup.nunique().reindex(fams).to_numpy()
npair = np.bincount(code[I][same], minlength=len(fams)); FALL = npair < 3
wfull = np.ones(nD)

def family_calc(r, w, pw):
    """rho floored at 0, m = mean active per session, DE = 1+(m-1)rho (>=1), effective rate = rate/DE"""
    pooled = max(0, wmean(r[same], pw[same]))
    k = same & ~np.isnan(r) & (pw > 0)
    num = np.bincount(code[I][k], r[k] * pw[k], len(fams)); den = np.bincount(code[I][k], pw[k], len(fams))
    with np.errstate(all="ignore"): rho = np.where(FALL | (den == 0), pooled, np.maximum(0, num / den))
    A, S = w @ actv, w @ seat
    m = A / w.sum(); de = 1 + np.maximum(m - 1, 0) * rho
    with np.errstate(all="ignore"): rate = A / S
    return pooled, rho, m, de, rate, rate / de
def spear(a, b, k):
    k = k & np.isfinite(a) & np.isfinite(b)
    return float(pd.Series(a[k]).rank().corr(pd.Series(b[k]).rank())) if k.sum() > 3 else np.nan

r0, rd0 = paircorr(V, wfull), paircorr(Vd, wfull); one = np.ones(len(I))
pooled, rho, m, de, rate, eff = family_calc(r0, wfull, one)
pooledD, rhoD, _, deD, _, effD = family_calc(rd0, wfull, one)
seats = seat.sum(0); acts = actv.sum(0)
elig = seats >= 10; big = elig & (msetup >= 3)
def arena(r, w, pw):                                           # whole arena as ONE cluster per session [added]
    x = wmean(r, pw); m = (w @ actv).sum() / w.sum(); return x, m, 1 + (m - 1) * max(0, x)
x_all, m_all, de_all = arena(r0, wfull, one)
wf_de = acts.sum() / (acts / de).sum(); wf_deD = acts.sum() / (acts / deD).sum()

def icc(df, g):                                                 # [added] one-way ANOVA ICC, uses every active setup-day
    a = df.groupby(g).m.agg(["size", "mean"]); N, k = a["size"].sum(), len(a)
    if N <= k or k < 2: return np.nan
    gm = df.m.mean(); msb = (a["size"] * (a["mean"] - gm)**2).sum() / (k - 1)
    msw = ((df.m - df.groupby(g).m.transform("mean"))**2).sum() / (N - k)
    n0 = (N - (a["size"]**2).sum() / N) / (k - 1); return float((msb - msw) / (msb + (n0 - 1) * msw))
act = act.assign(fam=act.setup.map(fmap))
def icc_fam(df):                                               # within-family: cluster = family x day, after removing each family's own mean
    d = df[df.groupby(["fam", "date"]).m.transform("size") >= 2]; d = d.assign(m=d.m - d.groupby("fam").m.transform("mean"))
    return icc(d, ["fam", "date"])
iccs = {k: dict(arena_day=round(icc(d, "date"), 3), family_day=round(icc_fam(d), 3)) for k, d in
        {"ARENA": act, "ARENA-A": act[act.date <= "2026-12-11"], "HOLD": act[act.date >= "2026-12-14"]}.items()}

# bootstraps: (a) sessions, (b) sessions + setups; report the wider
def boot(both):
    o = []
    for _ in range(DRAWS):
        w = np.bincount(rng.integers(0, nD, nD), minlength=nD).astype(float)
        pw = one
        if both: u = np.bincount(rng.integers(0, nS, nS), minlength=nS); pw = (u[I] * u[J]).astype(float)
        r = paircorr(V, w); p, rh, mm, d, ra, e = family_calc(r, w, pw); xa, ma, da = arena(r, w, pw)
        A = w @ actv; btw = wmean(r[~same], pw[~same])
        o.append([p, btw, p - btw, xa, ma, da, ma / da, A.sum() / (A / d).sum(), spear(ra, e, elig), spear(ra, e, big), *d, *e])
    return np.array(o)
bs, bb = boot(False), boot(True)
def ci(i):
    q = [np.nanpercentile(x[:, i], [2.5, 97.5]) for x in (bs, bb)]; return [round(float(v), 3) for v in max(q, key=lambda v: v[1] - v[0])]
nb = 10; L = len(fams)

# null: shuffle each setup's daily values over its own active days -> what does flooring + noise make?
null = []
for _ in range(500):
    Z = V.copy()
    for c in range(nS):
        k = np.flatnonzero(M[:, c]); Z[k, c] = rng.permutation(Z[k, c])
    r = paircorr(Z, wfull); p, _, _, d, _, e = family_calc(r, wfull, one)
    null.append([wmean(r[same], one[same]), wmean(r[~same], one[~same]), acts.sum() / (acts / d).sum(), spear(rate, e, elig), spear(rate, e, big)])
null = np.array(null)

# duplicates: symbol+side entered by a DIFFERENT testing setup 0-10 min earlier the same date
t["fam"] = t.setup.map(fmap); t["sec"] = pd.to_datetime(t.entry_time).astype("datetime64[s]").astype("int64")
t = t.sort_values(["sec", "setup"]).reset_index(drop=True); t["id"] = t.index
def dups(a, win, day_shift=False):
    p = a[["id", "date", "symbol", "side", "sec", "setup", "fam"]]; q = p
    if day_shift:                                               # placebo: same clock time, previous session
        nx = dict(zip(days[:-1], days[1:])); q = p.assign(date=p.date.map(nx)).dropna(subset=["date"])
    tod = lambda z: z.sec % 86400
    j = p.assign(sec=tod(p)).merge(q.assign(sec=tod(q)), on=["date", "symbol", "side"], suffixes=("", "_e"))
    dt = j.sec - j.sec_e
    earlier = (dt > 0) | ((dt == 0) & (j.setup_e < j.setup))
    j = j[(dt >= 0) & (dt <= win) & earlier & (j.setup != j.setup_e)]
    return a.id.isin(j.id).to_numpy(), a.id.isin(j[j.fam == j.fam_e].id).to_numpy()
t["dup"], t["dup_same"] = dups(t, 600); t["dup_day"], _ = dups(t, 86400)
pl, _ = dups(t, 600, True); placebo = float(pl[(t.date != days[0]).to_numpy()].mean())
g = t.groupby(["setup", "date"]).agg(n=("dup", "size"), d=("dup", "sum")).reset_index(); g["alldup"] = g.n == g.d
g["fam"] = g.setup.map(fmap)
D = t.groupby("date").dup.agg(["sum", "size"]).reindex(days).to_numpy(float)
GD = g.groupby("date").alldup.agg(["sum", "size"]).reindex(days).to_numpy(float)
W = np.array([np.bincount(x, minlength=nD) for x in np.random.default_rng(SEED).integers(0, nD, (DRAWS, nD))])
rat = lambda Q: [round(float(v), 4) for v in np.percentile((W @ Q[:, 0]) / (W @ Q[:, 1]), [2.5, 97.5])]

tab = pd.DataFrame(dict(family=fams, setups=msetup, seat_sessions=seats.astype(int), active=acts.astype(int), raw_rate=rate, m=m, usable_pairs=npair,
    rho=rho, rho_is_pooled=FALL, DE=de, DE_lo=[ci(nb + k)[0] for k in range(L)], DE_hi=[ci(nb + k)[1] for k in range(L)], eff_rate=eff,
    eff_lo=[ci(nb + L + k)[0] for k in range(L)], eff_hi=[ci(nb + L + k)[1] for k in range(L)], rho_day_demeaned=rhoD, eff_rate_day_demeaned=effD,
    dup_share=t.groupby("fam").dup.mean().reindex(fams).to_numpy(), all_dup_active_share=g.groupby("fam").alldup.mean().reindex(fams).to_numpy()))
# value of ONE more seat at the family's present size: d/dm [m/(1+(m-1)rho)] x raw rate  [added, PROJECTION]
tab["next_seat_eff_PROJECTION"] = np.where(tab.m >= 1, (1 - tab.rho) / tab.DE**2, 1) * tab.raw_rate
e = tab[elig].copy(); e["rank_raw"] = e.raw_rate.rank(ascending=False, method="min").astype(int); e["rank_eff"] = e.eff_rate.rank(ascending=False, method="min").astype(int)
b3 = tab[big].copy(); b3["rank_raw"] = b3.raw_rate.rank(ascending=False).astype(int); b3["rank_eff"] = b3.eff_rate.rank(ascending=False).astype(int)
b3["rank_next"] = b3.next_seat_eff_PROJECTION.rank(ascending=False).astype(int)
half = len(e) // 2; top = lambda z, c, n: set(z.nlargest(n, c).family)
f3 = lambda x: round(float(x), 3)
q = lambda r, k: dict(pairs=int((~np.isnan(r[k])).sum()), mean=f3(np.nanmean(r[k])), median=f3(np.nanmedian(r[k])))
lo = []
for k in range(nD):
    w = wfull.copy(); w[k] = 0; r = paircorr(V, w); lo.append([wmean(r[same], one[same]), wmean(r[~same], one[~same]), arena(r, w, one)[2]])
lo = np.array(lo)
R = dict(note="Educational only - not financial advice. Source: Live (paper run 1), LR8 costs in, ARENA 12-02..12-22, testing accounts; PROJECTION where named. HOLD is time-ordered, partly seen.",
 definition="DE = 1+(m-1)*rho: m = active setups of the group in a session, rho = mean pair correlation of daily mean R on common active days (>=5), floored at 0. Effective active days = active days / DE. DE speaks to what a GROUP learns; a setup's own reps count is not cut by it.",
 sessions=nD, seat_sessions=int(seats.sum()), active=int(acts.sum()), active_setups=nS, trades=len(t),
 pair_corr=dict(within=q(r0, same), between=q(r0, ~same), within_day_demeaned=q(rd0, same), between_day_demeaned=q(rd0, ~same), within_ci=ci(0), within_ci_sessions_only=[f3(v) for v in np.nanpercentile(bs[:, 0], [2.5, 97.5])], between_ci=ci(1), within_minus_between_ci=ci(2),
   loo_within=[f3(lo[:, 0].min()), f3(lo[:, 0].max())], loo_between=[f3(lo[:, 1].min()), f3(lo[:, 1].max())], loo_arena_DE=[f3(lo[:, 2].min()), f3(lo[:, 2].max())]),
 icc_check=iccs,
 family_level=dict(active_per_effective=f3(wf_de), ci=ci(7), day_demeaned=f3(wf_deD), effective=round(float((acts / de).sum()), 1)),
 arena_level=dict(mean_pair_r=f3(x_all), r_ci=ci(3), active_per_session=round(m_all, 1), DE=f3(de_all), DE_ci=ci(5), effective_per_session=f3(m_all / de_all), eff_ci=ci(6)),
 null_shuffle=dict(within=f3(null[:, 0].mean()), within_p95=f3(np.percentile(null[:, 0], 95)), between=f3(null[:, 1].mean()), family_DE=f3(null[:, 2].mean()), family_DE_p95=f3(np.percentile(null[:, 2], 95)),
   p_family_DE=f3((null[:, 2] >= wf_de).mean()), p_within=f3((null[:, 0] >= pooled).mean()), p_spearman_multi=f3((null[:, 4] <= spear(rate, eff, big)).mean()),
   spearman_elig=f3(np.nanmean(null[:, 3])), spearman_big=f3(np.nanmean(null[:, 4]))),
 ranking=dict(eligible=int(elig.sum()), eligible_one_setup=int((elig & (msetup == 1)).sum()), eligible_DE_is_1=int((elig & (de == 1)).sum()), eligible_pooled_rho=int((elig & FALL).sum()),
   spearman=f3(spear(rate, eff, elig)), spearman_ci=ci(8), spearman_day_demeaned=f3(spear(rate, effD, elig)), top5_kept=len(top(e, "raw_rate", 5) & top(e, "eff_rate", 5)), top10_kept=len(top(e, "raw_rate", 10) & top(e, "eff_rate", 10)),
   multi_families=int(big.sum()), spearman_multi=f3(spear(rate, eff, big)), spearman_multi_ci=ci(9), spearman_multi_day_demeaned=f3(spear(rate, effD, big)), top3_raw_multi=b3.nlargest(3, "raw_rate").family.tolist(), top3_eff_multi=b3.nlargest(3, "eff_rate").family.tolist(),
   spearman_multi_next_seat_PROJECTION=f3(b3.raw_rate.rank().corr(b3.next_seat_eff_PROJECTION.rank())), top3_next_seat_PROJECTION=b3.nlargest(3, "next_seat_eff_PROJECTION").family.tolist()),
 duplicates=dict(share=round(float(t.dup.mean()), 4), ci=rat(D), same_family=round(float(t.dup_same.mean()), 4), any_time_earlier_same_day=round(float(t.dup_day.mean()), 4), placebo_prev_session=round(placebo, 4),
   all_dup_active_share=round(float(g.alldup.mean()), 4), all_dup_ci=rat(GD), on_1222=round(float(t[t.date == days[-1]].dup.mean()), 4), by_day=dict(zip(days, (D[:, 0] / D[:, 1]).round(3).tolist()))),
 multi_family_table=b3.sort_values("rank_raw").round(3).to_dict("records"), eligible_family_table=e.sort_values("rank_raw").round(3).to_dict("records"),
 configs=dict(planned=["pair correlation within vs between", "10-min duplicate share", "family re-rank on active/DE"], added=["day-demeaned DE and ranking", "arena-wide DE", "ANOVA ICC cross-check", "any-time-same-day duplicates", "families with >=3 setups only", "next-seat marginal value (PROJECTION)"], checks_not_counted=["shuffle null", "previous-session placebo", "leave-one-session-out"], total=9))
R = json.loads(re.sub(r"\bNaN\b", "null", json.dumps(R, default=lambda o: o.item())))
json.dump(R, open(f"{H}/results.json", "w"), indent=1, allow_nan=False)
print(json.dumps({k: v for k, v in R.items() if "table" not in k}, indent=1, default=lambda o: o.item()))
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
print(b3.sort_values("rank_raw").round(2).drop(columns=["rho_is_pooled"]).to_string()); print(e.sort_values("rank_raw").round(2)[["family", "setups", "seat_sessions", "raw_rate", "m", "usable_pairs", "rho", "DE", "eff_rate", "rank_raw", "rank_eff"]].to_string())
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
z = b3.sort_values("raw_rate").reset_index(drop=True); y = np.arange(len(z)); ink, mut, blue, org = "#0b0b0b", "#52514e", "#2a78d6", "#eb6834"
fig, ax = plt.subplots(figsize=(10, 9.6), facecolor="#fcfcfb"); ax.set_facecolor("#fcfcfb")
ax.hlines(y, z.eff_rate * 100, z.raw_rate * 100, color="#c3c2b7", lw=2, zorder=1)
ax.scatter(z.raw_rate * 100, y, s=75, color=blue, edgecolor="#fcfcfb", lw=1.5, zorder=3, label="Raw: active days per 100 seat-sessions")
ax.scatter(z.eff_rate * 100, y, s=75, color=org, marker="D", edgecolor="#fcfcfb", lw=1.5, zorder=4, label="After counting overlap within the family")
for k, a in z.iterrows():
    ax.text(104, k, f"{a.rank_raw} \u2192 {a.rank_eff}", va="center", fontsize=9.5, color=ink if abs(a.rank_raw - a.rank_eff) >= 5 else mut, fontweight="bold" if abs(a.rank_raw - a.rank_eff) >= 5 else "normal")
ax.text(104, len(z) - .1, "Rank", fontsize=9.5, color=mut)
ax.set_yticks(y, [f"{a.family}{'' if a.rho_is_pooled else ' *'}" for a in z.itertuples()], color=ink, fontsize=10); ax.set_xlim(-2, 114); ax.set_ylim(-.7, len(z) + .4)
ax.set_xticks(range(0, 101, 20)); ax.set_xlabel("Per 100 seat-sessions", color=mut); ax.tick_params(length=0, labelcolor=mut, axis="x"); ax.grid(axis="x", color="#e1e0d9", lw=.8); ax.set_axisbelow(True)
for v in ax.spines.values(): v.set_visible(False)
ax.legend(loc="lower right", bbox_to_anchor=(.9, .03), frameon=False, fontsize=10, labelcolor=ink)
fig.text(.02, .965, "The busiest families repeat themselves, so their lead shrinks", fontsize=15, fontweight="bold", color=ink)
fig.text(.02, .94, f"Families with 3+ setups. Rank agreement raw vs adjusted {R['ranking']['spearman_multi']:.2f}; the order at the top is not reliable (few pairs, 15 sessions).", fontsize=10, color=mut)
fig.text(.02, .012, "Source: Live (paper), testing accounts, 2026-12-02 to 12-22, costs in. * = overlap measured on the family's own setups (3+ pairs); others use the pooled value 0.25.\nEducational only - not financial advice.", fontsize=8.5, color=mut)
fig.subplots_adjust(left=.17, right=.98, top=.92, bottom=.1); fig.savefig(f"{B}/charts/t5_newinfo.png", dpi=130)
