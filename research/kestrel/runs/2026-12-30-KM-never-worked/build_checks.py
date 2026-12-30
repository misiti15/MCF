"""KM-02 build checks for ds_v2.parquet -> BUILD_CHECKS.md. Data integrity and label description only:
no model is fitted and no feature is crossed with a label.

    python research/kestrel/runs/2026-12-30-KM-never-worked/build_checks.py <journal dir> <bar cache dir> <ds_v2.parquet>

Educational only - not financial advice. Research only.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
from mcf.analytics.robust import day_t  # noqa: E402
from mcf.research.shadow_calib import BRANCHES  # noqa: E402

ET = "America/New_York"
HERE = Path(__file__).resolve().parent
jdir, cache, ds = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
T = pd.read_parquet(ds)
info = json.loads(Path(ds + ".info.json").read_text())
B = pd.read_parquet(cache / "m5.parquet")
D = pd.read_parquet(cache / "daily.parquet")
FEATURES = [c for c in T.columns[7:37]]
out: list[str] = []
res: dict = {}


def w(s=""):
    out.append(s)


def pct(x, d=1):
    return f"{100 * x:.{d}f}%"


def group_stats(g: pd.DataFrame) -> dict:
    d = g.groupby("date")["r"].agg(["size", "sum"])
    tot, n = d["sum"].sum(), d["size"].sum()
    srt = d.sort_values("sum", ascending=False)
    wo1 = (tot - srt["sum"].iloc[0]) / (n - srt["size"].iloc[0])
    wo2 = (tot - srt["sum"].iloc[:2].sum()) / (n - srt["size"].iloc[:2].sum())
    wow = (tot - srt["sum"].iloc[-1]) / (n - srt["size"].iloc[-1])
    share = f"{100 * srt['sum'].iloc[0] / tot:.0f}%" if tot > 0 else f"n/a (total {tot:+,.0f}R)"
    return dict(lots=int(n), sessions=len(d), total=tot, avg=tot / n, wo_best=wo1, best_share=share, wo_top2=wo2,
                wo_worst=wow, day_t=day_t((d["sum"] / d["size"]).tolist()))


def stats_row(name: str, g: pd.DataFrame) -> str:
    s = group_stats(g)
    return (f"| {name} | {s['lots']:,} | {s['sessions']} | {s['total']:+,.1f} | {s['avg']:+.3f} | {s['wo_best']:+.3f} | "
            f"{s['best_share']} | {s['wo_top2']:+.3f} | {s['wo_worst']:+.3f} | {s['day_t']:+.2f} |")


STATS_HEAD = ("| group | lots | sessions | total R | avg R | avg R w/o best day | best-day share | avg R w/o top 2 days "
              "| avg R w/o worst day | day-clustered t |\n|---|---|---|---|---|---|---|---|---|---|")

w("Educational only — not financial advice")
w()
w("# KM-02 — v2 dataset build checks (2026-12-30)")
w()
w("Data integrity and label description only: **no model was fitted, no score computed, no feature crossed with a "
  "label.** Source: **Live** lots (paper fills, run 1, ten journals incl. Graveyard as data, identical signals once, "
  "LR8 cost basis on `r`) + Alpaca SIP 5-minute / daily bars pulled 2026-12-30 (GET only, split-adjusted). Bar labels "
  "are excursions measured over each lot's own holding period, not a simulator. Window 2026-10-06..2026-12-24. "
  "Rule-change context: ARENA rules from session 2026-12-02 and LR8 costs (effective 2026-11-12, LR8 basis applied to "
  "every row) sit inside the window.")
w()
w(f"- Builder: `research/kestrel/model/v2_build_dataset.py`; checks: `build_checks.py` (this folder); dataset "
  f"`{ds}` (scratch, not in git).")
w()

# ------------------------------------------------------------------ 1 rows
w("## 1. Rows, identity, date fence")
w()
n = len(T)
w(f"- **Lots {n:,}; sessions {T.date.nunique()}; setups {T.strategy.nunique()}; families {T.family.nunique()}; "
  f"symbols {T.symbol.nunique():,}; dates {T.date.min()}..{T.date.max()}.** PREREG expected 47,822 / 306 / 57.")
w(f"- Closed run-1 paper lots loaded (SQL `date <= '2026-12-24'`) before de-duplication: "
  f"{info['closed_run1_before_dedup']:,} (PREREG: 47,843); with `mfe_r`: {info['mfe_present_before_dedup']:,} "
  f"(PREREG: 46,549); after the finite-R filter {info['after_r_filter']:,}; after identical-signals-once "
  f"{info['rows_before_drops']:,}.")
w(f"- Dropped: `stop_dist` not finite or ≤ 0: **{info['dropped_bad_stop']}**; price basis not settled: "
  f"**{info['dropped_basis_unsettled']}**. Rows in the dataset: **{n:,}**.")
w(f"- Duplicate `lot_id`: {int(T.lot_id.duplicated().sum())}; duplicate de-dup keys (strategy|symbol|date|HH:MM): "
  f"{int((T.strategy + '|' + T.symbol + '|' + T.date + '|' + T.entry_time.dt.strftime('%H:%M')).duplicated().sum())}; "
  f"sorted by `entry_time`: {bool(T.entry_time.is_monotonic_increasing)}.")
w(f"- v0 / v1 identity: the v0 / v1 parquet files are not in this container (scratch of an earlier session), so a "
  f"row-for-row comparison was not possible. Matched against the v1 BUILD_CHECKS figures instead: rows 47,822 "
  f"(here {info['rows_before_drops']:,}), setups 306, sessions 57; `stop_dist` mean +1.7645 / median +0.8342 "
  f"(here {T.stop_dist.mean():+.4f} / {T.stop_dist.median():+.4f}); `hold_min` mean +112.5320 / median +77.4880 "
  f"(here {T.hold_min.mean():+.4f} / {T.hold_min.median():+.4f}); avg LR8 R −0.139 (here {T.r.mean():+.4f}). The "
  f"loader is v0's SQL and de-duplication with the date fence moved into SQL; the feature functions are imported from "
  f"`build_dataset.py` unchanged. Bars were pulled again today, so split adjustments are as of 2026-12-30.")
w(f"- SQL `trades.date` different from the ET date of `entry_time`: {info['sql_date_ne_et_date']} (so the SQL fence "
  f"and the ET fence select the same rows).")
w(f"- **Date fence:** lots after 2026-12-24: **{int((T.date > '2026-12-24').sum())}**; 5-minute bar dates "
  f"{B.date.min()}..{B.date.max()}; daily bar dates {D.date.min()}..{D.date.max()}; nothing after 2026-12-24 and "
  f"nothing in the locked block 2024-11-01..2025-02-28 "
  f"({bool(B.date.max() <= '2026-12-24' and D.date.max() <= '2026-12-24' and D.date.min() > '2025-02-28')}). "
  f"Latest `exit_time` in the dataset: {T.exit_time.max()} (an exit stamp of a lot entered inside the window; "
  f"lots exiting on a later date than they entered: {int((T.exit_time.dt.strftime('%Y-%m-%d') > T.date).sum())}; "
  f"their label bars are the entry date's bars only).")
w(f"- Lots per account (first account in BRANCHES order keeps an identical signal): "
  + ", ".join(f"{a} {c:,}" for a, c in T.acct.value_counts().items()) + ".")
w()

# ------------------------------------------------------------------ 2 how the journal computes mfe_r
w("## 2. How the journal computes `mfe_r` (code read: `mcf/execution/runner.py`, `reconcile.py`, `cli.py`)")
w()
w("- `reconcile_day` (`mcf/execution/reconcile.py`) pairs Alpaca fills into closed lots and writes every row with "
  "`mfe_r = None`, `mae_r = None`.")
w("- The live runner fills them in afterwards: `Runner.reconcile` calls `Runner._excursions(trades)` just before "
  "`journal.add_trades` (`runner.py` lines 2259-2269, 2328-2345). For each newly closed lot: `risk = |entry − stop|` "
  "(entry = the paper fill), bars = the runner's **in-memory 1-minute bars** for the symbol (`self.bars`, "
  "config feed `sip`, regular hours, fetched from 09:30 of the CURRENT session, raw / unadjusted), rows with index "
  "≥ `floor(entry_time, 1 min)` and ≤ `exit_time`; `mfe_r = side × (max high − entry) / risk` for longs "
  "(min low for shorts), `mae_r` the mirror image.")
w("- Consequences: (a) the entry minute's whole bar counts, including prices printed before the fill; (b) the exit "
  "minute's bar is included as far as it had been fetched when reconcile ran (it can be still forming or absent); "
  "(c) the value is not floored at 0 and not floored at the realised exit: it can be negative and it can sit below "
  "the lot's own gross R; (d) no bars, an empty segment, zero risk or any exception leave `mfe_r` empty (silent "
  "`continue`).")
w("- **Not updated on every exit path.** `mfe_r` is written once, when the runner that holds the session's bars "
  "pairs the exit. It stays empty when the lot is paired by the stand-alone `mcf reconcile` CLI (`cli.py` lines "
  "256-266, no `_excursions`), when the runner has no bars covering entry..exit (symbol not in the in-memory store, "
  "a lot recovered on a later session: the store starts at 09:30 of the current day), or for bars the runner had "
  "not fetched yet. One code path computes it for every exit reason (stop, target, time, flatten, …); the reason "
  "itself is not consulted.")
w("- `_excursions` entered the runner with commit ce7a1879 (2026-10-13), so lots of the first five sessions "
  "(2026-10-06..2026-10-12) carry no `mfe_r` at all (section 3). Those sessions sit in every fold's training window "
  "only; under `nw_j` they add no labelled row.")
w("- `mcf/report/brief.py` counts 'never worked' as `mfe_r.fillna(0) < 0.25`, so a missing value is counted as "
  "never-worked there. This dataset keeps missing as missing.")
w()

# ------------------------------------------------------------------ 3 missingness + L-RULE
w("## 3. `mfe_r` missingness and the L-RULE decision")
w()
miss = T.mfe_missing
rule = info["l_rule"]
w(f"- Missing `mfe_r`: **{int(miss.sum()):,} of {n:,} = {pct(miss.mean(), 2)}** (L-RULE (i) needs ≤ 5%: "
  f"**{'holds' if rule['cond_i'] else 'FAILS'}**).")
w(f"- Of the missing, a twin account's row of the same signal holds a value on "
  f"{int((miss.eq(1) & T.mfe_j_twin.notna()).sum())} (audit only; not used to fill).")
w()
w("| exit_reason | lots | missing | missing share | class ≥ 200 lots | over 10% |")
w("|---|---|---|---|---|---|")
by = T.groupby(T.exit_reason.fillna("(none)"))["mfe_missing"].agg(["size", "sum", "mean"]).sort_values("size",
                                                                                                      ascending=False)
for k, r in by.iterrows():
    big = r["size"] >= 200
    w(f"| {k} | {int(r['size']):,} | {int(r['sum']):,} | {pct(r['mean'], 2)} | {'yes' if big else 'no'} | "
      f"{'**YES**' if big and r['mean'] > 0.10 else 'no'} |")
w()
w(f"- L-RULE (ii) (no class with ≥ 200 lots above 10% missing): **{'holds' if rule['cond_ii'] else 'FAILS'}**"
  + (f" — classes over: {', '.join(f'{k} {pct(v, 1)}' for k, v in rule['classes_over'].items())}"
     if rule["classes_over"] else "") + ".")
w(f"- **Decision (applied once, from these counts only): primary label = `{rule['primary']}`.** "
  + ("Missing-`mfe_r` lots are left out of training and scoring for `nw_j`; one sensitivity fills them from `nw_bar`."
     if rule["primary"] == "nw_j" else
     "`nw_bar` is primary for PREREG sections 6-9; `nw_j` and `nw_pct` (built from `mfe_bar_r`) are secondary."))
w()
w("| account | lots | missing | share |")
w("|---|---|---|---|")
for k, r in T.groupby("acct")["mfe_missing"].agg(["size", "sum", "mean"]).reindex(
        [a for a in BRANCHES if a in set(T.acct)]).iterrows():
    w(f"| {k} | {int(r['size']):,} | {int(r['sum']):,} | {pct(r['mean'], 2)} |")
w()
ses = T.groupby("date")["mfe_missing"].agg(["size", "sum", "mean"])
w(f"- By session: {int((ses['sum'] > 0).sum())} of {len(ses)} sessions have a missing value; median share "
  f"{pct(ses['mean'].median(), 2)}, max {pct(ses['mean'].max(), 1)}. Sessions above 5% missing: "
  + (", ".join(f"{d} {int(r['sum'])}/{int(r['size'])} ({pct(r['mean'], 0)})" for d, r in
               ses[ses['mean'] > 0.05].iterrows()) or "none") + ".")
top5 = ses.sort_values("sum", ascending=False).head(5)
w("- Five sessions with the most missing: " + ", ".join(f"{d} {int(r['sum'])}/{int(r['size'])}"
                                                         for d, r in top5.iterrows()) + ".")
mm = T[miss == 1]
w(f"- Missing lots: next-day or later exit {int((mm.exit_time.dt.strftime('%Y-%m-%d') > mm.date).sum())}; "
  f"holding time under 1 minute {int((mm.hold_min < 1).sum())}; median holding {mm.hold_min.median():.1f} min "
  f"(all lots {T.hold_min.median():.1f}).")
w()

# ------------------------------------------------------------------ 4 base rates
w("## 4. Label base rates (Live; description of the labels, no features)")
w()
w("| label | lots with a label | never-worked | rate (pooled) | per-session rate: mean | min..max | sd |")
w("|---|---|---|---|---|---|---|")
T["nw_wide"] = (T.mfe_bar_wide_r < 0.15).astype(float).where(T.mfe_bar_wide_r.notna())
T["nw_pct_j"] = (T.mfe_pct_j < 0.15).astype(float).where(T.mfe_pct_j.notna())
T["nw_pct_bar"] = (T.mfe_pct_bar < 0.15).astype(float).where(T.mfe_pct_bar.notna())
names = {"nw_j": "`nw_j` journal `mfe_r` < 0.15", "nw_bar": "`nw_bar` bar-rebuilt MFE < 0.15R",
         "nw_wide": "(audit) wide-bar MFE < 0.15R, upper bracket",
         "nw_pct_j": "`nw_pct` from the journal MFE (< +0.15% of price)",
         "nw_pct_bar": "`nw_pct` from the bar MFE (< +0.15% of price)"}
for c, nm in names.items():
    x = T[c].dropna()
    s = T.dropna(subset=[c]).groupby("date")[c].mean()
    res[c] = float(x.mean())
    w(f"| {nm} | {len(x):,} | {int(x.sum()):,} | **{pct(x.mean())}** | {pct(s.mean())} | {pct(s.min())}..{pct(s.max())} "
      f"| {100 * s.std(ddof=1):.1f} pts |")
w()
w(f"- `nw` (primary, `{rule['primary']}`): {int(T.nw.notna().sum()):,} labelled lots, rate **{pct(T.nw.mean())}**; "
  f"`nw_pct` as stored (from the primary label's MFE): {int(T.nw_pct.notna().sum()):,} lots, {pct(T.nw_pct.mean())}.")
oos = T[T.date >= "2026-11-04"]
w(f"- Expected OOS window 2026-11-04..2026-12-24 ({oos.date.nunique()} sessions, {len(oos):,} lots): `nw_j` "
  f"{pct(oos.nw_j.mean())}, `nw_bar` {pct(oos.nw_bar.mean())}; first 21 sessions: `nw_j` "
  f"{pct(T[T.date < '2026-11-04'].nw_j.mean())}, `nw_bar` {pct(T[T.date < '2026-11-04'].nw_bar.mean())}. "
  f"Before ARENA (< 2026-12-02) `nw_j` {pct(T[T.date < '2026-12-02'].nw_j.mean())}, from ARENA "
  f"{pct(T[T.date >= '2026-12-02'].nw_j.mean())} (different lot mix; a description).")
for th in (0.10, 0.25):
    w(f"- Threshold read (decides nothing): MFE < {th:.2f}R: journal {pct((T.mfe_r_j.dropna() < th).mean())}, bar "
      f"{pct((T.mfe_bar_r.dropna() < th).mean())}.")
w(f"- MarcoFlow reference: 39.7% of its book never went more than +0.15% in favour (MARCOFLOW_CONTEXT.md item 3).")
q = [0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99]
w()
w("| column | n | mean | " + " | ".join(f"p{int(100 * x)}" for x in q) + " | min | max |")
w("|---|---|---|" + "---|" * (len(q) + 2))
for c in ["mfe_r_j", "mfe_bar_r", "mfe_bar_wide_r", "mae_r_j", "mfe_pct_j", "mfe_pct_bar", "stop_pct", "r_gross", "r",
          "hold_min", "n_label_bars"]:
    x = T[c].dropna().astype(float)
    w(f"| `{c}` | {len(x):,} | {x.mean():+.3f} | " + " | ".join(f"{x.quantile(v):+.3f}" for v in q)
      + f" | {x.min():+.3f} | {x.max():+.3f} |")
w()
w(f"- Journal `mfe_r` below 0 (best price of the window worse than the fill): {int((T.mfe_r_j < 0).sum()):,} lots "
  f"({pct((T.mfe_r_j < 0).mean(), 2)}); journal `mfe_r` below the lot's own gross R by more than 0.02R: "
  f"{int((T.mfe_r_j < T.r_gross - 0.02).sum()):,} lots ({pct((T.mfe_r_j < T.r_gross - 0.02).mean(), 2)}) — the exit "
  f"fill was better than every 1-minute extreme the runner held (target / limit fills, exit-minute bar not fetched). "
  f"The bar label is floored at max(0, gross R) by its definition.")
w()

# ------------------------------------------------------------------ 5 agreement
w("## 5. Agreement of the journal label and the bar-rebuilt label")
w()
both = T.dropna(subset=["nw_j", "nw_bar"])


def table(g, title):
    a = pd.crosstab(g.nw_j.astype(int), g.nw_bar.astype(int)).reindex(index=[1, 0], columns=[1, 0], fill_value=0)
    agree = (g.nw_j == g.nw_bar).mean()
    w(f"**{title}** — {len(g):,} lots, agreement **{pct(agree)}**")
    w()
    w("| | `nw_bar` = 1 (never worked) | `nw_bar` = 0 | total |")
    w("|---|---|---|---|")
    w(f"| `nw_j` = 1 (never worked) | {a.loc[1, 1]:,} | {a.loc[1, 0]:,} | {a.loc[1].sum():,} |")
    w(f"| `nw_j` = 0 | {a.loc[0, 1]:,} | {a.loc[0, 0]:,} | {a.loc[0].sum():,} |")
    w(f"| total | {a[1].sum():,} | {a[0].sum():,} | {len(g):,} |")
    w()
    return float(agree)


res["agree_all"] = table(both, "All lots with both labels")
res["agree_0"] = table(both[both.n_label_bars == 0], "`n_label_bars` = 0 (in and out before one full 5-minute bar)")
res["agree_1"] = table(both[both.n_label_bars >= 1], "`n_label_bars` ≥ 1")
sa = both.assign(a=(both.nw_j == both.nw_bar)).groupby("date")["a"].mean()
w(f"- Per-session agreement: mean {pct(sa.mean())}, min {pct(sa.min())}, max {pct(sa.max())}. "
  f"PREREG calls out agreement under 85%: **{'UNDER 85% — to be called out in NOTES.md' if res['agree_all'] < 0.85 else 'not under 85%'}** (changes no verdict).")
w(f"- Lots with no label bar: {int((T.n_label_bars == 0).sum()):,} ({pct((T.n_label_bars == 0).mean())}); their "
  f"`mfe_bar_r` is max(0, gross R) from the exit price alone.")
x, y = both.mfe_r_j, both.mfe_bar_r
w(f"- Correlation of the two MFEs (R units, {len(both):,} lots): Pearson {x.corr(y):+.3f}; Pearson with both clipped "
  f"to [−1, 5] {x.clip(-1, 5).corr(y.clip(-1, 5)):+.3f}; Spearman {x.corr(y, method='spearman'):+.3f}. With the wide "
  f"bars: Pearson (clipped) {x.clip(-1, 5).corr(both.mfe_bar_wide_r.clip(-1, 5)):+.3f}, Spearman "
  f"{x.corr(both.mfe_bar_wide_r, method='spearman'):+.3f}.")
d = x - y
dw = x - both.mfe_bar_wide_r
w(f"- Journal minus bar MFE: median {d.median():+.3f}R, mean {d.clip(-5, 5).mean():+.3f}R (clipped ±5), "
  f"|difference| ≤ 0.05R on {pct((d.abs() <= 0.05).mean())}, ≤ 0.15R on {pct((d.abs() <= 0.15).mean())}; journal "
  f"higher on {pct((d > 0.001).mean())}, lower on {pct((d < -0.001).mean())}. Journal minus WIDE-bar MFE: median "
  f"{dw.median():+.3f}R; journal ≤ wide + 0.02R on {pct((dw <= 0.02).mean())}; journal inside the bracket "
  f"[bar − 0.02, wide + 0.02] on {pct(((dw <= 0.02) & (d >= -0.02)).mean())}.")
ww = both.dropna(subset=["nw_wide"])
w(f"- Journal label vs the wide-bar label (upper bracket): agreement {pct((ww.nw_j == ww.nw_wide).mean())}; "
  f"`nw_bar` vs wide: {pct((T.dropna(subset=['nw_bar', 'nw_wide']).nw_bar == T.dropna(subset=['nw_bar', 'nw_wide']).nw_wide).mean())}.")
sp = both[both.split_fix == 1]
w(f"- Split-repaired lots with both labels: {len(sp)}; agreement {pct((sp.nw_j == sp.nw_bar).mean()) if len(sp) else 'n/a'} "
  f"(the journal MFE is on the journal's own price basis; the bar MFE uses `px_factor`).")
w()

# ------------------------------------------------------------------ 6 loss share
w("## 6. Share of the loss carried by never-worked lots (label description; LR8 R, Live)")
w()
w("Asked for by the run brief as a description of the label. PREREG section 11 says the builder does not cross the "
  "label with R, so this section is listed as a deviation for a dated addendum. Pooled, no feature, no setup, no "
  "score. Never-worked lots are losers nearly by construction, so this sizes the class; it is not evidence that the "
  "class can be seen coming.")
w()
for lab in ("nw_j", "nw_bar"):
    g = T.dropna(subset=[lab])
    a, b = g[g[lab] == 1], g[g[lab] == 0]
    tot = g.r.sum()
    w(f"**Label `{lab}`{' (primary)' if lab == rule['primary'] else ''}** — {len(g):,} lots, total {tot:+,.1f}R, "
      f"avg {g.r.mean():+.3f}R")
    w()
    w(STATS_HEAD)
    w(stats_row("never-worked", a))
    w(stats_row("other lots", b))
    w(stats_row("all labelled lots", g))
    w()
    sd = g.assign(nwr=g.r.where(g[lab] == 1, 0.0)).groupby("date").agg(nw=("nwr", "sum"), all=("r", "sum"))
    w(f"- Never-worked lots are {pct(len(a) / len(g))} of lots and carry {a.r.sum():+,.1f}R against {tot:+,.1f}R for "
      f"all lots = **{a.r.sum() / tot:.2f}× the whole book's loss**; the other lots made {b.r.sum():+,.1f}R. "
      f"Share of never-worked lots with R < 0 after costs: {pct((a.r < 0).mean())}; of other lots: "
      f"{pct((b.r < 0).mean())}. Of the gross loss of all losing lots ({g.r[g.r < 0].sum():+,.1f}R), never-worked "
      f"lots are {pct(a.r[a.r < 0].sum() / g.r[g.r < 0].sum())}. The other lots sum to a positive total in "
      f"{int(((sd['all'] - sd['nw']) > 0).sum())} of {len(sd)} sessions (all lots: "
      f"{int((sd['all'] > 0).sum())}). This uses the future: a size, not a strategy.")
    res[f"loss_share_{lab}"] = float(a.r.sum() / tot)
    res[f"avg_nw_{lab}"] = float(a.r.mean())
    res[f"avg_other_{lab}"] = float(b.r.mean())
    w()
mm = T[T.mfe_missing == 1]
w(STATS_HEAD)
w(stats_row("lots with `mfe_r` missing", mm))
w(stats_row("lots with `mfe_r` present", T[T.mfe_missing == 0]))
w()

# ------------------------------------------------------------------ 7 basis
w("## 7. Price basis (v1 correction 3: checked on every lot)")
w()
f = T.basis_f
sf = T[T.split_fix == 1]
w(f"- Lots with a 5-minute bar containing the entry: {int(f.notna().sum()):,} of {n:,}; without one: "
  f"{int(f.isna().sum())} (basis taken as the symbol's: 1.0 unless the symbol has a repaired split).")
w(f"- Entry / bar mid before repair: within ±2% on {pct(((f - 1).abs() < 0.02).mean(), 2)} of lots; outside "
  f"0.8..1.25: {int(((f < 0.8) | (f > 1.25)).sum())}.")
w(f"- **Split-basis lots repaired: {len(sf)} ({pct(len(sf) / n, 2)}) in {sf.symbol.nunique()} symbols** "
  f"(v1, bars pulled 2026-12-26: 195 lots, 17 symbols); in the OOS window (≥ 2026-11-04): "
  f"{int((sf.date >= '2026-11-04').sum())}.")
if len(sf):
    w()
    w("| symbol | px_factor | lots | first..last date |")
    w("|---|---|---|---|")
    for (s, p), g in sf.groupby(["symbol", "px_factor"]):
        w(f"| {s} | {p:.4g} | {len(g)} | {g.date.min()}..{g.date.max()} |")
    w()
r2 = f / T.px_factor
w(f"- After repair, entry / (bar mid × px_factor): within ±2% on {pct(((r2 - 1).abs() < 0.02).mean(), 2)}, max "
  f"deviation {100 * (r2 - 1).abs().max():.1f}%; unsettled (outside 0.8..1.25, dropped): "
  f"{info['dropped_basis_unsettled']}.")
dv = (T.dist_vwap_atr - T.dist_vwap_atr_v0).abs()
w(f"- `dist_vwap_atr` (bar basis) differs from v0's value on {int((dv > 1e-9).sum())} lots, all split-repaired: "
  f"{bool((T.split_fix[dv > 1e-9] == 1).all())}. On those lots |v0 value| median "
  f"{T.dist_vwap_atr_v0[sf.index].abs().median():.1f} ATR, corrected median {T.dist_vwap_atr[sf.index].abs().median():.2f} "
  f"ATR; all other lots |value| median {T.dist_vwap_atr[T.split_fix == 0].abs().median():.2f} ATR.")
_c = pd.merge_asof(T[["symbol", "date", "entry_time", "entry", "px_factor"]].sort_values("entry_time"),
                   B[["symbol", "date", "timestamp", "low", "high"]].sort_values("timestamp"),
                   left_on="entry_time", right_on="timestamp", by=["symbol", "date"], direction="backward")
_c = _c[(_c.entry_time - _c.timestamp) < pd.Timedelta(minutes=5)]
_e = _c.entry / _c.px_factor
_out = (_e < _c.low.astype(float) - 1e-6) | (_e > _c.high.astype(float) + 1e-6)
_tol = np.maximum(0.01, _e * 5e-4)
_out2 = (_e < _c.low.astype(float) - _tol) | (_e > _c.high.astype(float) + _tol)
w(f"- Entry fill outside the traded range of its own 5-minute bar after repair: by more than max(1 cent, 5 bps) "
  f"{int(_out2.sum()):,} of {len(_c):,} lots ({pct(_out2.mean(), 2)}; v1's skeptic, same tolerance: 1,862 lots, "
  f"3.9%); by any amount {int(_out.sum()):,} ({pct(_out.mean(), 2)}). A paper-fill property, not a basis problem. "
  f"The journal `mfe_r` is on the journal's own basis and needs no repair.")
w()

# ------------------------------------------------------------------ 8 feature missingness
w("## 8. Feature missingness (30 inputs + NWFORM ingredients; no relation to any label computed)")
w()
w("| feature | missing | share | | feature | missing | share |")
w("|---|---|---|---|---|---|---|")
rows = [(c, int(T[c].isna().sum())) for c in FEATURES]
half = (len(rows) + 1) // 2
for i in range(half):
    a = rows[i]
    b = rows[i + half] if i + half < len(rows) else ("", "")
    bb = f"`{b[0]}` | {b[1]:,} | {pct(b[1] / n, 2)}" if b[0] else " | | "
    w(f"| `{a[0]}` | {a[1]:,} | {pct(a[1] / n, 2)} | | {bb} |")
w()
w(f"- Expected by construction: `spy_vs_0950` is empty before 09:50 (entries in the first 20 minutes: "
  f"{int((T.mins_from_open < 20).sum()):,}); `or_pos` before 09:45; `tgt_r` on lots with no target "
  f"({int(T.target.isna().sum()):,}); `setup_avg_prior` / `setup_last10_prior` / `fam_avg_prior` on a setup's / "
  f"family's first lots; `spread_bps` / `stop_cost_r` where the signals row has no such field. `stop_cost_r` is "
  f"date-dependent: missing on {pct(T[T.date < '2026-10-30'].stop_cost_r.isna().mean(), 0)} of lots before "
  f"2026-10-30 (the field did not exist), {pct(T[(T.date >= '2026-10-30') & (T.date < '2026-11-16')].stop_cost_r.isna().mean(), 0)} "
  f"from 2026-10-30 to 2026-11-13 and {pct(T[T.date >= '2026-11-16'].stop_cost_r.isna().mean(), 0)} from 2026-11-16; "
  f"in the expected OOS window {pct(T[T.date >= '2026-11-04'].stop_cost_r.isna().mean(), 0)}. Its missingness "
  f"flag carries a date and (within a session) whatever decides that the runner writes the field: the PREREG "
  f"section 9.1 missingness audit should look at it.")
w(f"- Features with any infinite value: "
  + (", ".join(c for c in FEATURES if np.isinf(T[c].astype(float)).any()) or "none") + ".")
w(f"- NWFORM ingredients (stored for all three labels; rate is made per fold in `v2_train.py`): "
  + "; ".join(f"`{c}` median {int(T[c].median())}, max {int(T[c].max())}" for c in T.columns if c.startswith("setup_nw_"))
  + f". `setup_nw_n_prior_bar` ≤ `setup_n_prior` on every lot: {bool((T.setup_nw_n_prior_bar <= T.setup_n_prior).all())}; "
  f"k ≤ n on every lot and label: "
  f"{bool(all((T[f'setup_nw_k_prior_{x}'] <= T[f'setup_nw_n_prior_{x}']).all() for x in ('j', 'bar', 'pct')))}.")
w()

# ------------------------------------------------------------------ 9 point in time
w("## 9. Point-in-time audit and spot check")
w()
dt_f = (T.feat_bar_end - T.entry_time).dt.total_seconds()
dt_l = (T.first_label_bar_start - T.entry_time).dt.total_seconds()
w(f"- Every row: feature bar end − entry: max **{dt_f.max():.1f} s** (must be ≤ 0; rows with a feature bar "
  f"{int(dt_f.notna().sum()):,}); first label bar start − entry: min **{dt_l.min():.1f} s** (must be ≥ 0; rows with a "
  f"label bar {int(dt_l.notna().sum()):,}). Asserted in the builder. The bar that contains the entry is used by "
  f"neither the features nor `mfe_bar_r` (it is inside `mfe_bar_wide_r`, audit only).")
w(f"- `mfe_bar_r` ≤ `mfe_bar_wide_r` on every lot: {bool((T.mfe_bar_r <= T.mfe_bar_wide_r + 1e-12).all())}; "
  f"`mfe_bar_r` ≥ max(0, `r_gross`): {bool((T.mfe_bar_r >= np.maximum(0, T.r_gross) - 1e-12).all())}.")

# independent recomputation: plain per-lot loops on the raw caches
Bg = {k: g.sort_values("timestamp") for k, g in B.groupby(["symbol", "date"])}
Dg = {k: g.sort_values("date") for k, g in D.groupby("symbol")}


def recompute(row) -> dict:
    g = Bg.get((row.symbol, row.date))
    o = {}
    if g is None:
        return o
    end = g.timestamp + pd.Timedelta(minutes=5)
    pre = g[end <= row.entry_time]
    lab = g[(g.timestamp >= row.entry_time) & (end <= row.exit_time)]
    wide = g[(end > row.entry_time) & (g.timestamp <= row.exit_time)]
    sd_ = abs(row.entry - row.stop)
    ext = (lambda z: z.high.astype(float).max() if row.side == 1 else z.low.astype(float).min())
    base = max(0.0, row.side * (row.exit - row.entry) / sd_)
    o["mfe_bar_r"] = max(base, row.side * (ext(lab) * row.px_factor - row.entry) / sd_) if len(lab) else base
    o["mfe_bar_wide_r"] = max(base, row.side * (ext(wide) * row.px_factor - row.entry) / sd_) if len(wide) else base
    o["n_label_bars"] = len(lab)
    o["n_pre"] = len(pre)
    o["last_pre_end"] = end[pre.index].max() if len(pre) else pd.NaT
    d = Dg.get(row.symbol)
    if d is None or not len(pre):
        return o
    prior = d[d.date < row.date]
    if len(prior) < 6:
        return o
    pc = prior.close.shift(1)
    tr = np.maximum(prior.high - prior.low, np.maximum((prior.high - pc).abs(), (prior.low - pc).abs()))
    atr = tr.tail(14).mean() if tr.tail(14).notna().sum() >= 5 else np.nan
    prev_close = prior.close.iloc[-1]
    o["atr_pct_prior"] = atr / prev_close * 100
    today = d[d.date == row.date]
    if len(today):
        o["gap_pct"] = (today.open.iloc[0] / prev_close - 1) * 100
    v = pre.volume.astype(float)
    vwap = (pre.vwap.astype(float) * v).sum() / v.sum()
    o["dist_vwap_atr"] = (row.entry / row.px_factor - vwap) / atr * row.side
    o["from_open_atr"] = (float(pre.close.iloc[-1]) - float(pre.open.iloc[0])) / atr * row.side
    hi, lo = float(pre.high.max()), float(pre.low.min())
    o["range_pos"] = (float(pre.close.iloc[-1]) - lo) / (hi - lo) if hi > lo else np.nan
    o["range_so_far_atr"] = (hi - lo) / atr if hi > lo else np.nan
    o["rvol_so_far"] = v.sum() / prior.volume.tail(20).mean()
    return o


rng = np.random.default_rng(0)
big = T.iloc[np.sort(rng.choice(n, 3000, replace=False))]
worst = {}
nb_mis = 0
for row in big.itertuples():
    o = recompute(row)
    for c in ("mfe_bar_r", "mfe_bar_wide_r", "atr_pct_prior", "gap_pct", "dist_vwap_atr", "from_open_atr", "range_pos",
              "range_so_far_atr", "rvol_so_far"):
        if c in o and not (pd.isna(o[c]) and pd.isna(getattr(row, c))):
            df_ = abs(o[c] - getattr(row, c))
            worst[c] = np.nanmax([worst.get(c, 0.0), df_ / max(1.0, abs(getattr(row, c)))])
    nb_mis += int(o.get("n_label_bars", row.n_label_bars) != row.n_label_bars)
w(f"- Independent recomputation on 3,000 random lots (`default_rng(0)`, plain per-lot loop over the raw bar "
  f"caches; features from bars that END at or before the entry and daily bars dated before the lot's date): largest "
  f"difference, relative to max(1, |value|): "
  + ", ".join(f"`{c}` {v:.1e}" for c, v in worst.items()) + f"; `n_label_bars` mismatches {nb_mis}.")
w(f"- `r_gross` vs side × (exit − entry) / |entry − stop|: max abs diff "
  f"{(T.r_gross - T.side * (T.exit - T.entry) / (T.entry - T.stop).abs()).abs().max():.1e}; `stop_pct` vs "
  f"`stop_dist` / entry × 100: {(T.stop_pct - T.stop_dist / T.entry * 100).abs().max():.1e}; `mfe_pct_j` = "
  f"`mfe_r_j` × `stop_pct`: {(T.mfe_pct_j - T.mfe_r_j * T.stop_pct).abs().max():.1e}.")

# NWFORM recomputation on the 20 spot lots + signals.info check
spot = T.iloc[np.sort(np.random.default_rng(20261230).choice(n, 20, replace=False))]
cons = {}


def journal_row(lot_id):
    acct, tid = lot_id.split(":")
    br = BRANCHES[acct]
    if acct not in cons:
        cons[acct] = sqlite3.connect(f"file:{jdir / ('journal.db' if br == 'mcf-data' else br + '.db')}?mode=ro", uri=True)
    c = cons[acct]
    t = c.execute("SELECT broker_order_id, mfe_r, meta, date FROM trades WHERE id = ? AND run_id = 1 AND date <= "
                  "'2026-12-24'", (int(tid),)).fetchone()
    s = c.execute("SELECT ts, info FROM signals WHERE run_id = 1 AND status = 'submitted' AND broker_order_id = ? AND "
                  "day <= '2026-12-24'", (t[0],)).fetchone()
    return t, s


w()
w("**Spot check, 20 random lots (`default_rng(20261230)`).** `feat end` = end of the last bar the features use; "
  "`label start` = start of the first label bar; `Δ` = dataset minus an independent recomputation.")
w()
w("| lot | setup | symbol | side | entry time (ET) | feat end | label start | exit time | signal ts ≤ entry | "
  "spread_bps = signals.info | `mfe_r` = journal | Δ dist_vwap_atr | Δ range_pos | Δ rvol | Δ mfe_bar_r | label bars | "
  "NWFORM n/k (bar) = recount |")
w("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
ok_all = True
for row in spot.itertuples():
    o = recompute(row)
    t, s = journal_row(row.lot_id)
    inf = {}
    try:
        inf = json.loads(s[1]) if s and s[1] else {}
    except Exception:  # noqa: BLE001
        pass
    sp_ok = (pd.isna(row.spread_bps) and inf.get("spread_bps") is None) or (
        inf.get("spread_bps") is not None and abs(float(inf["spread_bps"]) - row.spread_bps) < 1e-9)
    sig_ok = bool(s) and pd.to_datetime(s[0], utc=True).tz_convert(ET) <= row.entry_time
    mf_ok = (t[1] is None and pd.isna(row.mfe_r_j)) or (t[1] is not None and abs(t[1] - row.mfe_r_j) < 1e-12)
    prior = T[(T.strategy == row.strategy) & (T.exit_time < row.entry_time)]
    nk = (int(prior.nw_bar.notna().sum()), int(prior.nw_bar.sum()))
    nk_ok = nk == (row.setup_nw_n_prior_bar, row.setup_nw_k_prior_bar)
    pit = (pd.isna(row.feat_bar_end) or row.feat_bar_end <= row.entry_time) and (
        pd.isna(row.first_label_bar_start) or row.first_label_bar_start >= row.entry_time)

    def dd(c):
        if c not in o or (pd.isna(o[c]) and pd.isna(getattr(row, c))):
            return "n/a"
        return f"{getattr(row, c) - o[c]:+.1e}"
    ok_all &= bool(sp_ok and sig_ok and mf_ok and nk_ok and pit and o.get("n_label_bars", 0) == row.n_label_bars
                   and all(dd(c) == "n/a" or abs(float(dd(c))) < 1e-6
                           for c in ("dist_vwap_atr", "range_pos", "rvol_so_far", "mfe_bar_r")))
    fs = "—" if pd.isna(row.first_label_bar_start) else row.first_label_bar_start.strftime("%H:%M")
    fe = "—" if pd.isna(row.feat_bar_end) else row.feat_bar_end.strftime("%H:%M")
    w(f"| {row.lot_id} | {row.strategy} | {row.symbol} | {row.side:+d} | {row.date} {row.entry_time.strftime('%H:%M:%S')} "
      f"| {fe} | {fs} | {row.exit_time.strftime('%m-%d %H:%M:%S')} | {'yes' if sig_ok else 'NO'} | "
      f"{'yes' if sp_ok else 'NO'} | {'yes' if mf_ok else 'NO'} | {dd('dist_vwap_atr')} | {dd('range_pos')} | "
      f"{dd('rvol_so_far')} | {dd('mfe_bar_r')} | {row.n_label_bars} | {row.setup_nw_n_prior_bar}/{row.setup_nw_k_prior_bar} "
      f"{'yes' if nk_ok else 'NO'} |")
w()
w(f"- All 20 lots pass every column: **{ok_all}**. (Signal time = `signals.ts` of the same broker order; the "
  f"quote fields are read from `signals.info`, never `trades.meta`.)")
res["spot_ok"] = bool(ok_all)
w()

# ------------------------------------------------------------------ 10 deviations
w("## 10. Deviations from PREREG (for a dated addendum)")
w()
w("1. **Section 6 of this file crosses the label with LR8 R** (pooled loss share and avg R of never-worked vs other "
  "lots). PREREG section 11 says the builder does not; the run brief asked for it as a label description. No "
  "feature, setup or score is involved.")
w("2. **Row identity with v0 was checked against the v1 BUILD_CHECKS figures, not row for row**: the v0 / v1 "
  "parquet files were not available in this container.")
w("3. **Bars were pulled again (2026-12-30)**, the cache folder being empty; PREREG allows a pull. Split "
  "adjustments are therefore as of 2026-12-30 (section 7 lists the repaired lots).")
w("4. Extra audit columns beyond the PREREG list, none an input: `basis_f` (entry / bar mid before repair), "
  "`mfe_j_twin` (journal MFE of a twin account's row), `mfe_pct_j`, `mfe_pct_bar` (both forms of the % excursion; "
  "`mfe_pct` is the registered one).")
w("5. 'Basis cannot be settled' was given a number before any label existed: entry / (bar mid × `px_factor`) "
  "outside 0.8..1.25 (v1's off-basis band).")
w("6. `mfe_bar_wide_r` carries the same floor as `mfe_bar_r` (max(0, gross R)), so it is an upper bracket on every "
  "lot. PREREG does not spell this out.")
w()
w("No model was fitted. Nothing here changes an order, filter, gate, exit, size, setup or config.")

(HERE / "BUILD_CHECKS.md").write_text("\n".join(out) + "\n")
(HERE / "results").mkdir(exist_ok=True)
res.update(rows=n, sessions=int(T.date.nunique()), setups=int(T.strategy.nunique()), l_rule=rule,
           missing=int(miss.sum()), split_fix=int(len(sf)))
(HERE / "results" / "build_checks.json").write_text(json.dumps(res, indent=1, default=str))
print(json.dumps(res, indent=1, default=str))
