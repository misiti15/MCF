"""GW10 step 7: SPY 09:50->15:55 range frequency over 2024-09-16..2026-12-31, locked block 2024-11-01..2025-02-28 EXCLUDED
from the request (Alpaca GET, 1-min SIP, RTH). Also the matched low-range look inside ARENA. python -I <this> <workdir> <outdir>."""
import json, os, sys, time, urllib.request, urllib.parse
from pathlib import Path
import numpy as np, pandas as pd
W, O = Path(sys.argv[1]), Path(sys.argv[2])
f = W / "spy2y.parquet"
if not f.exists():
    H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
    rows = []
    for a, b in [("2024-09-16", "2024-10-31"), ("2025-03-01", "2026-12-31")]:
        tok = None
        while True:
            q = {"symbols": "SPY", "timeframe": "1Min", "start": a + "T13:00:00Z", "end": b + "T22:00:00Z", "limit": 10000, "feed": "sip", "adjustment": "raw"}
            if tok: q["page_token"] = tok
            d = json.load(urllib.request.urlopen(urllib.request.Request("https://data.alpaca.markets/v2/stocks/bars?" + urllib.parse.urlencode(q), headers=H), timeout=60))
            rows += [{"ts": x["t"], "h": x["h"], "l": x["l"], "c": x["c"]} for x in d["bars"].get("SPY", [])]
            tok = d.get("next_page_token")
            if not tok: break
            time.sleep(0.15)
    x = pd.DataFrame(rows); x["ts"] = pd.to_datetime(x.ts, utc=True).dt.tz_convert("America/New_York"); x.to_parquet(f)
x = pd.read_parquet(f); x["d"] = x.ts.dt.strftime("%Y-%m-%d"); x["hm"] = x.ts.dt.strftime("%H:%M")
assert not ((x.d >= "2024-11-01") & (x.d <= "2025-02-28")).any()
x = x[(x.hm >= "09:30") & (x.hm <= "15:59")]
rows = []
for d, g in x.groupby("d"):
    if len(g) < 300: continue  # half days out
    c950 = g[g.hm <= "09:49"].c.iloc[-1]; a = g[(g.hm >= "09:50") & (g.hm <= "15:55")]
    rows.append({"d": d, "r": (a.h.max() - a.l.min()) / c950 * 100})
R = pd.DataFrame(rows)
S = pd.read_csv(O / "sessions.csv", index_col=0)
thr = S[S.wk == "W5"]["post950_range%"].median()
out = [f"- W5 median SPY 09:50->15:55 range: {thr:.2f}% (W5 days: " + ", ".join(f"{v:.2f}" for v in S[S.wk == "W5"]["post950_range%"]) + ")",
       f"- 2-year record (full sessions, locked block out, n={len(R)}): share of sessions with range <= {thr:.2f}%: {(R.r <= thr).mean() * 100:.1f}%; "
       f"median range {R.r.median():.2f}%; share <= 0.60%: {(R.r <= 0.60).mean() * 100:.1f}%",
       f"- last 12 months (2026-01..12, n={(R.d >= '2026-01-01').sum()}): share <= {thr:.2f}%: {(R[R.d >= '2026-01-01'].r <= thr).mean() * 100:.1f}%"]
P = S[S.wk != "W5"]
lo, hi = P[P["post950_range%"] <= thr], P[P["post950_range%"] > thr]
w = lambda d, c: np.average(d[c], weights=d.lots)
for nm, d in [("ARENA W1-W4 low-range (<= thr)", lo), ("ARENA W1-W4 other", hi), ("W5", S[S.wk == "W5"])]:
    out.append(f"- {nm}: {len(d)} sessions ({', '.join(d.index.str[5:])}); lot-weighted tgt% tgt-lots {w(d, 'tgt% tgt-lots'):.1f}, reach% {w(d, 'reach% tgt-lots'):.1f}, "
               f"win% {w(d, 'win%'):.1f}; R {d.R.sum():+.1f} on {int(d.lots.sum())} lots ({d.R.sum() / d.lots.sum():+.3f}/lot); green {int((d.R > 0).sum())}/{len(d)}")
txt = "Educational only — not financial advice\n\nSPY: Alpaca 1-min SIP (GET); ARENA session figures: Live AH book.\n\n" + "\n".join(out)
(O / "spy2y.md").write_text(txt); print(txt)
