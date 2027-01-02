import os
import sqlite3, json, sys, collections
import pandas as pd
D=os.environ.get('WK08_JOURNALS', 'journals')
A={"primary":"journal.db","testing":"journal-testing.db","testing2":"journal-testing2.db","explore1":"journal-explore1.db","livelab":"journal-livelab.db","testingd":"journal-testingd.db","testinge":"journal-testinge.db","testingf":"journal-testingf.db","gen":"journal-gen.db","graveyard":"journal-graveyard.db"}
def sig(a, d0, d1='9999'):
    c=sqlite3.connect(f"file:{D}/{A[a]}?mode=ro",uri=True)
    q=pd.read_sql("select substr(day,1,10) day, ts, symbol, strategy, side, status, reason, info, ref_price, stop, entry_price, qty, bar_index from signals where run_id=1 and day>=? and day<=?",c,params=(d0,d1)); c.close(); q['account']=a; return q
if __name__=="__main__":
    for a in A:
        s=sig(a,'2026-12-24','2026-12-31')
        print(a, sorted(s.day.unique()), len(s))
        r=s[s.status.isin(['skipped','rejected'])].reason.fillna('').str.replace(r'[0-9.]+','#',regex=True).str[:45]
        print('   ', dict(r.value_counts().head(14)))
        print('   status', dict(s.status.value_counts()))
