"""Step 2a: poll-faithful re-clock as a data join. Builds one row per candidate lot (replay as-traded lots of the 24
setups + replay what-if rows skipped only for ETB, for re-admission) with every component's inputs:
decision bar b, first visible live poll p, lost-bucket flag, re-timed entry times (global lag / per-poll queue lag),
borrow flags. Also the live lag tables (fitted on CALIBRATION live lots only). Educational only - not financial advice."""
import sys, json
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import *

CAL = set(SM.setups_for("calibration")); N24 = set(SM.setups_for("all"))
cover = pd.read_csv(BASE + "/tools/replay_aslive_cover.csv"); cover["date"] = cover.date.astype(str)
CK = set(zip(cover.account, cover.date))

# ---------- candidate lots
T = pd.read_parquet(FV + "/r1/pairlearn/data/replay_trades_all.parquet")
T = T[T.setup.isin(N24)].copy(); T["kind"] = "lot"
W = pd.read_parquet(FV + "/r1/pairlearn/data/replay_whatif_all.parquet")
W = W[W.setup.isin(N24) & W.skip_why.fillna("").str.contains("not shortable|ETB|split-tape", regex=True)].copy()
W["kind"] = "etb_whatif"
C = pd.concat([T, W], ignore_index=True)
C["date"] = C.date.astype(str).str[:10]
C = C[[(a, d) in CK for a, d in zip(C.account, C.date)]].reset_index(drop=True)
sig = SM._utc(C.signal_time).dt.tz_convert(NY)
# decision bar: replay lots signal at the poll after the bar (b = floor - 1 min); what-ifs carry the bar end time
C["b"] = np.where(C.kind == "lot", (sig.dt.floor("1min") - pd.Timedelta(minutes=1)).dt.strftime("%H%M"),
                  (sig.dt.floor("1min") - pd.Timedelta(minutes=1)).dt.strftime("%H%M"))
S = pd.read_parquet(FV + "/r1/pairlearn/data/replay_signals_all.parquet")
S = S[S.status == "submitted" & S.strategy.isin(N24)] if False else S[(S.status == "submitted") & S.strategy.isin(N24)]
S["bt"] = S["info"].map(lambda x: json.loads(x).get("bar_time") if x else None)
S["tsu"] = SM._utc(S.ts)
C["eu"] = SM._utc(C.entry_time)
m = C.reset_index().merge(S[["account", "strategy", "symbol", "tsu", "bt"]].rename(columns={"strategy": "setup"}),
                          on=["account", "setup", "symbol"])
m = m[(m.eu - m.tsu).dt.total_seconds().between(0, 30) & m.bt.notna()].drop_duplicates("index")
C.loc[m["index"].values, "b"] = m.bt.values

# ---------- polls
P = pd.read_parquet(HERE + "/data/polls.parquet")
LT = pd.read_parquet(HERE + "/data/polls_late.parquet")
late = {(p, s): v for p, s, v in zip(LT.pid, LT.symbol, LT["last"])}
P["tmin"] = P.t.str[:2].astype(int) * 60 + P.t.str[3:5].astype(int)
P["tsec"] = P.tmin * 60 + P.t.str[6:8].astype(int)
P["lmm"] = P.lm.str[:2].astype(int) * 60 + P.lm.str[3:5].astype(int)
PG = {k: g.sort_values("tsec")[["pid", "tsec", "lmm", "stale"]].to_numpy() for k, g in P.groupby(["account", "date"])}


def hm(x):
    return int(x[:2]) * 60 + int(x[2:])


def first_poll(acct, date, sym, b, nonstale=False):
    """first poll with lm >= b and the symbol's latest bar >= b. Returns (pid, tsec, latest_min) or None."""
    g = PG.get((acct, date))
    if g is None:
        return None
    for pid, tsec, lmm, stale in g:
        if lmm < b or (nonstale and stale):
            continue
        v = late.get((pid, sym))
        if v == "none":
            continue
        latest = hm(v) if v is not None else lmm
        if latest >= b:
            return int(pid), int(tsec), latest
    return None


# ---------- live lag tables (live run 1 lots joined to the poll that decided them via journal signal ts)
rows = []
for a in ACCTS:
    c = conn(a)
    s = pd.read_sql("select day, ts, symbol, strategy, broker_order_id, info from signals where run_id=1 and status='submitted' and day>='2026-11-17' and day<='2026-12-17'", c)
    t = pd.read_sql("select strategy, symbol, date, entry_time, broker_order_id from trades where run_id=1 and date>='2026-11-17' and date<='2026-12-17'", c)
    j = s.merge(t, on=["broker_order_id", "strategy", "symbol"])
    j["account"] = a
    rows.append(j)
J = pd.concat(rows, ignore_index=True)
J["poll_s"] = SM._utc(J.ts).dt.tz_convert(NY).map(lambda x: x.hour * 3600 + x.minute * 60 + x.second)
J["ent_s"] = SM._utc(J.entry_time).dt.tz_convert(NY).map(lambda x: x.hour * 3600 + x.minute * 60 + x.second + x.microsecond / 1e6)
J["lag"] = J.ent_s - J.poll_s
J = J[J.lag.between(-5, 600)]
J["bt"] = J["info"].map(lambda x: json.loads(x).get("bar_time") if x else None)
J["date"] = J.day.astype(str).str[:10]
# global lag: calibration setups only
LAG_G = float(J[J.strategy.isin(CAL)].lag.median())
# per-poll queue lag: median lag of OTHER setups' (outside the 24) live lots decided at that poll second
Q = J[~J.strategy.isin(N24)].groupby(["account", "date", "poll_s"]).lag.median()
QD = Q.to_dict()
# does the live poll log reproduce live's own decision poll? (calibration live lots: rule-poll vs journal poll)
chk = J[J.strategy.isin(CAL) & J.bt.notna()].copy()
hit = []
for a, d, sym, bt, ps in zip(chk.account, chk.date, chk.symbol, chk.bt, chk.poll_s):
    fp = first_poll(a, d, sym, hm(bt))
    hit.append(None if fp is None else fp[1] - ps)
chk["rule_minus_live_poll_s"] = hit
diag = {"LAG_G_calibration_median_s": LAG_G, "live_lag_quantiles": J.lag.quantile([.1, .25, .5, .75, .9]).round(1).to_dict(),
        "calib_live_lots_checked": int(len(chk)),
        "rule_poll_equals_live_poll_share": float((chk.rule_minus_live_poll_s.abs() <= 2).mean()),
        "rule_poll_earlier_share": float((chk.rule_minus_live_poll_s < -2).mean()),
        "rule_poll_later_share": float((chk.rule_minus_live_poll_s > 2).mean()),
        "rule_poll_none_share": float(chk.rule_minus_live_poll_s.isna().mean()),
        "queue_lag_polls": int(len(QD))}
print(diag)

# ---------- apply T to candidates
out = []
for i, (a, d, sym, b) in enumerate(zip(C.account, C.date, C.symbol, C.b)):
    bm = hm(b)
    f1 = first_poll(a, d, sym, bm)
    f3 = first_poll(a, d, sym, bm, nonstale=True)
    out.append((f1[0] if f1 else -1, f1[1] if f1 else -1, f1[2] if f1 else -1,
                f3[0] if f3 else -1, f3[1] if f3 else -1, f3[2] if f3 else -1))
O = pd.DataFrame(out, columns=["p1", "t1", "latest1", "p3", "t3", "latest3"])
C = pd.concat([C, O], axis=1)
C["bmin"] = C.b.map(hm)
C["lost1"] = (C.p1 < 0) | (C.latest1 >= C.bmin + 5) | (C.t1 > (C.bmin + 7) * 60)
C["lost3"] = (C.p3 < 0) | (C.latest3 >= C.bmin + 5) | (C.t3 > (C.bmin + 7) * 60)
day0 = pd.to_datetime(C.date).dt.tz_localize(NY)
for k, tcol in (("1", "t1"), ("3", "t3")):
    ok = C[tcol] >= 0
    qlag = [QD.get((a, d, t), LAG_G) for a, d, t in zip(C.account, C.date, C[tcol])]
    C[f"ent_T{k}g"] = (day0 + pd.to_timedelta(C[tcol] + LAG_G, unit="s")).where(ok)
    C[f"ent_T{k}q"] = (day0 + pd.to_timedelta(C[tcol] + np.array(qlag, float), unit="s")).where(ok)
    C[f"qlag_from_poll{k}"] = [((a, d, t) in QD) for a, d, t in zip(C.account, C.date, C[tcol])]

# ---------- borrow
B = pd.read_parquet(HERE + "/data/borrow.parquet")
snaps = sorted(B.snap.unique())
BD = {(s, y): (sh, e) for s, y, sh, e in zip(B.snap, B.symbol, B.shortable, B.easy_to_borrow)}
def snap_for(d):
    c_ = [s for s in snaps if s <= d]
    return c_[-1] if c_ else None
C["snap"] = C.date.map(snap_for)
C["snap_age"] = (pd.to_datetime(C.date) - pd.to_datetime(C.snap)).dt.days
fl = [BD.get((s, y)) for s, y in zip(C.snap, C.symbol)]
C["borrow_ok"] = [None if f is None else bool(f[0] == 1 and f[1] == 1) for f in fl]
E = pd.read_csv(FV + "/r1/livepath/etb_dated.csv")
print("etb_dated cols", E.columns.tolist())
C.to_parquet(HERE + "/data/cand.parquet")
J.drop(columns=["info"]).to_parquet(HERE + "/data/live_lag.parquet")
json.dump(diag, open(HERE + "/out/join_diag.json", "w"), indent=1)
print(C.groupby("kind").agg(n=("b", "size"), lost1=("lost1", "mean"), lost3=("lost3", "mean"), nopoll=("p1", lambda x: (x < 0).mean()),
                            borrow_known=("borrow_ok", lambda x: x.notna().mean())))
