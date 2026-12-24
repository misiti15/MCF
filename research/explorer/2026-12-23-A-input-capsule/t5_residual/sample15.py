"""T5: evidence sheet for a seeded random sample of 15 mismatched K2 lots (seed 20261224; 9 spread-gate, 6 other, in proportion): journal row, order clock,
poll before / after, recorded quote, the quote K2 used, engine row, exits. Read by hand. usage: sample15.py <scratch>"""
import json, sqlite3, sys
from pathlib import Path
import pandas as pd
S = Path(sys.argv[1]); H = Path(__file__).resolve().parent; R = S / "eng/roots/cap"; NY = "America/New_York"
T = pd.read_csv(H / "lots_by_cause.csv"); T = T[T.arm == "K2"]; sp = T[T.cause == "spread gate"].sample(9, random_state=20261224); ot = T[T.cause != "spread gate"].sample(6, random_state=20261224)
for i, x in enumerate(pd.concat([sp, ot]).itertuples(), 1):
    t = pd.Timestamp(x.poll_utc).tz_convert(NY); c = sqlite3.connect(R / x.date / f"journal/{x.account}.db"); q = lambda s, *p: pd.read_sql(s, c, params=p).to_dict("records")
    print(f"\n#{i} {x.status} | {x.cause} | {x.setup[:60]} {x.symbol} side {x.side} {x.date} poll {t:%H:%M:%S} {x.account}")
    for r in q("select ts,status,reason,ref_price,stop,info from signals where run_id=1 and strategy=? and symbol=?", x.setup, x.symbol):
        f = json.loads(r["info"] or "{}"); print("  LIVE sig", r["ts"][11:22], r["status"], r["reason"], "ref", r["ref_price"], "stop", round(r["stop"], 3), {k: f.get(k) for k in ("bid", "ask", "spread_bps") if k in f})
    for r in q("select created_at from orders where run_id=1 and strategy=? and symbol=?", x.setup, x.symbol): print("  LIVE order", r["created_at"])
    for r in q("select entry_time,entry,exit_time,exit_reason,r_multiple from trades where run_id=1 and strategy=? and symbol=?", x.setup, x.symbol): print("  LIVE trade", r)
    for l in open(R / x.date / f"quotes/{x.account}.jsonl"):
        z = json.loads(l)
        if z["sym"] == x.symbol and z["strat"] == x.setup and abs((pd.Timestamp(z["t"]) - t).total_seconds()) < 400 and z.get("bid"): print("  QUOTE", z["t"][11:19], z["bid"], z["ask"], z["bps"], "lag s", round((pd.Timestamp(z["qts"]) - pd.Timestamp(z["t"])).total_seconds() + (z["age_s"] or 0), 1), "age", z["age_s"])
    P = [json.loads(l)["t"] for l in open(R / x.date / f"polls/{x.account}.jsonl")]; k = [p for p in P if abs((pd.Timestamp(f"{x.date} {p}", tz=NY) - t).total_seconds()) < 170]; print("  POLLS", k)
    f = S / f"eng/runs/test_K2/{x.account}/{x.date}/{x.setup}"; e = pd.read_csv(f"{f}.signals.csv.gz", dtype={"symbol": str}); e = e[e.symbol == x.symbol]
    for r in e.itertuples(): f2 = json.loads(r.info) if isinstance(r.info, str) else {}; print("  ENG sig", r.ts[11:19], r.status, r.reason, "ref", r.ref_price, "stop", round(r.stop, 3), {k: f2.get(k) for k in ("bid", "ask", "spread_bps") if k in f2})
    for z in json.load(open(f"{f}.quotes.json")):
        if z[0] == x.symbol: print("  ENG quote", z[2][11:19], "lag", z[3], z[4:])
