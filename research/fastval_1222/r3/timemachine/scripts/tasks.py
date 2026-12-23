"""Early-window task list: (setup, account, day) where the setup was enabled in that account's frozen setups snapshot.
Educational only - not financial advice."""
import json, subprocess, sys
from pathlib import Path
import pandas as pd
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parents[1] / "baseline")); import score_method as SM
ACC = {"primary": "mcf-data", "testing": "mcf-data-testing", "testing2": "mcf-data-testing2", "gen": "mcf-data-gen",
       "graveyard": "mcf-data-graveyard", "livelab": "mcf-data-livelab", "explore1": "mcf-data-explore1",
       "testingd": "mcf-data-testingd", "testinge": "mcf-data-testinge", "testingf": "mcf-data-testingf"}
N24 = set(SM.setups_for("all"))
C = pd.read_csv(HERE / "out/census_raw.csv")
days = sorted(d for d in C.date.unique() if sys.argv[1] <= d <= sys.argv[2])
T = []
for d in days:
    for a, br in ACC.items():
        r = subprocess.run(["git", "-C", "/home/user/MCF", "show", f"origin/{br}:setups/{d}.json"], capture_output=True, text=True)
        if r.returncode:
            continue
        st = json.loads(r.stdout).get("strategies", {})
        for n in N24:
            if (st.get(n) or {}).get("enabled"):
                T.append([n, a, d])
json.dump(T, open(HERE / sys.argv[3], "w"))
df = pd.DataFrame(T, columns=["setup", "account", "day"])
print(len(T), df.day.nunique(), df.groupby("account").size().to_dict())
print(df.groupby("setup").size().to_string())
