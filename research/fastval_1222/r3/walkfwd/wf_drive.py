"""WALKFWD step 2 driver: FASTSIG v1.1 (frozen, O2 live book) for every generator-stream setup over the 23 faithful
sessions; pre-live days use the setup's first-live account + block. Educational only - not financial advice.
Research only: simulated broker on stored bars; no orders."""
import json, os, sys, time
from multiprocessing import get_context
from pathlib import Path
import pandas as pd

W = Path(__file__).resolve().parent
OUT = W / "runs"


def build_tasks():
    E = pd.read_parquet(W / "enabled_map.parquet")
    E = E[E.setup.notna() & (E.account != "graveyard")]
    L = pd.read_parquet(W.parent.parent / "baseline/_all_live.parquet", columns=["setup", "date", "account"])
    L["date"] = L.date.astype(str).str[:10]
    first = L.groupby("setup").date.min()
    pop = sorted(first[(first >= "2026-11-17") & (first <= "2026-12-17")].index)
    days = sorted(set(E.day))
    mod = E.dropna(subset=["module"]).groupby("setup").module.first()
    T, meta = [], []
    for s in pop:
        if s not in mod.index:
            meta.append(dict(setup=s, run=False, why="no lab module (not prunable)")); continue
        e = E[E.setup == s].sort_values("day")
        if e.empty:
            meta.append(dict(setup=s, run=False, why="never enabled outside Graveyard in 11-17..12-18")); continue
        ref = e.iloc[0]
        fl = min(ref.day, first[s])
        meta.append(dict(setup=s, run=True, first_live=fl, first_enabled=ref.day, first_lot=first[s], ref_account=ref.account))
        # Addendum A (engineering, before scoring): only what the screens need - the last 15 pre-live days and the
        # first 15 live-enabled days (one account per day: the one with most live lots that day, else the first).
        nl = L[L.setup == s].groupby(["date", "account"]).size()
        pre = [d for d in days if d < fl and not len(e[e.day == d])][-15:]
        liv = [d for d in days if len(e[e.day == d])][:int(os.environ.get("LIVK", 15))]  # Addendum B: LIVK=5 (compute)
        for d in pre:
            T.append((s, ref.account, d, ref.day, "pre-live"))
        if len(pre) >= 5 and os.environ.get("EARLY_ONLY"):   # Addendum C: live-enabled runs only for EARLY setups
            liv = []
        for d in liv:
            acc = sorted(e[e.day == d].account)
            a = max(acc, key=lambda x: (nl.get((d, x), 0), -acc.index(x)))
            T.append((s, a, d, d, "live-enabled"))
    return T, pd.DataFrame(meta)


def one(t):
    import fs_lib as F
    s, a, d, cd, kind = t
    o = OUT / a / d / f"{s}.stats.json"
    if o.exists():
        return json.loads(o.read_text())
    for _ in range(720):
        if (W / "cache" / f"{d}.parquet").exists():
            break
        time.sleep(10)
    try:
        st = F.run_one(s, a, d, OUT, book=True, cfg_day=cd)
        st.pop("res", None)
        st["kind"] = kind; st["cfg_day"] = cd
        o.parent.mkdir(parents=True, exist_ok=True)
        o.write_text(json.dumps({k: v for k, v in st.items() if k not in ("live_cal",)}, default=str))
        return st
    except Exception as e:
        import traceback
        return {"setup": s, "account": a, "day": d, "kind": kind, "error": f"{type(e).__name__}: {e}",
                "trace": traceback.format_exc()[-600:]}


if __name__ == "__main__":
    T, meta = build_tasks()
    meta.to_csv(W / "population.csv", index=False)
    print(len(T), "tasks;", int(meta.run.sum()), "setups run;", int((~meta.run).sum()), "not run", flush=True)
    if "--count" in sys.argv:
        sys.exit()
    # pre-live first, most recent day first (the screen windows are the LAST k pre-live days); then live-enabled.
    # within the first pass, only days whose frame store exists (others wait at the back of the queue)
    have = {p.stem for p in (W / "cache").glob("*.parquet")}
    T.sort(key=lambda x: (x[4] != "pre-live", x[2] not in have, "".join(chr(255 - ord(c)) for c in x[2]) if x[4] == "pre-live" else x[2], x[1], x[0]))
    res = []
    with get_context("fork").Pool(int(os.environ.get("NPROC", 3)), maxtasksperchild=100) as pool:
        for i, r in enumerate(pool.imap_unordered(one, T, chunksize=2)):
            res.append(r)
            if "error" in r:
                print("ERR", r["setup"], r["account"], r["day"], r["error"], flush=True)
            if i % 50 == 0:
                print(i, r.get("day"), r.get("wall"), time.strftime("%H:%M:%S"), flush=True)
    pd.DataFrame([{k: v for k, v in r.items() if k not in ("res", "live_cal", "prefilter", "trace")} for r in res]) \
        .to_csv(W / "tasks.csv", index=False)
    print("done", flush=True)
