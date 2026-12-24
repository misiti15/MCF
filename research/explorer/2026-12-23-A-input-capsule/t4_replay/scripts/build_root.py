"""Build one input root (= unpacked capsule layout) for a session from the live branches / GitHub history (GET only).
Layout per session  <root>/<day>/ :
  bars/1min-<day>.parquet  bars/1day-<day>.parquet      priors/<day>.pkl.gz
  universe/<acct>.csv.gz   setups/<acct>.json           config/<acct>.yaml (merged)   earnings/<acct>.json
  polls/<acct>/*.jsonl.gz  quotes/<acct>/*.jsonl.gz     borrow/<snapday>.csv.gz (last snapshot taken before D's close)
  journal/trades.parquet   journal/signals.parquet      (run 1 rows of D, all accounts)
  manifest.json
usage: build_root.py ROOT DAY --universe prior|morning [--packs DIR] [--prior-packs DIR] [--primary-overlay] [--no-priors]
  prior   = last universe.csv committed before D 09:30 ET (fastval's rule);  morning = the one built_at D (PREREG A2)
  --prior-packs DIR = 1min packs of the 24 days before D used for the priors (fastval had the partial 12-02/12-15 packs)
Educational only - not financial advice. Research only."""
import argparse, gzip, hashlib, io, json, os, pickle, shutil, subprocess, sys, time
from pathlib import Path
import pandas as pd, yaml
S = Path("/tmp/claude-0/-home-user-MCF/eb9fdbf1-da90-55f4-a89d-075c91a83b7d/scratchpad")
ENG = S / "eng"; REPO = "misiti15/MCF"; MCF = "/home/user/MCF"
ACC = {"primary": "mcf-data", **{a: f"mcf-data-{a}" for a in ("testing", "testing2", "gen", "livelab", "explore1", "testingd", "testinge", "testingf", "graveyard")}}
CODE = "claude/intraday-trading-system-witis4"


def git(*a, ok=True):
    r = subprocess.run(["git", "-C", MCF, *a], capture_output=True)
    if r.returncode and ok:
        raise RuntimeError(f"git {a}: {r.stderr[:200]}")
    return r.stdout if not r.returncode else None


def gh_raw(path, ref):
    p = ENG / "gh" / f"{ref[:12]}__{path.replace('/', '_')}"
    if not p.exists():
        r = subprocess.run(["gh", "api", f"repos/{REPO}/contents/{path}?ref={ref}", "-H", "Accept: application/vnd.github.raw"], capture_output=True)
        if r.returncode:
            if b"404" in r.stderr:
                return None
            raise RuntimeError(f"gh {path}@{ref}: {r.stderr[:200]}")
        t = p.with_suffix(f".{os.getpid()}"); t.write_bytes(r.stdout); t.replace(p)
    return p.read_bytes()


def commits(ref, path):
    p = ENG / "gh" / f"commits_{ref.replace('/', '_')}__{path}.json"
    if not p.exists():
        r = subprocess.run(["gh", "api", "--paginate", f"repos/{REPO}/commits?sha={ref}&path={path}&since=2026-11-01T00:00:00Z&per_page=100",
                            "--jq", ".[]|[.commit.committer.date,.sha]|@json"], capture_output=True, text=True, check=True)
        p.write_text(json.dumps(sorted(json.loads(x) for x in r.stdout.splitlines())))
    return json.loads(p.read_text())


def merge(a, b):
    from copy import deepcopy
    out = deepcopy(a)
    for k, v in (b or {}).items():
        out[k] = merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root"); ap.add_argument("day"); ap.add_argument("--universe", choices=["prior", "morning"], required=True)
    ap.add_argument("--packs", default=str(S / "packs_all")); ap.add_argument("--prior-packs", default=None)
    ap.add_argument("--primary-overlay", action="store_true"); ap.add_argument("--no-priors", action="store_true")
    a = ap.parse_args(); D = a.day; R = Path(a.root) / D; pk = Path(a.packs); ppk = Path(a.prior_packs or a.packs)
    for x in ("bars", "priors", "universe", "setups", "config", "earnings", "polls", "quotes", "borrow", "journal"):
        (R / x).mkdir(parents=True, exist_ok=True)
    M = {"day": D, "universe_rule": a.universe, "packs": str(pk), "prior_packs": str(ppk), "accounts": {}, "missing": []}
    ou = pd.Timestamp(f"{D} 09:30", tz="America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    for k in ("1min", "1day"):
        shutil.copyfile(os.path.realpath(pk / f"{k}-{D}.parquet"), R / "bars" / f"{k}-{D}.parquet")
    cc = [c for c in commits(CODE, "config") if c[0] <= ou][-1][1]
    dflt = yaml.safe_load(gh_raw("config/default.yaml", cc)); M["config_commit"] = cc
    for acc, br in ACC.items():
        o = f"origin/{br}"; m = M["accounts"][acc] = {}
        s = git("show", f"{o}:setups/{D}.json", ok=False)
        if s is None:
            M["missing"].append(f"setups/{acc}"); continue
        (R / "setups" / f"{acc}.json").write_bytes(s)
        e = git("show", f"{o}:earnings/{D}.json", ok=False)
        if e is None:
            M["missing"].append(f"earnings/{acc}")
        else:
            (R / "earnings" / f"{acc}.json").write_bytes(e)
        cfg = dflt
        if acc != "primary" or a.primary_overlay:
            y = gh_raw(f"config/account_{acc}.yaml", cc); cfg = merge(dflt, yaml.safe_load(y) if y else {})
        (R / "config" / f"{acc}.yaml").write_text(yaml.safe_dump({**cfg, "_commit": cc[:10]}, sort_keys=False))
        for kind in ("polls", "quotes"):
            (R / kind / acc).mkdir(exist_ok=True)
            fs = (git("ls-tree", "-r", "--name-only", o, f"{kind}/{D}") or b"").decode().split()
            for f in fs:
                (R / kind / acc / f.split("/")[-1]).write_bytes(git("show", f"{o}:{f}"))
            m[kind] = len(fs)
            if not fs:
                M["missing"].append(f"{kind}/{acc}")
        # universe
        cs = commits(br, "universe.csv"); pick = None; flag = None
        if a.universe == "morning":
            for t, sha in [c for c in cs if c[0] > ou][:1]:        # the first commit after the open carries that morning's build
                b = gh_raw("universe.csv", sha); ba = str(pd.read_csv(io.BytesIO(b), usecols=["built_at"], nrows=1).built_at.iloc[0])
                if pd.Timestamp(ba).tz_convert("America/New_York").strftime("%Y-%m-%d") == D:
                    pick = (t, sha, b, ba)
                    if pd.Timestamp(ba) > pd.Timestamp(ou):
                        flag = "built after 09:30 ET"
        if pick is None:
            if a.universe == "morning":
                flag = "no same-day build: last commit before the open"
            t, sha = [c for c in cs if c[0] <= ou][-1]; b = gh_raw("universe.csv", sha)
            pick = (t, sha, b, str(pd.read_csv(io.BytesIO(b), usecols=["built_at"], nrows=1).built_at.iloc[0]))
        (R / "universe" / f"{acc}.csv.gz").write_bytes(gzip.compress(pick[2], 6, mtime=0))
        m["universe"] = {"commit": pick[1], "commit_utc": pick[0], "built_at": pick[3], "n": pick[2].count(b"\n") - 1, "flag": flag}
    # borrow: last snapshot fetched before D's close
    ix = [json.loads(x) for x in git("show", "origin/mcf-data-borrow:borrow/index.jsonl").decode().splitlines()]
    ix = {x["day"]: x["fetched_at_et"] for x in ix}
    have = sorted(f.split("/")[1][:10] for f in git("ls-tree", "-r", "--name-only", "origin/mcf-data-borrow", "borrow/").decode().split() if f.endswith(".csv.gz"))
    # fastval read the snapshot dated <= D, whatever its time; A2 wants the last one taken before D's close
    c = [d for d in have if (d <= D if a.universe == "prior" else (d <= D and ix.get(d, d) < f"{D} 16:00"))]
    (R / "borrow" / f"{c[-1]}.csv.gz").write_bytes(git("show", f"origin/mcf-data-borrow:borrow/{c[-1]}.csv.gz"))
    M["borrow"] = {"snapshot": c[-1], "fetched_at_et": ix.get(c[-1]), "stale": c[-1] != D}
    tr = pd.read_parquet(S / "tables/trades.parquet"); tr = tr[(tr.date == D) & (tr.run_id == 1)]; tr.to_parquet(R / "journal/trades.parquet", index=False)
    sg = pd.read_parquet(S / "tables/signals.parquet"); sg = sg[sg.day.astype(str).str[:10] == D]; sg.to_parquet(R / "journal/signals.parquet", index=False)
    M["journal"] = {acc: [int((tr.account == acc).sum()), int((sg.account == acc).sum())] for acc in ACC}
    if not a.no_priors:
        t0 = time.time(); st = ENG / "pstore" / f"{Path(a.root).name}_{D}"; shutil.rmtree(st, ignore_errors=True); (st / "packs").mkdir(parents=True)
        for f in sorted(ppk.glob("1min-*.parquet")):
            if f.name[5:15] < D: (st / "packs" / f.name).symlink_to(os.path.realpath(f))
        (st / "packs" / f"1day-{D}.parquet").symlink_to(R / "bars" / f"1day-{D}.parquet")
        os.environ.update(MCF_REPLAY_STORE=str(st), MCF_REPLAY_PACKS="0"); sys.path.insert(0, str(ENG / "wt")); os.chdir(ENG / "wt")
        from mcf.replay import store
        u = {"SPY", "QQQ"}
        for acc in M["accounts"]:
            if (R / "universe" / f"{acc}.csv.gz").exists(): u |= set(pd.read_csv(R / "universe" / f"{acc}.csv.gz").symbol.astype(str))
            if (R / "setups" / f"{acc}.json").exists():
                from mcf.backtest.engine import pinned_symbols
                u |= pinned_symbols(json.loads((R / "setups" / f"{acc}.json").read_text()))
        p = store.build_priors_for(D, sorted(u), exact_symbols=[], tag="live")
        shutil.copyfile(st / "priors" / f"{D}.live.pkl.gz", R / "priors" / f"{D}.pkl.gz"); shutil.rmtree(st)
        M["priors"] = {"asked": len(u), "built": len(p), "seconds": round(time.time() - t0)}
    M["files"] = {str(f.relative_to(R)): [f.stat().st_size, hashlib.sha256(f.read_bytes()).hexdigest()] for f in sorted(R.rglob("*")) if f.is_file() and f.name != "manifest.json"}
    (R / "manifest.json").write_text(json.dumps(M, indent=1, default=str))
    print(D, "missing", M["missing"], "borrow", M["borrow"], "priors", M.get("priors"), "MB", round(sum(v[0] for v in M["files"].values()) / 1e6, 1))
    print({k: (v.get("universe") or {}).get("built_at", "")[:16] + " n=" + str((v.get("universe") or {}).get("n")) + (" FLAG " + v["universe"]["flag"] if v.get("universe", {}).get("flag") else "") for k, v in M["accounts"].items()})


if __name__ == "__main__":
    main()
