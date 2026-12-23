import sys, json, pandas as pd
sys.path.insert(0, sys.argv[1]+'/r3/genfreqfwd')
import score as SC
L,bad=SC.load_ledgers([sys.argv[1]+'/r3/genfreqfwd/ledger/genfreq-2026-12-22.jsonl'],[{"file_sha256":"de3ef3ceb45e1be668fe26613e9bf86792fcce738f988453eadafe9e79a84b08","published":"2026-12-23"}])
ex=L[L.cohort=='EXIST'].iloc[0]['name']; cp=ex+'-WB7'
dates=pd.bdate_range('2026-12-24','2027-01-20').strftime('%Y-%m-%d')
seats=pd.DataFrame({'setup':cp,'date':dates,'seated':1,'active':[i%2 for i in range(len(dates))],'trades':1})
trades=pd.DataFrame({'setup':cp,'date':dates,'r':0.1})
res,D=SC.score(L,seats,trades,set(),'2027-01-21')
print(bad, res['n_rows_seen'], D[['setup','cohort','is_copy','S']].to_dict('records'), res.get('n_primary'))
