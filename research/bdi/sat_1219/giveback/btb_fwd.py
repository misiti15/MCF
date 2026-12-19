"""BD&I sat 1219: BTB-3 FORWARD check (PLAN.md pre-registered b6c59555be), copied unchanged from research/bdi/1212/giveback/btb.py
except window (12-14..12-18, not seen by the 12-12 test), P = 3 only, seed, output names and the pass line (PLAN: no halves bar).
Original: BD&I 1212 give-back remedy BTB = book-turn breakeven (pre-registered da8a4483cf before scoring).
Engine: the SCB engine of research/bdi/1128/giveback/scb.py (live journals + runner per-poll marks), trigger changed:
per account-day-side, side curve(t) = closed R of that side (lots exited <= t) + open marks of that side at poll t;
first poll where running peak >= +P and curve <= 50% of the peak -> open lots of that side marked >= +0.25R get a
breakeven stop (booked -0.13R if a later poll marks them <= 0 before their booked exit, else booked R stands).
Control: the same action at a random poll time 10:00-15:30 on the same account-day-side, 200 draws.
Usage: MCF_CODE=<code worktree> python btb.py <dir with <branch>.db> <partial clone of the data branches>
Educational only - not financial advice."""
import gzip, json, os, pickle, sqlite3, subprocess, sys
from pathlib import Path
import numpy as np, pandas as pd
S = Path(sys.argv[1]); DR = sys.argv[2]; OUT = Path(__file__).resolve().parent
sys.path.insert(0, os.environ["MCF_CODE"])
from mcf.config import load_config  # noqa: E402
from mcf.costs import cost_r_lr8  # noqa: E402
AC = {"mcf-data": "Testing H", "mcf-data-testing": "Testing G", "mcf-data-testing2": "Testing A", "mcf-data-explore1": "Testing B",
      "mcf-data-livelab": "Testing C", "mcf-data-testingd": "Testing D", "mcf-data-testinge": "Testing E", "mcf-data-testingf": "Testing F",
      "mcf-data-gen": "Setup Generator"}
LO, HI, MID = "2026-12-14", "2026-12-18", "2026-12-16"
CFG = load_config(); TZ = "America/New_York"; BE = -0.13; X = 0.25
git = lambda *a: subprocess.run(["git", "-C", DR, *a], capture_output=True).stdout
T = []
for br, nm in AC.items():
    t = pd.read_sql(f"select * from trades where run_id=1 and exit_time is not null and date>='{LO}' and date<='{HI}'", sqlite3.connect(S / f"{br}.db"))
    t["date"] = t.date.astype(str).str[:10]; t["R"] = cost_r_lr8(t, CFG).astype(float); t["acct"] = nm; t["br"] = br
    T.append(t.dropna(subset=["R"]))
T = pd.concat(T, ignore_index=True)
T["et"] = pd.to_datetime(T.entry_time, utc=True, format="mixed").dt.tz_convert(TZ)
T["xt"] = pd.to_datetime(T.exit_time, utc=True, format="mixed").dt.tz_convert(TZ)
T["sd"] = np.where(T.side.astype(float) > 0, 1, -1)
MK = Path(os.environ.get("MK", "/tmp/btb_fwd_marks.pkl"))
if MK.exists():
    marks, polls = pickle.load(open(MK, "rb"))
else:
    marks, polls = {}, {}   # marks: lot -> (times, ur); polls: (acct, date) -> [(t, {side: open sum})]
    for (a, d), J in T.groupby(["acct", "date"]):
        br = J.br.iloc[0]; tmp = {}; JG = {k: g for k, g in J.groupby(["symbol", "strategy"])}; pl = []
        for n in sorted(git("ls-tree", "--name-only", f"origin/{br}", f"polls/{d}/").decode().split()):
            try: txt = gzip.decompress(git("show", f"origin/{br}:{n}")).decode()
            except Exception: continue
            for line in txt.splitlines():
                try: j = json.loads(line)
                except Exception: continue
                m = j.get("mtm")
                if not m or "pos" not in m: continue
                tt = pd.Timestamp(f"{d} {j['t']}", tz=TZ); osum = {1: 0.0, -1: 0.0}
                for p in m["pos"]:
                    sym, st, side, ent, last, ur = p[:6]
                    osum[1 if float(side) > 0 else -1] += float(ur)
                    c = JG.get((sym, st))
                    if c is None: continue
                    c = c[(c.et <= tt + pd.Timedelta(seconds=90)) & (c.xt > tt)]
                    if not len(c): continue
                    k = c.index[(c.entry - ent).abs().argmin()]
                    tmp.setdefault(k, []).append((tt, float(ur)))
                pl.append((tt, osum))
        for k, v in tmp.items():
            v.sort(); marks[k] = (np.array([x[0] for x in v]), np.array([x[1] for x in v], float))
        polls[(a, d)] = sorted(pl, key=lambda x: x[0])
    pickle.dump((marks, polls), open(MK, "wb"))
print(f"lots {len(T)}, sessions {T.date.nunique()}, lots with marks {len(marks)}", flush=True)
GRP = {k: g for k, g in T.groupby(["acct", "date", "sd"])}


def curve(a, d, sd):
    g = GRP.get((a, d, sd))
    if g is None: return []
    xs = np.sort(g.xt.values); rs = g.sort_values("xt").R.values; cr = np.cumsum(rs)
    out = []
    for tt, os_ in polls.get((a, d), []):
        i = np.searchsorted(xs, np.datetime64(tt.tz_convert("UTC").tz_localize(None)), side="right")
        out.append((tt, (cr[i - 1] if i else 0.0) + os_[sd]))
    return out


def apply(a, d, sd, t0):
    g = GRP[(a, d, sd)]; g = g[(g.et <= t0) & (g.xt > t0)]; res = []
    for k in g.index:
        if k not in marks: continue
        tm, ur = marks[k]; pre = tm <= t0
        if not pre.any() or ur[pre][-1] < X: continue
        res.append((k, BE if ((tm > t0) & (ur <= 0)).any() else T.R[k]))
    return res


rng = np.random.default_rng(1219); rows, per, trig_log = [], [], []
for P in (3.0,):
    lab = f"BTB-{int(P)}"; trig = []
    for (a, d, sd) in GRP:
        pk = -1e9
        for tt, v in curve(a, d, sd):
            if tt.strftime("%H:%M") < "09:30": continue
            pk = max(pk, v)
            if pk >= P and v <= 0.5 * pk:
                trig.append((a, d, sd, tt, pk, v)); break
    ch = {}
    for a, d, sd, t0, pk, v in trig:
        for k, nr in apply(a, d, sd, t0): ch[k] = nr
        trig_log.append(dict(cfg=lab, acct=a, day=d, side="long" if sd > 0 else "short", t=t0.strftime("%H:%M"), peak=round(pk, 1), at=round(v, 1)))
    idx = np.array(list(ch), dtype=int); new = np.array([ch[k] for k in idx]); old = T.R.values[idx] if len(idx) else np.array([])
    dlt = new - old; dates = T.date.values[idx] if len(idx) else np.array([])
    dd = pd.Series(dlt).groupby(dates).sum() if len(dlt) else pd.Series(dtype=float)
    cut = (old > 0) & (new == BE)
    sims = []
    for _ in range(200):
        tot = 0.0
        for a, d, sd, *_ in trig:
            cand = [tt for tt, _o in polls[(a, d)] if "10:00" <= tt.strftime("%H:%M") <= "15:30"]
            if not cand: continue
            tt = cand[int(rng.integers(0, len(cand)))]
            for k, nr in apply(a, d, sd, tt): tot += nr - T.R[k]
        sims.append(tot)
    sims = np.array(sims); dR = float(dlt.sum())
    sub = T.loc[idx] if len(idx) else T.iloc[:0]
    ps = pd.DataFrame(dict(acct=sub.acct.values, strategy=sub.strategy.values, d=dlt)).groupby(["acct", "strategy"]).d.agg(["size", "sum"]).reset_index()
    ps["cfg"] = lab; per.append(ps)
    h1 = float(dlt[dates < MID].sum()) if len(dlt) else 0.0; h2 = dR - h1
    rows.append(dict(cfg=lab, triggers=len(trig), lots_touched=len(idx), booked_be=int((new == BE).sum()), dR=round(dR, 1),
                     half1_pre_arena=round(h1, 1), half2_arena=round(h2, 1),
                     dR_wo_best=round(dd.sum() - dd.max(), 1) if len(dd) else 0.0,
                     best_day=f"{dd.idxmax()[5:]} {dd.max() / dR:.0%}" if dR > 0 else (f"{dd.idxmax()[5:]} {dd.max():+.1f}" if len(dd) else ""),
                     winners_cut=f"{int(cut.sum())} ({cut.sum() / max(len(idx), 1):.0%}, {dlt[cut].sum():+.1f}R)",
                     saves=f"{int(((old <= 0) & (new == BE) & (old < BE)).sum())} ({dlt[(old < BE) & (new == BE)].sum():+.1f}R)",
                     rand_pct=round(float((sims < dR).mean()) * 100), rand_mean=round(float(sims.mean()), 1),
                     better=f"{int((ps['sum'] > 0).sum())} ({ps['sum'][ps['sum'] > 0].sum():+.1f})",
                     worse=f"{int((ps['sum'] < 0).sum())} ({ps['sum'][ps['sum'] < 0].sum():+.1f})",
                     worst_setup=round(float(ps['sum'].min()), 2) if len(ps) else 0.0,
                     by_acct=pd.Series(dlt).groupby(sub.acct.values).sum().round(1).to_dict() if len(dlt) else {}))
R = pd.DataFrame(rows); Pq = pd.concat(per); TL = pd.DataFrame(trig_log)
pd.set_option("display.width", 320); pd.set_option("display.max_colwidth", 200)
txt = (f"BTB book-turn breakeven | engine: live paper journals + per-poll marks (SCB engine, 1128) | {LO}..{HI}, {T.date.nunique()} sessions, "
       f"{len(T)} lots, 9 accounts (no Graveyard), LR8 R\n" + R.drop(columns=["by_acct"]).to_string(index=False))
txt += "\n\nby account:\n" + "\n".join(f"  {r.cfg}: {r.by_acct}" for r in R.itertuples())
txt += "\n\nper setup, worst 6 / best 6:\n" + Pq.sort_values("sum").head(6).round(2).to_string(index=False) + "\n...\n" + Pq.sort_values("sum").tail(6).round(2).to_string(index=False)
for r in R.itertuples():
    ok_ = (r.dR > 0 and r.dR_wo_best > 0 and r.rand_pct >= 90
           and int(r.winners_cut.split()[0]) <= 0.05 * max(1, r.lots_touched) and int(r.better.split()[0]) > int(r.worse.split()[0]) and r.worst_setup >= -3)
    txt += f"\nPASS {r.cfg}: {ok_}"
txt += "\n\ntriggers (12-14..12-18):\n" + (TL.to_string(index=False) if len(TL) else "none")
R.to_csv(OUT / "btb_fwd_results.csv", index=False); Pq.round(3).to_csv(OUT / "btb_fwd_setups.csv", index=False); TL.to_csv(OUT / "btb_fwd_triggers.csv", index=False)
(OUT / "btb_fwd_out.txt").write_text(txt + "\n\nConfigs: 1 (BTB-3 forward). half1 = 12-14..12-15, half2 = 12-16..12-18 (info only; column names kept from the original). Educational only - not financial advice.\n"); print(txt)
