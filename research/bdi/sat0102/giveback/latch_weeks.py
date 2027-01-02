"""BDI sat 0102 (copied from sat_1226 <- sat_1219): corrected what-if (mcf.report.c3score.whatif_corrected) of the signals the -2R per-setup stop blocked,
closed-R trigger vs open-R trigger, per week since the open-R trigger went live (12-03), all 9 non-Graveyard accounts.
Reporting only (the stop is the owner's ARENA choice; nothing proposed changes it). Positive = the blocked signals would
have made R (the stop cost R); negative = it saved R. Corrected = unfillable dropped, first signal per name-day,
spread + 0.05R haircut; engine R of blocked signals, ignores slot / buying-power knock-ons (upper bound on both sides).
Usage: MCF_CODE=<code checkout> python latch_weeks.py <dir with <branch>.db>. Educational only - not financial advice."""
import os, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, os.environ["MCF_CODE"])
from mcf.report.c3score import whatif_corrected  # noqa: E402
S = Path(sys.argv[1]); OUT = Path(__file__).resolve().parent
BR = ["mcf-data", "mcf-data-testing", "mcf-data-testing2", "mcf-data-explore1", "mcf-data-livelab", "mcf-data-testingd", "mcf-data-testinge", "mcf-data-testingf", "mcf-data-gen"]
NM = dict(zip(BR, ["Testing H", "Testing G", "Testing A", "Testing B", "Testing C", "Testing D", "Testing E", "Testing F", "Setup Generator"]))
WK = [("12-03..12-04", "2026-12-03", "2026-12-04"), ("12-07..12-11", "2026-12-07", "2026-12-11"), ("12-14..12-18", "2026-12-14", "2026-12-18"), ("12-21..12-24", "2026-12-21", "2026-12-24"), ("12-28..12-31", "2026-12-28", "2026-12-31")]
rows = []; SROWS = []
for b in BR:
    W = pd.read_sql("select * from trades where run_id=2 and date between '2026-12-03' and '2026-12-31'", sqlite3.connect(S / f"{b}.db"))
    W["why"] = W.meta.fillna("").str.extract(r"why=([^;]*)")[0].fillna("")
    W["rule"] = np.select([W.why.str.contains("daily loss limit \\(open\\)"), W.why.str.contains("daily loss limit")], ["open", "closed"], "")
    for wk, lo, hi in WK:
        for rule in ("closed", "open"):
            g = W[(W.rule == rule) & (W.date >= lo) & (W.date <= hi)]
            if len(g):
                w = whatif_corrected(g); rows.append(dict(acct=NM[b], week=wk, trigger=rule, raw_n=w["raw_n"], raw_r=round(w["raw_r"], 1), n=w["n"], corrected_r=round(w["r"], 1)))
            if wk.startswith("12-28") and len(g):
                for stg, gg in g.groupby("strategy"):
                    w = whatif_corrected(gg); SROWS.append(dict(acct=NM[b], trigger=rule, strategy=stg, raw_n=w["raw_n"], raw_r=round(w["raw_r"], 1), n=w["n"], corrected_r=round(w["r"], 1)))
R = pd.DataFrame(rows); R.to_csv(OUT / "latch_weeks.csv", index=False)
piv = R.pivot_table(index=["week"], columns="trigger", values="corrected_r", aggfunc="sum").round(1)
acc = R.pivot_table(index="acct", columns=["trigger"], values="corrected_r", aggfunc="sum").round(1)
txt = ("-2R per-setup stop, corrected what-if of blocked signals (positive = stop cost R), engine R, 9 accounts\n\nby week:\n" + piv.to_string()
       + "\n\nby account (12-03..12-31):\n" + acc.to_string() + "\n\nthis week by account x trigger:\n" + R[R.week.str.startswith("12-28")].to_string(index=False)
       + "\n\nthis week by setup:\n" + pd.DataFrame(SROWS).sort_values("corrected_r").to_string(index=False) + "\n\nEducational only - not financial advice.\n")
(OUT / "latch_weeks_out.txt").write_text(txt); print(txt)
