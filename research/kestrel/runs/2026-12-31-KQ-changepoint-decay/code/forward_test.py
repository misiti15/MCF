"""KQ-07 Block R forward test (analyst C; one script for every analyst's alarm file): statistic G, matched controls
and the whole-day placebo p (PREREG section 5).
Educational only - not financial advice.

Source: Live (paper run 1), LR8 after costs. Report-only: an alarm is a mark on a chart, never a verdict.

  python code/forward_test.py --block RDEV --analyst C
        exploratory, IN-SAMPLE (thresholds were set on redraws of the same DEV sessions); fire dates idx <= 34,
        forward windows cut at idx 39; null = 500 whole-day permutations of idx 0..39.
  KQ07_ALLOW_HOLDOUT=1 python code/forward_test.py --block HOLDOUT --analyst <A|B|C>
        integration stage ONLY, ONCE per alarm file, unchanged: fire dates idx 43..55, windows cut at idx 59, null =
        1,000 whole-day permutations of idx 43..59 (history through idx 42 kept).
  python code/forward_test.py --selftest     hand calculation + end-to-end run of BOTH blocks on a made-up panel

Inputs: results/alarms_<analyst>.csv (real record; columns config, setup, fire_idx, series_type, alpha, pool, near_cfg,
ref_era) and /tmp/kq07/alarms/perm_<analyst>.parquet (placebo onsets: world = p, block, config, setup, series_type,
alpha, fire_idx = POSITION in that world's calendar, where position k holds the data of the permuted day:
RDEV  perm = default_rng(70850000 + p).permutation(40), position k <- idx perm[k];
HOLDOUT perm = default_rng(70800000 + p).permutation(17), position 43 + k <- idx 43 + perm[k]).
This script rebuilds the same permuted panels for the forward outcomes and the controls.

Rules applied HERE, whatever the alarm file says:
  * only the FOUR configurations A-CUS-S-k025, B-BOC-l60-L10, B-ROLL10, B-ROLLZ10 at alpha 10%, arena pool;
  * `repeat`: after an alarm of a configuration on a series, its further onsets within the next 10 calendar sessions
    are not alarms (recomputed from fire_idx; a mismatch with the file's column is printed);
  * `carry`: onset at idx 43..45 on a series active in the ARENA band idx 40..42 (recomputed).
Output: results/forward_<block>_<analyst>.json and .csv.
"""
import argparse, json, math, sys
from pathlib import Path
import numpy as np, pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c_core as cc  # noqa: E402

FOUR = ["A-CUS-S-k025", "B-BOC-l60-L10", "B-ROLL10", "B-ROLLZ10"]
H = 10
BLOCKS = {"RDEV": dict(fire_lo=0, fire_hi=34, last=39, nworlds=500, seed=70850000),
          "HOLDOUT": dict(fire_lo=43, fire_hi=55, last=59, nworlds=1000, seed=70800000)}


def day_t(x):
    x = [float(v) for v in x]
    n = len(x)
    if n <= 2:
        return 0.0
    m = sum(x) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in x) / (n - 1))
    return 0.0 if not sd > 0 else m / (sd / math.sqrt(n))


def source_cols(block, p, ndays):
    """src[k] = real session idx whose data sits at position k in world p (p = 0: the real record)."""
    src = np.arange(ndays)
    if p == 0:
        return src
    b = BLOCKS[block]
    if block == "RDEV":
        src[:40] = np.random.default_rng(b["seed"] + p).permutation(40)
    else:
        src[43:60] = 43 + np.random.default_rng(b["seed"] + p).permutation(17)
    return src


class Panel:
    """Dense setup x session matrices. A = arena series (detector / control side), J = any pool joined (outcomes)."""

    def __init__(self, A, J, ndays):
        self.setups = sorted(set(A.series) | set(J.series))
        self.ix = {s: i for i, s in enumerate(self.setups)}
        n = len(self.setups)
        self.ndays = ndays
        self.A = np.full((n, ndays), np.nan); self.L = np.zeros((n, ndays))
        self.J = np.full((n, ndays), np.nan); self.J2 = np.full((n, ndays), np.nan); self.Jg = np.zeros((n, ndays))
        ai = A.series.map(self.ix).values
        self.A[ai, A.session_idx.values] = A.mean_r.values; self.L[ai, A.session_idx.values] = A.n_lots.values
        ji = J.series.map(self.ix).values
        self.J[ji, J.session_idx.values] = J.mean_r.values; self.J2[ji, J.session_idx.values] = J.x2.values
        self.Jg[ji, J.session_idx.values] = J.graveyard.values
        lab = pd.concat([A[["series", "side", "copy_of"]], J[["series", "side", "copy_of"]]]).drop_duplicates("series").set_index("series")
        self.side = lab.side.reindex(self.setups).values; self.copy = lab.copy_of.reindex(self.setups).values

    def world(self, src):
        w = Panel.__new__(Panel)
        w.__dict__.update(self.__dict__)
        for k in ("A", "L", "J", "J2", "Jg"):
            setattr(w, k, getattr(self, k)[:, src])
        return w


def mark_repeat(on):
    """on: DataFrame setup, fire_idx (one configuration / series type / world). Adds rep (0 = alarm)."""
    on = on.sort_values(["setup", "fire_idx"]).reset_index(drop=True)
    rep, last = [], {}
    for s, f in zip(on.setup, on.fire_idx):
        if s in last and f - last[s] <= 10:
            rep.append(1)
        else:
            rep.append(0); last[s] = f
    on["rep"] = rep
    return on


def fwd(M, d, last, drop=None):
    """Forward outcome of every setup at fire date d: mean of M over its active sessions in d+1..min(d+H, last),
    needing >= 3; `drop` = columns (positions) left out of the outcome."""
    seg = M[:, d + 1:min(d + H, last) + 1]
    if drop is not None and len(drop):
        keep = [c for c in range(d + 1, min(d + H, last) + 1) if c not in drop]
        seg = M[:, keep]
    cnt = (~np.isnan(seg)).sum(1)
    with np.errstate(invalid="ignore"):
        F = np.where(cnt >= 3, np.nansum(seg, 1) / np.maximum(cnt, 1), np.nan)
    return F, cnt


def g_stat(P, on, blk, outcome="J", drop=None, keep=None, detail=False):
    """G = mean over fire dates of the date's mean of (F fired - mean F of its <= 3 nearest controls).
    on: all onsets of ONE configuration on ONE series type in this world (setup, fire_idx[, flags]).
    keep: optional boolean column name; alarms with keep == 0 are left out (they still block controls / repeats)."""
    res = dict(G=0.0, alarms=0, fire_dates=0, t=0.0, onsets_in_range=0, repeats=0, no_outcome=0, no_control=0, gy_share=np.nan)
    if not len(on):
        return (res, []) if detail else res
    on = mark_repeat(on[on.setup.isin(P.ix)])
    O = np.zeros((len(P.setups), P.ndays), bool)
    O[on.setup.map(P.ix).values, on.fire_idx.values] = True
    rng_ = on[(on.fire_idx >= blk["fire_lo"]) & (on.fire_idx <= blk["fire_hi"])]
    res["onsets_in_range"] = len(rng_); res["repeats"] = int(rng_.rep.sum())
    al = rng_[rng_.rep == 0]
    if keep is not None:
        al = al[al[keep] == 1]
    M = getattr(P, outcome)
    gaps, rows, gyn, gyd = {}, [], 0.0, 0.0
    for d, grp in al.groupby("fire_idx"):
        F, cnt = fwd(M, d, blk["last"], drop)
        act = ~np.isnan(P.A[:, :d + 1])
        nact = act.sum(1); lots = P.L[:, :d + 1].sum(1)
        with np.errstate(invalid="ignore"):
            pa = np.nansum(P.A[:, :d + 1], 1) / np.maximum(nact, 1)
        recent = O[:, max(0, d - 10):d + 1].any(1)
        base = (nact >= 15) & (lots >= 30) & ~recent & ~np.isnan(F)
        for s in grp.setup:
            i = P.ix[s]
            row = dict(setup=s, fire_idx=int(d), F=float(F[i]) if not np.isnan(F[i]) else None, n_fwd=int(cnt[i]))
            if np.isnan(F[i]):
                res["no_outcome"] += 1; row["status"] = "no forward outcome"; rows.append(row); continue
            cand = base & (P.copy != P.copy[i])
            cand[i] = False
            same = cand & (P.side == P.side[i])
            use = same if same.sum() >= 3 else cand
            j = np.nonzero(use)[0]
            if not len(j):
                res["no_control"] += 1; row["status"] = "no control"; rows.append(row); continue
            dist = np.abs(pa[j] - pa[i]) / 0.14 + np.abs(np.log(nact[j] / nact[i])) / 0.5
            jj = j[np.argsort(dist, kind="stable")[:3]]
            gap = F[i] - F[jj].mean()
            gaps.setdefault(int(d), []).append(gap)
            seg = slice(d + 1, min(d + H, blk["last"]) + 1)
            a_ = ~np.isnan(P.J[i, seg]); gyn += P.Jg[i, seg][a_].sum(); gyd += a_.sum()
            row.update(status="scored", F_controls=float(F[jj].mean()), gap=float(gap), controls="|".join(P.setups[k] for k in jj))
            rows.append(row)
    if gaps:
        per = [float(np.mean(v)) for _, v in sorted(gaps.items())]
        res.update(G=float(np.mean(per)), alarms=int(sum(len(v) for v in gaps.values())), fire_dates=len(per), t=day_t(per),
                   gy_share=float(gyn / gyd) if gyd else np.nan)
    return (res, rows) if detail else res


def evaluate(A, J, real, perm, block, idle=None, drop_day=None, quiet=False):
    """real / perm: onsets (config, setup, series_type, fire_idx[, world, near_cfg, ref_era]). Returns list of dicts
    (one per configuration x series type) and the per-alarm detail rows."""
    blk = BLOCKS[block]
    ndays = blk["last"] + 1
    P0 = Panel(A, J, ndays)
    out, detail = [], []
    real = real.copy()
    if "near_cfg" not in real:
        real["near_cfg"] = 0
    if "ref_era" not in real:
        real["ref_era"] = "pre"
    inband = {s: bool((~np.isnan(P0.A[P0.ix[s], 40:43])).any()) if ndays > 43 else False for s in P0.setups}

    def flags(on):
        on = on.copy()
        on["carry"] = [int(43 <= f <= 45 and inband.get(s, False)) for s, f in zip(on.setup, on.fire_idx)]
        on["k_nocarry"] = 1 - on.carry
        return on

    real = flags(real)
    real["k_nocfg"] = 1 - real.near_cfg.astype(int)
    for e in ("pre", "straddle", "post"):
        real["k_" + e] = (real.ref_era == e).astype(int)
    perm = flags(perm) if len(perm) else perm
    variants = [("all", "J", None, None), ("x2_forward", "J2", None, None), ("no_carry", "J", None, "k_nocarry")]
    if drop_day is not None:
        variants.append(("outcomes_without_idx%d" % drop_day, "J", drop_day, None))
    worlds = {p: source_cols(block, p, ndays) for p in range(1, blk["nworlds"] + 1)}
    pos_of = {p: np.argsort(src) for p, src in worlds.items()}          # position of real idx in world p
    PW = {}
    keys = sorted(set(zip(real.config, real.series_type)) | (set(zip(perm.config, perm.series_type)) if len(perm) else set()))
    pg = {k: g for k, g in perm.groupby(["config", "series_type"])} if len(perm) else {}
    for cfg, st in keys:
        r = real[(real.config == cfg) & (real.series_type == st)]
        res, rows = g_stat(P0, r, blk, detail=True)
        rec = dict(block=block, config=cfg, series_type=st, **{k: res[k] for k in res})
        for nm, oc, dd, kp in variants[1:]:
            v = g_stat(P0, r, blk, outcome=oc, drop=[dd] if dd is not None else None, keep=kp)
            rec["G_" + nm] = v["G"]; rec["alarms_" + nm] = v["alarms"]; rec["t_" + nm] = v["t"]
        for kp in ("k_nocfg", "k_pre", "k_straddle", "k_post"):
            v = g_stat(P0, r, blk, keep=kp)
            rec["G_" + kp[2:]] = v["G"]; rec["alarms_" + kp[2:]] = v["alarms"]
        pw = pg.get((cfg, st))
        nullG = {nm: np.zeros(blk["nworlds"]) for nm, *_ in variants}
        nal = np.zeros(blk["nworlds"]); non = np.zeros(blk["nworlds"])
        byw = {w: g for w, g in pw.groupby("world")} if pw is not None else {}
        for p in range(1, blk["nworlds"] + 1):
            g = byw.get(p)
            if g is None:
                continue
            if p not in PW:
                PW[p] = P0.world(worlds[p])
            for nm, oc, dd, kp in variants:
                v = g_stat(PW[p], g, blk, outcome=oc, drop=[int(pos_of[p][dd])] if dd is not None else None, keep=kp)
                nullG[nm][p - 1] = v["G"]
                if nm == "all":
                    nal[p - 1] = v["alarms"]; non[p - 1] = v["onsets_in_range"] - v["repeats"]
        n = blk["nworlds"]
        rec["placebo_p"] = float((1 + (nullG["all"] <= rec["G"]).sum()) / (n + 1))
        for nm, *_ in variants[1:]:
            rec["placebo_p_" + nm] = float((1 + (nullG[nm] <= rec["G_" + nm]).sum()) / (n + 1))
        rec.update(placebo_worlds=n, placebo_G_mean=float(nullG["all"].mean()), placebo_G_p05=float(np.quantile(nullG["all"], .05)),
                   placebo_G_p95=float(np.quantile(nullG["all"], .95)), placebo_alarms_mean=float(nal.mean()),
                   placebo_alarms_p05=float(np.quantile(nal, .05)), placebo_alarms_p95=float(np.quantile(nal, .95)),
                   placebo_onsets_mean=float(non.mean()), placebo_worlds_no_alarm=int((nal == 0).sum()))
        out.append(rec)
        for row in rows:
            row.update(config=cfg, series_type=st)
            if row["status"] == "no forward outcome":
                row["reason"] = why_no_outcome(row, idle, blk)
            detail.append(row)
        if not quiet:
            print(f"{block} {cfg:15s} {st}: alarms {rec['alarms']} on {rec['fire_dates']} dates, G {rec['G']:+.3f}R, "
                  f"placebo p {rec['placebo_p']:.3f}, chance alarms {rec['placebo_alarms_mean']:.1f}")
    return out, detail


def why_no_outcome(row, idle, blk):
    d = row["fire_idx"]
    hi = min(d + H, blk["last"])
    cut = " (window cut by the block end)" if d + H > blk["last"] else ""
    if hi - d < 3:
        return "window cut by the block end"
    if idle is None:
        return "fewer than 3 active sessions ahead" + cut
    g = idle[(idle.setup == row["setup"]) & (idle.session_idx > d) & (idle.session_idx <= hi) & (idle.enabled == 1)]
    if (g.pool == "graveyard").any():
        return "moved to the Graveyard and idle there" + cut
    if len(g):
        return "idle in the arena" + cut
    return "retired / switched off" + cut


def run(block, analyst):
    if block == "HOLDOUT" and not cc.ALLOW_HOLDOUT:
        sys.exit("HOLDOUT is scored once by the integration stage (set KQ07_ALLOW_HOLDOUT=1); analyst C stops at idx 39")
    blk = BLOCKS[block]
    A = cc.load_panel(max_idx=blk["last"])
    J = cc.load_panel(pool="all", join_pools=True, max_idx=blk["last"])
    idle = cc.load_panel(pool="all", idle=True, max_idx=blk["last"])
    idle = idle[idle.idle == 1]
    real = pd.read_csv(cc.RES / f"alarms_{analyst}.csv")
    other = sorted(set(real.config) - set(FOUR))
    real = real[real.config.isin(FOUR) & np.isclose(real.alpha, 0.10) & (real.get("pool", "arena") == "arena")]
    real = real[real.fire_idx <= blk["last"]]
    print(f"alarm file {analyst}: forward statistic for {sorted(set(real.config))}; listed only (no G): {len(other)} configurations")
    if "repeat" in real:                                   # check the file's repeat column against the rule
        chk = pd.concat([mark_repeat(g[["setup", "fire_idx"]]).assign(config=c, series_type=s) for (c, s), g in real.groupby(["config", "series_type"])]) if len(real) else real
        if len(chk):
            m = chk.merge(real[["config", "series_type", "setup", "fire_idx", "repeat"]], on=["config", "series_type", "setup", "fire_idx"])
            bad = int((m.rep != m.repeat).sum())
            if bad:
                print(f"NOTE: {bad} onsets carry a `repeat` flag that differs from the rule; the rule is applied here")
    pf = Path("/tmp/kq07/alarms") / f"perm_{analyst}.parquet"
    perm = pd.read_parquet(pf)
    perm = perm[(perm.block == block) & perm.config.isin(FOUR) & np.isclose(perm.alpha, 0.10)]
    out, detail = evaluate(A, J, real, perm, block, idle=idle, drop_day=36 if block == "RDEV" else None)
    note = ("Educational only - not financial advice. Live, LR8 after costs. " +
            ("R-DEV: exploratory and IN-SAMPLE (thresholds set on redraws of these sessions; spans the DEV rule changes "
             "10-20 / 10-23 latch, 10-30 cost filter, 11-12 LR8, 11-17 half-size lots, 11-19 EXIT100, 11-20 FOOTRACE-EXIT, "
             "11-23 burst brake). In no bar." if block == "RDEV" else
             "HOLDOUT: after ARENA (2026-12-02: 1R halved, -2R per-setup stop, cost filter 0.15R); reference level "
             "estimated before ARENA for nearly every series. Scored once."))
    (cc.RES / f"forward_{block}_{analyst}.json").write_text(json.dumps(dict(note=note, block=block, analyst=analyst, H=H, results=out,
                                                                           alarms=detail), indent=1, default=float))
    pd.DataFrame(out).to_csv(cc.RES / f"forward_{block}_{analyst}.csv", index=False, float_format="%.5g")


# ----------------------------------------------------------------------------------------------- self-test
def _fake(seed=3, ns=45, ndays=60, drop=None):
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(ns):
        for d in range(ndays):
            if rng.random() < 0.75:
                x = rng.normal(0.05, 0.5)
                if drop and i < drop[0] and d >= drop[1]:
                    x -= drop[2]
                rows.append((f"S{i:02d}", d, x, 4, "long" if i % 2 else "short", f"S{i:02d}", 0))
    A = pd.DataFrame(rows, columns=["series", "session_idx", "mean_r", "n_lots", "side", "copy_of", "graveyard"])
    A["date"] = A.session_idx.map(lambda d: f"d{d:02d}")
    A = cc.add_x2(A); A["x3"] = A.mean_r; A["cfg_change"] = 0
    return A


def _selftest():
    # 1. hand calculation: 5 setups, alarm of S0 at day 20. Past levels differ so the 3 nearest controls are known.
    rows = []
    lvl = {"S0": 0.0, "S1": 0.02, "S2": -0.03, "S3": 0.05, "S4": 0.60}
    fut = {"S0": -0.5, "S1": 0.1, "S2": 0.2, "S3": 0.3, "S4": 9.0}
    for s in lvl:
        for d in range(31):
            rows.append((s, d, lvl[s] if d <= 20 else fut[s], 2, "long", s, 0))
    A = pd.DataFrame(rows, columns=["series", "session_idx", "mean_r", "n_lots", "side", "copy_of", "graveyard"])
    A["x2"] = A.mean_r
    P = Panel(A, A, 40)
    blk = dict(fire_lo=0, fire_hi=34, last=39)
    on = pd.DataFrame(dict(setup=["S0", "S0", "S0"], fire_idx=[20, 25, 31]))
    res, det = g_stat(P, on, blk, detail=True)
    # F(S0) = -0.5 (10 sessions 21..30); controls S1, S2, S3 (nearest past avg; S4 is 0.6 away): mean 0.2 -> gap -0.7
    assert abs(res["G"] - (-0.7)) < 1e-12 and res["alarms"] == 1 and res["fire_dates"] == 1, res
    assert res["repeats"] == 1 and res["no_outcome"] == 1, res      # day 25 = repeat; day 31 = new alarm, no sessions ahead
    assert det[0]["controls"] == "S1|S2|S3"
    # a control with its own onset in the 10 sessions up to d is not used
    on2 = pd.DataFrame(dict(setup=["S0", "S1"], fire_idx=[20, 15]))
    r2 = g_stat(P, on2, blk)       # date 15: S1 scored; date 20: S0 with controls S2, S3, S4 -> -0.5 - 9.5/3
    assert abs(r2["G"] - np.mean([lvl["S1"] * 5 / 10 + 0.1 * 5 / 10 - np.mean([(lvl[k] * 5 + fut[k] * 5) / 10 for k in ("S0", "S2", "S3")]),
                                   -0.5 - (0.2 + 0.3 + 9.0) / 3])) < 1e-9, r2
    # >= 3 active sessions needed
    assert np.isnan(fwd(P.J, 28, 39)[0][0]) and abs(fwd(P.J, 27, 39)[0][0] + 0.5) < 1e-12
    assert day_t([1, 2, 3]) == 2 / (1 / math.sqrt(3)) and day_t([1, 2]) == 0.0
    # world permutation: column move agrees with c_alarms.posmap
    import c_alarms as ca
    for b, nd in (("RDEV", 40), ("HOLDOUT", 60)):
        src = source_cols(b, 7, nd); pos = ca.posmap(b, 7, nd)
        assert np.array_equal(pos[src], np.arange(nd)) and (b == "RDEV" or np.array_equal(src[:43], np.arange(43)))
    # 2. end to end on a made-up panel, BOTH blocks (no real HOLDOUT row is read): toy thresholds
    thr = {"X1": {"B-ROLL10": {"a10": 2.2}, "B-ROLLZ10": {"a10": 2.6}}, "X2": {"B-ROLL10": {"a10": 2.2}, "B-ROLLZ10": {"a10": 2.6}}}
    plan = [(st, c, "a10") for st in ("X1", "X2") for c in ("B-ROLL10", "B-ROLLZ10")]
    for block, nd, nw in (("RDEV", 40, 40), ("HOLDOUT", 60, 40)):
        BLOCKS[block]["nworlds"] = nw
        # null panel, and a panel where 12 setups drop by 1.2R from day 50 (HOLDOUT) / day 25 (RDEV)
        for drop, name in ((None, "null"), ((12, 50 if block == "HOLDOUT" else 25, 1.2), "drop")):
            A = _fake(drop=drop, ndays=nd)
            real = ca.panel_onsets(A, thr, plan, [0], block, nd)
            perm = ca.panel_onsets(A, thr, plan, list(range(1, nw + 1)), block, nd, min_fire=0 if block == "RDEV" else 43)
            perm["block"] = block
            out, det = evaluate(A, A, real, perm, block, quiet=True)
            r = [o for o in out if o["config"] == "B-ROLLZ10" and o["series_type"] == "X1"][0]
            print(f"  selftest {block} {name}: alarms {r['alarms']}, G {r['G']:+.3f}, p {r['placebo_p']:.3f}, placebo G mean {r['placebo_G_mean']:+.3f}")
            if name == "drop" and block == "HOLDOUT":
                assert r["alarms"] >= 6 and r["G"] < -0.5, r
            if name == "null":
                assert abs(r["G"]) < 0.5
    print("forward_test self-test OK")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--block", choices=["RDEV", "HOLDOUT"]); ap.add_argument("--analyst", default="C")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        _selftest()
    else:
        run(a.block, a.analyst)
