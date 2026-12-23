"""Rebuild the accel_1222/truth Live tables through 2026-12-22 (one process per account). Read-only on the journals.
Educational only - not financial advice.   PYTHONPATH=<code checkout> python3 build.py <tree dir> <out dir>"""
import json, os, re, sqlite3, sys
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
TREE, OUT = sys.argv[1], sys.argv[2]
FIRST, LAST = "2026-10-06", "2026-12-22"
ACCTS = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard"]
PAT = [("cost_filter", "cost filter"), ("spread", "spread"), ("not_shortable", "shortable"), ("halted", "halted"),
       ("burst_brake", "burst brake"), ("setup_daily_loss", "setup daily loss"), ("already_in_symbol", "already in symbol"),
       ("max_positions_setup", "max positions"), ("lot_cap", "lot cap"), ("opposite_side", "opposite side"),
       ("liquidity_cap", "liquidity cap"), ("twin", "twin"), ("slots", "slot"), ("buying_power", "buying power"),
       ("passed", "passed"), ("quote", "quote"), ("shock", "shock"), ("halt", "halt")]

def bucket(r):
    r = str(r or "").lower()
    return next((k for k, p in PAT if p in r), "other")

def et(c):
    return pd.to_datetime(c.astype(str), utc=True, errors="coerce", format="mixed").dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d %H:%M:%S")

def one(a):
    from mcf.config import load_config
    from mcf.costs import cost_r_lr8
    con = sqlite3.connect(f"file:{TREE}/{a}/journal.db?mode=ro", uri=True)
    t = pd.read_sql("SELECT * FROM trades WHERE run_id=1 AND exit_time IS NOT NULL AND date>=? AND date<=?", con, params=(FIRST, LAST + "z"))
    s = pd.read_sql("SELECT id, day, ts, symbol, strategy, side, status, reason, ref_price FROM signals WHERE run_id=1", con)
    con.close()
    t["date"] = t["date"].astype(str).str[:10]; t = t[t.date <= LAST].reset_index(drop=True)
    t["r"] = cost_r_lr8(t, load_config()).astype(float)
    t["raw_entry"] = t.entry_time.astype(str).str[:16]
    t["entry_time"], t["exit_time"] = et(t.entry_time), et(t.exit_time)
    t["account"] = a
    s["day"] = s["day"].astype(str).str[:10]; s = s[(s.day >= FIRST) & (s.day <= LAST)].copy()
    s["bucket"] = [st if st != "skipped" else bucket(r) for st, r in zip(s.status, s.reason)]
    s["ts"] = et(s.ts); s["account"] = a
    seats = []
    for n in sorted(os.listdir(f"{TREE}/{a}/setups")):
        d = n[:10]
        if not FIRST <= d <= LAST: continue
        j = json.load(open(f"{TREE}/{a}/setups/{n}"))
        rot = j.get("rotation") or {}
        b = set(rot.get("benched") or []) | set((rot.get("footrace") or {}).get("benched") or [])
        for v in (rot.get("family_benched") or {}).values(): b |= set(v if isinstance(v, list) else [])
        seats += [(d, a, k, int(k in b)) for k, v in (j.get("strategies") or {}).items() if v.get("enabled")]
    return t, s, seats

if __name__ == "__main__":
    from mcf.research.shadow_calib import family_of
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(one, ACCTS))
    t = pd.concat([r[0] for r in res], ignore_index=True)
    nan = int(t.r.isna().sum()); t = t[t.r.notna()]
    k = t.strategy + "|" + t.symbol + "|" + t.date + "|" + t.raw_entry
    dup = int(k.duplicated().sum()); t = t[~k.duplicated()].rename(columns={"strategy": "setup"})
    t["family"] = t.setup.map(family_of)
    t[["account", "setup", "family", "side", "date", "symbol", "entry_time", "exit_time", "exit_reason", "r", "mae_r", "mfe_r"]].round(4).to_csv(f"{OUT}/trades.csv.gz", index=False)
    s = pd.concat([r[1] for r in res], ignore_index=True).rename(columns={"strategy": "setup", "day": "date"})
    s[s.date >= "2026-12-02"].drop(columns=["id"]).to_csv(f"{OUT}/signals_arena.csv.gz", index=False)
    seats = pd.DataFrame(sum((r[2] for r in res), []), columns=["date", "account", "setup", "benched"])
    seats = seats[seats.benched == 0].drop(columns="benched").assign(seated=1)
    g = t.groupby(["setup", "date", "account"]).agg(trades=("r", "size"), r=("r", "sum")).reset_index()
    p = s.pivot_table(index=["setup", "date", "account"], columns="bucket", values="symbol", aggfunc="size", fill_value=0)
    p.columns = ["sig_" + c for c in p.columns]; p["signals"] = p.sum(axis=1)
    b = seats.merge(g, how="outer", on=["setup", "date", "account"])
    b["seat_inferred"] = b.seated.isna().astype(int); b["seated"] = 1
    b = b.merge(p.reset_index(), how="left", on=["setup", "date", "account"])
    for c in b.columns:
        if c.startswith("sig") or c == "trades": b[c] = b[c].fillna(0).astype(int)
    b["r"] = b.r.fillna(0).round(4); b["active"] = (b.trades > 0).astype(int)
    b["family"] = b.setup.map(family_of); b["arena"] = (b.date >= "2026-12-02").astype(int)
    b.sort_values(["date", "account", "setup"]).to_csv(f"{OUT}/setup_sessions.csv.gz", index=False)
    print(dict(nan=nan, dup=dup, trades=len(t), rows=len(b), sessions=b.date.nunique(), inferred=int(b.seat_inferred.sum())))
