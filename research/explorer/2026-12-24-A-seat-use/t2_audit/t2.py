"""T2 (seat audit): recompute the audit, T2a (does FAIL predict?), T2b (did incumbents lose anything after fills?).
Live only (paper, run 1). Educational only - not financial advice.   python3 t2.py <study dir> <data/tree dir>"""
import json, sqlite3, sys
import numpy as np, pandas as pd
from scipy import stats
ST, TREE = sys.argv[1], sys.argv[2]
K = dict(H="primary", G="testing", A="testing2", B="explore1", C="livelab", D="testingd", E="testinge", F="testingf")
INV = {v: k for k, v in K.items()}
RES = {"lot_cap", "opposite_side", "twin", "max_positions_setup", "slots", "buying_power", "halt"}
SEED, NB = 20261224, 2000
out = {}

# ---------- signals: arena file (12-02 on) + journal for 11-30 / 12-01 (needed only for the first windows)
s = pd.read_csv(f"{ST}/data/signals_arena.csv.gz")
s = s[s.account.isin(INV)][["date", "ts", "symbol", "setup", "side", "status", "reason", "bucket", "account"]]
old = []
for k, a in K.items():
    c = sqlite3.connect(f"file:{TREE}/{a}/journal.db?mode=ro", uri=True)
    q = pd.read_sql("SELECT substr(day,1,10) date, ts, symbol, strategy setup, side, status, reason FROM signals WHERE run_id=1 AND day>='2026-11-30' AND day<'2026-12-02'", c)
    c.close(); q["account"] = a; old.append(q)
old = pd.concat(old)
r = old.reason.fillna("").str.lower()
old["bucket"] = np.select([old.status != "skipped", r.str.contains("lot cap"), r.str.contains("opposite side"), r.str.contains("twin"),
                           r.str.contains("max positions"), r.str.contains("buying power"), r.str.contains("slot")],
                          [old.status, "lot_cap", "opposite_side", "twin", "max_positions_setup", "buying_power", "slots"], "x")
s = pd.concat([old, s], ignore_index=True); s["acct"] = s.account.map(INV)
s["res"] = (s.bucket.isin(RES) | (s.reason == "daily loss limit")).astype(int)
s["sub"] = (s.status == "submitted").astype(int)
DAYS = sorted(s.date.unique()); assert len(DAYS) == 19, DAYS
def win(d_end, n=5): i = DAYS.index(d_end); return DAYS[max(0, i - n + 1):i + 1]

def audit(a, days, seat_min):
    x = s[(s.acct == a) & s.date.isin(days)]
    g = x.groupby("setup").res.agg(["sum", "size"]); g["sh"] = g["sum"] / g["size"]
    k, n = int(x.res.sum()), len(x)
    bad = g[g.sh > .05].sort_values("sh", ascending=False)
    big, small = bad[bad["size"] >= 10], bad[bad["size"] < 10]
    b1 = k > .01 * n
    half = "b1" if b1 else "b2" if len(big) else "b3" if len(small) and not seat_min else "PASS"
    return dict(skips=k, signals=n, share=k / n, share_eligible=k / max(1, k + int(x["sub"].sum())), verdict="PASS" if half == "PASS" else "FAIL", half=half,
                b1=b1, n_big=len(big), n_small=len(small), breaching=[f"{i} {int(v['sum'])}/{int(v['size'])}" for i, v in bad.iterrows()],
                one_skip=bool(not b1 and half != "PASS" and (bad if not seat_min else big)["sum"].max() == 1))

# ---------- published verdicts (evening note -> window end, governs). skips/signals where the note prints both
P, F_, U = "PASS", "FAIL", None
def V(h, g, a, b, c, d, e, f): return dict(H=h, G=g, A=a, B=b, C=c, D=d, E=e, F=f)
PUB = {
 "2026-12-04": ("2026-12-04", None, V(F_, F_, F_, P, F_, F_, P, F_), dict(B=(0, 286))),
 "2026-12-06": ("2026-12-04", "2026-12-07", V(F_, F_, F_, P, F_, F_, P, F_), dict(B=(0, 286))),
 "2026-12-07": ("2026-12-07", "2026-12-08", V(F_, F_, F_, P, F_, F_, F_, F_), dict(B=(0, 330))),
 "2026-12-08": ("2026-12-08", "2026-12-09", V(F_, F_, F_, P, F_, F_, F_, F_), dict(H=(64, 1024), A=(9, 745), B=(0, 308), D=(9, 819), E=(4, 741), F=(7, 823))),
 "2026-12-09": ("2026-12-09", "2026-12-10", V(F_, F_, P, P, F_, P, F_, F_), dict(H=(9, 829), A=(0, 735), B=(0, 586), D=(2, 688))),
 "2026-12-10": ("2026-12-10", "2026-12-11", V(F_, F_, P, P, F_, P, F_, F_), dict(H=(15, 803), A=(0, 912), B=(0, 652), D=(1, 507))),
 "2026-12-11": ("2026-12-11", None, V(F_, F_, P, P, P, F_, F_, F_), dict(H=(19, 708), A=(0, 738), B=(1, 774), C=(0, 454))),
 "2026-12-13": ("2026-12-11", "2026-12-14", V(F_, F_, P, P, P, F_, F_, F_), dict(H=(19, 708), A=(0, 738), B=(1, 774), C=(0, 454))),
 "2026-12-14": ("2026-12-14", "2026-12-15", V(F_, P, P, P, P, F_, F_, P), dict(H=(21, 719), G=(0, 348), A=(0, 850), B=(1, 818), C=(0, 435), F=(0, 742))),
 "2026-12-15": ("2026-12-15", "2026-12-16", V(F_, P, P, P, P, P, F_, P), dict(H=(15, 713), G=(0, 543), A=(1, 1058), B=(1, 862), C=(1, 418), D=(2, 411), F=(0, 734))),
 "2026-12-16": ("2026-12-16", "2026-12-17", V(U, U, P, P, P, P, F_, P), {}),
 "2026-12-17": ("2026-12-17", "2026-12-18", V(F_, P, F_, P, P, P, F_, P), dict(H=(21, 788), G=(0, 567), A=(3, 815), B=(2, 861), C=(2, 554), D=(2, 416), E=(6, 830), F=(0, 571))),
 "2026-12-18": ("2026-12-18", None, V(F_, P, F_, P, P, P, F_, F_), dict(H=(17, 1386), G=(0, 567), A=(3, 855), B=(2, 876), C=(5, 694), D=(1, 411), E=(3, 805), F=(3, 616))),
 "2026-12-20": ("2026-12-18", "2026-12-21", V(F_, P, F_, P, P, P, F_, F_), dict(H=(17, 1386), G=(0, 567), B=(2, 876), C=(5, 694), D=(1, 411))),
 "2026-12-21": ("2026-12-21", "2026-12-22", V(F_, F_, F_, P, P, F_, F_, F_), dict(H=(14, 1387), G=(1, 623), B=(2, 791), C=(5, 652), D=(3, 486))),
 "2026-12-22": ("2026-12-22", "2026-12-23", V(F_, F_, P, P, P, F_, F_, F_), dict(H=(16, 1404), G=(2, 516), A=(2, 400), B=(2, 759), C=(4, 698), D=(3, 568), E=(2, 645), F=(5, 591))),
 "2026-12-23": ("2026-12-23", "2026-12-24", V(P, F_, P, P, F_, F_, P, F_), dict(H=(7, 1212), G=(2, 477), A=(1, 292), B=(2, 713), C=(4, 552), D=(3, 524), E=(1, 336), F=(5, 543)))}
rows = []
for note, (end, gov, ver, cnt) in PUB.items():
    for a in K:
        w = win(end); q = audit(a, w, note >= "2026-12-22"); m = audit(a, w, True)
        aw = [d for d in w if d >= "2026-12-02"]; q2 = audit(a, aw, note >= "2026-12-22")
        rows.append(dict(note=note, window=f"{w[0]}..{w[-1]}", governs=gov, acct=a, published=ver[a], **q, seatmin_verdict=m["verdict"],
                         arena_only_sessions=len(aw), arena_only_verdict=q2["verdict"], pub_skips=cnt.get(a, (None,))[0], pub_signals=cnt.get(a, (None, None))[1]))
R = pd.DataFrame(rows)
aud = R[R.published.notna()]
c = aud[aud.pub_signals.notna()]
out["audit_reproduction"] = dict(
    account_evenings=len(R), published=len(aud), verdict_agree=int((aud.published == aud.verdict).sum()),
    verdict_mismatch=aud[aud.published != aud.verdict][["note", "acct", "published", "verdict", "skips", "signals", "breaching"]].to_dict("records"),
    arena_only_agree=int((aud.published == aud.arena_only_verdict).sum()),
    arena_only_changes=aud[aud.verdict != aud.arena_only_verdict][["note", "acct", "verdict", "arena_only_verdict"]].to_dict("records"),
    counts_checked=len(c), counts_exact=int(((c.skips == c.pub_skips) & (c.signals == c.pub_signals)).sum()),
    counts_diff=c[(c.skips != c.pub_skips) | (c.signals != c.pub_signals)][["note", "acct", "skips", "signals", "pub_skips", "pub_signals"]].to_dict("records"))
D = R[R.governs.notna()].copy()           # one row per distinct audit
def bysplit(x):
    f = x[(x.published == "FAIL")]
    return dict(audits=len(x), published_fail=len(f), by_half=f.half.value_counts().to_dict(),
                b2_b3_resting_on_one_skip=int(f.one_skip.sum()), fail_by_acct_half={a: g.half.value_counts().to_dict() for a, g in f.groupby("acct")})
out["fail_split_distinct_audits"] = bysplit(D[D.published.notna()])
f = D[(D.published == "FAIL")]
det = {}
for _, x in f[f.half.isin(["b2", "b3"])].iterrows():
    for b in x.breaching: det.setdefault((x.acct, b.rsplit(" ", 1)[0]), []).append((x.governs, b.rsplit(" ", 1)[1], x.half))
out["setups_behind_b2_b3"] = [dict(acct=a, setup=n, audits=len(v), first=v[0][0], last=v[-1][0], counts=[i[1] for i in v]) for (a, n), v in det.items()]
# the distinct skipped signals that carry the b2/b3 fails
ev = set()
for _, x in f[f.half.isin(["b2", "b3"])].iterrows():
    w = x.window.split(".."); names = {b.rsplit(" ", 1)[0] for b in x.breaching}
    ev |= set(s[(s.acct == x.acct) & s.date.between(*w) & s.setup.isin(names) & (s.res == 1)].index)
out["distinct_skips_behind_b2_b3"] = len(ev)

# ---------- T2a
def outcome(a, d, drop=()):
    i = DAYS.index(d); n = [x for x in DAYS[i:i + 5] if x not in drop]
    q = audit(a, n, False); return len(n), q["share"], q["skips"], q["signals"], q["share_eligible"], audit(a, n, True)["verdict"] == "FAIL"
def t2a_table(drop=()):
    T = D[D.published.notna()].copy()
    o = [outcome(a, d, drop) for a, d in zip(T.acct, T.governs)] if not drop else [outcome(a, d, drop) if d not in drop else (0, np.nan, 0, 0, np.nan, False) for a, d in zip(T.acct, T.governs)]
    T[["n_next", "next_share", "next_skips", "next_signals", "next_eligible", "next_rule_fail"]] = o
    return T[T.n_next >= 3].assign(exceed=lambda x: (x.next_share > .01).astype(int))
def rate(T, lab="published", y="exceed"):
    a, b = T[T[lab] == "FAIL"][y], T[T[lab] == "PASS"][y]
    return dict(n_fail=len(a), k_fail=int(a.sum()), n_pass=len(b), k_pass=int(b.sum()), fail_rate=a.mean() if len(a) else None, pass_rate=b.mean() if len(b) else None,
                diff=(a.mean() - b.mean()) if len(a) and len(b) else None, ratio=(a.mean() / b.mean()) if len(a) and len(b) and b.sum() else None)
def boot(T, by, lab="published", y="exceed"):
    rng = np.random.default_rng(SEED); ks = sorted(T[by].unique()); t = T.assign(f=T[lab] == "FAIL")
    m = {k: (g[g.f][y].sum(), g.f.sum(), g[~g.f][y].sum(), (~g.f).sum()) for k, g in t.groupby(by)}; M = np.array([m[k] for k in ks], float); v = []
    for _ in range(NB):
        z = M[rng.integers(0, len(ks), len(ks))].sum(0)
        if z[1] and z[3]: v.append(z[0] / z[1] - z[2] / z[3])
    return dict(clusters=len(ks), lo=np.percentile(v, 2.5), hi=np.percentile(v, 97.5), usable=len(v))
def full(T, lab="published", y="exceed"):
    e = T[(T[lab] == "FAIL") & (T[y] == 1)]
    d = rate(T, lab, y); d.update(day=boot(T, "governs", lab, y), account=boot(T, "acct", lab, y), exceed_fail_accts=sorted(e.acct.unique()),
             exceed_pass=[f"{a} {g}" for a, g in zip(T[(T[lab] == "PASS") & (T[y] == 1)].acct, T[(T[lab] == "PASS") & (T[y] == 1)].governs)],
             mean_next_share_fail=T[T[lab] == "FAIL"].next_share.mean(), mean_next_share_pass=T[T[lab] == "PASS"].next_share.mean()); return d
NONOV = ["2026-12-07", "2026-12-14", "2026-12-21"]
T, T0 = t2a_table(), t2a_table(("2026-12-24",))
A = {}
for n, x in (("with_1224", T), ("without_1224", T0)):
    A[n] = dict(all=full(x), no_H=full(x[x.acct != "H"]), non_overlapping=rate(x[x.governs.isin(NONOV)]), non_overlapping_no_H=rate(x[x.governs.isin(NONOV) & (x.acct != "H")]),
                by_half={h: rate(pd.concat([x[(x.published == "FAIL") & (x.half == h)], x[x.published == "PASS"]])) for h in ("b1", "b2", "b3")},
                audits=x.governs.nunique(), rows=len(x), exceed_by_acct=x.groupby("acct").exceed.agg(["sum", "size"]).to_dict("index"))
A["sizes"] = dict(rows=len(T), distinct_audits=T.governs.nunique(), non_overlapping_audits=3, accounts=8, distinct_outcome_sessions=14,
                  exceed_spells=T[T.exceed == 1][["acct", "governs", "published", "half", "next_skips", "next_signals", "next_share"]].to_dict("records"))
# exploratory
A["X1_next_window_fails_rule_seatmin"] = full(T, y="next_rule_fail")
A["X2_labels_if_seatmin_always"] = full(T, lab="seatmin_verdict")
A["X3_non_overlap_other_starts"] = {k: rate(T[T.governs.isin([d for d in DAYS[DAYS.index("2026-12-07") + k::5]])]) for k in range(1, 5)}
rep = []
for _, x in T[(T.published == "FAIL") & T.half.isin(["b2", "b3"])].iterrows():
    n = DAYS[DAYS.index(x.governs):][:5]
    for b in x.breaching:
        nm = b.rsplit(" ", 1)[0]; z = s[(s.acct == x.acct) & (s.setup == nm) & s.date.isin(n)]
        rep.append(dict(acct=x.acct, governs=x.governs, setup=nm, then=b.rsplit(" ", 1)[1], half=x.half, next=f"{int(z.res.sum())}/{len(z)}", again=bool(len(z) and z.res.mean() > .05), nosig=len(z) == 0))
q = pd.DataFrame(rep)
A["X4_same_setup_repeats"] = dict(rows=len(q), again=int(q.again.sum()), no_later_signal=int(q.nosig.sum()), distinct_setups=int(q.setup.nunique()), distinct_again=int(q[q.again].setup.nunique()), detail=rep)
out["T2a"] = A

# ---------- T2b
ss = pd.read_csv(f"{ST}/data/setup_sessions.csv.gz"); ss = ss[ss.account.isin(INV) & (ss.date >= "2026-12-01") & (ss.seat_inferred == 0)]; ss["acct"] = ss.account.map(INV)
EN = {k: set(g.setup) for k, g in ss.groupby(["acct", "date"])}
ACT = ss.set_index(["acct", "date", "setup"]).active.to_dict()
r_ = lambda a, b: [d for d in DAYS if a <= d <= b]
EVT = {"2026-12-07": (["B", "E"], list("HGCADF"), r_("2026-12-02", "2026-12-04"), r_("2026-12-07", "2026-12-11")),
       "2026-12-15": (["C", "F"], list("HGBDE"), r_("2026-12-08", "2026-12-14"), r_("2026-12-15", "2026-12-18")),
       "2026-12-21": (["G", "D"], list("HAEF"), r_("2026-12-15", "2026-12-18"), r_("2026-12-21", "2026-12-24"))}
def prev(d): return DAYS[DAYS.index(d) - 1]
out["net_changes_ge3"] = {f"{d} {a}": len(EN[a, d]) - len(EN[a, prev(d)]) for d in DAYS[3:] for a in K if abs(len(EN[a, d]) - len(EN[a, prev(d)])) >= 3}
g = s.groupby(["acct", "date", "setup"]).agg(k=("res", "sum"), n=("res", "size"), u=("sub", "sum")); GD = {i: tuple(v) for i, v in zip(g.index, g.values)}
def cell(a, days, inc):       # skips, signals, submitted, active, setup-days for incumbents
    z = np.zeros((len(days), 5))
    for i, d in enumerate(days):
        for x in inc:
            z[i, :3] += GD.get((a, d, x), (0, 0, 0)); z[i, 3] += ACT[a, d, x]; z[i, 4] += 1
    return z
def sh(z, m):
    z = z.sum(0) if z.ndim == 2 else z
    return {"skip": z[0] / z[1] if z[1] else 0., "elig": z[0] / (z[0] + z[2]) if z[0] + z[2] else 0., "act": z[3] / z[4]}[m]
def t2b(noH=False, no1202=False, no1224=False, detail=False):
    C, det = {}, []
    for d, (tr, co, pre, post) in EVT.items():
        co = [c for c in co if not (noH and c == "H")]
        for a in tr + co:
            inc = set.intersection(*[EN[a, x] for x in pre + post])          # fixed on the full windows
            p1 = [x for x in pre if not (no1202 and x == "2026-12-02")]; p2 = [x for x in post if not (no1224 and x == "2026-12-24")]
            C[d, a] = (cell(a, p1, inc), cell(a, p2, inc))
            z1, z2 = C[d, a][0].sum(0), C[d, a][1].sum(0)
            det.append(dict(event=d, acct=a, role="filled" if a in tr else "control", incumbents=len(inc), pre=f"{int(z1[0])}/{int(z1[1])}", post=f"{int(z2[0])}/{int(z2[1])}",
                            d_skip_pts=100 * (sh(z2, "skip") - sh(z1, "skip")), act_pre=sh(z1, "act"), act_post=sh(z2, "act")))
    def did(pick, m, pooled):
        e = {}
        for d, (tr, co, _, _) in EVT.items():
            co = [c for c in co if (d, c) in C]; i, j = pick[d]
            ch = lambda a: sh(C[d, a][1][j], m) - sh(C[d, a][0][i], m)
            ctl = (sh(sum(C[d, c][1][j].sum(0) for c in co), m) - sh(sum(C[d, c][0][i].sum(0) for c in co), m)) if pooled else np.mean([ch(c) for c in co])
            for a in tr: e[f"{d} {a}"] = 100 * (ch(a) - ctl)
        return e
    full_ = {d: (np.arange(len(C[d, EVT[d][0][0]][0])), np.arange(len(C[d, EVT[d][0][0]][1]))) for d in EVT}
    res = {}
    for m in ("skip", "elig", "act"):
        for pooled in (False, True):
            e = did(full_, m, pooled); rng = np.random.default_rng(SEED); v = []
            for _ in range(NB): v.append(np.mean(list(did({d: (rng.choice(i, len(i)), rng.choice(j, len(j))) for d, (i, j) in full_.items()}, m, pooled).values())))
            dm = np.array([np.mean([x for k, x in e.items() if k.startswith(d)]) for d in EVT]); h = stats.t.ppf(.975, 2) * dm.std(ddof=1) / 3 ** .5
            res[f"{m}_{'pooled' if pooled else 'mean'}_ctl"] = dict(events=e, mean=dm.mean(), by_date=dict(zip(EVT, dm)), boot=[np.percentile(v, 2.5), np.percentile(v, 97.5)],
                 t2df=[dm.mean() - h, dm.mean() + h], upper=max(np.percentile(v, 97.5), dm.mean() + h), lower=min(np.percentile(v, 2.5), dm.mean() - h))
    if detail: res["cells"] = det
    return res
B = dict(base=t2b(detail=True), no_H=t2b(noH=True), no_1202=t2b(no1202=True), no_1224=t2b(no1224=True))
# X5 exploratory: who held the symbol when an A-H signal was skipped for lot cap / opposite side, 12-07 on
tr = pd.read_csv(f"{ST}/data/trades.csv.gz"); tr = tr[(tr.date >= "2026-12-07") & tr.account.isin(INV)]; tr["acct"] = tr.account.map(INV)
for x in ("entry_time", "exit_time"): tr[x] = pd.to_datetime(tr[x])
base = {a: EN[a, "2026-12-04"] for a in K}
z = s[(s.date >= "2026-12-07") & s.bucket.isin(["lot_cap", "opposite_side"])]; att = []
for _, x in z.iterrows():
    t = pd.Timestamp(x.ts); h = tr[(tr.acct == x.acct) & (tr.date == x.date) & (tr.symbol == x.symbol) & (tr.entry_time <= t + pd.Timedelta("60s")) & (tr.exit_time >= t - pd.Timedelta("60s"))]
    if x.bucket == "opposite_side": h = h[h.side == -x.side]
    new = set(h.setup) - base[x.acct]
    att.append(dict(date=x.date, acct=x.acct, bucket=x.bucket, loser="added" if x.setup not in base[x.acct] else "incumbent", holder="unknown" if h.empty else "added" if new else "incumbent"))
att = pd.DataFrame(att)
B["X5_blockers_1207_on"] = dict(n=len(att), table={f"{b}|loser {l}|holder {h}": int(n) for (b, l, h), n in att.groupby(["bucket", "loser", "holder"]).size().items()},
    by_acct={a: {f"loser {l}|holder {h}": int(n) for (l, h), n in g.groupby(["loser", "holder"]).size().items()} for a, g in att.groupby("acct")})
w = s[(s.date >= "2026-12-07")]; w = w.assign(added=[x not in base[a] for x, a in zip(w.setup, w.acct)])
B["X5_skip_share_added_vs_incumbent_1207_on"] = {("added" if k else "incumbent"): f"{int(v.res.sum())}/{len(v)}" for k, v in w.groupby("added")}
# X6 exploratory: direct count - incumbents' skips after each fill whose blocking lot belongs to a setup added on that fill date
def direct(skip24):
    rows, days = [], {}
    for d, (tr_, _, pre, post) in EVT.items():
        for a in tr_:
            inc = set.intersection(*[EN[a, x] for x in pre + post]); arr = EN[a, d] - EN[a, prev(d)]
            p2 = [x for x in post if not (skip24 and x == "2026-12-24")]
            w = s[(s.acct == a) & s.date.isin(p2) & s.setup.isin(inc)]; by = 0
            for _, x in w[w.res == 1].iterrows():
                t = pd.Timestamp(x.ts); h = tr[(tr.acct == a) & (tr.date == x.date) & (tr.symbol == x.symbol) & (tr.entry_time <= t + pd.Timedelta("60s")) & (tr.exit_time >= t - pd.Timedelta("60s"))]
                if x.bucket == "opposite_side": h = h[h.side == -x.side]
                hit = bool(set(h.setup) & arr); by += hit
                if hit: days[x.date] = days.get(x.date, 0) + 1
            rows.append(dict(event=d, acct=a, incumbent_signals=len(w), skips=int(w.res.sum()), blocked_by_arrival=by, submitted=int(w["sub"].sum())))
    n, k = sum(r["incumbent_signals"] for r in rows), sum(r["blocked_by_arrival"] for r in rows)
    return dict(events=rows, signals=n, blocked=k, pct=100 * k / n, exact_upper95_pct=100 * stats.beta.ppf(.975, k + 1, n - k), blocked_by_day=days,
                pct_of_skips_plus_submitted=100 * k / (sum(r["skips"] + r["submitted"] for r in rows)))
B["X6_direct"] = dict(with_1224=direct(False), without_1224=direct(True))
first = {}
for x in rep: first.setdefault((x["acct"], x["setup"]), x)
A["X4_first_fail_only"] = dict(setups=len(first), with_later_signals=sum(not x["nosig"] for x in first.values()), next_skips=sum(int(x["next"].split("/")[0]) for x in first.values()), next_signals=sum(int(x["next"].split("/")[1]) for x in first.values()))
z = R[(R.note >= "2026-12-22") & (R.published == "FAIL")]
out["fails_after_seatmin"] = dict(fails=len(z), by_half=z.half.value_counts().to_dict(), on_one_skip=int(z.one_skip.sum()), detail=z[["note", "acct", "half", "one_skip", "breaching"]].to_dict("records"))
gg = s[(s.date >= "2026-12-18") & (s.date <= "2026-12-24")].groupby(["acct", "setup"]).size()
out["setups_by_signals_last5_1218_1224"] = dict(lt10=int((gg < 10).sum()), n10_19=int(((gg >= 10) & (gg < 20)).sum()), ge20=int((gg >= 20).sum()))
out["configs"] = dict(planned=8, planned_list=["T2a", "T2a no H", "T2a no 12-24", "T2b skips", "T2b active days", "T2b no H", "T2b no 12-02", "T2b no 12-24"], exploratory=11,
                      exploratory_list=["X1", "X2", "X3 x4", "X4", "X5 x2", "X6", "pooled-control reading of T2b"])
out["verdicts"] = dict(T2a="not shown", T2b="not shown safe", source="Live, run 1, 12-02..12-24 (audit windows from 11-30); educational only - not financial advice")
out["T2b"] = B
D[["note", "window", "governs", "acct", "published", "verdict", "half", "skips", "signals", "share", "share_eligible", "breaching", "one_skip", "seatmin_verdict"]].assign(breaching=D.breaching.str.join("; ")).round(5).to_csv("audit_recomputed.csv", index=False)
json.dump(out, open("results.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
