import numpy as np, pandas as pd
from scipy import stats
RNG=np.random.default_rng(20261218)
def spear(x,y):
    m=np.isfinite(x)&np.isfinite(y); return stats.spearmanr(x[m],y[m]).statistic if m.sum()>=5 else np.nan
def boot(f, df, B=2000):
    v=[]; n=len(df)
    for _ in range(B):
        i=RNG.integers(0,n,n); v.append(f(df.iloc[i]))
    v=np.array(v,float); v=v[np.isfinite(v)]
    return (np.percentile(v,2.5),np.percentile(v,97.5)) if len(v) else (np.nan,np.nan)
def summary(df, src, label):
    d=df.dropna(subset=[src,'live_avg']).copy()
    x,y=d[src].to_numpy(float),d.live_avg.to_numpy(float)
    w=d.live_n.to_numpy(float)/(d.live_n.to_numpy(float)+150)  # shrink toward 0 info
    out=dict(source=label,setups=len(d),live_trades=int(d.live_n.sum()),src_mean=x.mean(),live_mean=y.mean(),
      live_wmean=np.average(y,weights=d.live_n),
      spear_avg=spear(x,y), spear_avg_ci=boot(lambda q: spear(q[src].to_numpy(float),q.live_avg.to_numpy(float)),d),
      spear_wo=spear(x,d.live_wo_best.to_numpy(float)),
      haircut_mean=np.mean(y-x), haircut_ci=boot(lambda q: np.mean(q.live_avg-q[src]),d),
      haircut_trade_w=np.average(y-x,weights=d.live_n))
    pos=x>0
    out.update(n_src_pos=int(pos.sum()), hit_pos=(y[pos]>0).mean() if pos.any() else np.nan,
       hit_neg=(y[~pos]>0).mean() if (~pos).any() else np.nan, base_live_pos=(y>0).mean())
    # OLS slope weighted by n
    if len(d)>=8:
        b=np.polyfit(x,y,1,w=np.sqrt(d.live_n)); out.update(slope=b[0],intercept=b[1])
        out['slope_ci']=boot(lambda q: np.polyfit(q[src],q.live_avg,1,w=np.sqrt(q.live_n))[0],d,1000)
    return out
def fmt(o):
    f=lambda v: f"{v:+.3f}" if isinstance(v,(float,np.floating)) and np.isfinite(v) else str(v)
    ci=lambda c: f"[{c[0]:+.2f}, {c[1]:+.2f}]"
    return (f"| {o['source']} | {o['setups']} | {o['live_trades']:,} | {f(o['src_mean'])} | {f(o['live_mean'])} | {f(o['spear_avg'])} {ci(o['spear_avg_ci'])} | {f(o['spear_wo'])} | "
            f"{f(o['haircut_mean'])} {ci(o['haircut_ci'])} | {o['n_src_pos']}: {o['hit_pos']*100 if np.isfinite(o['hit_pos']) else float('nan'):.0f}% | {o['hit_neg']*100:.0f}% | {o['base_live_pos']*100:.0f}% | "
            f"{f(o.get('slope',np.nan))} {ci(o['slope_ci']) if 'slope_ci' in o else ''} |")
HDR=("| source | setups | live trades | src avg R (mean) | live avg R (mean) | Spearman vs live avg [95% CI] | Spearman vs live w/o best day | "
     "haircut live-src (mean) [CI] | src>0: n, live>0 rate | live>0 rate when src<=0 | live>0 base rate | slope live~src [CI] |\n|"+"---|"*12)
