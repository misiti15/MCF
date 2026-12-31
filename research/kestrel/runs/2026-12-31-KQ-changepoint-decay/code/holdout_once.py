"""KQ-07 integration, part 2: the single HOLDOUT run and the grade of every pass bar (PREREG sections 5, 6, 7).
Educational only - not financial advice.

Source: Live (paper run 1 closed lots), R after LR8 costs, arena setup x active session. HOLDOUT fire dates idx 43..55
(2026-12-07..12-23), forward windows to idx 59 (12-30): all after ARENA (2026-12-02: 1R halved to 0.125% of equity,
-2R per-setup stop on closed R, cost filter 0.15R); reference levels estimated before ARENA for nearly every series.
Report-only: an alarm is a mark on a chart, never a verdict on a setup.

  PYTHONDONTWRITEBYTECODE=1 python3 research/kestrel/runs/2026-12-31-KQ-changepoint-decay/code/holdout_once.py

Order (FROZEN.md section 5). Nothing here chooses anything: thresholds, configurations, H, controls, alpha, the pair
of bar (a) (results/select.csv) and the grading rules are fixed in committed files.
  0. guards: results/holdout.json must not exist; the frozen files must be committed and unchanged (git + sha256).
  1. analysts' own alarm scripts on the full record, each once:
       a_alarms.py --holdout-once ; KQ07_UNLOCK_HOLDOUT=1 b_real.py ; KQ07_ALLOW_HOLDOUT=1 c_alarms.py --block HOLDOUT
     check: every DEV-band onset is unchanged against the committed DEV alarm file (walk-forward integrity).
  2. placebo files for the scorer: each analyst's HOLDOUT-world onsets (idx >= 43) PLUS that analyst's real onsets at
     idx 33..42 copied into every world (history through idx 42 is identical in every world; without them the
     `repeat` rule and the controls rule would treat the real record and the placebo worlds differently).
  3. forward_test.py --block HOLDOUT --analyst A / B / C, unchanged, once each.
  4. tables and grades -> results/holdout.json, results/alarms_holdout.csv.
A crash is resumed from the failed step with the same frozen inputs (steps are deterministic); the step log is kept in
results/holdout_steps.json and any resume is reported in HOLDOUT.md.
"""
import hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
RUN = HERE.parent
RES = RUN / "results"
ROOT = RUN.parents[3]
SCR = Path("/tmp/kq07/alarms")
sys.path.insert(0, str(HERE))
from kq07_load import load_setup_day, load_sessions  # noqa: E402

FOUR = ["A-CUS-S-k025", "B-BOC-l60-L10", "B-ROLL10", "B-ROLLZ10"]
BAR_B = ["A-CUS-S-k025", "B-BOC-l60-L10"]
OWNER = {"A-CUS-S-k025": "A", "B-BOC-l60-L10": "B", "B-ROLL10": "C", "B-ROLLZ10": "C"}
FIRE_LO, FIRE_HI, LAST = 43, 55, 59
RATE = 0.0035                      # 10% per 30 monitored sessions, per monitored setup-session (PREREG 5)
STEPS = RES / "holdout_steps.json"
ARENA_NOTE = ("after ARENA (2026-12-02: 1R halved to 0.125% of equity, -2R per-setup stop, cost filter 0.15R); "
              "reference level estimated before ARENA")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def steps():
    return json.loads(STEPS.read_text()) if STEPS.exists() else {"done": [], "log": []}


def mark(name, **kw):
    s = steps(); s["done"].append(name); s["log"].append(dict(step=name, **kw)); STEPS.write_text(json.dumps(s, indent=1, default=str))


def run(cmd, env=None, log=None):
    e = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", **(env or {}))
    r = subprocess.run([sys.executable] + cmd, cwd=ROOT, env=e, capture_output=True, text=True)
    Path("/tmp/kq07/integ").mkdir(parents=True, exist_ok=True)
    Path(f"/tmp/kq07/integ/{log}.log").write_text(r.stdout + "\n--- stderr ---\n" + r.stderr)
    if r.returncode != 0:
        sys.exit(f"step {log} failed (see /tmp/kq07/integ/{log}.log):\n{r.stderr[-3000:]}")
    return r.stdout


# ------------------------------------------------------------------------------------------------ step 0
def guards():
    assert not (RES / "holdout.json").exists(), "the HOLDOUT was already scored (results/holdout.json exists)"
    F = json.loads((RES / "frozen_hashes.json").read_text())["files"]
    rel = str(RUN.relative_to(ROOT))
    for f, h in F.items():
        assert sha(RUN / f) == h, f"{f} changed after the freeze"
        r = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", f"{rel}/{f}"], cwd=ROOT)
        t = subprocess.run(["git", "ls-files", "--error-unmatch", f"{rel}/{f}"], cwd=ROOT, capture_output=True)
        assert r.returncode == 0 and t.returncode == 0, f"{f} is not committed unchanged"
    r = subprocess.run(["git", "ls-files", "--error-unmatch", f"{rel}/results/frozen_hashes.json", f"{rel}/FROZEN.md"], cwd=ROOT, capture_output=True)
    assert r.returncode == 0, "FROZEN.md / frozen_hashes.json not committed"
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return head


# ------------------------------------------------------------------------------------------------ step 1
KEY = ["config", "setup", "fire_idx", "series_type", "alpha", "pool"]


def dev_rows(df):
    d = df[df.fire_idx <= 39][KEY].copy()
    d["alpha"] = d.alpha.round(2)
    return d.sort_values(KEY).reset_index(drop=True)


def same_dev(old, new, name):
    a, b = dev_rows(old), dev_rows(new)
    ok = len(a) == len(b) and (a.values == b.values).all()
    assert ok, f"analyst {name}: DEV-band onsets changed between the DEV run and the full run ({len(a)} vs {len(b)})"
    return len(a)


def step_alarms():
    done = steps()["done"]
    if "alarms_A" not in done:
        old = pd.read_csv(RES / "alarms_A.csv")
        if not (RES / "alarms_A_dev.csv").exists():
            shutil.copy(RES / "alarms_A.csv", RES / "alarms_A_dev.csv")
        run([str(HERE / "a_alarms.py"), "--holdout-once"], log="a_alarms")
        n = same_dev(old, pd.read_csv(RES / "alarms_A.csv"), "A")
        mark("alarms_A", dev_onsets_unchanged=n)
    if "alarms_B" not in done:
        old = pd.read_csv(RES / "alarms_B.csv")
        if not (RES / "alarms_B_dev.csv").exists():
            shutil.copy(RES / "alarms_B.csv", RES / "alarms_B_dev.csv")
        run([str(HERE / "b_real.py")], env={"KQ07_UNLOCK_HOLDOUT": "1"}, log="b_real")
        new = pd.read_csv(RES / "alarms_B_full.csv")
        n = same_dev(old, new, "B")
        shutil.copy(RES / "alarms_B_full.csv", RES / "alarms_B.csv")          # the name forward_test.py reads
        shutil.copy(SCR / "perm_B_full.parquet", SCR / "perm_B.parquet")
        mark("alarms_B", dev_onsets_unchanged=n)
    if "alarms_C" not in done:
        old = pd.read_csv(RES / "alarms_C.csv")
        if not (RES / "alarms_C_dev.csv").exists():
            shutil.copy(RES / "alarms_C.csv", RES / "alarms_C_dev.csv")
        run([str(HERE / "c_alarms.py"), "--block", "HOLDOUT"], env={"KQ07_ALLOW_HOLDOUT": "1"}, log="c_alarms")
        n = same_dev(old, pd.read_csv(RES / "alarms_C.csv"), "C")
        mark("alarms_C", dev_onsets_unchanged=n)


# ------------------------------------------------------------------------------------------------ step 2
def step_perm():
    if "perm" in steps()["done"]:
        return
    info = {}
    for n in "ABC":
        raw = SCR / f"perm_{n}_raw.parquet"
        if not raw.exists():
            shutil.copy(SCR / f"perm_{n}.parquet", raw)
        P = pd.read_parquet(raw)
        H = P[P.block == "HOLDOUT"]
        assert len(H) == 0 or H.fire_idx.min() >= 43, f"{n}: placebo onset before idx 43"
        assert H.world.between(1, 1000).all()
        R = pd.read_csv(RES / f"alarms_{n}.csv")
        R = R[np.isclose(R.alpha, 0.10) & (R.pool == "arena") & R.fire_idx.between(33, 42)][["config", "setup", "series_type", "alpha", "fire_idx"]]
        if len(R):
            hist = R.loc[R.index.repeat(1000)].reset_index(drop=True)
            hist["world"] = np.tile(np.arange(1, 1001), len(R)); hist["block"] = "HOLDOUT"; hist["pool"] = "arena"
            P = pd.concat([P, hist], ignore_index=True)
        P.to_parquet(SCR / f"perm_{n}.parquet", index=False)
        info[n] = dict(holdout_world_onsets=int(len(H)), history_onsets_idx33_42_copied_per_world=int(len(R)))
    mark("perm", **info)


# ------------------------------------------------------------------------------------------------ step 3
def step_forward():
    for n in "ABC":
        if f"forward_{n}" in steps()["done"]:
            continue
        out = run([str(HERE / "forward_test.py"), "--block", "HOLDOUT", "--analyst", n], env={"KQ07_ALLOW_HOLDOUT": "1"}, log=f"forward_{n}")
        mark(f"forward_{n}", stdout=out[-2500:])


# ------------------------------------------------------------------------------------------------ bar (a)
def bar_a():
    """Block S, EVAL worlds, X1, alpha 10%: Delta = RMD20(best baseline) - RMD20(best outside), pair from select.csv."""
    sel = pd.read_csv(RES / "select.csv")
    base = sel[(sel.group == "baseline") & (sel.picked == 1)].iloc[0]
    outs = sel[(sel.group == "outside") & (sel.picked == 1)].iloc[0]
    S = {}
    for n in "ABC":
        d = pd.read_csv(RES / f"blockS_series_{n}.csv")
        d = d[(d.series_type == "X1") & np.isclose(d.alpha, 0.10)]
        d = d.assign(plant=np.where(d.plant.astype(str).str.contains("late") | (d.tau == 36), "step-0.40_late", d.plant.astype(str)))
        S[n] = d

    def per_series(cfg, an, plant, ws):
        d = S[an]; d = d[(d.config == cfg) & (d.plant == plant) & (d.world_set == ws)]
        return d.set_index("series").rmd20

    def delta(plant, ws="EVAL"):
        a = per_series(base.config, base.analyst, plant, ws); b = per_series(outs.config, outs.analyst, plant, ws)
        assert len(a) == 42 and len(b) == 42 and set(a.index) == set(b.index), (plant, ws, len(a), len(b))
        d = (a - b.reindex(a.index)).to_numpy()
        ix = np.random.default_rng(70901).integers(0, len(d), size=(2000, len(d)))
        bs = d[ix].mean(1)
        return dict(plant=plant, world_set=ws, rmd20_baseline=float(a.mean()), rmd20_outside=float(b.mean()), delta=float(d.mean()),
                    lo95=float(np.quantile(bs, 0.025)), hi95=float(np.quantile(bs, 0.975)), series_outside_faster=int((d > 0).sum()), n_series=len(d))

    plants = ["step-0.40", "step-0.60", "ramp-0.40", "step-0.40_late", "step-0.20", "step-0.10", "step-0.05"]
    tab = [delta(p) for p in plants]
    no1125 = delta("step-0.40", "EVAL_no1125")
    rob = {n: pd.read_csv(RES / f"robust_{n}.csv").set_index("config") for n in "ABC"}
    tr = {}
    for who, r in (("baseline", base), ("outside", outs)):
        q = rob[r.analyst].loc[r.config]
        e2l, l2e = float(q.far_early_to_late), float(q.far_late_to_early)
        tr[who] = dict(config=r.config, far_confirm=float(r.far_confirm), early_to_late=e2l, late_to_early=l2e,
                       in_4_20=bool(0.04 <= e2l <= 0.20 and 0.04 <= l2e <= 0.20), within_factor_2=bool(max(e2l, l2e) / min(e2l, l2e) <= 2.0),
                       far_no1125=float(q.far_no1125), rmd20_no1125=float(q.rmd20_no1125))
    cc = json.loads((RES / "crosscheck.json").read_text())
    d40, d60, dr = tab[0], tab[1], tab[2]
    confirm_ok = all(0.07 <= tr[k]["far_confirm"] <= 0.13 for k in tr)
    transfer_ok = all(tr[k]["in_4_20"] and tr[k]["within_factor_2"] for k in tr)
    robust_ok = bool(no1125["delta"] >= 1.0 and transfer_ok)
    fail_at = lambda d: d["delta"] < 1.0 or d["lo95"] <= 0
    if not confirm_ok or not cc["agree"]:
        grade = "infra"
    elif d40["delta"] >= 2.0 and d40["lo95"] > 0:
        grade = "pass" if robust_ok else "partial"
    elif 1.0 <= d40["delta"] < 2.0 and d40["lo95"] > 0:
        grade = "partial"
    elif (d60["delta"] >= 2.0 and d60["lo95"] > 0) or (dr["delta"] >= 2.0 and dr["lo95"] > 0):
        grade = "partial"
    elif fail_at(d40) and fail_at(d60):
        grade = "fail"
    else:
        grade = "fail"       # Delta < 1.0 at -0.40R and no >= 2.0 at -0.60R / ramp: nothing in the pass or partial rows applies
    return dict(estimator="Delta = RMD20(best baseline) - RMD20(best outside configuration); Block S, X1, alpha 10%, e0 = +0.10R, "
                          "EVAL worlds 6000..7999, mean over 42 series of per-series differences, 95% interval resampling series 2,000 times "
                          "(seed 70901). Positive = the outside (change-point) configuration is faster. Live, LR8, redrawn pre-ARENA sessions.",
                picked_baseline=base.config, picked_outside=outs.config, select_rmd20=dict(baseline=float(base.rmd20_select), outside=float(outs.rmd20_select)),
                table=tab, delta_no1125=no1125, transfer_and_confirm=tr, confirm_in_7_13=confirm_ok, transfer_ok=transfer_ok,
                analysts_agree=cc["agree"], grade=grade)


# ------------------------------------------------------------------------------------------------ bar (b)
def grade_one(r):
    """One outside primary, X1 (PREREG 6 row by row). alarms = onsets with a forward outcome and a control, repeat = 0."""
    a, dts, G, p, t, Gnc = r["alarms"], r["fire_dates"], r["G"], r["placebo_p"], r["t"], r["G_no_carry"]
    if a >= 8 and dts >= 4 and G <= -0.10 and p <= 0.025 and t < 0 and Gnc < 0:
        return "pass"
    if a >= 4 and G < 0 and p <= 0.20:
        return "partial"
    if a >= 8 and (G > -0.03 or p > 0.20):
        return "fail"
    if a < 8 or dts < 4:
        return "infra"
    return "fail"            # >= 8 alarms, -0.10 < G <= -0.03 region with p > 0.20 is covered above; anything left is not a pass


def stats7(g):
    """n, sessions, avg R, avg R w/o best day, best-day share, day-clustered t, avg R w/o top 2 days (mcf/analytics/robust.py
    definitions; best day = highest total R). g = the series' active rows."""
    n = int(g.n_lots.sum()); tot = float(g.sum_r.sum()); k = len(g)
    o = g.sort_values(["sum_r", "date"], ascending=[False, True])
    wo = lambda q: float((tot - o.sum_r.iloc[:q].sum()) / (n - o.n_lots.iloc[:q].sum())) if k > q and n > o.n_lots.iloc[:q].sum() else None
    m = g.mean_r.to_numpy(); sd = m.std(ddof=1) if k > 2 else 0.0
    return dict(n=n, sessions=k, avg_r=tot / n if n else None, avg_r_wo_best_day=wo(1),
                best_day_share=float(o.sum_r.iloc[0] / tot) if tot > 0 else None, best_day=str(o.date.iloc[0]),
                day_t=float(m.mean() / (sd / np.sqrt(k))) if sd > 0 else 0.0, avg_r_wo_top2_days=wo(2))


def clean(o):
    """JSON-safe copy: NaN / inf -> null, numpy scalars -> python."""
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if hasattr(o, "item") and not isinstance(o, (str, bytes)):
        o = o.item()
    if isinstance(o, float) and not np.isfinite(o):
        return None
    return o


def mark_repeat(df):
    df = df.sort_values(["setup", "fire_idx"]); rep, last = [], {}
    for s, f in zip(df.setup, df.fire_idx):
        if s in last and f - last[s] <= 10:
            rep.append(1)
        else:
            rep.append(0); last[s] = f
    return df.assign(rep=rep)


def tables(head):
    S = load_sessions()
    dates = dict(zip(S.session_idx, S.date)); led = dict(zip(S.session_idx, S.ledger_entries_effective))
    A = load_setup_day().sort_values(["series", "session_idx"])
    A["t"] = A.groupby("series").cumcount() + 1; A["cl"] = A.groupby("series").n_lots.cumsum()
    mon = A[(A.t >= 16) & (A.cl >= 30)]
    mh = mon[mon.session_idx.between(FIRE_LO, FIRE_HI)]
    n_mon, n_ser = int(len(mh)), int(mh.series.nunique())
    mon_by_date = mh.groupby("session_idx").size()

    al = pd.concat([pd.read_csv(RES / f"alarms_{n}.csv").assign(analyst=n) for n in "ABC"], ignore_index=True)
    al["alpha"] = al.alpha.round(2)
    al.loc[:, "expected_note"] = ""
    hold = al[al.fire_idx >= 40].copy()
    hold["ledger_entries_effective"] = hold.fire_idx.map(led)
    hold["note"] = ARENA_NOTE
    hold.sort_values(["alpha", "series_type", "config", "pool", "fire_idx", "setup"]).drop(columns=["expected_note"]).to_csv(
        RES / "alarms_holdout.csv", index=False, float_format="%.6g")

    a10 = al[(al.alpha == 0.10) & (al.pool == "arena")]
    # placebo alarm counts (HOLDOUT fire dates, repeat = 0, history onsets included) for every configuration with worlds
    pl = {}
    for n in "ABC":
        P = pd.read_parquet(SCR / f"perm_{n}.parquet")
        P = P[(P.block == "HOLDOUT") & np.isclose(P.alpha, 0.10)]
        for (c, st), g in P.groupby(["config", "series_type"]):
            cnt = np.zeros(1000)
            for w, gw in g.groupby("world"):
                m = mark_repeat(gw[["setup", "fire_idx"]])
                cnt[int(w) - 1] = int(((m.rep == 0) & m.fire_idx.between(FIRE_LO, FIRE_HI)).sum())
            pl[(c, st)] = cnt
    rows = []
    for (c, st), g in a10.groupby(["config", "series_type"]):
        g = g.assign(rep=mark_repeat(g[["setup", "fire_idx"]]).sort_index().rep)
        h = g[g.fire_idx.between(FIRE_LO, FIRE_HI)]; h0 = h[h.rep == 0]
        r = dict(config=c, series_type=st, analyst=g.analyst.iloc[0], onsets_dev=int((g.fire_idx <= 39).sum()),
                 onsets_arena_band=int(g.fire_idx.between(40, 42).sum()), onsets_holdout=int(len(h)), alarms_holdout_repeat0=int(len(h0)),
                 setups=int(h0.setup.nunique()), fire_dates=int(h0.fire_idx.nunique()), onsets_tail=int((g.fire_idx > FIRE_HI).sum()),
                 ref_pre=int((h0.ref_era == "pre").sum()), ref_straddle=int((h0.ref_era == "straddle").sum()), ref_post=int((h0.ref_era == "post").sum()),
                 carry=int(h0.carry.sum()), near_cfg=int(h0.near_cfg.sum()), expected_chance=round(n_mon * RATE, 2),
                 by_date={dates[int(k)]: int(v) for k, v in h0.fire_idx.value_counts().sort_index().items()})
        if (c, st) in pl:
            cnt = pl[(c, st)]
            r.update(placebo_alarms_mean=float(cnt.mean()), placebo_alarms_p05=float(np.quantile(cnt, .05)), placebo_alarms_p95=float(np.quantile(cnt, .95)),
                     placebo_share_worlds_ge_real=float((cnt >= len(h0)).mean()))
        rows.append(r)
    have = {(r["config"], r["series_type"]) for r in rows}
    T = pd.concat([pd.read_csv(RES / f"thresholds_{n}.csv").assign(analyst=n) for n in "ABC"])
    T = T[np.isclose(T.alpha, 0.10) & ~((T.config == "B-ROLLZ10") & (T.analyst != "C"))]
    for t in T.itertuples():                                  # configurations with no onset at all still get a row
        if (t.config, t.series_type) not in have:
            r = dict(config=t.config, series_type=t.series_type, analyst=t.analyst, onsets_dev=0, onsets_arena_band=0, onsets_holdout=0,
                     alarms_holdout_repeat0=0, setups=0, fire_dates=0, onsets_tail=0, ref_pre=0, ref_straddle=0, ref_post=0, carry=0, near_cfg=0,
                     expected_chance=round(n_mon * RATE, 2), by_date={})
            if (t.config, t.series_type) in pl:
                cnt = pl[(t.config, t.series_type)]
                r.update(placebo_alarms_mean=float(cnt.mean()), placebo_alarms_p05=float(np.quantile(cnt, .05)),
                         placebo_alarms_p95=float(np.quantile(cnt, .95)), placebo_share_worlds_ge_real=1.0)
            rows.append(r)
    alarm_table = sorted(rows, key=lambda r: (r["series_type"], r["config"]))

    # per-date table, X1, alpha 10%, alarms with repeat = 0
    x1 = a10[a10.series_type == "X1"]
    x1 = pd.concat([g.assign(rep=mark_repeat(g[["setup", "fire_idx"]]).sort_index().rep) for _, g in x1.groupby("config")]) if len(x1) else x1.assign(rep=[])
    x1h = x1[(x1.rep == 0) & (x1.fire_idx >= 40)]
    by_date = []
    for i in range(40, LAST + 1):
        d = x1h[x1h.fire_idx == i]
        by_date.append(dict(date=dates[i], idx=i, band="ARENA" if i <= 42 else "HOLDOUT" if i <= FIRE_HI else "TAIL", ledger_entries_effective=int(led[i]),
                            monitored_series=int(mon[mon.session_idx == i].series.nunique()), alarms_all_20=int(len(d)),
                            alarms_four=int(d.config.isin(FOUR).sum()), configs="|".join(sorted(d.config.unique()))))

    # forward statistics (12 G values) from the scorer's files
    fw, det = [], []
    for n in "ABC":
        j = json.loads((RES / f"forward_HOLDOUT_{n}.json").read_text())
        fw += [dict(r, analyst=n) for r in j["results"]]; det += [dict(r, analyst=n) for r in j["alarms"]]
    fw = [r for r in fw if r["config"] in FOUR]
    for c in FOUR:                                             # a configuration x series with no onset anywhere has no scorer row
        for st in ("X1", "X2", "X3"):
            if not any(r["config"] == c and r["series_type"] == st for r in fw):
                fw.append(dict(block="HOLDOUT", config=c, series_type=st, analyst=OWNER[c], G=0.0, alarms=0, fire_dates=0, t=0.0, onsets_in_range=0,
                               repeats=0, no_outcome=0, no_control=0, G_no_carry=0.0, alarms_no_carry=0, G_x2_forward=0.0, placebo_p=1.0,
                               note="no onset in the real record or the placebo worlds: no scorer row; G = 0 by the PREREG rule, p = 1"))
    fw = sorted(fw, key=lambda r: (r["series_type"], FOUR.index(r["config"])))
    reasons = {}
    for r in det:
        if r["status"] != "scored" and FIRE_LO <= r["fire_idx"] <= FIRE_HI:
            k = f'{r["config"]}|{r["series_type"]}|{r.get("reason", r["status"])}'
            reasons[k] = reasons.get(k, 0) + 1

    # bar (b)
    prim = {r["config"]: r for r in fw if r["series_type"] == "X1" and r["config"] in BAR_B}
    gb = {c: grade_one(prim[c]) for c in BAR_B}
    order = ["pass", "partial", "fail", "infra"]
    grade_b = min(gb.values(), key=order.index)
    bar_b = dict(estimator="G = mean over fire dates of the date's mean of (forward outcome of the fired setup - mean of its <= 3 matched controls), "
                           "H = 10 calendar sessions, X1, alpha 10%, fire dates 2026-12-07..12-23, Live, LR8; placebo p = share of 1,000 whole-day "
                           "permutations of idx 43..59 with G <= real G (one-sided); Bonferroni over the 2 outside primaries: p <= 0.025 each. " + ARENA_NOTE,
                 minimum_detectable="0.29R at 8 alarms; about 0.9 chance alarms expected per configuration; about 110 more sessions for 8 chance-level alarms",
                 per_primary={c: dict(grade=gb[c], alarms=prim[c]["alarms"], fire_dates=prim[c]["fire_dates"], G=prim[c]["G"], placebo_p=prim[c]["placebo_p"],
                                      bonferroni_ok=bool(prim[c]["placebo_p"] <= 0.025), day_t=prim[c]["t"], G_no_carry=prim[c].get("G_no_carry"),
                                      onsets_in_range=prim[c]["onsets_in_range"], repeats=prim[c]["repeats"], no_outcome=prim[c]["no_outcome"],
                                      no_control=prim[c]["no_control"]) for c in BAR_B},
                 grade=grade_b)

    # per-setup examples: setups with a HOLDOUT alarm (repeat = 0) of one of the four configurations on X1. NOT a verdict.
    ex = []
    J = load_setup_day(pool="all", join_pools=True)
    cited = x1h[x1h.config.isin(FOUR) & x1h.fire_idx.between(FIRE_LO, FIRE_HI)].sort_values(["fire_idx", "setup", "config"])
    dd = {(r["config"], r["setup"], r["fire_idx"]): r for r in det if r["series_type"] == "X1"}
    for (s, f), g in cited.groupby(["setup", "fire_idx"], sort=False):
        rec = A[(A.series == s) & (A.session_idx <= f)]
        pre = rec[rec.session_idx <= 39]; post = rec[rec.session_idx >= 40]
        fwd = J[(J.series == s) & (J.session_idx > f) & (J.session_idx <= min(f + 10, LAST))]
        d0 = dd.get((g.config.iloc[0], s, int(f)), {})
        ex.append(dict(setup=s, pool="arena", fire_session=dates[int(f)], configs="|".join(g.config), ref_era=g.ref_era.iloc[0], carry=int(g.carry.max()),
                       near_cfg=int(g.near_cfg.max()), record="Live, LR8, arena lots through the fire date", **stats7(rec),
                       sessions_before_arena=int(len(pre)), avg_r_before_arena=float(pre.sum_r.sum() / pre.n_lots.sum()) if len(pre) else None,
                       sessions_since_arena=int(len(post)), avg_r_since_arena=float(post.sum_r.sum() / post.n_lots.sum()) if len(post) else None,
                       cfg_changes=int(rec.cfg_change.sum()), forward_active_sessions=int(len(fwd)), forward_lots=int(fwd.n_lots.sum()),
                       forward_mean_of_session_means=float(fwd.mean_r.mean()) if len(fwd) else None,
                       forward_graveyard_sessions=int(fwd.graveyard.sum()) if len(fwd) else 0,
                       F_controls=d0.get("F_controls"), gap=d0.get("gap"), status=d0.get("status"), reason=d0.get("reason"), note="not a verdict; " + ARENA_NOTE))

    # Graveyard: family primaries + ROLL10 / ROLLZ10, real record only, separate, in no bar
    gy = al[(al.alpha == 0.10) & (al.pool == "graveyard") & al.config.isin(FOUR)]
    gyt = gy.assign(band=np.where(gy.fire_idx <= 39, "DEV", np.where(gy.fire_idx <= 42, "ARENA", np.where(gy.fire_idx <= FIRE_HI, "HOLDOUT", "TAIL")))) \
        .groupby(["config", "series_type", "band"]).size().rename("onsets").reset_index().to_dict("records")

    a = bar_a()
    ga, gbb = a["grade"], bar_b["grade"]
    if ga == "infra":
        verdict = "INFRA"
    elif ga == "fail":
        verdict = "FAIL"
    elif gbb == "fail":
        verdict = "FAIL"
    elif ga == "pass" and gbb == "pass":
        verdict = "PASS"
    else:
        verdict = "PROMISING"
    out = dict(
        note="Educational only - not financial advice. KQ-07 HOLDOUT, scored once. Every number: Live (paper run 1 closed lots), R after LR8 costs, "
             "arena setup x active session unless a row says Graveyard. HOLDOUT fire dates 2026-12-07..12-23, forward windows to 12-30: " + ARENA_NOTE +
             ". Half-day 12-24 and thin year-end sessions 12-21..12-30 are inside the forward windows. Report-only: an alarm is a mark on a chart.",
        frozen_commit=head, steps=steps(),
        counts=dict(configurations=20, scored_runs=47, calibrated_thresholds=146, reverse_transfer_thresholds=20, holdout_forward_statistics=12,
                    holdout_forward_statistics_in_bar=2, post_hoc=0),
        holdout_population=dict(monitored_setup_sessions=n_mon, monitored_series=n_ser, expected_chance_alarms_per_config=round(n_mon * RATE, 2),
                                monitored_by_date={dates[int(k)]: int(v) for k, v in mon_by_date.items()}),
        bar_a=a, bar_b=bar_b, verdict=verdict,
        verdict_rule="PASS = (a) pass and (b) pass; PROMISING = (a) pass with (b) partial / infra, or (a) partial with (b) pass / partial / infra; "
                     "FAIL = (a) fail whatever (b) says, or (a) pass / partial with (b) fail; INFRA = (a) infra",
        multiple_testing="Bonferroni over the 2 outside primaries in bar (b) (p <= 0.025 each); B-ROLL10 / B-ROLLZ10 are a comparison only; the other 16 "
                         "configurations get no forward statistic; expected chance alarms are shown next to the alarms found; no FDR claim.",
        forward=fw, no_forward_outcome_reasons=reasons, alarm_table=alarm_table, alarms_by_date_x1=by_date, setup_examples=ex, graveyard_separate=gyt,
        power="single-setup minimum detectable drop 0.39R at 20 sessions / 0.32R at 30 / 0.26R at 45; -0.10R needs 302 sessions (KQ-06 formula, sd 0.62R)")
    (RES / "holdout.json").write_text(json.dumps(clean(out), indent=1, allow_nan=False))
    print("bar (a):", ga, "| Delta", round(a["table"][0]["delta"], 3), (round(a["table"][0]["lo95"], 3), round(a["table"][0]["hi95"], 3)),
          "| pair", a["picked_baseline"], "vs", a["picked_outside"])
    print("bar (b):", gbb, {c: (v["grade"], v["alarms"], round(v["G"], 4), round(v["placebo_p"], 4)) for c, v in bar_b["per_primary"].items()})
    print("verdict:", verdict, "| monitored", n_mon, "on", n_ser, "series")


def main():
    head = guards()
    step_alarms()
    step_perm()
    step_forward()
    tables(head)


if __name__ == "__main__":
    if "--bar-a-check" in sys.argv:          # Block S only (redrawn DEV sessions); reads no panel row and writes nothing
        print(json.dumps(bar_a(), indent=1))
    else:
        main()
