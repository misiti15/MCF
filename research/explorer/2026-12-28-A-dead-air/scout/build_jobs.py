"""A18 scout: one row per trade.yml account job (GitHub Actions job record, read-only GETs already saved as jobs/<run>.json).
usage: python build_jobs.py <trade_runs.tsv> <jobs dir> <out.csv>.  Times are ET. Educational only - not financial advice."""
import json, re, sys
import pandas as pd
RUNS, JD, OUT = sys.argv[1:4]
R = pd.read_csv(RUNS, sep="\t", header=None, names=["run", "event", "status", "concl", "created", "started", "updated", "sha", "attempt"])
rows = []
for r in R.itertuples():
    d = json.load(open(f"{JD}/{r.run}.json"))
    for j in d["jobs"]:
        m = re.search(r"\((\w+)\)", j["name"])
        if not m:
            continue                     # eod-start etc.
        st = {s["name"]: s for s in j.get("steps") or []}
        t = st.get("Trade") or {}
        rows.append(dict(run=r.run, event=r.event, sha=r.sha, job=j["id"], account=m.group(1), job_concl=j["conclusion"],
                         run_created=r.created, job_start=j["started_at"], job_end=j["completed_at"],
                         trade_start=t.get("started_at"), trade_end=t.get("completed_at"), trade_concl=t.get("conclusion")))
J = pd.DataFrame(rows)
for c in ("run_created", "job_start", "job_end", "trade_start", "trade_end"):
    J[c] = pd.to_datetime(J[c], utc=True).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d %H:%M:%S")
J["day"] = J.job_start.str[:10]
J = J.sort_values(["account", "job_start"])
J.to_csv(OUT, index=False)
T = J[J.trade_concl.isin(["success", "failure", "cancelled"])]
print(len(J), "account jobs;", len(T), "with a Trade step that ran;", T.trade_concl.value_counts().to_dict())
print(T.groupby("day").agg(jobs=("job", "size"), accounts=("account", "nunique")).to_string())
