"""Round 4 robustness check of the W2 lead (and W1) on 1-minute bars: the same trades (entry = decision-bar close),
stop = entry + R (R = 0.5 x daily ATR) first, gap-through filled at the worse of open/stop, W1 target only when traded
through by >= $0.01 (bench10 / Workbench rule), flat at the 15:55 open; LIVE-L + borrow. Not a new configuration.
    python minute_check.py W2DIR T1MIN T2MIN OUT.json        Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import r4lib as L

if __name__ == "__main__":
    w2, t1m, t2m = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    W = pd.concat([pd.read_parquet(p) for p in sorted(w2.glob("w2_*.parquet"))], ignore_index=True)
    W = W[W.cfg.isin(["W1", "W2"])].reset_index(drop=True)
    out = []
    for sym, g in W.groupby("symbol"):
        rows = []
        for src in (t1m, t2m / "1Min" if (t2m / "1Min").exists() else t2m):
            p = src / f"{sym}.parquet"
            if p.exists():
                b = pd.read_parquet(p); b.index = pd.DatetimeIndex(b.index).tz_convert("America/New_York"); rows.append(b)
        if not rows:
            continue
        b = pd.concat(rows).sort_index(); b = b[~b.index.duplicated()]
        d = b.index.strftime("%Y-%m-%d").to_numpy(); hm = (b.index.hour * 100 + b.index.minute).to_numpy()
        L.no_locked(np.unique(d))
        O, H, Lo, C = (b[k].to_numpy(float) for k in ("open", "high", "low", "close"))
        for _, t in g.iterrows():
            ix = np.flatnonzero(d == t.date)
            if not len(ix):
                continue
            hh = hm[ix]
            tod = int(t.tod); m_end = (tod // 100) * 60 + tod % 100
            last = ix[hh < tod]
            if not len(last):
                continue
            e = C[last[-1]]                       # close of the decision bar's last minute
            R = t.risk_bps * t.price / 1e4        # same risk as the label engine
            stop = e + R; tgt = e - R if t.cfg == "W1" else -np.inf
            w = ix[(hh >= tod) & (hh < 1555)]
            px, kind = None, "market"
            for k in w:
                if H[k] >= stop:
                    px, kind = max(O[k], stop), "stop"; break
                if Lo[k] <= tgt - 0.01:
                    px, kind = tgt, "target"; break
            if px is None:
                f = ix[hh >= 1555]
                px = O[f[0]] if len(f) else C[ix[-1]]
            gross = (e - px) / R
            wb = R / e * 1e4
            net = gross - L.livel_cost([e], [wb], [kind])[0] - 1.2e-4 * e / R
            out.append(dict(cfg=t.cfg, date=t.date, split=t.split, entry_label=t.price, entry_1m=e, gross=gross, kind=kind,
                            net=net, net_label=t.net))
    X = pd.DataFrame(out)
    res = {}
    for c in ("W1", "W2"):
        res[c] = {}
        for wnd in ("FIT", "CHECK", "T2"):
            x = X[(X.cfg == c) & (X.split == wnd)]
            st = L.dstats(x.net, x.date)
            st.update(n_label=int(((W.cfg == c) & (W.split == wnd)).sum()), label_avg_same_rows=round(x.net_label.mean(), 4) if len(x) else None,
                      gross=round(x.gross.mean(), 4) if len(x) else None,
                      entry_match=round(float((np.abs(x.entry_1m / x.entry_label - 1) < 1e-4).mean()), 3) if len(x) else None)
            res[c][wnd] = st
            print(c, wnd, st, flush=True)
    json.dump(res, open(sys.argv[4], "w"), indent=1, default=float)
