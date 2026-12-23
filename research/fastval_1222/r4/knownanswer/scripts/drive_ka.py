"""Run the quote-blind frozen stack for one day's tasks. usage: drive_ka.py DAY OUTDIR MODE [workers] [only_baseline]
Educational only - not financial advice."""
import json, os, sys, time
from multiprocessing import get_context
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
DAY, OUT, MODE = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
os.environ["KA_QUOTES"] = MODE


def one(t):
    sys.path.insert(0, str(HERE / "scripts"))
    import ka_lib as K
    n, acc, day = t
    o = OUT / acc / day / f"{n}.stats.json"
    if o.exists():
        return json.loads(o.read_text())
    try:
        kf = HERE / "keep" / acc / day / f"{n}.csv"
        st = K.run_one(n, acc, day, OUT, keep_from=kf if kf.exists() else None)
        st.pop("res", None)
        return st
    except Exception as e:
        import traceback
        return {"setup": n, "account": acc, "day": day, "error": f"{type(e).__name__}: {e}", "trace": traceback.format_exc()[-800:]}


if __name__ == "__main__":
    T = [tuple(x) for x in json.load(open(HERE / os.environ.get("KA_TASKS", "data/tasks_all.json"))) if x[2] == DAY or DAY == "ALL"]
    if os.environ.get("KA_ONLY_KEEP"):
        T = [t for t in T if (HERE / "keep" / t[1] / t[2] / f"{t[0]}.csv").exists()]
    if len(sys.argv) > 5 and sys.argv[5] == "base":
        par = json.load(open(HERE / "data/parents.json"))
        T = [t for t in T if par[t[0]] in ("CAL16", "OLD8")]
    order = {d: i for i, d in enumerate(open(HERE / os.environ.get("KA_ORDER", "data/day_order.txt")).read().split())}
    T.sort(key=lambda x: (order.get(x[2], 99), x[0].startswith("CWT09"), x[1], x[0]))
    print(len(T), "tasks", flush=True)
    res = []; t0 = time.time()
    with get_context("fork").Pool(int(sys.argv[4]) if len(sys.argv) > 4 else 3, maxtasksperchild=50) as pool:
        for i, r in enumerate(pool.imap(one, T, chunksize=1)):
            res.append(r)
            if "error" in r:
                print("ERR", r["setup"], r["account"], r["day"], r["error"], r.get("trace", "")[-400:], flush=True)
    import pandas as pd
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([{k: (json.dumps(v) if isinstance(v, dict) else v) for k, v in r.items() if k not in ("res", "trace")} for r in res]).to_csv(OUT / f"tasks_{DAY}_{os.getpid()}.csv", index=False)
    print("done", DAY, round(time.time() - t0), flush=True)
