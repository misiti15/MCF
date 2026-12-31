"""KM-03 build checks for ds_v3.parquet -> BUILD_CHECKS.md. Data integrity and COUNTS only: no model is fitted, no
score is computed, and the outcome is never crossed with a feature, a setup or a cell (the only use of `r` is the
cost-basis audit, pooled identity figures against v2's published ones, and whether a cell's `r` is constant).

    python research/kestrel/runs/2026-12-31-KM-within-setup/build_checks.py <journal dir> <bar cache dir> <ds_v3.parquet> [pull.log]

Educational only - not financial advice. Research only.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
sys.path.insert(0, "research/kestrel/model")
import v3_build_dataset as v3  # noqa: E402
from mcf.research.shadow_calib import BRANCHES  # noqa: E402

ET = "America/New_York"
HERE = Path(__file__).resolve().parent
jdir, cache, ds = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
pull_log = Path(sys.argv[4]) if len(sys.argv) > 4 else None
T = pd.read_parquet(ds)
info = json.loads(Path(ds + ".info.json").read_text())
B = pd.read_parquet(cache / "m5.parquet")
D = pd.read_parquet(cache / "daily.parquet")
ARENA, LR8_EFF, LAST, LOCK = "2026-12-02", "2026-11-12", "2026-12-24", ("2024-11-01", "2025-02-28")
EARLY_CLOSE = {"2026-11-27", "2026-12-24"}
out: list[str] = []
res: dict = {}


def w(s=""):
    out.append(s)


def pct(x, d=1):
    return f"{100 * x:.{d}f}%"


def q(s, ps=(0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99)):
    s = pd.Series(s).dropna().astype(float)
    return " / ".join(f"{s.quantile(p):+.3f}" for p in ps)


w("Educational only — not financial advice")
w()
w("# KM-03 — v3 dataset build checks (2026-12-31)")
w()
w("Data integrity and counts only: **no model was fitted, no score computed, no outcome crossed with a feature, a "
  "setup or a cell.** Source: **Live** lots (paper fills, run 1, ten journals incl. Graveyard as data, identical "
  "signals once, LR8 cost basis on `r`) + Alpaca SIP 5-minute / daily bars pulled 2026-12-31 (GET only, "
  "split-adjusted). Window 2026-10-06..2026-12-24; sessions from 2026-12-28 were not read. Rule-change context: "
  "ARENA rules from session 2026-12-02 and LR8 costs (effective 2026-11-12; the LR8 basis is applied to every row) "
  "sit inside the window. Report only: nothing here is a live per-setup filter (rule 26, STOP2).")
w()
w(f"- Builder: `research/kestrel/model/v3_build_dataset.py`; checks: `build_checks.py` (this folder); dataset "
  f"`{ds}` (scratch, not in git), {len(T):,} rows × {T.shape[1]} columns.")

# =========================================================================== 1. rows, identity, fence
w()
w("## 1. Rows, identity, date fence")
w()
n = len(T)
days = sorted(T.date.unique())
w(f"- **Lots {n:,}; sessions {len(days)}; setups {T.strategy.nunique()}; families {T.family.nunique()}; symbols "
  f"{T.symbol.nunique():,}; dates {T.date.min()}..{T.date.max()}.** v2 / PREREG: 47,822 lots / 306 setups / 57 "
  f"sessions: **{'match' if (n, T.strategy.nunique(), len(days)) == (47822, 306, 57) else 'DIFFERENT'}**.")
w(f"- Closed run-1 paper lots loaded (SQL `date <= '{LAST}'`) before de-duplication: "
  f"{info['closed_run1_before_dedup']:,} (v2: 47,843); after the finite-R filter {info['after_r_filter']:,} "
  f"(finite on the v3 basis but not v2's: {info['r_finite_v3_not_v2']}; the reverse: {info['r_finite_v2_not_v3']}); "
  f"after identical-signals-once {info['rows_before_drops']:,}.")
w(f"- Dropped: `stop_dist` not finite or ≤ 0: **{info['dropped_bad_stop']}**; price basis not settled: "
  f"**{info['dropped_basis_unsettled']}**. Rows in the dataset: **{n:,}**.")
# the same lots as v2.load_trades gives on the same journals (lot ids in the same order)
sys.path.insert(0, "research/kestrel/model")
import v2_build_dataset as v2  # noqa: E402
T2, _ = v2.load_trades(jdir)
same_ids = set(T2.lot_id) == set(T.lot_id)
m2 = T2.set_index("lot_id")["r"].reindex(T.lot_id.values).values
w(f"- Same lots as `v2_build_dataset.load_trades` on these journals (set of `lot_id`): **{same_ids}** "
  f"({len(T2):,} v2 rows); `r_v2basis` equals v2's `r` on every lot (1e-12): "
  f"**{bool(np.allclose(m2, T.r_v2basis.values, rtol=0, atol=1e-12))}**.")
w(f"- Duplicate `lot_id`: {int(T.lot_id.duplicated().sum())}; duplicate de-dup keys (strategy|symbol|date|HH:MM): "
  f"{int((T.strategy + '|' + T.symbol + '|' + T.date + '|' + T.entry_time.dt.strftime('%H:%M')).duplicated().sum())}; "
  f"sorted by `entry_time`: {bool(T.entry_time.is_monotonic_increasing)}.")
w(f"- Pooled identity against v2's published BUILD_CHECKS figures (window-wide, no grouping): `r_v2basis` mean "
  f"{T.r_v2basis.mean():+.3f} / median {T.r_v2basis.median():+.3f} / min {T.r_v2basis.min():+.3f} / max "
  f"{T.r_v2basis.max():+.3f} (v2: −0.139 / −0.017 / −12.381 / +16.632); `r_gross` mean {T.r_gross.mean():+.3f} / "
  f"median {T.r_gross.median():+.3f} (v2: −0.091 / +0.005); `stop_pct` mean {T.stop_pct.mean():+.3f} / median "
  f"{T.stop_pct.median():+.3f} (v2: +1.603 / +1.204); `hold_min` median {T.hold_min.median():.3f} (v2: 77.488).")
w(f"- SQL `trades.date` different from the ET date of `entry_time`: {info['sql_date_ne_et_date']}.")
lock_hit = bool(((T.date >= LOCK[0]) & (T.date <= LOCK[1])).any() or ((B.date >= LOCK[0]) & (B.date <= LOCK[1])).any()
                or ((D.date >= LOCK[0]) & (D.date <= LOCK[1])).any())
w(f"- **Date fence:** lots after {LAST}: **{int((T.date > LAST).sum())}**; latest `entry_time` "
  f"{T.entry_time.max()}; latest `exit_time` {T.exit_time.max()}; exits dated after {LAST}: "
  f"{int((T.exit_time.dt.strftime('%Y-%m-%d') > LAST).sum())}; latest `sig_ts` {T.sig_ts.max()}; 5-minute bar "
  f"dates {B.date.min()}..{B.date.max()}; daily bar dates {D.date.min()}..{D.date.max()}; anything in the locked "
  f"block {LOCK[0]}..{LOCK[1]}: **{lock_hit}**.")
acc = T.acct.value_counts()
w("- Lots per account (first account in BRANCHES order keeps an identical signal): "
  + ", ".join(f"{a} {acc.get(a, 0):,}" for a in acc.index) + ".")
if pull_log and pull_log.exists():
    L = pull_log.read_text().splitlines()
    nd = sum(" daily chunk " in x for x in L)
    m5 = [x for x in L if " m5 " in x and "PULL DONE" not in x]
    pages = nd + sum(-(-int(x.split(" symbols ")[1].split()[0]) // 100) for x in m5)
    bad = sum(("http " in x) or ("request error" in x) for x in L)
    t0, t1 = L[0].split()[0], L[-1].split()[0]
    secs = (pd.Timestamp(f"2026-12-31 {t1}") - pd.Timestamp(f"2026-12-31 {t0}")).total_seconds()
    w(f"- **Bar pull (market open, GET only):** {nd} daily requests + {len(m5)} session files of 5-minute bars = "
      f"at least {pages} request pages (v2: 293), log {t0}..{t1} UTC ({secs / 60:.1f} min, "
      f"{pages / max(secs / 60, 1e-9):.1f} pages / minute on average; limit 23), sleep 2.6 s after every page, "
      f"retries / errors logged: {bad}. No 1-minute pull. Rows: daily {len(D):,}, 5-minute {len(B):,}.")
res["rows"] = dict(lots=n, sessions=len(days), setups=int(T.strategy.nunique()), families=int(T.family.nunique()),
                   symbols=int(T.symbol.nunique()))

# =========================================================================== 2. cost basis
w()
w("## 2. Cost basis audit (v2 correction: `r` costed from parsed `trades.meta`)")
w()
d = T.r - T.r_v2basis
dif = d.abs() > 1e-9
w(f"- Lots whose `trades.meta` carries `exit_parts=` (multi-part exit): **{int(T.has_exit_parts.sum()):,}** "
  f"({int((T.has_exit_parts.eq(1) & (T.date < LR8_EFF)).sum())} before {LR8_EFF}, "
  f"{int((T.has_exit_parts.eq(1) & (T.date >= LR8_EFF)).sum())} from it).")
w(f"- **`r` differs from `r_v2basis` on {int(dif.sum())} lots** (PREREG expected 114); all of them multi-part "
  f"exits: {bool(T.has_exit_parts[dif].eq(1).all())}; all before {LR8_EFF}: {bool((T.date[dif] < LR8_EFF).all())}; "
  f"multi-part exits before {LR8_EFF} with NO difference: "
  f"{int((T.has_exit_parts.eq(1) & (T.date < LR8_EFF) & ~dif).sum())}. Rows on / after {LR8_EFF} keep the booked "
  f"`pnl_adj` on both bases (difference there: {int((dif & (T.date >= LR8_EFF)).sum())}).")
if dif.any():
    w(f"- Size of the correction (v3 − v2 basis, R, cost only): median {d[dif].median():+.4f}, min {d[dif].min():+.4f}, "
      f"max {d[dif].max():+.4f}, largest |difference| {d[dif].abs().max():.3f}R (published: 0.10R); v3 lower on "
      f"{int((d[dif] < 0).sum())}, higher on {int((d[dif] > 0).sum())}.")
    er = T.exit_reason[dif].fillna("(none)").value_counts()
    w("- By `exit_reason`: " + ", ".join(f"{k} {v}" for k, v in er.items()) + f"; sessions {T.date[dif].min()}.."
      f"{T.date[dif].max()} ({T.date[dif].nunique()} sessions); setups touched {T.strategy[dif].nunique()}.")
oos0 = days[21] if len(days) > 21 else None
w(f"- In the expected OOS window (from {oos0}): **{int((dif & (T.date >= oos0)).sum())} differing lots** (PREREG "
  f"section 9.3 expected none or few; they sit in {T.date[dif & (T.date >= oos0)].nunique()} sessions up to "
  f"{T.date[dif].max()}, {pct((dif & (T.date >= oos0)).sum() / (T.date >= oos0).sum(), 2)} of OOS lots); in the "
  f"sessions before it (training only): {int((dif & (T.date < oos0)).sum())}.")
w("- The six running-record columns (`setup_*_prior`, `fam_*_prior`) are built on the v3 `r`, so they differ "
  "slightly from v2's after the first re-costed lot of a setup / family. They feed the W6 baseline only.")
res["cost_basis"] = dict(differ=int(dif.sum()), has_exit_parts=int(T.has_exit_parts.sum()),
                         differ_oos=int((dif & (T.date >= oos0)).sum()))

# =========================================================================== 3. decision-time fields
w()
w("## 3. Entry-time fields (from the `signals` row / `signals.info`, never `trades.meta`)")
w()
w(f"- Lots with no `signals` row for their broker order: **{int(T.sig_missing.sum())}**; `ref_price` missing "
  f"(decision-time geometry then uses the fill): **{int(T.ref_missing.sum())}**; `spread_bps` missing "
  f"{int(T.spread_bps.isna().sum())}; `sig_ts` missing {int(T.sig_ts.isna().sum())}.")
late = (T.sig_ts > T.entry_time)
w(f"- Signal time after the entry fill time: **{int(late.sum())}** lots (must be 0); entry − signal time: median "
  f"{(T.entry_time - T.sig_ts).dt.total_seconds().median():.1f} s, p99 "
  f"{(T.entry_time - T.sig_ts).dt.total_seconds().quantile(0.99):.1f} s.")
ds_ = (T.stop - T.sig_stop).abs() > 1e-6
dt_ = ((T.target - T.sig_target).abs() > 1e-6) | (T.target.isna() != T.sig_target.isna())
dt_ = dt_ & T.sig_missing.eq(0)
w(f"- The lot's journal `stop` differs from the signal row's `stop` on **{int(ds_.sum()):,}** lots "
  f"({pct(ds_.mean(), 2)}); `target` differs (or is present on one side only) on **{int(dt_.sum()):,}** "
  f"({pct(dt_.mean(), 2)}). The registered `*_dec` formulas use the journal's `stop` / `target` with the decision's "
  f"`ref_price` (as skeptic_leak.py); `sig_stop` / `sig_target` are stored for the skeptic (audit).")
if ds_.any():
    rel = ((T.stop - T.sig_stop).abs() / T.stop_dist)[ds_]
    w(f"  - Where the stop differs: |journal stop − signal stop| / `stop_dist` median {rel.median():.3f}, p95 "
      f"{rel.quantile(0.95):.3f}; lots {int(ds_.sum()):,} in {T.strategy[ds_].nunique()} setups, "
      f"{T.date[ds_].min()}..{T.date[ds_].max()}.")
w(f"- `slip_r` = side × (fill − ref) / `stop_dist` (audit only, never an input): present on "
  f"{int(T.slip_r.notna().sum()):,} lots; exactly 0 on {int((T.slip_r == 0).sum()):,}; p1 / p5 / p25 / p50 / p75 / "
  f"p95 / p99: {q(T.slip_r)}. Not crossed with `r` here.")
w(f"- **Fill-built inputs (flagged):** {', '.join('`' + c + '`' for c in v3.FILL_BUILT)}. Each has a decision-time "
  f"twin (`*_dec`). How far the pair is apart (fill version − decision version):")
w()
w("| fill-built | decision-time | lots where they differ | median abs difference | p95 abs difference |")
w("|---|---|---|---|---|")
for a, b in zip(v3.FILL_BUILT, v3.DEC_COLS):
    x = (T[a] - T[b]).abs()
    w(f"| `{a}` | `{b}` | {int((x > 1e-12).sum()):,} ({pct((x > 1e-12).mean())}) | {x.median():.4f} | "
      f"{x.quantile(0.95):.4f} |")
w()
w("- W1 / W2 / W3 / W4 / W7 and the nulls use GEOD (8) + STATE (16) = the 24 columns of PREREG section 5; none of "
  "them is fill-built, a running record, a setup id, a family code or an account (asserted in the builder).")

# =========================================================================== 4. price basis
w()
w("## 4. Price basis (v1 correction, checked on every lot)")
w()
f = T.basis_f
w(f"- Lots with a 5-minute bar containing the entry: {int(f.notna().sum()):,} of {n:,} (v2: 47,800); without one: "
  f"{int(f.isna().sum())}.")
w(f"- Entry / bar mid before repair: within ±2% on {pct(((f - 1).abs() < 0.02).sum() / f.notna().sum(), 2)} of lots; "
  f"outside 0.8..1.25: {int(((f < 0.8) | (f > 1.25)).sum())} (v2: 194).")
sf = T[T.split_fix == 1]
w(f"- **Split-basis lots repaired: {len(sf)} ({pct(len(sf) / n, 2)}) in {sf.symbol.nunique()} symbols** (v2, bars "
  f"pulled 2026-12-30: 195 lots, 17 symbols); in the expected OOS window: {int((sf.date >= oos0).sum())} (v2: 77).")
w()
w("| symbol | px_factor | lots | first..last date |")
w("|---|---|---|---|")
for s, g in sf.groupby("symbol"):
    w(f"| {s} | {g.px_factor.iloc[0]:g} | {len(g)} | {g.date.min()}..{g.date.max()} |")
w()
r2 = f / T.px_factor
w(f"- After repair, entry / (bar mid × px_factor): within ±2% on {pct(((r2 - 1).abs() < 0.02).sum() / r2.notna().sum(), 2)}, "
  f"max deviation {pct((r2 - 1).abs().max())}; unsettled (outside 0.8..1.25, dropped): "
  f"{info['dropped_basis_unsettled']}.")
dv = ~np.isclose(T.dist_vwap_atr, T.dist_vwap_atr_v0, rtol=0, atol=1e-12, equal_nan=True)
w(f"- `dist_vwap_atr` (bar basis) differs from v0's value on {int(dv.sum())} lots, all split-repaired: "
  f"{bool((T.split_fix[dv] == 1).all())}. `ref_price` is on the journal's basis like the fill, so `*_dec` needs "
  f"no further repair (`dist_vwap_atr_dec` divides the fill-to-ref step by `px_factor`).")

# =========================================================================== 5. missingness
w()
w("## 5. Missingness by column (no relation to any outcome computed)")
w()
V2MISS = {"tgt_r": 11093, "spread_bps": 3, "stop_cost_r": 29459, "setup_avg_prior": 1469, "setup_last10_prior": 1469,
          "fam_avg_prior": 253, "or_pos": 5, "stop_atr": 2, "gap_pct": 2, "gap_atr": 2, "atr_pct_prior": 2,
          "log_adv": 2, "ret5d_prior": 2, "dist_vwap_atr": 2, "from_open_atr": 2, "range_so_far_atr": 2,
          "rvol_so_far": 2}
isoos = T.date >= oos0
w("| column | role | missing | share | missing in expected OOS | v2 missing |")
w("|---|---|---|---|---|---|")
for c in v3.FEATURES + v3.DEC_COLS:
    role = ("GEOD" if c in v3.GEOD else "STATE" if c in v3.STATE else "W6 only (running record)" if c in v3.FORM_COLS
            else "fill-built (W5 / W6)" if c in v3.FILL_BUILT else "")
    m = T[c].isna()
    v2m = V2MISS.get(c, 0) if c in v3.FEATURES else "—"
    w(f"| `{c}` | {role} | {int(m.sum()):,} | {pct(m.mean(), 2)} | {int((m & isoos).sum()):,} "
      f"({pct((m & isoos).sum() / isoos.sum(), 2)}) | {v2m if isinstance(v2m, str) else f'{v2m:,}'} |")
w()
num = T[v3.FEATURES + v3.DEC_COLS].astype(float)
infc = [c for c in num.columns if np.isinf(num[c]).any()]
mm = [c for c in v3.FEATURES if c in V2MISS or True]
diffm = [c for c in v3.FEATURES if int(T[c].isna().sum()) != V2MISS.get(c, 0)]
w(f"- Missing counts of the 30 v0 / v2 inputs identical to v2's BUILD_CHECKS table: "
  f"**{not diffm}**{'' if not diffm else ' (different: ' + ', '.join(diffm) + ')'}. Columns with an infinite value: "
  f"{', '.join(infc) if infc else 'none'}.")
sc = T.stop_cost_r.isna()
w(f"- `stop_cost_r` is date-dependent (the field did not exist before 2026-10-30): missing on "
  f"{pct(sc[T.date < '2026-10-30'].mean(), 0)} of lots before 2026-10-30, {pct(sc[(T.date >= '2026-10-30') & (T.date <= '2026-11-13')].mean(), 0)} "
  f"from 2026-10-30 to 2026-11-13, {pct(sc[T.date >= '2026-11-16'].mean(), 0)} from 2026-11-16. Its missing flag "
  f"carries a date; inside one (setup, session) cell it is whatever decides the field is written (GEOD input: the "
  f"skeptic's permutation audit covers it).")
w(f"- `tgt_r_dec` is missing exactly where the lot has no target: "
  f"{bool((T.tgt_r_dec.isna() == T.target.isna()).all())} ({int(T.target.isna().sum()):,} lots).")
audm = {c: int(T[c].isna().sum()) for c in v3.OUTCOME_COLS + v3.AUDIT_COLS + v3.EXTRA_AUDIT if T[c].isna().any()}
w("- Outcome / audit columns with any missing value: "
  + (", ".join(f"`{k}` {v:,}" for k, v in audm.items()) if audm else "none") + ".")

# =========================================================================== 6. point in time
w()
w("## 6. Point-in-time audit")
w()
gap = (T.feat_bar_end - T.entry_time).dt.total_seconds()
w(f"- Every row: feature bar end − entry: max **{gap.max():.1f} s** (must be ≤ 0; rows with a feature bar "
  f"{int(gap.notna().sum()):,}). Asserted in the builder. The bar that contains the entry is used by no feature.")
w(f"- `day_lots_before`, `setup_lots_today_before`, `sym_lots_today_before` count lots ENTERED earlier that "
  f"session (cumulative counts in entry order; they rise through a cell: PREREG Addendum A1 handles this in "
  f"scoring). Lots sharing an entry timestamp to the microsecond with another lot of the same session: "
  f"{int(T.duplicated(['date', 'entry_time'], keep=False).sum()):,}.")
chk = {"r_gross": (T.side * (T.exit - T.entry) / T.stop_dist - T.r_gross).abs().max(),
       "stop_pct": (T.stop_dist / T.entry * 100 - T.stop_pct).abs().max(),
       "stop_pct_dec (ref present)": ((T.ref_price - T.stop).abs() / T.ref_price * 100 - T.stop_pct_dec)[T.ref_missing == 0].abs().max(),
       "log_price_dec": (np.log(T.ref_price.where(T.ref_price.notna(), T.entry).clip(lower=0.5)) - T.log_price_dec).abs().max()}
w("- Recomputed from the stored audit columns, largest abs difference: "
  + ", ".join(f"`{k}` {v:.1e}" for k, v in chk.items()) + ".")
# spot check of the entry-time fields against the raw signals rows
rng = np.random.default_rng(20261231)
pick = T.iloc[np.sort(rng.choice(n, 20, replace=False))]
okk = 0
rows = []
for _, r in pick.iterrows():
    a, tid = r.lot_id.split(":")
    br = BRANCHES[a]
    con = sqlite3.connect(f"file:{jdir / ('journal.db' if br == 'mcf-data' else br + '.db')}?mode=ro", uri=True)
    boid, tdate = con.execute("SELECT broker_order_id, date FROM trades WHERE id = ? AND run_id = 1 AND date <= ?",
                              (int(tid), LAST)).fetchone()
    s = con.execute("SELECT ref_price, ts, info FROM signals WHERE run_id = 1 AND status = 'submitted' AND "
                    "broker_order_id = ? AND day <= ?", (boid, LAST)).fetchone()
    con.close()
    try:
        inf = json.loads(s[2]) if s else {}
    except Exception:  # noqa: BLE001
        inf = {}
    a1 = s is not None and (pd.isna(r.ref_price) and s[0] is None or abs((s[0] or 0) - r.ref_price) < 1e-9)
    a2 = (inf.get("spread_bps") is None and pd.isna(r.spread_bps)) or abs(float(inf.get("spread_bps") or 0) - r.spread_bps) < 1e-9
    a3 = (inf.get("stop_cost_r") is None and pd.isna(r.stop_cost_r)) or abs(float(inf.get("stop_cost_r") or 0) - (0 if pd.isna(r.stop_cost_r) else r.stop_cost_r)) < 1e-9
    a4 = s is not None and pd.Timestamp(s[1]).tz_convert(ET) <= r.entry_time
    okk += int(a1 and a2 and a3 and a4)
    rows.append(f"| {r.lot_id} | {r.strategy} | {r.symbol} | {int(r.side):+d} | {r.entry_time:%Y-%m-%d %H:%M:%S} | "
                f"{r.feat_bar_end:%H:%M} | {'yes' if a4 else 'NO'} | {'yes' if a1 else 'NO'} | {'yes' if a2 else 'NO'} | "
                f"{'yes' if a3 else 'NO'} | {int(r.twin_n)} | {int(r.sym_seq)} |")
w()
w("**Spot check, 20 random lots (`default_rng(20261231)`), entry-time fields against the raw `signals` rows.**")
w()
w("| lot | setup | symbol | side | entry time (ET) | feat end | signal ts ≤ entry | ref_price = signals | "
  "spread_bps = signals.info | stop_cost_r = signals.info | twin_n | sym_seq |")
w("|---|---|---|---|---|---|---|---|---|---|---|---|")
out.extend(rows)
w()
w(f"- All 20 lots pass every column: **{okk == 20}**.")

# =========================================================================== 7. twins
w()
w("## 7. Twin groups (`twin_key` = symbol | date | side | entry minute)")
w()
tw = T.twin_n > 1
g = T.groupby("twin_key").agg(k=("strategy", "nunique"), a=("acct", "nunique"), nn=("lot_id", "size"))
w(f"- Lots with a twin: **{int(tw.sum()):,} of {n:,} = {pct(tw.mean())}** (whole window); in the "
  f"expected OOS window {pct(tw[isoos].mean())} (published for v2's scored OOS lots: 23.3%). Twin groups (size ≥ 2): {int((g.nn > 1).sum()):,}; distinct "
  f"`twin_key` values (= rows after collapsing twins): **{len(g):,}** ({pct(len(g) / n)} of lots).")
vc = T.twin_n.value_counts().sort_index()
w("- Lots by group size: " + ", ".join(f"{k}: {v:,}" for k, v in vc.head(8).items())
  + (f", larger: {int(vc.iloc[8:].sum()):,} (max {int(vc.index.max())})" if len(vc) > 8 else "") + ".")
w(f"- Every twin group has as many setups as lots (twins are always in DIFFERENT setups, so they never share a "
  f"(setup, session) cell): **{bool((g.k == g.nn).all())}**. Twin groups spanning 2+ accounts: "
  f"{pct((g.a[g.nn > 1] > 1).mean())}.")
w(f"- `sym_seq` (order of the lot within setup, symbol, session): 0 on {int((T.sym_seq == 0).sum()):,} lots "
  f"({pct((T.sym_seq == 0).mean())}), 1 on {int((T.sym_seq == 1).sum()):,}, ≥ 2 on {int((T.sym_seq >= 2).sum()):,} "
  f"(max {int(T.sym_seq.max())}).")
res["twins"] = dict(share=float(tw.mean()), groups=int(len(g)))

# =========================================================================== 8. lots per setup
w()
w("## 8. Lots per setup and per family (counts only)")
w()
ps = T.groupby("strategy").size().sort_values(ascending=False)
pso = T[isoos].groupby("strategy").size()
w(f"- Lots per setup, whole window ({len(ps)} setups): min {ps.min()}, p25 {ps.quantile(.25):.0f}, median "
  f"{ps.median():.0f}, p75 {ps.quantile(.75):.0f}, p90 {ps.quantile(.9):.0f}, max {ps.max():,}. Setups with ≥ 30 "
  f"lots: {int((ps >= 30).sum())}; ≥ 100: {int((ps >= 100).sum())} (published: 130); ≥ 300: "
  f"{int((ps >= 300).sum())}; ≥ 1,000: {int((ps >= 1000).sum())}.")
w(f"- The ten largest setups hold {int(ps.head(10).sum()):,} lots = {pct(ps.head(10).sum() / n)} (published: "
  f"about 20%); the 50 largest {pct(ps.head(50).sum() / n)}.")
w(f"- Expected OOS window: {int(isoos.sum()):,} lots in {len(pso)} setups; setups with ≥ 30 OOS lots "
  f"{int((pso >= 30).sum())}, ≥ 100: {int((pso >= 100).sum())}; ten largest {pct(pso.sort_values().tail(10).sum() / isoos.sum())}.")
sps = T.groupby("strategy")["date"].nunique()
w(f"- Sessions traded per setup: median {sps.median():.0f}, p25 {sps.quantile(.25):.0f}, p75 "
  f"{sps.quantile(.75):.0f}, max {sps.max()}; setups traded in ≥ 15 sessions: {int((sps >= 15).sum())}.")
pf = T.groupby("family").size().sort_values(ascending=False)
w(f"- Families: {len(pf)}; lots per family median {pf.median():.0f}, max {pf.max():,}; families with ≥ 30 lots "
  f"{int((pf >= 30).sum())}; the largest five: " + ", ".join(f"{k} {v:,}" for k, v in pf.head(5).items()) + ".")
w(f"- Sides: long {int((T.side == 1).sum()):,}, short {int((T.side == -1).sum()):,}; entries at or after 15:00: "
  f"{int((T.mins_from_open >= 330).sum()):,}; early-close sessions (2026-11-27, 2026-12-24): "
  f"{int(T.date.isin(EARLY_CLOSE).sum()):,} lots; Graveyard-journal lots: {int((T.acct == 'graveyard').sum()):,} "
  f"({int(((T.acct == 'graveyard') & isoos).sum()):,} in OOS).")

# =========================================================================== 9. folds and cells
w()
w("## 9. Walk-forward folds and (setup, session) cells (counts only; nothing scored)")
w()
folds = []
s = 21
while s < len(days):
    folds.append((days[:s - 1], days[s:s + 5]))
    s += 5
oos_days = [d_ for _, te in folds for d_ in te]
w(f"- Folds (20 training sessions, 1-session purge, 5-session blocks, expanding): **{len(folds)}**; OOS sessions "
  f"**{len(oos_days)}**, {oos_days[0]}..{oos_days[-1]} (PREREG expected 36 sessions 2026-11-04..2026-12-24, 8 "
  f"folds); OOS lots **{int(T.date.isin(oos_days).sum()):,}**. Before ARENA ({ARENA}): "
  f"{sum(d_ < ARENA for d_ in oos_days)} sessions / {int((T.date.isin(oos_days) & (T.date < ARENA)).sum()):,} lots; "
  f"from ARENA: {sum(d_ >= ARENA for d_ in oos_days)} sessions / "
  f"{int((T.date.isin(oos_days) & (T.date >= ARENA)).sum()):,} lots.")
w()
w("| fold | training sessions | training lots | training setups | purged session | test sessions | test lots | "
  "test setups | test lots whose setup has 0 training lots | ... 1-29 training lots | ... ≥ 30 |")
w("|---|---|---|---|---|---|---|---|---|---|---|")
for i, (tr, te) in enumerate(folds, 1):
    A, Bt = T[T.date.isin(tr)], T[T.date.isin(te)]
    ntr = Bt.strategy.map(A.groupby("strategy").size()).fillna(0)
    w(f"| {i} | {len(tr)} ({tr[0]}..{tr[-1]}) | {len(A):,} | {A.strategy.nunique()} | {days[len(tr)]} | "
      f"{len(te)} ({te[0]}..{te[-1]}) | {len(Bt):,} | {Bt.strategy.nunique()} | {int((ntr == 0).sum()):,} | "
      f"{int(((ntr > 0) & (ntr < 30)).sum()):,} | {int((ntr >= 30).sum()):,} |")
w()
w("- A test lot whose setup has no training lot gets m(setup) = the all-training mean (shrink weight 20) and, in "
  "W2, family or all-rows statistics; the counts above are what those fallbacks apply to.")


def cells(X: pd.DataFrame, min_lots: int = 5) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(setup, session) cells: n = lots, const = `r` constant in the cell. Eligible: n >= min_lots and not const.
    Session eligible: >= 3 eligible cells holding >= 30 lots together (PREREG section 7)."""
    c = X.groupby(["date", "strategy"])["r"].agg(n="size", lo="min", hi="max").reset_index()
    c["const"] = c.hi == c.lo
    c["elig"] = (c.n >= min_lots) & ~c.const
    sd = c[c.elig].groupby("date").agg(cells=("n", "size"), lots=("n", "sum"))
    sd = sd.reindex(sorted(X.date.unique())).fillna(0).astype(int)
    sd["elig"] = (sd.cells >= 3) & (sd.lots >= 30)
    return c, sd


O = T[T.date.isin(oos_days)]
C, SD = cells(O)
bins = [(1, 1), (2, 4), (5, 9), (10, 19), (20, 49), (50, 99), (100, 10**9)]
w()
w(f"**OOS cells** (one setup in one session): {len(C):,} cells from {O.strategy.nunique()} setups over "
  f"{O.date.nunique()} sessions.")
w()
w("| lots in the cell | cells | lots | share of OOS lots |")
w("|---|---|---|---|")
for a, b in bins:
    m = (C.n >= a) & (C.n <= b)
    lab = f"{a}" if a == b else (f"{a}-{b}" if b < 10**9 else f"{a}+")
    w(f"| {lab} | {int(m.sum()):,} | {int(C.n[m].sum()):,} | {pct(C.n[m].sum() / len(O))} |")
w()
w(f"- Cell size (lots): median {C.n.median():.0f}, p75 {C.n.quantile(.75):.0f}, p90 {C.n.quantile(.9):.0f}, max "
  f"{C.n.max()}. Cells with ≥ 5 lots: {int((C.n >= 5).sum()):,}; of those with a constant `r` (not eligible): "
  f"{int(((C.n >= 5) & C.const).sum())}.")
E = C[C.elig]
es = SD[SD.elig]
cov = E[E.date.isin(es.index)]
covset = cov.groupby("strategy")["n"].sum()
w(f"- **Eligible cells (≥ 5 lots, non-constant `r`): {len(E):,}, holding {int(E.n.sum()):,} lots.** Eligible "
  f"sessions (≥ 3 eligible cells with ≥ 30 lots together): **{len(es)} of {len(SD)}** (coverage guard needs ≥ 20). "
  f"Not eligible: {', '.join(SD.index[~SD.elig]) if (~SD.elig).any() else 'none'}.")
w(f"- **Covered: {int(cov.n.sum()):,} of {len(O):,} OOS lots = {pct(cov.n.sum() / len(O))}**, in {len(cov):,} cells "
  f"from {cov.strategy.nunique()} of {O.strategy.nunique()} OOS setups. Per eligible session: covered lots median "
  f"{es.lots.median():.0f} (min {es.lots.min()}, max {es.lots.max()}), eligible cells median {es.cells.median():.0f} "
  f"(min {es.cells.min()}, max {es.cells.max()}). The pre-scoring review's synthetic MDE assumed about 790 covered "
  f"lots in about 58 cells a session.")
w(f"- Setups with ≥ 30 covered OOS lots (the per-setup reading and the PASS setup-share condition): "
  f"**{int((covset >= 30).sum())}**; ≥ 100: {int((covset >= 100).sum())}; families among them: "
  f"{O[O.strategy.isin(covset[covset >= 30].index)].family.nunique()}.")
k = np.floor(cov.n / 4 + 0.5).clip(lower=1)
w(f"- P-GAP top group size k = floor(n/4 + 0.5): total top lots {int(k.sum()):,} ({pct(k.sum() / cov.n.sum())} of "
  f"covered lots); cells with k = 1: {int((k == 1).sum()):,}.")
pre, post = es[es.index < ARENA], es[es.index >= ARENA]
w(f"- ARENA halves: before {ARENA}: {len(pre)} eligible sessions, {int(pre.lots.sum()):,} covered lots, "
  f"{int(pre.cells.sum()):,} cells; from {ARENA}: {len(post)} eligible sessions, {int(post.lots.sum()):,} covered "
  f"lots, {int(post.cells.sum()):,} cells.")
w()
w("| OOS session | lots | cells | eligible cells | covered lots | share | eligible |")
w("|---|---|---|---|---|---|---|")
lots_d, cells_d = O.groupby("date").size(), C.groupby("date").size()
for d_ in SD.index:
    w(f"| {d_}{' (early close)' if d_ in EARLY_CLOSE else ''} | {lots_d[d_]:,} | {cells_d[d_]:,} | {SD.cells[d_]} | "
      f"{SD.lots[d_]:,} | {pct(SD.lots[d_] / lots_d[d_])} | {'yes' if SD.elig[d_] else 'NO'} |")
w()
w("**Coverage of the pre-listed secondary and robustness lines (same rules, counts only):**")
w()
w("| line | lots kept | eligible cells | eligible sessions | covered lots | setups with ≥ 30 covered lots |")
w("|---|---|---|---|---|---|")


def line(name, X, min_lots=5):
    c, sd = cells(X, min_lots)
    e = c[c.elig & c.date.isin(sd.index[sd.elig])]
    cs = e.groupby("strategy")["n"].sum()
    w(f"| {name} | {len(X):,} | {len(e):,} | {int(sd.elig.sum())} | {int(e.n.sum()):,} | {int((cs >= 30).sum())} |")
    return int(sd.elig.sum())


line("primary (cells ≥ 5 lots)", O)
line("S1: cells ≥ 10 lots", O, 10)
line("S1: cells ≥ 20 lots", O, 20)
h = O.lot_id.map(lambda x: hashlib.md5(x.encode()).hexdigest())
keep = O.assign(_h=h).sort_values(["twin_key", "_h"]).drop_duplicates("twin_key").index
line("twins collapsed (smallest md5 of `lot_id` per `twin_key`)", O.loc[np.sort(keep)])
line("first lot per (setup, symbol, session) (`sym_seq` = 0)", O[O.sym_seq == 0])
line("before ARENA", O[O.date < ARENA])
line("from ARENA", O[O.date >= ARENA])
line("longs", O[O.side == 1])
line("shorts", O[O.side == -1])
line("Graveyard-journal lots dropped", O[O.acct != "graveyard"])
line("entries at or after 15:00 dropped", O[O.mins_from_open < 330])
line("early-close sessions dropped", O[~O.date.isin(EARLY_CLOSE)])
line("split-repaired lots dropped", O[O.split_fix == 0])
top10 = O.groupby("strategy").size().sort_values().tail(10).index
line("ten largest OOS setups dropped", O[~O.strategy.isin(top10)])
w()
blk = {d_: i for i, (_, te) in enumerate(folds, 1) for d_ in te}
bc = O.assign(block=O.date.map(blk)).groupby(["block", "strategy"]).size()
w(f"- S3 block cells ((setup, 5-session test block) with ≥ 20 lots): {int((bc >= 20).sum()):,} cells holding "
  f"{int(bc[bc >= 20].sum()):,} lots, in {bc[bc >= 20].index.get_level_values(0).nunique()} blocks.")
w(f"- Same-setup share of within-session lot pairs (OOS): "
  f"{pct((C.n * (C.n - 1) / 2).sum() / (lots_d * (lots_d - 1) / 2).sum())} "
  f"({int((C.n * (C.n - 1) / 2).sum()):,} same-setup pairs; published for v2's scored lots: 3.3%, 254,128 pairs).")
res["cells"] = dict(oos_sessions=len(oos_days), oos_lots=len(O), eligible_cells=int(len(E)),
                    eligible_sessions=int(len(es)), covered_lots=int(cov.n.sum()),
                    setups_30_covered=int((covset >= 30).sum()))

# =========================================================================== 10. deviations
w()
w("## 10. Deviations from v2 and from PREREG")
w()
w("1. **Bars were pulled again (2026-12-31)**: the scratch cache was empty. Same requests as v2's builder "
  "(`v2_build_dataset.pull`, imported unchanged), so split adjustments are as of 2026-12-31 (section 4).")
w("2. **Journals were fetched with `git fetch --depth 1 origin <branch>`** and read with `git show "
  "FETCH_HEAD:journal.db` (the worktree's repository is shallow; a full-history fetch of a data branch did not "
  "finish in 5 minutes). Same file content as `origin/<branch>:journal.db` at the fetch time; the journals also "
  "hold sessions after 2026-12-24, which the SQL fence leaves unread (section 1).")
w("3. **`mcf.research.meta.entry_meta` does not exist in this tree** (named in the dispatch brief). `r` is costed "
  "by `mcf.costs.cost_r_lr8` on a frame whose `meta` is `trades.meta`; `cost_r_lr8` parses `exit_parts=` itself "
  "(`mcf.costs.parts_from_row`). As PREREG section 3.")
w("4. **Extra audit columns beyond PREREG section 10, none an input:** `sig_stop`, `sig_target` (the signal row's "
  "own levels), `sig_missing`, `basis_f` (entry / bar mid before repair), `shares`.")
w("5. **v2's label columns are not built** (`mfe_*`, `nw_*`, NWFORM): KM-03 has no never-worked label. `r_gross`, "
  "`hold_min`, `stop_dist` are computed with v2's formulas.")
w("6. **`*_dec` use the journal's `stop` / `target`** (PREREG formula, as skeptic_leak.py). Section 3 compares them "
  "with the signal row's own levels (`sig_stop` / `sig_target`).")
w("7. **Cost-basis differences inside the OOS window are not 'none or few'** (PREREG section 9.3): see section 2. "
  "The one-line check of W1 on the v2 basis is already pre-listed there.")
w("8. The six running-record columns are built on the v3 `r` (PREREG section 10), so they are not bit-identical "
  "to v2's. W6 only.")
w()
w("No model was fitted and no score exists. Nothing here changes an order, filter, gate, exit, size, setup or "
  "config, and nothing here is or may be read as a live per-setup filter.")

(HERE / "BUILD_CHECKS.md").write_text("\n".join(out) + "\n")
Path(ds + ".checks.json").write_text(json.dumps(res, indent=1, default=str))
print(json.dumps(res, indent=1, default=str))
