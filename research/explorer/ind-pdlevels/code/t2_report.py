"""I16 T2 write-up: builds results/T2.md from the files t2_score.py / t2_forward.py / `t2.py parity` wrote (no number is typed by hand; nothing is scored here).
usage: t2_report.py     env RES (default ../results), FITLOG (optional: text appended under "Run notes")
Works on a partial run: it prints the months covered and marks every table "PARTIAL" until all 16 months are in. Educational only - not financial advice."""
import json, os
from pathlib import Path
import pandas as pd
RES = Path(os.environ.get("RES", Path(__file__).parents[1] / "results"))
f4 = lambda x: "n/a" if pd.isna(x) else f"{x:+.4f}%"


def main():
    S = json.load(open(RES / "t2_summary.json")); R = pd.read_csv(RES / "t2_paired.csv"); M = pd.read_csv(RES / "t2_months.csv"); H = pd.read_csv(RES / "t2_hits.csv"); G = pd.read_csv(RES / "t2_hit_gaps.csv"); SP = pd.read_csv(RES / "t2_splits.csv") if (RES / "t2_splits.csv").stat().st_size > 5 else pd.DataFrame()
    nm = S["months_scored"]; part = nm < 16; o = ["Educational only — not financial advice", "", "# I16 Test 2: prior-day / round-number readings on top of Hunch v2", ""]
    o += [f"**Source: 2-year backtest bars** (the I16 pack, 200 Hunch names, next-3-minute-bar label, a v2-like model refitted per month on 1.0M training rows, seed 0). Scripts: `code/t2.py`, `code/t2_score.py`, `code/t2_forward.py`, `code/t2_report.py`. Report only: nothing here changes Hunch, a setup or a rule.", ""]
    o += [f"**Months covered: {nm} of 16** ({S['months'][0]}..{S['months'][-1]})." + (f" **PARTIAL RUN**: not yet fitted: {', '.join(S['months_not_fitted'])}. Nothing below is extrapolated to the missing months; no verdict can be read from a partial table." if part else " All 16 folds are in."), f"Versions scored: {', '.join(S['versions'])}." + (f" Not scored (files missing): {', '.join(S['missing'])}." if S["missing"] else ""), ""]
    o += ["Skill = how much smaller the squared error (Brier) is, in percent; + = the first version guesses better. CIs are day-clustered.", ""]
    q = R[R.label == "M1"]; mp, mpl = S["months_positive"], S["months_positive_logloss"]
    o += ["## Paired comparisons" + (" (PARTIAL)" if part else ""), "", "| Comparison | Role | Brier skill | 95% CI | 97.5% CI | t (day) | t (day+ticker) | Without best day | Without top 2 days | Best day's share | Log-loss skill | Months positive | Rows | Sessions |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in q[q.role.isin(["primary", "control", "level"])].iterrows():
        k = f"{r.cmp} | M1"; o.append(f"| {r.cmp} | {r.role} | {f4(r.brier_skill)} | {f4(r.brier_lo)} to {f4(r.brier_hi)} | {f4(r.brier_lo975)} to {f4(r.brier_hi975)} | {r.brier_t:+.2f} | {r.brier_t_day_ticker:+.2f} | {f4(r.brier_wo_best_day)} | {f4(r.brier_wo_top2_days)} | {'n/a' if pd.isna(r.brier_best_day_share) else f'{100 * r.brier_best_day_share:.1f}%'} | {f4(r.logloss_skill)} | {mp.get(k, 'n/a')} (log-loss {mpl.get(k, 'n/a')}) | {int(r.n):,} | {int(r.days)} |")
    o += ["", "\"level\" rows = each version against the per-fold base rate (for scale). " + S["reference"], ""]
    o += ["**Primary 95% CI above 0?** " + "; ".join(f"{k}: {'YES' if v else 'no'}" for k, v in S["primary_ci_above_0"].items()) + ".", f"**Bounce versions:** {S['bounce_versions']}."]
    if "placebo_rule" in S: o += [f"**Placebo line:** {S['placebo_rule']}."]
    o += [""]
    b = R[R.label != "M1"]; b = b[~b.label.str.startswith("M1")]
    if len(b):
        o += ["## Bounce check (first-minute label: the next bar's move after its first minute)", "", "| Comparison | Brier skill | 95% CI | t | Log-loss skill | Months positive |", "|---|---|---|---|---|---|"]
        for _, r in b.iterrows(): o.append(f"| {r.cmp} | {f4(r.brier_skill)} | {f4(r.brier_lo)} to {f4(r.brier_hi)} | {r.brier_t:+.2f} | {f4(r.logloss_skill)} | {mp.get(f'{r.cmp} | {r.label}', 'n/a')} |")
        o += [""]
    P = M[M.label == "M1"].pivot(index="month", columns="cmp", values="brier_skill"); cols = [c for c in ["PLUS over FULL", "FULL over NOLEV", "PLUS over PLACEBO", "PLACEBO over FULL", "FULL over base rate"] if c in P.columns]
    o += ["## Per month (Brier skill)" + (" (PARTIAL)" if part else ""), "", "| Month | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)] + [f"| {m} | " + " | ".join(f4(P.loc[m, c]) for c in cols) + " |" for m in P.index] + [""]
    o += ["## Hit rates (all rows and each version's 40 most confident guesses per bar)", "", "| Version | Subset | Rows | Hit rate | Always-majority side | Edge over majority (pp) | t | Edge without best day |", "|---|---|---|---|---|---|---|---|"]
    for _, r in H[H.split == "all"].iterrows(): o.append(f"| {r.version} | {r.subset} | {int(r.n):,} | {r.hit:.2f}% | {r.majority:.2f}% | {r.edge_pp:+.2f} | {r.edge_t:+.2f} | {r.edge_wo_best_day:+.2f} |")
    o += ["", "Hit-rate gaps between versions (percentage points, day-clustered):", "", "| Gap | Subset | pp | SE | t | Without best day |", "|---|---|---|---|---|---|"] + [f"| {r.cmp} | {r.subset} | {r.pp:+.3f} | {r.se:.3f} | {r.t:+.2f} | {r.wo_best_day:+.3f} |" for _, r in G.iterrows()] + [""]
    if len(SP):
        o += ["## Splits of the primaries (described, no verdict)", "", "| Comparison | Split | Value | Brier skill | 95% CI | t (day+ticker) | Rows |", "|---|---|---|---|---|---|---|"] + [f"| {r.cmp} | {r.split} | {r.value} | {f4(r.brier_skill)} | {f4(r.brier_lo)} to {f4(r.brier_hi)} | {r.brier_t_day_ticker:+.2f} | {int(r.n):,} |" for _, r in SP.iterrows()] + ["", "Day type = SPY open-to-close thirds, known only in hindsight.", ""]
    if (RES / "t2_parity.csv").exists():
        a = pd.read_csv(RES / "t2_parity.csv").iloc[0]
        o += ["## Parity of the pack's inputs with the real live v2 (input check)", "", f"The frozen live v2 model run on the pack's inputs against the real live `p_v2` (Live guesses 2026-12-10..12-31, backfill rows out): {int(a.n):,} rows, correlation {a['corr']:.4f}, mean absolute difference {a.mad:.4f}, 99th percentile {a.p99_abs:.4f}, bias {a.bias:+.5f}, same side of 0.5 on {100 * a.same_side:.2f}%, pack label = live outcome on {100 * a.label_match:.3f}%. (Pack bars are SIP; live v2 reads its own feed, so a small gap is expected.)", ""]
    if (RES / "t2_forward.csv").exists():
        F = pd.read_csv(RES / "t2_forward.csv"); a = F.iloc[0]; d = F.iloc[1:]
        o += ["## Forward check (scored once; no verdict weight)", "", "**Source: Live guesses** (the real live `p_v2`, `origin/mcf-data-hunch`, 2026-12-10..12-31, backfill rows out) adjusted by logit(PLUS) - logit(FULL) of the December fold (2-year backtest bars for the inputs).", "",
              f"- **Standard error first:** {a.se:.4f} points of Brier skill ({int(a.n_sessions)} sessions, day-clustered, t with {int(a.df)} degrees of freedom).",
              f"- Adjusted over live `p_v2`: **{f4(a.brier_skill)}**, CI {f4(a.lo_t)} to {f4(a.hi_t)}, t {a.t:+.2f}; without the best day {f4(a.wo_best_day)}; log-loss skill {f4(a.logloss_skill)}; {int((d.brier_skill > 0).sum())} of {len(d)} sessions positive; {int(a.n):,} rows.",
              f"- Hit rate all rows: live {a.hit_live:.2f}%, adjusted {a.hit_adjusted:.2f}% (majority side {a.majority:.2f}%). Top 40 per bar: live {a.top40_hit_live:.2f}% ({int(a.top40_n_live):,} rows), adjusted {a.top40_hit_adjusted:.2f}% ({int(a.top40_n_adjusted):,} rows). The guess changed side on {a.sign_changed_pct:.2f}% of rows.",
              "- These sessions were scored by earlier Explorer runs for other indicators: it can agree or contradict, not prove.", ""]
    F = pd.read_csv(RES / "t2_folds.csv")
    o += ["## Folds", "", f"{len(F)} folds; training rows {int(F.train_rows.min()):,} to {int(F.train_rows.max()):,} (sampled {int(F.sampled.min()):,} to {int(F.sampled.max()):,}), training sessions {int(F.train_sessions.min())} to {int(F.train_sessions.max())}, test rows {int(F.test.min()):,} to {int(F.test.max()):,}, test sessions {int(F.test_sessions.sum())} in all. Per fold: `t2_folds.csv`.", ""]
    o += ["## Configurations", "", f"Fitted and scored here: {len(S['versions'])} of the 4 planned versions" + (" + 1 forward check" if (RES / "t2_forward.csv").exists() else "") + (" + 3 bounce versions" if len(b) else "; bounce versions (3, planned-conditional): " + S["bounce_versions"]) + ". [added]: 0. The parity line is an input check, not a configuration.", ""]
    n = os.environ.get("FITLOG")
    if n: o += ["## Run notes", "", n, ""]
    o += ["Files: `t2_paired.csv`, `t2_months.csv`, `t2_splits.csv`, `t2_hits.csv`, `t2_hit_gaps.csv`, `t2_folds.csv`, `t2_summary.json`, `t2_forward.csv`, `t2_parity.csv`. Per-fold predictions (scratch, not in git): `/home/user/ie/t2/`.", ""]
    (RES / "T2.md").write_text("\n".join(o)); print("\n".join(o))


if __name__ == "__main__": main()
