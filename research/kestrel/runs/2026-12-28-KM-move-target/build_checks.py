"""KM-01 build checks for the v1 dataset: data integrity ONLY (no model, no score, no per-setup statistic).

    python research/kestrel/runs/2026-12-28-KM-move-target/build_checks.py <v1.parquet> <v0.parquet> <cache dir> <out.md>

Educational only - not financial advice. Source: Live lots (paper fills) + cached Alpaca SIP 5-minute bars.
"""
import sys

import numpy as np
import pandas as pd

ET = "America/New_York"
v1p, v0p, cache, outp = sys.argv[1:5]
T = pd.read_parquet(v1p)
V = pd.read_parquet(v0p)
B = pd.read_parquet(f"{cache}/m5.parquet")
B["bar_end"] = B["timestamp"] + pd.Timedelta(minutes=5)
FEATS = [c for c in V.columns if c not in ("strategy", "family", "symbol", "acct", "date", "entry_time", "exit_reason", "r")]
TG = ["move30_atr", "move60_atr", "move30_r", "move60_r", "move30_atr_adj", "move60_atr_adj", "r_gross", "r"]
RAW = ["move30_atr_raw", "move60_atr_raw", "move30_r_raw", "move60_r_raw"]
o = []
w = o.append
w("Educational only — not financial advice\n")
w("# KM-01 — v1 dataset build checks (2026-12-28)\n")
w("Data integrity only: no model was trained and no score was computed. Source: **Live** lots (paper fills, run 1, "
  "ten journals, identical signals once, LR8 cost basis on `r`) + cached Alpaca SIP 5-minute bars. Labels are returns "
  "measured on bars, not a simulator. Window 2026-10-06..2026-12-24; ARENA rules from session 2026-12-02 and LR8 costs "
  "(effective 2026-11-12, applied to every row) sit inside it.\n")
w(f"- Builder: `research/kestrel/model/v1_build_dataset.py`; dataset: `{v1p}` (scratch, not in git)\n")

# ---- 1 rows / identity
w("## 1. Rows and identity with v0\n")
same_key = all((V[c].fillna("") == T[c].fillna("")).all() for c in ["strategy", "symbol", "date", "acct", "family"]) \
    and (V.entry_time.values == T.entry_time.values).all()
maxdr = float(np.abs(V.r.values - T.r.values).max())
fdiff = {c: float(np.nanmax(np.abs(V[c].astype(float).values - T[c].astype(float).values))) for c in FEATS}
nanpat = all((V[c].isna().values == T[c].isna().values).all() for c in FEATS)
w(f"- v1 rows {len(T):,}; v0 rows {len(V):,}; setups {T.strategy.nunique()}; sessions {T.date.nunique()}; "
  f"dates {T.date.min()}..{T.date.max()}")
w(f"- row-for-row key match (strategy, symbol, date, acct, family, entry_time): **{same_key}**")
w(f"- max |r_v1 − r_v0| = {maxdr:.2e}; {len(FEATS)} features: max abs difference {max(fdiff.values()):.2e}, "
  f"NaN pattern identical: **{nanpat}**")
lock = int(((T.date >= "2024-11-01") & (T.date <= "2025-02-28")).sum())
w(f"- rows after 2026-12-24: **{int((T.date > '2026-12-24').sum())}**; rows in the locked block 2024-11-01..2025-02-28: "
  f"**{lock}**; bar cache dates {B.date.min()}..{B.date.max()} (none after 12-24, none in the locked block: "
  f"{bool(B.date.max() <= '2026-12-24' and B.date.min() > '2025-02-28')})")
D = pd.read_parquet(f"{cache}/daily.parquet")
w(f"- daily cache dates {D.date.min()}..{D.date.max()}")
k = T.strategy + "|" + T.symbol + "|" + T.date + "|" + T.entry_time.dt.strftime("%H:%M")
w(f"- duplicate dedup keys (strategy|symbol|date|HH:MM): {int(k.duplicated().sum())}\n")

# ---- 2 coverage
w("## 2. Target coverage\n")
w("| column | non-NaN rows | coverage | NaN |\n|---|---|---|---|")
for c in TG:
    n = int(T[c].notna().sum())
    w(f"| `{c}` | {n:,} | {n / len(T):.4%} | {len(T) - n} |")
w("")
bad_atr = int((~(np.isfinite(T.atr_usd) & (T.atr_usd > 0))).sum())
bad_stop = int((~(np.isfinite(T.stop_dist) & (T.stop_dist > 0))).sum())
w(f"- ATR$ not finite or ≤ 0: {bad_atr}; stop_dist not finite or ≤ 0: {bad_stop}")
for h in (30, 60):
    w(f"- H={h}: no usable label bar (p{h} NaN) {int(T[f'p{h}'].isna().sum())}; `miss_{h}` {int(T[f'miss_{h}'].sum())}; "
      f"`trunc_{h}` {int(T[f'trunc_{h}'].sum())} ({T[f'trunc_{h}'].mean():.2%}); `stale_{h}` {int(T[f'stale_{h}'].sum())} "
      f"({T[f'stale_{h}'].mean():.3%}); SPY window NaN {int(T[f'spy_ret{h}'].isna().sum())}")
w(f"- SPY(t0) taken from SPY's first open (no SPY bar closed before entry): {int(T.spy_t0_is_open.sum())}")
ec = T[T.date.isin(["2026-11-27", "2026-12-24"])]
w(f"- early-close sessions (C = 13:00): 2026-11-27 {int((T.date == '2026-11-27').sum())} lots, 2026-12-24 "
  f"{int((T.date == '2026-12-24').sum())} lots; of these trunc_60 {int(ec.trunc_60.sum())}, trunc_30 {int(ec.trunc_30.sum())}; "
  f"latest label bar end used on them {ec.label_bar_end60.dt.strftime('%H:%M').max()}")
w(f"- latest label bar end used on normal sessions: {T[~T.date.isin(['2026-11-27', '2026-12-24'])].label_bar_end60.dt.strftime('%H:%M').max()}")
w(f"- lots entered at or after 15:00 ET: {int((T.mins_from_open >= 330).sum())}; entered at/after the session close: "
  f"{int((T.entry_time >= T.session_close).sum())}")
lag = (T.entry_time + pd.Timedelta(minutes=60)).where(T.entry_time + pd.Timedelta(minutes=60) < T.session_close, T.session_close)
gap = (lag - T.label_bar_end60).dt.total_seconds() / 60
w(f"- minutes between the 60-min window end and the label bar used: median {gap.median():.2f}, p95 {gap.quantile(.95):.2f}, "
  f"max {gap.max():.2f} (5-minute closes, so < 5 unless stale)")
el = (T.label_bar_end60 - T.entry_time).dt.total_seconds() / 60
w(f"- effective horizon of move60 (label bar end − entry), minutes: median {el.median():.1f}, p5 {el.quantile(.05):.1f}, "
  f"min {el.min():.1f}; move30: median {((T.label_bar_end30 - T.entry_time).dt.total_seconds() / 60).median():.1f}, "
  f"min {((T.label_bar_end30 - T.entry_time).dt.total_seconds() / 60).min():.1f}\n")

# ---- 3 point in time
w("## 3. Point-in-time audit (PREREG §9.2)\n")
w(f"- rows with a feature bar: {int(T.feat_bar_end.notna().sum()):,}; max(feature bar end − entry) = "
  f"{(T.feat_bar_end - T.entry_time).dt.total_seconds().max():.1f} s (must be ≤ 0)")
w(f"- min(first label bar end − entry) = {(T.first_label_bar_end - T.entry_time).dt.total_seconds().min():.3f} s (must be > 0); "
  f"min(label bar end 30 − entry) = {(T.label_bar_end30 - T.entry_time).dt.total_seconds().min():.3f} s; "
  f"min(label bar end 60 − entry) = {(T.label_bar_end60 - T.entry_time).dt.total_seconds().min():.3f} s")
w(f"- max(label bar end 60 − session close) = {(T.label_bar_end60 - T.session_close).dt.total_seconds().max():.0f} s (must be ≤ 0)")
w("- the label bar that contains the entry minute (starts before t0, ends after t0) IS used by labels and is NOT used by "
  "features (v0 features stop at the last bar that closed at or before t0). No bar is shared.\n")

# ---- 4 independent recomputation (plain loop, no merge_asof)
w("## 4. Independent recomputation (plain per-lot loop over the raw bar cache)\n")
G = {key: g.sort_values("timestamp") for key, g in B.groupby(["symbol", "date"])}


def brute(row, h):
    g = G.get((row.symbol, row.date))
    c_hr = 13 if row.date in ("2026-11-27", "2026-12-24") else 16
    C = pd.Timestamp(f"{row.date} {c_hr}:00", tz=ET)
    tend = min(row.entry_time + pd.Timedelta(minutes=h), C)
    if g is None:
        return np.nan, None
    u = g[(g.bar_end > row.entry_time) & (g.bar_end <= C) & (g.bar_end <= tend)]
    if not len(u):
        return np.nan, None
    return float(u.close.iloc[-1]) * row.px_factor, u


rng = np.random.default_rng(0)
idx = rng.choice(len(T), 3000, replace=False)
md = {30: 0.0, 60: 0.0}
nn = {30: 0, 60: 0}
for i in idx:
    row = T.iloc[i]
    for h in (30, 60):
        p, _ = brute(row, h)
        a = row[f"p{h}"]
        if np.isnan(p) != np.isnan(a):
            nn[h] += 1
        elif not np.isnan(p):
            m = row.side * (p - row.entry) / row.atr_usd
            md[h] = max(md[h], abs(m - row[f"move{h}_atr"]))
w(f"- 3,000 random lots (default_rng(0)): max |move30_atr − recomputed| = {md[30]:.2e}, max |move60_atr − recomputed| = "
  f"{md[60]:.2e}; NaN-pattern mismatches {nn[30]} / {nn[60]}")
rg = T.side * (T.exit - T.entry) / (T.entry - T.stop).abs()
w(f"- `r_gross` vs side × (exit − entry) / |entry − stop|: max abs diff {float((rg - T.r_gross).abs().max()):.2e}")
w(f"- `move60_r` × stop_dist / atr_usd vs `move60_atr`: max abs diff "
  f"{float((T.move60_r * T.stop_dist / T.atr_usd - T.move60_atr).abs().max()):.2e}")
adj = T.side * ((T.p60 / T.entry - 1) - (T.spy_p60 / T.spy_t0 - 1)) * T.entry / T.atr_usd
lit = T.side * (T.p60 / T.px_factor - T.entry) / (T.atr_pct_prior / 100 * T.prev_close)
w(f"- `move60_atr_raw` vs the literal PREREG formula (bar close, no basis repair): max abs diff "
  f"{float((lit - T.move60_atr_raw).abs().max()):.2e}; rows where `move60_atr` ≠ `move60_atr_raw`: "
  f"{int(((T.move60_atr - T.move60_atr_raw).abs() > 1e-9).sum())} (all have split_fix = 1: "
  f"{bool((T.split_fix[(T.move60_atr - T.move60_atr_raw).abs() > 1e-9] == 1).all())})")
w(f"- `move60_atr_adj` vs its formula: max abs diff {float((adj - T.move60_atr_adj).abs().max()):.2e}\n")

# ---- 5 distributions
w("## 5. Distribution sanity (all 47,822 Live lots, pooled; not a result, no session clustering)\n")
w("| column | n | mean | median | std | p1 | p5 | p25 | p75 | p95 | p99 | min | max |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for c in TG + RAW + ["atr_usd", "stop_dist", "spy_ret30", "spy_ret60", "hold_min"]:
    x = T[c].dropna().astype(float)
    q = x.quantile([.01, .05, .25, .75, .95, .99]).values
    f = (lambda v: f"{v:+.4f}") if not c.startswith("spy_ret") else (lambda v: f"{v * 100:+.3f}%")
    w(f"| `{c}` | {len(x):,} | {f(x.mean())} | {f(x.median())} | {f(x.std())} | " + " | ".join(f(v) for v in q)
      + f" | {f(x.min())} | {f(x.max())} |")
w("")
w(f"- |move60_atr| > 2 (outside the registered training clip): {int((T.move60_atr.abs() > 2).sum())} "
  f"({(T.move60_atr.abs() > 2).mean():.2%}); |move30_atr| > 2: {int((T.move30_atr.abs() > 2).sum())} "
  f"({(T.move30_atr.abs() > 2).mean():.2%}); |move60_r| > 3: {int((T.move60_r.abs() > 3).sum())} "
  f"({(T.move60_r.abs() > 3).mean():.2%}); |r| > 3: {int((T.r.abs() > 3).sum())} ({(T.r.abs() > 3).mean():.2%})")
w(f"- |move60_atr| > 5: {int((T.move60_atr.abs() > 5).sum())}; |move60_r| > 20: {int((T.move60_r.abs() > 20).sum())}; "
  f"|move60_r| > 10: {int((T.move60_r.abs() > 10).sum())} (tiny stops: stop_dist / entry below 0.1% on "
  f"{int((T.stop_dist / T.entry < 0.001).sum())} lots, min stop_dist {T.stop_dist.min():.4f})")
w(f"- unrepaired columns for comparison: |move60_atr_raw| > 5: {int((T.move60_atr_raw.abs() > 5).sum())}, std "
  f"{T.move60_atr_raw.std():.3f} vs {T.move60_atr.std():.3f} repaired")
w(f"- stop_dist / atr_usd: median {(T.stop_dist / T.atr_usd).median():.3f}, p5 {(T.stop_dist / T.atr_usd).quantile(.05):.3f}, "
  f"p95 {(T.stop_dist / T.atr_usd).quantile(.95):.3f} (why R-unit moves have fatter tails than ATR-unit moves)")
# entry fill vs bars (split-adjustment / symbol mismatch guard)
cur = pd.merge_asof(T[["symbol", "date", "entry_time", "entry"]].assign(_i=np.arange(len(T))).sort_values("entry_time"),
                    B[["symbol", "date", "timestamp", "low", "high"]].sort_values("timestamp"),
                    left_on="entry_time", right_on="timestamp", by=["symbol", "date"], direction="backward")
pf = T.px_factor.values[cur._i.values]
cur["low"], cur["high"] = cur.low * pf, cur.high * pf
has = cur.timestamp.notna() & ((cur.entry_time - cur.timestamp) < pd.Timedelta(minutes=5))
tol = 0.002 * cur.entry
inside = (cur.entry >= cur.low - tol) & (cur.entry <= cur.high + tol)
w(f"- entry fill vs the 5-minute bar that contains the entry (bar × px_factor): bar present for {int(has.sum()):,} lots; fill inside "
  f"[low − 0.2%, high + 0.2%] for {(inside & has).sum() / has.sum():.2%} of them (guards against split / symbol mismatch "
  f"between journal prices and split-adjusted bars)")
far = (has & ((cur.entry < cur.low * 0.97) | (cur.entry > cur.high * 1.03)))
w(f"- entry fill more than 3% outside that bar: {int(far.sum())} lots\n")

# ---- 5b price basis
w("## 5b. QUIRK FOUND: journal prices vs split-adjusted bars (price-basis repair, a deviation from the literal PREREG text)\n")
w("The bar cache is split-adjusted as of the pull date; journal fills are the prices traded on the day. For lots that "
  "traded BEFORE a later split the two are on different bases (entry 207 against bars near 69), and the literal formula "
  "side × (P − entry) / ATR$ gives moves of ±200 ATR. The builder measures `px_factor` = journal price / bar price from "
  "the entry fill and the 5-minute bar that contains it (nothing later), snaps it to the clean split ratio, and puts the "
  "bar close and ATR$ on the journal basis. The literal values are kept in `*_raw`. This was decided on data integrity "
  "alone, before any model score; analysts should record it as a post-registration correction and can drop "
  "`split_fix` = 1 lots as a sensitivity.\n")
sf = T[T.split_fix == 1]
w(f"- lots repaired: **{len(sf)}** ({len(sf) / len(T):.2%}) on {sf.symbol.nunique()} symbols, "
  f"{sf.groupby(['symbol', 'date']).ngroups} symbol-days, sessions {sf.date.min()}..{sf.date.max()}; of these in the "
  f"OOS window (from 2026-11-04): {int((sf.date >= '2026-11-04').sum())}\n")
w("| symbol | lots | px_factor (journal / bar) | last affected session | median entry | median bar-basis P60 | max abs move60_atr_raw | max abs move60_atr |\n|---|---|---|---|---|---|---|---|")
for sym, g in sf.groupby("symbol"):
    w(f"| {sym} | {len(g)} | {g.px_factor.iloc[0]:.4f} | {g.date.max()} | {g.entry.median():.2f} | "
      f"{(g.p60 / g.px_factor).median():.2f} | {g.move60_atr_raw.abs().max():.1f} | {g.move60_atr.abs().max():.3f} |")
w("")
w("- v0 FEATURE side of the same quirk (features are left identical to v0, as required): `dist_vwap_atr` mixes the "
  f"journal entry with bar VWAP / ATR$, so it is wrong on these {len(sf)} rows (|dist_vwap_atr| median "
  f"{sf.dist_vwap_atr.abs().median():.1f} vs {T[T.split_fix == 0].dist_vwap_atr.abs().median():.3f} elsewhere). The other "
  "29 features are ratios within one basis (or journal-only) and are not affected. `log_price` is on the journal basis.\n")

# ---- 6 label sanity
w("## 6. Label sanity: the move against what the lot actually booked\n")
ok = T.move60_r.notna()
w(f"- corr(`move60_r`, realised LR8 `r`): Pearson **{T.move60_r[ok].corr(T.r[ok]):+.3f}**, Spearman "
  f"**{T.move60_r[ok].corr(T.r[ok], method='spearman'):+.3f}** (n {int(ok.sum()):,}); with both clipped to ±3: Pearson "
  f"{T.move60_r[ok].clip(-3, 3).corr(T.r[ok].clip(-3, 3)):+.3f}")
w(f"- corr(`move30_r`, `r`): Pearson {T.move30_r.corr(T.r):+.3f}, Spearman {T.move30_r.corr(T.r, method='spearman'):+.3f}")
w(f"- corr(`move60_atr`, `r`): Pearson {T.move60_atr.corr(T.r):+.3f}, Spearman {T.move60_atr.corr(T.r, method='spearman'):+.3f}; "
  f"corr(`move30_atr`, `move60_atr`): Pearson {T.move30_atr.corr(T.move60_atr):+.3f}")
w(f"- corr(`r_gross`, `r`): Pearson {T.r_gross.corr(T.r):+.3f}; mean(`r_gross` − `r`) = {(T.r_gross - T.r).mean():+.4f}R "
  f"(the LR8 cost per lot, should be > 0)")
h = T[(T.hold_min >= 55) & (T.hold_min <= 65)]
w(f"- lots that were held 55-65 minutes (n {len(h):,}), where the 60-minute move and the gross payoff should nearly "
  f"coincide: corr(`move60_r`, `r_gross`) Pearson {h.move60_r.corr(h.r_gross):+.3f}")
w(f"- sign agreement of `move60_r` and `r_gross` (both non-zero): "
  f"{(np.sign(T.move60_r) == np.sign(T.r_gross))[(T.move60_r != 0) & (T.r_gross != 0)].mean():.1%}\n")

# ---- 7 spot check
w("## 7. Spot check: 10 random lots (default_rng(1)) with the bars used\n")
w("Bars are shown by START time (ET); `end` = start + 5 min. `F` = last bar the features may use (ends ≤ entry), "
  "`L30` / `L60` = the bar whose close is P(t0+30) / P(t0+60). Recomputed values come from the plain loop of section 4.\n")
for i in np.random.default_rng(1).choice(len(T), 10, replace=False):
    row = T.iloc[i]
    g = G.get((row.symbol, row.date))
    p30, _ = brute(row, 30)
    p60, u = brute(row, 60)
    w(f"**row {i}: {row.strategy} | {row.symbol} | {row.date} | side {int(row.side):+d} | entry "
      f"{row.entry_time.strftime('%H:%M:%S')} @ {row.entry:.4f} | stop {row.stop:.4f} | exit "
      f"{row.exit_time.strftime('%H:%M:%S')} @ {row.exit:.4f} ({row.exit_reason}) | close {row.session_close.strftime('%H:%M')}**")
    w(f"- prev_close {row.prev_close:.4f}, atr_pct_prior {row.atr_pct_prior:.3f}% → ATR$ {row.atr_usd:.4f}; stop_dist "
      f"{row.stop_dist:.4f}; trunc30/60 {int(row.trunc_30)}/{int(row.trunc_60)}; stale30/60 {int(row.stale_30)}/{int(row.stale_60)}")
    w(f"- dataset: p30 {row.p30:.4f}, p60 {row.p60:.4f}, move30_atr {row.move30_atr:+.4f}, move60_atr {row.move60_atr:+.4f}, "
      f"move60_r {row.move60_r:+.4f}, move60_atr_adj {row.move60_atr_adj:+.4f}, r_gross {row.r_gross:+.4f}, r (LR8) {row.r:+.4f}")
    w(f"- recomputed: p30 {p30:.4f}, p60 {p60:.4f}, move30_atr {row.side * (p30 - row.entry) / row.atr_usd:+.4f}, "
      f"move60_atr {row.side * (p60 - row.entry) / row.atr_usd:+.4f}, move60_r {row.side * (p60 - row.entry) / row.stop_dist:+.4f}; "
      f"SPY {row.spy_t0:.2f} → {row.spy_p60:.2f} ({row.spy_ret60 * 100:+.3f}%)")
    w("\n| bar start | end | open | high | low | close | volume | tag |\n|---|---|---|---|---|---|---|---|")
    lo = row.entry_time - pd.Timedelta(minutes=10)
    hi = min(row.entry_time + pd.Timedelta(minutes=60), row.session_close) + pd.Timedelta(minutes=5)
    for b in g[(g.bar_end > lo) & (g.bar_end <= hi)].itertuples():
        tag = []
        if b.bar_end == row.feat_bar_end:
            tag.append("F")
        if b.bar_end == row.first_label_bar_end:
            tag.append("first label")
        if b.bar_end == row.label_bar_end30:
            tag.append("L30")
        if b.bar_end == row.label_bar_end60:
            tag.append("L60")
        if b.bar_end > row.session_close or b.bar_end > min(row.entry_time + pd.Timedelta(minutes=60), row.session_close):
            tag.append("not used")
        w(f"| {b.timestamp.strftime('%H:%M')} | {b.bar_end.strftime('%H:%M')} | {b.open:.4f} | {b.high:.4f} | {b.low:.4f} | "
          f"{b.close:.4f} | {int(b.volume):,} | {', '.join(tag)} |")
    w("")
open(outp, "w").write("\n".join(o) + "\n")
print("\n".join(o))
