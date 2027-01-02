"""WK-09 item 4: the -2R per-setup stop, 20-session readout (HALT-SCALE-1202, sessions 2026-12-03 .. 2026-12-31), in
the Remedies format (per setup better / worse, w/o best day, day t, one-day caveat on every line). Report only.

Two sources, never mixed in one number:
  A. WHAT-IF (journal run kind 'whatif', engine R = r_multiple; not Live): signals skipped with the reason
     "setup daily loss limit" / "setup daily loss limit (open)". Corrected what-if = mcf.report.c3score.whatif_corrected
     per account (first signal per name-day, 0.05R haircut; rule: raw what-if sums are never quoted alone).
     Effect of the stop = -(what-if R of what it blocked): positive = the stop SAVED R (better), negative = it cost R.
  B. LIVE (journal run kind paper/live, LR8 R after costs): setup-days that closed below -2R and how far past the line
     (overshoot = day R + 2, the part the stop did not prevent; the PILE-SHADOW question).
Main scope = every account except the Graveyard (its totals are shown on one separate line).
No simulator: second-order effects (slots freed, later signals) are not modelled.
    python latch_readout.py <live.parquet> <whatif.parquet> <outdir>      (cwd / PYTHONPATH = a checkout with mcf/)
Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from mcf.analytics.robust import day_t
from mcf.report.c3score import HAIRCUT_R
import classes as C

A, B = "2026-12-03", "2026-12-31"
L = pd.read_parquet(sys.argv[1]); Wt = pd.read_parquet(sys.argv[2]); O = Path(sys.argv[3]); O.mkdir(parents=True, exist_ok=True)
L = L[(L.date >= A) & (L.date <= B)]
SESS = sorted(L.date.unique())
w = Wt[(Wt.date >= A) & (Wt.date <= B) & Wt.why.str.startswith("setup daily loss limit")].copy()
w["R"] = pd.to_numeric(w.r_multiple, errors="coerce")
w = w[w.R.notna()]
w["open_rule"] = w.why.str.contains(r"\(open\)")
raw = w.copy()
# corrected what-if, exactly c3score.whatif_corrected's steps, kept per row: first signal per account-name-day, haircut
c = w.sort_values(["entry_time", "signal_time"]).drop_duplicates(["acct", "symbol", "date"], keep="first").copy()
c["R"] = c.R - HAIRCUT_R
c["eff"] = -c.R                                   # + = the stop saved R


def line(x, col="eff"):
    d = x.groupby("date")[col].sum().reindex(SESS).fillna(0.0)          # all 20 sessions (0 on days it did not fire)
    tot, best = float(d.sum()), d.idxmax()
    fired = int((x.groupby("date").size() > 0).sum())
    share = float(d.max() / tot) if tot > 0 else None
    return dict(blocked=int(len(x)), days_fired=fired, effect_R=round(tot, 1), best_day=best, best_day_R=round(float(d.max()), 1),
                effect_wo_best=round(tot - float(d.max()), 1), effect_wo_top2=round(tot - float(d.nlargest(2).sum()), 1),
                day_t=round(day_t(d.values), 2), best_share=None if share is None else round(share, 2),
                one_day=("1 day: best day %s = %+.1fR of %+.1fR" % (best[5:], d.max(), tot)) if (tot <= 0 or share >= 0.5) and d.max() > 0
                else ("no saving day" if d.max() <= 0 else "best day %s = %.0f%% of the saving" % (best[5:], 100 * share)))


arena, gy = c[c.acct != "graveyard"], c[c.acct == "graveyard"]
tot = dict(window=f"{A}..{B}", sessions=len(SESS), source_A="What-if (journal run 2, engine R), corrected: first signal per "
           "account-name-day, 0.05R haircut", arena=line(arena), graveyard=line(gy),
           arena_raw=dict(blocked=int((raw.acct != "graveyard").sum()), whatif_R=round(float(raw[raw.acct != "graveyard"].R.sum()), 1)),
           arena_closed_rule=line(arena[~arena.open_rule]), arena_open_rule=line(arena[arena.open_rule]),
           by_side={("long" if s > 0 else "short"): line(x) for s, x in arena.groupby("side")})
pd_ = arena.groupby("date").eff.sum().reindex(SESS).fillna(0.0)
tot["arena_per_day"] = {d: round(float(v), 1) for d, v in pd_.items()}
tot["arena_days_saved"], tot["arena_days_cost"] = int((pd_ > 0).sum()), int((pd_ < 0).sum())

rows = []
for s, x in arena.groupby("strategy"):
    r = line(x); r.update(setup=s, family=C.family(s), side="long" if x.side.iloc[0] > 0 else "short",
                          accounts="/".join(sorted(x.acct.unique())))
    rows.append(r)
P = pd.DataFrame(rows).sort_values("effect_R", ascending=False)
P["verdict"] = np.where(P.effect_R > 0.5, "better", np.where(P.effect_R < -0.5, "worse", "flat"))
P["better_wo_best"] = P.effect_wo_best > 0
cols = ["setup", "family", "side", "accounts", "blocked", "days_fired", "effect_R", "effect_wo_best", "effect_wo_top2", "day_t",
        "verdict", "one_day"]
P[cols + ["best_day", "best_day_R", "best_share", "better_wo_best"]].to_csv(O / "latch_per_setup.csv", index=False)
F = pd.DataFrame([dict(family=f, setups=x.strategy.nunique(), **line(x)) for f, x in arena.groupby(arena.strategy.map(C.family))]
                 ).sort_values("effect_R", ascending=False)
F.to_csv(O / "latch_per_family.csv", index=False)
b, wv = P[P.verdict == "better"], P[P.verdict == "worse"]
tot["per_setup"] = dict(setups=int(len(P)), better=int(len(b)), better_R=round(float(b.effect_R.sum()), 1), worse=int(len(wv)),
                        worse_R=round(float(wv.effect_R.sum()), 1), flat=int((P.verdict == "flat").sum()),
                        worst=P.iloc[-1][["setup", "effect_R"]].to_dict(), best=P.iloc[0][["setup", "effect_R"]].to_dict(),
                        better_still_better_wo_best_day=int((b.effect_wo_best > 0).sum()),
                        day_t_ge_2=int((P.day_t >= 2).sum()), day_t_le_m2=int((P.day_t <= -2).sum()))
fb, fw = F[F.effect_R > 0.5], F[F.effect_R < -0.5]
tot["per_family"] = dict(families=int(len(F)), better=int(len(fb)), better_R=round(float(fb.effect_R.sum()), 1),
                         worse=int(len(fw)), worse_R=round(float(fw.effect_R.sum()), 1))

# B. Live: setup-days past the line
X = L[L.acct != "graveyard"]
sdy = X.groupby(["acct", "strategy", "date"]).R.agg(["sum", "size"]).reset_index()
sdy["over"] = (sdy["sum"] + 2).clip(upper=0)
bad = sdy[sdy["sum"] < -2]
od = bad.groupby("date").over.sum().reindex(SESS).fillna(0.0)
tot["live_overshoot"] = dict(source="Live, LR8 R after costs, non-Graveyard", setup_days=int(len(sdy)), below_m2=int(len(bad)),
                             below_m4=int((sdy["sum"] < -4).sum()), below_m6=int((sdy["sum"] < -6).sum()),
                             R_past_line=round(float(bad.over.sum()), 1), worst_day=od.idxmin(), worst_day_R=round(float(od.min()), 1),
                             R_past_line_wo_worst_day=round(float(bad.over.sum() - od.min()), 1),
                             median_over=round(float(bad.over.median()), 2), arena_live_total_R=round(float(X.R.sum()), 1),
                             per_day={d: round(float(v), 1) for d, v in od.items()})
ov = bad.groupby("strategy").agg(days=("over", "size"), R_past_line=("over", "sum"), worst=("sum", "min")).sort_values("R_past_line")
top = ov.iloc[0]
tot["live_overshoot"]["setups_with_overshoot"] = int(len(ov))
tot["live_overshoot"]["top_setup"] = dict(setup=ov.index[0], days=int(top.days), R_past_line=round(float(top.R_past_line), 1))
tot["live_overshoot"]["top5_share"] = round(float(ov.R_past_line.head(5).sum() / ov.R_past_line.sum()), 2)
ov.round(2).to_csv(O / "live_overshoot_per_setup.csv")
(O / "latch_readout.json").write_text(json.dumps(tot, indent=1, default=str))
print(json.dumps(tot, indent=1, default=str)); print(P[cols].head(12).to_string()); print(P[cols].tail(12).to_string())
print(F.head(30).to_string()); print(ov.head(8))
