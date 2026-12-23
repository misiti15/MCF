"""Build the accel ground-truth tables from the downloaded live journals (read-only). Educational only - not financial advice.
Run: cd <truth> && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=_code python3 build.py"""
import json, re, sqlite3, sys
import numpy as np, pandas as pd
from mcf.config import load_config
from mcf.costs import cost_r_lr8
from mcf.research.shadow_calib import family_of

PRIM = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/prim"
OUT = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth"
LAST = "2026-12-21"   # live window 10-06..12-21; 12-22 rows (partial session) dropped
ACCTS = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard"]
FILE = {a: f"{PRIM}/mcf-data-{a}.db" for a in ACCTS}
FILE["primary"] = f"{PRIM}/journal.db"
cfg = load_config()


def side_of(name, side=None):
    n = str(name).lower()
    if re.search(r"(^|-)short($|-)", n) or "_short" in n:
        return "short"
    if re.search(r"(^|-)long($|-)", n) or "_long" in n:
        return "long"
    if side is not None and not pd.isna(side):
        return "long" if int(side) > 0 else "short"
    return "both"


def et(col):
    """Journal timestamps mix UTC (+00:00) and ET (-05:00) strings: normalise to naive ET 'YYYY-MM-DD HH:MM:SS'."""
    x = pd.to_datetime(col.astype(str), utc=True, errors="coerce", format="mixed")
    return x.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d %H:%M:%S")


def reason_bucket(r):
    r = str(r or "")
    for k, pat in [("cost_filter", "cost filter"), ("spread", "spread"), ("not_shortable", "shortable"),
                   ("halted", "halted"), ("burst_brake", "burst brake"), ("setup_daily_loss", "setup daily loss"),
                   ("already_in_symbol", "already in symbol"), ("max_positions_setup", "max positions"),
                   ("lot_cap", "lot cap"), ("opposite_side", "opposite side"), ("liquidity_cap", "liquidity cap"),
                   ("twin", "twin"), ("slots", "slot"), ("buying_power", "buying power"), ("passed", "passed"),
                   ("quote", "quote"), ("shock", "shock"), ("halt", "halt")]:
        if pat in r.lower():
            return k
    return "other"


tr, wi, sh, sg, ss = [], [], [], [], []
q_tr = ("SELECT run_id, strategy, symbol, side, date, signal_time, entry_time, exit_time, entry, stop, target, exit, exit_reason, "
        "meta, shares, pnl, pnl_adj, r_multiple, mae_r, mfe_r FROM trades WHERE run_id IN (1,3) AND exit_time IS NOT NULL")
for a in ACCTS:
    con = sqlite3.connect(f"file:{FILE[a]}?mode=ro", uri=True)
    x = pd.read_sql(q_tr, con)
    w = pd.read_sql("SELECT strategy, symbol, side, date, signal_time, entry_time, exit_reason, r_multiple, mae_r, mfe_r, meta "
                    "FROM trades WHERE run_id=2", con)
    s = pd.read_sql("SELECT run_id, day, strategy, symbol, status, reason FROM signals", con)
    con.close()
    for d in (x, w, s):
        d["account"] = a
    tr.append(x[x.run_id == 1]); sh.append(x[x.run_id == 3]); wi.append(w); sg.append(s)

# ---------------------------------------------------------------- live trades (run 1), LR8 basis, cross-account dedupe
t = pd.concat(tr, ignore_index=True)
t["date"] = t["date"].astype(str).str[:10]
t = t[(t.date >= "2026-10-06") & (t.date <= LAST)].reset_index(drop=True)
t["r"] = cost_r_lr8(t, cfg).astype(float)
n_nan = int(t["r"].isna().sum())
t = t[t["r"].notna()]
t["k"] = t["strategy"] + "|" + t["symbol"] + "|" + t["date"] + "|" + t["entry_time"].astype(str).str[:16]
n_before = len(t)
t["acct_order"] = t["account"].map({a: i for i, a in enumerate(ACCTS)})
t = t.sort_values(["acct_order", "date", "entry_time"], kind="mergesort").drop_duplicates("k").reset_index(drop=True)
n_dup = n_before - len(t)
t["setup"] = t["strategy"]
t["family"] = t["setup"].map(family_of)
t["side_name"] = [side_of(s, v) for s, v in zip(t.setup, t.side)]
t["entry_time"] = et(t["entry_time"])
t["exit_time"] = et(t["exit_time"])
t["risk_usd"] = (t.entry - t.stop).abs() * t.shares.abs()
trades = t[["account", "setup", "family", "side_name", "date", "symbol", "entry_time", "exit_time", "exit_reason", "r",
            "r_multiple", "mae_r", "mfe_r", "pnl_adj", "risk_usd"]].rename(columns={"side_name": "side", "r_multiple": "r_gross"})
trades = trades.sort_values(["date", "entry_time", "setup"]).reset_index(drop=True)
for c in ("r", "r_gross", "mae_r", "mfe_r"):
    trades[c] = trades[c].round(4)
trades["pnl_adj"] = trades["pnl_adj"].round(2); trades["risk_usd"] = trades["risk_usd"].round(2)
trades.to_csv(f"{OUT}/trades.csv", index=False)

# ---------------------------------------------------------------- signals per setup/session/account (live run 1)
s = pd.concat(sg, ignore_index=True)
s["day"] = s["day"].astype(str).str[:10]
s = s[(s.day >= "2026-10-06") & (s.day <= LAST)]
s1 = s[s.run_id == 1].copy()
s1["bucket"] = np.where(s1.status == "skipped", s1.reason.map(reason_bucket), s1.status)
sig = s1.pivot_table(index=["strategy", "day", "account"], columns="bucket", values="symbol", aggfunc="size", fill_value=0)
sig.columns = [f"sig_{c}" for c in sig.columns]
sig = sig.reset_index().rename(columns={"strategy": "setup", "day": "date"})
skc = [c for c in sig.columns if c.startswith("sig_") and c not in ("sig_submitted", "sig_rejected")]
sig["sig_skipped"] = sig[skc].sum(axis=1)
sig["signals"] = sig[[c for c in sig.columns if c.startswith("sig_") and c != "sig_skipped"]].sum(axis=1)

# ---------------------------------------------------------------- seats (setups/<date>.json, enabled)
seats = pd.read_csv(f"{OUT}/seats.csv")
seats = seats[seats.seated == 1][["date", "account", "setup"]]

# ---------------------------------------------------------------- per setup x session x account table
g = trades.groupby(["setup", "date", "account"]).agg(trades=("r", "size"), r=("r", "sum"), r_gross=("r_gross", "sum")).reset_index()
base = seats.assign(seated=1).merge(g, on=["setup", "date", "account"], how="outer")
base = base.merge(sig, on=["setup", "date", "account"], how="left")
base["seated"] = base["seated"].fillna(0).astype(int)
base["seat_inferred"] = ((base.seated == 0) & (base.trades.fillna(0) > 0)).astype(int)
base.loc[base.seat_inferred == 1, "seated"] = 1
for c in [c for c in base.columns if c.startswith("sig_") or c in ("signals", "trades")]:
    base[c] = base[c].fillna(0).astype(int)
base["r"] = base["r"].fillna(0.0).round(4); base["r_gross"] = base["r_gross"].fillna(0.0).round(4)
base["family"] = base["setup"].map(family_of)
side_map = trades.groupby("setup")["side"].agg(lambda v: v.mode().iat[0] if len(set(v)) == 1 else "both")
base["side"] = base["setup"].map(side_map)
base.loc[base.side.isna(), "side"] = base.loc[base.side.isna(), "setup"].map(side_of)
base["active"] = (base.trades > 0).astype(int)
# best-day flags on the per-setup (all accounts) daily total
day = base.groupby(["setup", "date"])["r"].sum().reset_index()
day = day.merge(base.groupby(["setup", "date"])["trades"].sum().reset_index(), on=["setup", "date"])
act = day[day.trades > 0].copy()
act["rank_r"] = act.groupby("setup")["r"].rank(ascending=False, method="first")
base = base.merge(act[["setup", "date", "rank_r"]], on=["setup", "date"], how="left")
base["best_day"] = (base.rank_r == 1).astype(int)
base["top2_day"] = (base.rank_r <= 2).astype(int)
base["arena"] = (base.date >= "2026-12-02").astype(int)
lead = ["setup", "account", "family", "side", "date", "arena", "seated", "seat_inferred", "active", "trades", "r", "r_gross",
        "best_day", "top2_day", "signals", "sig_submitted", "sig_rejected", "sig_skipped"]
rest = sorted(c for c in base.columns if c.startswith("sig_") and c not in lead)
base = base[lead + rest].sort_values(["date", "account", "setup"]).reset_index(drop=True)
base.to_csv(f"{OUT}/setup_sessions.csv", index=False)

# ---------------------------------------------------------------- what-if (run 2) and shadow (run 3)
w = pd.concat(wi, ignore_index=True)
w["date"] = w["date"].astype(str).str[:10]
w = w[(w.date >= "2026-10-06") & (w.date <= LAST)].copy()
w["why"] = w["meta"].astype(str).str.extract(r"why=([^;]*)")[0]
w["skip_bucket"] = w["why"].map(reason_bucket)
w = w.rename(columns={"strategy": "setup", "r_multiple": "r_whatif_gross"})
w["family"] = w.setup.map(family_of)
w["entry_time"] = et(w["entry_time"])
w[["account", "setup", "family", "date", "symbol", "side", "entry_time", "exit_reason", "skip_bucket", "r_whatif_gross",
   "mae_r", "mfe_r"]].round(4).to_csv(f"{OUT}/whatif_trades.csv", index=False)

h = pd.concat(sh, ignore_index=True)
h["date"] = h["date"].astype(str).str[:10]
h = h[(h.date >= "2026-10-06") & (h.date <= LAST)].reset_index(drop=True)
risk = (h.entry - h.stop).abs() * h.shares.abs()
h["r_shadow"] = np.where(risk > 0, h.pnl_adj / risk, h.r_multiple)
h["mode"] = h["meta"].astype(str).str.extract(r"mode=([a-z_]+)")[0]
h = h.rename(columns={"strategy": "setup"})
h["family"] = h.setup.map(family_of)
h["entry_time"] = et(h["entry_time"])
h[["account", "setup", "family", "date", "symbol", "side", "entry_time", "exit_reason", "mode", "r_shadow", "mae_r",
   "mfe_r"]].round(4).to_csv(f"{OUT}/shadow_trades.csv", index=False)
s3 = s[s.run_id == 3]
shs = s3.groupby(["strategy", "day", "account"]).agg(
    shadow_session=("status", lambda v: int((v == "shadow_session").any())),
    shadow_entered=("status", lambda v: int((v == "shadow_entered").sum())),
    shadow_skipped=("status", lambda v: int((v == "shadow_skipped").sum()))).reset_index()
shs = shs.rename(columns={"strategy": "setup", "day": "date"})
hr = h.groupby(["setup", "date", "account", "mode"]).agg(shadow_trades=("r_shadow", "size"), shadow_r=("r_shadow", "sum")).reset_index()
shs = shs.merge(hr, on=["setup", "date", "account"], how="outer").fillna({"shadow_trades": 0, "shadow_r": 0.0})
shs.round(4).to_csv(f"{OUT}/shadow_sessions.csv", index=False)

json.dump({"live_rows_r_nan_dropped": n_nan, "cross_account_duplicates_dropped": n_dup, "live_trades": len(trades),
           "whatif_rows": len(w), "shadow_rows": len(h), "setup_session_rows": len(base)}, open(f"{OUT}/build_log.json", "w"), indent=1)
print(open(f"{OUT}/build_log.json").read())
