# T5 step 1: per-poll busy time from the Live poll logs (POLLCOST method). Educational only - not financial advice.
# busy D[k-1] = t[k] - floor_minute(t[k-1]) - 63 s, exact from runner.run's sleep rule max(1, 60 - now.second + 3).
import gzip, json, re, sqlite3, glob, os, sys
import pandas as pd
R = "/tmp/claude-0/-home-user-MCF/ef11b339-2159-527b-8efb-f9a55db8e490/scratchpad/"
T, O = R + "data/tree/", R + "tmp_t5/"
ACC = {"primary": "H", "testing": "G", "testing2": "A", "explore1": "B", "livelab": "C", "testingd": "D", "testinge": "E",
       "testingf": "F", "gen": "Gen"}
rx = re.compile(r'"(t|ms|lms|n|got|fresh|lm|exp)":("[^"]*"|[^,}]*)')
rows, st, bad = [], [], 0
for a, L in ACC.items():
    for d in sorted(glob.glob(T + a + "/polls/2026-12-*")):
        day = os.path.basename(d)
        if not "2026-12-02" <= day <= "2026-12-24":
            continue
        for f in sorted(glob.glob(d + "/*.gz")):
            try:
                txt = gzip.open(f, "rt").read()
            except Exception:
                bad += 1; continue
            for line in txt.splitlines():
                h = {k: v.strip('"') for k, v in rx.findall(line[:400])}
                if "t" not in h:
                    bad += 1; continue
                rows.append((L, day, h["t"], float(h["ms"]), float(h["lms"]), int(h["n"]), int(h["got"]), h["lm"], int(h["exp"]),
                             '"stale":true' in line, os.path.basename(f)))
    for f in sorted(glob.glob(T + a + "/setups/2026-12-*.json")):
        day = os.path.basename(f)[:10]
        s = json.load(open(f)); en = {k: v for k, v in s["strategies"].items() if (v or {}).get("enabled")}
        nl = sum(v.get("type") == "lab" for v in en.values())
        st.append((L, day, len(en), nl, len(en) - nl))
p = pd.DataFrame(rows, columns="acct day t ms lms n got lm exp stale file".split())
dup = p.duplicated(["acct", "day", "t"]).sum()
p = p.drop_duplicates(["acct", "day", "t"]).copy()
p["ts"] = pd.to_datetime(p.day + " " + p.t)
p = p.sort_values(["acct", "ts"]).reset_index(drop=True)
g = p.groupby(["acct", "day"])
p["nxt"] = g.ts.shift(-1)
p["D"] = (p.nxt - p.ts.dt.floor("1min")).dt.total_seconds() - 63
p["dec"] = (p.lm.str[-2:].astype(int) % 5 == 4).astype(int)
p["first"] = (p.lms == 0)                      # first record of a process (log-cost counter starts at 0)
p["nxt_first"] = g["first"].shift(-1).eq(True)  # handover right after this poll: D is not a busy time
s = pd.DataFrame(st, columns="acct day N n_lab n_other".split())
c = sqlite3.connect(f"file:{T}testing2/journal.db?mode=ro", uri=True)
x = pd.read_sql("select day, strategy, info from signals where run_id=3 and status='shadow_session'", c)
x = x[x["info"].fillna("").str.contains('"only"')]
lane = x.groupby("day").strategy.nunique()
s["lane"] = [int(lane.get(r.day, 0)) if r.acct == "A" else 0 for r in s.itertuples()]
p.to_pickle(O + "polls.pkl"); s.to_csv(O + "seats.csv", index=False)
print("records", len(p), "bad", bad, "dups", dup)
print(s.pivot(index="acct", columns="day", values="N").to_string())
print(s[s.acct == "A"].to_string())
print(p[p["first"]].groupby(["acct", "day"]).t.apply(lambda v: " ".join(v)).unstack().iloc[:, 3:].to_string())
k = p[(p.dec == 1) & (p.t >= "09:35:00")]
print(k.groupby(["acct", "day"]).D.quantile(.5).unstack().round(0).to_string())
