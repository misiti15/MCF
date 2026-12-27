"""A13 T5 / B6 scoring (Session replay arm against Session replay arm; own arm also against the Live journal). Counts only, no R.
usage: score.py S OUTDIR. Educational only — not financial advice"""
import json, re, sys
from pathlib import Path
import pandas as pd
S, O = Path(sys.argv[1]), Path(sys.argv[2])
D = "/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/"
ss, sg, lt = (pd.read_csv(D + f + ".csv.gz") for f in ("setup_sessions", "signals_arena", "trades"))
RUNS = [("gen", "2026-12-08"), ("gen", "2026-12-10"), ("gen", "2026-12-18"), ("gen", "2026-12-22"), ("testinge", "2026-12-08"), ("testinge", "2026-12-22")]

def cls(st, rs):
    r = str(rs).lower()
    if r in ("daily loss limit", "halted", "scaled loss limit", "shock-v failsafe"): return "halt"
    if r.startswith("setup daily loss limit"): return "latch"
    if st == "submitted": return "submitted"
    for k in ("burst brake", "cost filter", "spread", "shortable", "opposite", "lot cap", "twin", "max positions", "max concurrent", "max trades", "already"):
        if k in r: return k
    return "other: " + re.sub(r"[\d.]+", "#", r)[:40]

def load(a, d, arm):
    p = S / "rig/out" / f"{a}_{d}_{arm}"
    if not (p / "rig.json").exists(): return None
    s, t = pd.read_csv(p / "signals.csv.gz"), pd.read_csv(p / "trades.csv.gz")
    s = s.rename(columns={"strategy": "setup"}); t = t.rename(columns={"strategy": "setup"})
    s["cls"] = [cls(x, y) for x, y in zip(s.status, s.reason)]
    s["n"] = s.groupby(["setup", "symbol", "bar_index"]).cumcount()
    g = pd.read_csv(p / "generated.csv.gz")
    return s, t, json.loads((p / "arm.json").read_text()), json.loads((p / "rig.json").read_text()), g

def pct(a, b): return None if not b else round(100 * a / b, 2)
def cmp_rows(x, y):
    k = ["setup", "symbol", "bar_index", "n"]
    m = x[k + ["cls", "status", "reason", "side", "qty"]].merge(y[k + ["cls", "status", "reason", "side", "qty"]], on=k, how="outer", suffixes=("_a", "_b"), indicator=True)
    both = m[m._merge == "both"]
    df = both[(both.status_a != both.status_b) | (both.reason_a != both.reason_b)]
    return m, both, df

out, seats, move = {"note": "Educational only — not financial advice", "source": "Session replay (A12 rig, cached mode); Live = journals of A1's tables", "runs": {}}, [], []
tot = dict(seats=0, seat_diff=0, pair_one=0, pair_any=0, sig_diff=0, sig_any=0, row_one=0)
for a, d in RUNS:
    own, oth, kill = load(a, d, "own"), load(a, d, "other"), load(a, d, "kill")
    st = ss[(ss.account == a) & (ss.date == d) & (ss.seated == 1) & (ss.seat_inferred == 0)]
    lv = sg[(sg.account == a) & (sg.date == d)].copy(); lv["cls"] = [cls(x, y) for x, y in zip(lv.status, lv.reason)]; ltt = lt[(lt.account == a) & (lt.date == d)]
    if own is None: out["runs"][f"{a} {d}"] = "own arm not finished"; continue
    R = out["runs"][f"{a} {d}"] = {}
    assert set(own[2]["active"]["setups"]) == set(st.setup), "seats differ from the replay lineup"
    ps = lambda x: set(zip(x.setup, x.symbol))
    for gname, F in (("GEN", True), ("not GEN", False)):
        ns = [s for s in st.setup if s.startswith("GEN-") == F]
        if not ns: continue
        G = lambda x: x[x.setup.isin(ns)]
        sd = lambda s, t: {n for n in ns if n in set(s.setup) | set(t.setup)}
        L, W = sd(lv, ltt), sd(own[0], own[1]); pl, po = ps(G(lv)), ps(G(own[0]))
        q = R[gname] = {"seats": len(ns), "live_rows": len(G(lv)), "own_rows": len(G(own[0])), "live_trades": len(G(ltt)), "own_trades": len(G(own[1])),
             "live_signal_seats": len(L), "own_signal_seats": len(W), "seats_same_status_as_live": len(ns) - len(L ^ W), "status_differs_from_live": sorted(L ^ W),
             "pairs_live": len(pl), "pairs_own": len(po), "pairs_both": len(pl & po),
             "live_by_class": G(lv).cls.value_counts().to_dict(), "own_by_class": G(own[0]).cls.value_counts().to_dict()}
        if oth is not None:
            X = sd(oth[0], oth[1]); px = ps(G(oth[0])); m, both, df = cmp_rows(G(own[0]), G(oth[0]))
            gg = [set(zip(z.setup, z.symbol, z.bar)) for z in (G(own[4]), G(oth[4]))]
            q["swap"] = {"other_rows": len(G(oth[0])), "other_trades": len(G(oth[1])), "other_signal_seats": len(X), "seats_status_differs": sorted(W ^ X), "pairs_other": len(px),
               "pairs_one_arm_only": len(po ^ px), "pairs_either": len(po | px), "pairs_only_own": sorted(map(list, po - px))[:40], "pairs_only_other": sorted(map(list, px - po))[:40],
               "rows_both": len(both), "rows_one_arm_only": int((m._merge != "both").sum()), "rows_status_or_reason_differs": len(df),
               "generated_one_arm_only": len(gg[0] ^ gg[1]), "generated_either": len(gg[0] | gg[1]),
               "changes": {f"{x} -> {y}": int(n) for (x, y), n in df.groupby(["cls_a", "cls_b"]).size().items()}, "other_by_class": G(oth[0]).cls.value_counts().to_dict()}
            for n in ns:
                f = lambda z: z[z.setup == n]
                seats.append(dict(account=a, date=d, setup=n, gen=int(F), live_rows=len(f(lv)), own_rows=len(f(own[0])), other_rows=len(f(oth[0])), live_trades=len(f(ltt)), own_trades=len(f(own[1])), other_trades=len(f(oth[1])),
                     **{f"{w}_{c}": int((f(z[0]).cls == c).sum()) for w, z in (("own", own), ("other", oth)) for c in ("halt", "latch")}))
            move.append(df.assign(account=a, date=d))
            if F: tot = {k: tot[k] + v for k, v in dict(seats=len(ns), seat_diff=len(W ^ X), pair_one=len(po ^ px), pair_any=len(po | px), sig_diff=len(df), sig_any=len(m), row_one=int((m._merge != "both").sum())).items()}
        if kill is not None:
            K = sd(kill[0], kill[1]); pk = ps(G(kill[0])); q["kill_control"] = {"rows_own": len(G(own[0])), "rows_kill": len(G(kill[0])), "pairs_own": len(po), "pairs_kill": len(pk), "signal_seats_own": len(W), "signal_seats_kill": len(K), "last_row": str(kill[0].ts.max())}
    for w, z in (("own", own), ("other", oth), ("kill", kill)):
        if z is None: continue
        A = dict(z[2]["active"]); [A.pop(k, None) for k in ("setups", "live", "account")]
        R[f"settings_{w}"] = {**A, "blocks_that_differed": z[2].get("blocks_that_differed")}
        R[f"end_{w}"] = {**z[2]["end"], "halted_at": z[2].get("halted")}
        R[f"rig_{w}"] = {k: z[3][k] for k in ("session_s", "total_s", "max_mb", "polls", "live_polls", "config_commit", "missing_modules", "hash_seed")}
out["totals_gen_seats"] = {**tot, "seat_diff_pct": pct(tot["seat_diff"], tot["seats"]), "pairs_one_arm_only_pct": pct(tot["pair_one"], tot["pair_any"])}
(O / "results.json").write_text(json.dumps(out, indent=1, default=str, ensure_ascii=False))
if seats: pd.DataFrame(seats).to_csv(O / "seats.csv", index=False)
if move: pd.concat(move).drop(columns=["_merge", "n"]).to_csv(O / "changed_rows.csv.gz", index=False)
for k, v in out["runs"].items():
    print("==", k)
    if isinstance(v, str): print(v); continue
    for g in ("GEN", "not GEN"):
        if g in v: print(g, json.dumps({x: y for x, y in v[g].items()}))
    for w in ("own", "other", "kill"):
        if f"end_{w}" in v: print("  end", w, json.dumps(v[f"end_{w}"])[:700])
print(json.dumps(out["totals_gen_seats"]))
