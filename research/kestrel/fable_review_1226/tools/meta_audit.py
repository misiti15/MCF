"""trades.meta look-ahead audit, part 1 (empirical). Educational only - not financial advice.
usage: python meta_audit.py <journal.db> [<journal.db> ...]
For every token / key in trades.meta (Live run 1, closed lots): how often it is present, by exit reason, and the
average r_multiple (before costs) with and without it.  A key whose presence depends on the exit is NOT an entry-time
feature and must never be read as one (Kestrel-M PLAN addendum A)."""
import sys, sqlite3, json, re, collections
import pandas as pd
rows = []
for p in sys.argv[1:]:
    con = sqlite3.connect(p)
    x = pd.read_sql("SELECT t.date, t.exit_reason, t.r_multiple, t.meta FROM trades t JOIN runs r ON r.id=t.run_id WHERE t.run_id=1 AND r.kind='paper' AND t.exit_time IS NOT NULL", con)
    con.close(); x["date"] = x["date"].astype(str) + "|" + p.split("/")[-1]; rows.append(x)   # session x account
T = pd.concat(rows, ignore_index=True)
def keys(m):
    m = str(m or ""); out = set()
    if m.lstrip().startswith("{"):
        try:
            m = m.lstrip(); j, end = json.JSONDecoder().raw_decode(m); out |= {str(k) for k in j}
            m = m[end:]
        except Exception: pass
    for tok in re.split(r"[;|]", m):
        tok = tok.strip()
        if tok and not tok.startswith("{"): out.add(re.split(r"[=:]", tok, 1)[0][:40])
    return out
T["keys"] = T.meta.map(keys); T["nometa"] = T.meta.map(lambda m: not str(m or "").strip())
print("lots", len(T), T.date.min(), T.date.max(), " empty meta:", int(T.nometa.sum()))
print("example meta by exit reason:")
for r, g in T.groupby("exit_reason"): print("  ", r, "|", str(g.meta.iloc[-1])[:230])
allk = collections.Counter(k for ks in T["keys"] for k in ks)
out = []
for k, c in allk.most_common():
    if c < 50: continue
    has = T["keys"].map(lambda s: k in s); r = dict(key=k, present_pct=round(100 * has.mean(), 1))
    for er in ("stop", "target", "flatten", "timestop"):
        g = T.exit_reason == er; r[f"{er}_pct"] = round(100 * has[g].mean(), 1) if g.any() else None
    r["avgR_present"] = round(T.r_multiple[has].mean(), 3); r["avgR_absent"] = round(T.r_multiple[~has].mean(), 3) if (~has).any() else None
    # same-day gap (keys were added over time and the exit mix drifted, so compare inside each account-session)
    d = pd.DataFrame({"has": has, "er": T.exit_reason, "date": T.date}); d = d[d.er.isin(["stop", "target", "flatten"])]
    pv = d.groupby(["date", "er"]).has.mean().unstack(); mixed = d.groupby("date").has.mean().between(0.02, 0.98)
    pv = pv[mixed.reindex(pv.index).fillna(False)].dropna()
    r["mixed_days"] = len(pv); r["sameday_gap_pts"] = round(100 * (pv.max(axis=1) - pv.min(axis=1)).mean(), 1) if len(pv) else 0.0
    r["target_minus_stop_pts"] = round(100 * (pv["target"] - pv["stop"]).mean(), 1) if len(pv) else 0.0
    r["exit_dependent"] = "YES" if abs(r["target_minus_stop_pts"]) > 5 and len(pv) >= 3 else "no"
    out.append(r)
print(pd.DataFrame(out).to_string(index=False))
