"""BDI sat 0102 forward re-read of the sat_1226 T1 check, unchanged (not a proposal): where does the last 35 minutes go? Per account-day, the account curve (closed +
open marks, after costs, runner per-poll mtm) at the last poll <= 15:20 ET (12:45 on the 12-24 half day) vs the day's
close, sessions 12-07..12-31 (18 sessions; 12-28..12-31 are the forward week), 9 non-Graveyard accounts. A whole-book clock exit at 15:20 is the
'outside methods O4 clock exit' family that giveback_1119 already FAILED (research/giveback_1119/REPORT.md); this only
shows the size and sign of the late tail live. Usage: python late_tail.py <git dir with the data branches>.
Educational only - not financial advice."""
import gzip, json, subprocess, sys
from pathlib import Path
import pandas as pd
DR = sys.argv[1]; OUT = Path(__file__).resolve().parent
BR = {"mcf-data": "Testing H", "mcf-data-testing": "Testing G", "mcf-data-testing2": "Testing A", "mcf-data-explore1": "Testing B",
      "mcf-data-livelab": "Testing C", "mcf-data-testingd": "Testing D", "mcf-data-testinge": "Testing E", "mcf-data-testingf": "Testing F", "mcf-data-gen": "Setup Generator"}
DAYS = [d.strftime("%Y-%m-%d") for d in pd.bdate_range("2026-12-07", "2026-12-31") if d.strftime("%Y-%m-%d") != "2026-12-25"]
git = lambda *a: subprocess.run(["git", "-C", DR, *a], capture_output=True).stdout
rows = []
for br, nm in BR.items():
    for d in DAYS:
        cut = "12:45" if d == "2026-12-24" else "15:20"
        pts = []
        for n in sorted(git("ls-tree", "-r", "--name-only", f"origin/{br}", f"polls/{d}/").decode().split()):
            try:
                txt = gzip.decompress(git("show", f"origin/{br}:{n}")).decode()
            except Exception:
                continue
            for line in txt.splitlines():
                try:
                    j = json.loads(line); m = j.get("mtm")
                except Exception:
                    continue
                if m and "rr" in m and j["t"] >= "09:30":
                    pts.append((j["t"], m["rr"] + m["ur"]))
        if not pts:
            continue
        pts.sort(); at = [v for t, v in pts if t <= cut]
        if not at:
            continue
        rows.append(dict(acct=nm, day=d, at_cut=round(at[-1], 2), last=round(pts[-1][1], 2), late=round(pts[-1][1] - at[-1], 2)))
R = pd.DataFrame(rows); R.to_csv(OUT / "late_tail.csv", index=False)
R["week"] = pd.to_datetime(R.day).dt.to_period("W-FRI").astype(str).str[-10:]
s = R.groupby("week").late.agg(["sum", "count", lambda x: (x > 0).sum()]).round(1)
s.columns = ["tail_R", "acct_days", "positive"]
txt = ("late tail = close - curve at 15:20 (12:45 on 12-24), all 9 accounts\n" + s.to_string() + f"\n\ntotal {R.late.sum():+.1f}R on {len(R)} account-days, positive {int((R.late > 0).sum())}; "
       f"top 3 {R.nlargest(3, "late")[["acct", "day", "late"]].values.tolist()}; bottom 3 {R.nsmallest(3, "late")[["acct", "day", "late"]].values.tolist()}\n"
       "by account:\n" + R.groupby("acct").late.sum().round(1).to_string() + "\n\nEducational only - not financial advice.\n")
(OUT / "late_tail_out.txt").write_text(txt); print(txt)
