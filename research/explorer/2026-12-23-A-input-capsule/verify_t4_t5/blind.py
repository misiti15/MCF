"""Blindness test: rerun the track's engine on a capsule copy from which every own-family quote row and own-family journal row was deleted.
If K-arms never use own-family data, outputs must equal the saved run. usage: blind.py <scratch> ARM DAY N START  (KA_NET=0)  Educational only."""
import gzip, json, os, re, shutil, sqlite3, sys
from pathlib import Path
S = Path(sys.argv[1]); ARM, day, N, st = sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
fam = lambda s: re.sub(r"(-(FD|WB\d+|RQ[A-Za-z0-9]*(-\d+)?))+$", "", str(s)); T4 = S / "rb/research/explorer/2026-12-23-A-input-capsule/t4_replay"
base = S / f"verify_t4_t5/blind_{ARM}_{day}_{st}/cap"; src = S / "eng/roots/cap" / day; r = base / day; shutil.rmtree(base.parent, ignore_errors=True); r.mkdir(parents=True)
for x in src.iterdir():
    if x.name not in ("quotes", "journal"): (r / x.name).symlink_to(x)
os.environ.update(KA_ROOT=str(base), KA_NET="0", KA_QUOTES="leak" if ARM == "LEAK" else "lfo_sip")
if ARM == "K2": os.environ.update(KA_LAG=f"{T4}/scripts/clock_lag.py:k2", KA_OWN=str(S / "eng/runs/test_K0"))
sys.path.insert(0, str(T4 / "scripts")); import engine as E
E.load_sip(); tasks = [t for t in json.load(open(T4 / "data/tasks_test.json")) if t[2] == day]; run = S / f"eng/runs/test_{ARM}"
z = []
for n, a, d in tasks:
    f = run / a / d / f"{n}.stats.json"
    if f.exists(): z.append((-sum(fam(json.loads(l).get("strat", "")) == fam(n) for l in open(src / f"quotes/{a}.jsonl") if l.strip()), n, a))
z = [x for x in z if x[1].startswith(sys.argv[6])] if len(sys.argv) > 6 else z
z.sort(); same = diff = dels = 0; bad = []
for _, n, a in z[st::max(1, 1)][:N]:
    for k in ("quotes", "journal"): shutil.rmtree(r / k, ignore_errors=True); (r / k).mkdir()
    for f in (src / "quotes").iterdir():
        L = [l for l in open(f) if l.strip()]; K = [l for l in L if fam(json.loads(l).get("strat", "")) != fam(n)]; dels += len(L) - len(K); (r / "quotes" / f.name).write_text("".join(K))
    for f in (src / "journal").glob("*.db"):
        shutil.copy(f, r / "journal" / f.name); c = sqlite3.connect(r / "journal" / f.name)
        for t in ("trades", "signals"):
            s = [x for (x,) in c.execute(f"select distinct strategy from {t}") if fam(x) == fam(n)]; c.executemany(f"delete from {t} where strategy=?", [(x,) for x in s])
        c.commit(); c.close()
    E.CUR["day"] = None; E._RAW.clear()
    if ARM == "K2": sys.modules[E.LAG.__module__]._K.clear() if E.LAG.__module__ in sys.modules else E.LAG.__globals__["_K"].clear()
    o = S / f"verify_t4_t5/blindout_{ARM}"; E.run_one(n, a, day, o); ok = True
    for k in ("signals.csv.gz", "trades.csv.gz", "whatif.csv.gz", "quotes.json"):
        p, q = [(x / a / day / f"{n}.{k}").read_bytes() for x in (run, o)]
        if k.endswith("gz"): p, q = gzip.decompress(p), gzip.decompress(q)
        ok &= p == q
    same += ok; diff += not ok
    if not ok: bad.append((n, a))
print(json.dumps(dict(arm=ARM, day=day, setups=same + diff, identical=same, different=diff, own_rows_deleted=dels, bad=bad))); shutil.rmtree(base.parent)
