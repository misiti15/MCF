"""Verifier's own poll swap: Live poll logs, own parser. A trigger (first hit, own inputs) is evaluated by account k if some non-stale poll of k sees the bucket's deciding minute as the name's newest bar. Educational only — not financial advice."""
import sys, json, gzip, glob, numpy as np, pandas as pd
sys.path.insert(0, "/home/user/MCF"); from mcf.replay import store; import os
S = "/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad/"; ACC = "gen primary testing testing2 explore1 livelab testingd testinge testingf".split()
mi = lambda s: int(s[:2]) * 60 + int(s[3:5]) if ":" in s else int(s[:-2]) * 60 + int(s[-2:])
for d in sys.argv[1:]:
    h = pd.read_parquet(f"{S}a13_v/h_{d}.parquet"); h["cm"] = h.tod // 100 * 60 + h.tod % 100; U = h[["symbol", "cm"]].drop_duplicates()
    p = f"{S}packs_all/full-{d}.parquet"; p = p if os.path.exists(p) else f"{S}packs_all/1min-{d}.parquet"; x = store.read_pack(p); x = x[x.symbol.isin(set(U.symbol))]; t = x.ts.dt.tz_convert("America/New_York"); x = pd.DataFrame(dict(s=x.symbol.astype(str).to_numpy(), m=(t.dt.hour * 60 + t.dt.minute).to_numpy())); x = x[(x.m >= 570) & (x.m < 960)]
    M = {s: np.sort(g.m.to_numpy()) for s, g in x.groupby("s")}; need = {}
    for r in U.itertuples():
        m = M.get(r.symbol, np.array([])); m = m[m >= r.cm - 1]; need.setdefault(r.symbol, []).append((r.cm, int(m[0]) if len(m) else None))
    res = {(s, c): {} for s, v in need.items() for c, _ in v}; info = []; mins = {}
    for a in ACC:
        ok = set(); cut = set(); late_hit = 0; ms = set(); np_ = 0; stale = 0
        for f in glob.glob(f"{S}polls/{a}/polls/{d}/*.gz"):
            for l in gzip.open(f, "rt"):
                j = json.loads(l); np_ += 1; stale += bool(j["stale"])
                if j["stale"]: continue
                lm = mi(j["lm"]); ms.add(lm); lt = {s: mi(k) for k, v in j["late"].items() for s in v}; hh = int(j["t"][:2]) + int(j["t"][3:5]) / 60
                for s, v in need.items():
                    n = lt.get(s, lm)
                    for c, D in v:
                        if D == n:
                            ok.add((s, c))
                            if not 11 <= hh < 11.5: cut.add((s, c))
        for k in res: res[k][a] = k in ok
        if a == "gen":
            for k in res: res[k]["gen_cut"] = k in cut
        mins[a] = {m for m in ms if 570 <= m < 960}; info.append(dict(date=d, account=a, polls=np_, stale=stale, minutes=len(mins[a])))
    for i in info: i.update(not_in_gen=len(mins[i["account"]] - mins["gen"]), gen_missing=len(mins["gen"] - mins[i["account"]]), dec_missing=len({m for m in range(574, 900, 5)} - mins[i["account"]]))
    R = pd.DataFrame([dict(symbol=k[0], cm=k[1], **v) for k, v in res.items()]); h.merge(R, on=["symbol", "cm"]).to_parquet(f"{S}a13_v/p_{d}.parquet"); pd.DataFrame(info).to_parquet(f"{S}a13_v/pi_{d}.parquet"); print(d, len(h), len(U), flush=True)
