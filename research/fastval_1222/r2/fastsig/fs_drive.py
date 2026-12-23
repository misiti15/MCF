"""Run FASTSIG stage 1 for (setup, account, session) tasks, 4 processes. Writes runs/<account>/<day>/<setup>.*.
Educational only - not financial advice."""
import json
import os
import sys
from multiprocessing import get_context
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
SP = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad")
RUN = SP / "rruns" / "aslive"
B = SP / "fastval" / "baseline"


def tasks(names):
    out = []
    for d in sorted(RUN.glob("*/20*")):
        acc, day = d.parent.name, d.name
        st = json.loads((d / "stats.json").read_text())
        for n in st.get("setups") or []:
            if n in names:
                out.append((n, acc, day))
    return out


def one(t):
    import fs_lib as F
    n, acc, day = t
    o = HERE / (os.environ.get("FS_OUT") or ("runs_book" if os.environ.get("FS_BOOK") else "runs")) / acc / day / f"{n}.stats.json"
    if o.exists():
        return json.loads(o.read_text())
    import time
    for _ in range(240):
        if (HERE / "cache" / f"{day}.parquet").exists():
            break
        time.sleep(10)
    try:
        st = F.run_one(n, acc, day, HERE / (os.environ.get("FS_OUT") or ("runs_book" if os.environ.get("FS_BOOK") else "runs")), book=bool(os.environ.get("FS_BOOK")), keep_from=(HERE / "runs" / acc / day / f"{n}.signals.csv.gz") if os.environ.get("FS_BOOK") else None)
        st.pop("res", None)
        return st
    except Exception as e:
        import traceback
        return {"setup": n, "account": acc, "day": day, "error": f"{type(e).__name__}: {e}",
                "trace": traceback.format_exc()[-800:]}


if __name__ == "__main__":
    which = sys.argv[1]
    sp = json.loads((B / "split.json").read_text())
    names = set(sp["calibration"] + sp["holdout"]) if which == "all" else set(sp[which])
    T = tasks(names)
    # group by day so each worker reuses its in-memory frame store
    T.sort(key=lambda x: (x[0].startswith("CWT09"), x[2], x[1], x[0]))
    print(len(T), "tasks", flush=True)
    res = []
    with get_context("fork").Pool(3, maxtasksperchild=200) as pool:
        for i, r in enumerate(pool.imap(one, T, chunksize=4)):
            res.append(r)
            if "error" in r:
                print("ERR", r["setup"], r["account"], r["day"], r["error"], flush=True)
            if i % 25 == 0:
                print(i, r.get("day"), r.get("wall"), flush=True)
    pd.DataFrame([{k: v for k, v in r.items() if k not in ("res", "live_cal", "prefilter", "trace")} for r in res]) \
        .to_csv(HERE / f"tasks_{which}.csv", index=False)
    print("done", flush=True)
