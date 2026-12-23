"""T2 account effect (Live, testing accounts, run 1). Definitions: ../PREREG.md + AMENDMENTS 1, 6, 7.
Educational only - not financial advice. Research only."""
import json, os, re
os.environ["OMP_NUM_THREADS"] = os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np, pandas as pd
from scipy.stats import spearmanr, f as fdist
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "..", "data")
ACC = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen"]
NAME = dict(zip(ACC, ["Testing H", "Testing G", "Testing A", "Testing B", "Testing C", "Testing D", "Testing E", "Testing F", "Generator"]))
WIN = {"OPEN", "AM", "LAM", "MID", "LUNCH", "PM", "LATE"}
rng = np.random.default_rng(1223); r3 = lambda x: round(float(x), 4)

b = pd.read_csv(f"{D}/setup_sessions.csv.gz")
b = b[(b.seat_inferred == 0) & (b.account != "graveyard")].reset_index(drop=True)
t = pd.read_csv(f"{D}/trades.csv.gz", usecols=["setup", "side"]); s = pd.read_csv(f"{D}/signals_arena.csv.gz")
sides = pd.concat([t, s[["setup", "side"]]]).drop_duplicates().groupby("setup").side.apply(set)
def side_of(k):
    tk = [x for x in re.split(r"[-_]", k) if x in ("long", "short")]
    if tk: return tk[-1]
    v = sides.get(k, set())
    return "unknown" if not v else "both" if len(v) > 1 else ("long" if 1 in v else "short")
def grp(k, f): return f if f != "GEN" else "GEN-" + next((x for x in k.split("-") if x in WIN), "NA")
u = b.drop_duplicates("setup"); smap = {k: side_of(k) for k in u.setup}
b["side"] = b.setup.map(smap); b["g"] = [grp(k, f) for k, f in zip(b.setup, b.family)]
b["gs"] = b.g + "|" + b.side; b["gen"] = (b.family == "GEN").astype(int)
b = b.sort_values(["date", "account", "setup"]).reset_index(drop=True)
b["age_seat"] = b.groupby(["setup", "account"]).cumcount(); b["age_any"] = b.groupby("setup").date.rank("dense") - 1
a = b[b.arena == 1].copy(); out = {}

# ---------- (a) mix-adjusted rate ----------
def resid(N, X, gside):
    """N, X: (..., A, G) seats / active. Expectation leaves the account out: same family x side if >= 10 seats, else same side, else all."""
    No, Xo = N.sum(-2, keepdims=True) - N, X.sum(-2, keepdims=True) - X
    e_all = Xo.sum(-1, keepdims=True) / np.maximum(No.sum(-1, keepdims=True), 1); e = np.broadcast_to(e_all, N.shape).copy()
    for sd in np.unique(gside):
        m = gside == sd; n = No[..., m].sum(-1, keepdims=True)
        e[..., m] = np.where(n >= 10, Xo[..., m].sum(-1, keepdims=True) / np.maximum(n, 1), e_all)
    e = np.where(No >= 10, Xo / np.maximum(No, 1), e)
    n = N.sum(-1); return X.sum(-1) / np.maximum(n, 1) - (N * e).sum(-1) / np.maximum(n, 1), n
def wsd(r, n):
    m = (r * n).sum(-1, keepdims=True) / n.sum(-1, keepdims=True)
    return np.sqrt((n * (r - m) ** 2).sum(-1) / n.sum(-1))
def cube(d, key):
    """(cluster, A, G) seat and active counts."""
    c = pd.Categorical(d[key]); g = pd.Categorical(d.gs); ai = d.account.map(ACC.index).values
    N = np.zeros((len(c.categories), 9, len(g.categories))); X = N.copy()
    np.add.at(N, (c.codes, ai, g.codes), 1); np.add.at(X, (c.codes, ai, g.codes), d.active.values)
    return N, X, np.array([x.split("|")[1] for x in g.categories]), list(c.categories)
def boot(d, key, B=10000):
    N, X, gs, c = cube(d, key); k = len(c); R = []
    for _ in range(10):
        W = rng.multinomial(k, np.ones(k) / k, size=B // 10)
        R.append(resid(np.tensordot(W, N, 1), np.tensordot(W, X, 1), gs)[0])
    return np.percentile(np.concatenate(R), [2.5, 97.5], axis=0)
def table(d, ci=True):
    N, X, gs, _ = cube(d, "date"); r, n = resid(N.sum(0), X.sum(0), gs); T = []
    if ci: cs, cu = boot(d, "date"), boot(d, "setup")
    for i, k in enumerate(ACC):
        x = d[d.account == k]; row = dict(account=NAME[k], seat_sessions=int(n[i]), raw_rate=r3(x.active.mean()), expected=r3(x.active.mean() - r[i]), adj_gap=r3(r[i]))
        if ci:
            w = cs if cs[1, i] - cs[0, i] > cu[1, i] - cu[0, i] else cu
            row |= dict(ci_session=[r3(v) for v in cs[:, i]], ci_setup=[r3(v) for v in cu[:, i]], ci_wider=[r3(v) for v in w[:, i]])
        T.append(row)
    return T, r, n
T, r0, n0 = table(a); out["a_accounts_ARENA"] = T; out["a_sd_actual_seating"] = r3(wsd(r0, n0))
N, X, gs, _ = cube(a, "date"); No = N.sum(0).sum(0) - N.sum(0)
out["a_fallback_share_of_seats"] = r3((N.sum(0) * (No < 10)).sum() / N.sum())

def perm(d, strata, B=1000):
    """Whole setup records move; labels shuffled within strata; movers sit in their modal account."""
    N, X, gs, st = cube(d, "setup"); N, X = N.sum(1), X.sum(1)          # (S, G)
    lab = d.groupby("setup").account.agg(lambda z: z.value_counts().index[0]).reindex(st).map(ACC.index).values
    sg = d.drop_duplicates("setup").set_index("setup")[strata].astype(str).agg("|".join, axis=1).reindex(st).values
    def stat(l):
        O = np.eye(9)[l]; r, n = resid(O.T @ N, O.T @ X, gs); return wsd(r, n), r
    s0, rr = stat(lab); S, R = [], []
    for _ in range(B):
        l = lab.copy()
        for v in np.unique(sg):
            i = np.where(sg == v)[0]; l[i] = l[rng.permutation(i)]
        q = stat(l); S.append(q[0]); R.append(q[1])
    S, R = np.array(S), np.array(R); c = R.mean(0); sd = R.std(0)
    p = ((np.abs(R - c) >= np.abs(rr - c)).sum(0) + 1) / (B + 1)
    mx = (np.abs(R - c) / sd).max(1); pm = [((mx >= abs(z)).sum() + 1) / (B + 1) for z in (rr - c) / sd]
    return dict(sd_observed=r3(s0), sd_chance_median=r3(np.median(S)), sd_chance_p95=r3(np.percentile(S, 95)), p=r3(((S >= s0).sum() + 1) / (B + 1)),
                per_account_p=dict(zip(NAME.values(), map(r3, p))), per_account_p_multiplicity=dict(zip(NAME.values(), map(r3, pm)))), R
out["a_permutation_within_side"], R1 = perm(a, ["side"])
out["a_permutation_within_side_x_GEN_[added]"], _ = perm(a, ["side", "gen"])
A1, H1 = a[a.date <= "2026-12-11"], a[a.date >= "2026-12-14"]
_, ra, _ = table(A1, False); _, rh, _ = table(H1, False)
out["a_persistence_ARENA-A_to_HOLD_[added]"] = dict(rho=r3(spearmanr(ra, rh)[0]), arena_a=dict(zip(NAME.values(), map(r3, ra))), hold=dict(zip(NAME.values(), map(r3, rh))),
    note="same setups mostly stay in the same account, so persistence mixes setup and account; HOLD is time-ordered, partly seen")
# setups NEW in HOLD give an account test that does not reuse the same setups
nw = H1[~H1.setup.isin(A1.setup)]; out["a_new_in_HOLD_setups"] = {NAME[k]: [int(len(x)), int(x.setup.nunique()), r3(x.active.mean())] for k, x in nw.groupby("account")}
x22 = a[a.date == "2026-12-22"]; out["a_1222_alone_active_of_seats"] = {NAME[k]: f"{int(x.active.sum())}/{len(x)}" for k, x in x22.groupby("account")}

# ---------- do GEN share, seat age, late starts or halts explain it? [added] ----------
def design(d, cols): return np.column_stack([np.ones(len(d))] + [pd.get_dummies(d[c], drop_first=True).values.astype(float) for c in cols])
def fit(d, cols):
    M = design(d, cols); y = d.active.values.astype(float); q, *_ = np.linalg.lstsq(M, y, rcond=None); return y - M @ q, np.linalg.matrix_rank(M)
a["age_b"] = pd.cut(a.age_seat, [-1, 4, 9, 19, 99], labels=["0-4", "5-9", "10-19", "20+"]).astype(str)
out["age_rate_by_bucket"] = {f"{'GEN' if g else 'other'} {k}": [int(len(x)), r3(x.active.mean())] for (g, k), x in a.groupby(["gen", "age_b"])}
a["gst"] = a.gen.astype(str) + a.side
rows = []
for k in ACC:                       # leave-account-out: fit on the other accounts, predict this one
    i = a.account == k; row = dict(account=NAME[k], gen_share=r3(a[i].gen.mean()), median_seat_age=float(a[i].age_seat.median()), seats_new_lt5=r3((a[i].age_seat < 5).mean()), raw_gap=r3(a[i].active.mean() - a[~i].active.mean()))
    for nm, cols in [("after_GEN_side", ["gst"]), ("after_GEN_side_age", ["gst", "age_b"])]:
        M = design(a, cols); q, *_ = np.linalg.lstsq(M[~i.values], a.active.values[~i.values], rcond=None); row[nm] = r3((a.active.values - M @ q)[i.values].mean())
    row["after_family_side_mix"] = T[ACC.index(k)]["adj_gap"]
    rows.append(row)
s = s[s.account != "graveyard"]; s["min"] = pd.to_datetime(s.ts).dt.hour * 60 + pd.to_datetime(s.ts).dt.minute
af = s.groupby(["account", "date"])["min"].min().rename("acct_first"); sf = s.groupby(["setup", "date"])["min"].min().groupby("setup").median().rename("setup_first")
c = a.merge(af.reset_index(), how="left", on=["account", "date"]).merge(sf.reset_index(), how="left", on="setup")
own = (c.groupby("setup").active.transform("sum") - c.active) / (c.groupby("setup").active.transform("size") - 1).clip(lower=1)
c["late_lost"] = np.where((c.active == 0) & (c.signals == 0) & (c.setup_first < c.acct_first), own, 0)
hk = set(map(tuple, s[s.bucket.isin(["halted", "halt"]) | (s.reason == "daily loss limit")][["setup", "date"]].values))
c["halt"] = [int((k, d) in hk) for k, d in zip(c.setup, c.date)]
c["halt_silent"] = ((c.active == 0) & (c.halt == 1)).astype(int)
for q in rows:
    x = c[c.account.map(NAME) == q["account"]]
    q |= dict(median_first_signal=f"{int(af[x.account.iloc[0]].median()) // 60:02d}:{int(af[x.account.iloc[0]].median()) % 60:02d}", late_start_max_pts=r3(x.late_lost.mean()), halt_silent_max_pts=r3(x.halt_silent.mean()),
              halted_seat_share=r3(x.halt.mean()), no_signal_share=r3((x.signals == 0).mean()))
out["explain_[added]"] = rows
# late-window GEN only (window opens after 10:45, so a 09:50-10:15 start cannot matter)
lw = a[a.g.isin(["GEN-LAM", "GEN-MID", "GEN-LUNCH", "GEN-PM", "GEN-LATE"])]
out["late_window_GEN_rate"] = {NAME[k]: [int(len(x)), r3(x.active.mean())] for k, x in lw.groupby("account")}

# ---------- (b) movers ----------
dup = b.duplicated(["setup", "date"], keep=False); m = b[~dup].copy()
nmv = m.groupby("setup").account.nunique(); base = m[m.setup.isin(nmv[nmv == 1].index)].groupby("date").active.agg(["sum", "size"])
m = m[m.setup.isin(nmv[nmv > 1].index)].merge((base["sum"] / base["size"]).rename("day_rate").reset_index(), on="date").sort_values(["setup", "date"])
m["dm"] = m.active - m.day_rate
m["spell"] = ((m.account != m.account.shift()) | (m.setup != m.setup.shift())).cumsum()
sp = m.groupby("spell").agg(setup=("setup", "first"), account=("account", "first"), start=("date", "min"), end=("date", "max"), n=("date", "size"), rate=("active", "mean"), dm=("dm", "mean")).reset_index()
sp = sp[sp.n >= 5]; mv = []
for k, x in sp.groupby("setup"):
    x = x.to_dict("records")
    for p, q in zip(x, x[1:]):
        if p["account"] != q["account"]: mv.append(dict(setup=k, frm=p["account"], to=q["account"], date=q["start"], n0=p["n"], n1=q["n"], rate0=p["rate"], rate1=q["rate"], change=q["dm"] - p["dm"], start_dm=p["dm"]))
mv = pd.DataFrame(mv)
def cboot(d):
    g = d.groupby("setup").change.agg(["sum", "size"]).values; W = rng.integers(0, len(g), (10000, len(g))); return [r3(v) for v in np.percentile(g[W, 0].sum(1) / g[W, 1].sum(1), [2.5, 97.5])]
ar = b[b.arena == 0]; Np, Xp, gp, _ = cube(ar, "date"); rp, _ = resid(Np.sum(0), Xp.sum(0), gp); pr = dict(zip(ACC, rp))
mv["gap_diff"] = mv.to.map(pr) - mv.frm.map(pr)
rr, pp = spearmanr(mv.gap_diff, mv.change)
def msum(d): return dict(moves=len(d), setups=int(d.setup.nunique()), rate_before=r3(d.rate0.mean()), rate_after=r3(d.rate1.mean()), change_date_adj=r3(d.change.mean()), ci=cboot(d))
out["b_movers"] = dict(all=msum(mv), moved_in_ARENA=int((mv.date >= "2026-12-02").sum()), started_quiet=msum(mv[mv.start_dm < 0]), started_busy=msum(mv[mv.start_dm >= 0]),
    rho_change_vs_account_gap_diff_PRE=r3(rr), p_naive=r3(pp), rho_change_vs_starting_level=r3(spearmanr(mv.start_dm, mv.change)[0]),
    note="descriptive: moves were made because of low activity, regression to the mean expected")
out["b_moves_by_destination"] = {NAME[k]: [int(len(x)), r3(x.change.mean())] for k, x in mv.groupby("to")}
out["b_moves_by_origin"] = {NAME[k]: [int(len(x)), r3(x.rate0.mean()), r3(x.rate1.mean()), r3(x.change.mean())] for k, x in mv.groupby("frm")}
# placebo [added]: setups that stayed put, same dates split at the move date, same GEN flag, 5 nearest on the before-level
P = b[b.setup.isin(nmv[nmv == 1].index)].copy(); P["dm"] = P.active - P.date.map(base["sum"] / base["size"])
dl = sorted(b.date.unique()); Z = P.pivot_table(index="setup", columns="date", values="dm").reindex(columns=dl).values; zi = sorted(P.setup.unique()); zg = np.array([k.startswith("GEN") for k in zi])
ends = {(r.setup, r.start): r.end for r in sp.itertuples()}; st0 = {(r.setup, r.account, r.n): r.start for r in sp.itertuples()}; pl = []
for q in mv.itertuples():
    i0, i1, i2 = dl.index(st0[(q.setup, q.frm, q.n0)]), dl.index(q.date), dl.index(ends[(q.setup, q.date)])
    B0, A0 = Z[:, i0:i1], Z[:, i1:i2 + 1]; ok = ((~np.isnan(B0)).sum(1) >= 5) & ((~np.isnan(A0)).sum(1) >= 5) & (zg == q.setup.startswith("GEN"))
    if ok.sum() < 5: pl.append((np.nan, np.nan)); continue
    mb, ma = np.nanmean(B0[ok], 1), np.nanmean(A0[ok], 1); j = np.argsort(np.abs(mb - q.start_dm), kind="stable")[:5]; pl.append(((ma - mb)[j].mean(), np.abs(mb - q.start_dm)[j].mean()))
mv["placebo"], mv["miss"] = zip(*pl); pm = mv.dropna(subset=["placebo"]).copy(); pm["raw"] = pm.change; pm["change"] = pm.raw - pm.placebo
def ps(d): return dict(moves=len(d), change_movers=r3(d.raw.mean()), change_stayers=r3(d.placebo.mean()), extra_from_moving=r3(d.change.mean()), ci_setup=cboot(d), before_level_mismatch=r3(d.miss.mean()))
out["b_placebo_stayers_[added]"] = dict(all=ps(pm), non_GEN=ps(pm[~pm.setup.str.startswith("GEN")]), GEN=ps(pm[pm.setup.str.startswith("GEN")]), started_quiet=ps(pm[pm.start_dm < 0]), started_busy=ps(pm[pm.start_dm >= 0]), good_match_only=ps(pm[pm.miss < .1]))
# Generator account vs GEN setups elsewhere, with the 2-year screen day-rate as a control [added]
gs2 = pd.read_csv(f"{D}/../../../accel_1222/r2/activerate/gen_screen.csv").drop_duplicates("setup").set_index("setup").screen_day_rate
z = a[(a.gen == 1)].copy(); z["sdr"] = z.setup.map(gs2); z["ing"] = (z.account == "gen").astype(float); z = z.dropna(subset=["sdr"]).reset_index(drop=True)
def gco(d, sdr):
    cols = [np.ones(len(d)), d.ing.values] + ([d.sdr.values] if sdr else []) + [pd.get_dummies(d.gs, drop_first=True).values.astype(float)]
    M = np.column_stack(cols); U = pd.Categorical(d.setup); k = len(U.categories); f = lambda w: np.linalg.lstsq(M * np.sqrt(w)[:, None], d.active.values * np.sqrt(w), rcond=None)[0][1]
    bs = [f(np.bincount(rng.integers(0, k, k), minlength=k)[U.codes].astype(float)) for _ in range(1000)]; return dict(coef=r3(f(np.ones(len(d)))), ci_setup=[r3(v) for v in np.percentile(bs, [2.5, 97.5])])
out["generator_vs_GEN_elsewhere_[added]"] = dict(seats=[int(z.ing.sum()), int((1 - z.ing).sum())], raw=[r3(z[z.ing == 1].active.mean()), r3(z[z.ing == 0].active.mean())],
    screen_day_rate_2yr_screen=[r3(z[z.ing == 1].sdr.mean()), r3(z[z.ing == 0].sdr.mean())], window_side_adj=gco(z, False), window_side_and_screen_rate_adj=gco(z, True))
# where is the Generator gap: fewer signal days (setup property) or more blocked signal days (account property)? [added]
z["sig"] = (z.signals > 0).astype(int); fg = pm[(pm.frm == "gen") & pm.setup.str.startswith("GEN")]
hz = c[c.gen == 1]; dq = {}
for nm, x in [("Generator", z[z.ing == 1]), ("GEN elsewhere", z[z.ing == 0])]: dq[nm] = dict(signal_day_rate=r3(x.sig.mean()), active_given_signal=r3(x.active.sum() / x.sig.sum()))
bf, afr = [], []
for q in mv[(mv.frm == "gen")].itertuples():
    x0 = m[(m.setup == q.setup) & (m.account == "gen") & (m.date < q.date)]; x1 = m[(m.setup == q.setup) & (m.date >= q.date) & (m.date <= ends[(q.setup, q.date)])]
    bf.append((len(x0), (x0.signals > 0).sum(), x0.active.sum())); afr.append((len(x1), (x1.signals > 0).sum(), x1.active.sum()))
for nm, q in [("movers while in Generator", bf), ("same setups after leaving", afr)]:
    q = np.array(q).sum(0); dq[nm] = dict(seats=int(q[0]), signal_day_rate=r3(q[1] / q[0]), active_given_signal=r3(q[2] / q[1]))
out["generator_gap_source_[added]"] = dq
out["b_from_Generator_vs_stayers"] = ps(fg); out["b_from_Generator_moved_in_ARENA"] = int((fg.date >= "2026-12-02").sum())
# two-way fixed effects: account coefficients come only from movers
# ---------- (c) variance shares ----------
def shares(d, fac):
    full, k = fit(d, fac); y = d.active - d.active.mean(); sst = (y ** 2).sum(); sf = (full ** 2).sum(); o = dict(n=len(d), R2_full=r3(1 - sf / sst))
    for f in fac:
        e, kr = fit(d, [z for z in fac if z != f]); s1 = (e ** 2).sum(); df = k - kr; F = (s1 - sf) / df / (sf / (len(d) - k))
        o[f] = dict(drop_one=r3((s1 - sf) / sst), chance=r3(df * sf / (len(d) - k) / sst), df=int(df), p_F_naive=r3(fdist.sf(F, df, len(d) - k)))
    return o
out["c_shares_ARENA"] = shares(a, ["setup", "date", "account"])
out["c_shares_ARENA_family_side_instead_of_setup_[added]"] = shares(a, ["gs", "date", "account"])
w = b[~dup].copy(); out["c_shares_whole_window_[added]"] = shares(w, ["setup", "date", "account"])
out["configs"] = dict(planned=3, added=10, list=["a", "b", "c", "[added] perm side x GEN", "[added] ARENA-A->HOLD persistence", "[added] GEN x side adj", "[added] GEN x side x age adj", "[added] late-start and halt bound", "[added] c with family x side", "[added] c whole window", "[added] stayer placebo for movers", "[added] Generator vs GEN elsewhere with screen day-rate", "[added] signal days vs blocked days"])
json.dump(out, open(f"{H}/results.json", "w"), indent=1); print(json.dumps(out, indent=1))

# ---------- chart ----------
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
o = np.argsort(r0); med = R1.mean(0); lo, hi = np.percentile(R1, [2.5, 97.5], axis=0) * 100
fig, ax = plt.subplots(figsize=(9.5, 5.8), facecolor="#fcfcfb"); ax.set_facecolor("#fcfcfb"); y = np.arange(9)
ax.barh(y, hi[o] - lo[o], left=lo[o], height=.5, color="#dddcd6", label="Range luck alone gives (95% of 1,000 shuffles of setups)")
ax.scatter(r0[o] * 100, y, s=80, color="#2a78d6", edgecolor="#fcfcfb", lw=2, zorder=3, label="Actual account, after adjusting for its mix of setups")
for i, j in enumerate(o): ax.annotate(f"{r0[j]*100:+.1f}", (r0[j] * 100, i), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=9, color="#0b0b0b")
ax.axvline(0, color="#8a8984", lw=1); ax.set_yticks(y, [f"{NAME[ACC[j]]}  (raw {T[j]['raw_rate']*100:.0f}%)" for j in o]); ax.set_ylim(-.6, 8.7); ax.set_xlim(-13, 13)
ax.set_xlabel("Active-day rate vs what the same kind of setups do in the other accounts (percentage points)", color="#52514e")
for q in ("top", "right", "left"): ax.spines[q].set_visible(False)
ax.tick_params(length=0); ax.grid(axis="x", color="#ecebe6"); ax.set_axisbelow(True)
pv = out["a_permutation_within_side"]["p"]; inside = int(((r0 * 100 >= lo) & (r0 * 100 <= hi)).sum())
fig.suptitle(f"No account difference is shown once the setup mix is allowed for" if pv > .05 else "Accounts differ more than luck alone gives", x=.02, ha="left", fontsize=13, fontweight="bold", color="#0b0b0b")
fig.legend(loc="upper left", bbox_to_anchor=(.012, .945), frameon=False, fontsize=9, ncol=1)
fig.text(.02, .012, f"Source: Live (paper), 2026-12-02 to 12-22, 15 sessions, {len(a):,} seat-days. Overall shuffle test p = {pv:.2f}. Educational only - not financial advice.", fontsize=8, color="#52514e")
fig.tight_layout(rect=(0, .035, 1, .92)); fig.savefig(f"{H}/../charts/t2_account.png", dpi=150)
