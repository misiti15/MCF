"""GW10 step 1: closed Live lots (run 1) of the 9 non-Graveyard journals, 12-02..12-31, LR8 R, entry-time quotes from
signals.info. Usage: cd /home/user/MCF && python <this> <journal dir> <out.parquet>. Educational only - not financial advice."""
import json, sqlite3, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, ".")
from mcf.config import load_config  # noqa: E402
from mcf.costs import cost_r_lr8  # noqa: E402
from mcf.research.shadow_calib import BRANCHES  # noqa: E402

D, OUT = Path(sys.argv[1]), sys.argv[2]
cfg, parts = load_config(), []
for acct, br in BRANCHES.items():
    if acct == "graveyard":
        continue
    p = D / ("j.db" if br == "mcf-data" else "j-" + br.replace("mcf-data-", "") + ".db")
    con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    x = pd.read_sql("SELECT t.id, strategy, symbol, side, date, signal_time, entry_time, exit_time, entry, stop, target, exit, "
                    "exit_reason, meta, shares, pnl, pnl_adj, r_multiple, mae_r, mfe_r, slip_bps, broker_order_id FROM trades t "
                    "JOIN runs r ON r.id = t.run_id WHERE t.run_id = 1 AND r.kind = 'paper' AND exit_time IS NOT NULL "
                    "AND t.date >= '2026-12-01'", con)
    s = pd.read_sql("SELECT broker_order_id, ts AS sig_ts, ref_price, stop AS sig_stop, target AS sig_target, info AS sig_info "
                    "FROM signals WHERE run_id = 1 AND status = 'submitted' AND day >= '2026-12-01' "
                    "AND broker_order_id IS NOT NULL", con)
    con.close()
    s = s.drop_duplicates("broker_order_id")
    x = x.merge(s, on="broker_order_id", how="left")
    x["acct"] = acct
    parts.append(x)
T = pd.concat(parts, ignore_index=True)
T["et"] = pd.to_datetime(T["entry_time"], utc=True, format="mixed").dt.tz_convert("America/New_York")
T["xt"] = pd.to_datetime(T["exit_time"], utc=True, format="mixed").dt.tz_convert("America/New_York")
T["date"] = T["et"].dt.strftime("%Y-%m-%d")
T = T[(T.date >= "2026-12-02") & (T.date <= "2026-12-31")].copy()
T["r"] = cost_r_lr8(T, cfg).astype(float)
for k in ("bid", "ask", "spread_bps", "stop_cost_r"):
    T["q_" + k] = T.sig_info.map(lambda v: (json.loads(v) if isinstance(v, str) and v.startswith("{") else {}).get(k))
T["k"] = T.strategy + "|" + T.symbol + "|" + T.date + "|" + T.et.dt.strftime("%H:%M")
T = T.drop(columns=["meta", "sig_info"])
T.to_parquet(OUT)
print("lots", len(T), T.groupby("acct").size().to_dict(), "R", round(T.r.sum(), 1), "sig join", T.sig_ts.notna().mean().round(3))
