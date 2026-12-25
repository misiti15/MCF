"""A9 signal funnel: one row per opportunity (setup x symbol x side x date), all accounts, 2026-12-02..12-24.

Source: Live journals only (run 1 signals + trades) and the runner's recorded quotes. Runs 2 (What-if) and 3 (Shadow) are
never read. No R is computed for blocked rows. Educational only - not financial advice.
Run: PYTHONPATH=/home/user/MCF python build_opps.py [state tree root]"""
import glob
import gzip
import json
import os
import sqlite3
import sys

import numpy as np
import pandas as pd

from mcf.config import load_config
from mcf.costs import cost_r_lr8
from mcf.research.shadow_calib import family_of

T = sys.argv[1] if len(sys.argv) > 1 else \
    "/tmp/claude-0/-home-user-MCF/b03ec55f-b97e-5313-87fe-06ca5bec3d9b/scratchpad/tree"
OUT = os.path.dirname(os.path.abspath(__file__))
ACCTS = {"primary": "Testing H", "testing": "Testing G", "testing2": "Testing A", "explore1": "Testing B",
         "livelab": "Testing C", "testingd": "Testing D", "testinge": "Testing E", "testingf": "Testing F",
         "gen": "Setup Generator", "graveyard": "Graveyard"}
D0, D1 = "2026-12-02", "2026-12-24"
KEY = ["arena", "strategy", "symbol", "side", "day"]

# (reason prefix, gate, sub-gate); first match wins
GATES = [("spread is", "SPREAD-STOP", "spread_stop"), ("spread ", "SPREAD", "spread"), ("cost filter", "COST", "cost"),
         ("setup daily loss limit (open)", "DAILY-STOP", "daily_stop_open"),
         ("setup daily loss limit", "DAILY-STOP", "daily_stop_closed"), ("burst brake", "BURST", "burst"),
         ("not shortable", "BORROW", "borrow"), ("opposite side held", "HELD", "opposite"),
         ("lot cap", "HELD", "lot_cap"), ("max lots per symbol", "HELD", "setup_lot_cap"), ("twin held", "HELD", "twin"),
         ("already in symbol", "HELD", "already_in"), ("max positions for this setup", "HELD", "max_positions"),
         ("max concurrent", "HELD", "max_concurrent"), ("halted", "HALTED", "halted"),
         ("daily loss limit", "HALTED", "account_daily_loss"), ("size < 1", "SIZE", "size"),
         ("missed", "MISSED", "missed"), ("crosscheck", "XCHECK", "crosscheck"), ("no quote", "XCHECK", "no_quote"),
         ("no two-sided", "XCHECK", "no_quote"), ("position mismatch", "XCHECK", "mismatch"),
         ("price already through", "PASSED", "through_at_ref"), ("target passed", "PASSED", "target_at_quote"),
         ("stop passed", "PASSED", "stop_at_quote"), ("price below minimum", "MIN-PRICE", "min_price")]


def gate_of(status, reason):
    if status == "submitted":
        return "TAKEN", "taken"
    if status == "rejected":
        return "REJECTED", "rejected"
    for p, g, sub in GATES:
        if str(reason).startswith(p):
            return g, sub
    return "UNMAPPED", str(reason)[:40]


def load():
    S, R, Q = [], [], []
    for a in ACCTS:
        c = sqlite3.connect(f"file:{T}/{a}/journal.db?mode=ro", uri=True)
        s = pd.read_sql("select * from signals where run_id=1 and day between ? and ?", c, params=(D0, D1))
        t = pd.read_sql("select * from trades where run_id=1 and date between ? and ?", c, params=(D0, D1))
        c.close()
        s["account"], t["account"] = a, a
        S.append(s)
        R.append(t)
        for f in glob.glob(f"{T}/{a}/quotes/*/*.jsonl.gz"):
            if not D0 <= f.split("/")[-2] <= D1:
                continue
            with gzip.open(f, "rt") as h:
                for ln in h:
                    q = json.loads(ln)
                    Q.append((a, q["t"], q["sym"], q["strat"], q["side"], q["status"], q.get("bid"), q.get("ask"), q.get("qts")))
    q = pd.DataFrame(Q, columns=["account", "ts", "symbol", "strategy", "side", "status", "q_bid", "q_ask", "quote_ts"])
    return pd.concat(S, ignore_index=True), pd.concat(R, ignore_index=True), q


def main():
    cfg = load_config()
    s, t, q = load()
    rec = {"source": "Live journals, run 1", "raw_rows": len(s), "raw_status": s.status.value_counts().to_dict(),
           "sessions": int(s.day.nunique()), "quote_records": len(q)}

    info = [json.loads(x) if x else {} for x in s["info"]]
    for k in ("bid", "ask", "spread_bps", "bar_time"):
        s[k] = [i.get(k) for i in info]
    for k in ("bid", "ask", "spread_bps"):
        s[k] = pd.to_numeric(s[k])
    g = [gate_of(a, b) for a, b in zip(s.status, s.reason)]
    s["gate"], s["gate_sub"] = [x[0] for x in g], [x[1] for x in g]
    s["arena"] = s.account != "graveyard"

    # quote log joined on its exact decision key: adds the quote's own timestamp and checks the journal's bid / ask
    jk = ["account", "ts", "symbol", "strategy", "side", "status"]
    rec["quote_key_duplicates"] = int(q.duplicated(jk).sum())
    n = len(s)
    s = s.merge(q.drop_duplicates(jk), on=jk, how="left", indicator=True)
    assert len(s) == n
    rec["rows_with_quote_record"] = int((s._merge == "both").sum())
    b = s.bid.notna() & s.q_bid.notna()
    rec["bid_ask_rows_journal"] = int(s.bid.notna().sum())
    rec["bid_ask_rows_quote_log"] = int(s.q_bid.notna().sum())
    rec["bid_ask_disagree"] = int(((s.bid - s.q_bid).abs() > 1e-6)[b].sum() + ((s.ask - s.q_ask).abs() > 1e-6)[b].sum())

    # Live trades: R after costs, joined by broker order id
    t["live_r"] = cost_r_lr8(t, cfg)
    rec["trades"] = len(t)
    rec["trade_order_id_duplicates"] = int(t.broker_order_id.duplicated().sum())
    rec["trades_without_signal"] = int((~t.broker_order_id.isin(s.broker_order_id.dropna())).sum())
    tt = t.rename(columns={"entry": "live_entry", "exit": "live_exit", "stop": "trade_stop"})[
        ["account", "broker_order_id", "live_entry", "trade_stop", "entry_time", "exit_time", "live_exit", "exit_reason",
         "shares", "pnl_adj", "live_r"]]
    s = s.merge(tt, on=["account", "broker_order_id"], how="left")
    assert len(s) == n
    s["live_r_ref"] = s.pnl_adj / ((s.ref_price - s.stop).abs() * s.shares)      # AMENDMENTS 8: |ref - stop| basis
    s.loc[~np.isfinite(s.live_r_ref), "live_r_ref"] = np.nan
    tk = s.gate == "TAKEN"
    rec["submitted_rows"] = int(tk.sum())
    rec["submitted_matched_to_trade"] = int((tk & s.live_r.notna()).sum())
    rec["trade_stop_differs_from_signal_stop"] = int((tk & ((s.trade_stop - s.stop).abs() > 1e-4)).sum())

    # one row per opportunity
    s["t"] = pd.to_datetime(s.ts, utc=True)
    s = s.sort_values(["t", "account", "id"], kind="stable").reset_index(drop=True)
    s["taken"] = s.gate == "TAKEN"
    gb = s.groupby(KEY, sort=False)
    s["opp"] = gb.ngroup()
    s["rank"] = gb.cumcount()
    s["fills_before"] = gb.taken.cumsum() - s.taken.astype(int)
    s["n_rows"], s["n_fills"] = gb.taken.transform("size"), gb.taken.transform("sum")
    s["n_accounts"] = gb.account.transform("nunique")
    first = s[s["rank"] == 0].set_index("opp")
    # the row that represents it: the first fill if taken, else the first row
    rep = s[(s.taken & (s.fills_before == 0)) | ((s.n_fills == 0) & (s["rank"] == 0))].set_index("opp").sort_index()
    assert rep.index.is_unique and len(rep) == len(first) == s.opp.nunique()
    after = s[~s.taken & (s.fills_before > 0)]
    before = s[~s.taken & (s.fills_before == 0) & (s.n_fills > 0)]

    def cnt(x):
        return x.groupby("opp").gate.agg(lambda v: "|".join(f"{k}:{c}" for k, c in v.value_counts().items()))
    o = rep.assign(
        delayed=(rep.n_fills > 0) & ~first.taken, gates_before_fill=cnt(before), gates_after_fill=cnt(after),
        first_gate=first.gate, first_gate_sub=first.gate_sub, first_ts_et=first.ts, first_ref_price=first.ref_price,
        first_stop=first.stop, first_target=first.target)
    o = o.sort_values(["day", "t", "account", "id"]).reset_index()
    o["family"] = o.strategy.map(family_of)
    o["opp_id"] = o.day + "|" + np.where(o.arena, "arena", "gy") + "|" + o.strategy + "|" + o.symbol + "|" \
        + np.where(o.side > 0, "L", "S")
    o["account_name"] = o.account.map(ACCTS)
    for c in ("entry_time", "exit_time"):
        o[c] = pd.to_datetime(o[c], utc=True, format="ISO8601").dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%dT%H:%M:%S%z")
    c = cfg["costs"]
    one = c["slippage_per_share"] + o.ref_price * c["slippage_bps"] / 1e4
    risk = (o.ref_price - o.stop).abs()
    o["stop_cost_r"] = ((2 * one + c["stop_slippage_per_share"]) / risk.where(risk > 0)).round(4)   # the COST gate's formula
    o["live_r"], o["live_r_ref"], o["pnl_adj"] = o.live_r.round(5), o.live_r_ref.round(5), o.pnl_adj.round(4)
    o["r_partial_pack"] = o.day.isin(["2026-12-02", "2026-12-15"])
    o["reason"] = np.where(o.gate == "TAKEN", "ok", o.reason)
    o = o.rename(columns={"day": "date", "strategy": "setup", "ts": "ts_et", "id": "signal_id"})
    cols = ["opp_id", "date", "account", "account_name", "setup", "family", "symbol", "side", "arena", "ts_et", "ref_price",
            "stop", "target", "entry_type", "entry_price", "bar_time", "gate", "gate_sub", "reason", "delayed", "n_rows",
            "n_fills", "n_accounts", "bid", "ask", "spread_bps", "quote_ts", "stop_cost_r", "live_r", "live_r_ref",
            "pnl_adj", "live_entry", "entry_time", "exit_time", "live_exit", "exit_reason", "shares", "first_gate",
            "first_gate_sub", "first_ts_et", "first_ref_price", "first_stop", "first_target", "gates_before_fill",
            "gates_after_fill", "signal_id", "broker_order_id", "r_partial_pack"]
    o = o[cols]
    o.to_csv(f"{OUT}/opps.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})

    # checks and reconciliation
    bl = o.gate != "TAKEN"
    assert o.opp_id.is_unique and o.loc[bl, ["live_r", "live_r_ref", "pnl_adj"]].isna().all().all()
    assert o.n_rows.sum() == len(s) and o.n_fills.sum() == rec["submitted_rows"]
    s["use"] = np.select([s.taken & (s.fills_before == 0), s.taken, s.fills_before > 0, s.n_fills > 0, s["rank"] == 0],
                         ["opp_taken", "extra_fill", "blocked_after_own_fill", "blocked_before_own_fill", "opp_blocked"],
                         "repeat_block")
    rec["accounts"] = {}
    for lab, a in (("arena", True), ("graveyard", False)):
        x = s[s.arena == a]
        tab = x.pivot_table(index=["gate", "gate_sub"], columns="use", values="id", aggfunc="size", fill_value=0)
        tab["raw_rows"] = tab.sum(axis=1)
        opp = o[o.arena == a].groupby(["gate", "gate_sub"]).size().reindex(tab.index, fill_value=0)
        got = tab.get("opp_taken", 0) + tab.get("opp_blocked", 0)
        assert (opp == got).all() and tab.raw_rows.sum() == len(x)
        print(f"\n== {lab}: raw rows by use ==\n{tab.sort_values('raw_rows', ascending=False).to_string()}")
        z = o[o.arena == a]
        rec["accounts"][lab] = {
            "raw_rows": len(x), "opportunities": len(z), "taken": int((z.gate == "TAKEN").sum()),
            "delayed": int(z.delayed.sum()), "delayed_by_first_gate": z[z.delayed].first_gate.value_counts().to_dict(),
            "opps_by_gate": z.gate.value_counts().to_dict(), "taken_with_live_r": int(z.live_r.notna().sum()),
            "taken_with_live_r_ref": int(z.live_r_ref.notna().sum()), "quoted_share_by_gate":
            z.groupby("gate").bid.apply(lambda v: round(float(v.notna().mean()), 3)).to_dict(),
            "rows": {f"{i[0]}/{i[1]}": {k: int(v) for k, v in r.items()} for i, r in tab.iterrows()},
            "taken_live_r_mean": round(float(z.live_r.mean()), 4), "taken_live_r_ref_mean": round(float(z.live_r_ref.mean()), 4)}
    own = {(r.account, r.id): r.stop_cost_r for r in
           s.assign(stop_cost_r=[json.loads(x).get("stop_cost_r") if x else None for x in s["info"]]).itertuples()}
    j = pd.to_numeric(pd.Series([own[k] for k in zip(o.account, o.signal_id)]))
    d = (j - o.stop_cost_r).abs()
    rec["stop_cost_r_vs_journal"] = {"compared": int(d.notna().sum()), "max_abs_diff": round(float(d.max()), 4),
                                     "over_0.001": int((d > 0.001).sum())}
    rec["opps_in_more_than_one_account"] = int((o.n_accounts > 1).sum())
    rec["unmapped_rows"] = int((s.gate == "UNMAPPED").sum())
    rec["zero_risk_opps"] = int(((o.ref_price - o.stop).abs() <= 0).sum())
    rec["ts_offsets"] = s.ts.str[-6:].value_counts().to_dict()
    rec["bar_time_missing"] = int(o.bar_time.isna().sum())
    rec["setup_symbol_date_both_sides"] = int((o.groupby(["arena", "setup", "symbol", "date"]).side.nunique() > 1).sum())
    json.dump(rec, open(f"{OUT}/reconcile.json", "w"), indent=1, default=str)
    print(json.dumps({k: v for k, v in rec.items() if k != "accounts"}, indent=1))
    for k, v in rec["accounts"].items():
        print(k, {a: b for a, b in v.items() if a != "rows"})
    print(o.groupby(["arena", "date"]).agg(n=("gate", "size"), taken=("live_r", "count")).unstack(0).to_string())


if __name__ == "__main__":
    main()
