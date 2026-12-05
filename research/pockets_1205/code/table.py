import json
O = "/tmp/claude-0/s/804116598332/scratchpad/pk/out/"
live = {("x".join(r["feats"]) + ":" + "|".join(r["cell"])): r for r in json.load(open(O + "live_cells_rl.json"))}
B = {}
for q in ("1", "2", "3", "4"):
    for k, v in json.load(open(O + f"bench_queue{q}.json")).items(): B[k] = (q, v)
def f(x, k, p=3):
    v = x.get(k); return "—" if v is None else (f"{v:+.{p}f}" if isinstance(v, float) else str(v))
rows = ["| pocket | lane | live D n / avg / w/o best / day t / green / med day | live C (same) | T3 n / avg / w/o best / best-day share / day t / green / med day | T2 (same) | 2024-26 n / avg | pooled day t | verdict |", "|---|---|---|---|---|---|---|---|---|"]
lane = {"1": "PREREG near-miss / NEG", "2": "A3", "3": "A4 relative", "4": "A5 info"}
for k, (q, v) in B.items():
    if k == "BASE": continue
    L = live.get(k, {}); D, C = L.get("D", {}), L.get("C", {})
    def w(x): return f'{x.get("n")} / {f(x,"avg")} / {f(x,"wo_best")} / {f(x,"best_share")} / {f(x,"day_t",2)} / {f(x,"green_days",2)} / {f(x,"med_day",2)}' if x.get("n") else "—"
    t3, t2, t1, po = v.get("T3", {}), v.get("T2", {}), v.get("T1", {}), v.get("POOL", {})
    ok = all(x.get("n") and x["avg"] > 0 and x.get("wo_best", -1) > 0 and (x.get("best_share") or 9) < 0.5 for x in (t3, t2)) and po.get("day_t", 0) >= 2 and t1.get("avg", -1) >= 0 and po.get("tps", 0) >= 0.1
    rows.append(f'| {k} | {lane[q]} | {D.get("n")} / {f(D,"avg")} / {f(D,"wo_best")} / {f(D,"day_t",2)} / g{f(D,"green",2)} / md{f(D,"med_day",1)} | {C.get("n")} / {f(C,"avg")} / {f(C,"wo_best")} / {f(C,"day_t",2)} / g{f(C,"green",2)} / md{f(C,"med_day",1)} | {w(t3)} | {w(t2)} | {t1.get("n")} / {f(t1,"avg")} | {f(po,"day_t",2)} | {"PASS" if ok else "fail"} |')
b = B["BASE"][1] if "BASE" in B else json.load(open(O + "bench_queue1.json"))["BASE"]
print("\n".join(rows))
