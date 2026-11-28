"""BD&I 1128 give-back remedy 2: SCB stop-cluster breakeven (PLAN.md addendum). When a setup takes >= 3 stops within
10 min (causal), its open lots marked >= +X R get a breakeven stop. Marks = runner per-poll mtm (after costs from 11-12).
A lot is booked at -0.13R if a later poll marks it <= 0 before its booked exit, else its booked R stands. Control: the same
rule for the same setup at a random time (09:50-15:30) on the same account-day, 200 draws.
Usage: python scb.py <scratch with <acct>/journal.db>     Educational only - not financial advice."""
import gzip, json, sqlite3, subprocess, sys
from pathlib import Path
import numpy as np, pandas as pd
S = Path(sys.argv[1]); OUT = Path(__file__).resolve().parent; ROOT = OUT.parents[3]
sys.path.insert(0, str(ROOT))
from mcf.config import load_config  # noqa: E402
from mcf.costs import cost_r_lr8  # noqa: E402
AC = {"primary": ("Primary", "mcf-data"), "testing": ("On Deck", "mcf-data-testing"), "testing2": ("Testing A", "mcf-data-testing2"),
      "explore1": ("Testing B", "mcf-data-explore1"), "livelab": ("Testing C", "mcf-data-livelab"), "testingd": ("Testing D", "mcf-data-testingd"),
      "testinge": ("Testing E", "mcf-data-testinge"), "testingf": ("Testing F", "mcf-data-testingf"), "gen": ("Gen", "mcf-data-gen")}
CFG = load_config(); TZ = "America/New_York"; BE = -0.13
git = lambda *a: subprocess.run(["git", "-C", "/home/user/MCF", *a], capture_output=True).stdout
T = []
for a, (nm, br) in AC.items():
    t = pd.read_sql("select * from trades where run_id=1 and exit_time is not null and date>='2026-11-12' and date<='2026-11-27'",
                    sqlite3.connect(S / a / "journal.db"))
    t["date"] = t.date.astype(str).str[:10]; t["R"] = cost_r_lr8(t, CFG).astype(float); t["acct"] = nm; t["br"] = br
    T.append(t.dropna(subset=["R"]))
T = pd.concat(T, ignore_index=True)
T["et"] = pd.to_datetime(T.entry_time, utc=True, format="mixed").dt.tz_convert(TZ)
T["xt"] = pd.to_datetime(T.exit_time, utc=True, format="mixed").dt.tz_convert(TZ)
T["stop"] = T.exit_reason.astype(str).str.startswith("stop")
trig = []
for (a, d, s), g in T.groupby(["acct", "date", "strategy"]):
    st = np.sort(g.loc[g.stop, "xt"].values)
    for i in range(2, len(st)):
        if st[i] - st[i - 2] <= np.timedelta64(10, "m"):
            trig.append((a, d, s, pd.Timestamp(st[i]).tz_localize("UTC").tz_convert(TZ) if pd.Timestamp(st[i]).tzinfo is None else pd.Timestamp(st[i])))
TR = pd.DataFrame(trig, columns=["acct", "date", "strategy", "t"]).groupby(["acct", "date", "strategy"]).t.min().reset_index()
print(f"lots {len(T)}, sessions {T.date.nunique()}, setup-day triggers {len(TR)}")
import pickle
MK = S / "scb_marks.pkl"
marks = pickle.load(open(MK, "rb")) if MK.exists() else {}  # lot index -> (times array, ur array)
for (a, d), _ in ([] if MK.exists() else TR.groupby(["acct", "date"])):
    br = T.loc[T.acct == a, "br"].iloc[0]; J = T[(T.acct == a) & (T.date == d)]
    tmp = {}; JG = {k: g for k, g in J.groupby(["symbol", "strategy"])}
    for n in sorted(git("ls-tree", "--name-only", f"origin/{br}", f"polls/{d}/").decode().split()):
        try: txt = gzip.decompress(git("show", f"origin/{br}:{n}")).decode()
        except Exception: continue
        for line in txt.splitlines():
            try: j = json.loads(line)
            except Exception: continue
            m = j.get("mtm")
            if not m or "pos" not in m: continue
            tt = pd.Timestamp(f"{d} {j['t']}", tz=TZ)
            for p in m["pos"]:
                sym, st, side, ent, last, ur = p[:6]
                c = JG.get((sym, st))
                if c is None: continue
                c = c[(c.et <= tt + pd.Timedelta(seconds=90)) & (c.xt > tt)]
                if not len(c): continue
                k = c.index[(c.entry - ent).abs().argmin()]
                tmp.setdefault(k, []).append((tt, ur))
    for k, v in tmp.items():
        v.sort(); marks[k] = (np.array([x[0] for x in v]), np.array([x[1] for x in v], float))
pickle.dump(marks, open(MK, "wb"))
print(f"lots with poll marks: {len(marks)}", flush=True)
GRP = {k: g for k, g in T.groupby(["acct", "date", "strategy"])}


def apply(a, d, s, t0, X):
    """return list of (lot index, new R) for the setup's lots open at t0 with mark >= X."""
    g = GRP[(a, d, s)]; g = g[(g.et <= t0) & (g.xt > t0)]
    res = []
    for k in g.index:
        if k not in marks: continue
        tm, ur = marks[k]; pre = tm <= t0
        if not pre.any() or ur[pre][-1] < X: continue
        post = (tm > t0) & (ur <= 0)
        res.append((k, BE if post.any() else T.R[k]))
    return res


rng = np.random.default_rng(28); rows = []; per = []
for X in (0.25, 0.50):
    ch = {}
    for r in TR.itertuples():
        for k, nr in apply(r.acct, r.date, r.strategy, r.t, X): ch[k] = nr
    idx = np.array(list(ch)); new = np.array([ch[k] for k in idx]) if len(idx) else np.array([])
    old = T.R.values[[T.index.get_loc(k) for k in idx]] if len(idx) else np.array([])
    d = new - old; dates = T.date.values[[T.index.get_loc(k) for k in idx]] if len(idx) else np.array([])
    dd = pd.Series(d).groupby(dates).sum() if len(d) else pd.Series(dtype=float)
    cut = (old > 0) & (new == BE)
    sims = []
    for _ in range(200):
        tot = 0.0
        for r in TR.itertuples():
            day0 = pd.Timestamp(f"{r.date} 09:50", tz=TZ); tt = day0 + pd.Timedelta(minutes=int(rng.integers(0, 340)))
            for k, nr in apply(r.acct, r.date, r.strategy, tt, X): tot += nr - T.R[k]
        sims.append(tot)
    sims = np.array(sims); dR = d.sum()
    lab = f"SCB-{int(X * 100)}"
    sub = T.loc[idx] if len(idx) else T.iloc[:0]
    ps = pd.DataFrame(dict(acct=sub.acct.values, strategy=sub.strategy.values, d=d)).groupby(["acct", "strategy"]).d.agg(["size", "sum"]).reset_index() if len(d) else pd.DataFrame()
    if len(ps): ps["cfg"] = lab; per.append(ps)
    rows.append(dict(cfg=lab, lots_touched=len(idx), booked_be=int((new == BE).sum()), dR=round(dR, 1),
                     dR_wo_best=round(dd.sum() - dd.max(), 1) if len(dd) else 0, best_day=f"{dd.idxmax()[5:]} {dd.max() / dR:.0%}" if dR > 0 else "",
                     dR_wo_1125=round(dR - dd.get("2026-11-25", 0), 1), winners_cut=f"{int(cut.sum())} ({cut.sum() / max(len(idx), 1):.0%}, {d[cut].sum():+.1f}R)",
                     rand_pct=round((sims < dR).mean() * 100), rand_mean=round(sims.mean(), 1),
                     better=f"{int((ps['sum'] > 0).sum())} ({ps['sum'][ps['sum'] > 0].sum():+.1f})" if len(ps) else "0",
                     worse=f"{int((ps['sum'] < 0).sum())} ({ps['sum'][ps['sum'] < 0].sum():+.1f})" if len(ps) else "0",
                     worst_setup=round(ps['sum'].min(), 1) if len(ps) else 0,
                     primary=f"{int((sub.acct == 'Primary').sum())} lots {d[(sub.acct == 'Primary').values].sum():+.1f}R" if len(sub) else ""))
R = pd.DataFrame(rows); P = pd.concat(per) if per else pd.DataFrame()
pd.set_option("display.width", 300)
txt = R.to_string(index=False)
if len(P): txt += "\n\nper setup (worst / best):\n" + P.sort_values("sum").head(6).round(2).to_string(index=False) + "\n...\n" + P.sort_values("sum").tail(6).round(2).to_string(index=False)
R.to_csv(OUT / "scb_results.csv", index=False)
if len(P): P.round(3).to_csv(OUT / "scb_setups.csv", index=False)
(OUT / "scb_out.txt").write_text(txt + "\n\nEducational only - not financial advice.\n"); print(txt)
