"""BD&I 1128 give-back remedy: SCP stop-cluster pause, replayed on the live journals 10-23..11-27 (pre-registered in
PLAN.md). Causal: at each entry time only stops already closed count. Removed lots are dropped (no slot re-use).
R after costs = cost_r_lr8. 9 accounts (Graveyard excluded). Random same-day control: 500 draws removing the same
number of lots per account-day. Usage: python scp.py <scratch with <acct>/journal.db>
Educational only - not financial advice."""
import sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
S = Path(sys.argv[1]); OUT = Path(__file__).resolve().parent; ROOT = OUT.parents[3]
sys.path.insert(0, str(ROOT))
from mcf.config import load_config  # noqa: E402
from mcf.costs import cost_r_lr8  # noqa: E402
AC = {"primary": "Primary", "testing": "On Deck", "testing2": "Testing A", "explore1": "Testing B", "livelab": "Testing C",
      "testingd": "Testing D", "testinge": "Testing E", "testingf": "Testing F", "gen": "Gen"}
CFG = load_config(); TZ = "America/New_York"
T = []
for a, nm in AC.items():
    t = pd.read_sql("select * from trades where run_id=1 and exit_time is not null and date>='2026-10-23' and date<='2026-11-27'",
                    sqlite3.connect(S / a / "journal.db"))
    t["date"] = t.date.astype(str).str[:10]; t["R"] = cost_r_lr8(t, CFG).astype(float); t["acct"] = nm
    T.append(t.dropna(subset=["R"]))
T = pd.concat(T, ignore_index=True)
T["et"] = pd.to_datetime(T.entry_time, utc=True, format="mixed"); T["xt"] = pd.to_datetime(T.exit_time, utc=True, format="mixed")
T["stop"] = T.exit_reason.astype(str).str.startswith("stop")
print(f"lots {len(T)}, sessions {T.date.nunique()}, stops {int(T.stop.sum())}, exit reasons {T.exit_reason.value_counts().head(6).to_dict()}")
CONF = {"SCP-S30": ("setup", 3, 30), "SCP-S60": ("setup", 3, 60), "SCP-A30": ("side", 5, 30), "SCP-A60": ("side", 5, 60)}


def removed(scope, k, pause):
    rm = np.zeros(len(T), bool)
    key = ["acct", "date", "strategy"] if scope == "setup" else ["acct", "date", "side"]
    for _, g in T.groupby(key):
        st = np.sort(g.loc[g.stop, "xt"].values)
        if len(st) < k:
            continue
        # trigger times: the k-th stop inside a 10-minute window
        trig = [st[i] for i in range(k - 1, len(st)) if st[i] - st[i - k + 1] <= np.timedelta64(10, "m")]
        if not trig:
            continue
        trig = np.array(trig)
        for idx, et in zip(g.index, g.et.values):
            # paused if some trigger tr <= et < tr + pause
            j = np.searchsorted(trig, et, side="right") - 1
            if j >= 0 and et < trig[j] + np.timedelta64(pause, "m"):
                rm[T.index.get_loc(idx)] = True
    return rm


rng = np.random.default_rng(1128)
top = T.R >= T.R.quantile(0.9)
day = lambda x: x.groupby("date").R.sum()
base_d = day(T); out = []; per = []
for c, (scope, k, pause) in CONF.items():
    rm = removed(scope, k, pause); X = T[rm]
    dR = -X.R.sum(); dd = (-X.R).groupby(X.date).sum().reindex(base_d.index, fill_value=0)
    new_d = base_d + dd
    # random same-day control
    cnt = X.groupby(["acct", "date"]).size()
    grp = {kk: T.index[(T.acct == kk[0]) & (T.date == kk[1])].to_numpy() for kk in cnt.index}
    sims = []
    for _ in range(500):
        s = 0.0
        for kk, n in cnt.items():
            s -= T.R.values[rng.choice(grp[kk], n, replace=False)].sum()
        sims.append(s)
    sims = np.array(sims)
    prim = X[X.acct == "Primary"]
    out.append(dict(cfg=c, removed=len(X), pct=round(len(X) / len(T) * 100, 1), dR=round(dR, 1),
                    dR_wo_best=round(dd.sum() - dd.max(), 1), best_day=f"{dd.idxmax()[5:]} {dd.max() / dR:.0%}" if dR > 0 else "",
                    dR_1125=round(dd.get("2026-11-25", 0), 1), dR_wo_1125=round(dR - dd.get("2026-11-25", 0), 1),
                    rand_pct=round((sims < dR).mean() * 100), rand_mean=round(sims.mean(), 1),
                    top_dec_removed=f"{(rm & top).sum() / top.sum():.1%}",
                    worst5=f"{base_d.nsmallest(5).sum():.0f} -> {new_d.nsmallest(5).sum():.0f}",
                    green=f"{int((base_d > 0).sum())} -> {int((new_d > 0).sum())}",
                    prim=f"{len(prim)} lots {-prim.R.sum():+.1f}R"))
    s = T.assign(rm=rm).groupby(["acct", "strategy"]).apply(lambda g: pd.Series(dict(n=len(g), removed=int(g.rm.sum()), dR=-g.R[g.rm].sum())),
                                                             include_groups=False)
    s = s[s.removed > 0]; s["cfg"] = c; per.append(s.reset_index())
    b, w = s[s.dR > 0], s[s.dR < 0]
    out[-1].update(better=f"{len(b)} ({b.dR.sum():+.1f})", worse=f"{len(w)} ({w.dR.sum():+.1f})", worst_setup=f"{w.dR.min():+.1f}" if len(w) else "")
    # by account
    out[-1]["by_acct"] = (-X.R).groupby(X.acct).sum().round(1).to_dict()
R = pd.DataFrame(out); P = pd.concat(per)
pd.set_option("display.width", 320); pd.set_option("display.max_colwidth", 200)
txt = R.drop(columns=["by_acct"]).to_string(index=False) + "\n\nby account (dR):\n" + R[["cfg", "by_acct"]].to_string(index=False)
for c in CONF:
    p = P[P.cfg == c].sort_values("dR")
    txt += f"\n\n{c}: worst 5 setups\n" + p.head(5).round(2).to_string(index=False) + f"\n{c}: best 5 setups\n" + p.tail(5).round(2).to_string(index=False)
R.to_csv(OUT / "scp_results.csv", index=False); P.round(3).to_csv(OUT / "scp_setups.csv", index=False)
(OUT / "scp_out.txt").write_text(txt + "\n\nEducational only - not financial advice.\n"); print(txt)
