"""Run tasks of one input root. usage: [KA_* env] drive.py TASKS.json OUT_DIR [workers=3] [--keep-only] [--days d1,d2]
TASKS.json = [[setup, account, day], ...]. Finished tasks are skipped; errors are written to OUT_DIR/errors.jsonl and printed.
Educational only - not financial advice."""
import json, os, sys, time, traceback
from multiprocessing import get_context
from pathlib import Path
KO = "--keep-only" in sys.argv
DAYS = sys.argv[sys.argv.index("--days") + 1].split(",") if "--days" in sys.argv else None
OUT = Path(sys.argv[2]).resolve(); TASKS = Path(sys.argv[1]).resolve(); N = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 3
import warnings; warnings.filterwarnings("ignore", message="Discarding nonzero")
import engine as E  # noqa: E402


def one(t):
    n, a, d = t
    f = OUT / a / d / f"{n}.stats.json"
    if f.exists() and not KO:
        return json.loads(f.read_text())
    try:
        return E.run_one(n, a, d, OUT, keep_only=KO)
    except Exception as e:
        return {"setup": n, "account": a, "day": d, "error": f"{type(e).__name__}: {e}", "trace": traceback.format_exc()[-900:]}


if __name__ == "__main__":
    T = [tuple(x) for x in json.loads(TASKS.read_text())]
    if DAYS:
        T = [t for t in T if t[2] in DAYS]
    T.sort(key=lambda x: (x[2], x[1], x[0]))
    OUT.mkdir(parents=True, exist_ok=True); t0 = time.time(); n0 = E.load_sip() if not KO else 0
    (OUT / "run.json").write_text(json.dumps({"root": str(E.ROOT), "tasks": str(TASKS), **{k: v for k, v in os.environ.items() if k.startswith("KA_")}}))
    print(len(T), "tasks; SIP cache", n0, flush=True); err = []; w = []; c = []
    for d in sorted({t[2] for t in T}):                       # one pool per session: priors / frames loaded once, shared by fork
        E.set_day(d); E.full_priors(d); E.F.frame_cache(d)
        with get_context("fork").Pool(N, maxtasksperchild=60) as pool:
            for r in pool.imap_unordered(one, [t for t in T if t[2] == d], chunksize=1):
                if not r.get("enabled", True):
                    r["error"] = "not enabled in the frozen setups of that day"
                if "error" in r:
                    err.append(r); print("ERR", r["setup"], r["account"], r["day"], r["error"], flush=True)
                else:
                    w.append(r["wall"]); c.append(r.get("cpu", 0))
        print("done", d, round(time.time() - t0), "s", flush=True)
    (OUT / "errors.jsonl").write_text("".join(json.dumps(x) + "\n" for x in err))
    if w:
        print("ok", len(w), "err", len(err), "wall/task mean", round(sum(w) / len(w), 2), "cpu", round(sum(c) / len(c), 2), "elapsed", round(time.time() - t0), flush=True)
