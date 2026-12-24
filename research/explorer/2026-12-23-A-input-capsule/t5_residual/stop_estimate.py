"""T5 [added, ESTIMATE, not an engine run]: would the engine's setup daily stop fire like Live's if (a) it were checked whenever any signal of the
account reaches risk.check (times from the journal, already recorded) and / or (b) the engine's lots were filled at the quote of the fetch second
(ask for longs, bid for shorts) instead of the decision-time model price? Over ALL setup-sessions of the arm, so false trips count too.
After an estimated trip the engine's later lots are deleted; lots the engine's own stop wrongly refused are not restored.
usage: stop_estimate.py <scratch> ARM   Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
S = Path(sys.argv[1]); ARM = sys.argv[2]; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "t4_replay/scripts"))
import ka_score as K
R = S / "eng/roots/cap"; UT = lambda x: pd.to_datetime(x, utc=True, format="ISO8601"); NY = "America/New_York"; M1 = pd.Timedelta(minutes=1)
NOCHK = r"burst brake|not shortable|split-tape|position mismatch|missed|same setup|owner rule|shorts disabled"
T = pd.read_csv(S / f"t4_lots/{ARM}_lots.csv.gz", keep_default_na=False, na_values=[""]); T = T[T.status != "missing"].assign(su=lambda x: UT(x.signal_time_eng.astype(str)))
V = ("engine fills, own checks (= engine as run)", "engine fills, any check", "quote fills, own checks", "quote fills, any check"); cnt = {v: {"stops": 0, "extra_removed": 0, "matched_lost": 0} for v in V}; byd = []; nq = [0, 0]
for (a, d), G in T.groupby(["account", "date"]):
    cfg = json.loads((R / d / f"config/merged/{a}.json").read_text()); lat = cfg["risk"].get("latch_counts_open") and a in cfg["risk"].get("latch_counts_open_accounts", [a]); lim0 = cfg["account"].get("max_setup_daily_loss_r")
    fz = json.loads((R / d / f"setups/{a}.json").read_text())["strategies"]; bars = pd.read_parquet(R / d / "bars/1min.parquet", columns=["symbol", "ts", "close"]); bars = {k: (g.ts.dt.tz_localize(None).to_numpy(), g.close.to_numpy()) for k, g in bars.groupby("symbol", observed=True)}
    sg = K.journal(R / d)[1]; sg = sg[sg.account == a]; anyc = set(UT(sg[~sg.reason.fillna("").str.contains(NOCHK)].ts).dt.floor("s"))
    P = [pd.Timestamp(f"{d} {json.loads(l)['t']}", tz=NY).tz_convert("UTC") for l in open(R / d / f"polls/{a}.jsonl")]; Q = {}
    if ARM.startswith("LEAK"):
        for l in open(R / d / f"quotes/{a}.jsonl"):
            q = json.loads(l)
            if q.get("bid"): Q[q["strat"], q["sym"], pd.Timestamp(q["t"]).tz_convert("UTC").floor("s")] = (q["bid"], q["ask"])
    for n, g in G.groupby("setup"):
        z = fz[n]; lim = z["max_setup_daily_loss_r"] if "max_setup_daily_loss_r" in z else lim0
        if not lim: continue
        f = S / f"eng/runs/test_{ARM}/{a}/{d}/{n}"; es = pd.read_csv(f"{f}.signals.csv.gz", keep_default_na=False, na_values=[""], dtype={"symbol": str}); own = set(UT(es[~es.reason.fillna("").str.contains(NOCHK)].ts).dt.floor("s"))
        for s, sd, t, lag, b, k in json.load(open(f"{f}.quotes.json")):
            if b: Q.setdefault((n, s, pd.Timestamp(t).tz_convert("UTC").floor("s")), (b, k))
        E = K.lots_from_run(f"{f}.trades.csv.gz", a, d); raw = pd.read_csv(f"{f}.trades.csv.gz", keep_default_na=False, na_values=[""], dtype={"symbol": str}); xu = UT(raw.exit_time.astype(str)).groupby([raw.symbol, raw.signal_time]).max()
        sub = es[es.status == "submitted"].assign(p=lambda x: UT(x.ts).dt.floor("s")); L = []
        for e in E:
            en = UT(str(e["entry_time"])); p = sub[(sub.symbol == e["symbol"]) & (sub.p <= en)].p.max(); q = Q.get((n, e["symbol"], p)); nq[q is not None] += 1
            fq = e["entry"] if q is None else float(q[1] if e["side"] == 1 else q[0]); risk = abs(e["entry"] - e["stop"])
            L.append((en, xu[e["symbol"], e["signal_time"]], e["side"], e["entry"], fq, e["stop"], e["r"], e["r"] - e["side"] * (fq - e["entry"]) / risk, *bars[e["symbol"]]))
        trip = {}
        for v, (fi, ch) in zip(V, ((0, own), (0, anyc | own), (1, own), (1, anyc | own))):
            for t in P:
                if t.floor("s") not in ch: continue
                x = 0.0
                for en, xt, sd, p0, p1, st, r0, r1, bt, cl in L:
                    if en >= t: continue
                    p = p1 if fi else p0
                    if xt <= t: x += r1 if fi else r0; continue
                    if not lat: continue
                    i = np.searchsorted(bt, np.datetime64((t - M1).tz_localize(None)), side="right") - 1
                    if i >= 0: x += (sd * (cl[i] - p) - max(.01, 1e-4 * cl[i])) / max(1e-9, abs(p - st))
                if x <= -lim: trip[v] = t; break
            if v in trip:
                h = g[g.su >= trip[v] - pd.Timedelta(seconds=1)]; cnt[v]["stops"] += 1; cnt[v]["extra_removed"] += int((h.status == "extra").sum()); cnt[v]["matched_lost"] += int((h.status == "matched").sum())
                if len(h): byd.append(dict(variant=v, setup=n, account=a, date=d, trip=trip[v].tz_convert(NY).strftime("%H:%M:%S"), extra_removed=int((h.status == "extra").sum()), matched_lost=int((h.status == "matched").sum())))
LV = 1619; m, e = int((T.status == "matched").sum()), int((T.status == "extra").sum())
for v in V: c = cnt[v]; c["est_match"] = round(100 * (m - c["matched_lost"]) / LV, 2); c["est_extra"] = round(100 * (e - c["extra_removed"]) / LV, 2)
out = {"arm": ARM, "note": "ESTIMATE [added], not an engine run", "lots_with_quote_fill": nq[1], "lots_without": nq[0], "scored": {"match": round(100 * m / LV, 2), "extra": round(100 * e / LV, 2)}, "variants": cnt}
(H / f"stop_estimate_{ARM}.json").write_text(json.dumps(out, indent=1)); pd.DataFrame(byd).to_csv(H / f"stop_estimate_{ARM}.csv", index=False); print(json.dumps(out, indent=1)); print(pd.DataFrame(byd).to_string())
