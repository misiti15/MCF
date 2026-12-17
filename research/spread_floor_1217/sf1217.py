"""SPREAD-FLOOR 12-17: check (d), out-of-sample look 12-14..12-16 and skeptic pass (research only; no config change).

Reads COPIES of the account journals (one .db per data branch, named like the branch: mcf-data.db, mcf-data-testing.db,
...) from the directory given as argv[1]. Same lot definition as research/forward/paired_card/card.py: live lots
(run kind paper/live), R = pnl_adj / $ risk (live paper fills + LR8 add-ons and fees; on/after 11-12 this IS the LR8
basis of mcf.costs.cost_r_lr8), base = lots a -2R CLOSED per-setup latch would not have skipped, F6 / F8 = stop under
6 / 8 quoted spreads at the decision-time quote (the lot's `spreadfloor_shadow` tag).
Locked block never read (fwdlib.assert_open). Educational only - not financial advice.

    python research/spread_floor_1217/sf1217.py <journal dir> [--out research/spread_floor_1217]
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / "forward"))
sys.path.insert(0, str(HERE.parents[0] / "forward" / "paired_card"))
import fwdlib as F  # noqa: E402
from card import closed_latch_mask  # noqa: E402

W1 = ("2026-11-30", "2026-12-11")      # the PAIRED-CARD window (pre-registered, scored 12-11)
W2 = ("2026-12-14", "2026-12-16")      # out-of-sample look, scored once here
FLOORS = {"F6": 6.0, "F8": 8.0}
# bench = stopfloor_1127 live leg (research/stopfloor_1127/live.json skip.L-k6 / L-k8; non-Graveyard, 31 sessions
# 10-14..11-25, R = decision-basis gross minus realized cost)
BENCH = {"F6": dict(skipped=-0.3103, kept=-0.1807, tot=751.52, days=31, rnd_mean=502.89, n_skip=2422, n_all=20974),
         "F8": dict(skipped=-0.2884, kept=-0.1696, tot=1329.68, days=31, rnd_mean=940.65, n_skip=4610, n_all=20974)}


def meta_tag(m) -> dict:
    try:
        j = json.loads(str(m).split(";")[0]) if m else {}
        return j if isinstance(j, dict) else {}
    except (ValueError, TypeError):
        return {}


def load(jdir: Path) -> pd.DataFrame:
    out = []
    for acct, br in F.BRANCHES.items():
        p = jdir / f"{br}.db"
        if not p.exists():
            continue
        c = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
        t = pd.read_sql("SELECT t.id, t.symbol, t.strategy, t.side, t.date, t.entry_time, t.exit_time, t.entry, t.stop, "
                        "t.exit, t.exit_reason, t.shares, t.pnl, t.pnl_adj, t.meta FROM trades t JOIN runs r "
                        f"ON r.id = t.run_id WHERE r.kind IN {F.LIVE_KINDS} AND t.date >= ?", c, params=(W1[0],))
        c.close()
        t = t[~t.strategy.astype(str).str.startswith("BASE1:")]
        t["acct"] = acct
        out.append(t)
    t = pd.concat(out, ignore_index=True)
    t["date"] = t.date.astype(str).str[:10]
    for d in t.date.unique():
        F.assert_open(d)
    t["risk_usd"] = (t.entry - t.stop).abs() * t.shares.abs()
    ok = t.exit_time.notna() & (t.risk_usd > 0)
    pnl = t.pnl_adj.where(t.pnl_adj.notna(), t.pnl)
    t["R"] = np.where(ok, pnl / t.risk_usd.replace(0, np.nan), np.nan)
    t["gross_r"] = np.where(ok, t.pnl / t.risk_usd.replace(0, np.nan), np.nan)      # paper fills, before LR8 add-ons
    t["addon_r"] = t.gross_r - t.R                                                   # LR8 modelled add-ons + fees
    t["em"] = F._minutes(t.entry_time)
    t["xm"] = F._minutes(t.exit_time)
    tags = t.meta.map(meta_tag)
    sf = tags.map(lambda j: j.get("spreadfloor_shadow") or {})
    t["stop_spreads"] = sf.map(lambda s: s.get("stop_spreads")).astype(float)
    t["spread_bps"] = sf.map(lambda s: s.get("spread_bps")).astype(float)
    t["spread_c"] = sf.map(lambda s: s.get("spread_c")).astype(float)
    t["stop_c"] = sf.map(lambda s: s.get("stop_c")).astype(float)
    t["has_quote"] = sf.map(lambda s: bool(s.get("quote")))
    t["stop_cost_r"] = tags.map(lambda j: j.get("stop_cost_r")).astype(float)
    t["q_bid"] = tags.map(lambda j: j.get("bid")).astype(float)
    t["q_ask"] = tags.map(lambda j: j.get("ask")).astype(float)
    t = t.drop(columns=["meta"])
    parts = []
    for (_, _), g in t.groupby(["acct", "date"]):
        g = g.sort_values(["em", "id"]).copy()
        g["closed_latch"] = closed_latch_mask(g)
        parts.append(g)
    x = pd.concat(parts)
    for k, f in FLOORS.items():
        x[k] = ~x.closed_latch & (x.stop_spreads < f)
    return x.reset_index(drop=True)


def boot_diff(y: pd.DataFrame, k: str, draws=4000, seed=1217) -> tuple[float, float]:
    """per-lot skipped-minus-kept mean R and its day-clustered (bootstrap over sessions) SE."""
    rng = np.random.default_rng(seed)
    days = sorted(y.date.unique())
    g = {d: (y.R[(y.date == d) & y[k]].to_numpy(), y.R[(y.date == d) & ~y[k]].to_numpy()) for d in days}
    est = y.R[y[k]].mean() - y.R[~y[k]].mean()
    bs = []
    for _ in range(draws):
        pick = rng.choice(days, len(days), replace=True)
        s = np.concatenate([g[d][0] for d in pick])
        u = np.concatenate([g[d][1] for d in pick])
        if len(s) and len(u):
            bs.append(s.mean() - u.mean())
    return float(est), float(np.std(bs, ddof=1))


def score(x: pd.DataFrame, win, k: str, draws=2000) -> dict:
    y = x[(x.date >= win[0]) & (x.date <= win[1]) & x.R.notna() & ~x.closed_latch].reset_index(drop=True)
    ses = sorted(y.date.unique())
    m = y[k].to_numpy(bool)
    dR = pd.Series(np.where(m, -y.R, 0.0))
    per_day = dR.groupby(y.date).sum().reindex(ses, fill_value=0.0)
    sims = F.random_skip(y, m, by=("date", "side"), draws=draws)
    ps = dR.groupby(y.strategy).sum()
    aff = ps[ps != 0]
    t = F.tstat(per_day) if len(ses) > 1 else float("nan")
    obd = F.one_big_day(per_day)
    est, se = boot_diff(y, k) if len(ses) > 1 else (y.R[m].mean() - y.R[~m].mean(), float("nan"))
    top30 = set(F_TOP30)
    a30 = aff[aff.index.isin(top30)]
    return dict(
        sessions=len(ses), lots=int(len(y)), quoted_share=round(float(y.has_quote.mean()), 3), n=int(m.sum()),
        share=round(float(m.mean()), 3), skipped_R=round(float(y.R[m].sum()), 1), dR=round(float(dR.sum()), 1),
        dR_per_day=round(float(per_day.mean()), 2),
        se_day=round(float(per_day.std(ddof=1) / np.sqrt(len(per_day))), 2) if len(ses) > 1 else None,
        t_day=round(t, 2) if t == t else None, per_day={d: round(float(v), 1) for d, v in per_day.items()},
        skipped_avgR=round(float(y.R[m].mean()), 4), kept_avgR=round(float(y.R[~m].mean()), 4),
        diff_per_lot=round(est, 4), diff_se=round(se, 4) if se == se else None,
        skipped_gross=round(float(y.gross_r[m].mean()), 4), kept_gross=round(float(y.gross_r[~m].mean()), 4),
        skipped_addon=round(float(y.addon_r[m].mean()), 4), kept_addon=round(float(y.addon_r[~m].mean()), 4),
        skipped_stop_cost_r=round(float(y.stop_cost_r[m].median()), 3) if y.stop_cost_r[m].notna().any() else None,
        kept_stop_cost_r=round(float(y.stop_cost_r[~m].median()), 3) if y.stop_cost_r[~m].notna().any() else None,
        rnd_mean=round(float(sims.mean()), 1), rnd_pct=round(float((sims < dR.sum()).mean() * 100), 1),
        excess_over_random=round(float(dR.sum() - sims.mean()), 1), **obd,
        affected_setups=int(len(aff)), improve=int((aff > 0).sum()), worsen=int((aff < 0).sum()),
        improve_R=round(float(aff[aff > 0].sum()), 1), worsen_R=round(float(aff[aff < 0].sum()), 1),
        improve_share=round(float((aff > 0).mean()), 3) if len(aff) else None,
        worst5=[[s, round(float(v), 2)] for s, v in aff.sort_values().head(5).items()],
        best5=[[s, round(float(v), 2)] for s, v in aff.sort_values(ascending=False).head(5).items()],
        top30_affected=int(len(a30)), top30_improve=int((a30 > 0).sum()), top30_worsen=int((a30 < 0).sum()),
        top30_dR=round(float(a30.sum()), 1), top30_list=[[s, round(float(v), 2)] for s, v in a30.sort_values().items()],
        testing_h=dict(lots=int((y.acct == "primary").sum()), n=int((m & (y.acct == "primary")).sum()),
                       dR=round(float(dR[y.acct == "primary"].sum()), 2)),
        by_acct={a: round(float(dR[y.acct == a].sum()), 1) for a in sorted(y.acct.unique())},
    )


F_TOP30: list[str] = []


def main():
    import yaml
    jdir = Path(sys.argv[1])
    outdir = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else HERE
    cfg = yaml.safe_load((HERE.parents[1] / "config" / "default.yaml").read_text())
    F_TOP30.extend(cfg["arena_priority"]["setups"])
    x = load(jdir)
    res = {"note": "Educational only - not financial advice", "engine": "Live (paper journals), R = pnl_adj / $ risk, LR8 basis",
           "windows": {"W1_card": W1, "W2_oos": W2, "W12_all": (W1[0], W2[1])}}
    pops = {"nonGY": x[x.acct != "graveyard"], "allGY": x}
    for pop, xx in pops.items():
        for wn, w in (("W1_card", W1), ("W2_oos", W2), ("W12_all", (W1[0], W2[1]))):
            for k in FLOORS:
                res.setdefault(pop, {}).setdefault(wn, {})[k] = score(xx, w, k)
    # check (d): effect within 2 SE of the bench estimate (stopfloor_1127 live leg), three readings
    d = {}
    for k, b in BENCH.items():
        s = res["nonGY"]["W1_card"][k]
        bdiff = b["skipped"] - b["kept"]
        bday = b["tot"] / b["days"]
        bexc = (b["tot"] - b["rnd_mean"]) / b["days"]
        fexc_day = s["excess_over_random"] / s["sessions"]
        d[k] = dict(
            per_lot=dict(bench=round(bdiff, 4), forward=s["diff_per_lot"], se=s["diff_se"],
                         z=round((s["diff_per_lot"] - bdiff) / s["diff_se"], 2),
                         within_2se=abs(s["diff_per_lot"] - bdiff) <= 2 * s["diff_se"]),
            R_per_day=dict(bench=round(bday, 2), forward=s["dR_per_day"], se=s["se_day"],
                           z=round((s["dR_per_day"] - bday) / s["se_day"], 2),
                           within_2se=abs(s["dR_per_day"] - bday) <= 2 * s["se_day"],
                           bench_lots_per_day=round(b["n_all"] / b["days"]), forward_lots_per_day=round(s["lots"] / s["sessions"])),
            excess_over_random_per_day=dict(bench=round(bexc, 2), forward=round(fexc_day, 2),
                                            se=s["se_day"], z=round((fexc_day - bexc) / s["se_day"], 2),
                                            within_2se=abs(fexc_day - bexc) <= 2 * s["se_day"]),
            share=dict(bench=round(b["n_skip"] / b["n_all"], 3), forward=s["share"]))
    res["check_d"] = d
    # look-ahead / timing audit: the tag's quote must be the decision quote the realism gate used (same bid / ask)
    q = x[x.has_quote & x.q_bid.notna()]
    sp = (q.q_ask - q.q_bid) * 100
    res["timing_audit"] = dict(lots_with_tag=int(x.has_quote.sum()), lots_with_gate_quote=int(len(q)),
                               tag_spread_equals_gate_spread=round(float((abs(sp - q.spread_c) < 0.011).mean()), 4),
                               no_tag_share=round(float((~x.has_quote).mean()), 4))
    # bins of stop width in spreads (non-GY, whole window): where the loss sits, paper fills vs LR8 add-ons
    y = pops["nonGY"]
    y = y[y.R.notna() & ~y.closed_latch]
    bins = pd.cut(y.stop_spreads, [0, 4, 6, 8, 12, 20, 1e9], right=False)
    res["bins_nonGY_W12"] = {str(b): dict(n=int(len(g)), R=round(float(g.R.mean()), 4), gross=round(float(g.gross_r.mean()), 4),
                                          addon=round(float(g.addon_r.mean()), 4))
                             for b, g in y.groupby(bins, observed=True)}
    (outdir / "results.json").write_text(json.dumps(res, indent=1, default=str))
    keep = ["date", "acct", "id", "strategy", "symbol", "side", "R", "gross_r", "addon_r", "stop_spreads", "spread_bps",
            "stop_c", "closed_latch", "F6", "F8"]
    x[keep].to_csv(outdir / "lots.csv.gz", index=False)
    print(json.dumps({k: res[k] for k in ("check_d", "timing_audit")}, indent=1, default=str))
    print("Educational only - not financial advice.")


if __name__ == "__main__":
    main()
