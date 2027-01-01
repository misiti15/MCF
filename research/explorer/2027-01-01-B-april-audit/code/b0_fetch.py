"""B25 step 0: stage the public release bar packs and rebuild the 1-minute cache OUTSIDE the repo.
Educational only - not financial advice.

Uses research/gen_pool_1222/code/fetch_packs.py unchanged (assets / one / consolidate); only its output directory is
pointed at <trunk>/data/cache_hist/1Min (trunk = an untracked export of the code base commit decafa46d under the scratch
directory) and the pack list is cut at 2026-12-21, the last session of the pool panel (the packs now run to 12-31).
No Alpaca, no MarcoFlow. The locked block 2024-11-01..2025-02-28 is not in the packs and is refused by fetch_packs.
Also fetches research/bdi/earnings/data/earnings_yf.parquet (research-data branch, read-only GitHub API) for the
generator's earnings blackout, as the pool run did.

    PYTHONPATH=<scratch>/pylib python b0_fetch.py --trunk <scratch>/trunk --stage <scratch>/stage [--workers 6]
"""
import argparse, base64, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
LAST = "2026-12-21"
sys.path.insert(0, str(REPO / "research" / "gen_pool_1222" / "code"))
import fetch_packs as FP  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--trunk", required=True)
    ap.add_argument("--stage", required=True)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--consolidate-only", action="store_true")
    a = ap.parse_args()
    trunk, stage = Path(a.trunk).resolve(), Path(a.stage).resolve()
    assert REPO not in trunk.parents and REPO not in stage.parents, "keep data out of the repo"
    FP.OUT = trunk / "data" / "cache_hist" / "1Min"
    stage.mkdir(parents=True, exist_ok=True)
    syms = {s.strip() for s in open(REPO / "research" / "lab_symbols.txt") if s.strip()}
    earn = trunk / "research" / "bdi" / "earnings" / "data" / "earnings_yf.parquet"
    if not earn.exists():
        r = subprocess.run(["gh", "api", "repos/misiti15/mcf/contents/earnings_yf.parquet?ref=research-data"],
                           capture_output=True, text=True, check=True)
        earn.parent.mkdir(parents=True, exist_ok=True)
        earn.write_bytes(base64.b64decode(json.loads(r.stdout)["content"]))
        print("earnings_yf.parquet", earn.stat().st_size, "bytes", flush=True)
    if not a.consolidate_only:
        A = {d: v for d, v in FP.assets().items() if d <= LAST}
        assert not any(FP.LOCKED[0] <= d <= FP.LOCKED[1] for d in A)
        print("packs", len(A), "dates", min(A), "..", max(A), flush=True)
        bad = []
        with ThreadPoolExecutor(a.workers) as ex:
            for k, (d, r) in enumerate(ex.map(FP.one, [(d, t, n, stage, syms) for d, (t, n) in A.items()])):
                if r == "FAILED":
                    bad.append(d)
                if k % 20 == 0 or r == "FAILED":
                    print(d, r, flush=True)
        assert not bad, f"failed packs: {bad}"
    FP.consolidate(stage, syms)
    print("done")
