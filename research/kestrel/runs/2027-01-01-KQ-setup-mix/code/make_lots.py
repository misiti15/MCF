"""KQ-16 data step: the Live lot panel with the columns the standing pooled cuts need. DATA ONLY: no average R by any
group is computed or printed here (counts and coverage only).
Educational only - not financial advice.

usage (cwd = a checkout of the CODE branch, so `mcf` and config/ resolve; PYTHONPATH must hold pyarrow):
    python <run>/code/make_lots.py <dbdir> <packdir> <outdir> <KQ-10 run folder>

  <dbdir>    journals from fetch_journals.sh (journal.db = mcf-data, mcf-data-<acct>.db), read-only
  <packdir>  1min-YYYY-MM-DD.parquet Live-session packs + spy-2026-12-02 / -12-15 patches (fetch_packs.py)
  <outdir>   gets lots.parquet (Live, run 1), whatif.parquet (run 2: signals NOT taken, a different source),
             spy_days.csv (per session: SPY 09:50 -> close move, calendar close) and make_lots_log.txt
  <KQ-10>    research/kestrel/runs/2026-12-31-KQ-partial-pooling (build_panel.py, madj_copy.py, data/setup_tags.csv,
             data/day_tags.csv); its loader, LR8 basis, duplicate key and market-adjusted R are used UNCHANGED.

Lot columns added to build_panel.load(): graveyard, arena_era, half_day, side_lbl, stop_pct (|entry - stop| / entry),
tgt_r (|target - entry| / |entry - stop|), r_gross, and from trades.meta (the JSON part BEFORE the ';' flags):
bid, ask, spread_bps, spread_frac (= (ask - bid) / |entry - stop|, the PROT-01 quantity), stop_cost_r, quote_age_s,
meta_flags (text after the JSON: costs=lr8, touch_fill, spy_exit); market-adjusted columns from add_madj
(spy_ret, beta_used, mkt_rb, r_adjb, r_adj1); tags joined from KQ-10 setup_tags.csv (family_group, is_gen, side_def,
mech, info_source, copy_group) and day_tags.csv (day_type3 = 09:50 drift tag, gap_tag).
"""
import json, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd

D, PACK, O, KQ10 = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
sys.path.insert(0, "."); sys.path.insert(0, str(KQ10 / "code"))
import build_panel as bp                                   # noqa: E402
from mcf.research.shadow_calib import BRANCHES             # noqa: E402

O.mkdir(parents=True, exist_ok=True)
HALF = {"2026-11-27": "13:00", "2026-12-24": "13:00"}      # calendar closes (SPY prints go on after 13:00)
LOG = []


def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.append(s)


def meta_parse(m):
    """trades.meta = '<json>' + optional ';flag;flag' (costs=lr8, touch_fill, spy_exit, exit_parts=...).
    Parse only up to the LAST '}' (the 12-26 meta audit: a naive split on ';' or a regex breaks on target fills)."""
    m = m or ""; i = m.rfind("}")
    try:
        j = json.loads(m[:i + 1]) if i >= 0 else {}
    except Exception:
        j = {}
    return j, m[i + 1:].strip(";")


T = bp.load(D)
T["graveyard"] = (T.acct == "graveyard").astype(int)
T["arena_era"] = (T.date >= bp.ARENA_FROM).astype(int)
T["half_day"] = T.date.isin(HALF).astype(int)
sgn = np.sign(T.side.astype(float))
T["side_lbl"] = np.where(sgn > 0, "long", "short")
T["r_gross"] = sgn * (T.exit - T.entry) / (T.entry - T.stop).abs()
T, facts = bp.add_madj(T, PACK)
T["stop_pct"] = 100 * T.rps / T.entry
T["tgt_r"] = (T.target - T.entry).abs() / T.rps.where(T.rps > 0)

# meta + excursions (not in load()'s SELECT), joined on account + trade id
parts = []
for acct, br in BRANCHES.items():
    con = sqlite3.connect(str(D / ("journal.db" if br == "mcf-data" else f"{br}.db")))
    x = pd.read_sql("SELECT id, meta, mae_r, mfe_r, slip_bps FROM trades WHERE run_id = 1 AND exit_time IS NOT NULL", con)
    con.close(); x["acct"] = acct; parts.append(x)
M = pd.concat(parts, ignore_index=True)
pj = M.meta.map(meta_parse)
for k in ("bid", "ask", "spread_bps", "stop_cost_r", "quote_age_s"):
    M[k] = pd.to_numeric(pj.map(lambda t: t[0].get(k)), errors="coerce")
M["meta_flags"] = pj.map(lambda t: t[1])
n0 = len(T); T = T.merge(M.drop(columns="meta"), on=["acct", "id"], how="left", validate="one_to_one"); assert len(T) == n0
T["spread_frac"] = (T.ask - T.bid) / T.rps.where(T.rps > 0)

tags = pd.read_csv(KQ10 / "data/setup_tags.csv")[["setup", "family_group", "is_gen", "side", "mech", "info_source", "copy_group", "copy_kind", "window_from", "window_to"]].rename(columns={"side": "side_def"})
T = T.merge(tags, left_on="strategy", right_on="setup", how="left").drop(columns="setup")
days = pd.read_csv(KQ10 / "data/day_tags.csv")[["date", "day_type3", "gap_tag", "drift_pct", "gap_pct"]]
T = T.merge(days, on="date", how="left")

# SPY 09:50 -> calendar close, per session (owner anchor; STRENGTHS section 6 used up / down beyond +-0.25%)
import glob, os
rows = []
for p in sorted(glob.glob(os.path.join(PACK, "1min-*.parquet"))):
    d = os.path.basename(p)[5:15]
    patch = os.path.join(PACK, f"spy-{d}.parquet")
    b = pd.read_parquet(patch) if os.path.exists(patch) else pd.read_parquet(p, columns=["symbol", "ts", "close"])
    b = b[b.symbol == "SPY"]; et = b.ts.dt.tz_convert("America/New_York"); s = pd.Series(b.close.values, index=et.dt.strftime("%H:%M").values)
    close_hm = HALF.get(d, "16:00"); s = s[(s.index >= "09:30") & (s.index < close_hm)]
    a = s[s.index <= "09:49"]
    if not len(a) or not len(s):
        rows.append(dict(date=d, spy_bars=len(s))); continue
    r = 100 * (s.iloc[-1] / a.iloc[-1] - 1)
    rows.append(dict(date=d, spy_bars=len(s), cal_close=close_hm, last_bar=s.index[-1], spy_0949=a.iloc[-1], spy_close=s.iloc[-1],
                     spy_0950_close_pct=round(r, 4), tide3=("up" if r > 0.25 else "down" if r < -0.25 else "flat")))
SD = pd.DataFrame(rows); SD.to_csv(O / "spy_days.csv", index=False)
T = T.merge(SD[["date", "spy_0950_close_pct", "tide3"]], on="date", how="left")

keep = ["acct", "id", "strategy", "symbol", "side", "side_lbl", "date", "entry_time", "exit_time", "hm", "hold", "entry", "stop",
        "target", "exit", "exit_reason", "shares", "r", "r_gross", "r_multiple", "pnl", "pnl_adj", "dup", "k", "fam", "graveyard",
        "arena_era", "half_day", "stop_pct", "tgt_r", "bid", "ask", "spread_bps", "spread_frac", "stop_cost_r", "quote_age_s",
        "meta_flags", "mae_r", "mfe_r", "slip_bps", "spy_ret", "beta_used", "mkt_rb", "r_adjb", "r_adj1", "split_basis",
        "exit_after_pack", "family_group", "is_gen", "side_def", "mech", "info_source", "copy_group", "copy_kind", "window_from", "window_to", "day_type3", "gap_tag",
        "drift_pct", "gap_pct", "spy_0950_close_pct", "tide3"]
T[keep].to_parquet(O / "lots.parquet")

# what-if rows (run 2: signals NOT taken; simulated outcome, r_multiple has no pnl_adj). A DIFFERENT SOURCE from Live.
parts = []
for acct, br in BRANCHES.items():
    con = sqlite3.connect(str(D / ("journal.db" if br == "mcf-data" else f"{br}.db")))
    x = pd.read_sql("SELECT id, strategy, symbol, side, date, signal_time, entry_time, exit_time, entry, stop, target, exit, exit_reason, r_multiple, meta FROM trades WHERE run_id = 2", con)
    con.close(); x["acct"] = acct; parts.append(x)
W = pd.concat(parts, ignore_index=True)
W["why"] = W.meta.str.extract(r"why=(.*)$")[0]
W["why_class"] = W.why.str.replace(r"[0-9.]+", "#", regex=True).str[:48]
W.drop(columns="meta").to_parquet(O / "whatif.parquet")

# ---- counts only
U = T[~T.dup]
log("lots raw", len(T), "counted once", len(U), "sessions", U.date.nunique(), U.date.min(), "..", U.date.max(), "setups", U.strategy.nunique())
log("arena lots", int((U.graveyard == 0).sum()), "graveyard lots", int(U.graveyard.sum()),
    "| before ARENA arena", int(((U.graveyard == 0) & (U.arena_era == 0)).sum()), "since", int(((U.graveyard == 0) & (U.arena_era == 1)).sum()))
for c in ("stop_pct", "tgt_r", "bid", "spread_bps", "spread_frac", "stop_cost_r", "quote_age_s", "mae_r", "r_adjb", "family_group", "day_type3", "tide3"):
    log(f"non-null {c}: {int(U[c].notna().sum())} of {len(U)}", "| by month", U[U[c].notna()].groupby(U.date.str[:7]).size().to_dict())
log("stop_pct <= 0 or missing:", int((~(U.stop_pct > 0)).sum()), " spread_frac > 0.25 among taken lots:", int((U.spread_frac > 0.25).sum()))
log("meta flags:", U.meta_flags.value_counts().head(8).to_dict())
log("entry hour (ET) lot counts:", U.groupby(U.hm // 60).size().to_dict(), " entries at/after 13:00:", int((U.hm >= 780).sum()))
log("side lots:", U.side_lbl.value_counts().to_dict())
log("tide3 sessions (SPY 09:50 -> calendar close, +-0.25%):", SD.tide3.value_counts().to_dict(),
    "| since ARENA:", SD[SD.date >= bp.ARENA_FROM].tide3.value_counts().to_dict(), "| to 12-24 since ARENA:",
    SD[(SD.date >= bp.ARENA_FROM) & (SD.date <= "2026-12-24")].tide3.value_counts().to_dict())
log("setups with >= 30 counted-once lots:", int((U.groupby("strategy").size() >= 30).sum()), " with >= 30 arena lots:",
    int((U[U.graveyard == 0].groupby("strategy").size() >= 30).sum()), " short setups (all lots short) with >= 30 lots:",
    int((U[U.side_lbl == "short"].groupby("strategy").size() >= 30).sum()))
log("what-if rows (run 2, NOT Live):", len(W), "| top reasons:", W.why_class.value_counts().head(8).to_dict())
sp = W[W.why_class.str.startswith("spread is", na=False)]
log("what-if 'spread is #% of stop distance':", len(sp), sp.date.min(), "..", sp.date.max(), "by account", sp.acct.value_counts().to_dict(),
    "| to 2026-11-19 primary", int(((sp.acct == "primary") & (sp.date <= "2026-11-19")).sum()), "all accounts", int((sp.date <= "2026-11-19").sum()))
(O / "make_lots_log.txt").write_text("Educational only - not financial advice. KQ-16 data step log (counts only; Live = run 1, what-if = run 2).\n" + "\n".join(LOG) + "\n")
