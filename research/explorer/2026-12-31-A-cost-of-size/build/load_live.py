"""A21 cost of size: load the Live (paper, run 1) lots of the 9 testing accounts, 2026-12-02..12-30, from the journal.db files
extracted (read only) from the mcf-data* branches into _scratch/j/<branch>.db. Writes _scratch/live.pkl. No scoring.
usage: python3 build/load_live.py   (journals must already be in _scratch/j; see build/README.md)
Educational only - not financial advice."""
import os, sqlite3, subprocess, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); S = HERE + "/../_scratch"; RB = os.path.abspath(HERE + "/../../../..")
FROZEN = {"mcf-data": "04933b4061", "mcf-data-testing": "eeedf49b74", "mcf-data-testing2": "1541877895", "mcf-data-explore1": "e662cba4b8",
          "mcf-data-livelab": "b9425e4401", "mcf-data-testingd": "f8db6fbebe", "mcf-data-testinge": "ee00564de1",
          "mcf-data-testingf": "50c8ac40a7", "mcf-data-gen": "ded84b7cd1"}
NAMES = {"mcf-data": "H", "mcf-data-testing": "G", "mcf-data-testing2": "A", "mcf-data-explore1": "B", "mcf-data-livelab": "C",
         "mcf-data-testingd": "D", "mcf-data-testinge": "E", "mcf-data-testingf": "F", "mcf-data-gen": "Gen"}
D0, D1 = "2026-12-02", "2026-12-30"
fr = []
for b, sha in FROZEN.items():
    f = f"{S}/j/{b}.db"
    if not os.path.exists(f):   # read-only extract of the frozen commit (never a checkout)
        os.makedirs(f"{S}/j", exist_ok=True)
        with open(f, "wb") as h: subprocess.run(["git", "-C", RB, "show", f"{sha}:journal.db"], stdout=h, check=True)
    want = subprocess.run(["git", "-C", RB, "rev-parse", f"{sha}:journal.db"], capture_output=True, text=True).stdout.strip()
    have = subprocess.run(["git", "hash-object", f], capture_output=True, text=True).stdout.strip()
    assert want == have, f"{b}: journal file is not the frozen commit's"
    c = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
    kind = dict(c.execute("select id, kind from runs").fetchall()) if "kind" in [x[1] for x in c.execute("pragma table_info(runs)")] else {}
    d = pd.read_sql_query("select * from trades where run_id = 1 and date between ? and ? and shares > 0 "
                          "and entry_time is not null and exit_time is not null and exit is not null", c, params=(D0, D1))
    d["acct"] = b; fr.append(d); print(f"{b:20s} run 1 kind = {kind.get(1)}  lots {len(d)}")
t = pd.concat(fr, ignore_index=True)
assert not (t.date.between("2024-11-01", "2025-02-28")).any()
t["account"] = t.acct.map(NAMES); t["setup"] = t.strategy
t["meta"] = t.meta.fillna("").astype(str)
t["risk_ps"] = (t.entry - t.stop).abs()
t["multi_part"] = t.meta.str.contains("exit_parts="); t["stop_tight"] = t.meta.str.contains('"stop_tight"')
t = t.sort_values(["acct", "id"]).reset_index(drop=True)
t.to_pickle(S + "/live.pkl")
print("lots", len(t), "sessions", t.date.nunique(), "setups", t.setup.nunique(), "signal_time null", int(t.signal_time.isna().sum()),
      "risk<=0", int((t.risk_ps <= 0).sum()))
print(t.groupby("account").size().to_string()); print(t.groupby("date").size().to_string())
print(t.exit_reason.value_counts().to_string()); print("multi-part", int(t.multi_part.sum()), "stop_tight", int(t.stop_tight.sum()))
