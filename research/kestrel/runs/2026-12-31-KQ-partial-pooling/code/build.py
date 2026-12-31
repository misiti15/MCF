"""KQ-10 partial pooling by mechanism: the analysis dataset. DATA ONLY - counts and coverage; no group-level average
R, t or model fit is computed or printed here (whole-panel totals only). 0 configurations tried.
Educational only - not financial advice.

usage (cwd = repo root of the CODE checkout /home/user/MCF-code, so config/ and module paths resolve):
    python <run>/code/build.py <dbdir> <packdir> <scratch outdir> <run>/data
  <dbdir>   journal.db (= mcf-data) + mcf-data-<acct>.db, read-only
  <packdir> 1min-YYYY-MM-DD.parquet Live packs + spy-2026-12-02/15.parquet (fetch_packs.py) + the SPY-only
            1min-2026-12-31.parquet (fetch_spy.py)
Source: Live (paper run 1) closed lots, R after costs on the one LR8 basis (mcf.costs.cost_r_lr8), identical signals
(setup|symbol|session|entry HH:MM) counted once; market-adjusted R per KQ-09 (build_panel.add_madj, unchanged copy of
the KQ-02 / KQ-07 builder).
"""
import hashlib, json, subprocess, sys
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, "."); sys.path.insert(0, str(HERE))
import build_panel as BP
from mcf.report.c3score import day_type

DB, PACKS, SCR, OUT = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
SCR.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
LOG = []


def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.append(s)


# ---------------------------------------------------------------------------------------------- 1. lots + madj
T = BP.load(DB)
sgn = np.sign(T.side.astype(float))
T["side_lbl"] = np.where(sgn > 0, "long", "short")
T["graveyard"] = (T.acct == "graveyard").astype(int)
T["arena_era"] = (T.date >= BP.ARENA_FROM).astype(int)
T["pre0950"] = (T.hm < 590).astype(int)
T["overnight"] = (T.exit_time.dt.strftime("%Y-%m-%d") != T.date).astype(int)
T, facts = BP.add_madj(T, PACKS)
U0 = T[~T.dup]
T["sym_min_side_n"] = T.set_index(["symbol", "date", "hm", "side"]).index.map(U0.groupby(["symbol", "date", "hm", "side"]).size()).fillna(0).astype(int)
T["twin"] = (T.sym_min_side_n > 1).astype(int)          # KM-18: same symbol + entry minute + side as another setup's lot
T["lot_id"] = T.acct + ":" + T.id.astype(str)
keep = ["lot_id", "acct", "strategy", "symbol", "side", "side_lbl", "date", "entry_time", "exit_time", "hm", "hold", "entry", "stop",
        "exit", "exit_reason", "shares", "r", "r_multiple", "r_adjb", "r_adj1", "mkt_rb", "spy_ret", "beta_fit", "beta_used",
        "dup", "graveyard", "arena_era", "pre0950", "overnight", "stop_mismatch", "split_basis", "px_ratio", "exit_after_pack", "twin"]
T[keep].to_parquet(SCR / "lots.parquet")
U = T[~T.dup].copy()
days = sorted(U.date.unique())
log("== whole-panel integrity (Live, LR8 after costs)")
log("raw closed run-1 lots", len(T), "| exact duplicates", int(T.dup.sum()), "| counted once", len(U), "| sessions", len(days), f"{days[0]}..{days[-1]}",
    "| setups", U.strategy.nunique())
log("whole-panel sd of lot R", round(U.r.std(), 3), "| sd of market-adjusted lot R", round(U.r_adjb.std(), 3), "| |r| > 5:", int((U.r.abs() > 5).sum()))
log("lots by journal (raw):", T.groupby("acct").size().to_dict())
log("Graveyard-journal lots (counted once):", int(U.graveyard.sum()), "| other journals:", int((U.graveyard == 0).sum()))
log("entries before 09:50 ET:", int(U.pre0950.sum()), "| overnight lots:", int(U.overnight.sum()), "| twin lots (KM-18):", int(U.twin.sum()))
log("split-basis lots (fill vs entry-minute bar off by > 25% / < 0.8):", int(U.split_basis.sum()), "symbols", U[U.split_basis == 1].symbol.nunique(),
    "dates", U[U.split_basis == 1].date.min(), "..", U[U.split_basis == 1].date.max(), "| lots with no entry-minute bar (unchecked):", int(U.px_ratio.isna().sum()))
log("market-adjusted R filled:", int(U.r_adjb.notna().sum()), "of", len(U), "| stop column mismatch (no adj):", int(U.stop_mismatch.sum()),
    "| point-in-time beta fitted:", int(U.beta_fit.notna().sum()), "| prior beta used:", int((U.beta_fit.isna() & U.beta_used.notna()).sum()),
    "| exit after last SPY bar (SPY return cut short):", int(U.exit_after_pack.sum()))

# ---------------------------------------------------------------------------------------------- 2. tags
setups = sorted(U.strategy.unique())
(SCR / "setups.txt").write_text("\n".join(setups))
subprocess.run([sys.executable, str(HERE / "tags.py"), str(SCR / "setups.txt"), str(SCR / "setup_tags_def.csv")], check=True, capture_output=True)
G = pd.read_csv(SCR / "setup_tags_def.csv", keep_default_na=False)
obs = U.groupby("strategy").side_lbl.agg(lambda s: s.iloc[0] if s.nunique() == 1 else "both")     # the side traded: a definition fact
G["side_obs"] = G.setup.map(obs)
G["side"] = np.where(G.side_def.isin(["long", "short"]), G.side_def, G.side_obs)
G["side_how"] = np.where(G.side_def.isin(["long", "short"]), G.side_how, "side of the journal lots (no side in the definition)")
log("side: definition vs journal lots disagree for", int(((G.side_def != "") & (G.side_obs != "both") & (G.side_def != G.side_obs)).sum()), "setups;",
    "setups trading both sides:", G[G.side_obs == "both"].setup.tolist())
G["mech_fine"] = np.where(G.mech_fine.str.startswith("|"), G.side + G.mech_fine, G.mech_fine)
cnt = U.groupby("strategy").agg(n_lots=("r", "size"), active_sessions=("date", "nunique"), first_day=("date", "min"), last_day=("date", "max"),
                                n_gy_lots=("graveyard", "sum"), n_lots_arena_era=("arena_era", "sum"))
G = G.merge(cnt, left_on="setup", right_index=True)
G["gy_share"] = (G.n_gy_lots / G.n_lots).round(3)
G["copy_group_n"] = G.groupby("copy_group").setup.transform("size")
cols = ["setup", "family", "family_group", "is_gen", "side", "mech", "mech_fine", "info_source", "copy_group", "copy_kind", "copy_group_n",
        "reads_flow", "reads_market", "reads_volume", "reads_gap", "reads_level", "reads_price", "n_feats", "feats", "window_from", "window_to",
        "n_lots", "active_sessions", "first_day", "last_day", "n_gy_lots", "gy_share", "n_lots_arena_era",
        "side_how", "mech_how", "info_how", "def_source", "def_ref"]
G = G[cols]
G.to_csv(OUT / "setup_tags.csv", index=False)

# ---------------------------------------------------------------------------------------------- 3. day tags (09:50)
import glob, os
daily = pd.read_csv(OUT / "spy_daily.csv").set_index("date")
rows = []
for d in days:
    b = pd.read_parquet(os.path.join(PACKS, f"1min-{d}.parquet"), columns=["symbol", "ts", "open", "high", "low", "close"])
    s = b[b.symbol == "SPY"].set_index("ts").sort_index()
    s.index = s.index.tz_convert("America/New_York")
    s = s[(s.index.hour * 60 + s.index.minute >= 570) & (s.index.hour < 16)]
    prev = float(daily.close[daily.index < d].iloc[-1])
    pre = s[s.index.hour * 60 + s.index.minute < 590]
    o = float(s.open.iloc[0]); c = float(pre.close.iloc[-1])
    tag = day_type(s[["open", "close"]], prev)                       # mcf/report/c3score.py, unchanged, default bands
    gap_tag, drift_tag = [x.strip() for x in tag.split("/")]
    rows.append(dict(date=d, day_type9=tag, gap_tag=gap_tag, day_type3=drift_tag.replace("0950 ", ""),
                     prev_close=prev, open_0930=o, close_0949=c, gap_pct=round((o / prev - 1) * 100, 4), drift_pct=round((c / o - 1) * 100, 4),
                     range_0930_0950_pct=round((pre.high.max() / pre.low.min() - 1) * 100, 4),
                     pos_in_range=round((c - pre.low.min()) / (pre.high.max() - pre.low.min()), 3),
                     first_bar=s.index[0].strftime("%H:%M"), bars_pre0950=len(pre),
                     arena_era=int(d >= BP.ARENA_FROM), half_day=int(d in BP.HALF_DAYS), short_pack=int(d in BP.SHORT_PACKS),
                     no_pack=int(d == "2026-12-31"), weekday=pd.Timestamp(d).day_name()[:3]))
D = pd.DataFrame(rows)
sess = U.groupby("date").agg(n_lots=("r", "size"), n_setups=("strategy", "nunique"), n_gy_lots=("graveyard", "sum"), n_adj=("r_adjb", lambda x: int(x.notna().sum())),
                             n_split_basis=("split_basis", "sum"), n_exit_after_pack=("exit_after_pack", "sum")).reset_index()
D = D.merge(sess, on="date"); D["adj_cover"] = (D.n_adj / D.n_lots).round(4)
D.to_csv(OUT / "day_tags.csv", index=False)
log("day tags: first SPY bar not 09:30 on", int((D.first_bar != "09:30").sum()), "sessions; fewer than 20 bars before 09:50 on", int((D.bars_pre0950 < 20).sum()))

# ---------------------------------------------------------------------------------------------- 4. setup x session
U["adj_ok"] = U.r_adjb.notna().astype(int); U["ar"] = (U.graveyard == 0).astype(int)
for c, src in (("r_ar", "r"), ("adj_ar", "r_adjb")):
    U[c] = U[src].where(U.graveyard == 0)
g = U.groupby(["date", "strategy"], sort=True)
P = g.agg(n_lots=("r", "size"), sum_r=("r", "sum"), n_adj=("adj_ok", "sum"), sum_r_adjb=("r_adjb", "sum"), sum_r_adj1=("r_adj1", "sum"),
          n_lots_arena=("ar", "sum"), sum_r_arena=("r_ar", "sum"), sum_r_adjb_arena=("adj_ar", "sum"),
          n_adj_arena=("adj_ar", lambda x: int(x.notna().sum())),
          n_gy_lots=("graveyard", "sum"), n_symbols=("symbol", "nunique"), accts=("acct", lambda a: "+".join(sorted(set(a)))),
          n_split_basis=("split_basis", "sum"), n_pre0950=("pre0950", "sum"), n_twin=("twin", "sum"), n_exit_after_pack=("exit_after_pack", "sum"),
          n_long=("side_lbl", lambda s: int((s == "long").sum())), first_entry=("hm", "min")).reset_index().rename(columns={"strategy": "setup"})
P["mean_r"] = P.sum_r / P.n_lots
P["mean_r_adjb"] = (P.sum_r_adjb / P.n_adj).where(P.n_adj > 0)
P["mean_r_adj1"] = (P.sum_r_adj1 / P.n_adj).where(P.n_adj > 0)
P["gy_share"] = P.n_gy_lots / P.n_lots
P = P.merge(G[["setup", "family", "family_group", "is_gen", "side", "mech", "info_source", "copy_group"]], on="setup")
P = P.merge(D[["date", "day_type3", "gap_tag", "arena_era", "half_day", "short_pack", "no_pack"]], on="date")
P = P[["date", "setup", "n_lots", "sum_r", "mean_r", "n_adj", "sum_r_adjb", "mean_r_adjb", "mean_r_adj1", "accts", "n_gy_lots", "gy_share",
       "n_long", "n_lots_arena", "sum_r_arena", "n_adj_arena", "sum_r_adjb_arena", "n_symbols", "n_split_basis", "n_pre0950", "n_twin",
       "n_exit_after_pack", "first_entry", "family", "family_group", "is_gen", "side", "mech", "info_source", "copy_group",
       "day_type3", "gap_tag", "arena_era", "half_day", "short_pack", "no_pack"]].round(4).sort_values(["date", "setup"])
P.to_csv(OUT / "setup_session.csv", index=False)
log("setup_session.csv rows", len(P), "| with market-adjusted R", int((P.n_adj > 0).sum()), "| rows with any Graveyard-journal lot", int((P.n_gy_lots > 0).sum()),
    "| rows all-Graveyard", int((P.n_gy_lots == P.n_lots).sum()), "| single-lot rows", int((P.n_lots == 1).sum()), "| median lots per row", float(P.n_lots.median()))

# ---------------------------------------------------------------------------------------------- 5. COUNTS by tag level
L = U.merge(G[["setup", "family_group", "is_gen", "side", "mech", "info_source", "copy_group"]], left_on="strategy", right_on="setup", suffixes=("", "_t"))
L = L.merge(D[["date", "day_type3", "gap_tag", "day_type9"]], on="date")
L["side"] = L["side_t"]                                   # the SETUP's side tag (long / short / both), not the lot's sign


def counts(keys, name, df=L, minrows=0):
    c = df.groupby(keys).agg(setups=("strategy", "nunique"), copy_groups=("copy_group", "nunique"), lots=("r", "size"), sessions=("date", "nunique"),
                             setup_sessions=("k", lambda x: df.loc[x.index, ["strategy", "date"]].drop_duplicates().shape[0]),
                             lots_arena_era=("arena_era", "sum"), gy_lots=("graveyard", "sum")).reset_index()
    log(f"\n== COUNTS by {name}"); log(c.to_string(index=False)); return c


for keys, name in ((["family_group"], "family group"), (["side"], "side"), (["mech"], "mechanism"), (["info_source"], "information source"),
                   (["is_gen"], "is_gen"), (["is_gen", "info_source"], "is_gen x information source"), (["is_gen", "mech"], "is_gen x mechanism"),
                   (["arena_era"], "era (0 = before ARENA 12-02, 1 = since)"), (["day_type3"], "day type (09:50 drift)"), (["gap_tag"], "gap tag"), (["day_type9"], "day type 9 (c3score tag)"),
                   (["side", "mech"], "side x mechanism"), (["side", "info_source"], "side x information source"),
                   (["side", "day_type3"], "side x day type"), (["mech", "info_source"], "mechanism x information source")):
    counts(keys, name)
log("\n== sessions per day-type level:", D.day_type3.value_counts().to_dict(), "| gap:", D.gap_tag.value_counts().to_dict(),
    "| since ARENA:", D[D.arena_era == 1].day_type3.value_counts().to_dict())
log("copy groups:", G.copy_group.nunique(), "| with more than one member:", int((G.groupby("copy_group").size() > 1).sum()), "| setups that are copies:", int((G.copy_kind != "parent").sum()))
C = counts(["family_group", "side", "mech", "info_source"], "CELL family group x side x mechanism x information source")
C.to_csv(OUT / "cells_static.csv", index=False)
C2 = L.groupby(["family_group", "side", "mech", "info_source", "day_type3"]).agg(setups=("strategy", "nunique"), copy_groups=("copy_group", "nunique"), lots=("r", "size"),
                                                                                 sessions=("date", "nunique")).reset_index()
C2.to_csv(OUT / "cells_daytype.csv", index=False)
for nm, c, thr in (("static cells", C, None), ("cells x day type", C2, None)):
    log(f"\n== estimability of {nm}: cells", len(c), "| >= 3 copy groups:", int((c.copy_groups >= 3).sum()), "| >= 5:", int((c.copy_groups >= 5).sum()),
        "| >= 10 sessions:", int((c.sessions >= 10).sum()), "| >= 3 copy groups and >= 10 sessions:", int(((c.copy_groups >= 3) & (c.sessions >= 10)).sum()),
        "| >= 5 copy groups and >= 15 sessions:", int(((c.copy_groups >= 5) & (c.sessions >= 15)).sum()),
        "| lots in cells with >= 3 copy groups and >= 10 sessions:", int(c[(c.copy_groups >= 3) & (c.sessions >= 10)].lots.sum()), "of", int(c.lots.sum()))
for keys in (["side", "mech"], ["side", "info_source"], ["family_group", "side"], ["mech"], ["info_source"]):
    c = L.groupby(keys + ["day_type3"]).agg(copy_groups=("copy_group", "nunique"), sessions=("date", "nunique")).reset_index()
    log("marginal", "x".join(keys), "x day type: cells", len(c), "| >= 3 copy groups and >= 10 sessions:", int(((c.copy_groups >= 3) & (c.sessions >= 10)).sum()))
ss = P.groupby("setup").date.nunique()
log("\nsetups by active sessions: >= 5:", int((ss >= 5).sum()), ">= 10:", int((ss >= 10).sum()), ">= 15:", int((ss >= 15).sum()), ">= 20:", int((ss >= 20).sum()), ">= 30:", int((ss >= 30).sum()))
log("per-session coverage of market-adjusted R: min", D.adj_cover.min(), "| sessions below 100%:", D[D.adj_cover < 1][["date", "n_lots", "n_adj"]].to_dict("records"))
log("sessions with SPY return cut short (exit after last SPY bar):", D[D.n_exit_after_pack > 0][["date", "n_exit_after_pack"]].to_dict("records"))
(OUT / "build_log.txt").write_text("\n".join(LOG) + "\n")
h = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.glob("*.csv"))}
h["scratch lots.parquet rows"] = len(T)
h["journals"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(DB.glob("*.db"))}
(OUT / "hashes.json").write_text(json.dumps(h, indent=1))
