"""PILEUP-1130 POST-HOC sensitivity (not pre-registered; labelled as such in REPORT.md):
(1) live walk-forward with 2026-11-25 (the 2,278-trade day) removed from every period;
(2) descriptive: setup-days with > 20 lots (the coordinator's cut) and the share of lots / R on them.
Usage (cwd = repo checkout): python research/pileup_1130/posthoc_live.py LIVE_ET.parquet OUTDIR
Educational only - not financial advice."""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "research/pileup_1130")
import wf  # noqa: E402

t = pd.read_parquet(sys.argv[1]); out = sys.argv[2]
t = t[(t.account != "graveyard") & (t.date >= "2026-10-23") & (t.date <= "2026-11-27")]
lots = pd.DataFrame({"setup": t.strategy, "date": t.date, "ord": t.entry_time, "r": t.r})


def per(d):
    w = pd.to_datetime(d).dt.to_period("W-SUN").dt.start_time.dt.strftime("%Y-%m-%d")
    return w.replace("2026-10-19", "2026-10-26")


x = lots[lots.date != "2026-11-25"]
R, _ = wf.walk(x, ["2026-10-26", "2026-11-02", "2026-11-09", "2026-11-16"], [1, 2], per)
S = wf.summarize(R)
open(f"{out}/live_posthoc_ex1125_summary.csv", "w").write("# " + wf.NOTE + " POST-HOC: 11-25 removed.\n" + S.round(4).to_csv(index=False))
print(S.round(3).to_string())
dt = wf.day_table(lots)
big = dt.lots > 20
print("setup-days >20 lots: %d of %d (%.1f%%), lots %.1f%%, R %.1f of %.1f" % (big.sum(), len(dt), 100 * big.mean(),
      100 * dt[big].lots.sum() / dt.lots.sum(), dt[big].R.sum(), dt.R.sum()))
dt["pile"] = wf.pile_flags(dt)
print("pile-up days (rule, full-window median): %d (%.1f%%), lots %.1f%%, R %.1f" % (dt.pile.sum(), 100 * dt.pile.mean(),
      100 * dt[dt.pile].lots.sum() / dt.lots.sum(), dt[dt.pile].R.sum()))
for cap in (5, 10, 20, 30):
    y = wf.capk(lots.sort_values(["setup", "date", "ord"]), cap)
    print(f"uniform cap {cap}/setup-day: lots {len(y)} of {len(lots)}, R {y.r.sum():.1f} of {lots.r.sum():.1f}, avg R/lot {y.r.mean():+.3f} vs {lots.r.mean():+.3f}")
# (3) descriptive: three candidate day rules, lots-weighted R per lot on flagged vs other days
med = dt.groupby("setup").lots.median()
rules = {">20 lots": dt.lots > 20, "max(20, 3x median) [PREREG]": wf.pile_flags(dt),
         "20 OR 3x median (SOLO post-hoc)": (dt.lots > 20) | (dt.lots > 3 * dt.setup.map(med))}
for k, f in rules.items():
    a, b = dt[f], dt[~f]
    print(f"{k:34s} days {f.sum():4d} ({100*f.mean():4.1f}%) lots {100*a.lots.sum()/dt.lots.sum():4.1f}% "
          f"R/lot flagged {a.R.sum()/a.lots.sum():+.3f} other {b.R.sum()/b.lots.sum():+.3f} | R flagged {a.R.sum():+.0f} | dates {a.date.nunique()}")
