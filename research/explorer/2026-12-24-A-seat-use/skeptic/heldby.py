"""Who held the symbol? Reads info.held_by on every lot-cap / opposite-side skip. Live, run 1, A-H. Exploratory.
Educational only - not financial advice.   python3 heldby.py <scratchpad root>"""
import json, os, sqlite3, sys
from collections import Counter, defaultdict
R = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
AH = dict(H="primary", G="testing", A="testing2", B="explore1", C="livelab", D="testingd", E="testinge", F="testingf")
T3 = {("2026-12-07", "B"), ("2026-12-07", "E"), ("2026-12-15", "C"), ("2026-12-15", "F"), ("2026-12-21", "G"), ("2026-12-21", "D")}
END = {"2026-12-07": "2026-12-11", "2026-12-15": "2026-12-18", "2026-12-21": "2026-12-24"}
rows = []; first = defaultdict(dict); nsig = Counter(); res_n = Counter()
for k, a in AH.items():
    P = f"{R}/data/tree/{a}/setups/"
    for n in sorted(os.listdir(P)):
        if n[:10] < "2026-12-02": continue
        for s, v in json.load(open(P + n))["strategies"].items():
            if v.get("enabled"): first[k].setdefault(s, n[:10])
    c = sqlite3.connect(f"file:{R}/data/tree/{a}/journal.db?mode=ro", uri=True)
    for d, ts, y, s, r, i in c.execute("select day,ts,symbol,strategy,reason,info from signals where run_id=1 and day>='2026-11-30'"):
        nsig[(k, d)] += 1
        if r in ("lot cap", "opposite side held", "twin held"):
            i = json.loads(i) if i else {}
            rows.append(dict(acct=k, day=d, ts=ts, sym=y, setup=s, why=r, held=i.get("held_by"), refire=bool(i.get("refire"))))
o = {"note": "Live (paper, run 1), Testing A-H. Exploratory. Educational only - not financial advice."}
w = [r for r in rows if r["day"] >= "2026-12-07"]
o["skips_since_1207"] = len(w); o["with_held_by"] = sum(bool(r["held"]) for r in w); o["refire"] = sum(r["refire"] for r in w)
def cls(r): 
    h = r["held"] or []
    return "unknown" if not h else "self only" if set(h) == {r["setup"]} else "self + others" if r["setup"] in h else "others only"
o["holder_class_by_account"] = {k: dict(Counter((r["why"] + ": " + cls(r)) for r in w if r["acct"] == k)) for k in AH}
o["holder_class_all"] = dict(Counter(r["why"] + ": " + cls(r) for r in w))
o["distinct_setup_symbol_day"] = len({(r["acct"], r["day"], r["sym"], r["setup"]) for r in w})
o["H_distinct"] = [len([r for r in w if r["acct"] == "H"]), len({(r["day"], r["sym"], r["setup"]) for r in w if r["acct"] == "H"})]
o["H_by_day"] = dict(Counter(r["day"] for r in w if r["acct"] == "H")); o["H_by_setup"] = dict(Counter(r["setup"] for r in w if r["acct"] == "H"))
# newcomers blocking setups already in place, using the logged holder, after the 6 fills
hits = []
for d0, k in sorted(T3):
    new = {s for s, f in first[k].items() if f == d0}
    for r in rows:
        if r["acct"] == k and d0 <= r["day"] <= "2026-12-24" and r["setup"] not in new and set(r["held"] or []) & new: hits.append([k, d0, r["day"], r["sym"], r["setup"][:40], r["why"]])
o["newcomer_blocks_to_window_end"] = hits
# H audit result per 5-session window if a setup's own lots do not count as a skip
days = sorted({d for _, d in nsig}); au = {}
for i in range(4, len(days)):
    W = days[i - 4:i + 1]; n = sum(nsig[("H", d)] for d in W); a = [r for r in rows if r["acct"] == "H" and r["day"] in W]
    au[days[i]] = [n, len(a), round(100 * len(a) / n, 2), sum(cls(r) != "self only" for r in a), round(100 * sum(cls(r) != "self only" for r in a) / n, 2)]
o["H_window_share_all_vs_excluding_self"] = au
json.dump(o, open(HERE + "/heldby.json", "w"), indent=1); print(json.dumps(o, indent=1))
