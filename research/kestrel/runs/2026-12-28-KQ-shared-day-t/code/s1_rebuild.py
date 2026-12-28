"""KQ-02 SKEPTIC 1 - independent rebuild of the headline numbers from data/lots.csv.gz (dup == 0).
Imports nothing from the analysts' code. numpy + pandas only (no scipy: t quantiles are typed in).
Source: Live / "Live, resampled sessions"; R after LR8 costs.
Rule-change note: ARENA rulebook from session 12-02 (W-ALL pools two regimes); LR8 re-costed on one basis.
Usage: python code/s1_rebuild.py <run folder>
Educational only - not financial advice."""
import sys
import numpy as np
import pandas as pd

RUN = sys.argv[1]
B = 9999
SEED_BOOT, SEED_L3, SEED_PL1, SEED_PL2, SEED_SEL = 70122801, 70122803, 70122821, 70122822, 70122831
K, BIN = 2000, 999
WIN = {"ALL": ("2026-10-06", "2026-12-24"), "PRE": ("2026-10-06", "2026-12-01")}
TCRIT = {57: 2.00324, 40: 2.02269}          # t(D-1) two-sided 5% lines (t(56), t(39))
NOTE = "ARENA rulebook from 12-02 (W-ALL = two regimes pooled); LR8 re-costed on one basis"

raw = pd.read_csv(f"{RUN}/data/lots.csv.gz", low_memory=False)
L0 = raw[raw.dup == 0].copy()
out = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    out.append(s)


# ---------------------------------------------------------------- panel checks
say("== PANEL CHECKS ==")
say("raw rows", len(raw), "dup==0", len(L0), "arena", int((L0.graveyard == 0).sum()), "graveyard", int((L0.graveyard == 1).sum()))
say("graveyard flag vs acct:", pd.crosstab(L0.acct, L0.graveyard).to_dict())
say("sessions arena", L0[L0.graveyard == 0].date.nunique(), "first/last", L0.date.min(), L0.date.max())
say("lots dated 2024-11-01..2025-02-28:", int(((L0.date >= "2024-11-01") & (L0.date <= "2025-02-28")).sum()))
say("NaN r:", int(L0.r.isna().sum()), " date_mismatch:", int(L0.date_mismatch.sum()), " overnight lots:", int(L0.overnight.sum()))
# eligibility recount, all classes, vs prereg_units.csv
PU = pd.read_csv(f"{RUN}/data/prereg_units.csv")
rows = []
for pop, g in (("arena", 0), ("graveyard", 1)):
    for w, (a, b) in {**WIN, "POST": ("2026-12-02", "2026-12-24")}.items():
        Y = L0[(L0.graveyard == g) & (L0.date >= a) & (L0.date <= b)]
        for cls, keys in (("BOOK", None), ("SIDE", ["side"]), ("ORIGIN_SIDE", ["origin", "side"]), ("FG", ["family_group"]),
                          ("FG_SIDE", ["family_group", "side"]), ("SETUP", ["setup"])):
            if keys is None:
                rows.append((pop, w, cls, "book", len(Y), Y.date.nunique()))
                continue
            for key, x in Y.groupby(keys):
                key = "|".join(key) if isinstance(key, tuple) and len(key) > 1 else (key[0] if isinstance(key, tuple) else key)
                rows.append((pop, w, cls, str(key), len(x), x.date.nunique()))
MU = pd.DataFrame(rows, columns=["population", "window", "unit_class", "unit", "n", "d"])
MU["elig"] = ((MU.n >= 30) & (MU.d >= 15)).astype(int)
J = MU.merge(PU, on=["population", "window", "unit_class", "unit"], how="outer")
say("unit rows mine/prereg", len(MU), len(PU), " unmatched", int(J.n.isna().sum() + J.n_lots.isna().sum()),
    " count diffs", int(((J.n != J.n_lots) | (J.d != J.active_sessions) | (J.elig != J.eligible)).sum()), " eligible", int(MU.elig.sum()))


# ---------------------------------------------------------------- session-level sufficient statistics
def sess(Y, dates):
    """per window session: n lots, T sum r, Q sum r^2, c cells, s sum of cell means, q sum of cell means^2."""
    idx = pd.Index(dates)
    g = Y.groupby("date").r
    n = g.size().reindex(idx, fill_value=0).to_numpy(float)
    T = g.sum().reindex(idx, fill_value=0).to_numpy(float)
    Q = (Y.r ** 2).groupby(Y.date).sum().reindex(idx, fill_value=0).to_numpy(float)
    cm = Y.groupby(["date", "setup"]).r.mean().reset_index()
    c = cm.groupby("date").r.size().reindex(idx, fill_value=0).to_numpy(float)
    s = cm.groupby("date").r.sum().reindex(idx, fill_value=0).to_numpy(float)
    q = (cm.r ** 2).groupby(cm.date).sum().reindex(idx, fill_value=0).to_numpy(float)
    return dict(n=n, T=T, Q=Q, c=c, s=s, q=q, cells=cm.r.to_numpy())


def naive(st, Y, ddof=1):
    act = st["n"] > 0
    N, D, C = st["n"].sum(), act.sum(), st["c"].sum()
    m = st["T"][act] / st["n"][act]
    th = dict(lot=st["T"].sum() / N, cell=st["s"].sum() / C, day=m.mean())
    se = dict(lot=Y.r.std(ddof=ddof) / np.sqrt(N), cell=st["cells"].std(ddof=ddof) / np.sqrt(C), day=m.std(ddof=ddof) / np.sqrt(D))
    cr1 = np.sqrt(D / (D - 1) * ((st["T"] - th["lot"] * st["n"]) ** 2).sum()) / N
    cellcl = np.sqrt(D / (D - 1) * ((st["s"] - th["cell"] * st["c"]) ** 2).sum()) / C
    geff = N ** 2 / (st["n"] ** 2).sum()
    return int(N), int(D), int(C), th, se, cr1, cellcl, geff


def draws_iid(rng, Dw, nb):
    return rng.multinomial(Dw, np.full(Dw, 1.0 / Dw), size=nb).astype(float)


def draws_stationary(rng, Dw, nb, Lm):
    """Politis-Romano stationary bootstrap, circular, geometric blocks of mean Lm -> count matrix."""
    new = rng.random((nb, Dw)) < 1.0 / Lm
    new[:, 0] = True
    start = rng.integers(0, Dw, size=(nb, Dw))
    idx = np.empty((nb, Dw), dtype=np.int64)
    idx[:, 0] = start[:, 0]
    for j in range(1, Dw):
        idx[:, j] = np.where(new[:, j], start[:, j], (idx[:, j - 1] + 1) % Dw)
    W = np.zeros((nb, Dw))
    np.add.at(W, (np.repeat(np.arange(nb), Dw), idx.ravel()), 1.0)
    return W


def boot_se(st, W):
    act = (st["n"] > 0).astype(float)
    m = np.where(act > 0, st["T"] / np.where(st["n"] > 0, st["n"], 1), 0.0)
    valid = ((W > 0) @ act) >= 8
    Wv = W[valid]
    tl = (Wv @ st["T"]) / (Wv @ st["n"])
    tc = (Wv @ st["s"]) / (Wv @ st["c"])
    td = (Wv @ m) / (Wv @ act)
    return dict(lot=tl.std(ddof=1), cell=tc.std(ddof=1), day=td.std(ddof=1)), 1 - valid.mean()


# ---------------------------------------------------------------- headline table: book + sides, W-ALL / W-PRE
say("\n== HEADLINES (arena; Live, resampled sessions; R after LR8 costs; L=1 unless stated; B=9,999; seed %d) ==" % SEED_BOOT)
say("Rule-change note:", NOTE)
A0 = L0[L0.graveyard == 0]
H = []
WCACHE = {}
for w, (a, b) in WIN.items():
    Yw = A0[(A0.date >= a) & (A0.date <= b)]
    dates = sorted(Yw.date.unique())
    Dw = len(dates)
    W1 = draws_iid(np.random.default_rng(SEED_BOOT + (0 if w == "ALL" else 1)), Dw, B)
    W3 = draws_stationary(np.random.default_rng(SEED_L3 + (0 if w == "ALL" else 1)), Dw, B, 3.0)
    WCACHE[w] = (dates, W1, W3)
    for unit, Y in (("book", Yw), ("long", Yw[Yw.side == "long"]), ("short", Yw[Yw.side == "short"])):
        st = sess(Y, dates)
        N, D, C, th, se, cr1, cellcl, geff = naive(st, Y)
        sb, inv = boot_se(st, W1)
        sb3, inv3 = boot_se(st, W3)
        r = dict(window=w, unit=unit, sessions=D, lots=N, cells=C, theta_lot=th["lot"], theta_cell=th["cell"], theta_day=th["day"],
                 t_a=th["lot"] / se["lot"], t_b=th["cell"] / se["cell"], t_c=th["day"] / se["day"],
                 se_lot=se["lot"], se_cell=se["cell"], se_dayw=se["day"], se_cr1=cr1, se_cellcl=cellcl, g_eff=geff,
                 se_boot_lot=sb["lot"], se_boot_cell=sb["cell"], se_boot_day=sb["day"],
                 IR_a=sb["lot"] / se["lot"], IR_b=sb["cell"] / se["cell"], IR_c=sb["day"] / se["day"],
                 t_d_lot=th["lot"] / sb["lot"], t_d_cell=th["cell"] / sb["cell"], t_d_day=th["day"] / sb["day"],
                 IR_a_L3=sb3["lot"] / se["lot"], IR_b_L3=sb3["cell"] / se["cell"], IR_c_L3=sb3["day"] / se["day"],
                 IRa_analytic=cr1 / se["lot"], IRb_analytic=cellcl / se["cell"], invalid_L1=inv, invalid_L3=inv3,
                 source="Live, resampled sessions; R after LR8 costs", rule_note=NOTE)
        H.append(r)
        say(f"{w:4s} {unit:5s} D={D} N={N} C={C} theta lot/cell/day {th['lot']:.5f} {th['cell']:.5f} {th['day']:.5f} | "
            f"t a/b/c {r['t_a']:.2f} {r['t_b']:.2f} {r['t_c']:.2f} | SEboot {sb['lot']:.5f} {sb['cell']:.5f} {sb['day']:.5f} | "
            f"IR a/b/c {r['IR_a']:.3f} {r['IR_b']:.3f} {r['IR_c']:.3f} | L3 IR a/b/c {r['IR_a_L3']:.3f} {r['IR_b_L3']:.3f} {r['IR_c_L3']:.3f} | "
            f"CR1/SElot {r['IRa_analytic']:.3f} cellcl/SEcell {r['IRb_analytic']:.3f} Geff {geff:.1f}")
HD = pd.DataFrame(H)
HD.round(6).to_csv(f"{RUN}/results/s1_headlines.csv", index=False)

# seed repeat of the book IRs (4 more seeds of my own) to know my own Monte-Carlo noise
for w in WIN:
    dates, _, _ = WCACHE[w]
    Yw = A0[(A0.date >= WIN[w][0]) & (A0.date <= WIN[w][1])]
    st = sess(Yw, dates)
    _, _, _, th, se, *_ = naive(st, Yw)
    rr = []
    for sd in range(5):
        sb, _ = boot_se(st, draws_iid(np.random.default_rng(SEED_BOOT + 100 + sd), len(dates), B))
        sb3, _ = boot_se(st, draws_stationary(np.random.default_rng(SEED_L3 + 100 + sd), len(dates), B, 3.0))
        rr.append([sb["lot"] / se["lot"], sb["cell"] / se["cell"], sb["day"] / se["day"], sb3["day"] / se["day"]])
    rr = np.array(rr)
    say(f"5 extra seeds, book {w}: IR_a {rr[:,0].min():.3f}-{rr[:,0].max():.3f}  IR_b {rr[:,1].min():.3f}-{rr[:,1].max():.3f}  "
        f"IR_c {rr[:,2].min():.3f}-{rr[:,2].max():.3f}  IR_c L3 {rr[:,3].min():.3f}-{rr[:,3].max():.3f}")

# ---------------------------------------------------------------- H5: IR_c for FG x SIDE and SETUP units, W-ALL and W-PRE
say("\n== H5: IR_c per eligible FG x SIDE / SETUP unit (L=1, same joint draw as above) ==")
U5 = []
for w in WIN:
    dates, W1, W3 = WCACHE[w]
    Yw = A0[(A0.date >= WIN[w][0]) & (A0.date <= WIN[w][1])]
    for cls, keys in (("FG_SIDE", ["family_group", "side"]), ("SETUP", ["setup"])):
        for key, Y in Yw.groupby(keys):
            if len(Y) < 30 or Y.date.nunique() < 15:
                continue
            st = sess(Y, dates)
            N, D, C, th, se, cr1, cellcl, geff = naive(st, Y)
            sb, inv = boot_se(st, W1)
            U5.append(dict(window=w, cls=cls, unit="|".join(key), n=N, d=D, t_c=th["day"] / se["day"], IR_a=sb["lot"] / se["lot"],
                           IR_c=sb["day"] / se["day"], invalid=inv))
U5 = pd.DataFrame(U5)
for (w, cls), x in U5.groupby(["window", "cls"]):
    say(f"{w} {cls}: units {len(x)} median IR_c {x.IR_c.median():.4f} range {x.IR_c.min():.3f}-{x.IR_c.max():.3f} "
        f"share in 0.80-1.25 {((x.IR_c >= .8) & (x.IR_c <= 1.25)).mean():.3f} | median IR_a {x.IR_a.median():.3f} "
        f"share IR_a>=1.15 {(x.IR_a >= 1.15).mean():.3f} | max invalid {x.invalid.max():.3f}")

# ---------------------------------------------------------------- setup day t, counts, max
say("\n== SETUP DAY t (eligible setups; Live; R after LR8 costs) ==")
SEL = {}
srows = []
for w in WIN:
    x = U5[(U5.window == w) & (U5.cls == "SETUP")]
    t = x.t_c.to_numpy()
    SEL[w] = x.unit.tolist()
    r = dict(window=w, setups=len(t), max_t=t.max(), min_t=t.min(), n_gt2=int((t > 2).sum()), n_gt15=int((t > 1.5).sum()),
             n_lt_m2=int((t < -2).sum()), n_lt_m15=int((t < -1.5).sum()), source="Live; R after LR8 costs", rule_note=NOTE)
    srows.append(r)
    say(r)
# zero-filled variant (a wrong definition) for contrast
Yw = A0
dates = WCACHE["ALL"][0]
tz = []
for su in SEL["ALL"]:
    Y = Yw[Yw.setup == su]
    md = Y.groupby("date").r.mean()
    first, last = md.index.min(), md.index.max()
    span = [d for d in dates if first <= d <= last]
    z = md.reindex(span, fill_value=0.0).to_numpy()
    tz.append(z.mean() / (z.std(ddof=1) / np.sqrt(len(z))))
tz = np.array(tz)
say(f"(wrong-definition contrast) zero-filled inactive sessions inside each setup's span: count t>2 {(tz > 2).sum()}, t<-2 {(tz < -2).sum()}, max {tz.max():.2f}")
pd.DataFrame(srows).round(5).to_csv(f"{RUN}/results/s1_setup_t_counts.csv", index=False)
# per-setup day t vs unit_lines.csv (A) and b_units.csv (B)
UL = pd.read_csv(f"{RUN}/results/unit_lines.csv")
BU = pd.read_csv(f"{RUN}/results/b_units.csv")
for w in WIN:
    mine = U5[(U5.window == w) & (U5.cls == "SETUP")][["unit", "t_c"]]
    a = UL[(UL.population == "arena") & (UL.window == w) & (UL.unit_class == "SETUP")][["unit", "day_t"]]
    bb = BU[(BU.population == "arena") & (BU.window == w) & (BU.unit_class == "SETUP")][["unit", "t_c"]].rename(columns={"t_c": "t_b_file"})
    j = mine.merge(a, on="unit", how="left").merge(bb, on="unit", how="left")
    say(f"{w}: per-setup day t, max |mine - A unit_lines| {np.nanmax(np.abs(j.t_c - j.day_t)):.5f} (missing {int(j.day_t.isna().sum())}); "
        f"max |mine - B| {np.nanmax(np.abs(j.t_c - j.t_b_file)):.5f} (missing {int(j.t_b_file.isna().sum())})")

# ---------------------------------------------------------------- H6: N1 joint vs N2 independent null, arena W-ALL (and W-PRE)
say("\n== H6 selection: N1 joint vs N2 independent day bootstrap, null-centred, B=9,999, seed %d ==" % SEED_SEL)
selrows = []
for w in WIN:
    dates, _, _ = WCACHE[w]
    Dw = len(dates)
    Yw = A0[(A0.date >= WIN[w][0]) & (A0.date <= WIN[w][1]) & (A0.setup.isin(SEL[w]))]
    P = Yw.groupby(["date", "setup"]).r.mean().unstack().reindex(dates)
    Am = P.notna().to_numpy(float)
    Mc = np.nan_to_num((P - P.mean()).to_numpy())
    for sd in range(3):
        rng = np.random.default_rng(SEED_SEL + sd + (0 if w == "ALL" else 50))

        def tmat(Wlist):
            ts = np.full((B, Am.shape[1]), np.nan)
            for j in range(Am.shape[1]):
                Wj = Wlist if not isinstance(Wlist, list) else Wlist[j]
                k = Wj @ Am[:, j]
                s1 = Wj @ Mc[:, j]
                s2 = Wj @ (Mc[:, j] ** 2)
                ok = ((Wj > 0) @ Am[:, j]) >= 8
                with np.errstate(all="ignore"):
                    var = (s2 - s1 ** 2 / k) / (k - 1)
                    t = (s1 / k) / np.sqrt(var / k)
                ts[ok, j] = t[ok]
            return ts
        t1 = tmat(draws_iid(rng, Dw, B))
        t2 = tmat([draws_iid(rng, Dw, B) for _ in range(Am.shape[1])])
        c1, c2 = np.nansum(t1 > 2, 1), np.nansum(t2 > 2, 1)
        m1, m2 = np.nanmax(t1, 1), np.nanmax(t2, 1)
        r = dict(window=w, seed=SEED_SEL + sd, setups=Am.shape[1], sd_n1=c1.std(ddof=1), sd_n2=c2.std(ddof=1), sd_ratio=c1.std(ddof=1) / c2.std(ddof=1),
                 mean_n1=c1.mean(), mean_n2=c2.mean(), p5_n1=np.percentile(c1, 5), p95_n1=np.percentile(c1, 95),
                 max_t_p95_n1=np.percentile(m1, 95), max_t_p95_n2=np.percentile(m2, 95), dropped_share_n1=np.isnan(t1).mean(),
                 source="Live, resampled sessions; R after LR8 costs", rule_note=NOTE)
        selrows.append(r)
        say({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k not in ("source", "rule_note")})
pd.DataFrame(selrows).round(5).to_csv(f"{RUN}/results/s1_selection.csv", index=False)

# ---------------------------------------------------------------- placebo size, arena book (PL1 sign flip, PL2 resampled sessions)
say("\n== PLACEBO SIZE, arena BOOK (K=%d worlds, inner B=%d, nominal 5%%; seeds %d / %d) ==" % (K, BIN, SEED_PL1, SEED_PL2))


def stats(n, T, Q, c, s, q):
    """all arrays [..., D]; returns theta and session-clustered SE for lot / cell / day + naive SEs."""
    D = n.shape[-1]
    N, C = n.sum(-1), c.sum(-1)
    tl = T.sum(-1) / N
    tc = s.sum(-1) / C
    m = T / n
    td = m.mean(-1)
    f = D / (D - 1)
    sl = np.sqrt(f * ((T - tl[..., None] * n) ** 2).sum(-1)) / N
    sc = np.sqrt(f * ((s - tc[..., None] * c) ** 2).sum(-1)) / C
    sdd = m.std(-1, ddof=1) / np.sqrt(D)
    nl = np.sqrt((Q.sum(-1) - N * tl ** 2) / (N - 1) / N)
    nc = np.sqrt((q.sum(-1) - C * tc ** 2) / (C - 1) / C)
    return (tl, tc, td), (sl, sc, sdd), (nl, nc)


prow = []
for w in WIN:
    dates, _, _ = WCACHE[w]
    Dw = len(dates)
    Yw = A0[(A0.date >= WIN[w][0]) & (A0.date <= WIN[w][1])]
    st = sess(Yw, dates)
    base = [st[k] for k in ("n", "T", "Q", "c", "s", "q")]
    th0, se0, _ = stats(*base)
    for pl in ("PL1", "PL2"):
        rw = np.random.default_rng(SEED_PL1 if pl == "PL1" else SEED_PL2)
        ri = np.random.default_rng((SEED_PL1 if pl == "PL1" else SEED_PL2) + 7)
        res = {k: [] for k in ("p_lot", "p_cell", "p_day", "t_lot", "t_cell", "t_day", "ta", "tb", "th_lot", "th_cell", "th_day", "na", "nb", "sdw")}
        for k0 in range(0, K, 100):
            kb = min(100, K - k0)
            if pl == "PL1":
                sg = rw.choice([-1.0, 1.0], size=(kb, Dw))
                wd = [np.broadcast_to(base[0], (kb, Dw)), sg * base[1], np.broadcast_to(base[2], (kb, Dw)),
                      np.broadcast_to(base[3], (kb, Dw)), sg * base[4], np.broadcast_to(base[5], (kb, Dw))]
                truth = (0.0, 0.0, 0.0)
            else:
                wi = rw.integers(0, Dw, size=(kb, Dw))
                wd = [x[wi] for x in base]
                truth = th0
            thw, sew, nvw = stats(*wd)
            ii = ri.integers(0, Dw, size=(kb, BIN, Dw))
            inner = [np.take_along_axis(np.ascontiguousarray(x)[:, None, :], ii, axis=2) for x in wd]
            thi, sei, _ = stats(*inner)
            for e, nm in enumerate(("lot", "cell", "day")):
                that = (thw[e] - truth[e]) / sew[e]
                tstar = (thi[e] - thw[e][:, None]) / sei[e]
                p = (1 + (np.abs(tstar) >= np.abs(that)[:, None]).sum(1)) / (BIN + 1)
                res["p_" + nm].append(p)
                res["t_" + nm].append(that)
                res["th_" + nm].append(thw[e])
            res["ta"].append((thw[0] - truth[0]) / nvw[0])
            res["tb"].append((thw[1] - truth[1]) / nvw[1])
            res["na"].append(nvw[0])
            res["nb"].append(nvw[1])
            res["sdw"].append(sew[2])
        R = {k: np.concatenate(v) for k, v in res.items()}
        tc_ = TCRIT[Dw]
        r = dict(window=w, placebo=pl, K=K, inner_B=BIN,
                 d_lot=(R["p_lot"] < .05).mean(), d_cell=(R["p_cell"] < .05).mean(), d_day=(R["p_day"] < .05).mean(),
                 d_lot_high=((R["p_lot"] < .05) & (R["t_lot"] > 0)).mean(), d_lot_low=((R["p_lot"] < .05) & (R["t_lot"] < 0)).mean(),
                 c_vs_tD1=(np.abs(R["t_day"]) > tc_).mean(), c_vs_2=(np.abs(R["t_day"]) > 2.0).mean(),
                 f1_cr1_vs_tD1=(np.abs(R["t_lot"]) > tc_).mean(), a_vs_196=(np.abs(R["ta"]) > 1.96).mean(), b_vs_196=(np.abs(R["tb"]) > 1.96).mean(),
                 ir_a_placebo=R["th_lot"].std(ddof=1) / R["na"].mean(), ir_b_placebo=R["th_cell"].std(ddof=1) / R["nb"].mean(),
                 ir_c_placebo=R["th_day"].std(ddof=1) / R["sdw"].mean(),
                 source="Live, resampled sessions; R after LR8 costs", rule_note=NOTE)
        prow.append(r)
        say({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k not in ("source", "rule_note")})
pd.DataFrame(prow).round(5).to_csv(f"{RUN}/results/s1_placebo.csv", index=False)

# ---------------------------------------------------------------- break attempts (analytic, book W-ALL / W-PRE)
say("\n== BREAK ATTEMPTS (post hoc, not pre-registered; analytic CR1 / cell-cluster ratios, arena book) ==")
brow = []


def line(tag, Y, w, ddof=1, cellkeys=None):
    dates = sorted(Y.date.unique())
    st = sess(Y, dates)
    if cellkeys:
        cm = Y.groupby(["date"] + cellkeys).r.mean().reset_index()
        idx = pd.Index(dates)
        st["c"] = cm.groupby("date").r.size().reindex(idx, fill_value=0).to_numpy(float)
        st["s"] = cm.groupby("date").r.sum().reindex(idx, fill_value=0).to_numpy(float)
        st["cells"] = cm.r.to_numpy()
    N, D, C, th, se, cr1, cellcl, geff = naive(st, Y, ddof=ddof)
    r = dict(variant=tag, window=w, sessions=D, lots=N, cells=C, theta_lot=th["lot"], theta_cell=th["cell"], theta_day=th["day"],
             t_a=th["lot"] / se["lot"], t_b=th["cell"] / se["cell"], t_c=th["day"] / se["day"],
             IRa_cr1_over_lot=cr1 / se["lot"], IRb_cellcl_over_cell=cellcl / se["cell"], g_eff=geff)
    brow.append(r)
    say({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})


for w, (a, b) in WIN.items():
    inw = lambda X: X[(X.date >= a) & (X.date <= b)]
    Y = inw(A0)
    line("registered (dup==0, arena, skip, ddof=1)", Y, w)
    line("dup rows kept", inw(raw[raw.graveyard == 0]), w)
    line("Graveyard leaked in", inw(L0), w)
    line("sd ddof=0", Y, w, ddof=0)
    line("cells = setup x session x account", Y, w, cellkeys=["setup", "acct"])
    big = Y.groupby("date").r.sum().abs().idxmax()
    line(f"without largest-|T| session {big}", Y[Y.date != big], w)
    line("cross-setup twins counted once (symbol+minute+side)", Y.assign(mn=Y.entry_time.str[:5]).drop_duplicates(["date", "symbol", "mn", "side"]), w)
pd.DataFrame(brow).round(5).to_csv(f"{RUN}/results/s1_break_attempts.csv", index=False)

# session concentration of the lot-weighted estimator
Y = A0
g = Y.groupby("date").r.agg(["size", "sum"])
th = g["sum"].sum() / g["size"].sum()
contrib = (g["sum"] - th * g["size"]) ** 2
top = contrib.sort_values(ascending=False).head(3)
say("book W-ALL: top-3 sessions' share of the CR1 variance of theta_lot:", round(top.sum() / contrib.sum(), 3),
    {d: (int(g.loc[d, "size"]), round(g.loc[d, "sum"], 1)) for d in top.index})
# regime split of the day means (lag-1 autocorrelation raw vs regime-demeaned)
m = (g["sum"] / g["size"]).to_numpy()
era = (g.index >= "2026-12-02")
md = m - np.where(era, m[era].mean(), m[~era].mean())
ac = lambda x: np.corrcoef(x[:-1], x[1:])[0, 1]
say(f"book day means: pre {m[~era].mean():.4f} (n={int((~era).sum())}) post {m[era].mean():.4f} (n={int(era.sum())}); lag-1 autocorr raw {ac(m):.3f}, regime-demeaned {ac(md):.3f}")

open(f"{RUN}/results/s1_log.txt", "w").write("Educational only - not financial advice\n" + "\n".join(out) + "\n")
