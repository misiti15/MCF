# setups per account-day from frozen setups/<date>.json (enabled, by type) + shadow-only lane count. Educational only.
import subprocess, json, sqlite3
import pandas as pd
O = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r3/pollcost/out/"
S = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad"
B = {"primary": "mcf-data"} | {k: f"mcf-data-{k}" for k in
     ["testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard"]}
G = ["git", "-C", "/home/user/MCF"]
rows = []
for a, b in B.items():
    ls = subprocess.run(G + ["ls-tree", "-r", f"origin/{b}", "setups/"], capture_output=True, text=True).stdout.splitlines()
    for l in ls:
        sha, path = l.split()[2], l.split("\t")[1]
        if not path.endswith(".json"):
            continue
        s = json.loads(subprocess.run(G + ["cat-file", "-p", sha], capture_output=True, text=True).stdout)
        st = s.get("strategies") or {}
        en = {k: v for k, v in st.items() if (v or {}).get("enabled")}
        nlab = sum((v.get("type") == "lab") for v in en.values())
        rows.append((a, path.split("/")[1][:10], len(en), nlab, len(en) - nlab,
                     len((s.get("live") or {}).get("setup_order") or [])))
df = pd.DataFrame(rows, columns=["account", "day", "n_setups", "n_lab", "n_other", "n_order"])
J = {"primary": "journal.db"} | {k: f"mcf-data-{k}.db" for k in B if k != "primary"}
c = sqlite3.connect(f"file:{S}/prim/{J['testing2']}?mode=ro", uri=True)
x = pd.read_sql("select day, strategy, info from signals where run_id=3 and status='shadow_session'", c)
x = x[x["info"].fillna("").str.contains('"only"')]
only = x.groupby("day").strategy.nunique().rename("n_only").reset_index()
only["account"] = "testing2"
df = df.merge(only, on=["account", "day"], how="left").fillna({"n_only": 0})
df.to_csv(O + "setups_per_day.csv", index=False)
print(df.groupby("account")[["n_setups", "n_lab", "n_only"]].describe().round(1).to_string())
