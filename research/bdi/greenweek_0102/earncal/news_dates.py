"""Parse company-announced earnings-release dates out of the Alpaca news scan (news_scan.py output).
Keeps rows whose first date in headline+summary falls in 2027-01-04..2027-02-27 and whose text is about scheduling
a results release. Usage: python news_dates.py <scan.jsonl ...> <out.csv>. Educational only - not financial advice."""
import json, re, sys
import pandas as pd
MON = "January|February|Jan\\.?|Feb\\.?"
DRX = re.compile(rf"\b({MON})\s+(\d{{1,2}})(?:st|nd|rd|th)?(?:,?\s+(2027))?\b|\b(\d{{1,2}})\s+({MON})\s+(2027)\b")
SCHED = re.compile(r"(schedul|to (report|announce|release|host|hold|issue|publish|webcast)|date for|announces? .*(date|conference call|release|webcast)|sets? .*date|will (report|announce|release|host|hold))", re.I)
PAST = re.compile(r"\b(reported|posted|beat|missed|following (its|the) (earnings|results))\b", re.I)
BMO = re.compile(r"(before|prior to|ahead of) (the )?(u\.s\. )?(stock )?(financial )?market(s)? open|pre-?market|before the (opening )?bell|morning", re.I)
AMC = re.compile(r"after (the )?(u\.s\. )?(stock )?(financial )?market(s)? clos|after the (closing )?bell|after (the )?close|post-?market|afternoon", re.I)
rows = []
for f in sys.argv[1:-1]:
    for l in open(f):
        x = json.loads(l)
        if len(x["symbols"] or []) != 1: continue            # one-company releases only
        t = (x["headline"] or "") + " | " + (x["summary"] or "")
        if not SCHED.search(x["headline"] or "") or PAST.search(x["headline"] or ""): continue
        if not re.search(r"(earnings|results)", t, re.I): continue
        ds = []
        for m in DRX.finditer(t):
            mon, day = (m.group(1), m.group(2)) if m.group(1) else (m.group(5), m.group(4))
            d = pd.Timestamp(2027, 1 if mon.lower().startswith("jan") else 2, 1) + pd.Timedelta(days=int(day) - 1) if int(day) <= 31 else None
            if d is not None and d.month == (1 if mon.lower().startswith("jan") else 2): ds.append(d)
        ds = [d for d in ds if pd.Timestamp("2027-01-04") <= d <= pd.Timestamp("2027-02-27")]
        if not ds or x["created"][:10] < "2026-11-20": continue
        rows.append(dict(symbol=x["symbols"][0], report_date=ds[0].strftime("%Y-%m-%d"), n_dates=len(set(ds)),
                         session_news="bmo" if BMO.search(t) else "amc" if AMC.search(t) else "",
                         announced=x["created"][:10], news_id=x["id"], headline=(x["headline"] or "")[:160]))
df = pd.DataFrame(rows).sort_values("announced").drop_duplicates("symbol", keep="last").sort_values(["report_date", "symbol"])
df.to_csv(sys.argv[-1], index=False); print(len(df), "symbols with an announced date")
