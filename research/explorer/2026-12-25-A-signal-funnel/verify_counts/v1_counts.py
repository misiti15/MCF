"""A9 VERIFIER 2, part 1: opportunity counts from the raw journals only (plain dicts; nothing imported from the other tracks), then
compared row by row with build/opps.csv.gz. Live run 1, no R. Educational only - not financial advice."""
import collections as C, csv, gzip, io, json, os, sqlite3
from datetime import datetime
T = "/tmp/claude-0/-home-user-MCF/b03ec55f-b97e-5313-87fe-06ca5bec3d9b/scratchpad/tree"
H = os.path.dirname(os.path.abspath(__file__))
ACC = "primary testing testing2 explore1 livelab testingd testinge testingf gen graveyard".split()
EXACT = {"burst brake": "BURST", "not shortable/ETB": "BORROW", "halted": "HALTED", "daily loss limit": "HALTED", "price below minimum": "MIN-PRICE",
         "setup daily loss limit": "DAILY-STOP", "setup daily loss limit (open)": "DAILY-STOP", "opposite side held": "HELD", "lot cap": "HELD",
         "max positions for this setup": "HELD", "price already through stop": "PASSED", "price already through target": "PASSED",
         "position mismatch": "XCHECK", "size < 1 share after liquidity cap": "SIZE"}


def g(st, w):
    if st == "submitted": return "TAKEN"
    if st == "rejected": return "REJECTED"
    if w in EXACT: return EXACT[w]
    if w.endswith("bps > max"): return "SPREAD"
    if w.endswith("% of stop distance"): return "SPREAD-STOP"
    if w.startswith("cost filter:"): return "COST"
    if w.startswith("crosscheck:"): return "XCHECK"
    if w.startswith("missed:"): return "MISSED"
    if "passed at quote" in w: return "PASSED"
    raise ValueError(w)


def load():
    ev = C.defaultdict(list)
    for a in ACC:
        c = sqlite3.connect(f"file:{T}/{a}/journal.db?mode=ro", uri=True)
        for i, d, ts, sy, st, sd, s, w in c.execute("select id,day,ts,symbol,strategy,side,status,reason from signals where run_id=1 and day>='2026-12-02' and day<='2026-12-24'"):
            assert ts[:10] == d and ts[-6:] == "-05:00"
            ev[("gy" if a == "graveyard" else "arena", d, st, sy, sd)].append((datetime.fromisoformat(ts).timestamp(), a, i, g(s, w), w))
    for v in ev.values(): v.sort()
    return ev


if __name__ == "__main__":
    ev = load(); R = {}
    b = {r["opp_id"]: r for r in csv.DictReader(io.TextIOWrapper(gzip.open(f"{H}/../build/opps.csv.gz")))}
    bad = 0
    for k, v in ev.items():
        t = [x for x in v if x[3] == "TAKEN"]; r = b.get(f"{k[1]}|{k[0]}|{k[2]}|{k[3]}|{'L' if k[4]>0 else 'S'}")
        rep = t[0] if t else v[0]
        ok = r and r["gate"] == rep[3] and r["account"] == rep[1] and int(r["signal_id"]) == rep[2] and int(r["n_rows"]) == len(v) and int(r["n_fills"]) == len(t) \
            and (r["delayed"] == "True") == bool(t and v[0][3] != "TAKEN") and r["first_gate"] == v[0][3]
        bad += not ok
    R["rows_of_opps_that_differ_from_mine"], R["opps_mine_vs_theirs"] = bad, [len(ev), len(b)]
    for sc in ("arena", "gy"):
        E = {k: v for k, v in ev.items() if k[0] == sc}
        first, last, any_, side = C.Counter(), C.Counter(), C.Counter(), C.defaultdict(C.Counter)
        delayed = C.Counter(); multi = C.Counter(); changed = C.Counter(); after = C.Counter(); top = C.defaultdict(C.Counter); ties = 0; perday = C.defaultdict(C.Counter)
        for k, v in E.items():
            gs = [x[3] for x in v]; tk = "TAKEN" in gs; o = "TAKEN" if tk else gs[0]
            first[o] += 1; last["TAKEN" if tk else gs[-1]] += 1; side[k[4]][o] += 1; top[o][k[2]] += 1; perday[k[1]][o] += 1
            for z in set(gs): any_[z] += 1
            if tk and gs[0] != "TAKEN": delayed[gs[0]] += 1
            if tk:
                for z in gs[gs.index("TAKEN") + 1:]:
                    if z != "TAKEN": after[z] += 1
            elif len(set(gs)) > 1: multi[o] += 1; changed[f"{gs[0]}->{gs[-1]}"] += 1
            ties += any(v[i][0] == v[i + 1][0] for i in range(len(v) - 1))
        n = len(E)
        S = {("long" if s > 0 else "short"): {"n": sum(c.values()), "fill": round(c["TAKEN"] / sum(c.values()), 4), "borrow": round(c["BORROW"] / sum(c.values()), 4),
             "fill_ex_borrow": round(c["TAKEN"] / (sum(c.values()) - c["BORROW"]), 4)} for s, c in side.items()}
        R[sc] = dict(raw=sum(map(len, E.values())), opps=n, fills=sum(x[3] == "TAKEN" for v in E.values() for x in v), first_block=dict(first.most_common()),
                     pct={k: round(100 * v / n, 1) for k, v in first.items()}, last_block=dict(last.most_common()), any_block=dict(any_.most_common()), delayed=dict(delayed),
                     after_own_fill=dict(after), blocked_opps_with_2plus_reasons=dict(multi), first_to_last=dict(changed.most_common(12)), same_moment_ties=ties, sides=S,
                     setups=len({k[2] for k in E}), top3={o: round(sum(x for _, x in c.most_common(3)) / sum(c.values()), 3) for o, c in top.items()},
                     day_fill={d: round(c["TAKEN"] / sum(c.values()), 3) for d, c in sorted(perday.items())},
                     fill_ex_1224=round(sum(c["TAKEN"] for d, c in perday.items() if d < "2026-12-24") / sum(sum(c.values()) for d, c in perday.items() if d < "2026-12-24"), 4))
    acc = C.defaultdict(set); accd = C.defaultdict(set)
    for k, v in ev.items():
        for x in v: acc[k[2], k[1]].add(x[1]); accd[k[2]].add(x[1])
    R["setup_days_in_2plus_accounts"] = sum(len(v) > 1 for v in acc.values()); R["setups_seen_in_2plus_accounts_over_window"] = sum(len(v) > 1 for v in accd.values())
    R["setups_seen_in_both_arena_and_graveyard"] = sum(len(v) > 1 and "graveyard" in v for v in accd.values())
    # gate order test: among rows of one setup & poll, which later-gate outcomes coexist with DAILY-STOP / BURST (state gates must be all-or-nothing after onset)
    st = C.defaultdict(list)
    for k, v in ev.items():
        for x in v: st[x[1], k[1], k[2]].append((x[0], x[3], k[4]))
    viol = 0; sd = 0
    for v in st.values():
        s0 = [t for t, z, _ in v if z == "DAILY-STOP"]
        if s0:
            sd += 1; viol += sum(z not in ("DAILY-STOP", "BORROW", "BURST", "HALTED", "MIN-PRICE", "MISSED", "XCHECK") and t > min(s0) for t, z, _ in v)
    R["stopped_setup_days"], R["rows_past_the_stop_gate_after_the_first_stop"] = sd, viol
    json.dump(R, open(f"{H}/v1_counts.json", "w"), indent=1); print(json.dumps(R))
