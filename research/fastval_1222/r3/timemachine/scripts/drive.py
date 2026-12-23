"""Run FASTSIG on capsule inputs for a task list. usage: drive.py TASKS.json OUTDIR [workers]. Educational only."""
import json, os, sys, time
from multiprocessing import get_context
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[2])


def one(t):
    sys.path.insert(0, str(HERE / "scripts"))
    import tm_lib as T
    n, acc, day = t
    o = OUT / acc / day / f"{n}.stats.json"
    if o.exists():
        return json.loads(o.read_text())
    try:
        st = T.run_one(n, acc, day, OUT, book=True)
        st.pop("res", None)
        return st
    except Exception as e:
        import traceback
        return {"setup": n, "account": acc, "day": day, "error": f"{type(e).__name__}: {e}", "trace": traceback.format_exc()[-800:]}


if __name__ == "__main__":
    T = [tuple(x) for x in json.load(open(HERE / sys.argv[1]))]
    T.sort(key=lambda x: (x[0].startswith("CWT09"), x[2], x[1], x[0]))
    print(len(T), "tasks", flush=True)
    res = []; t0 = time.time()
    with get_context("fork").Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 3, maxtasksperchild=100) as pool:
        for i, r in enumerate(pool.imap(one, T, chunksize=2)):
            res.append(r)
            if "error" in r:
                print("ERR", r["setup"], r["account"], r["day"], r["error"], r.get("trace", "")[-400:], flush=True)
            if i % 25 == 0:
                print(i, r.get("day"), r.get("wall"), round(time.time() - t0), flush=True)
    import pandas as pd
    pd.DataFrame([{k: v for k, v in r.items() if k not in ("res", "prefilter", "trace")} for r in res]).to_csv(OUT / "tasks.csv", index=False)
    print("done", round(time.time() - t0), flush=True)
