"""MECHPLATEAU step 2 driver. Educational only - not financial advice. Research only: simulated broker, no orders."""
import json, os, sys, time, traceback
from multiprocessing import get_context
from pathlib import Path
import pandas as pd
HERE = Path(__file__).resolve().parent


def wait_days(days):
    for _ in range(2000):
        log = (HERE / "cache_build.log").read_text() if (HERE / "cache_build.log").exists() else ""
        done = {l.split()[0] for l in log.splitlines() if l.strip().endswith(" s")}
        if all(d in done for d in days):
            return
        time.sleep(15)


def grid_one(r):
    import nb_lib as N
    o = HERE / "grids" / f"{r['setup'][:90]}.json"
    o.parent.mkdir(exist_ok=True)
    lk = o.with_suffix(".lock")
    for _ in range(3000):
        if o.exists():
            return json.loads(o.read_text())
        try:
            fd = os.open(lk, os.O_CREAT | os.O_EXCL); os.close(fd); break
        except FileExistsError:
            time.sleep(5)
    wait_days(r["days"][:3])
    try:
        cfg = N.F.lone_cfg(r["account"], pd.Timestamp(r["cfg_day"]).date(), r["setup"])
        blk = cfg["strategies"][r["setup"]]
        t = time.time()
        g, info = N.build_grid(r["setup"], r["module"], blk, r["days"][:2])   # Addendum D
        res = dict(setup=r["setup"], grid=g, info=info, t_grid=round(time.time() - t, 1))
    except Exception as e:
        res = dict(setup=r["setup"], error=f"{type(e).__name__}: {e}", trace=traceback.format_exc()[-800:])
    o.parent.mkdir(exist_ok=True)
    o.write_text(json.dumps(res, default=str))
    return res


def run_group(t):
    import nb_lib as N
    s, acc, day, cfg_day, module = t
    wait_days([day])
    r = [x for x in json.loads((HERE / "popP.json").read_text()) if x["setup"] == s][0]
    grid_one(r)
    G = json.loads((HERE / "grids" / f"{s[:90]}.json").read_text())
    out = []
    grid = G.get("grid", [])
    todo = [nb for nb in grid if not (N.OUT / s[:90] / day / f"{nb['id']}.stats.json").exists()]
    if not todo:
        return 0
    rels = {nb["id"]: N.write_module(s, module, nb) for nb in grid}
    tk0 = time.time(); ck0 = time.process_time()
    try:
        ks = N.keepsets(s, acc, day, cfg_day, grid, rels["C"])
    except Exception:
        ks = None
    tk = dict(setup=s, day=day, wall=round(time.time() - tk0, 2), cpu=round(time.process_time() - ck0, 2),
              fast=ks is not None, kept={k: len(v) for k, v in (ks or {}).items()})
    (HERE / "keeps").mkdir(exist_ok=True)
    (HERE / "keeps" / f"{s[:90]}__{day}.json").write_text(json.dumps(tk))
    for nb in todo:
        o = N.OUT / s[:90] / day / f"{nb['id']}.stats.json"
        try:
            if ks is not None:
                st = N.run_nb_fast(s, acc, day, cfg_day, nb, rels[nb["id"]], N.OUT, ks[nb["id"]])
            else:
                st = N.run_nb(s, acc, day, cfg_day, nb, rels[nb["id"]], N.OUT)
        except Exception as e:
            st = dict(setup=s, nb=nb["id"], day=day, error=f"{type(e).__name__}: {e}", trace=traceback.format_exc()[-800:])
            o.parent.mkdir(parents=True, exist_ok=True)
            o.write_text(json.dumps(st, default=str))
        out.append(st)
    N._MEMO.clear()
    return len(out)


if __name__ == "__main__":
    P = pd.read_json(HERE / "popP.json")
    use = json.loads((HERE / "popP_run.json").read_text())
    P = P[P.setup.isin(use)].copy()
    P["last"] = P.days.map(max)
    P = P.sort_values("last")
    nproc = int(os.environ.get("NPROC", 3))
    ctx = get_context("fork")
    T = [(r.setup, r.account, d, r.cfg_day, r.module, r.last) for r in P.itertuples() for d in r.days[:3]]   # Addendum E
    T.sort(key=lambda x: (x[5], x[2], x[0]))     # setups whose sessions are cached first
    T = [x[:5] for x in T]
    t0 = time.time()
    with ctx.Pool(nproc, maxtasksperchild=3) as pool:
        for i, n in enumerate(pool.imap(run_group, T)):
            print(i + 1, "/", len(T), n, round(time.time() - t0), flush=True)
