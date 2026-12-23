"""Stage 1 on the earlier window 11-10..11-16 (private store estore: priors from fetched daily bars + local packs).
Frozen method, no refit. Educational only - not financial advice."""
import json, os, sys
from multiprocessing import get_context
from pathlib import Path
HERE = Path(__file__).resolve().parent
os.environ["MCF_REPLAY_STORE"] = str(HERE / "estore"); os.environ["MCF_REPLAY_PACKS"] = "0"


def one(t):
    import fs_lib as F
    n, acc, day = t
    o = HERE / ("runs_early_book" if os.environ.get("FS_BOOK") else "runs_early") / acc / day / f"{n}.stats.json"
    if o.exists():
        return json.loads(o.read_text())
    try:
        st = F.run_one(n, acc, day, HERE / ("runs_early_book" if os.environ.get("FS_BOOK") else "runs_early"), book=bool(os.environ.get("FS_BOOK")), keep_from=(HERE / "runs_early" / acc / day / f"{n}.signals.csv.gz") if os.environ.get("FS_BOOK") else None); st.pop("res", None); return st
    except Exception as e:
        import traceback
        return {"setup": n, "account": acc, "day": day, "error": f"{type(e).__name__}: {e}", "trace": traceback.format_exc()[-600:]}


if __name__ == "__main__":
    T = [tuple(x) for x in json.load(open(HERE / "early_tasks.json"))]
    T.sort(key=lambda x: (x[0].startswith("CWT09"), x[2], x[1], x[0]))
    with get_context("fork").Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as pool:
        for r in pool.imap(one, T, chunksize=2):
            if "error" in r:
                print("ERR", r["setup"], r["account"], r["day"], r["error"], r.get("trace", "")[-300:], flush=True)
    print("done", flush=True)
