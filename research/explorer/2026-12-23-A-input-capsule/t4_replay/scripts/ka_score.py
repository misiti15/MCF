"""Scorer port of fastval r4 ka_score.py / live_prep.py / fs_post.lots_from_runs / baseline build_live.py. The frozen post-process
is unchanged: LR8 lots, T2g entry = decision + 54.92 s, E3r borrow filter (leave-family-out), VA -0.036R. All inputs come from the
input root (journal slice = live truth, borrow snapshot, universe).
usage: ka_score.py RUNS ROOT TASKS.json OUT.json [--days d1,d2] [--allow-test] [--drop-not-run] [--subset parents.json:GROUP]
TEST sessions are refused without --allow-test (scored once, after the clock is frozen). Educational only - not financial advice."""
import glob, json, os, sys
from pathlib import Path
import numpy as np, pandas as pd
ENG = Path("/tmp/claude-0/-home-user-MCF/eb9fdbf1-da90-55f4-a89d-075c91a83b7d/scratchpad/eng")
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(ENG / "wt"))
_cwd = os.getcwd(); os.chdir(ENG / "wt")
import mcf.costs as C  # noqa: E402
MODEL = C.live_model(C._report_cfg()); os.chdir(_cwd)
import score_method as SM  # noqa: E402
from ka_root import root  # noqa: E402
NY = "America/New_York"; LAG_G, CONST = 54.92171, 0.036
RES = tuple(x.lower() for x in SM.RESOURCE)
TEST = {"2026-12-02", "2026-12-15", "2026-12-21", "2026-12-22", "2026-12-23"}


def gclass(status, reason):
    r = str(reason or "").lower()
    if status == "submitted":
        return "pass"
    if status == "rejected" or any(k in r for k in RES):
        return "book"
    if "not shortable" in r or "etb" in r or "split-tape" in r:
        return "etb"
    if "spread" in r or "quote" in r or "crosscheck" in r or "two-sided" in r:
        return "spread"
    if "cost filter" in r:
        return "cost"
    return "other"


def bucket(ts):
    return SM._utc(pd.Series(ts).astype(str)).dt.tz_convert(NY).dt.floor("5min").dt.strftime("%H:%M")


def lots_from_run(f, acc, day):
    try:
        tr = pd.read_csv(f, keep_default_na=False, na_values=[""])
    except pd.errors.EmptyDataError:
        return []
    if not len(tr):
        return []
    tr = tr[tr["broker_order_id"].notna()]; rows = []
    for _, g in tr.groupby(tr["date"].astype(str).str[:10] + "|" + tr["broker_order_id"].astype(str)):
        f0 = g.iloc[0]; e, s = float(f0["entry"]), float(f0["stop"]); q = float(pd.to_numeric(g["shares"], errors="coerce").abs().sum()); risk = abs(e - s) * q
        parts = [p for _, row in g.iterrows() for p in C.parts_from_row(row)]; pnl = float(pd.to_numeric(g["pnl"], errors="coerce").sum())
        tgt = f0.get("target"); tgt = None if pd.isna(tgt) else float(tgt)
        cost = C.lot_costs(int(f0["side"]), e, q, parts, tgt, day, MODEL)["total"]
        rows.append(dict(setup=f0["strategy"], symbol=str(f0["symbol"]), side=int(f0["side"]), signal_time=f0["signal_time"], entry_time=f0["entry_time"],
                         exit_reason=str(f0["exit_reason"]), entry=e, stop=s, r=(pnl - cost) / risk if risk > 0 else np.nan, cost_r=cost / risk if risk > 0 else np.nan, account=acc, date=day))
    return rows


def journal(folder):
    """(trades, signals) of the capsule's journal slice: parquet pair or one sqlite file per account; run 1 (Live) only."""
    f = Path(folder) / "journal"
    if (f / "trades.parquet").exists():
        t, s = pd.read_parquet(f / "trades.parquet"), pd.read_parquet(f / "signals.parquet")
    else:
        import sqlite3
        T, G = [], []
        for x in sorted(f.glob("*.db")):
            c = sqlite3.connect(f"file:{x}?mode=ro", uri=True)
            T.append(pd.read_sql("select * from trades where run_id=1", c).assign(account=x.stem)); G.append(pd.read_sql("select * from signals where run_id=1", c).assign(account=x.stem)); c.close()
        if not T:
            raise FileNotFoundError(f"{f}: no journal slice")
        t, s = pd.concat([x for x in T if len(x)], ignore_index=True), pd.concat([x for x in G if len(x)], ignore_index=True)
    return t[t.run_id == 1], s[s.run_id == 1]


def load_root(R, days):
    """live truth, ETB skips by family, borrow flags."""
    trs, sg, BD, info = [], [], {}, {}
    for d in days:
        g = lambda p: sorted(glob.glob(str(R / d / p)))[0]
        t, s = journal(R / d); trs.append(t); sg.append(s)
        f = g("borrow/*.csv*"); b = pd.read_csv(f, usecols=["symbol", "shortable", "easy_to_borrow"], keep_default_na=False)
        j = Path(f).parent / "info.json"; info[d] = json.loads(j.read_text())["day"] if j.exists() else Path(f).name[:10]
        BD.update({(d, str(y)): str(a) in ("1", "1.0", "True") and str(e) in ("1", "1.0", "True") for y, a, e in zip(b.symbol, b.shortable, b.easy_to_borrow)})
    T = C.with_cost_r(pd.concat(trs, ignore_index=True)).rename(columns={"r_multiple": "r", "strategy": "setup"})
    T["cost_r"] = T.r_raw - T.r; T = T[T.exit_time.notna()].sort_values("account"); T["entry_utc"] = SM._utc(T.entry_time); T["date"] = T.date.astype(str).str[:10]
    T = T.drop_duplicates(["setup", "symbol", "entry_utc"]).reset_index(drop=True)
    S = pd.concat(sg, ignore_index=True).rename(columns={"strategy": "setup"}); S["date"] = S.day.astype(str).str[:10]
    E = {}
    x = S[S.reason.fillna("").str.contains("not shortable/ETB", regex=False) & (S.account != "graveyard")]      # r2 extract_book: 9 accounts
    for d, s, st in zip(x.date, x.symbol, x.setup):
        E.setdefault((d, s), set()).add(root(st))
    return T, S, BD, E, info


def borrow_cols(X, BD, E):
    X["borrow_ok"] = [BD.get((d, s)) for d, s in zip(X.date, X.symbol)]
    X["etb_lfo"] = [bool(E.get((d, s), set()) - {root(f)}) for d, s, f in zip(X.date, X.symbol, X.setup)]
    return X


def load_engine(runs, tasks):
    P, S, W, bad = [], [], [], []
    for n, a, d in tasks:
        o = Path(runs) / a / d
        if not (o / f"{n}.stats.json").exists():
            bad.append((n, a, d)); continue
        P += lots_from_run(o / f"{n}.trades.csv.gz", a, d)
        for k, l in (("signals", S), ("whatif", W)):
            try:
                x = pd.read_csv(o / f"{n}.{k}.csv.gz", keep_default_na=False, na_values=[""])
            except pd.errors.EmptyDataError:
                continue
            if len(x):
                l.append(x.assign(account=a, date=d))
    S = pd.concat(S, ignore_index=True).rename(columns={"strategy": "setup"}); W = pd.concat(W, ignore_index=True).rename(columns={"strategy": "setup"})
    W["why"] = W.meta.fillna("").str.extract(r"why=(.*)$")[0].fillna("")
    return pd.DataFrame(P), S, W, bad


def stack(P, W, BD, E):
    med = P.groupby(["setup", "exit_reason"]).cost_r.median().to_dict(); allm = P.cost_r.median(); W = W.copy()
    W["r"] = W.r_multiple - [med.get((s, e), allm) for s, e in zip(W.setup, W.exit_reason.astype(str))]
    w = W[W.why.str.contains("not shortable|ETB", regex=True) & (W.side == -1)].copy(); w["kind"] = "etb_whatif"
    X = borrow_cols(pd.concat([P.assign(kind="lot"), w], ignore_index=True), BD, E)
    X = X[~((X.side == -1) & (X.borrow_ok.eq(False) | X.etb_lfo))]; X = X[(X.kind == "lot") | X.borrow_ok.eq(True)].copy()
    return pd.DataFrame({"setup": X.setup.values, "symbol": X.symbol.values, "side": X.side.values, "account": X.account.values, "date": X.date.values,
                         "signal_time": X.signal_time.astype(str).values, "entry_time": pd.DatetimeIndex(SM._utc(X.signal_time.astype(str)) + pd.Timedelta(seconds=LAG_G)),
                         "r": X.r.values - CONST, "kind": X.kind.values})


def engine_signals(S, BD, E):
    S = S.copy(); S["cls"] = [gclass(a, b) for a, b in zip(S.status, S.reason)]; S = borrow_cols(S, BD, E); sh = S.side == -1
    S.loc[sh & (S.cls == "pass") & (S.borrow_ok.eq(False) | S.etb_lfo), "cls"] = "etb"
    S.loc[sh & (S.cls == "etb") & S.borrow_ok.eq(True) & ~S.etb_lfo & S.reason.fillna("").str.contains("not shortable", regex=False), "cls"] = "pass"
    S["bucket"] = bucket(S.ts)
    return S[["setup", "account", "date", "symbol", "side", "bucket", "cls"]]


KEY = ["setup", "account", "date", "symbol", "bucket"]


def sig_identity(Se, Sl):
    pri = {"pass": 0, "etb": 1, "spread": 2, "cost": 3, "other": 4, "book": 5}
    first = lambda S: S.assign(p=S.cls.map(pri)).sort_values("p", kind="stable").drop_duplicates(KEY)
    m = first(Sl).merge(first(Se), on=KEY, how="outer", suffixes=("_l", "_e"), indicator=True)
    nl = int((m._merge != "right_only").sum()); both = m[m._merge == "both"]; ne = int((m._merge == "right_only").sum())
    nb = both[(both.cls_l != "book") & (both.cls_e != "book")]
    return {"live": nl, "eng": len(both) + ne, "both": len(both), "match": len(both) / nl if nl else None, "extra": ne / nl if nl else None,
            "gate_n": len(nb), "gate_identity": float((nb.cls_l == nb.cls_e).mean()) if len(nb) else None}, m


def lots(pred, live, names, cover):
    old = SM.setups_for; SM.setups_for = lambda which="holdout": list(names)
    try:
        m = SM.score(pred, cover=cover, which="x", scope="all", live=live, min_n=10)
    finally:
        SM.setups_for = old
    return m


def run(runs, R, tasks, allow_test=False, names=None):
    days = sorted({t[2] for t in tasks})
    if set(days) & TEST and not allow_test:
        raise SystemExit("TEST sessions in the task list: refused without --allow-test (PREREG)")
    if names is not None:
        tasks = [t for t in tasks if t[0] in names]
    P, S, W, bad = load_engine(runs, tasks); T, Sl, BD, E, snap = load_root(Path(R), days)
    keep = set(map(tuple, tasks)); assert len({(n, d) for n, a, d in keep}) == len(keep), "a setup-day sits in two accounts"
    pred = stack(P, W, BD, E); L = T[[(s, a, d) in keep for s, a, d in zip(T.setup, T.account, T.date)]].reset_index(drop=True)
    Sl = Sl[[(s, a, d) in keep for s, a, d in zip(Sl.setup, Sl.account, Sl.date)]].copy(); Sl["cls"] = [gclass(a, b) for a, b in zip(Sl.status, Sl.reason)]; Sl["bucket"] = bucket(Sl.ts)
    Se = engine_signals(S, BD, E); si, mk = sig_identity(Se, Sl[["setup", "account", "date", "symbol", "side", "bucket", "cls"]])
    cover = pd.DataFrame(sorted({(a, d) for _, a, d in keep}), columns=["account", "date"]); nm = sorted({t[0] for t in tasks})
    m = lots(pred, L, nm, cover); keepk = ("live_trades", "pred_trades", "matched", "match", "extra", "r_bias", "r_bias_ci", "level_bias_trade_weighted", "setup_n", "setup_pearson", "setup_sign_agree")
    out = {"tasks": len(tasks), "not_run": bad, "days": days, "borrow_snapshot": snap, "signals": si, "lots": {k: m.get(k) for k in keepk}, "by_day": {}}
    for d in days:
        s1, _ = sig_identity(Se[Se.date == d], Sl[Sl.date == d]); mm = lots(pred, L, nm, cover[cover.date == d])
        out["by_day"][d] = {"signals": s1, "lots": {k: mm.get(k) for k in ("live_trades", "pred_trades", "matched", "match", "extra")}}
    return out, pred, L, mk, m["per_setup"]


if __name__ == "__main__":
    a = sys.argv; tasks = [tuple(x) for x in json.load(open(a[3]))]
    if "--days" in a:
        ds = a[a.index("--days") + 1].split(","); tasks = [t for t in tasks if t[2] in ds]
    if "--drop-not-run" in a:          # leave setups FASTSIG cannot run out of the cover (default: their live lots count as missed)
        tasks = [t for t in tasks if (Path(a[1]) / t[1] / t[2] / f"{t[0]}.stats.json").exists()]
    names = None
    if "--subset" in a:
        f, g = a[a.index("--subset") + 1].rsplit(":", 1); names = {k for k, v in json.load(open(f)).items() if v == g}
    o, pred, L, mk, ps = run(a[1], a[2], tasks, "--allow-test" in a, names)
    json.dump(o, open(a[4], "w"), indent=1, default=str)
    pred.to_parquet(a[4].replace(".json", "_pred.parquet")); L[["setup", "symbol", "side", "account", "date", "signal_time", "entry_time", "exit_time", "r", "exit_reason"]].to_parquet(a[4].replace(".json", "_live.parquet")); mk.to_csv(a[4].replace(".json", "_sigkeys.csv.gz"), index=False)
    print(json.dumps({k: v for k, v in o.items() if k != "by_day"}, default=str)); [print(d, v) for d, v in o["by_day"].items()]
