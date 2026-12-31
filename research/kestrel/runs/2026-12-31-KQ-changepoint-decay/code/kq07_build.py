"""KQ-07 data builder (change-point detection for setup decay). DATA ONLY: descriptive counts and distribution
facts; no change-point statistic, no rolling-rule firing, no forward-R split, 0 configurations tried.
Educational only - not financial advice.

Step 1 (unchanged KQ-02 code, copied into this folder): fetch_journals.sh, fetch_packs.py, build_panel.py
    S=/tmp/kq07/panel
    bash   code/fetch_journals.sh $S                       # -> $S/db/*.db, $S/c_<branch>/ (blob-less clones), $S/tips.txt
    for b in $S/c_mcf-data*; do git -C $b checkout -q HEAD -- setups; done     # per-session setup snapshots (read-only)
    python code/fetch_packs.py $S/packs <owner/repo> <session dates>           # Live 1-minute packs (market-adjusted R)
    python code/build_panel.py $S/db $S/kq02style $S/packs                     # KQ-02 panel, same code, longer window
    git show <trading branch>:research/ledger.jsonl > $S/ledger_trading.jsonl  # read-only, for rule_changes.csv
Step 2 (this file), from the repo root of the research worktree:
    python research/kestrel/runs/2026-12-31-KQ-changepoint-decay/code/kq07_build.py /tmp/kq07/panel <run folder>/data

Source: Live (paper run 1) closed lots of all 10 account journals incl. Graveyard, R after costs on the one LR8 basis
(mcf.costs.cost_r_lr8), identical signals (setup|symbol|session|entry HH:MM) counted once, exactly as KQ-02 /
fable_review_1226 / decay_1222. Market-adjusted R (r_adjb) per KQ-09 (see build_panel.py add_madj).

Writes
  <scratch>/lots.parquet      lot level, duplicates kept and flagged (scratch only, not in git)
  data/setup_day.csv          setup x session x pool with >= 1 lot (accounts pooled inside a pool, duplicates once)
  data/setup_idle.csv         setup x session x pool with NO lot although the session's setup snapshot lists the setup
                              as enabled (idle = 'on, no closed lot') or as benched for the session (benched = 1)
  data/setups.csv             one row per setup x pool: labels, counts, account path, copy / config-change facts
  data/sessions.csv           one row per session: flags, counts, arena / Graveyard day means, ledger entries
  data/rule_changes.csv       ledger entries by effective date (trading-branch ledger, titles cut to 200 chars)
  data/build_log.txt          every printed count
  data/hashes.json            sha256 of every data file + journal tips
"""
import glob, hashlib, json, os, re, sys
from pathlib import Path
import numpy as np, pandas as pd

ARENA_FROM = "2026-12-02"
HALF_DAYS = {"2026-11-27", "2026-12-24"}
SHORT_PACKS = {"2026-12-02", "2026-12-15"}
BRANCHES = {"primary": "mcf-data", "testing": "mcf-data-testing", "testing2": "mcf-data-testing2", "gen": "mcf-data-gen",
            "graveyard": "mcf-data-graveyard", "livelab": "mcf-data-livelab", "explore1": "mcf-data-explore1",
            "testingd": "mcf-data-testingd", "testinge": "mcf-data-testinge", "testingf": "mcf-data-testingf"}
NOT_PARAMS = {"enabled", "benched", "guest", "archived"}        # keys that are switches, not the setup's definition
LOG = []


def log(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.append(s)


def copy_of(s):
    return re.sub(r"(-(WB\d+|RQ[a-z0-9]+|FD))+$", "", str(s))


def snapshots(S: Path) -> pd.DataFrame:
    """One row per session x account x setup that the session's setup snapshot (data branch setups/<date>.json, written
    by the live job) lists as enabled, or names as benched for the session (rotation.benched, rotation.family_benched,
    rotation.footrace.benched). cfg = short hash of the setup's block without the on/off switches."""
    rows = []
    for acct, br in BRANCHES.items():
        for p in sorted(glob.glob(str(S / f"c_{br}" / "setups" / "*.json"))):
            d = os.path.basename(p)[:10]; j = json.load(open(p)); r = j.get("rotation") or {}
            ben = {k: "rotation" for k in (r.get("benched") or [])}
            for fam, v in (r.get("family_benched") or {}).items():
                for k in (v.get("benched", []) if isinstance(v, dict) else v):
                    ben[k] = "family_cap"
            for k in ((r.get("footrace") or {}).get("benched") or []):
                ben[k] = "footrace"
            for k, v in j["strategies"].items():
                if not isinstance(v, dict):
                    continue
                en = bool(v.get("enabled"))
                if en or k in ben:
                    blk = {a: b for a, b in v.items() if a not in NOT_PARAMS}
                    h = hashlib.sha1(json.dumps(blk, sort_keys=True, default=str).encode()).hexdigest()[:8]
                    rows.append((d, acct, k, int(en), ben.get(k, ""), h))
    return pd.DataFrame(rows, columns=["date", "acct", "setup", "enabled", "bench_kind", "cfg"])


def main():
    S = Path(sys.argv[1]); O = Path(sys.argv[2]); O.mkdir(parents=True, exist_ok=True)
    L = pd.read_csv(S / "kq02style" / "lots.csv.gz", low_memory=False, dtype={"dup_accts": str})
    L["dup_accts"] = L.dup_accts.fillna("")
    L["pool"] = np.where(L.graveyard == 1, "graveyard", "arena")
    L["copy_of"] = L.setup.map(copy_of)
    days = sorted(L.date.unique())
    tips = (S / "tips.txt").read_text().strip().splitlines()
    log("journal tips:", "; ".join(t.split()[0] + " " + t.split()[1][:10] + " " + " ".join(t.split()[2:4]) for t in tips))
    log("raw closed Live lots", len(L), " exact duplicates", int(L.dup.sum()), " counted once", int((L.dup == 0).sum()),
        " sessions", len(days), days[0], "..", days[-1], " setups", L.setup.nunique(), " accounts", L.acct.nunique())
    L.to_parquet(S / "lots.parquet", index=False)
    log("lots.parquet rows", len(L), "bytes", (S / "lots.parquet").stat().st_size, "(scratch, not in git)")

    # ------------------------------------------------------------------ snapshots: enabled / benched / config hash
    SN = snapshots(S)
    SN = SN[SN.date.isin(days)].copy()                     # 12-25 holiday snapshots exist; no session, dropped
    SN["pool"] = np.where(SN.acct == "graveyard", "graveyard", "arena")
    log("snapshot rows (enabled or benched) on session days", len(SN), " enabled", int(SN.enabled.sum()), " benched", int((SN.bench_kind != "").sum()),
        SN[SN.bench_kind != ""].groupby(["bench_kind", "acct"]).size().to_dict())
    cov = {a: sorted(set(g.date) - set(SN[SN.acct == a].date)) for a, g in L.groupby("acct")}
    log("lot days without a snapshot, by account:", {a: v for a, v in cov.items() if v})
    m = L.merge(SN[["date", "acct", "setup", "enabled", "bench_kind"]], on=["date", "acct", "setup"], how="left")
    log("lots whose setup the snapshot does not list as enabled:", int((m.enabled != 1).sum()), m[m.enabled != 1].groupby(["date", "acct"]).size().to_dict(),
        " | lots in a benched setup:", int((m.bench_kind.fillna("") != "").sum()))
    snap_days = SN.groupby("pool").date.agg(lambda s: set(s)).to_dict()
    SP = SN.groupby(["date", "setup", "pool"]).agg(enabled=("enabled", "max"), enabled_accts=("acct", lambda a: "+".join(sorted(set(a[SN.loc[a.index, "enabled"] == 1])))),
                                                   bench_kind=("bench_kind", lambda b: "+".join(sorted(set(x for x in b if x)))),
                                                   cfg=("cfg", lambda c: "+".join(sorted(set(c[SN.loc[c.index, "enabled"] == 1]))))).reset_index()

    # ------------------------------------------------------------------ setup_day.csv (>= 1 lot)
    U = L[L.dup == 0].copy()
    U["is_long"] = (U.side == "long").astype(int); U["adj_ok"] = U.r_adjb.notna().astype(int)
    U["r2"] = U.r ** 2; U["win"] = (U.r > 0).astype(int); U["r_at_adj"] = U.r.where(U.adj_ok == 1)
    g = U.groupby(["date", "setup", "pool"], sort=True)
    P = g.agg(n_lots=("r", "size"), sum_r=("r", "sum"), sum_r_gross=("r_gross", "sum"), sum_r2=("r2", "sum"), n_win=("win", "sum"),
              min_r=("r", "min"), max_r=("r", "max"), n_long=("is_long", "sum"), n_symbols=("symbol", "nunique"),
              n_accts=("acct", "nunique"), accts=("acct", lambda a: "+".join(sorted(set(a)))),
              n_adj=("adj_ok", "sum"), sum_r_adjb=("r_adjb", "sum"), sum_r_adj1=("r_adj1", "sum"), sum_r_at_adj=("r_at_adj", "sum"),
              first_entry=("entry_time", "min"), last_entry=("entry_time", "max")).reset_index()
    P["mean_r"] = P.sum_r / P.n_lots; P["mean_r_gross"] = P.sum_r_gross / P.n_lots
    P["mean_r_madj"] = (P.sum_r_adjb / P.n_adj).where(P.n_adj > 0)        # market-adjusted (beta), KQ-09
    P["mean_r_madj1"] = (P.sum_r_adj1 / P.n_adj).where(P.n_adj > 0)       # market-adjusted (beta 1)
    P["graveyard"] = (P.pool == "graveyard").astype(int)
    P["arena_era"] = (P.date >= ARENA_FROM).astype(int)
    P["half_day"] = P.date.isin(HALF_DAYS).astype(int); P["short_pack"] = P.date.isin(SHORT_PACKS).astype(int)
    P = P.merge(SP, on=["date", "setup", "pool"], how="left")
    P["snapshot"] = [int(d in snap_days.get(p, ())) for d, p in zip(P.date, P.pool)]
    P["enabled"] = P.enabled.fillna(0).astype(int); P["benched"] = (P.bench_kind.fillna("") != "").astype(int)
    lab = U.groupby("setup").agg(family=("family", "first"), family_group=("family_group", "first"), origin=("origin", "first")).reset_index()
    setside = U.groupby("setup").side.agg(lambda s: s.iloc[0] if s.nunique() == 1 else "both")
    P = P.merge(lab, on="setup", how="left"); P["copy_of"] = P.setup.map(copy_of); P["side"] = P.setup.map(setside)
    P["first_entry"] = P.first_entry.str[:5]; P["last_entry"] = P.last_entry.str[:5]
    P["idle"] = 0

    # ------------------------------------------------------------------ setup_idle.csv (snapshot on / benched, no lot)
    traded = set(zip(P.date, P.setup, P.pool))
    I = SP[[k not in traded for k in zip(SP.date, SP.setup, SP.pool)]].copy()
    I["benched"] = (I.bench_kind != "").astype(int); I["idle"] = 1
    I["graveyard"] = (I.pool == "graveyard").astype(int); I["arena_era"] = (I.date >= ARENA_FROM).astype(int)
    I["half_day"] = I.date.isin(HALF_DAYS).astype(int); I["short_pack"] = I.date.isin(SHORT_PACKS).astype(int)
    I["copy_of"] = I.setup.map(copy_of)
    I["ever_traded"] = I.setup.isin(set(U.setup)).astype(int)
    I = I[["date", "setup", "pool", "graveyard", "arena_era", "enabled", "enabled_accts", "benched", "bench_kind", "cfg", "copy_of",
           "ever_traded", "half_day", "short_pack"]].sort_values(["date", "setup", "pool"])
    I.to_csv(O / "setup_idle.csv", index=False)
    log("setup_idle.csv rows", len(I), " of them benched", int(I.benched.sum()), " enabled-no-lot", int(((I.enabled == 1) & (I.benched == 0)).sum()),
        " setups that never had a Live lot", I[I.ever_traded == 0].setup.nunique(), " bytes", (O / "setup_idle.csv").stat().st_size)

    # config-hash changes under the same id (enabled sessions in a pool, traded or idle)
    E = SP[SP.enabled == 1].sort_values(["setup", "pool", "date"]).copy()
    E["cfg_prev"] = E.groupby(["setup", "pool"]).cfg.shift(1)
    E["cfg_change"] = (E.cfg_prev.notna() & (E.cfg != E.cfg_prev)).astype(int)
    chg = E[E.cfg_change == 1]
    P = P.merge(E[["date", "setup", "pool", "cfg_change"]], on=["date", "setup", "pool"], how="left")
    P["cfg_change"] = P.cfg_change.fillna(0).astype(int)
    cols = ["date", "setup", "pool", "graveyard", "arena_era", "family", "family_group", "origin", "copy_of", "side", "n_lots", "n_long",
            "n_symbols", "n_accts", "accts", "sum_r", "mean_r", "sum_r_gross", "mean_r_gross", "sum_r2", "n_win", "min_r", "max_r",
            "n_adj", "sum_r_adjb", "sum_r_adj1", "sum_r_at_adj", "mean_r_madj", "mean_r_madj1", "first_entry", "last_entry",
            "snapshot", "enabled", "enabled_accts", "benched", "cfg", "cfg_change", "half_day", "short_pack"]
    P = P[cols].sort_values(["date", "setup", "pool"]).round(4)
    P.to_csv(O / "setup_day.csv", index=False)
    log("setup_day.csv rows", len(P), " arena", int((P.graveyard == 0).sum()), " graveyard", int((P.graveyard == 1).sum()), " bytes", (O / "setup_day.csv").stat().st_size)
    log("setup-days traded with enabled = 0 in the snapshot:", int((P.enabled == 0).sum()), "(of them without any snapshot that day:", int((P.snapshot == 0).sum()), ")")

    # ------------------------------------------------------------------ setups.csv
    def path(a):                                            # per-session account set in date order, repeats collapsed
        out = []
        for x in a:
            if not out or out[-1] != x:
                out.append(x)
        return ">".join(out)
    S1 = U.groupby(["setup", "pool"]).agg(n_lots=("r", "size"), active_days=("date", "nunique"), first_day=("date", "min"), last_day=("date", "max"),
                                          n_long=("is_long", "sum"), sum_r=("r", "sum"), sum_r_adjb=("r_adjb", "sum")).reset_index()
    ap = P.sort_values("date").groupby(["setup", "pool"]).accts.agg(path).rename("acct_path")
    S1 = S1.merge(ap, left_on=["setup", "pool"], right_index=True, how="left")
    post = U[U.arena_era == 1].groupby(["setup", "pool"]).agg(n_lots_arena_era=("r", "size"), active_days_arena_era=("date", "nunique"))
    S1 = S1.merge(post, left_on=["setup", "pool"], right_index=True, how="left").fillna({"n_lots_arena_era": 0, "active_days_arena_era": 0})
    S1[["n_lots_arena_era", "active_days_arena_era"]] = S1[["n_lots_arena_era", "active_days_arena_era"]].astype(int)
    en = SP[SP.enabled == 1].groupby(["setup", "pool"]).agg(enabled_days=("date", "nunique"), first_enabled=("date", "min"), last_enabled=("date", "max"))
    S1 = S1.merge(en, left_on=["setup", "pool"], right_index=True, how="left")
    S1 = S1.merge(I[I.benched == 1].groupby(["setup", "pool"]).size().rename("benched_days"), left_on=["setup", "pool"], right_index=True, how="left")
    S1 = S1.merge(chg.groupby(["setup", "pool"]).date.agg(lambda d: " ".join(d)).rename("cfg_change_days"), left_on=["setup", "pool"], right_index=True, how="left")
    S1[["enabled_days", "benched_days"]] = S1[["enabled_days", "benched_days"]].fillna(0).astype(int)
    S1["cfg_change_days"] = S1.cfg_change_days.fillna("")
    di = {d: i for i, d in enumerate(days)}
    S1["span_sessions"] = S1.last_day.map(di) - S1.first_day.map(di) + 1
    S1["n_acct_moves"] = S1.acct_path.str.count(">")
    S1 = S1.merge(lab, on="setup", how="left"); S1["copy_of"] = S1.setup.map(copy_of); S1["side"] = S1.setup.map(setside)
    S1["is_copy"] = (S1.copy_of != S1.setup).astype(int)
    S1["parent_traded"] = S1.copy_of.isin(set(U.setup)).astype(int) * S1.is_copy
    both = U.groupby("setup").pool.nunique()
    S1["in_both_pools"] = S1.setup.map(both).eq(2).astype(int)
    S1["avg_r"] = S1.sum_r / S1.n_lots
    S1 = S1[["setup", "pool", "family", "family_group", "origin", "copy_of", "is_copy", "parent_traded", "side", "n_lots", "n_long", "active_days",
             "span_sessions", "first_day", "last_day", "n_lots_arena_era", "active_days_arena_era", "enabled_days", "first_enabled", "last_enabled",
             "benched_days", "cfg_change_days", "acct_path", "n_acct_moves", "in_both_pools", "sum_r", "sum_r_adjb", "avg_r"]].round(4)
    S1.to_csv(O / "setups.csv", index=False)

    # ------------------------------------------------------------------ rule_changes.csv (trading-branch ledger)
    led = []
    lp = S / "ledger_trading.jsonl"
    if lp.exists():
        for line in open(lp):
            if line.strip():
                e = json.loads(line)
                led.append(dict(effective=str(e.get("effective") or e.get("date"))[:10], id=e.get("id"), kind=e.get("kind") or "", code=e.get("code") or "",
                                epoch=e.get("epoch") if e.get("epoch") is not None else "", title=re.sub(r"\s+", " ", str(e.get("title") or ""))[:200]))
    RC = pd.DataFrame(led).sort_values(["effective", "id"]) if led else pd.DataFrame(columns=["effective", "id", "kind", "code", "epoch", "title"])
    RC = RC[(RC.effective >= "2026-09-01")]
    RC.to_csv(O / "rule_changes.csv", index=False)
    log("rule_changes.csv rows", len(RC), " effective", RC.effective.min() if len(RC) else "", "..", RC.effective.max() if len(RC) else "")

    # ------------------------------------------------------------------ sessions.csv
    SS = pd.read_csv(S / "kq02style" / "sessions.csv")
    SS = SS.drop(columns=["ledger_entries_effective"])
    A = P[P.graveyard == 0]; G = P[P.graveyard == 1]
    SS = SS.merge(A.groupby("date").agg(arena_setup_mean_r=("mean_r", "mean"), arena_setup_median_r=("mean_r", "median"),
                                        arena_setup_mean_madj=("mean_r_madj", "mean")), left_on="date", right_index=True, how="left")
    SS["arena_lot_mean_r"] = SS.arena_sum_r / SS.arena_lots
    SS = SS.merge(G.groupby("date").agg(gy_setup_mean_r=("mean_r", "mean")), left_on="date", right_index=True, how="left")
    SS["gy_lot_mean_r"] = (SS.gy_sum_r / SS.gy_lots).where(SS.gy_lots > 0)
    SS = SS.merge(SP[(SP.enabled == 1) & (SP.pool == "arena")].groupby("date").setup.nunique().rename("arena_enabled_setups"), left_on="date", right_index=True, how="left")
    SS = SS.merge(SP[(SP.enabled == 1) & (SP.pool == "graveyard")].groupby("date").setup.nunique().rename("gy_enabled_setups"), left_on="date", right_index=True, how="left")
    prev = [""] + days[:-1]
    SS["ledger_entries_effective"] = [int(((RC.effective > p) & (RC.effective <= d)).sum()) if p else int((RC.effective == d).sum()) for p, d in zip(prev, SS.date)]
    cal = pd.to_datetime(SS.date); SS["cal_gap_days"] = cal.diff().dt.days.fillna(0).astype(int)
    SS.round(4).to_csv(O / "sessions.csv", index=False)

    # ------------------------------------------------------------------ descriptive log
    describe(L, U, P, I, S1, SS, SP, chg, days)
    (O / "build_log.txt").write_text("Educational only - not financial advice. KQ-07 builder log (descriptive counts; Live, LR8 after costs).\n" + "\n".join(LOG) + "\n")
    hashes = {"note": "sha256 of the data files of this run; journal tips = branch, commit, commit time", "journal_tips": tips, "files": {}}
    for f in ["setup_day.csv", "setup_idle.csv", "setups.csv", "sessions.csv", "rule_changes.csv", "build_log.txt"]:
        b = (O / f).read_bytes(); hashes["files"][f] = {"sha256": hashlib.sha256(b).hexdigest(), "bytes": len(b)}
    b = (S / "lots.parquet").read_bytes()
    hashes["scratch"] = {"lots.parquet": {"sha256": hashlib.sha256(b).hexdigest(), "bytes": len(b), "rows": len(L), "path": str(S / "lots.parquet")},
                         "kq02style/lots.csv.gz": {"sha256": hashlib.sha256((S / "kq02style" / "lots.csv.gz").read_bytes()).hexdigest()}}
    (O / "hashes.json").write_text(json.dumps(hashes, indent=1) + "\n")


def kurt(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    d = x - x.mean(); return float((d ** 4).mean() / (d ** 2).mean() ** 2 - 3) if len(x) > 3 else np.nan


def lag1(P, col, days, min_days, adjacent_only):
    """Pooled lag-1 autocorrelation of a setup's per-session mean within the setup (each setup demeaned by its own
    mean; pairs = consecutive ACTIVE sessions, or only calendar-adjacent sessions) + the median per-setup value."""
    di = {d: i for i, d in enumerate(days)}; num = da = db = 0.0; per = []; npairs = 0
    for s, g in P.groupby("setup"):
        g = g.sort_values("date"); x = g[col].values.astype(float)
        ok = np.isfinite(x); x = x[ok]; idx = g.date.map(di).values[ok]
        if len(x) < min_days:
            continue
        z = x - x.mean(); a, b = z[:-1], z[1:]
        if adjacent_only:
            keep = np.diff(idx) == 1; a, b = a[keep], b[keep]
        num += float((a * b).sum()); da += float((a ** 2).sum()); db += float((b ** 2).sum()); npairs += len(a)
        if len(a) >= 8 and a.std() > 0 and b.std() > 0:
            per.append(float(np.corrcoef(a, b)[0, 1]))
    return num / np.sqrt(da * db) if da and db else np.nan, float(np.median(per)) if per else np.nan, len(per), npairs


def pair_corr(W, min_common):
    """Mean pairwise correlation between setups' per-session means over the sessions both traded (>= min_common)."""
    cols = list(W.columns); X = W.values; out = []
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            ok = np.isfinite(X[:, i]) & np.isfinite(X[:, j])
            if ok.sum() >= min_common:
                a, b = X[ok, i], X[ok, j]
                if a.std() > 0 and b.std() > 0:
                    out.append((cols[i], cols[j], float(np.corrcoef(a, b)[0, 1]), int(ok.sum())))
    return pd.DataFrame(out, columns=["a", "b", "rho", "n"])


def describe(L, U, P, I, S1, SS, SP, chg, days):
    A = P[P.graveyard == 0]; G = P[P.graveyard == 1]; UA = U[U.pool == "arena"]; UG = U[U.pool == "graveyard"]
    log("\n== COUNTS (Live, LR8 after costs; lots counted once)")
    for nm, u, p in (("arena whole window", UA, A), ("arena before ARENA (..12-01)", UA[UA.arena_era == 0], A[A.arena_era == 0]),
                     ("arena since ARENA (12-02..)", UA[UA.arena_era == 1], A[A.arena_era == 1]), ("graveyard whole window", UG, G),
                     ("graveyard since ARENA", UG[UG.arena_era == 1], G[G.arena_era == 1])):
        log(f"{nm:30s} lots {len(u):6d}  sessions {u.date.nunique():3d}  setups {u.setup.nunique():4d}  setup-days {len(p):5d}  sum R {u.r.sum():9.1f}  avg R {u.r.mean():+.4f}"
            f"  avg R mkt-adj {u.r_adjb.mean():+.4f}")
    log("setups total", U.setup.nunique(), " arena", UA.setup.nunique(), " graveyard", UG.setup.nunique(), " in both pools", len(set(UA.setup) & set(UG.setup)))
    log("\n== lots per account (raw, incl. the 21 duplicate copies)")
    log(L.groupby(["acct", "acct_name"]).agg(lots=("r", "size"), sessions=("date", "nunique"), first=("date", "min"), last=("date", "max"), setups=("setup", "nunique"),
                                             lots_since_arena=("arena_era", "sum")).to_string())
    log("\n== population a sequential monitor could run on (setup x pool series; active session = session with >= 1 closed lot)")
    for nm, s in (("arena", S1[S1.pool == "arena"]), ("graveyard", S1[S1.pool == "graveyard"])):
        log(f"{nm}: setups {len(s)}  active sessions median {s.active_days.median():.0f}  >=8: {int((s.active_days >= 8).sum())}  >=15: {int((s.active_days >= 15).sum())}"
            f"  >=20: {int((s.active_days >= 20).sum())}  >=30: {int((s.active_days >= 30).sum())}  >=40: {int((s.active_days >= 40).sum())} | lots >=30: {int((s.n_lots >= 30).sum())}"
            f"  >=100: {int((s.n_lots >= 100).sum())} | >=15 active AND >=30 lots: {int(((s.active_days >= 15) & (s.n_lots >= 30)).sum())}"
            f"  >=20 AND >=30: {int(((s.active_days >= 20) & (s.n_lots >= 30)).sum())}  >=30 AND >=30: {int(((s.active_days >= 30) & (s.n_lots >= 30)).sum())}")
        log(f"   since ARENA only: >=8 active {int((s.active_days_arena_era >= 8).sum())}  >=15: {int((s.active_days_arena_era >= 15).sum())}  >=20: {int((s.active_days_arena_era >= 20).sum())}"
            f" | >=15 AND >=30 lots: {int(((s.active_days_arena_era >= 15) & (s.n_lots_arena_era >= 30)).sum())}")
        pre = s.active_days - s.active_days_arena_era
        log(f"   both sides of 12-02 (>=8 active before AND >=8 since): {int(((pre >= 8) & (s.active_days_arena_era >= 8)).sum())}   (>=15 before AND >=8 since): {int(((pre >= 15) & (s.active_days_arena_era >= 8)).sum())}")
    T = U.groupby("setup").agg(n=("r", "size"), d=("date", "nunique"))                         # pools joined: one series per setup id
    log(f"pools joined (one series per setup id, arena + its Graveyard time): setups {len(T)}  >=15 active {int((T.d >= 15).sum())}  >=20: {int((T.d >= 20).sum())}"
        f"  >=30: {int((T.d >= 30).sum())} | >=15 AND >=30 lots: {int(((T.d >= 15) & (T.n >= 30)).sum())}  >=20 AND >=30: {int(((T.d >= 20) & (T.n >= 30)).sum())}  >=30 AND >=30: {int(((T.d >= 30) & (T.n >= 30)).sum())}")
    fam = U.groupby(["copy_of"]).agg(n=("r", "size"), d=("date", "nunique"), ids=("setup", "nunique"))
    log(f"copies joined to the parent id (copy_of; -WB / -RQ / -FD cut): series {len(fam)}  >=15 active {int((fam.d >= 15).sum())}  >=20: {int((fam.d >= 20).sum())}  >=30: {int((fam.d >= 30).sum())}"
        f" | >=15 AND >=30 lots: {int(((fam.d >= 15) & (fam.n >= 30)).sum())}")
    a = S1[S1.pool == "arena"]
    log("arena lots per setup-day: median", A.n_lots.median(), " single-lot setup-days", int((A.n_lots == 1).sum()), "of", len(A), " | >=5 lots:", int((A.n_lots >= 5).sum()))
    gap = a[a.active_days >= 15]
    log(f"arena setups with >=15 active sessions ({len(gap)}): share of their first..last span that is active, median {(gap.active_days / gap.span_sessions).median():.2f}"
        f" (min {(gap.active_days / gap.span_sessions).min():.2f}); span median {gap.span_sessions.median():.0f} sessions")

    log("\n== idle sessions (snapshot says enabled, no closed Live lot) and benches")
    log("enabled setup x pool x sessions:", int((SP.enabled == 1).sum()), " with lots", int((P.enabled == 1).sum()), " idle", int(((I.enabled == 1)).sum()),
        " | arena idle", int(((I.enabled == 1) & (I.graveyard == 0)).sum()), " graveyard idle", int(((I.enabled == 1) & (I.graveyard == 1)).sum()))
    log("benched setup-sessions:", int(I.benched.sum()), I[I.benched == 1].groupby(["bench_kind", "pool"]).size().to_dict(), " dates", sorted(I[I.benched == 1].date.unique()))
    log("note: whole-session rotation before the rotation block existed (ROLL1 11-04, spotlight 11-12) shows as enabled = 0, not benched; first snapshot with a rotation block:",
        "see BUILD.md")
    log("sessions with a snapshot, per pool:", {p: int(SP[SP.pool == p].date.nunique()) for p in ("arena", "graveyard")})

    log("\n== distribution of the per-session mean R (setup-day mean_r; Live, LR8)")
    for nm, p in (("arena all setup-days", A), ("arena, setups >=15 active", A[A.setup.isin(a[a.active_days >= 15].setup)]), ("arena before ARENA", A[A.arena_era == 0]),
                  ("arena since ARENA", A[A.arena_era == 1]), ("arena setup-days with >=3 lots", A[A.n_lots >= 3]), ("graveyard all", G)):
        x = p.mean_r
        log(f"{nm:32s} n {len(x):5d}  mean {x.mean():+.3f}  median {x.median():+.3f}  sd {x.std():.3f}  excess kurtosis {kurt(x):6.2f}  skew {x.skew():+.2f}"
            f"  p1 {x.quantile(.01):+.2f}  p5 {x.quantile(.05):+.2f}  p95 {x.quantile(.95):+.2f}  p99 {x.quantile(.99):+.2f}  min {x.min():+.2f}  max {x.max():+.2f}")
    x = A.mean_r_madj.dropna()
    log(f"{'arena market-adjusted (beta)':32s} n {len(x):5d}  mean {x.mean():+.3f}  median {x.median():+.3f}  sd {x.std():.3f}  excess kurtosis {kurt(x):6.2f}  skew {x.skew():+.2f}")
    x = A.sum_r
    log(f"{'arena per-session SUM R':32s} n {len(x):5d}  mean {x.mean():+.3f}  median {x.median():+.3f}  sd {x.std():.3f}  excess kurtosis {kurt(x):6.2f}  skew {x.skew():+.2f}  min {x.min():+.2f}  max {x.max():+.2f}"
        f"  | <= -2R: before ARENA {int((A[A.arena_era == 0].sum_r <= -2).sum())} of {int((A.arena_era == 0).sum())}, since ARENA {int((A[A.arena_era == 1].sum_r <= -2).sum())} of {int((A.arena_era == 1).sum())}")
    keep = a[a.active_days >= 15].setup
    within = A[A.setup.isin(keep)].groupby("setup").mean_r.agg(["std", "mean", "size"])
    log(f"within-setup sd of the per-session mean (arena setups >=15 active, {len(within)}): median {within['std'].median():.3f}  IQR {within['std'].quantile(.25):.3f}..{within['std'].quantile(.75):.3f}"
        f"  | sd across setups of the setup's own mean {within['mean'].std():.3f}")
    wk = A[A.setup.isin(keep)].groupby("setup").mean_r.apply(kurt)
    log(f"within-setup excess kurtosis: median {wk.median():.2f}  IQR {wk.quantile(.25):.2f}..{wk.quantile(.75):.2f}  share > 3: {(wk > 3).mean():.2f}")
    byn = A.assign(b=pd.cut(A.n_lots, [0, 1, 2, 4, 9, 19, 1e9], labels=["1", "2", "3-4", "5-9", "10-19", "20+"])).groupby("b", observed=True).mean_r.agg(["size", "std"])
    log("sd of the per-session mean by lots that session (arena):", {k: (int(v["size"]), round(float(v["std"]), 3)) for k, v in byn.iterrows()})

    log("\n== lag-1 autocorrelation of the per-session mean within a setup (arena; setup-demeaned; pooled | median per setup (setups) | pairs)")
    Ad = A.merge(A.groupby("date").mean_r.mean().rename("day_mean"), left_on="date", right_index=True)
    Ad["mean_r_dd"] = Ad.mean_r - Ad.day_mean
    for md in (15, 20, 30):
        for col, nm in (("mean_r", "raw"), ("mean_r_dd", "arena-day mean removed"), ("mean_r_madj", "market-adjusted (beta)")):
            r1 = lag1(Ad, col, days, md, False); r2 = lag1(Ad, col, days, md, True)
            log(f">= {md} active  {nm:24s} consecutive active sessions: {r1[0]:+.3f} | {r1[1]:+.3f} ({r1[2]}) | {r1[3]}   calendar-adjacent only: {r2[0]:+.3f} | {r2[1]:+.3f} ({r2[2]}) | {r2[3]}")
    dm = SS.set_index("date").arena_setup_mean_r
    log(f"arena-day mean (equal weight over setups) lag-1 autocorrelation over {len(dm)} sessions: {dm.autocorr(1):+.3f}   lot-weighted: {SS.set_index('date').arena_lot_mean_r.autocorr(1):+.3f}"
        f"   since ARENA ({int((SS.arena_era == 1).sum())} sessions): {dm[SS.set_index('date').arena_era == 1].autocorr(1):+.3f}")

    log("\n== cross-setup same-day correlation (arena; per-session means; pairs with >= 10 common active sessions)")
    for md in (15, 20):
        ks = a[a.active_days >= md].setup
        W = A[A.setup.isin(ks)].pivot(index="date", columns="setup", values="mean_r")
        pc = pair_corr(W, 10)
        side = A.drop_duplicates("setup").set_index("setup").side
        pc["same"] = pc.a.map(side).values == pc.b.map(side).values
        cp = A.drop_duplicates("setup").set_index("setup").copy_of
        pc["rel"] = pc.a.map(cp).values == pc.b.map(cp).values
        log(f"setups >= {md} active: {W.shape[1]}  pairs {len(pc)}  mean rho {pc.rho.mean():+.3f}  median {pc.rho.median():+.3f}  share > 0.3: {(pc.rho > .3).mean():.3f}"
            f" | same side {pc[pc.same].rho.mean():+.3f} ({int(pc.same.sum())})  opposite / mixed side {pc[~pc.same].rho.mean():+.3f} ({int((~pc.same).sum())})"
            f" | parent-copy pairs {pc[pc.rel].rho.mean():+.3f} ({int(pc.rel.sum())})")
        Wm = A[A.setup.isin(ks)].pivot(index="date", columns="setup", values="mean_r_madj"); pm = pair_corr(Wm, 10)
        log(f"   market-adjusted (beta): pairs {len(pm)}  mean rho {pm.rho.mean():+.3f}  median {pm.rho.median():+.3f}")
    tot = ((A.mean_r - A.mean_r.mean()) ** 2).sum(); btw = (A.groupby("date").mean_r.transform("mean") - A.mean_r.mean()) ** 2
    log(f"share of the setup-day variance that sits in the arena-day mean (one-way, all {len(A)} arena setup-days): {btw.sum() / tot:.3f}"
        f"   by side: long {var_share(A[A.side == 'long']):.3f}  short {var_share(A[A.side == 'short']):.3f}")
    log(f"sd of the arena-day mean over sessions: equal weight over setups {dm.std():.3f}  lot-weighted {SS.arena_lot_mean_r.std():.3f}  | day mean of longs vs shorts correlation: "
        f"{pd.concat([A[A.side == 'long'].groupby('date').mean_r.mean(), A[A.side == 'short'].groupby('date').mean_r.mean()], axis=1).corr().iloc[0, 1]:+.3f}")

    log("\n== 5 largest |arena-day mean| sessions (equal weight over setups; lots, setups, lot-weighted mean, long / short means)")
    q = SS.set_index("date")
    for d in dm.abs().sort_values(ascending=False).index[:5]:
        p = A[A.date == d]
        log(f"{d} {q.weekday[d]}  setup-mean {dm[d]:+.3f}  lot-mean {q.arena_lot_mean_r[d]:+.3f}  mkt-adj setup-mean {q.arena_setup_mean_madj[d]:+.3f}  setups {len(p)}  lots {int(p.n_lots.sum())}"
            f"  longs {p[p.side == 'long'].mean_r.mean():+.3f} ({int((p.side == 'long').sum())})  shorts {p[p.side == 'short'].mean_r.mean():+.3f} ({int((p.side == 'short').sum())})"
            f"  arena_era {int(q.arena_era[d])}  half_day {int(q.half_day[d])}")
    log("5 largest |lot-weighted arena-day mean|:", {d: round(float(q.arena_lot_mean_r[d]), 3) for d in q.arena_lot_mean_r.abs().sort_values(ascending=False).index[:5]})

    log("\n== half-days, short packs, thin sessions, calendar gaps")
    for d in sorted(HALF_DAYS | SHORT_PACKS):
        log(d, "half-day" if d in HALF_DAYS else "short bar pack (session full)", " arena lots", int(q.arena_lots[d]), " setups", int(q.arena_setups[d]), " last entry", q.last_entry[d],
            " pack SPY last bar", q.pack_spy_last[d], " arena setup-mean", round(float(dm[d]), 3))
    thin = SS[SS.arena_lots < 150]
    log("sessions with < 150 arena lots:", {r.date: int(r.arena_lots) for r in thin.itertuples()})
    log("calendar gaps > 3 days between sessions:", {r.date: int(r.cal_gap_days) for r in SS[SS.cal_gap_days > 3].itertuples()}, " | weekday holidays inside the window with no session: 2026-11-26, 2026-12-25")
    log("packs: SPY bars per session min", int(SS.pack_spy_bars.min()), " sessions with < 380 SPY bars:", {r.date: int(r.pack_spy_bars) for r in SS[SS.pack_spy_bars < 380].itertuples()})
    log("market-adjusted R filled on", int(L.r_adjb.notna().sum()), "of", len(L), "lots; setup-days with mean_r_madj", int(P.mean_r_madj.notna().sum()), "of", len(P))
    log("accounts per session:", SS.groupby("n_accts").size().to_dict(), " first session with all 10:", SS[SS.n_accts == 10].date.min())

    log("\n== version restarts: tuned / twin copies with their own id, and config changes under one id")
    ids = S1.drop_duplicates("setup")
    cps = ids[ids.is_copy == 1]
    suf = cps.setup.str.extract(r"((?:-(?:WB\d+|RQ[a-z0-9]+|FD))+)$")[0]
    log("setup ids", len(ids), " parents (copy_of)", ids.copy_of.nunique(), " ids that are copies (-WB / -RQ / -FD ending):", len(cps), " whose parent id also has Live lots:", int(cps.parent_traded.sum()))
    log("copy endings:", suf.str.replace(r"\d+", "#", regex=True).value_counts().to_dict())
    wb = cps[cps.setup.str.contains(r"-WB\d+")]
    log("Workbench copies (-WB<n>):", len(wb), " with parent traded:", int(wb.parent_traded.sum()), " first days", wb.first_day.min(), "..", wb.first_day.max())
    multi = U.groupby("copy_of").setup.nunique()
    log("parents with 2+ ids:", int((multi >= 2).sum()), " with 3+:", int((multi >= 3).sum()), " max", int(multi.max()))
    ov = 0
    for par, gdf in U[U.copy_of.isin(multi[multi >= 2].index)].groupby("copy_of"):
        ov += int((gdf.groupby("date").setup.nunique() >= 2).sum())
    log("parent-days on which 2+ ids of one parent both traded:", ov)
    log("config-hash changes under one id (enabled sessions, same pool; the setup's block without on/off switches):", len(chg), " setups", chg.setup.nunique(),
        " by date (top 8):", chg.groupby("date").size().sort_values(ascending=False).head(8).to_dict())
    chg_t = chg[chg.setup.isin(set(U.setup))]
    log("   of them on setups with Live lots:", len(chg_t), " setups", chg_t.setup.nunique(), " | setups with >=15 active arena sessions and a change:",
        int(chg_t[chg_t.pool == "arena"].setup.isin(a[a.active_days >= 15].setup).groupby(chg_t[chg_t.pool == "arena"].setup).any().sum()))
    log("account moves (same id, lots in a new account): setups with >= 1 move", int((ids.n_acct_moves >= 1).sum()), " arena->graveyard or back (both pools)", int(ids.in_both_pools.sum()),
        " | arena setups with >=15 active: with a move", int((a[a.active_days >= 15].n_acct_moves >= 1).sum()), "of", int((a.active_days >= 15).sum()))
    # direction of pool switches
    fl = U.sort_values("date").groupby("setup").agg(first_pool=("pool", "first"), last_pool=("pool", "last"), n=("pool", "nunique"))
    log("pool path of the", int((fl.n == 2).sum()), "setups in both pools: first lot in arena", int(((fl.n == 2) & (fl.first_pool == "arena")).sum()), " last lot in graveyard",
        int(((fl.n == 2) & (fl.last_pool == "graveyard")).sum()), " last lot back in arena", int(((fl.n == 2) & (fl.last_pool == "arena")).sum()))


def var_share(p):
    tot = ((p.mean_r - p.mean_r.mean()) ** 2).sum()
    return float(((p.groupby("date").mean_r.transform("mean") - p.mean_r.mean()) ** 2).sum() / tot)


if __name__ == "__main__":
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400); pd.set_option("display.max_colwidth", 120)
    main()
