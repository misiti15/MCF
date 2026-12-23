# Build the inputs of the shadow-only attribution (read-only journals, git objects of the data branches; no downloads).
# Educational only - not financial advice.
import sqlite3, json, subprocess, gzip, pickle, sys
import pandas as pd, numpy as np

S = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad"
P, T, F = S + "/prim", S + "/accel/truth/", S + "/accel/r2/verify_shadowrepair/"
J = {"primary": "journal.db"} | {k: f"mcf-data-{k}.db" for k in
     ["testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard"]}
BR = {"primary": "mcf-data"} | {k: f"mcf-data-{k}" for k in J if k != "primary"}
G = ["git", "-C", "/home/user/MCF"]


def con(a):
    return sqlite3.connect(f"file:{P}/{J[a]}?mode=ro", uri=True)


def minute(info, ts):
    bt = str(info.get("bar_time") or "")
    if len(bt) == 4 and bt.isdigit():
        return int(bt[:2]) * 60 + int(bt[2:])
    t = pd.Timestamp(ts)
    t = t.tz_convert("America/New_York") if t.tzinfo else t
    return t.hour * 60 + t.minute - 1


def sig(a, run, where=""):
    x = pd.read_sql(f"select id,day,ts,symbol,strategy,side,status,reason,entry_type,bar_index,broker_order_id,info "
                    f"from signals where run_id={run} and day>='2026-11-17' and day<='2026-12-21' {where}", con(a))
    inf = [json.loads(i or "{}") for i in x["info"]]
    x["mode"] = [i.get("mode", "of_live") for i in inf]
    x["min"] = [minute(i, t) for i, t in zip(inf, x.ts)]
    x["poll"] = pd.to_datetime(x.ts.str[:19])
    x["account"] = a
    return x.drop(columns="info")


# 1. fast-lane keys
t2 = sig("testing2", 3)
only = t2[t2["mode"] == "only"].copy()
keys = set(zip(only[only.status == "shadow_session"].strategy, only[only.status == "shadow_session"].day))
seats = pd.read_csv(T + "seats.csv")
seats = seats[(seats.seated == 1) & (seats.account != "testing2")]
host = {}
for r in seats.itertuples():
    if (r.setup, r.date) in keys:
        host.setdefault((r.setup, r.date), []).append(r.account)
kk = {k: v[0] for k, v in host.items() if len(v) == 1}
print("only setup-sessions", len(keys), "seated live in exactly one other account", len(kk),
      "multi", sum(len(v) > 1 for v in host.values()))
only = only[[k in kk for k in zip(only.strategy, only.day)]]
# 2. host live signals of those keys
L = []
for a in sorted(set(kk.values())):
    x = sig(a, 1)
    x = x[[kk.get(k) == a for k in zip(x.strategy, x.day)]]
    L.append(x)
L = pd.concat(L, ignore_index=True)
# live trades (journal) for R join, + truth LR8 r
tr = pd.read_csv(T + "trades.csv")
tr = tr[[kk.get(k) == a for k, a in zip(zip(tr.setup, tr.date), tr.account)]].copy()
jt = []
for a in sorted(set(kk.values())):
    x = pd.read_sql("select symbol,strategy,date,entry_time,broker_order_id from trades where run_id=1 and date>='2026-11-17'", con(a))
    x["account"] = a
    jt.append(x)
jt = pd.concat(jt)
jt["k16"] = pd.to_datetime(jt.entry_time, utc=True, format="mixed").dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d %H:%M")
tr["k16"] = tr.entry_time.astype(str).str[:16]
tr = tr.merge(jt.rename(columns={"strategy": "setup"})[["account", "setup", "symbol", "date", "k16", "broker_order_id"]]
              .drop_duplicates(["account", "setup", "symbol", "date", "k16"]),
              on=["account", "setup", "symbol", "date", "k16"], how="left")
print("live trades on keys", len(tr), "with order id", tr.broker_order_id.notna().sum())
# shadow-only trades R
sh = pd.read_sql("select symbol,strategy,date,entry_time,broker_order_id,meta from trades where run_id=3 and date>='2026-11-17'", con("testing2"))
sh = sh[[k in kk for k in zip(sh.strategy, sh.date)]]
st = pd.read_csv(T + "shadow_trades.csv")
st = st[(st.account == "testing2") & (st["mode"] == "only")]
sh["k"] = pd.to_datetime(sh.entry_time, utc=True, format="mixed").dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d %H:%M:%S")
st["k"] = st.entry_time.astype(str).str[:19]
sh = sh.merge(st[["setup", "symbol", "date", "k", "r_shadow"]].rename(columns={"setup": "strategy"}),
              on=["strategy", "symbol", "date", "k"], how="left").drop(columns="meta")
print("shadow-only trades on keys", len(sh), "with r_shadow", sh.r_shadow.notna().sum())
# testing2 rows of every run (symbol presence evidence: was the symbol in testing2's contexts that day)
pres = []
for run in (1, 2, 3):
    x = pd.read_sql(f"select day,symbol,ts from signals where run_id={run} and day>='2026-11-17' and day<='2026-12-21' and symbol!=''", con("testing2"))
    pres.append(x)
pres = pd.concat(pres)
pres_set = set(zip(pres.day, pres.symbol))
# 3. poll logs testing2 (times, symbols without bars) and setups snapshots
days = sorted({d for _, d in kk})
polls, snaps = [], {}
need_syms = set(L.symbol) | set(only.symbol)
for d in days:
    fs = subprocess.run(G + ["ls-tree", "--name-only", f"origin/{BR['testing2']}", f"polls/{d}/"], capture_output=True, text=True).stdout.split()
    for f in fs:
        raw = subprocess.run(G + ["show", f"origin/{BR['testing2']}:{f}"], capture_output=True).stdout
        try:
            txt = gzip.decompress(raw).decode()
        except Exception:
            continue
        for line in txt.splitlines():
            try:
                j = json.loads(line)
            except Exception:
                continue
            nn = j.get("none") or []
            polls.append(dict(day=d, t=j.get("t"), ms=j.get("ms"), lms=j.get("lms"), n=j.get("n"), lm=j.get("lm"),
                              none_n=j.get("none_n"), none_sub=[s for s in nn if s in need_syms],
                              none_trunc=len(nn) < (j.get("none_n") or 0), file=f))
    for a in {"testing2"} | {kk[k] for k in kk if k[1] == d}:
        raw = subprocess.run(G + ["show", f"origin/{BR[a]}:setups/{d}.json"], capture_output=True, text=True).stdout
        try:
            snaps[(a, d)] = json.loads(raw)
        except Exception:
            snaps[(a, d)] = None
polls = pd.DataFrame(polls)
print("polls", len(polls), "snapshots", sum(v is not None for v in snaps.values()), "/", len(snaps))
pickle.dump(dict(kk=kk, only=only, L=L, tr=tr, sh=sh, pres_set=pres_set, polls=polls, snaps=snaps, t2all=t2),
            open(F + "inputs.pkl", "wb"))
