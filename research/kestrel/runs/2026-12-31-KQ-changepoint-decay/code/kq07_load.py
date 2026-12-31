"""KQ-07 shared loader: every later stage imports load_setup_day() from here so all stages read the same panel.
Educational only - not financial advice.

    import sys; sys.path.insert(0, "research/kestrel/runs/2026-12-31-KQ-changepoint-decay/code")
    from kq07_load import load_setup_day, load_sessions, load_setups, load_rule_changes, load_lots

Source of every number: Live (paper run 1) closed lots, all 10 account journals incl. Graveyard, 2026-10-06..2026-12-30
(60 sessions), R after costs on the one LR8 basis (mcf.costs.cost_r_lr8), identical signals counted once. Built by
code/kq07_build.py; facts in BUILD.md. The loader only reads and reshapes: it computes no statistic.

Things a caller must not forget (BUILD.md has the detail):
  * ARENA rulebook from session 2026-12-02 (column arena_era): 1R halved to 0.125% of equity, -2R per-setup daily stop
    on closed R in every non-Graveyard account, cost filter 0.15R. A level shift at 12-02 is a RULE change, not decay.
  * A setup that moved to the Graveyard keeps its id but trades under Graveyard rules (pool = 'graveyard'): 135 ids.
  * Walk-forward by date only: `session_idx` orders sessions; never use a later row to decide about an earlier one.
  * Rule 26: no verdict on a series with < 15 active sessions or < 30 lots (helper `eligible`).
"""
import hashlib, json
from pathlib import Path
import numpy as np, pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
SCRATCH_LOTS = Path("/tmp/kq07/panel/lots.parquet")
ARENA_FROM = "2026-12-02"                      # first session under the ARENA rulebook (ledger 2026-12-02-arena-*)
HALF_DAYS = ("2026-11-27", "2026-12-24")       # 13:00 ET closes
SHORT_PACKS = ("2026-12-02", "2026-12-15")     # bar pack short, session full (market-adjusted R patched with SPY)
MIN_ACTIVE, MIN_LOTS = 15, 30                  # rule 26 floor for any verdict


def _check(name: str, data_dir: Path) -> Path:
    p = data_dir / name
    h = json.loads((data_dir / "hashes.json").read_text())["files"].get(name)
    if h is not None:
        got = hashlib.sha256(p.read_bytes()).hexdigest()
        if got != h["sha256"]:
            raise RuntimeError(f"{name}: sha256 {got[:12]} differs from hashes.json {h['sha256'][:12]} - the panel was changed after the build")
    return p


def load_sessions(data_dir=None) -> pd.DataFrame:
    """One row per session (60), in order, with session_idx 0..59, flags and the arena / Graveyard day means."""
    d = Path(data_dir or DATA)
    s = pd.read_csv(_check("sessions.csv", d)).sort_values("date").reset_index(drop=True)
    s.insert(1, "session_idx", np.arange(len(s)))
    return s


def load_setups(data_dir=None) -> pd.DataFrame:
    """One row per setup x pool: labels, lots, active sessions, account path, copy / config-change facts."""
    d = Path(data_dir or DATA)
    return pd.read_csv(_check("setups.csv", d), keep_default_na=False, na_values=[""], dtype={"cfg_change_days": str, "acct_path": str})


def load_rule_changes(data_dir=None) -> pd.DataFrame:
    """Ledger entries by effective date (trading-branch ledger at the build; titles cut to 200 characters)."""
    d = Path(data_dir or DATA)
    return pd.read_csv(_check("rule_changes.csv", d), dtype=str).fillna("")


def load_setup_day(pool: str = "arena", idle: bool = False, join_pools: bool = False, data_dir=None) -> pd.DataFrame:
    """The setup x session panel (Live, LR8 after costs, duplicates counted once).

    pool        'arena' (Testing A-H + Setup Generator; default), 'graveyard', or 'all' (both, kept as separate
                series: a setup id that traded in both pools is two series, key = setup + pool).
    join_pools  with pool='all': one series per setup id across the arena and its Graveyard time (key = setup; the
                `graveyard` column still marks each row). A setup never has lots in both pools on one session.
    idle        also return the sessions on which the session's setup snapshot lists the setup as enabled (or benched)
                but no closed Live lot exists: n_lots = 0, sum_r = 0, mean_r = NaN, idle = 1. Default False = active
                sessions only. Snapshots start 2026-10-07 (arena) / 10-21 (Graveyard); `enabled` is the state at the
                start of the session (mid-session halts and latches are not in it).

    Columns (per row = setup x session x pool):
      date, session_idx (0..59 over ALL sessions), setup, pool, graveyard, arena_era, family, family_group, origin,
      copy_of (id without -WB<n> / -RQ<x> / -FD), side (the setup's side: long / short / both),
      n_lots, n_long, n_symbols, n_accts, accts, sum_r, mean_r, sum_r_gross, mean_r_gross, sum_r2 (sum of squared lot
      R: lot-level variance without the lot file), n_win, min_r, max_r,
      n_adj, sum_r_adjb, sum_r_adj1, sum_r_at_adj, mean_r_madj (market-adjusted, beta), mean_r_madj1 (beta 1),
      first_entry, last_entry (HH:MM ET), snapshot, enabled, enabled_accts, benched, cfg (hash of the setup's config
      block), cfg_change (1 = the block differs from the setup's previous enabled session in this pool),
      half_day, short_pack, idle, series (the series key), active_idx (0,1,2.. over the series' ACTIVE sessions; NaN on
      idle rows), n_active (active sessions of the whole series), n_lots_series.
    Sorted by series, date."""
    if pool not in ("arena", "graveyard", "all"):
        raise ValueError(pool)
    d = Path(data_dir or DATA)
    P = pd.read_csv(_check("setup_day.csv", d), dtype={"enabled_accts": str, "cfg": str, "accts": str})
    P["idle"] = 0; P["bench_kind"] = ""
    if idle:
        I = pd.read_csv(_check("setup_idle.csv", d), dtype={"enabled_accts": str, "cfg": str, "bench_kind": str})
        I = I.drop(columns=["ever_traded"]); I["snapshot"] = 1; I["idle"] = 1; I["n_lots"] = 0
        for c in ("sum_r", "sum_r_gross", "sum_r2", "n_win", "n_long", "n_symbols", "n_accts", "n_adj", "sum_r_adjb", "sum_r_adj1", "sum_r_at_adj"):
            I[c] = 0
        lab = P.drop_duplicates("setup").set_index("setup")[["family", "family_group", "origin", "side"]]
        I = I.join(lab, on="setup")
        I["cfg_change"] = 0
        P = pd.concat([P, I], ignore_index=True, sort=False)
    for c in ("enabled_accts", "cfg", "accts", "bench_kind"):
        P[c] = P[c].fillna("")
    if pool != "all":
        P = P[P.pool == pool].copy()
    S = load_sessions(d)
    P["session_idx"] = P.date.map(dict(zip(S.date, S.session_idx))).astype(int)
    P["series"] = P.setup if (join_pools or pool != "all") else P.setup + "|" + P.pool
    P = P.sort_values(["series", "date", "idle"]).reset_index(drop=True)
    act = P.idle == 0
    P["active_idx"] = np.where(act, P[act].groupby("series").cumcount().reindex(P.index), np.nan)
    P["n_active"] = P.series.map(P[act].groupby("series").size()).fillna(0).astype(int)
    P["n_lots_series"] = P.series.map(P.groupby("series").n_lots.sum()).astype(int)
    first = ["date", "session_idx", "setup", "pool", "series", "active_idx", "n_active", "n_lots_series"]
    return P[first + [c for c in P.columns if c not in first]]


def eligible(P: pd.DataFrame, min_active: int = MIN_ACTIVE, min_lots: int = MIN_LOTS) -> pd.DataFrame:
    """Rows of series that reach the rule-26 floor over the WHOLE window (>= 15 active sessions and >= 30 lots).
    A walk-forward monitor must apply the same floor again to the part of the series it has seen so far."""
    return P[(P.n_active >= min_active) & (P.n_lots_series >= min_lots)].copy()


def load_lots(path=None) -> pd.DataFrame:
    """Lot-level panel (48,918 rows, duplicates KEPT and flagged in `dup`; use dup == 0). Scratch only, not in git:
    rebuild with the commands at the top of code/kq07_build.py if /tmp/kq07/panel/lots.parquet is gone."""
    p = Path(path or SCRATCH_LOTS)
    if not p.exists():
        raise FileNotFoundError(f"{p} missing - rebuild per code/kq07_build.py (scratch file, not in git)")
    return pd.read_parquet(p)


if __name__ == "__main__":
    for kw in (dict(), dict(pool="graveyard"), dict(pool="all"), dict(pool="all", join_pools=True), dict(idle=True), dict(pool="all", join_pools=True, idle=True)):
        P = load_setup_day(**kw); E = eligible(P)
        print(kw, "rows", len(P), "series", P.series.nunique(), "active rows", int((P.idle == 0).sum()), "lots", int(P.n_lots.sum()),
              "| >= 15 active and >= 30 lots: series", E.series.nunique(), "rows", int((E.idle == 0).sum()))
    print("sessions", len(load_sessions()), "setups rows", len(load_setups()), "rule changes", len(load_rule_changes()))
