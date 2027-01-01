"""Educational only — not financial advice

B26 plan critic: power of P1..P5, beta-error leak, split date. Run BEFORE any primary test is scored.
Source: Live lots (scratch lots.pkl built by build.py), R after LR8. Uses DISPERSION ONLY: day totals are centred or
sign-randomised before anything is measured; no mean of r / market / rest and no early-late correlation of the real
data is printed or saved. Means are computed internally only to centre.

Run:  B26=<scratch>/b26 python p0_power.py      -> results/p0_power.csv  (about 3 minutes)
"""
import os
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import rankdata, norm

S = Path(os.environ["B26"]); RES = Path(__file__).parents[1] / "results"; rng = np.random.default_rng(26)
OUT = []
def put(test, item, value, unit, note=""):
    OUT.append(dict(test=test, item=item, value=value, unit=unit, note=note)); print(f"{test:8s} {item:62s} {value:>10.4g} {unit:14s} {note}")

u = pd.read_pickle(S / "lots.pkl"); f = u[u.full_split].copy()
days = sorted(u.date.unique()); N = len(days); di = {d: i for i, d in enumerate(days)}
act = f.groupby("setup").date.nunique(); Q = sorted(act[act >= 15].index); q = f[f.setup.isin(Q)].copy(); q["d"] = q.date.map(di)
FLIPS = rng.choice(np.array([-1, 1], np.float32), (N, 20000))

# ---------- 3. split date ----------
early = days[: N // 2]; late = days[N // 2:]
put("split", "sessions with a lot (all arena accounts)", N, "sessions", f"{days[0]}..{days[-1]}")
put("split", "sessions with a qualifying-pool lot", q.date.nunique(), "sessions")
put("split", "early half = first floor(N/2) sessions", len(early), "sessions", f"{early[0]}..{early[-1]}")
put("split", "late half", len(late), "sessions", f"{late[0]}..{late[-1]} (N odd: the median session {days[N // 2]} is the first late one)")
assert (f.late_half == (f.date >= late[0])).all()
a2 = f.assign(h=f.date >= late[0]).groupby(["setup", "h"]).date.nunique().unstack(fill_value=0)
P45 = sorted(a2[(a2[False] >= 8) & (a2[True] >= 8)].index); K = len(P45)
put("split", "setups with >= 8 active days in each half (P4/P5)", K, "setups", f"all qualifying: {set(P45) <= set(Q)}")
sid = f.groupby("setup").side.first()
put("split", "  of them long / short (first lot's side)", int((sid[P45] > 0).sum()), "long", f"{int((sid[P45] < 0).sum())} short")
ar = pd.read_csv(S / "arena_now.csv"); inn = set(ar.setup[ar.in_arena_1231 == 1])
put("split", "  of them still in the arena on 12-31", len(set(P45) & inn), "setups")
p45 = f[f.setup.isin(P45)]
put("split", "  their lots early / late", int((~p45.late_half).sum()), "lots early", f"{int(p45.late_half.sum())} late")
put("split", "  median active days early / late", float(a2.loc[P45, False].median()), "days early", f"{a2.loc[P45, True].median():.0f} late")
put("split", "pool lots early / late (qualifying setups)", int((~q.late_half).sum()), "lots early", f"{int(q.late_half.sum())} late")

# ---------- 1a. P1 / P2 / P3: smallest visible mean at 80% power ----------
KG = np.arange(0, 12.01, 0.25)
def mde(T, n, alphas, sims=400):
    """T, n = day totals and day lot counts. Centre, give whole days random signs, plant k x SE per lot, run the day-flip
    test (20,000 flips, lib15.flip_p form). Returns SE (lib15.stat form) and, per alpha, the smallest planted mean with
    80% power for (p < alpha) and for (p < alpha AND mean > 0 AND mean w/o best day > 0)."""
    G = len(T); e = T - T.sum() / n.sum() * n; se = np.sqrt((e ** 2).sum() * G / (G - 1)) / n.sum(); F = FLIPS[:G]
    pw = np.zeros((len(KG), len(alphas), 2))
    for a, k in enumerate(KG):
        X = (rng.choice([-1., 1.], (sims, G)) * e + k * se * n).astype(np.float32); tot = X.sum(1)
        p = (1 + (np.abs(X @ F) >= np.abs(tot)[:, None] - 1e-9).sum(1)) / (F.shape[1] + 1); pos = (tot > 0) & (tot - X.max(1) > 0)
        for b, al in enumerate(alphas): pw[a, b] = (p < al).mean(), ((p < al) & pos).mean()
    def first80(c):
        i = np.argmax(c >= .8)
        if c[i] < .8: return np.nan
        return KG[i] if i == 0 else KG[i - 1] + (KG[i] - KG[i - 1]) * (.8 - c[i - 1]) / (c[i] - c[i - 1])
    return se, np.array([[first80(pw[:, b, j]) for j in range(2)] for b in range(len(alphas))]) * se

for nm, col in [("P1", "rest"), ("P2", "market")]:
    for lab, x in [("all pool lots", q), ("without cut lots", q[~q.cut]), ("without 6 fault / half days", q[~q.fault_day & ~q.half_day])]:
        g = x.groupby("date")[col].agg(["sum", "size"]); T, n = g["sum"].to_numpy(), g["size"].to_numpy().astype(float); se, m = mde(T, n, [0.05, 0.01], sims=2000)
        e = T - T.sum() / n.sum() * n
        put(nm, f"{lab}: lots", n.sum(), "lots", f"{len(T)} days")
        put(nm, f"{lab}: day-clustered SE of the mean {col}", se, "R per lot", "centred day totals")
        put(nm, f"{lab}: effective days (sum|e|)^2 / sum e^2", np.abs(e).sum() ** 2 / (e ** 2).sum(), "days", "how many equal days the noise is worth")
        put(nm, f"{lab}: smallest mean seen, 80% power, p < 0.05", m[0, 0], "R per lot", f"= {m[0, 0] / se:.2f} SE (flip test, simulated)")
        put(nm, f"{lab}: smallest mean seen, 80% power, p < 0.01 (Holm worst case of 5)", m[1, 0], "R per lot", f"= {m[1, 0] / se:.2f} SE")

AH = 0.05 / len(Q); rows = []
for s, x in q.groupby("setup"):
    g = x.groupby("date").rest.agg(["sum", "size"]); T, n = g["sum"].to_numpy(), g["size"].to_numpy().astype(float); se, m = mde(T, n, [0.05, AH])
    rows.append(dict(setup=s, days=len(T), lots=n.sum(), se=se, m05=m[0, 0], m05pos=m[0, 1], mholm=m[1, 0], mholmpos=m[1, 1], sd_lot=x.rest.std()))
P3 = pd.DataFrame(rows)
put("P3", "qualifying setups", len(P3), "setups", f"{int((P3.lots >= 30).sum())} with >= 30 lots")
put("P3", "Holm first-step level 0.05 / setups", AH, "p", f"10/20001 = {10 / 20001:.6f}: the prereg's own rule keeps 20,000 flips (see amendment)")
put("P3", "smallest p a day-flip test can give at 15 active days", 2 / 2 ** 15, "p", "below the Holm level, so reachable in principle")
for c, lab in [("se", "day-clustered SE of avg rest"), ("m05", "smallest avg rest seen, 80% power, raw p < 0.05"), ("m05pos", "  same AND avg > 0 AND w/o best day > 0"),
               ("mholm", "smallest avg rest seen, 80% power, Holm level"), ("mholmpos", "  same AND avg > 0 AND w/o best day > 0 ('still earns')")]:
    v = P3[c]; put("P3", f"{lab}: median setup", v.median(), "R per lot", f"quartiles {v.quantile(.25):.3f} / {v.quantile(.75):.3f}; min {v.min():.3f}; not reachable on the 0-12 SE grid: {int(v.isna().sum())} setups")
put("P3", "Holm-level smallest avg rest as a multiple of SE: median", (P3.mholmpos / P3.se).median(), "SE", "normal theory says 4.27 SE; few days and fat days cost the rest")
put("P3", "setups whose Holm-level smallest visible avg rest is <= 0.10R", int((P3.mholmpos <= .10).sum()), "setups")
put("P3", "setups whose Holm-level smallest visible avg rest is <= 0.25R", int((P3.mholmpos <= .25).sum()), "setups")
put("P3", "setups whose raw-5% smallest visible avg rest is <= 0.10R", int((P3.m05pos <= .10).sum()), "setups")
put("P3", "SD of rest across lots: median setup", P3.sd_lot.median(), "R", "for scale")
# Monte-Carlo wobble of a 20,000-flip p sitting at the Holm level
for B in (20000, 200000): put("P3", f"Monte-Carlo SD of a p at the Holm level with {B:,} flips", np.sqrt(AH * (1 - AH) / B), "p", f"= {np.sqrt(AH * (1 - AH) / B) / AH:.0%} of the level")

# ---------- 1b. P4 / P5 by simulation ----------
ix = {s: i for i, s in enumerate(P45)}; x = p45.assign(i=p45.setup.map(ix), d=p45.date.map(di))
def mat(col): M = np.zeros((K, N)); np.add.at(M, (x.i.to_numpy(), x.d.to_numpy()), x[col].to_numpy() if col else 1.0); return M
Rm, Mm, Nm = mat("rest"), mat("market"), mat(None); H = np.arange(N) >= N // 2; nE, nL = Nm[:, ~H].sum(1), Nm[:, H].sum(1)
def sp(a, b): a, b = rankdata(a, axis=-1), rankdata(b, axis=-1); a = a - a.mean(-1, keepdims=True); b = b - b.mean(-1, keepdims=True); return (a * b).sum(-1) / np.sqrt((a ** 2).sum(-1) * (b ** 2).sum(-1))
PERM = np.abs(sp(np.argsort(rng.random((20000, K)), 1).astype(float), np.arange(K, dtype=float)[None]))       # setup-shuffle null of Spearman, no ties
def world(tau, shared=True, flipmkt=True):
    """whole days get random signs (one per day, shared by all setups and by both parts, so net = market + rest and the
    ties between setups on a day stay); a true stock-specific edge mu_i ~ N(0, tau) R per lot is planted in both halves"""
    s = rng.choice([-1., 1.], N) if shared else rng.choice([-1., 1.], (K, N)); mu = rng.normal(0, tau, K)
    R = s * Rm + mu[:, None] * Nm; M = s * Mm; Z = R + M
    return R[:, ~H].sum(1) / nE, R[:, H].sum(1) / nL, Z[:, ~H].sum(1) / nE, Z[:, H].sum(1) / nL
def run(tau, sims=600, boot=1000, shared=True):
    o = []
    for _ in range(sims):
        re, rl, ne, nl = world(tau, shared); rho = sp(re, rl); p4 = (1 + (PERM >= abs(rho) - 1e-12).sum()) / (len(PERM) + 1); D = sp(re, nl) - sp(ne, nl)
        b = rng.integers(0, K, (boot, K)); Db = sp(re[b], nl[b]) - sp(ne[b], nl[b]); p5 = min(1, 2 * min((Db <= 0).mean(), (Db >= 0).mean())); o.append((rho, p4, D, p5, sp(ne, nl), sp(re, ne)))
    return np.array(o)
half_se = np.sqrt(((Rm[:, ~H] ** 2).sum(1)) / nE ** 2 + ((Rm[:, H] ** 2).sum(1)) / nL ** 2) / np.sqrt(2)
put("P4/P5", "setups", K, "setups")
put("P4/P5", "noise of a half's avg rest (root of sum of squared day totals / lots): median setup", np.median(half_se), "R per lot", "uncentred day totals, both halves averaged")
half_m = np.sqrt(((Mm[:, ~H] ** 2).sum(1)) / nE ** 2 + ((Mm[:, H] ** 2).sum(1)) / nL ** 2) / np.sqrt(2)
put("P4/P5", "noise of a half's avg market part, same form: median setup", np.median(half_m), "R per lot", f"median ratio market noise / rest noise per setup {np.median(half_m / half_se):.2f}")
put("P4/P5", "setup-shuffle critical |Spearman| at p < 0.05", np.quantile(PERM, .95), "rho", f"at p < 0.01: {np.quantile(PERM, .99):.3f}")
null = {}
for sh in (True, False):
    z = run(0, sims=2000, boot=500, shared=sh); null[sh] = z; lab = "ONE sign per day shared by setups" if sh else "signs separate per setup (described)"
    put("P4", f"false-alarm rate at nominal 5%, no persistence, {lab}", (z[:, 1] < .05).mean(), "share", f"two-sided; positive side only {((z[:, 1] < .05) & (z[:, 0] > 0)).mean():.3f}; SD of Spearman {z[:, 0].std():.3f} (setup-shuffle {1 / np.sqrt(K - 1):.3f})")
    put("P5", f"false-alarm rate at nominal 5%, no persistence, {lab}", (z[:, 3] < .05).mean(), "share", f"positive side only {((z[:, 3] < .05) & (z[:, 2] > 0)).mean():.3f}; SD of D {z[:, 2].std():.3f}")
z = null[True]; a = (z[:, 1] < .10) & (z[:, 0] > 0); b = (z[:, 3] < .10) & (z[:, 2] > 0)
put("P4/P5", "no persistence: chance that P4 alone gives PROMISING (positive, raw p < 0.10)", a.mean(), "share")
put("P4/P5", "no persistence: chance that P5 alone gives PROMISING (positive, raw p < 0.10)", b.mean(), "share")
put("P4/P5", "no persistence: chance that P4 or P5 gives PROMISING", (a | b).mean(), "share", "the P3 yardstick route adds up to 5 points more")
put("P4/P5", "no persistence: Spearman(early rest, early net) in the sign-randomised worlds, mean", z[:, 5].mean(), "rho", "how alike the two early rankings are: the ceiling on what P5 can see")
c4 = np.quantile(np.abs(null[True][:, 0]), [.95, .99]); c5 = np.quantile(np.abs(null[True][:, 2]), [.95, .99])
put("P4", "day-sign null: critical |Spearman| at 5% / 1%", c4[0], "rho", f"1%: {c4[1]:.3f}")
put("P5", "day-sign null: critical |D| at 5% / 1%", c5[0], "D", f"1%: {c5[1]:.3f}")
grid = []
for tau in (0.02, 0.04, 0.06, 0.08, 0.10, 0.125, 0.15, 0.20, 0.30, 0.50):
    z = run(tau); pos4, pos5 = z[:, 0] > 0, z[:, 2] > 0
    g = dict(tau=tau, rho=z[:, 0].mean(), D=z[:, 2].mean(), rho_net=z[:, 4].mean(), p4_05=((z[:, 1] < .05) & pos4).mean(), p4_01=((z[:, 1] < .01) & pos4).mean(), p4_10=((z[:, 1] < .10) & pos4).mean(),
             p4c_05=(z[:, 0] > c4[0]).mean(), p4c_01=(z[:, 0] > c4[1]).mean(), p5_05=((z[:, 3] < .05) & pos5).mean(), p5_01=((z[:, 3] < .01) & pos5).mean(), p5_10=((z[:, 3] < .10) & pos5).mean(),
             p5c_05=(z[:, 2] > c5[0]).mean(), p5c_01=(z[:, 2] > c5[1]).mean(), rho_rest_net_early=z[:, 5].mean(), both=((z[:, 1] < .0125) & pos4 & (z[:, 3] < .0125) & pos5).mean()); grid.append(g)
    for k, v in g.items():
        if k != "tau": put("P4/P5", f"planted spread of true rest edge {tau:.3f} R/lot: {k}", v, "rho" if k in ("rho", "D", "rho_net", "rho_rest_net_early") else "power")
G = pd.DataFrame(grid)
def need(c, lvl=.8):
    v = G[c].to_numpy(); i = np.argmax(v >= lvl)
    if v[i] < lvl: return np.nan, np.nan, np.nan
    w = 0 if i == 0 else (lvl - v[i - 1]) / (v[i] - v[i - 1]); j = max(i - 1, 0); it = lambda k: G[k][j] + w * (G[k][i] - G[k][j]); return it("tau"), it("rho"), it("D")
for c, lab in [("p4_05", "P4 raw p < 0.05 (setup shuffle)"), ("p4_01", "P4 p < 0.01 (Holm worst case)"), ("p4_10", "P4 raw p < 0.10 (PROMISING)"), ("p4c_05", "P4 day-sign null 5%"), ("p4c_01", "P4 day-sign null 1%"),
               ("p5_05", "P5 raw p < 0.05 (bootstrap)"), ("p5_01", "P5 p < 0.01 (Holm worst case)"), ("p5_10", "P5 raw p < 0.10 (PROMISING)"), ("p5c_05", "P5 day-sign null 5%"), ("p5c_01", "P5 day-sign null 1%"), ("both", "P4 and P5 both p < 0.0125 (PASS route 2, best case)")]:
    t, r, d = need(c); put("P4/P5", f"80% power, {lab}: planted spread needed", t, "R per lot", f"expected observed Spearman(early rest, late rest) {r:.2f}, expected D {d:+.2f}" if np.isfinite(t) else "not reached on the grid up to 0.50 R/lot")

# ---------- 2. market leaking into rest through beta error ----------
sym = set(f.symbol); B = []
for d in days:
    h = pd.read_parquet(S / f"bars/1day-{d}.parquet"); h["d"] = h.ts.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d"); h = h[h.d < d].sort_values(["symbol", "ts"]); h = h[h.d >= sorted(h.d.unique())[-40:][0]]
    h["ret"] = h.close / h.groupby("symbol").close.shift() - 1; h["m"] = h.d.map(h[h.symbol == "SPY"].set_index("d").ret); h = h[h.symbol.isin(sym)].dropna(subset=["ret", "m"])
    h = h.assign(rm=h.ret * h.m, mm=h.m ** 2, rr=h.ret ** 2); g = h.groupby("symbol"); s = g[["ret", "m", "rm", "mm", "rr"]].mean(); n = g.size(); vm = s.mm - s.m ** 2; b = (s.rm - s.ret * s.m) / vm
    B.append(pd.DataFrame(dict(date=d, symbol=s.index, beta2=b.to_numpy(), se_beta=np.sqrt(np.maximum(s.rr - s.ret ** 2 - b ** 2 * vm, 0) * n / (n - 2) / (n * vm)).to_numpy())))
f = f.merge(pd.concat(B), on=["date", "symbol"], how="left"); assert f.se_beta.notna().all() and np.allclose(f.beta, f.beta2, atol=1e-9)
put("leak", "standard error of the 40-day beta, per lot: median", f.se_beta.median(), "beta", f"quartiles {f.se_beta.quantile(.25):.2f} / {f.se_beta.quantile(.75):.2f}; 90th pct {f.se_beta.quantile(.9):.2f}")
put("leak", "|SPY return in the lot's window|: median", f.ret_spy.abs().median() * 1e4, "bp", f"90th pct {f.ret_spy.abs().quantile(.9) * 1e4:.0f} bp (size only, no sign)")
f["k"] = f.w * f.se_beta * f.ret_spy                       # leak per unit of standardised beta error
f["sd_code"] = pd.factorize(f.symbol + f.date)[0]; f["s_code"] = pd.factorize(f.symbol)[0]; qf = f[f.setup.isin(Q)]
def leak(x, key, sims=2000):
    """SD over draws of the per-lot mean of w x (beta error) x SPY return; one error per `key` (symbol-day, or symbol for the whole window)"""
    c = pd.factorize(x[key])[0]; A = np.zeros(c.max() + 1); np.add.at(A, c, x.k.to_numpy()); return np.sqrt((A ** 2).sum()) / len(x)      # exact SD, no draws needed
for lab, key in [("fresh error each symbol-day", "sd_code"), ("same error for a symbol all window (worst case)", "s_code")]:
    put("leak", f"pool: SD of market leaked into the mean rest, {lab}", leak(qf, key), "R per lot", "compare with P1's SE")
    v = qf.groupby("setup").apply(lambda x: leak(x, key), include_groups=False).reindex(P3.setup).to_numpy()
    put("leak", f"per setup: SD of leak in avg rest, {lab}: median", np.median(v), "R per lot", f"quartiles {np.quantile(v, .25):.4f} / {np.quantile(v, .75):.4f}; max {v.max():.3f}; as a share of the setup's SE: median {np.median(v / P3.se):.0%}, max {(v / P3.se).max():.0%}")
    for hh, m in [("early", ~qf.late_half), ("late", qf.late_half)]:
        y = qf[m & qf.setup.isin(P45)]; v = y.groupby("setup").apply(lambda x: leak(x, key), include_groups=False); put("leak", f"P4/P5 setups, {hh} half: SD of leak in avg rest, {lab}: median", v.median(), "R per lot", f"max {v.max():.3f}; against half noise {np.median(half_se):.3f}")
# day-total dispersion: how much of the day-to-day swing of 'rest' could be beta noise (matters for S1, the variance share)
eps = rng.normal(size=(500, f.sd_code.max() + 1)); dcode = qf.date.map(di).to_numpy(); L = np.zeros((500, N))
for j in range(500): np.add.at(L[j], dcode, qf.k.to_numpy() * eps[j, qf.sd_code.to_numpy()])
dt = qf.groupby("date")[["rest", "market", "r"]].sum().reindex(days).fillna(0); sdl = L.std(0).mean()
put("leak", "pool day totals: SD of leaked market (across draws, avg day)", np.sqrt((L ** 2).mean()), "R per day")
for c in ("market", "rest", "r"): put("leak", f"pool day totals: SD across days of {c if c != 'r' else 'net'}", dt[c].std(), "R per day", f"leak variance = {(L ** 2).mean() / dt[c].var():.1%} of it")
put("leak", "lots with |beta| > 3 (leveraged / inverse ETFs), qualifying pool", int((qf.beta.abs() > 3).sum()), "lots", f"their share of the leak variance {(qf.k[qf.beta.abs() > 3] ** 2).sum() / (qf.k ** 2).sum():.0%}; median se_beta there {qf.se_beta[qf.beta.abs() > 3].median():.2f}")
put("leak", "relative error se_beta / |beta|: median lot", (qf.se_beta / qf.beta.abs()).median(), "ratio", f"lots where se_beta > |beta|: {int((qf.se_beta > qf.beta.abs()).sum()):,}")

pd.DataFrame(OUT).to_csv(RES / "p0_power.csv", index=False)
txt = (RES / "p0_power.csv").read_text(); (RES / "p0_power.csv").write_text("# Educational only — not financial advice\n" + txt)
print("cells", len(OUT))
