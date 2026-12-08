"""OV-04 Who does the Compass gate hurt? + remedy R1 (PREREG_B.md). Research only. Educational only - not financial advice.

    python -I ov04.py <this repo root> [<code dir> <tx.pkl>]   # the optional pair adds the OV-03 $100k books under R1
Basis: research/forward/compass_gate/forward.csv (frozen rule's own per-trade log, RULE.md section 4 R)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(sys.argv[1])
GATE = REPO / "research/forward/compass_gate"
OUT = REPO / "research/overnight_1207/ov04_gate_hurts"
FWD0, SEEN0, HALF = "2026-11-20", "2026-11-06", {"2026-11-27"}


def rnd(v, nd=3):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return round(f, nd) if np.isfinite(f) else None


def tday(x):
    x = pd.Series(x, dtype=float)
    return rnd(x.mean() / x.std(ddof=1) * np.sqrt(len(x)), 2) if len(x) > 2 and x.std(ddof=1) > 0 else None


f = pd.read_csv(GATE / "forward.csv")
dd = pd.read_csv(GATE / "days.csv")
done = set(dd[dd.status.str.startswith("done")].date) - HALF
f = f[f.date.isin(done) & f.blocked.isin([0, 1]) & f.R.notna()].copy()
f["blocked"] = f.blocked.astype(int)
f["sideL"] = np.where(f.side > 0, "long", "short")
fw = f[f.date >= FWD0].copy()
sess = sorted(fw.date.unique())
b = fw[fw.blocked == 1]

# ---------------------------------------------------------------- part A: per family
fam = b.groupby("family").R.agg(["count", "mean", "sum"])
fam["dR"] = -fam["sum"]
worse = fam[fam.dR < 0].sort_values("dR")
better = fam[fam.dR > 0]


def fam_row(name):
    g = b[b.family == name]
    per = g.groupby("date").R.sum()
    return {"family": name, "blocked": int(len(g)), "blocked_avg_r": rnd(g.R.mean()), "dR": rnd(-g.R.sum(), 2),
            "shorts": int((g.side < 0).sum()), "longs": int((g.side > 0).sum()),
            "gate_UP": int((g.gate_side == "UP").sum()), "gate_DOWN": int((g.gate_side == "DOWN").sum()),
            "sessions": int(per.size), "setups": sorted(g.setup.unique().tolist())[:6]}


worse_rows = [fam_row(x) for x in worse.index]
setup_d = -b.groupby(["account", "setup"]).R.sum()
cuts = {}
_ws = set(setup_d[setup_d < 0].index)
_wb = b[[(a, s) in _ws for a, s in zip(b.account, b.setup)]].assign(sideL=lambda x: np.where(x.side > 0, "long", "short"))
cuts["worse_setups_by_session"] = _wb.groupby("date").R.sum().round(1).to_dict()
cuts["worse_setups_gate_x_side"] = _wb.groupby(["gate_side", "sideL"]).R.agg(["count", "mean", "sum"]).round(2) \
    .reset_index().to_dict("records")
cuts["worse_setups_by_hour"] = _wb.groupby(_wb.entry_et.str[:2]).R.agg(["count", "mean", "sum"]).round(2) \
    .reset_index().to_dict("records")
bb = b.assign(group=np.where(b.family.isin(worse.index), "worse_families", "other_families"))
gs = bb.gate_since.str.split(":", expand=True).astype(float)
et = bb.entry_et.str.split(":", expand=True).astype(float)
bb["min_since_gate"] = pd.cut((et[0] * 60 + et[1]) - (gs[0] * 60 + gs[1]), [-1, 30, 90, 180, 500]).astype(str)
bb["hour"] = bb.entry_et.str[:2]
bb["fresh"] = np.where(bb.w60_at_entry.str.endswith("confirmed"), "confirmed_at_entry", "faded_at_entry")
for c in ["sideL", "inst_class", "gate_side", "fresh", "min_since_gate", "hour"]:
    g = bb.groupby(["group", c]).R.agg(["count", "mean", "sum"]).round(3).reset_index()
    cuts[c] = g.to_dict("records")
cuts["gate_side_x_side_all"] = bb.groupby(["gate_side", "sideL"]).R.agg(["count", "mean", "sum"]).round(3).reset_index() \
    .to_dict("records")

# ---------------------------------------------------------------- part B: remedy R1 (walk-forward family exemption)
allb = f[f.blocked == 1]
exempt_by_day = {}
for d in sess:
    prior = allb[allb.date < d]
    ex = []
    for fm, g in prior.groupby("family"):
        if len(g) < 20:
            continue
        per = g.groupby("date").R.sum()
        best = per.idxmax()
        rest = g[g.date != best]
        if g.R.mean() > 0 and len(rest) and rest.R.mean() > 0:
            ex.append(fm)
    exempt_by_day[d] = sorted(ex)
fw["r1_blocked"] = [int(bl == 1 and fm not in exempt_by_day.get(d, [])) for bl, fm, d in
                    zip(fw.blocked, fw.family, fw.date)]
unb = fw[(fw.blocked == 1) & (fw.r1_blocked == 0)]           # trades R1 lets back in
d_sess = unb.groupby("date").R.sum().reindex(sess).fillna(0.0)  # R1 gated - R0 gated per session
fam_eff = unb.groupby("family").R.sum()
setup_eff = unb.groupby(["account", "setup"]).R.sum()
prim = fw[fw.account == "primary"]
r1 = {"exempt_by_day": exempt_by_day, "trades_let_back": int(len(unb)), "their_avg_r": rnd(unb.R.mean()),
      "dR_total_vs_frozen_gate": rnd(d_sess.sum(), 1), "day_t": tday(d_sess),
      "best_day_share": rnd(d_sess.max() / d_sess.sum(), 2) if d_sess.sum() > 0 else None,
      "per_session": {k: rnd(v, 1) for k, v in d_sess.items()},
      "families_improve": int((fam_eff > 0).sum()), "families_worsen": int((fam_eff < 0).sum()),
      "families_improve_R": rnd(fam_eff[fam_eff > 0].sum(), 1), "families_worsen_R": rnd(fam_eff[fam_eff < 0].sum(), 1),
      "by_family": {k: rnd(v, 2) for k, v in fam_eff.sort_values().items()},
      "setups_improve": int((setup_eff > 0).sum()), "setups_worsen": int((setup_eff < 0).sum()),
      "setups_improve_R": rnd(setup_eff[setup_eff > 0].sum(), 1), "setups_worsen_R": rnd(setup_eff[setup_eff < 0].sum(), 1),
      "worse_families_fixed": {x: rnd(fam_eff.get(x, 0.0), 2) for x in worse.index},
      "pooled": {"ungated": rnd(fw.R.sum(), 1), "frozen_gate": rnd(fw[fw.blocked == 0].R.sum(), 1),
                 "r1_gate": rnd(fw[fw.r1_blocked == 0].R.sum(), 1)},
      "primary_testing_h": {"ungated": rnd(prim.R.sum(), 1), "frozen_gate": rnd(prim[prim.blocked == 0].R.sum(), 1),
                            "r1_gate": rnd(prim[prim.r1_blocked == 0].R.sum(), 1)}}

res = {"window": f"{sess[0]}..{sess[-1]} ({len(sess)} sessions, Live, forward.csv basis)",
       "blocked": int(len(b)), "blocked_avg_r": rnd(b.R.mean()), "families_better": int(len(better)),
       "families_worse": int(len(worse)), "better_saved_R": rnd(better.dR.sum(), 1), "worse_lost_R": rnd(worse.dR.sum(), 1),
       "setups_better": int((setup_d > 0).sum()), "setups_worse": int((setup_d < 0).sum()),
       "setups_worse_lost_R": rnd(setup_d[setup_d < 0].sum(), 1), "setups_better_saved_R": rnd(setup_d[setup_d > 0].sum(), 1),
       "worst_setups": {f"{a}|{s}": rnd(v, 2) for (a, s), v in setup_d.sort_values().head(12).items()},
       "worse_families": worse_rows, "cuts": cuts, "remedy_R1": r1}

# optional: R1 on the OV-03 $100k books (same engine)
if len(sys.argv) > 3:
    CODE, TX = Path(sys.argv[2]), Path(sys.argv[3])
    sys.path.insert(0, str(CODE))
    from mcf.report import c20 as C20  # noqa: E402
    from mcf.report import primary_candidates as PC  # noqa: E402
    tx = pd.read_pickle(TX)
    tx["date"] = tx["date"].astype(str).str[:10]
    lots = C20.lots_frame(tx)
    lots = lots[lots["account"] != PC.GRAVEYARD].reset_index(drop=True)
    t = tx[(tx["account"].astype(str) != PC.GRAVEYARD) & tx["date"].isin(sess)].copy()
    t["et"] = pd.to_datetime(t["entry_time"].astype(str).str[:19], errors="coerce")
    t["xt"] = pd.to_datetime(t["exit_time"].astype(str).str[:19], errors="coerce")
    t["rps"] = (t["entry"].astype(float) - t["stop"].astype(float)).abs()
    t = t[t["et"].notna() & t["xt"].notna() & (t["rps"] > 0) & t["r"].notna()].copy()
    t["week"] = PC._week(t["date"])
    etn = pd.to_datetime(t["entry_time"].astype(str).str[:16]).dt.tz_localize("UTC").dt.tz_convert("America/New_York")
    t["k"] = t["strategy"] + "|" + t["symbol"] + "|" + t["date"] + "|" + etn.dt.strftime("%H:%M")
    fw["k"] = fw.setup + "|" + fw.symbol + "|" + fw.date + "|" + fw.entry_et.str[:5]
    kb = fw.groupby("k")[["blocked", "r1_blocked"]].max()
    t = t.join(kb, on="k")
    assert t["blocked"].notna().all()
    picks = {wk: list(PC._wf_proven(lots, wk).index) for wk in sorted(t["week"].unique())}
    books = {}
    for key, n in (("all", None), ("top10", 10), ("top5", 5)):
        bk = t if n is None else t[[s in picks.get(w, [])[:n] for s, w in zip(t["strategy"], t["week"])]]
        books[key] = {}
        for g, col in (("ungated", None), ("frozen_gate", "blocked"), ("r1_gate", "r1_blocked")):
            x = bk if col is None else bk[bk[col] == 0]
            s = PC._sim_book(x, 1.0)
            books[key][g] = {"trades": int(len(x)), "R": rnd(x["r"].sum(), 1), "r_per_trade": rnd(x["r"].mean()),
                             "final_1pct": s.get("final"), "max_dd_pct": s.get("max_dd_pct"),
                             "green_sessions": s.get("green_sessions"), "sessions": s.get("sessions")}
    res["remedy_R1"]["books_1pct"] = books

(OUT / "ov04_raw.json").write_text(json.dumps(res, indent=1, default=str))
print(json.dumps({k: v for k, v in res.items() if k != "cuts"}, indent=1, default=str)[:9000])
print("Educational only - not financial advice.")
