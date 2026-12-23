"""Live account-book facts from each data branch journal (read-only git show): every live (run 1) signal skip of ANY
setup 11-17..12-18 (halts, slots, twins ...). Educational only - not financial advice."""
import subprocess, sqlite3, tempfile, os
import pandas as pd
BR = {"primary": "mcf-data", "testing": "mcf-data-testing", "testing2": "mcf-data-testing2", "explore1": "mcf-data-explore1",
      "livelab": "mcf-data-livelab", "testingd": "mcf-data-testingd", "testinge": "mcf-data-testinge",
      "testingf": "mcf-data-testingf", "gen": "mcf-data-gen"}
out = []
for a, b in BR.items():
    with tempfile.NamedTemporaryFile(suffix=".db", dir=".") as f:
        f.write(subprocess.run(["git", "-C", "/home/user/MCF", "show", f"origin/{b}:journal.db"], capture_output=True).stdout); f.flush()
        c = sqlite3.connect(f.name)
        s = pd.read_sql("select day, ts, symbol, strategy, side, status, reason from signals where run_id=1 and day>='2026-11-17' and day<='2026-12-18'", c)
        c.close()
    s["account"] = a
    out.append(s)
    print(a, len(s), s.status.value_counts().to_dict())
S = pd.concat(out, ignore_index=True)
S.to_parquet("data/live_signals_allsetups.parquet")
