"""B19 shared definitions (PREREG.md): sessions, event calendar, periods. Educational only - not financial advice."""
import os
import numpy as np, pandas as pd
D = os.environ.get("SW_DATA", ".")
HALF = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24", "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"}
RUSS = "2016-06-24 2017-06-23 2018-06-22 2019-06-28 2020-06-26 2021-06-25 2022-06-24 2023-06-23 2024-06-28 2025-06-27 2026-06-26 2026-12-11".split()
def cal():
    """sessions with bars; b = 0 before the locked block, 1 after it; i = running number inside the block"""
    d = pd.read_parquet(D + "/daily.parquet", columns=["sym", "day"]); s = pd.DataFrame(dict(date=sorted(d.day[d.sym == "SPY"]))); s["b"] = (s.date >= "2025-01-01").astype(int); return s
def period(d): return np.where(np.asarray(d) < "2021", "FIT", "CHECK")
def _shift(s, day, k):
    """session k steps from `day`, None if it would cross the locked block or the ends"""
    i = s.index[s.date == day][0] + k
    return s.date[i] if 0 <= i < len(s) and s.b[i] == s.b[s.date == day].iloc[0] else None
def _on_or_before(s, day):
    q = s[s.date <= day]; q = q[q.date >= str((pd.Timestamp(day) - pd.Timedelta(days=5)).date())]; return q.date.iloc[-1] if len(q) else None
def events():
    """rows: test, date (trade day), ev (cluster id), role (event / control / friday), sig (signal day for T2, else trade day). Days without eligible stocks are dropped."""
    s = cal(); R = []; Q = []
    for m in pd.period_range("2016-01", "2026-12", freq="M"):
        f = pd.date_range(m.start_time, m.end_time.normalize(), freq="W-FRI")[2]
        for role, w in (("event", 0), ("control", 10), ("friday", 7)):            # control = Tuesday of the week before expiry week; friday = one week earlier, description only
            d = _on_or_before(s, str((f - pd.Timedelta(days=w)).date()))
            if d and d not in HALF: R.append(("T3", d, str(m), role, d))
        if m.month in (3, 6, 9, 12): Q.append(("Q" + str(m), f))
    Q += [("R" + r[:7], pd.Timestamp(r)) for r in RUSS]; reb = {_on_or_before(s, str(f.date())) for _, f in Q}
    for ev, f in Q:
        for role, W in (("event", (0,)), ("control", (7, 14))):                   # control = nearest earlier Friday that is not itself a rebalance day
            for w in W:
                d = _on_or_before(s, str((f - pd.Timedelta(days=w)).date()))
                if d is None or (role == "control" and d in reb): continue
                n = _shift(s, d, 1)
                if n and n not in HALF: R.append(("T2", n, ev, role, d))
                break
    for y in range(2016, 2027):
        x = s[s.date.str[:4] == str(y)]; dec = x[x.date.str[5:7] == "12"].date.tolist(); full = dec + (["2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31"] if y == 2026 else [])
        nov = x[(x.date.str[5:] >= "11-08") & (x.date.str[5:] <= "11-30")].date.tolist()[:10]; jan = x[x.date.str[5:7] == "01"].date.tolist()
        if y != 2024: R += [("T4a", d, f"D{y}", "event", d) for d in dec if d in full[-10:] and d not in HALF] + [("T4a", d, f"D{y}", "control", d) for d in nov if d not in HALF]
        if y not in (2016, 2025): R += [("T4b", d, f"J{y}", "event", d) for d in jan[:5]] + [("T4b", d, f"J{y}", "control", d) for d in jan[8:13]]
    e = pd.DataFrame(R, columns=["test", "date", "ev", "role", "sig"])
    if os.path.exists(D + "/elig.parquet"): ed = set(pd.read_parquet(D + "/elig.parquet", columns=["date"]).date); e = e[e.date.isin(ed) & e.sig.isin(ed)]
    t2 = e[e.test == "T2"]; miss = set(t2.ev[t2.role == "event"]) - set(t2.ev[t2.role == "control"]); assert len(miss) <= 1, miss      # one hole is allowed and listed
    return e.reset_index(drop=True)
if __name__ == "__main__":
    e = events(); print(e.groupby(["test", "role", period(e.date)]).agg(days=("date", "nunique"), ev=("ev", "nunique"))); print("bar days", len(set(e.date) | set(e.sig))); t = e[e.test == "T2"]; print("T2 events without a control", set(t.ev[t.role == "event"]) - set(t.ev[t.role == "control"]))
