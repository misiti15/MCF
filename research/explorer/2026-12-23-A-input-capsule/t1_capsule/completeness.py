"""25-session completeness table (item x session), as the archive would have found it. ok / partial / MISSING / rebuilt with a reason.
usage: completeness.py <scratch W> <tables> <packs_orig> <packs_all> <out csv> <sizes json>   Educational only - not financial advice."""
import json, sqlite3, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import pandas as pd, pyarrow.parquet as pq
from lib_t1 import ACC, git
W, TB, PO, PA = map(Path, sys.argv[1:5]); HALF = {"2026-11-27"}
def bars(a):
    d, f = a
    if not Path(f).exists(): return None
    x = pq.read_table(f, columns=["symbol", "ts"]).to_pandas(); t = pd.DatetimeIndex(x.ts).tz_convert("America/New_York").strftime("%H:%M")
    return {"last": max(t), "minutes": len(set(t)), "syms": sorted(set(x.symbol.astype(str)))}
if __name__ == "__main__":
    IN = json.loads((W / "inputs.json").read_text()); days = sorted(IN); P = pd.read_parquet(TB / "polls.parquet", columns=["account", "day", "t", "n"]); Q = pd.read_parquet(TB / "quotes.parquet", columns=["account", "file", "bid"]); Q["day"] = Q.file.str.split("/").str[1]
    idx = {json.loads(l)["day"]: json.loads(l) for l in git("show", "origin/mcf-data-borrow:borrow/index.jsonl").decode().splitlines()}
    snaps = sorted(f.split("/")[1][:10] for f in git("ls-tree", "-r", "--name-only", "origin/mcf-data-borrow", "borrow/").decode().split() if f.endswith(".csv.gz"))
    tree = {a: git("ls-tree", "-r", "-l", f"origin/{b}").decode().splitlines() for a, b in ACC.items()}; have = {a: {l.split("\t")[1] for l in v} for a, v in tree.items()}; add = {}
    for a, v in tree.items():
        for l in v:
            m, p = l.split("\t"); s = p.split("/"); dd = next((z[:10] for z in s if z[:10] in IN), None)
            if dd: k = s[0]; add.setdefault(dd, {}); add[dd][k] = add[dd].get(k, 0) + int(m.split()[3])
    J = {a: sqlite3.connect(f"file:{TB / (a + '.db')}?mode=ro", uri=True) for a in ACC}; sig = {a: dict(c.execute("select day,count(*) from signals where run_id=1 group by day")) for a, c in J.items()}
    lots = {a: {r[0]: r[1:] for r in c.execute("select date,count(*),sum(exit_time is null) from trades where run_id=1 group by date")} for a, c in J.items()}
    with ProcessPoolExecutor(2) as ex: rel = dict(zip(days, ex.map(bars, [(d, str(PO / f"1min-{d}.parquet")) for d in days])))
    R = []
    for d in days:
        r = {"session": d}; u = IN[d]["universe"]; end, mins = ("12:59", 210) if d in HALF else ("15:59", 390); us = set()
        for x in u.values():
            if x: us |= set(pd.read_csv(W / "universe" / x["file"], keep_default_na=False).symbol)
        b = rel[d]
        r["bars_1min (release)"] = "MISSING" if b is None else "ok" if (b["last"], b["minutes"]) == (end, mins) else "ok, but also holds after-close rows 13:00-15:59 (filter them)" if d in HALF and b["minutes"] > 210 else f"PARTIAL: stops {b['last']} ET ({b['minutes']}/{mins} min)"
        if b is None and d == "2026-12-23": r["bars_1min (release)"] = "ok (published 17:34 ET on D; copy here re-fetched)"
        r["universe symbols w/o a bar"] = len(us - set(b["syms"])) if b else None; r["bars_1day (release)"] = "ok" if (PO / f"1day-{d}.parquet").exists() or d == "2026-12-23" else "MISSING"
        ps = [str(x.date()) for x in pd.bdate_range(pd.Timestamp(d) - pd.Timedelta(days=24), pd.Timestamp(d) - pd.Timedelta(days=1)) if (PA / f"1min-{x.date()}.parquet").exists()]
        r["priors"] = f"rebuildable ({len(ps)} prior minute packs" + (", 1-2 of them partial on the release)" if any(z in ps for z in ("2026-12-02", "2026-12-15")) else ")") + "; live object lost"
        late = [a for a, x in u.items() if x and not x["built_before_0930"]]; r["universe.csv"] = "MISSING" if not all(u.values()) else "ok" if not late else f"ok, built after the open in {len(late)}/10 accounts"
        for k, p in (("setups", f"setups/{d}.json"), ("earnings", f"earnings/{d}.json")):
            n = sum(p in have[a] for a in ACC); r[k] = "ok" if n == 10 else f"MISSING in {10 - n}/10"
        inc = sum(not json.loads(git("show", f"origin/{b}:earnings/{d}.json")).get("complete") for a, b in ACC.items() if f"earnings/{d}.json" in have[a]); r["earnings"] += f" (flagged incomplete by live in {inc}/10)" if inc else ""
        r["config + code sha"] = "inferred" + ("" if IN[d]["config_same_as_0830_tip"] else ", config changed between 08:30 and the job start") + (f"; {len(IN[d]['default_branch_commits_during_session'])} commits during the session" if IN[d]["default_branch_commits_during_session"] else "")
        g = P[P.day == d].groupby("account"); s = pd.to_timedelta(P[P.day == d].t).dt.total_seconds(); gap = s.groupby(P[P.day == d].account).apply(lambda z: z.sort_values().diff().max()); f, l = g.t.min(), g.t.max()
        w = []; 
        if len(f) < 10: w.append(f"MISSING in {10 - len(f)}/10")
        n = int((f > "09:31:30").sum()); w += [f"start late in {n}/10 (first {f.min()[:5]}-{f.max()[:5]} ET)"] if n else []
        n = int((l < ("12:49" if d in HALF else "15:53")).sum()); w += [f"end early in {n}/10"] if n else []
        n = int((gap > 300).sum()); w += [f"gap > 5 min in {n}/10 (max {int(gap.max())} s)"] if n else []
        r["polls"] = "ok" if not w else "partial: " + "; ".join(w); r["polls rows"] = int(g.size().sum())
        dn = [min(abs(z - len(set(pd.read_csv(W / "universe" / x["file"], keep_default_na=False).symbol) - set(json.loads(git("show", f"origin/{ACC[a]}:earnings/{d}.json")).get("symbols", {})))) for z in P[(P.day == d) & (P.account == a)].n.unique()) for a, x in u.items() if x and f"earnings/{d}.json" in have[a]]
        r["symbols off vs the poll log (universe - earnings)"] = max(dn)
        q = Q[Q.day == d].groupby("account").size(); sg = {a: sig[a].get(d, 0) for a in ACC}; diff = {a: int(q.get(a, 0)) - sg[a] for a in ACC}; r["live signals"] = sum(sg.values()); r["quote rows"] = int(q.sum()); r["quotes"] = "ok (one row per live signal)" if not any(diff.values()) else f"partial: rows - signals = {sum(diff.values())} net, {sum(v != 0 for v in diff.values())}/10 accounts differ"
        r["quote rows without a bid"] = int(Q[(Q.day == d)].bid.isna().sum())
        lo = {a: lots[a].get(d, (0, 0)) for a in ACC}; r["journal"] = "ok" if not sum(z[1] or 0 for z in lo.values()) else f"partial: {sum(z[1] or 0 for z in lo.values())} lots open"; r["live lots"] = sum(z[0] for z in lo.values())
        c = f"{d} {'13' if d in HALF else '16'}:00:00"; ok = [z for z in snaps if idx.get(z, {}).get("fetched_at_et", z + " 23:59") < c]; at = idx.get(ok[-1], {}).get("fetched_at_et", ok[-1]) if ok else None
        r["borrow"] = "MISSING" if not ok else (f"STALE: {ok[-1]}" + ("" if d not in snaps else f" (own snapshot only at {idx[d]['fetched_at_et'][11:16]} ET)")) if ok[-1] != d else ("ok" if at < f"{d} 09:30" else f"after the open ({at[11:16]} ET)")
        r["data-branch MB added (HEAD files of D)"] = round(sum(add.get(d, {}).values()) / 1e6, 1); r["of which polls MB"] = round(add.get(d, {}).get("polls", 0) / 1e6, 1); R.append(r)
    T = pd.DataFrame(R); T.to_csv(sys.argv[5], index=False); json.dump(add, open(sys.argv[6], "w")); print(T.drop(columns=["priors", "bars_1day (release)"]).to_string())
