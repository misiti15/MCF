import sys,os,glob; S=sys.argv[1]; W=S+'/screen/w'; os.chdir(W); sys.path[:0]=[W+'/research/history2y',W]
import pandas as pd, build_frames as BF
d=pd.concat([pd.read_parquet(f) for f in glob.glob(str(BF.DATA/'daily_parts/*.parquet'))],ignore_index=True); d.to_parquet(BF.DATA/'daily.parquet',index=False)
print(len(d),d.symbol.nunique(),min(d.date),max(d.date)); BF.build_context(sys.argv[2].split(','))
