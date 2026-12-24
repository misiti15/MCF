"""T5: cause of every missing / extra lot on TEST (chosen arm K2, LEAK, LEAKSIP). Descriptive only; statuses come from T4's lot tables.
Cause = what the OTHER side did with the same setup + symbol + side at the lot's decision poll:
  row at the same poll (<= 5 s apart) -> its status/reason ; else a row within 150 s / 30 min -> timing ; else no signal.
usage: classify.py <scratch>   ->  lots_by_cause.csv, results_split.json      Educational only - not financial advice."""
import json, re, sys
from pathlib import Path
import pandas as pd
S = Path(sys.argv[1]); H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "t4_replay/scripts"))
import ka_score as K
R = S / "eng/roots/cap"; ARMS = ("K2", "LEAK", "LEAKSIP"); FRESH = ("2026-12-21", "2026-12-22", "2026-12-23")
UT = lambda x: pd.to_datetime(x, utc=True, format="ISO8601")


def why(status, reason):
    r = str(reason or "").lower()
    if status == "submitted": return "both submitted"
    if "setup daily loss" in r or "scaled loss" in r: return "book: setup daily stop"      # scaled halt with one setup = that setup's own stop
    if r == "halted" or r.startswith("daily loss limit") or "shock" in r: return "book: account halt"
    if "burst" in r: return "book: burst brake"
    if "lot cap" in r or "max lots" in r: return "book: lot cap"
    if "opposite" in r or "twin" in r or "already" in r or "max " in r: return "book: opposite / twin / caps"
    if "not shortable" in r or "etb" in r or "split-tape" in r: return "borrow"
    if "spread" in r: return "spread gate"
    if "target passed" in r or "crosscheck" in r or "quote" in r: return "quote check (other)"
    if "cost filter" in r: return "cost filter"
    return "other: " + re.sub(r"[\d.]+", "#", r)


def load(arm, tasks):
    runs = S / f"eng/runs/test_{arm}"; out = {}
    for n, a, d in tasks:
        f = runs / a / d / f"{n}.signals.csv.gz"
        if not f.exists(): continue
        try: x = pd.read_csv(f, keep_default_na=False, na_values=[""], dtype={"symbol": str})
        except pd.errors.EmptyDataError: continue
        x["t"] = UT(x.ts)
        for s, g in x.groupby("symbol"): out[n, d, s] = g[["t", "side", "status", "reason", "ref_price", "stop"]]
    return out


def main():
    tasks = [tuple(t) for t in json.load(open(H.parent / "t4_replay/data/tasks_test.json"))]; live = {}
    for d in sorted({t[2] for t in tasks}):
        s = K.journal(R / d)[1]; s = s[s.account != "graveyard"].copy(); s["t"] = UT(s.ts)
        for (n, y), g in s.groupby(["strategy", "symbol"]): live[n, d, y] = g[["t", "side", "status", "reason", "ref_price", "stop"]]
    rows = []
    for arm in ARMS:
        eng = load(arm, tasks); L = pd.read_csv(S / f"t4_lots/{arm}_lots.csv.gz", keep_default_na=False, na_values=[""])
        for x in L[L.status != "matched"].itertuples():
            ex = x.status == "extra"; t = UT(str(x.poll_utc)) if isinstance(x.poll_utc, str) else UT(str(x.signal_time_eng if ex else x.signal_time_live))
            side = x.side_eng if ex else x.side_live; g = (live if ex else eng).get((x.setup, x.date, x.symbol)); c, det, dt = "no signal", "", None
            if g is not None:
                g = g[g.side == side]
            if g is not None and len(g):
                z = (g.t - t).dt.total_seconds(); i = z.abs().idxmin(); dt = z[i]; q = g.loc[i]; det = f"{q.status}: {q.reason}"
                near = z.abs() <= 5
                if near.any():
                    h = g[near]; p = h[h.status == "submitted"]; q = p.iloc[0] if len(p) else h.iloc[0]; det = f"{q.status}: {q.reason}"; c = why(q.status, q.reason)
                elif abs(dt) <= 1800: c = "timing (other poll)"
            if ex and x.kind_eng == "etb_whatif" and c != "no signal": c = "borrow"
            if not ex and c == "both submitted": c = "borrow" if side == -1 else "timing (same poll, entry > 2 min)"
            if ex and c == "both submitted": c = "timing (same poll, entry > 2 min)"
            rows.append(dict(arm=arm, status=x.status, account=x.account, date=x.date, setup=x.setup, symbol=x.symbol, side=side, poll_utc=t, cause=c, other_side=det[:90], dt_s=dt, r=x.r_eng if ex else x.r_live))
    T = pd.DataFrame(rows); T["group"] = T.cause.str.split(":").str[0].str.replace(r" \(.*", "", regex=True)
    # cross-arm: was a K2 mismatch also a LEAKSIP mismatch (same setup, symbol, date, poll within 2 min)?
    key = {}
    for r in T[T.arm == "LEAKSIP"].itertuples(): key.setdefault((r.status, r.setup, r.date, r.symbol), []).append(r.poll_utc)
    T["also_in_LEAKSIP"] = [any(abs((p - r.poll_utc).total_seconds()) <= 120 for p in key.get((r.status, r.setup, r.date, r.symbol), [])) for r in T.itertuples()]
    T.to_csv(H / "lots_by_cause.csv", index=False)
    o = {}
    for w, m in (("TEST", T.date > ""), ("TEST-FRESH", T.date.isin(FRESH)), ("TEST w/o 12-02", T.date != "2026-12-02")):
        o[w] = {a: {s: g.cause.value_counts().to_dict() for s, g in x.groupby("status")} for a, x in T[m].groupby("arm")}
    o["also_in_LEAKSIP_K2"] = {f"{s} | {c}": [int(len(g)), int(g.also_in_LEAKSIP.sum())] for (s, c), g in T[T.arm == "K2"].groupby(["status", "cause"])}
    (H / "results_split.json").write_text(json.dumps(o, indent=1)); print(pd.crosstab([T.status, T.cause], T.arm)); print(json.dumps(o["also_in_LEAKSIP_K2"], indent=0))
    print(T[T.arm == "LEAKSIP"].drop(columns=["arm", "poll_utc", "group", "also_in_LEAKSIP"]).to_string())


main()
