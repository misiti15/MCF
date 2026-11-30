"""LOCKIN-1130 live extract (read-only git show of the data branches; no API calls):
- journals: run 1 closed lots since 10-23 with LR8 R after costs (mcf.costs.cost_r_lr8), gross R, ET entry/exit minutes;
- polls: the runner's ~1-minute marks per account-day (realised rr + open ur, after costs from 11-12; before that the open
  marks carry no cost), net / gross $ exposure, long / short lot counts, SPY / QQQ / IWM % change on the day, and every
  open lot's mark (symbol, setup, side, entry, last, ur).
Accounts: Primary, On Deck (testing), Testing A (testing2), Testing B (explore1), Testing C (livelab), Testing D/E/F.
Graveyard and Gen are not extracted (no Graveyard stats in owner-facing text; Gen is not in the brief).
Usage: python extract_live.py OUT. Educational only - not financial advice."""
import gzip, json, os, sqlite3, subprocess, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
from mcf.config import load_config
from mcf.costs import cost_r_lr8

OUT = sys.argv[1]; GIT = "/home/user/MCF"
AC = {"primary": ("Primary", "mcf-data"), "testing": ("On Deck", "mcf-data-testing"), "testing2": ("Testing A", "mcf-data-testing2"),
      "explore1": ("Testing B", "mcf-data-explore1"), "livelab": ("Testing C", "mcf-data-livelab"),
      "testingd": ("Testing D", "mcf-data-testingd"), "testinge": ("Testing E", "mcf-data-testinge"),
      "testingf": ("Testing F", "mcf-data-testingf")}
git = lambda *a: subprocess.run(["git", "-C", GIT, *a], capture_output=True).stdout


def journal(a):
    br = AC[a][1]; fn = f"{OUT}/j_{a}.db"
    open(fn, "wb").write(git("show", f"origin/{br}:journal.db"))
    con = sqlite3.connect(fn)
    x = pd.read_sql("SELECT id, strategy, symbol, side, date, entry_time, exit_time, entry, stop, target, exit, exit_reason, meta, "
                    "shares, pnl, pnl_adj, r_multiple, mfe_r, mae_r FROM trades WHERE run_id=1 AND exit_time IS NOT NULL", con)
    con.close(); os.remove(fn)
    x["date"] = x.date.astype(str).str[:10]; x = x[x.date >= "2026-10-23"].reset_index(drop=True)
    x["r"] = cost_r_lr8(x, load_config()).astype(float)
    risk = (x.entry - x.stop).abs() * x.shares.abs()
    x["risk_usd"] = risk
    x["gross_r"] = np.where(risk > 0, x.pnl / risk, np.nan)
    et = pd.to_datetime(x.entry_time, utc=True, format="mixed").dt.tz_convert("America/New_York")
    xt = pd.to_datetime(x.exit_time, utc=True, format="mixed").dt.tz_convert("America/New_York")
    x["em"] = et.dt.hour * 60 + et.dt.minute + et.dt.second / 60
    x["xm"] = xt.dt.hour * 60 + xt.dt.minute + xt.dt.second / 60
    x["acct"] = a
    return x.drop(columns=["meta"])


def polls(a):
    br = AC[a][1]
    days = [p.split("/")[-1] for p in git("ls-tree", "--name-only", f"origin/{br}", "polls/").decode().split()]
    P, L = [], []
    for d in days:
        if d < "2026-10-23":
            continue
        for n in sorted(git("ls-tree", "--name-only", f"origin/{br}", f"polls/{d}/").decode().split()):
            try:
                txt = gzip.decompress(git("show", f"origin/{br}:{n}")).decode()
            except Exception:
                continue
            for line in txt.splitlines():
                try:
                    j = json.loads(line)
                except Exception:
                    continue
                m = j.get("mtm")
                if not m or "rr" not in m:
                    continue
                t = j["t"]; tm = int(t[:2]) * 60 + int(t[3:5]) + int(t[6:8]) / 60
                ix = m.get("idx") or {}
                P.append((a, d, tm, m["rr"], m["ur"], m.get("net", 0), m.get("gross", 0), m.get("nl", 0), m.get("ns", 0),
                          (ix.get("SPY") or [np.nan, np.nan])[1], (ix.get("QQQ") or [np.nan, np.nan])[1],
                          (ix.get("SPY") or [np.nan, np.nan])[0]))
                for p in m.get("pos", []):
                    L.append((a, d, tm, p[0], p[1], p[2], p[3], p[4], p[5], p[6] if len(p) > 6 else 1.0))
    P = pd.DataFrame(P, columns=["acct", "date", "tm", "rr", "ur", "net", "gross", "nl", "ns", "spy", "qqq", "spy_px"])
    L = pd.DataFrame(L, columns=["acct", "date", "tm", "symbol", "strategy", "side", "entry", "last", "ur", "w"])
    P.to_parquet(f"{OUT}/polls_{a}.parquet", index=False); L.to_parquet(f"{OUT}/pos_{a}.parquet", index=False)
    return a, len(P), len(L)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with Pool(3) as p:
        J = pd.concat(p.map(journal, list(AC)), ignore_index=True)
    J.to_parquet(f"{OUT}/journals.parquet", index=False)
    print(J.groupby("acct").agg(n=("r", "size"), R=("r", "sum"), days=("date", "nunique")).round(1).to_string(), flush=True)
    with Pool(3) as p:
        for res in p.imap_unordered(polls, list(AC)):
            print(res, flush=True)
