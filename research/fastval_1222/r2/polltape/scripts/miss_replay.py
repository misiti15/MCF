"""Remaining missing live lots of a config: what did the replay do on that bucket? Educational only."""
import json, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import method as MT
from common import *
from pt_diag import _cat
cfg = json.loads(sys.argv[1]); which = sys.argv[2] if len(sys.argv) > 2 else "calibration"
pr = MT.build(*cfg)
names = SM.setups_for(which)
L = MT.LIVE[MT.LIVE.setup.isin(names)]; L = L[SM._cover_mask(L, MT.COVER)].reset_index(drop=True)
P = pr[pr.setup.isin(names)].reset_index(drop=True); P["entry_utc"] = SM._utc(P.entry_time)
pairs = SM._match(L, P); ml = L.drop(index=[a for a, _ in pairs])
LS = pd.read_parquet(BASE + "/live_signals.parquet"); LS = LS[LS.status == "submitted"]
LS["bt"] = LS["info"].map(lambda x: json.loads(x).get("bar_time") if x else None); LS["su"] = SM._utc(LS.ts)
RS = pd.read_parquet(FV + "/r1/pairlearn/data/replay_signals_all.parquet"); RS = RS[RS.strategy.isin(names)]
RS["bt"] = RS["info"].map(lambda x: json.loads(x).get("bar_time") if x else None); RS["date"] = RS.day.astype(str).str[:10]
rk, rk2 = {}, set()
for a, s, y, d, b, st, rs in zip(RS.account, RS.strategy, RS.symbol, RS.date, RS.bt, RS.status, RS.reason):
    rk.setdefault((a, s, y, d, b), []).append((st, str(rs))); rk2.add((s, y, d))
cnt = {}
for r in ml.itertuples():
    sg = SM._utc(pd.Series([r.signal_time])).iloc[0]
    c = LS[(LS.setup == r.setup) & (LS.symbol == r.symbol) & (LS.account == r.account)]
    c = c[(c.su - sg).abs().dt.total_seconds() < 30]
    bt = c.bt.iloc[0] if len(c) else None
    x = rk.get((r.account, r.setup, r.symbol, r.date, bt))
    if x:
        k = "replay same bucket: " + ("submitted (method/time dropped)" if any(s == "submitted" for s, _ in x) else _cat(x[0][1]))
    elif (r.setup, r.symbol, r.date) in rk2:
        k = "replay signalled other bucket only"
    else:
        k = "replay never signalled setup+symbol+day"
    cnt[k] = cnt.get(k, 0) + 1
n = len(L)
o = {"config": cfg, "which": which, "live": n, "missing": len(ml), "by_replay_action_pct_of_live": {k: round(100 * v / n, 2) for k, v in sorted(cnt.items(), key=lambda x: -x[1])}}
print(json.dumps(o))
