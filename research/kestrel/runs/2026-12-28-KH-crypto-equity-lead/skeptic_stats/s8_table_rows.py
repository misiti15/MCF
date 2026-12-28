"""KH-03 stats skeptic, step 8: full statistic rows (n, sessions, avg, per event, w/o best day, w/o top 2, best-day
share, day t) for every remaining number quoted in SKEPTIC_STATS.md. Educational only - not financial advice.
Bar study (2-year history bars / Live session bars), not Live trades. ROBUSTNESS ROWS, post-hoc, never finalists.

Usage: python s8_table_rows.py > out_s8.txt
"""
from sk_lib import FROZEN, GRID, MINF, SETS, events, fmt, load, reg

rows = load("rows", None)
for split in ("dev", "holdout"):
    r_ = rows[rows.split == split]
    print(f"\n===== {split.upper()}: the eight 5-minute cells of the registered grid (holdout = robustness only)")
    for no, d, sset in GRID:
        print(f" cell {no:2d} {d:11s} {sset:3s}: {fmt(reg(events(r_, d, SETS[sset], 5, MINF[sset])))}")
    d, sset, h = FROZEN["c7"]
    rr = r_[(r_.def_id == d) & (r_.delay == 2)]
    spy2 = set(rr[(rr.spy_z_t.abs() >= 2) | (rr.spy_z_tm1.abs() >= 2)].event_id)
    ev = events(r_, d, SETS[sset], h, MINF[sset])
    print(" cell 7 with a SPY 2-sigma minute:", fmt(reg(ev[ev.event_id.isin(spy2)])))
    print(" cell 7 bitcoin-only:             ", fmt(reg(ev[~ev.event_id.isin(spy2)])))
    for key in ("P0", "c22", "c7"):
        d, sset, h = FROZEN[key]
        for delay in (2, 5):
            evid = set(events(r_, d, SETS[sset], h, MINF[sset]).event_id)
            r = r_[(r_.def_id == d) & (r_.delay == delay) & r_.event_id.isin(evid) & r_[f"valid_{h}"].astype(bool) & r_.symbol.isin(SETS[sset])]
            for lab, f, sub in (("T1-long", "t1", r[r.side > 0]), ("T1-short etb", "t1", r[(r.side < 0) & r.etb]), ("T2 pair", "t2", r)):
                for c in ("gross_R", "R_strict"):
                    s_ = reg(sub.rename(columns={f"{f}_{c}_{h}": "v"}))
                    print(f" {key:3s} entry t+{delay} {lab:12s} {c:8s}: n {s_['n']} / {s_['sessions']} | per trade {s_['per_event']:+.3f} | w/o best {s_['wo_best']:+.3f} | "
                          f"w/o top2 {s_['wo_top2']:+.3f} | share {'n/a' if s_['best_share'] is None else format(100 * s_['best_share'], '.0f') + '%'} | day t {s_['day_t']:+.2f}")
