"""POLLTAPE shared helpers. Educational only - not financial advice. Research only."""
import os, sys, glob, json, math, sqlite3
import numpy as np, pandas as pd

ROOT = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad"
FV = ROOT + "/fastval"
BASE = FV + "/baseline"
HERE = FV + "/r2/polltape"
PRIM = ROOT + "/prim"
sys.path.insert(0, BASE)
import score_method as SM  # noqa: E402

NY = "America/New_York"
ACCTS = {"primary": "journal.db"}
for f in sorted(glob.glob(PRIM + "/mcf-data-*.db")):
    ACCTS[os.path.basename(f)[9:-3]] = os.path.basename(f)
BRANCH = {a: ("mcf-data" if a == "primary" else "mcf-data-" + a) for a in ACCTS}


def conn(acct):
    return sqlite3.connect(f"file:{PRIM}/{ACCTS[acct]}?mode=ro", uri=True)


def resource_days_all():
    """(setup, date, account) where live (run 1) skipped that setup for an account-resource reason (all setups)."""
    out = []
    for a in ACCTS:
        s = pd.read_sql("select strategy setup, day, status, reason from signals where run_id=1 and status in ('skipped','rejected')", conn(a))
        r = s.reason.fillna("").str.lower()
        hit = np.zeros(len(s), bool)
        for k in SM.RESOURCE:
            hit |= r.str.contains(k, regex=False).values
        hit |= s.status.eq("rejected").values
        b = s[hit]
        out += list(zip(b.setup, b.day.astype(str).str[:10], [a] * len(b)))
    return set(out)


def pair_score(A, B, clean_bad=None, key_acct=True):
    """A = truth (live), B = other. Columns setup, symbol, date, entry_time, r [, account]. Matches within account
    when key_acct (setup name carries the account). Returns match, extra, r_bias + clustered CI, level bias."""
    A = A.copy(); B = B.copy()
    for D in (A, B):
        D["entry_utc"] = SM._utc(D["entry_time"])
        D["date"] = D.entry_utc.dt.tz_convert(NY).dt.strftime("%Y-%m-%d")
        if key_acct:
            D["setup"] = D["setup"] + "@" + D["account"]
    if clean_bad is not None:
        A = A[[(s.split("@")[0], d, s.split("@")[1]) not in clean_bad for s, d in zip(A.setup, A.date)]]
        B = B[[(s.split("@")[0], d, s.split("@")[1]) not in clean_bad for s, d in zip(B.setup, B.date)]]
    A = A.reset_index(drop=True); B = B.reset_index(drop=True)
    pairs = SM._match(A, B)
    li = [a for a, _ in pairs]; pi = [b for _, b in pairs]
    o = {"truth_n": len(A), "other_n": len(B), "matched": len(pairs),
         "match": len(pairs) / max(len(A), 1), "extra": (len(B) - len(pairs)) / max(len(A), 1)}
    if pairs:
        d = pd.Series(B.loc[pi, "r"].values - A.loc[li, "r"].values)
        m, se = SM._clustered(d, A.loc[li, "date"].reset_index(drop=True))
        dt = (B.loc[pi, "entry_utc"].values - A.loc[li, "entry_utc"].values) / np.timedelta64(1, "s")
        o.update(r_bias=m, r_bias_ci=[m - 1.96 * se, m + 1.96 * se], abs_r_diff_median=float(np.median(np.abs(d))),
                 entry_dt_s_median=float(np.median(dt)), entry_dt_s_p90abs=float(np.percentile(np.abs(dt), 90)))
    o["level_bias_trade_weighted"] = float(B.r.mean() - A.r.mean()) if len(A) and len(B) else None
    return o, A, B, pairs
