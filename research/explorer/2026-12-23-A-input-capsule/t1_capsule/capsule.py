"""Session input capsule: one capsule-<D>.tar.zst with every input a replay of session D needs, a manifest (sha256 per file) and
a verify / unpack command. Research pilot; reads git objects + the scratch folder prepared by census_git / fetch_inputs / fix_bars /
build_priors_t1. No network, no orders.
  python capsule.py build  --work W --out DIR D [D ...]
  python capsule.py verify FILE                      (sha256 of every file against the manifest; exit 1 on any mismatch)
  python capsule.py unpack FILE DEST [--tmstore DIR] (--tmstore also lays bars + priors out as the fastval replay store wants them)
Layout "dedup" (used): poll logs stay byte-exact as plain jsonl and one zstd stream with a 128 MB window removes the repeats between
polls and accounts. Layout "plain" (size only, in sizes.plain_mb): every item gzip / parquet on its own, as stored today.
Educational only - not financial advice."""
import argparse, gzip, hashlib, io, json, os, shutil, sqlite3, sys, tarfile, tempfile, time
from pathlib import Path
import zstandard as zstd
LEVEL, WINDOW = 12, 27
HALF = {"2026-11-27", "2026-12-24"}
def sha(b): return hashlib.sha256(b).hexdigest()

def journal_slice(db, d):
    src = sqlite3.connect(f"file:{db}?mode=ro", uri=True); f = tempfile.mktemp(suffix=".db"); c = sqlite3.connect(f); n = {}
    for t, w in (("runs", "1=1"), ("trades", f"date='{d}'"), ("signals", f"day='{d}'"), ("orders", f"substr(created_at,1,10)='{d}'")):
        c.execute(src.execute("select sql from sqlite_master where type='table' and name=?", (t,)).fetchone()[0])
        rows = src.execute(f"select * from {t} where {w} order by id").fetchall(); n[t] = len(rows)
        if rows: c.executemany(f"insert into {t} values ({','.join('?' * len(rows[0]))})", rows)
    n["run1_lots"], n["run1_open"] = c.execute("select count(*), sum(exit_time is null) from trades where run_id=1").fetchone()
    n["run1_signals"] = c.execute("select count(*) from signals where run_id=1").fetchone()[0]
    c.commit(); c.execute("vacuum"); c.close(); b = Path(f).read_bytes(); os.unlink(f); return b, n

def build(d, W, out, jdir):
    import pandas as pd, pyarrow.parquet as pq, yaml
    from lib_t1 import ACC, git
    sys.path.insert(0, str(W / "wt")); from mcf.config import _merge
    t00 = time.time(); IN = json.loads((W / "inputs.json").read_text())[d]; head = {a: git("rev-parse", f"origin/{b}").decode().strip() for a, b in ACC.items()}
    items, plain, sec, facts, missing, partial = {}, {}, {}, {}, [], []
    def item(name):
        class X:
            def __enter__(s): s.t = time.time(); items[name] = []; plain[name] = 0; return items[name]
            def __exit__(s, *a): sec[name] = round(time.time() - s.t, 2)
        return X()
    end = "12:59" if d in HALF else "15:59"; pollend = "12:49" if d in HALF else "15:53"
    with item("bars_1min") as L:
        b = (W / f"tmstore/packs/1min-{d}.parquet").read_bytes(); L.append(("bars/1min.parquet", b)); plain["bars_1min"] = len(b)
        x = pq.read_table(io.BytesIO(b), columns=["symbol", "ts", "close"]).to_pandas(); t = pd.DatetimeIndex(x.ts).tz_convert("America/New_York").strftime("%H:%M")
        last = pd.Series(t).groupby(x.symbol.to_numpy(str)).max(); uni_need = {s for u in IN["universe"].values() if u for s in pd.read_csv(W / "universe" / u["file"], keep_default_na=False).symbol}
        facts["bars_1min"] = {"rows": len(x), "symbols": int(last.size), "minutes_present": len(set(t)), "minutes_expected": 210 if d in HALF else 390, "first": min(t), "last": max(t), "SPY_last": last.get("SPY"),
                              "pct_symbols_with_bar_in_last_10_min": round(100 * float((last >= end[:3] + "50").mean()), 1), "universe_symbols_without_any_bar": sorted(uni_need - set(last.index))}
        if max(t) != end or last.get("SPY") != end or len(set(t)) != facts["bars_1min"]["minutes_expected"]: missing.append(f"bars_1min incomplete (last {max(t)}, SPY {last.get('SPY')}, {len(set(t))} minutes)")
    with item("bars_1day") as L:
        b = (W / f"tmstore/packs/1day-{d}.parquet").read_bytes(); L.append(("bars/1day.parquet", b)); plain["bars_1day"] = len(b)
        q = pq.read_table(io.BytesIO(b), columns=["ts"]).to_pandas().ts; q = pd.DatetimeIndex(q).tz_convert("America/New_York").strftime("%Y-%m-%d"); facts["bars_1day"] = {"first": min(q), "last_before_D": max(z for z in set(q) if z < d), "sessions_before_D": len({z for z in q if z < d}), "holds_rows_dated_D": bool((q == d).any()), "note": "use only rows dated < D as inputs"}
    with item("priors_rebuilt") as L:
        info = json.loads((W / f"priors/{d}.json").read_text()); facts["priors"] = info
        for s, n in ((f"{d}.pkl", "live.pkl"), (f"{d}.exact.pkl", "exact.pkl")):
            b = (W / "priors" / s).read_bytes(); L.append((f"priors/{n}", b)); plain["priors_rebuilt"] += len(gzip.compress(b, 6))
        partial.append("priors are REBUILT from bar packs, not the recorded object live used")
        if len(info["minute_packs_used"]) < 15: partial.append(f"priors: only {len(info['minute_packs_used'])} prior minute packs")
    ern = {a: git("show", f"origin/{b}:earnings/{d}.json", ok=True) for a, b in ACC.items()}; setups = {a: git("show", f"origin/{b}:setups/{d}.json", ok=True) for a, b in ACC.items()}
    with item("universe") as L:
        for a, u in IN["universe"].items():
            if not u: missing.append(f"universe {a}"); continue
            b = (W / "universe" / u["file"]).read_bytes(); assert sha(b) == u["sha256"]; L.append((f"universe/{a}.csv", b)); plain["universe"] += len(gzip.compress(b, 6))
            if u["rule"] != "built on the morning of D": partial.append(f"universe {a}: {u['rule']} (built {u['built_at_et']})")
            elif not u["built_before_0930"]: partial.append(f"universe {a}: built {u['built_at_et'][11:19]} ET, after the open (live started late)")
        facts["universe"] = IN["universe"]
    for name, src, folder in (("setups", setups, "setups"), ("earnings", ern, "earnings")):
        with item(name) as L:
            for a, b in src.items():
                if b is None: missing.append(f"{name} {a}"); continue
                L.append((f"{folder}/{a}.json", b)); plain[name] += len(gzip.compress(b, 6))
    ej = {a: json.loads(b) for a, b in ern.items() if b}; facts["earnings"] = {a: {"symbols": len(e.get("symbols", {})), "complete": e.get("complete")} for a, e in ej.items()}
    if any(not e.get("complete") for e in ej.values()): partial.append("earnings calendar was flagged incomplete by live itself (recorded as live used it)")
    sj = {a: json.loads(b) for a, b in setups.items() if b}; facts["setups"] = {a: {"enabled": sum(bool((s or {}).get("enabled")) for s in v["strategies"].values()), "listed": len(v["strategies"])} for a, v in sj.items()}
    with item("config_code") as L:
        cd = W / "config" / IN["code_commit"][:12]; dflt = yaml.safe_load((cd / "default.yaml").read_text())
        for p in sorted(cd.glob("*.yaml")): b = p.read_bytes(); assert sha(b) == IN["config_sha256"][p.stem]; L.append((f"config/raw/{p.name}", b)); plain["config_code"] += len(gzip.compress(b, 6))
        for a in ACC:
            p = cd / f"account_{a}.yaml"; over = (yaml.safe_load(p.read_text()) or {}) if p.exists() else {}
            m = _merge(dflt, over)   # as mcf.replay.harness.config_at, except: Testing H overlay applied when it exists (load_config reads it)
            for k in ("strategies", "exits", "shorts", "live", "universe", "rotation"):   # as freeze_setups: the snapshot wins
                if a in sj and k in sj[a]: m[k] = sj[a][k]
            m["_commit"] = IN["code_commit"][:10]; m["account_name"] = a; L.append((f"config/merged/{a}.json", json.dumps(m, sort_keys=True, default=str).encode()))
        L.append(("code.json", json.dumps({k: IN[k] for k in ("code_commit", "code_commit_utc", "code_rule", "code_commit_0830", "config_same_as_0830_tip", "job_starts_et", "default_branch_commits_during_session")}, indent=1).encode()))
        if IN["default_branch_commits_during_session"]: partial.append(f"code: {len(IN['default_branch_commits_during_session'])} default-branch commits landed during the session; the afternoon job may have run a later one (list in code.json)")
    for name in ("polls", "quotes"):
        with item(name) as L:
            facts[name] = {}
            for a, b in ACC.items():
                fs = git("ls-tree", "-r", "--name-only", f"origin/{b}", f"{name}/{d}").decode().split(); bb = [git("show", f"origin/{b}:{f}") for f in fs]; plain[name] += sum(map(len, bb))
                tx = []
                for g in bb:
                    z = gzip.decompress(g); tx.append(z if not z or z.endswith(b"\n") else z + b"\n")
                tx = b"".join(tx)
                if not tx: missing.append(f"{name} {a}"); continue
                L.append((f"{name}/{a}.jsonl", tx)); r = [json.loads(l) for l in tx.splitlines()]; f = {"files": len(fs), "rows": len(r)}
                if name == "polls":
                    ts = sorted(z["t"] for z in r); s = [int(z[:2]) * 3600 + int(z[3:5]) * 60 + int(z[6:]) for z in ts]; gap = max(((s[i + 1] - s[i], ts[i]) for i in range(len(s) - 1)), default=(0, None))
                    u = IN["universe"][a]; ns = {z["n"] for z in r}; exp = None
                    if u: us = set(pd.read_csv(W / "universe" / u["file"], keep_default_na=False).symbol); exp = len(us - set(ej.get(a, {}).get("symbols", {})))
                    f |= {"first": ts[0], "last": ts[-1], "max_gap_s": gap[0], "max_gap_from": gap[1], "n_in_log": sorted(ns), "universe_minus_earnings": exp}
                    if ts[0] > "09:31:30": partial.append(f"polls {a}: first poll {ts[0]} ET (live started late)")
                    if ts[-1] < pollend: partial.append(f"polls {a}: last poll {ts[-1]} ET")
                    if gap[0] > 300: partial.append(f"polls {a}: {gap[0]} s without a poll from {gap[1]}")
                    if exp not in ns: partial.append(f"universe {a}: {exp} symbols after the earnings filter but the poll log says {sorted(ns)}")
                facts[name][a] = f
    with item("journal") as L:
        facts["journal"] = {}
        for a in ACC:
            b, n = journal_slice(jdir / f"{a}.db", d); L.append((f"journal/{a}.db", b)); plain["journal"] += len(gzip.compress(b, 6)); facts["journal"][a] = n
            if not n["run1_signals"]: partial.append(f"journal {a}: no live signals")
            if n["run1_open"]: partial.append(f"journal {a}: {n['run1_open']} live lots still open")
    with item("borrow") as L:
        idx = {json.loads(l)["day"]: json.loads(l) for l in git("show", "origin/mcf-data-borrow:borrow/index.jsonl").decode().splitlines()}
        have = [f.split("/")[1][:10] for f in git("ls-tree", "-r", "--name-only", "origin/mcf-data-borrow", "borrow/").decode().split() if f.endswith(".csv.gz")]
        close = f"{d} {'13' if d in HALF else '16'}:00:00"; ok = [s for s in sorted(have) if idx.get(s, {}).get("fetched_at_et", s + " 23:59:59") < close]
        if ok:
            s = ok[-1]; b = git("show", f"origin/mcf-data-borrow:borrow/{s}.csv.gz"); L.append(("borrow/snapshot.csv", gzip.decompress(b))); L.append(("borrow/info.json", json.dumps(idx[s]).encode())); plain["borrow"] = len(b)
            at = idx[s]["fetched_at_et"]; facts["borrow"] = {"snapshot": s, "taken_et": at, "stale": s != d, "before_open": at < f"{d} 09:30"}
            if s != d: partial.append(f"borrow stale: last snapshot before the close is {at} ET")
            elif at >= f"{d} 09:30": partial.append(f"borrow taken after the open ({at[11:]} ET)")
        else: missing.append("borrow")
    M = {"session": d, "schema": 1, "built_from": {"data_branch_heads": head, "borrow_head": git("rev-parse", "origin/mcf-data-borrow").decode().strip()}, "replay_ready": not missing, "missing": missing, "partial": partial,
         "recorded": ["polls", "quotes", "universe", "setups", "earnings", "journal"], "rebuilt": ["priors (live.pkl, exact.pkl)"], "refetched_or_release": ["bars"], "inferred": ["code commit, config (from the job start time)"],
         "not_in_capsule": ["SIP NBBO at arbitrary seconds (needed by a setup live did not run)", "broker account state / equity / buying power", "bars as live saw them at each poll (only the late / miss lists)"], "facts": facts}
    files = [(it, n, b) for it, L in items.items() for n, b in L]; M["files"] = {n: {"item": it, "bytes": len(b), "sha256": sha(b)} for it, n, b in files}
    t = time.time(); p = out / f"capsule-{d}.tar.zst"; tmp = p.with_suffix(".tmp"); size = {}
    prm = zstd.ZstdCompressionParameters.from_level(LEVEL, window_log=WINDOW, enable_ldm=True, write_checksum=True)
    with open(tmp, "wb") as fh:
        z = zstd.ZstdCompressor(compression_params=prm).stream_writer(fh, closefd=False)
        def add(tar, n, b): i = tarfile.TarInfo(n); i.size = len(b); i.mode = 0o644; tar.addfile(i, io.BytesIO(b))
        with tarfile.open(fileobj=z, mode="w|", format=tarfile.USTAR_FORMAT) as tar:
            add(tar, "manifest.json", json.dumps(M, indent=1).encode())
            for it in items:
                tar.fileobj.fileobj.flush(zstd.FLUSH_BLOCK) if hasattr(tar.fileobj, "fileobj") else None
                p0 = fh.tell()
                for n, b in items[it]: add(tar, n, b)
                tar.fileobj.fileobj.flush(zstd.FLUSH_BLOCK) if hasattr(tar.fileobj, "fileobj") else None
                size[it] = fh.tell() - p0
        z.flush(zstd.FLUSH_FRAME)
    tmp.replace(p); sec["compress"] = round(time.time() - t, 2); sec["priors_build"] = facts["priors"]["seconds"]; sec["total_excl_priors"] = round(time.time() - t00, 1)
    S = {"session": d, "capsule_mb": round(p.stat().st_size / 1e6, 2), "capsule_sha256": sha(p.read_bytes()), "raw_mb": round(sum(len(b) for *_, b in files) / 1e6, 1), "plain_mb": round(sum(plain.values()) / 1e6, 2),
         "item_dedup_mb": {k: round(v / 1e6, 3) for k, v in size.items()}, "item_plain_mb": {k: round(v / 1e6, 3) for k, v in plain.items()}, "item_raw_mb": {k: round(sum(len(b) for _, b in L) / 1e6, 2) for k, L in items.items()}, "item_seconds": sec,
         "replay_ready": M["replay_ready"], "missing": missing, "partial": partial, "facts": facts}
    print(d, S["capsule_mb"], "MB; plain", S["plain_mb"], "ready", S["replay_ready"], missing, len(partial), "partial", sec, flush=True); return S

def members(f):
    with open(f, "rb") as fh:
        with tarfile.open(fileobj=zstd.ZstdDecompressor(max_window_size=2 ** WINDOW).stream_reader(fh), mode="r|") as tar:
            for i in tar:
                if i.isfile():
                    if i.name.startswith("/") or ".." in i.name.split("/"): raise ValueError(i.name)
                    yield i.name, tar.extractfile(i).read()
def verify(f, dest=None):
    try: return _verify(f, dest)
    except (zstd.ZstdError, tarfile.TarError) as e: return None, [f"archive damaged: {e}"]
def _verify(f, dest=None):
    M, seen, bad = None, set(), []
    for n, b in members(f):
        if n == "manifest.json": M = json.loads(b)
        else:
            seen.add(n)
            if M is None or n not in M["files"] or M["files"][n]["sha256"] != sha(b): bad.append(n); continue
        if dest: p = Path(dest) / n; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b)
    if M is None: return None, ["no manifest"]
    return M, bad + [f"absent: {n}" for n in M["files"] if n not in seen]
if __name__ == "__main__":
    A = argparse.ArgumentParser(); sp = A.add_subparsers(dest="c", required=True)
    b = sp.add_parser("build"); b.add_argument("--work", type=Path, required=True); b.add_argument("--out", type=Path, required=True); b.add_argument("--journals", type=Path, required=True); b.add_argument("--stats", type=Path, required=True); b.add_argument("days", nargs="+")
    v = sp.add_parser("verify"); v.add_argument("file"); u = sp.add_parser("unpack"); u.add_argument("file"); u.add_argument("dest", type=Path); u.add_argument("--tmstore", type=Path); a = A.parse_args()
    if a.c == "build":
        a.out.mkdir(parents=True, exist_ok=True)
        for d in a.days:
            S = build(d, a.work, a.out, a.journals); J = json.loads(a.stats.read_text()) if a.stats.exists() else {}; J[d] = S; a.stats.write_text(json.dumps(J, indent=1, default=str))
    else:
        M, bad = verify(a.file, a.dest if a.c == "unpack" else None)
        if a.c == "unpack" and a.tmstore and not bad:
            d = M["session"]; (a.tmstore / "packs").mkdir(parents=True, exist_ok=True); (a.tmstore / "priors").mkdir(exist_ok=True)
            for k in ("1min", "1day"): shutil.copyfile(a.dest / f"bars/{k}.parquet", a.tmstore / f"packs/{k}-{d}.parquet")
            (a.tmstore / f"priors/{d}.live.pkl.gz").write_bytes(gzip.compress((a.dest / "priors/live.pkl").read_bytes(), 1, mtime=0))
        print(json.dumps({"session": M and M["session"], "files": M and len(M["files"]), "bad": bad, "replay_ready": M and M["replay_ready"], "missing": M and M["missing"], "partial": M and len(M["partial"])})); sys.exit(bool(bad))
