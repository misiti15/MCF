"""Scratch inputs for A11: (1) the universe.csv live built on each morning (primary branch; other accounts compared), (2) full raw
1-minute bars for the two sessions whose published pack is partial (12-02, 12-15). GET only. Educational only - not financial advice.
usage: get_inputs.py SCRATCH"""
import json, subprocess, sys, io, os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
S = Path(sys.argv[1]); sys.path.insert(0, "/home/user/MCF"); os.environ["MCF_REPLAY_PACKS"] = "0"
R = "misiti15/MCF"; DAYS = [f"2026-12-{x:02d}" for x in (2,3,4,7,8,9,10,11,14,15,16,17,18,21,22,23,24)]
ACC = {"primary": "mcf-data", **{a: f"mcf-data-{a}" for a in ("testing", "testing2", "gen", "livelab", "explore1", "testingd", "testinge", "testingf")}}
def gh(*a):
    for _ in range(4):
        r = subprocess.run(["gh", "api", *a], capture_output=True)
        if r.returncode == 0: return r.stdout
    raise RuntimeError(r.stderr[:300])
def commits(br):
    out = []
    for pg in range(1, 6):
        x = json.loads(gh(f"repos/{R}/commits?sha={br}&path=universe.csv&since=2026-11-30T00:00:00Z&per_page=100&page={pg}")); out += [(c["commit"]["committer"]["date"], c["sha"]) for c in x]
        if len(x) < 100: break
    return sorted(out)
def one(a):
    acc, d, cs = a; ou = pd.Timestamp(f"{d} 09:30", tz="America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ"); eod = f"{d}T23:59:00Z"
    best = None
    for t, sha in [c for c in cs if c[0] > ou][:1] + [c for c in cs if c[0] <= ou][-1:]:
        b = gh(f"repos/{R}/contents/universe.csv?ref={sha}", "-H", "Accept: application/vnd.github.raw"); x = pd.read_csv(io.BytesIO(b), keep_default_na=False)
        ba = pd.Timestamp(x.built_at.iloc[0]).tz_convert("America/New_York")
        if best is None or ba.strftime("%Y-%m-%d") == d and best[1].strftime("%Y-%m-%d") != d: best = (x, ba)
        if best[1].strftime("%Y-%m-%d") == d: break
    best[0].to_csv(S / "uni" / f"{acc}_{d}.csv.gz", index=False); return acc, d, str(best[1])[:16], set(best[0].symbol)
if __name__ == "__main__":
    with ThreadPoolExecutor(8) as ex:
        cs = dict(zip(ACC, ex.map(commits, ACC.values()))); r = list(ex.map(one, [(a, d, cs[a]) for a in ACC for d in DAYS]))
    ref = {d: s for a, d, _, s in r if a == "primary"}; J = {f"{a}|{d}": dict(built=b, n=len(s), not_in_primary=len(s - ref[d]), primary_only=len(ref[d] - s)) for a, d, b, s in r}
    json.dump(J, open(S / "uni/index.json", "w"), indent=0)
    print("built not on D:", [k for k, v in J.items() if v["built"][:10] != k.split("|")[1]]); print("max diff vs primary", max(max(v["not_in_primary"], v["primary_only"]) for v in J.values()))
    from mcf.replay import store
    for d in ("2026-12-02", "2026-12-15"):
        o = store.read_pack(S / f"packs_all/1min-{d}.parquet"); syms = sorted(set().union(*[s for a, dd, _, s in r if dd == d]) | set(o.symbol) | {"SPY", "QQQ", "IWM", "DIA"})
        def go(c):
            s = store._session(); q = {"symbols": ",".join(c), "timeframe": "1Min", "start": f"{d}T14:30:00Z", "end": f"{d}T20:59:59Z", "feed": "sip", "adjustment": "raw", "limit": 10000}; rows = []
            while True:
                j = store._get(s, "https://data.alpaca.markets/v2/stocks/bars", q)
                for y, bb in (j.get("bars") or {}).items(): rows += [(y, b["t"], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in bb]
                if not j.get("next_page_token"): return rows
                q["page_token"] = j["next_page_token"]
        with ThreadPoolExecutor(4) as ex: x = pd.DataFrame([r_ for c in ex.map(go, [syms[i:i + 100] for i in range(0, len(syms), 100)]) for r_ in c], columns=store.PACK_COLS)
        x["ts"] = pd.to_datetime(x.ts, utc=True); m = o.merge(x, on=["symbol", "ts"], suffixes=("", "_n"))
        store.write_pack(x, S / f"packs_all/full-{d}.parquet", {"note": "raw refetch"}); print(d, len(syms), x.symbol.nunique(), len(x), "orig rows", len(o), "matched", len(m), "close differs", float(((m.close / m.close_n - 1).abs() > 1e-9).mean()))
