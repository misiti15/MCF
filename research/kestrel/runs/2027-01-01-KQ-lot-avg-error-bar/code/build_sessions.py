"""KQ-20 BUILD (nothing scored): per-session sufficient statistics for the per-lot average.

Educational only - not financial advice.

Reads two committed Live panels (R after LR8 costs), writes
  data/sessions.csv      window, date, n, T, Q (+ descriptive flags), 179 rows = 61 + 40 + 21 + 57
  data/arena_lots.csv.gz slim arena lot rows (61 sessions), so the run stands alone
  data/hashes.txt        sha256 of inputs and outputs
  data/build_log.txt     every check below
Only counts and the per-session sums are produced. No interval, SE, t, rate or window average is computed
or printed (the single R figure printed is the 11-25 session total, a published anchor: DATA.md section 2).

Run from the worktree root:  python3 research/kestrel/runs/2027-01-01-KQ-lot-avg-error-bar/code/build_sessions.py
Optional argument: path to a fresh journal rebuild lots.csv.gz (DATA.md section 3) for the cost-basis cross-check.
"""
import hashlib, io, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
K = os.path.dirname(RUN)
DATA = os.path.join(RUN, "data")
F61 = os.path.join(K, "2027-01-01-KQ-setup-mix", "data", "study_lots.csv.gz")
F57 = os.path.join(K, "2026-12-28-KQ-shared-day-t", "data", "lots.csv.gz")
S57 = os.path.join(K, "2026-12-28-KQ-shared-day-t", "data", "sessions.csv")
SS = os.path.join(K, "2026-12-31-KQ-partial-pooling", "data", "setup_session.csv")
TAGS = os.path.join(K, "2026-12-31-KQ-partial-pooling", "data", "day_tags.csv")
SHA61 = "31a34cc31330fe4ebd2d9e30dd3abac10116cd9faf27d6fd9cf1d62ed39854da"
SHA57 = "9e6fa7b6c1fd28442c2291318fc719fc03653f05522482acb849080a486f1546"
ARENA_START = "2026-12-02"
WINDOWS = {  # name: (first, last, expected sessions, expected arena lots)
    "W-ALL": ("2026-10-06", "2026-12-31", 61, 32905),
    "W-PRE": ("2026-10-06", "2026-12-01", 40, 24865),
    "W-POST": ("2026-12-02", "2026-12-31", 21, 8040),
    "W-KQ02": ("2026-10-06", "2026-12-24", 57, 31831),
}
LOG = []
FAILS = []


def log(s=""):
    print(s)
    LOG.append(str(s))


def check(name, ok, detail=""):
    log(f"[{'OK' if ok else 'FAIL'}] {name}" + (f" - {detail}" if detail else ""))
    if not ok:
        FAILS.append(name)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sess_table(df):
    """date -> n, T, Q in date order; sums taken in file order (float64)."""
    g = df.groupby("date", sort=True)
    out = pd.DataFrame({"n": g.r.size(), "T": g.r.sum(), "Q": g.r.apply(lambda x: float((x * x).sum()))})
    return out.reset_index()


def main():
    log("Educational only - not financial advice")
    log("KQ-20 build log (nothing scored). Source: Live (journal run 1, kind paper), R after LR8 costs.")
    log("Rule-change note: ARENA rulebook from session 2026-12-02 is inside W-ALL and W-KQ02.")
    log(f"numpy {np.__version__} pandas {pd.__version__}")
    log()
    check("input sha256 study_lots.csv.gz (61 sessions)", sha(F61) == SHA61)
    check("input sha256 KQ-02 lots.csv.gz (57 sessions)", sha(F57) == SHA57)

    L = pd.read_csv(F61)
    B = pd.read_csv(F57, low_memory=False)
    log(f"study_lots rows {len(L)} cols {L.shape[1]}; KQ-02 lots rows {len(B)} (dup==0: {(B.dup == 0).sum()})")
    check("study_lots 49,368 rows", len(L) == 49368)
    check("KQ-02 lots 47,843 raw / 47,822 dup==0", len(B) == 47843 and int((B.dup == 0).sum()) == 47822)
    B = B[B.dup == 0].copy()

    # --- locked block, nulls, duplicates -------------------------------------------------------------
    for nm, df in (("study_lots", L), ("KQ-02 lots", B)):
        lo, hi = df.date.min(), df.date.max()
        inlock = int(((df.date >= "2024-11-01") & (df.date <= "2025-02-28")).sum())
        check(f"{nm}: no rows in locked block 2024-11-01..2025-02-28", inlock == 0, f"dates {lo}..{hi}, rows in block {inlock}")
        check(f"{nm}: date starts 2026-10-06", lo == "2026-10-06")
        check(f"{nm}: r has no null / inf", bool(np.isfinite(df.r).all()))
    check("study_lots: (acct, id) unique", not L.duplicated(["acct", "id"]).any())
    check("KQ-02 lots: lot_id unique", not B.lot_id.duplicated().any())
    hm = L.hm.astype(int)
    key = L.strategy + "|" + L.symbol + "|" + L.date + "|" + (hm // 60).astype(str).str.zfill(2) + ":" + (hm % 60).astype(str).str.zfill(2)
    kd = L[key.duplicated(keep=False)]
    nacct = kd.assign(k=key[kd.index]).groupby("k").acct.nunique()
    log(f"study_lots: rows sharing the key setup|symbol|date|HH:MM: {len(kd)} in {len(nacct)} keys; "
        f"keys spanning >1 account: {int((nacct > 1).sum())} (0 expected: cross-account duplicates were dropped upstream; "
        f"same-account repeats are separate stacked lots, kept)")
    check("study_lots: no cross-account duplicate left", int((nacct > 1).sum()) == 0)
    check("graveyard flag is 0/1", set(L.graveyard.unique()) <= {0, 1} and set(B.graveyard.unique()) <= {0, 1})
    check("arena_era == (date >= 2026-12-02)", bool(((L.date >= ARENA_START).astype(int) == L.arena_era).all()))
    gyacct = sorted(L[L.graveyard == 1].acct.unique())
    log(f"accounts with graveyard==1 rows: {gyacct}; arena accounts: {sorted(L[L.graveyard == 0].acct.unique())}")

    # --- cost basis ----------------------------------------------------------------------------------
    A = L[L.graveyard == 0].copy()
    d = A.r_gross - A.r
    log(f"cost basis (arena, 61 sessions): lots with r < r_gross {int((d > 1e-9).sum())}, equal {int((d.abs() <= 1e-9).sum())}, "
        f"r > r_gross {int((d < -1e-9).sum())} of {len(A)}")
    check("cost applied: r <= r_gross on every arena lot, strictly below on >= 99%", bool((d >= -1e-9).all()) and (d > 1e-9).mean() >= 0.99)
    m = A.merge(B[["acct", "lot_id", "r"]].assign(id=B.lot_id.str.split(":").str[1].astype(int)), on=["acct", "id"], how="inner", suffixes=("", "_kq02"))
    check("arena lots to 12-24 match KQ-02's panel one to one", len(m) == 31831 and len(B[B.graveyard == 0]) == 31831, f"matched {len(m)}")
    check("r equal to KQ-02's r within rounding (5 vs 4 decimals)", float((m.r - m.r_kq02).abs().max()) <= 5.1e-5, f"max abs diff {float((m.r - m.r_kq02).abs().max()):.6f}")
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        F = pd.read_csv(sys.argv[1], low_memory=False)
        F = F[F.dup == 0]
        F = F.assign(id=F.lot_id.str.split(":").str[1].astype(int))
        mm = L.merge(F[["acct", "id", "r", "date", "graveyard"]], on=["acct", "id"], how="outer", suffixes=("", "_fresh"), indicator=True)
        both = mm[mm._merge == "both"]
        check("fresh journal rebuild (mcf.costs.cost_r_lr8) has the same lots", len(both) == len(L) == len(F), f"both {len(both)}, fresh {len(F)} (sha256 {sha(sys.argv[1])[:8]})")
        check("fresh rebuild: r within rounding, date and graveyard flag equal",
              float((both.r - both.r_fresh).abs().max()) <= 5.1e-5 and bool((both.date == both.date_fresh).all()) and bool((both.graveyard == both.graveyard_fresh).all()),
              f"max abs r diff {float((both.r - both.r_fresh).abs().max()):.6f}")
    else:
        log("[SKIP] fresh journal rebuild cross-check (no path given)")

    # --- per-session table -----------------------------------------------------------------------------
    s61 = sess_table(A)
    s57 = sess_table(B[B.graveyard == 0])
    tags = pd.read_csv(TAGS)[["date", "weekday", "half_day"]]
    extra = A.groupby("date").agg(n_accts=("acct", "nunique"), n_setups=("strategy", "nunique")).reset_index()
    extra57 = B[B.graveyard == 0].groupby("date").agg(n_accts=("acct", "nunique"), n_setups=("setup", "nunique")).reset_index()
    rows = []
    for w, (a, b, D, N) in WINDOWS.items():
        base, ex = (s57, extra57) if w == "W-KQ02" else (s61, extra)
        t = base[(base.date >= a) & (base.date <= b)].merge(ex, on="date").merge(tags, on="date", how="left")
        t.insert(0, "window", w)
        t["arena_era"] = (t.date >= ARENA_START).astype(int)
        t["largest"] = (t.n == t.n.max()).astype(int)
        t["src"] = "kq02_lots" if w == "W-KQ02" else "study_lots"
        check(f"{w}: {D} sessions / {N:,} arena lots", len(t) == D and int(t.n.sum()) == N, f"got {len(t)} / {int(t.n.sum()):,}")
        check(f"{w}: no missing tag, one row per date", bool(t.half_day.notna().all()) and t.date.is_unique)
        rows.append(t)
    out = pd.concat(rows, ignore_index=True)
    out["half_day"] = out.half_day.astype(int)
    out = out[["window", "date", "n", "T", "Q", "arena_era", "half_day", "weekday", "n_accts", "n_setups", "largest", "src"]]
    p_s = os.path.join(DATA, "sessions.csv")
    out.to_csv(p_s, index=False, float_format="%.10f", lineterminator="\n")
    chk = pd.read_csv(p_s)
    check("sessions.csv round trip (T, Q to 1e-9)", float((chk["T"] - out["T"]).abs().max()) < 1e-9 and float((chk.Q - out.Q).abs().max()) < 1e-9 and len(chk) == 179)

    # --- cross-checks against earlier runs' committed session tables --------------------------------
    k2 = pd.read_csv(S57)[["date", "arena_lots", "arena_sum_r", "half_day", "n_accts"]]
    j = out[out.window == "W-KQ02"].merge(k2, on="date", suffixes=("", "_k"))
    check("W-KQ02 vs KQ-02 sessions.csv: lots equal on 57 sessions", len(j) == 57 and bool((j.n == j.arena_lots).all()))
    # tolerance 0.01: KQ-02's table summed unrounded r, its lots file stores 4 decimals (up to 2,278 lots a session)
    check("W-KQ02 vs KQ-02 sessions.csv: session sum R within 0.01", float((j["T"] - j.arena_sum_r).abs().max()) <= 1e-2, f"max abs diff {float((j['T'] - j.arena_sum_r).abs().max()):.5f}")
    check("half-day flags agree with KQ-02 sessions.csv", bool((j.half_day == j.half_day_k).all()))
    check("n_accts: arena accounts only (KQ-02 counts the Graveyard too), never above it", bool((j.n_accts <= j.n_accts_k).all()))
    pp = pd.read_csv(SS).groupby("date").agg(n=("n_lots_arena", "sum"), T=("sum_r_arena", "sum")).reset_index()
    j = out[out.window == "W-ALL"].merge(pp, on="date", suffixes=("", "_pp"))
    check("W-ALL vs KQ-10 setup_session.csv: lots equal on 61 sessions", len(j) == 61 and bool((j.n == j.n_pp).all()))
    check("W-ALL vs KQ-10 setup_session.csv: session sum R within 0.01", float((j["T"] - j.T_pp).abs().max()) <= 1e-2, f"max abs diff {float((j['T'] - j.T_pp).abs().max()):.5f}")
    a61 = out[out.window == "W-ALL"].set_index("date")
    a57 = out[out.window == "W-KQ02"].set_index("date")
    dd = (a61.loc[a57.index, "T"] - a57["T"]).abs().max()
    check("W-ALL vs W-KQ02 on the 57 shared sessions: n equal, T within 0.03 (4- vs 5-decimal r)", bool((a61.loc[a57.index, "n"] == a57.n).all()) and dd <= 0.03, f"max abs T diff {dd:.5f}")

    # --- descriptive counts ----------------------------------------------------------------------------
    log()
    log("Sessions per window and regime (arena pool):")
    for w in WINDOWS:
        t = out[out.window == w]
        log(f"  {w}: sessions {len(t)} (pre-ARENA {int((t.arena_era == 0).sum())}, ARENA-era {int((t.arena_era == 1).sum())}); lots {int(t.n.sum()):,} "
            f"(pre {int(t[t.arena_era == 0].n.sum()):,}, ARENA-era {int(t[t.arena_era == 1].n.sum()):,}); half days {list(t[t.half_day == 1].date)}; "
            f"lots/session min {int(t.n.min())} median {int(t.n.median())} max {int(t.n.max())}; largest {t[t.largest == 1].date.tolist()}")
    big = a61.loc["2026-11-25"]
    check("11-25: 2,278 arena lots, session total -1,202.4R (+-0.05; published anchor)", int(big.n) == 2278 and abs(big["T"] + 1202.4) <= 0.05, f"n {int(big.n)}, T {big['T']:.2f}")
    check("11-25 is the largest session of W-ALL, W-PRE and W-KQ02", all(out[(out.window == w) & (out.largest == 1)].date.tolist() == ["2026-11-25"] for w in ("W-ALL", "W-PRE", "W-KQ02")))
    reg = a61[a61.index != "2026-11-25"].n.to_numpy()
    check("regular sizes for the made-up cells 5-8: 60 sessions, mean 510.45, mean square 329,064 (PREREG section 5)",
          len(reg) == 60 and abs(reg.mean() - 510.45) < 0.005 and abs((reg.astype(float) ** 2).mean() - 329064) < 0.5,
          f"mean {reg.mean():.4f}, mean square {(reg.astype(float) ** 2).mean():.1f}")
    log(f"  tiny sessions 10-06..10-08 lots: {a61.loc[['2026-10-06', '2026-10-07', '2026-10-08'], 'n'].tolist()} (accounts {a61.loc[['2026-10-06', '2026-10-07', '2026-10-08'], 'n_accts'].tolist()})")
    log(f"  sessions with >= 1,000 lots in W-ALL: {a61[a61.n >= 1000].n.to_dict()}")
    log(f"  arena sides W-ALL: {A.side_lbl.value_counts().to_dict()}; arena setups {A.strategy.nunique()}; accounts {A.acct.nunique()}")
    wk = pd.bdate_range("2026-10-06", "2026-12-31").strftime("%Y-%m-%d")
    log(f"  weekdays in 10-06..12-31 without a session: {[x for x in wk if x not in a61.index]}")

    # --- slim arena lots -------------------------------------------------------------------------------
    slim = A[["date", "acct", "id", "strategy", "side_lbl", "arena_era", "r"]].sort_values(["date", "acct", "id"], kind="stable")
    p_l = os.path.join(DATA, "arena_lots.csv.gz")
    buf = io.StringIO()
    slim.to_csv(buf, index=False, float_format="%.5f", lineterminator="\n")
    import gzip
    with open(p_l, "wb") as f:
        with gzip.GzipFile(fileobj=f, mode="wb", mtime=0, filename="") as g:
            g.write(buf.getvalue().encode())
    s2 = sess_table(pd.read_csv(p_l))
    check("arena_lots.csv.gz: 32,905 rows, per-session n equal and T, Q within 1e-8 of sessions.csv W-ALL",
          int(s2.n.sum()) == 32905 and bool((s2.n.values == a61.n.values).all()) and float(np.abs(s2["T"].values - a61["T"].values).max()) < 1e-8 and float(np.abs(s2.Q.values - a61.Q.values).max()) < 1e-8)

    log()
    log(f"sha256 sessions.csv      {sha(p_s)}")
    log(f"sha256 arena_lots.csv.gz {sha(p_l)}")
    log(f"checks failed: {len(FAILS)} {FAILS if FAILS else ''}")
    with open(os.path.join(DATA, "hashes.txt"), "w") as f:
        f.write(f"{SHA61}  ../../2027-01-01-KQ-setup-mix/data/study_lots.csv.gz  (input)\n")
        f.write(f"{SHA57}  ../../2026-12-28-KQ-shared-day-t/data/lots.csv.gz  (input, anchors only)\n")
        f.write(f"{sha(p_s)}  sessions.csv\n{sha(p_l)}  arena_lots.csv.gz\n")
    with open(os.path.join(DATA, "build_log.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
