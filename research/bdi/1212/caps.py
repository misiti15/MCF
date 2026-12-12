"""BD&I 1212: did the per-setup -2R stop (closed + open R since 12-03) and the twin cap help this week (12-07..12-11)?
Corrected what-if of the signals they blocked (mcf.report.c3score.whatif_corrected: unfillable dropped, first signal per
name-day, spread + 0.05R haircut) - never raw what-if sums. Positive = the blocked signals would have made R (the rule
cost R); negative = the rule saved R. Engine label: live engine what-if rows (journal run 2), corrected.
Usage: MCF_CODE=<code> python caps.py <dir with <branch>.db>. Educational only - not financial advice."""
import os, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, os.environ["MCF_CODE"])
from mcf.report.c3score import whatif_corrected  # noqa: E402
S = Path(sys.argv[1]); OUT = Path(__file__).resolve().parent / "out"
AC = {"mcf-data": "Testing H", "mcf-data-testing": "Testing G", "mcf-data-testing2": "Testing A", "mcf-data-explore1": "Testing B",
      "mcf-data-livelab": "Testing C", "mcf-data-testingd": "Testing D", "mcf-data-testinge": "Testing E", "mcf-data-testingf": "Testing F",
      "mcf-data-gen": "Setup Generator"}
DAYS = ["2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11"]
lines, per = [], []
for br, nm in AC.items():
    W = pd.read_sql("select * from trades where run_id=2", sqlite3.connect(S / f"{br}.db"))
    W = W[W.date.astype(str).str[:10].isin(DAYS)].copy(); W["date"] = W.date.astype(str).str[:10]
    W["why"] = W.meta.fillna("").str.extract(r"why=([^;]*)")[0].fillna("")
    W["rule"] = np.select([W.why.str.contains("daily loss limit"), W.why.str.contains("twin"),
                           W.why.str.contains("halt|catastrophe|shock", case=False)], ["-2R stop", "twin cap", "halt/shock"], "")
    for rule, g in W[W.rule != ""].groupby("rule"):
        w = whatif_corrected(g)
        bys = {s: whatif_corrected(x)["r"] for s, x in g.groupby("strategy")}
        bys = pd.Series(bys)
        per.append(dict(acct=nm, rule=rule, raw_n=w["raw_n"], raw_r=round(w["raw_r"], 1), n=w["n"], r=round(w["r"], 1),
                        setups=len(bys), saved=int((bys < 0).sum()), cost=int((bys > 0).sum()),
                        worst_cost=f"{bys.max():+.1f} {bys.idxmax()[:40]}" if len(bys) else "", best_save=f"{bys.min():+.1f} {bys.idxmin()[:40]}" if len(bys) else ""))
P = pd.DataFrame(per); pd.set_option("display.width", 320); pd.set_option("display.max_colwidth", 60)
txt = P.to_string(index=False)
txt += "\n\nby rule: " + P.groupby("rule")[["raw_n", "raw_r", "n", "r", "saved", "cost"]].sum().round(1).to_string()
(OUT / "caps_out.txt").write_text(txt + "\n\nEducational only - not financial advice.\n"); print(txt)
