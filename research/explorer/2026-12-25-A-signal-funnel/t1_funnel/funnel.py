"""A9 track T1: the signal-to-fill funnel. Counts only, no R. Live (journal run 1), 2026-12-02..12-24.
Reads build/opps.csv.gz; writes funnel.csv, results.json, ../charts/funnel.png. Educational only - not financial advice.
Run: PYTHONPATH=/home/user/MCF python funnel.py   (after recount.py, whose totals it checks against)"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

H = os.path.dirname(os.path.abspath(__file__))
# (step, gate, gate_sub list) in code order: runner loop, runner._enter, risk.check, runner._realism, size, broker
STEPS = [("MISSED", ["missed"]), ("MISMATCH", ["mismatch"]), ("BURST", ["burst"]), ("BORROW", ["borrow"]),
         ("HALTED", ["halted"]), ("MIN-PRICE", ["min_price"]), ("ACCOUNT-LOSS", ["account_daily_loss"]),
         ("DAILY-STOP", ["daily_stop_open", "daily_stop_closed"]), ("HELD", ["max_positions", "opposite", "lot_cap"]),
         ("PASSED-REF", ["through_at_ref"]), ("XCHECK", ["crosscheck"]), ("SPREAD", ["spread"]),
         ("SPREAD-STOP", ["spread_stop"]), ("COST", ["cost"]), ("PASSED-QUOTE", ["target_at_quote", "stop_at_quote"]),
         ("SIZE", ["size"]), ("REJECTED", ["rejected"])]
KIND = {"BORROW": "cannot trade", "MISSED": "late or fault", "MISMATCH": "late or fault", "XCHECK": "late or fault",
        "PASSED-REF": "late or fault", "PASSED-QUOTE": "late or fault", "REJECTED": "late or fault"}   # rest = own rule
SUB = {s: g for g, ss in STEPS for s in ss}


def funnel(d):
    n = left = len(d)
    c = d.step.value_counts()
    out = []
    for i, (g, _) in enumerate(STEPS, 1):
        k = int(c.get(g, 0))
        out.append(dict(order=i, gate=g, kind=KIND.get(g, "own rule"), arrived=left, stopped=k,
                        pct_of_all=round(100 * k / n, 2), pct_of_arrived=round(100 * k / left, 2) if left else None))
        left -= k
    assert left == int(c.get("TAKEN", 0))
    out.append(dict(order=len(STEPS) + 1, gate="FILLED", kind="filled", arrived=left, stopped=0,
                    pct_of_all=round(100 * left / n, 2), pct_of_arrived=100.0 if left else None))
    return out


def brief(d):
    k = d.kind.value_counts()
    n = len(d)
    r = {"signals": n, "filled": int(k.get("filled", 0)), "own_rule": int(k.get("own rule", 0)),
         "cannot_borrow": int(k.get("cannot trade", 0)), "late_or_fault": int(k.get("late or fault", 0))}
    r.update({a + "_pct": round(100 * r[a] / n, 1) for a in ("filled", "own_rule", "cannot_borrow", "late_or_fault")})
    r["filled_pct_of_borrowable"] = round(100 * r["filled"] / (n - r["cannot_borrow"]), 1) if n > r["cannot_borrow"] else None
    b = d[d.kind == "own rule"].step.value_counts()
    r["biggest_own_gate"] = f"{b.index[0]} {round(100 * b.iloc[0] / n, 1)}%" if len(b) else None
    return r


def conc(d):
    out = {}
    for g, x in d[d.step != "TAKEN"].groupby("step"):
        v, dd = x.setup.value_counts(), x.date.value_counts()
        out[g] = {"signals": len(x), "setups": int(len(v)), "days": int(len(dd)),
                  "top3_share_pct": round(100 * v.iloc[:3].sum() / len(x), 1),
                  "top3": {k: int(c) for k, c in v.iloc[:3].items()},
                  "top_day": dd.index[0], "top_day_share_pct": round(100 * dd.iloc[0] / len(x), 1),
                  "sides": {"long": int((x.side == 1).sum()), "short": int((x.side == -1).sum())}}
    v = d.setup.value_counts()
    out["ALL SIGNALS"] = {"signals": len(d), "setups": int(len(v)), "top3_share_pct": round(100 * v.iloc[:3].sum() / len(d), 1),
                          "top3": {k: int(c) for k, c in v.iloc[:3].items()}}
    return out


def chart(d, path):
    n = len(d)
    c = d.step.value_counts()
    small = ["MISSED", "MISMATCH", "XCHECK", "PASSED-REF", "PASSED-QUOTE", "SIZE", "HELD", "MIN-PRICE", "REJECTED"]
    rows = [("Became a trade", int(c["TAKEN"])), ("Setup hit its daily\nloss limit", int(c["DAILY-STOP"])),
            ("No shares to borrow\nfor a short", int(c["BORROW"])), ("Costs too big for\nthe stop size", int(c["COST"])),
            ("Bid-ask gap\ntoo wide", int(c["SPREAD"])), ("Bid-ask gap too wide\nfor the stop size", int(c["SPREAD-STOP"])),
            ("Whole account\nwas halted", int(c["HALTED"] + c["ACCOUNT-LOSS"])),
            ("Too many trades from\none setup at once", int(c["BURST"])),
            ("Everything else", sum(int(c.get(s, 0)) for s in small))]
    assert sum(v for _, v in rows) == n
    fig, ax = plt.subplots(figsize=(7.2, 9.4), dpi=150, facecolor="#fcfcfb")
    ax.set_facecolor("#fcfcfb")
    y = range(len(rows))
    ax.barh(y, [v for _, v in rows], height=0.56, color=["#2a78d6"] + ["#b9b8b3"] * (len(rows) - 1))
    for i, (_, v) in enumerate(rows):
        ax.text(v + n * 0.005, i, f"{100 * v / n:.0f}%  ({v:,})", va="center", fontsize=15, color="#0b0b0b",
                fontweight="bold" if i == 0 else "normal")
    ax.set_yticks(list(y), [a for a, _ in rows], fontsize=15, color="#0b0b0b")
    ax.invert_yaxis()
    ax.set_xlim(0, rows[0][1] * 1.44)
    ax.xaxis.set_visible(False)
    ax.tick_params(length=0)
    for s in ("top", "right", "bottom"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color("#c3c2b7")
    fig.text(0.03, 0.958, "About 1 in 3 signals becomes a trade", fontsize=21, fontweight="bold", color="#0b0b0b")
    fig.text(0.03, 0.893, f"What happened to {n:,} signals in the testing accounts,\nDec 2-24 (17 sessions, live paper trading)",
             fontsize=13.5, color="#52514e", linespacing=1.35)
    fig.text(0.03, 0.022, "Each stopped signal is counted once, at the first check that stopped it. A setup, stock, side and day\n"
             "count as one signal. Graveyard not included. Educational only, not financial advice.",
             fontsize=10, color="#52514e", linespacing=1.4)
    fig.subplots_adjust(left=0.345, right=0.975, top=0.88, bottom=0.085)
    fig.savefig(path, facecolor=fig.get_facecolor())


def main():
    o = pd.read_csv(f"{H}/../build/opps.csv.gz", dtype={"bar_time": str}, low_memory=False)
    o["step"] = o.gate_sub.map(SUB).where(o.gate != "TAKEN", "TAKEN")
    assert o.step.notna().all()
    o["kind"] = o.step.map(KIND).fillna("own rule").where(o.step != "TAKEN", "filled")
    o["side_name"] = o.side.map({1: "long", -1: "short"})
    o["phase"] = (o.date == "2026-12-02").map({True: "12-02 only", False: "from 12-03 (HALT-SCALE-1202)"})
    res = {"source": "Live, journal run 1, 2026-12-02..12-24 (17 sessions; 12-24 half day). Counts only, no R. "
                     "One signal = setup x symbol x side x day.", "configs_tried": 0}
    rows = []
    for name, d in (("testing", o[o.arena]), ("graveyard", o[~o.arena])):
        cuts = [("all", None)] + [(k, k2) for k, k2 in (("side", "side_name"), ("family", "family"), ("day", "date"),
                                                         ("account", "account_name"), ("phase", "phase"))]
        r = {}
        for cut, col in cuts:
            groups = [("all", d)] if col is None else list(d.groupby(col))
            for key, x in groups:
                rows += [dict(scope=name, cut=cut, key=key, **f) for f in funnel(x)]
            r[cut] = {k: brief(x) for k, x in groups}
        r["full_day_only"] = brief(d[d.date != "2026-12-24"])
        r["funnel"] = [f for f in funnel(d) if f["stopped"] or f["gate"] == "FILLED"]
        r["concentration"] = conc(d)
        r["delayed_blocked_then_filled"] = {"count": int(d.delayed.sum()), "first_gate": d[d.delayed].first_gate.value_counts().to_dict(),
                                            "pct_of_filled": round(100 * d.delayed.sum() / (d.step == "TAKEN").sum(), 2)}
        r["daily_stop_versions"] = d[d.step == "DAILY-STOP"].gate_sub.value_counts().to_dict()
        r["daily_stop_setup_days"] = int(d[d.step == "DAILY-STOP"].groupby(["setup", "date"]).ngroups)
        r["setup_days_with_a_signal"] = int(d.groupby(["setup", "date"]).ngroups)
        r["distinct_symbol_days"] = int(d.groupby(["symbol", "date"]).ngroups)
        dd = pd.DataFrame(r["day"]).T
        r["filled_pct_by_day_min_median_max"] = [float(dd.filled_pct.astype(float).quantile(q)) for q in (0, .5, 1)]
        blocked = (d.step != "TAKEN").sum()
        r["share_of_blocked_pct"] = {k: round(100 * v / blocked, 1) for k, v in d[d.step != "TAKEN"].kind.value_counts().items()}
        res[name] = r
    rc = json.load(open(f"{H}/recount.json"))
    chk = {}
    for name, d in (("testing", o[o.arena]), ("graveyard", o[~o.arena])):
        c = d.step.value_counts()
        mine = {"signals": len(d), "filled": int(c["TAKEN"]), "delayed": int(d.delayed.sum()), "raw_rows": int(d.n_rows.sum()),
                "fills": int(d.n_fills.sum()), "by_step": {k: int(v) for k, v in sorted(c.items()) if k != "TAKEN"}}
        chk[name] = {"match": mine == rc[name], "this_script": mine, "recount": rc[name]}
        assert mine == rc[name], (name, mine, rc[name])
    res["independent_recount"] = chk
    res["rule_changes"] = json.load(open(f"{H}/rule_changes.json"))
    pd.DataFrame(rows).to_csv(f"{H}/funnel.csv", index=False)
    json.dump(res, open(f"{H}/results.json", "w"), indent=1)
    chart(o[o.arena], f"{H}/../charts/funnel.png")


if __name__ == "__main__":
    main()
