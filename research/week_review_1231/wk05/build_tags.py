# Educational only — not financial advice
"""WK-05 step 3: two recorded criteria for every open Explorer / Kestrel / Indicator row (a judgment read of each
row's text on 2027-01-02, not a score). Writes QUEUE_TAGS.csv next to this file. Re-run after the queues change:
rows not listed below default to N / N and are marked 'untagged-default' so they can be read by hand.

C1 'could it show >= +0.20R after costs?'  Y = the row tests a tradable rule or entry event WITH a side, scored in R
   or bp after costs, so a result of that size is possible in principle. N = audit, tool, design, forecast of size /
   count, validation re-read, or a row whose own text says the effect is below costs.
C2 'does it bring direction or new information?'  Y = a which-way call, or a data source the setups do not read
   today (options, filings, short interest, restriction / borrow state, halts, news timing, cross-asset, event
   calendars, quoted spreads). N = a re-cut of the journals / bars MCF already has.
"""
import csv, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..", "..")
YY = """B20 B21 B23 B24 B30 B31 B35 B39 B40 B41 B42 B43 B47 B48 B53 B54 B56 B58 B61 B62 B64 B66 B69 B70 B71 B75 B76
B77 B78 B81 KH-12 KH-14 KH-30 KH-36""".split()
NY = """A71 B28 B29 B32 B33 B36 B52 B63 B72 B73 B74 KQ-27 KH-09 KH-11 KH-13 KH-18 KH-26 KH-29 KH-31 KH-33 KH-34 KH-37
KH-38 KH-39 I2 I3 I4 I5 I6 I7 I8 I9 I10 I11 I12 I13 I14 I15 I17 I18 I19 I20""".split()
NOTE = {"B33": "index drift, about 95 events; size known small (B7)", "B46": "day-type neighbour (rule 26): ask first",
        "B86": "day-type neighbour (rule 26): ask first", "B74": "a long-side filter reading (rule 26 neighbour)",
        "B62": "needs SEC filing times: EDGAR blocked (403)", "B36": "needs FINRA short interest: check reachability first",
        "B52": "needs exchange Reg SHO lists: check reachability first", "B66": "row expects a FAIL", "B76": "row expects a FAIL",
        "KQ-04": "resume: panel rebuild needed", "KH-09": "holdout already scored: write-up only"}
rows = []
def add(q, rid, title, status):
    c1, c2, how = ("Y", "Y", "read") if rid in YY else (("N", "Y", "read") if rid in NY else ("N", "N", "read"))
    if rid.startswith("I"):
        how = "read: next-bar direction likelihood by design; lift is in Brier skill, not R"
    rows.append(dict(queue=q, id=rid, status=status[:40], could_show_020R_after_costs=c1, direction_or_new_information=c2,
                     both="Y" if c1 == c2 == "Y" else "N", note=NOTE.get(rid, ""), title=title[:110]))
for l in open(os.path.join(ROOT, "research/explorer/TOPICS.md")):
    c = [x.strip() for x in l.strip().strip("|").split("|")]
    if l.startswith("|") and len(c) >= 3 and c[2].startswith("open"):
        add("Explorer-" + c[0][0], c[0], c[1], c[2])
for l in open(os.path.join(ROOT, "research/explorer/INDICATORS.md")):
    c = [x.strip() for x in l.strip().strip("|").split("|")]
    if l.startswith("|") and len(c) >= 3 and re.match(r"I\d+$", c[0]) and c[2].startswith("open"):
        add("Indicator", c[0], c[1], c[2])
for l in open(os.path.join(ROOT, "research/kestrel/REGISTRY.md")):
    c = [x.strip() for x in l.strip().strip("|").split("|")]
    if l.startswith("|") and len(c) >= 5 and re.match(r"K[MHQ]-\d+$", c[0]) and c[4].startswith("open"):
        add("Kestrel-" + c[1], c[0], c[2], c[4])
with open(os.path.join(HERE, "QUEUE_TAGS.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
from collections import Counter
print(len(rows), Counter(r["queue"] for r in rows))
print(Counter((r["could_show_020R_after_costs"], r["direction_or_new_information"]) for r in rows))
print({q: Counter((r["could_show_020R_after_costs"], r["direction_or_new_information"]) for r in rows if r["queue"] == q) for q in sorted(set(r["queue"] for r in rows))})
known = set(YY) | set(NY); print("ids in lists but not open:", sorted(known - {r["id"] for r in rows}))
