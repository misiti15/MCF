"""T5: why the setup daily stop fires in Live and not (or later) in the lone-setup engine. For each setup-day with a stop-caused lot mismatch:
closed + open R of the setup at every poll, (a) Live's lots, from the poll log mtm block, (b) the engine's own lots marked on the same bars;
and at which polls the limit was CHECKED: risk.check latches every setup whenever ANY setup's signal reaches it, but a lone-setup engine
only checks at that setup's own signals. usage: daily_stop.py <scratch> ARM   Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
S = Path(sys.argv[1]); ARM = sys.argv[2]; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "t4_replay/scripts"))
import ka_score as K
R = S / "eng/roots/cap"; UT = lambda x: pd.to_datetime(x, utc=True, format="ISO8601"); NY = "America/New_York"
NOCHK = r"burst brake|not shortable|split-tape|position mismatch|missed|same setup|owner rule|shorts disabled"
T = pd.read_csv(H / "lots_by_cause.csv"); T = T[(T.arm == ARM) & (T.cause == "book: setup daily stop")]; out = []; BAR = {}; JS = {}; PL = {}
for (n, a, d), g in T.groupby(["setup", "account", "date"]):
    if d not in BAR:
        b = pd.read_parquet(R / d / "bars/1min.parquet"); b = b.reset_index() if "symbol" not in b else b; BAR[d] = b
        JS[d] = K.journal(R / d)
    sg = JS[d][1]; sg = sg[sg.account == a].assign(t=lambda x: UT(x.ts)); lim = sg[sg.reason.fillna("").str.startswith("setup daily loss") & (sg.strategy == n)]
    P = [json.loads(l) for l in open(R / d / f"polls/{a}.jsonl")]; P = [(pd.Timestamp(f"{d} {p['t']}", tz=NY).tz_convert("UTC"), p.get("mtm") or {}) for p in P]
    reach = sg[~sg.reason.fillna("").str.contains(NOCHK)]; anyc = set(reach.t.dt.floor("s")); own = set(reach[reach.strategy == n].t.dt.floor("s"))
    live = {t: float((m.get("rs") or {}).get(n, 0)) + sum(x[5] - max(.01, 1e-4 * x[4]) / max(1e-9, abs((x[4] - x[3]) * x[2] / x[5])) * x[6] if x[5] else 0 for x in m.get("pos") or [] if x[1] == n and x[5] is not None) for t, m in P}
    f = S / f"eng/runs/test_{ARM}/{a}/{d}/{n}"
    e = pd.read_csv(f"{f}.trades.csv.gz", keep_default_na=False, na_values=[""], dtype={"symbol": str}); er = pd.DataFrame(K.lots_from_run(f"{f}.trades.csv.gz", a, d))
    e = e[e.broker_order_id.notna()].reset_index(drop=True); lots = []
    c = BAR[d]; tc = [x for x in c.columns if "time" in x or x in ("ts", "t", "index")][0]
    for (boid), q in e.groupby("broker_order_id"):
        x = q.iloc[0]; z = er[(er.symbol == x.symbol) & (er.signal_time.astype(str) == str(x.signal_time))].iloc[0]; b = c[c.symbol == x.symbol]
        bt = b[tc]; bt = bt.dt.tz_localize(NY) if bt.dt.tz is None else bt
        lots.append((UT(str(x.entry_time)), UT(str(q.exit_time.max())), float(x.entry), float(x.stop), int(x.side), z.r, (bt.dt.tz_convert("UTC") + pd.Timedelta(minutes=1)).to_numpy(), b.close.to_numpy()))
    eng = {}
    for t, _ in P:
        v = 0.0
        for en, xt, p, st, sd, r, bt, cl in lots:
            if en >= t: continue
            if xt <= t: v += r; continue
            i = np.searchsorted(bt, t.tz_localize(None).to_datetime64() if bt.dtype.kind == "M" else t, side="right") - 1
            if i >= 0: v += (sd * (cl[i] - p) - max(.01, 1e-4 * cl[i])) / abs(p - st)
        eng[t] = v
    es = pd.read_csv(f"{f}.signals.csv.gz", keep_default_na=False, na_values=[""]); es["t"] = UT(es.ts)
    eo = set(es[~es.reason.fillna("").str.contains(NOCHK)].t.dt.floor("s")); el = es[es.reason.fillna("").str.contains("setup daily loss|scaled loss")]
    def first(D, when, L=-2.0): return next((t for t, _ in P if D[t] <= L and (when is None or t.floor("s") in when)), None)
    z = lambda t: "" if t is None else t.tz_convert(NY).strftime("%H:%M:%S")
    out.append(dict(setup=n, account=a, date=d, missing=int((g.status == "missing").sum()), extra=int((g.status == "extra").sum()), live_stop_reason=lim.reason.iloc[0] if len(lim) else "", live_first_stop_row=z(lim.t.min()) if len(lim) else "",
        eng_first_stop_row=z(el.t.min()) if len(el) else "", live_min_own_check=round(min([live[t] for t, _ in P if t.floor("s") in own] or [0]), 2),
        live_first_le2_any_check=z(first(live, anyc)), live_first_le2_own_check=z(first(live, own)), eng_first_le2_any_check=z(first(eng, anyc)), eng_first_le2_own_check=z(first(eng, eo)), eng_min_any_check=round(min([eng[t] for t, _ in P if t.floor("s") in anyc] or [0]), 2),
        eng_min_own_check=round(min([eng[t] for t, _ in P if t.floor("s") in eo] or [0]), 2), eng_first_t=str(first(eng, anyc)),
        extras_after_eng_any=int(sum(UT(str(x)) > first(eng, anyc) for x in g[g.status == "extra"].poll_utc)) if first(eng, anyc) is not None else 0))
o = pd.DataFrame(out); o.to_csv(H / f"daily_stop_{ARM}.csv", index=False)
print(o.drop(columns=["eng_first_t"]).to_string()); print(o[["missing", "extra", "extras_after_eng_any"]].sum())
