"""KQ-02 builder: the Live lot panel and the session x setup panel. DATA ONLY: no t-stats, no inference.
Educational only - not financial advice.

usage (from the repo root of the research worktree):
    python research/kestrel/runs/2026-12-28-KQ-shared-day-t/code/build_panel.py <dbdir> <outdir> [<packdir>]

  <dbdir>    journals fetched read-only by code/fetch_journals.sh: journal.db (= mcf-data) and mcf-data-<acct>.db
  <outdir>   gets lots.csv.gz, setup_day.csv, setups.csv, sessions.csv, build_log.txt
  <packdir>  optional: 1min-YYYY-MM-DD.parquet packs (releases bars-2026-10/11/12; code/fetch_packs.py) plus
             spy-YYYY-MM-DD.parquet full-session SPY closes for the two short packs (12-02, 12-15). With it the
             market-adjusted R columns, the split-basis flag and the pack-based session flags are filled; without it
             they are empty and the rest is identical.

Source: Live (paper) closed lots, run 1 / kind 'paper' of every account journal (never shadow run 3, never what-if
run 2). The load, the LR8 cost basis and the duplicate key are copied line for line from
research/kestrel/fable_review_1226/analysis/load.py (that file is not changed). Market-adjusted R follows
fable_review_1226/tools/build_madj.py (corrected 12-27 version) with the beta helpers in madj_copy.py.

Columns of lots.csv.gz: see BUILD.md. Family rule: see family_labels() below and BUILD.md.
"""
import glob, os, re, sqlite3, sys, json
from pathlib import Path
import numpy as np, pandas as pd

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mcf.config import load_config
from mcf.costs import cost_r_lr8
from mcf.research.shadow_calib import BRANCHES, family_of
from madj_copy import lot_betas, point_in_time_beta, ETF_BETA

ARENA_FROM = "2026-12-02"                       # ARENA rulebook (owner 2026-12-01), ledger 2026-12-02-arena-*
HALF_DAYS = {"2026-11-27", "2026-12-24"}        # KNOWLEDGE.md section 8 (2026-12-27 note): 13:00 ET closes
SHORT_PACKS = {"2026-12-02", "2026-12-15"}      # KNOWLEDGE.md: bar packs end 12:02 / 10:43 ET (the SESSION was full)
DISPLAY = {"primary": "Testing H", "testing": "Testing G", "testing2": "Testing A", "explore1": "Testing B",
           "livelab": "Testing C", "testingd": "Testing D", "testinge": "Testing E", "testingf": "Testing F",
           "gen": "Setup Generator", "graveyard": "Graveyard"}
LOG = []


def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.append(s)


# ------------------------------------------------------------------------------------------------- 1. load (= load.py)
def load(D: Path) -> pd.DataFrame:
    cfg = load_config(); parts = []
    for acct, br in BRANCHES.items():
        p = D / ("journal.db" if br == "mcf-data" else f"{br}.db")
        con = sqlite3.connect(str(p))
        kinds = dict(con.execute("SELECT r.kind, count(*) FROM trades t JOIN runs r ON r.id = t.run_id GROUP BY 1").fetchall())
        open_n = con.execute("SELECT count(*) FROM trades WHERE run_id = 1 AND exit_time IS NULL").fetchone()[0]
        x = pd.read_sql("SELECT t.id, strategy, symbol, side, date, signal_time, entry_time, exit_time, entry, stop, target, exit, exit_reason, shares, pnl, pnl_adj, r_multiple FROM trades t JOIN runs r ON r.id = t.run_id WHERE t.run_id = 1 AND r.kind = 'paper' AND exit_time IS NOT NULL", con)
        con.close(); x["acct"] = acct; parts.append(x)
        log(f"journal {acct:9s} rows by run kind {kinds}  open run-1 lots {open_n}  loaded {len(x)}")
    T = pd.concat(parts, ignore_index=True)
    T["journal_date"] = T["date"].astype(str).str[:10]
    T["entry_time"] = pd.to_datetime(T["entry_time"], utc=True, format="mixed").dt.tz_convert("America/New_York")
    T["exit_time"] = pd.to_datetime(T["exit_time"], utc=True, format="mixed").dt.tz_convert("America/New_York")
    T["date"] = T.entry_time.dt.strftime("%Y-%m-%d")
    T["r"] = cost_r_lr8(T, cfg).astype(float)
    n0 = len(T); T = T[T.r.notna() & np.isfinite(T.r)].copy()
    log("rows without a finite LR8 R dropped:", n0 - len(T))
    T["fam"] = T.strategy.map(family_of)
    T["k"] = T.strategy + "|" + T.symbol + "|" + T.date + "|" + T.entry_time.dt.strftime("%H:%M")
    T["dup"] = T.duplicated("k")                 # the fable review's "identical signals counted once"
    T["hold"] = (T.exit_time - T.entry_time).dt.total_seconds() / 60
    T["hm"] = T.entry_time.dt.hour * 60 + T.entry_time.dt.minute
    return T.reset_index(drop=True)


# ------------------------------------------------------------------------------------------------- 2. labels
def family_labels(setup: str) -> dict:
    """family       = text before the first '-' of the setup id (mcf.research.shadow_calib.family_of: the repo's own
                      map, used by the shadow trust check and the fable review; ids without '-' lose a trailing _x).
       family_group = `family` with its version number stripped (CWT04..CWT14 -> CWT, RW1..RW7 / RW3S / RW6G1 -> RW,
                      NS1..NS5 / NS3V1 -> NS, MF1..5 -> MF, ST1..8 / ST7Q -> ST, LD* -> LD, IDX* -> IDX, NM1 -> NM,
                      heat_fade_long / _short -> heat_fade, orb20_a -> orb20); L3 stays L3.
       origin       = 'generator' for GEN-* ids (Setup Generator output, wherever it trades), else 'hand-built'
                      (the fable review's split).
       gen_trigger  = GEN only: the first condition token of the id with its threshold cut off (ORBfailUp, VWAPxUp,
                      EMAdChg, ...). Descriptive sub-label; 150 GEN setups share one `family`.
       copy_of      = the id with -WB<n> / -RQ<x> / -FD copy suffixes cut off (tuned copies and -FD twins share a parent)."""
    s = str(setup or ""); fam = family_of(s)
    m = re.fullmatch(r"([A-Za-z]+?)(\d+[A-Z]?\d*)", fam)
    grp = m.group(1) if m and fam not in ("L3", "orb20") else fam
    grp = {"heat_fade_long": "heat_fade", "heat_fade_short": "heat_fade", "orb20_a": "orb20", "orb20": "orb20"}.get(grp, grp)
    gen = ""
    if fam == "GEN":
        tok = s.split("-")
        if len(tok) > 3:
            gen = re.split(r"(?:ge|le|gt|lt)m?\d", tok[3])[0]
    parent = re.sub(r"(-(WB\d+|RQ[a-z0-9]+|FD))+$", "", s)
    return dict(family=fam, family_group=grp, origin="generator" if fam == "GEN" else "hand-built", gen_trigger=gen,
                copy_of=parent)


# ------------------------------------------------------------------------------------------------- 3. market-adjusted R
def add_madj(T: pd.DataFrame, packdir: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """build_madj.py logic on EVERY lot (dups kept, flagged): mkt_rb = side x beta x SPY return (entry minute -> exit
    minute) x entry / |entry - stop|; r_adjb = r - mkt_rb; r_adj1 with beta 1. Beta = point-in-time fit on the prior
    <= 10 sessions' 5-minute returns (>= 3 sessions), shrunk 50% to the ETF-leverage prior, bounded -4..+4; else the
    prior. Lots the fable tool DROPPED (stop column disagrees with pnl / r_multiple by > 20%) are kept here with
    stop_mismatch = 1 and empty adjusted columns. Also returns per-session pack facts and the split-basis check."""
    packs = {os.path.basename(p)[5:15]: p for p in sorted(glob.glob(os.path.join(packdir, "1min-*.parquet")))}
    T["rps"] = (T.entry - T.stop).abs()
    implied = (T.pnl / T.r_multiple / T.shares).abs()
    ok = (T.rps > 0) & np.isfinite(implied) & ((T.rps / implied - 1).abs() < 0.2)
    ok |= (T.rps > 0) & (T.r_multiple.abs() < 0.05)
    T["stop_mismatch"] = (~ok).astype(int)
    want = set(T.symbol); spy = {}; five = {}; facts = []; fills = []
    for d in sorted(packs):
        b = pd.read_parquet(packs[d], columns=["symbol", "ts", "high", "low", "close"])
        b["ts"] = b.ts.dt.tz_convert("America/New_York")
        reg = b[(b.ts.dt.hour * 60 + b.ts.dt.minute >= 570) & (b.ts.dt.hour < 16)]
        last = reg.groupby("symbol", observed=True).ts.max()
        s_all = reg[reg.symbol == "SPY"]
        facts.append(dict(date=d, pack_spy_bars=len(s_all), pack_spy_last=s_all.ts.max().strftime("%H:%M") if len(s_all) else "",
                          pack_names=int(last.shape[0]), pack_names_after_1500=int((last.dt.hour >= 15).sum())))
        b = reg[reg.symbol.isin(want | {"SPY"})]
        spy[d] = b[b.symbol == "SPY"].set_index("ts").close
        patch = os.path.join(packdir, f"spy-{d}.parquet")     # full-session SPY for a short pack (code/fetch_packs.py)
        if os.path.exists(patch):
            q = pd.read_parquet(patch); q["ts"] = q.ts.dt.tz_convert("America/New_York").astype(b.ts.dtype)
            q = q[(q.ts.dt.hour * 60 + q.ts.dt.minute >= 570) & (q.ts.dt.hour < 16)].set_index("ts").close
            both = q.reindex(spy[d].index)
            assert len(spy[d]) == 0 or float((both - spy[d]).abs().max()) < 1e-6, d   # same closes where the pack has bars
            spy[d] = q; facts[-1]["spy_source"] = "alpaca-sip-get"; facts[-1]["spy_bars_used"] = len(q)
        w = b.set_index("ts").groupby("symbol", observed=True).close.resample("5min").last().unstack(0)
        five[d] = np.log(w).diff().iloc[1:]
        g = T.loc[T.date == d, ["symbol", "entry_time", "entry"]].copy()
        if len(g):                                   # split-basis check: fill vs the minute bar that holds the entry
            g["_i"] = g.index; g["ts"] = g.entry_time.dt.floor("min").astype("datetime64[us, America/New_York]")
            bb = b[["symbol", "ts", "high", "low"]].copy(); bb["symbol"] = bb.symbol.astype(str)
            bb["ts"] = bb.ts.astype("datetime64[us, America/New_York]")
            m = pd.merge_asof(g.sort_values("ts"), bb.sort_values("ts"), on="ts", by="symbol", direction="backward",
                              tolerance=pd.Timedelta(minutes=5))
            m["px_ratio"] = m.entry / ((m.high + m.low) / 2)
            fills.append(m.set_index("_i").px_ratio)
    px = pd.concat(fills) if fills else pd.Series(dtype=float)
    T["px_ratio"] = px.reindex(T.index)
    T["split_basis"] = ((T.px_ratio < 0.8) | (T.px_ratio > 1.25)).astype(int)
    for c in ("spy_ret", "beta_fit", "beta_used"):
        T[c] = np.nan
    for d, g in T[T.date.isin(packs)].groupby("date"):
        s = spy[d]; bt = point_in_time_beta(five, d)
        if not len(s):
            continue
        e = s.reindex(g.entry_time.dt.floor("min"), method="ffill").values
        x = s.reindex(g.exit_time.dt.floor("min"), method="ffill").values
        T.loc[g.index, "spy_ret"] = x / e - 1
        T.loc[g.index, "beta_fit"] = g.symbol.map(bt).values
        T.loc[g.index, "beta_used"] = lot_betas(g.symbol, bt).values
    T["spy_last_bar"] = T.date.map({d: (s.index.max() if len(s) else pd.NaT) for d, s in spy.items()})
    T["exit_after_pack"] = (T.exit_time.dt.floor("min") > T.spy_last_bar).astype(int)   # SPY return cut short by the pack
    lev = T.entry / T.rps.where(T.rps > 0)
    good = (T.stop_mismatch == 0) & T.spy_ret.notna()
    T["mkt_r1"] = (T.side * T.spy_ret * lev).where(good)
    T["mkt_rb"] = (T.side * T.beta_used * T.spy_ret * lev).where(good)
    T["r_adj1"] = T.r - T.mkt_r1; T["r_adjb"] = T.r - T.mkt_rb
    return T, pd.DataFrame(facts)


# ------------------------------------------------------------------------------------------------- main
def main():
    D = Path(sys.argv[1]); O = Path(sys.argv[2]); O.mkdir(parents=True, exist_ok=True)
    packdir = sys.argv[3] if len(sys.argv) > 3 else None
    T = load(D)
    sgn = np.sign(T.side.astype(float))
    T["r_gross"] = sgn * (T.exit - T.entry) / (T.entry - T.stop).abs()          # before costs (fable a1.py)
    T["side_lbl"] = np.where(sgn > 0, "long", "short")
    T["graveyard"] = (T.acct == "graveyard").astype(int)
    T["pool"] = np.where(T.graveyard == 1, "graveyard", "arena")
    T["arena_era"] = (T.date >= ARENA_FROM).astype(int)
    T["half_day"] = T.date.isin(HALF_DAYS).astype(int)
    T["short_pack"] = T.date.isin(SHORT_PACKS).astype(int)
    T["date_mismatch"] = (T.date != T.journal_date).astype(int)
    T["overnight"] = (T.exit_time.dt.strftime("%Y-%m-%d") != T.date).astype(int)   # closed on a later calendar day
    lab = pd.DataFrame([family_labels(s) for s in T.strategy]); lab.index = T.index
    assert (lab.family == T.fam).all()
    T = pd.concat([T, lab], axis=1)
    # duplicates and near-duplicates (descriptive)
    T["dup_n"] = T.groupby("k").k.transform("size")                                # copies of the identical signal
    accts = T.groupby("k").acct.agg(lambda a: "+".join(sorted(set(a))))
    T["dup_accts"] = np.where(T.dup_n > 1, T.k.map(accts), "")
    U = T[~T.dup]
    T["same_setup_symday_n"] = T.set_index(["strategy", "symbol", "date"]).index.map(U.groupby(["strategy", "symbol", "date"]).size()).fillna(0).astype(int)
    T["sym_min_side_n"] = T.set_index(["symbol", "date", "hm", "side"]).index.map(U.groupby(["symbol", "date", "hm", "side"]).size()).fillna(0).astype(int)
    T["sym_day_setups_n"] = T.set_index(["symbol", "date"]).index.map(U.groupby(["symbol", "date"]).strategy.nunique()).fillna(0).astype(int)
    if packdir:
        T, facts = add_madj(T, packdir)
    else:
        facts = pd.DataFrame(columns=["date"])
        for c in ("stop_mismatch", "split_basis", "exit_after_pack"):
            T[c] = 0
        for c in ("px_ratio", "spy_ret", "beta_fit", "beta_used", "mkt_r1", "mkt_rb", "r_adj1", "r_adjb"):
            T[c] = np.nan
    setside = T.groupby("strategy").side_lbl.agg(lambda s: s.iloc[0] if s.nunique() == 1 else "both")
    T["setup_side"] = T.strategy.map(setside)

    # ---------------------------------------------------------------- lots.csv.gz
    L = pd.DataFrame({
        "lot_id": T.acct + ":" + T.id.astype(str), "date": T.date, "acct": T.acct, "acct_name": T.acct.map(DISPLAY),
        "graveyard": T.graveyard, "arena_era": T.arena_era, "setup": T.strategy, "family": T.family,
        "family_group": T.family_group, "origin": T.origin, "gen_trigger": T.gen_trigger, "side": T.side_lbl,
        "symbol": T.symbol, "entry_time": T.entry_time.dt.strftime("%H:%M:%S"), "exit_time": T.exit_time.dt.strftime("%H:%M:%S"),
        "exit_reason": T.exit_reason, "r": T.r.round(4), "r_gross": T.r_gross.round(4), "r_journal_raw": T.r_multiple.round(4),
        "r_adjb": T.r_adjb.round(4), "r_adj1": T.r_adj1.round(4), "mkt_rb": T.mkt_rb.round(4), "beta_used": T.beta_used.round(2),
        "dup": T.dup.astype(int), "dup_n": T.dup_n, "dup_accts": T.dup_accts, "same_setup_symday_n": T.same_setup_symday_n,
        "sym_min_side_n": T.sym_min_side_n, "sym_day_setups_n": T.sym_day_setups_n, "half_day": T.half_day,
        "short_pack": T.short_pack, "split_basis": T.split_basis, "stop_mismatch": T.stop_mismatch,
        "exit_after_pack": T.exit_after_pack, "overnight": T.overnight, "date_mismatch": T.date_mismatch})
    L = L.sort_values(["date", "entry_time", "acct", "lot_id"]).reset_index(drop=True)
    L.to_csv(O / "lots.csv.gz", index=False, compression={"method": "gzip", "mtime": 0, "compresslevel": 9})
    log("lots.csv.gz rows", len(L), "bytes", (O / "lots.csv.gz").stat().st_size)

    # ---------------------------------------------------------------- setup_day.csv (dups counted once, accounts pooled)
    U = T[~T.dup].copy()
    U["is_long"] = (U.side_lbl == "long").astype(int); U["adj_ok"] = U.r_adjb.notna().astype(int)
    g = U.groupby(["date", "strategy", "pool"], sort=True)
    P = g.agg(n_lots=("r", "size"), sum_r=("r", "sum"), sum_r_gross=("r_gross", "sum"), n_long=("is_long", "sum"),
              n_symbols=("symbol", "nunique"), n_accts=("acct", "nunique"), accts=("acct", lambda a: "+".join(sorted(set(a)))),
              n_adj=("adj_ok", "sum"), sum_r_adjb=("r_adjb", "sum"), sum_r_adj1=("r_adj1", "sum"),
              sum_r_at_adj=("r", lambda r: r[U.loc[r.index, "adj_ok"] == 1].sum()),
              n_split_basis=("split_basis", "sum"), first_entry=("hm", "min"), last_entry=("hm", "max")).reset_index()
    P = P.rename(columns={"strategy": "setup"})
    P["n_short"] = P.n_lots - P.n_long
    P["mean_r"] = P.sum_r / P.n_lots; P["mean_r_gross"] = P.sum_r_gross / P.n_lots
    P["mean_r_adjb"] = (P.sum_r_adjb / P.n_adj).where(P.n_adj > 0)
    P["graveyard"] = (P.pool == "graveyard").astype(int)
    P["arena_era"] = (P.date >= ARENA_FROM).astype(int)
    P["half_day"] = P.date.isin(HALF_DAYS).astype(int); P["short_pack"] = P.date.isin(SHORT_PACKS).astype(int)
    lab = pd.DataFrame([family_labels(s) for s in P.setup])
    P = pd.concat([P, lab], axis=1); P["side"] = P.setup.map(setside)
    for c in ("first_entry", "last_entry"):
        P[c] = (P[c] // 60).astype(str).str.zfill(2) + ":" + (P[c] % 60).astype(str).str.zfill(2)
    cols = ["date", "setup", "pool", "graveyard", "arena_era", "family", "family_group", "origin", "gen_trigger", "copy_of",
            "side", "n_lots", "n_long", "n_short", "n_symbols", "n_accts", "accts", "sum_r", "sum_r_gross", "mean_r",
            "mean_r_gross", "n_adj", "sum_r_adjb", "sum_r_adj1", "sum_r_at_adj", "mean_r_adjb", "n_split_basis",
            "first_entry", "last_entry", "half_day", "short_pack"]
    P = P[cols].round(4)
    P.to_csv(O / "setup_day.csv", index=False)
    log("setup_day.csv rows", len(P), "bytes", (O / "setup_day.csv").stat().st_size)

    # ---------------------------------------------------------------- setups.csv (labels + descriptive counts, by pool)
    S = U.groupby(["strategy", "pool"]).agg(n_lots=("r", "size"), active_days=("date", "nunique"), first_day=("date", "min"),
                                           last_day=("date", "max"), n_long=("is_long", "sum"), sum_r=("r", "sum"),
                                           sum_r_gross=("r_gross", "sum"), accts=("acct", lambda a: "+".join(sorted(set(a))))).reset_index()
    S = S.rename(columns={"strategy": "setup"})
    post = U[U.arena_era == 1].groupby(["strategy", "pool"]).agg(n_lots_arena_era=("r", "size"), active_days_arena_era=("date", "nunique"))
    S = S.merge(post, left_on=["setup", "pool"], right_index=True, how="left").fillna({"n_lots_arena_era": 0, "active_days_arena_era": 0})
    S["avg_r"] = S.sum_r / S.n_lots
    S = pd.concat([S, pd.DataFrame([family_labels(s) for s in S.setup])], axis=1); S["side"] = S.setup.map(setside)
    S = S[["setup", "pool", "family", "family_group", "origin", "gen_trigger", "copy_of", "side", "n_lots", "n_long", "active_days",
           "first_day", "last_day", "n_lots_arena_era", "active_days_arena_era", "sum_r", "sum_r_gross", "avg_r", "accts"]].round(4)
    S[["n_lots_arena_era", "active_days_arena_era"]] = S[["n_lots_arena_era", "active_days_arena_era"]].astype(int)
    S.to_csv(O / "setups.csv", index=False)

    # ---------------------------------------------------------------- sessions.csv
    led = {}
    try:
        for line in open("research/ledger.jsonl"):
            line = line.strip()
            if line:
                e = json.loads(line); led[str(e.get("effective") or e.get("date"))[:10]] = led.get(str(e.get("effective") or e.get("date"))[:10], 0) + 1
    except Exception as ex:
        log("ledger not read:", ex)
    days = sorted(T.date.unique())
    rows = []
    for d in days:
        g = U[U.date == d]; a = g[g.pool == "arena"]; y = g[g.pool == "graveyard"]
        rows.append(dict(date=d, weekday=pd.Timestamp(d).day_name()[:3], arena_era=int(d >= ARENA_FROM), half_day=int(d in HALF_DAYS),
                         short_pack=int(d in SHORT_PACKS), arena_lots=len(a), arena_setups=a.strategy.nunique(),
                         arena_sum_r=round(a.r.sum(), 3), arena_sum_r_gross=round(a.r_gross.sum(), 3),
                         arena_long_lots=int(a.is_long.sum()), gy_lots=len(y), gy_setups=y.strategy.nunique(), gy_sum_r=round(y.r.sum(), 3),
                         dup_lots=int(T[(T.date == d)].dup.sum()), accts_with_lots="+".join(sorted(T[T.date == d].acct.unique())),
                         n_accts=T[T.date == d].acct.nunique(), last_entry=T[T.date == d].entry_time.max().strftime("%H:%M"),
                         last_exit=T[(T.date == d) & (T.overnight == 0)].exit_time.max().strftime("%H:%M"),
                         overnight_lots=int(T[T.date == d].overnight.sum()),
                         ledger_entries_effective=sum(v for k, v in led.items() if (rows[-1]["date"] if rows else "0000") < k <= d)))
    SS = pd.DataFrame(rows).merge(facts, on="date", how="left")
    SS.to_csv(O / "sessions.csv", index=False)

    # ---------------------------------------------------------------- descriptive log (counts only)
    A = U[U.pool == "arena"]; G = U[U.pool == "graveyard"]; PA = A[A.arena_era == 1]
    log("\n== RECONCILIATION (Live, LR8 after costs; descriptive)")
    log("raw closed run-1 lots", len(T), " exact duplicates", int(T.dup.sum()), " counted once", len(U), " sessions", U.date.nunique(),
        f" {U.date.min()}..{U.date.max()}")
    log("arena (Testing A-H + Setup Generator) lots", len(A), " setups", A.strategy.nunique(), " sum R", round(A.r.sum(), 1), " avg", round(A.r.mean(), 4), " before costs", round(A.r_gross.mean(), 4))
    log("  before ARENA lots", int((A.arena_era == 0).sum()), " sessions", A[A.arena_era == 0].date.nunique(), " avg", round(A[A.arena_era == 0].r.mean(), 4), " before costs", round(A[A.arena_era == 0].r_gross.mean(), 4))
    log("  since ARENA lots", len(PA), " sessions", PA.date.nunique(), " setups", PA.strategy.nunique(), " sum R", round(PA.r.sum(), 1), " avg", round(PA.r.mean(), 4), " before costs", round(PA.r_gross.mean(), 4))
    log("    longs", int(PA.is_long.sum()), round(PA[PA.is_long == 1].r.sum(), 1), " shorts", int((PA.is_long == 0).sum()), round(PA[PA.is_long == 0].r.sum(), 1))
    log("graveyard lots", len(G), " setups", G.strategy.nunique(), " sum R", round(G.r.sum(), 1), " avg", round(G.r.mean(), 4),
        " | since ARENA", int((G.arena_era == 1).sum()), round(G[G.arena_era == 1].r.sum(), 1), round(G[G.arena_era == 1].r.mean(), 4))
    log("setups total", U.strategy.nunique(), " arena only", len(set(A.strategy) - set(G.strategy)), " graveyard only", len(set(G.strategy) - set(A.strategy)), " both pools", len(set(A.strategy) & set(G.strategy)))
    log("families", U.family.nunique(), " family groups", U.family_group.nunique(), " | arena families", A.family.nunique(), " groups", A.family_group.nunique(),
        " | since ARENA arena families", PA.family.nunique(), " groups", PA.family_group.nunique())
    log("setup side labels (setups):", setside.value_counts().to_dict(), " lots by side:", U.side_lbl.value_counts().to_dict())
    log("setup_day rows", len(P), " arena", int((P.graveyard == 0).sum()), " graveyard", int((P.graveyard == 1).sum()),
        " arena since ARENA", int(((P.graveyard == 0) & (P.arena_era == 1)).sum()))
    log("\n== lots by account (raw, incl. duplicates)")
    acc = T.groupby("acct").agg(lots=("r", "size"), sessions=("date", "nunique"), first=("date", "min"), last=("date", "max"), setups=("strategy", "nunique"), dups=("dup", "sum"))
    log(acc.to_string())
    log("\n== sessions with no closed Live lot, per account, between its first and last lot")
    for a_, g in T.groupby("acct"):
        miss = [d for d in days if g.date.min() <= d <= g.date.max() and d not in set(g.date)]
        log(f"{a_:9s} first {g.date.min()}  sessions with lots {g.date.nunique()}  missing {len(miss)}: {' '.join(miss)}")
    log("\n== flags (raw lots)")
    log("exact duplicates (same setup|symbol|date|HH:MM):", int(T.dup.sum()), " account pairs:", T[T.dup_n > 1].drop_duplicates("k").dup_accts.value_counts().to_dict(),
        " dates:", T[T.dup].date.min(), "..", T[T.dup].date.max(), " copies with a different R:", int((T[T.dup_n > 1].groupby("k").r.nunique() > 1).sum()), "of", int((T.dup_n > 1).sum() / 2))
    nd = U[U.same_setup_symday_n > 1]
    log("near-duplicates kept: counted-once lots that share setup+symbol+session with another lot:", len(nd), "in", nd.groupby(["strategy", "symbol", "date"]).ngroups, "groups;",
        " of them in more than one account:", int((nd.groupby(["strategy", "symbol", "date"]).acct.nunique() > 1).sum()), "groups")
    log("counted-once lots sharing symbol+session+entry minute+side with another setup's lot:", int((U.sym_min_side_n > 1).sum()),
        " | lots on a symbol-day traded by >1 setup:", int((U.sym_day_setups_n > 1).sum()))
    log("half-day lots (11-27, 12-24):", T[T.half_day == 1].groupby("date").size().to_dict(), " short-pack sessions (12-02, 12-15):", T[T.short_pack == 1].groupby("date").size().to_dict())
    log("date_mismatch (journal date != ET entry date):", int(T.date_mismatch.sum()))
    log("overnight lots (exit on a later calendar day):", int(T.overnight.sum()), T[T.overnight == 1].groupby(["date", "acct"]).size().to_dict(),
        " their sum R", round(T[T.overnight == 1].r.sum(), 2), " exit days", sorted(T[T.overnight == 1].exit_time.dt.strftime("%Y-%m-%d").unique()))
    log("entries before 09:50 ET:", int((T.hm < 590).sum()), " same-day exits after 16:00:", int(((T.exit_time.dt.hour >= 16) & (T.overnight == 0)).sum()), " |r| > 5:", int((T.r.abs() > 5).sum()), " max", round(T.r.max(), 2), " min", round(T.r.min(), 2))
    if packdir:
        sb = T[T.split_basis == 1]
        log("split-basis lots (fill vs its minute bar off by >25%):", len(sb), " symbols", sb.symbol.nunique(), sorted(sb.symbol.unique()), " dates", sb.date.min() if len(sb) else "", "..", sb.date.max() if len(sb) else "",
            " | no bar within 5 min of the entry:", int(T.px_ratio.isna().sum()))
        log("px_ratio of the rest: min", round(T[T.split_basis == 0].px_ratio.min(), 4), " max", round(T[T.split_basis == 0].px_ratio.max(), 4))
        log("stop_mismatch lots (no adjusted R):", int(T.stop_mismatch.sum()), " spy_ret missing:", int(T.spy_ret.isna().sum()), " exit after the pack's last SPY bar:", int(T.exit_after_pack.sum()),
            T[T.exit_after_pack == 1].groupby("date").size().to_dict())
        log("market-adjusted R filled on", int(T.r_adjb.notna().sum()), "of", len(T), " | fitted beta share", round(T.beta_fit.notna().mean(), 3),
            " lots in leveraged / inverse ETFs", int(T.symbol.isin(ETF_BETA).sum()))
        M = PA[PA.r_adjb.notna()]
        log("since-ARENA arena, lots with adjusted R:", len(M), " mean mkt_rb", round(M.mkt_rb.mean(), 4), " avg r", round(M.r.mean(), 4), " avg r_adjb", round(M.r_adjb.mean(), 4), " avg r_adj1", round(M.r_adj1.mean(), 4),
            " beta<0 lots", int((M.beta_used < 0).sum()), " ETF lots", int(M.symbol.isin(ETF_BETA).sum()), " fitted", round(M.beta_fit.notna().mean(), 3))
    log("\n== family groups, counted-once lots (arena | graveyard), setups, setup-days")
    fg = U.groupby(["family_group", "pool"]).agg(lots=("r", "size"), setups=("strategy", "nunique")).unstack(fill_value=0)
    fg.columns = [f"{a}_{b}" for a, b in fg.columns]
    fg["families"] = U.groupby("family_group").family.agg(lambda s: " ".join(sorted(set(s))))
    log(fg.sort_values("lots_arena", ascending=False).to_string())
    (O / "build_log.txt").write_text("Educational only - not financial advice. Builder log (descriptive counts; Live, LR8 after costs).\n" + "\n".join(LOG) + "\n")


if __name__ == "__main__":
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400); pd.set_option("display.max_colwidth", 120)
    main()
