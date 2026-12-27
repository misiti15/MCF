"""B18 step 2: eligible stocks per sample day (prior-day facts), then 10-minute raw SIP bars for them + SPY, QQQ. SW_DATA=<scratch> python s2_bars.py elig|bars
Educational only - not financial advice."""
import os, sys, time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from multiprocessing import get_context
import numpy as np, pandas as pd, net, lib
D = lib.D; NB = 39
FUND = r"\bETF|\bETN|\bFund|Exchange[- ]Traded|ProShares|iShares|Direxion|SPDR|Invesco|VanEck|Vanguard|WisdomTree|Index\b|\b[23]x\b|-?[123]X |UltraPro|UltraShort|\bBull\b|\bBear\b|Global X|First Trust .*(?:Index|Portfolio)|GraniteShares|T-REX|Defiance|YieldMax|Grayscale|Bitcoin Trust|Gold Trust|Silver Trust|\bVIX\b|\biPath\b|MicroSectors|Warrant|\bUnits?\b|\bRights?\b|Preferred"
KEEP = "PATH ENVX UCTT RLX AMX BBD BAK IVZ IVR WT APTS ET PAA PAGP SUN BPY".split(); DROP = "TVIX XIV ZIV UGAZ DGAZ UWTI DWTI FLGE".split()
def _one(d): return one(d)
def elig():
    d = pd.read_parquet(D + "/daily.parquet").sort_values(["sym", "day"]); a = pd.read_parquet(D + "/assets.parquet").set_index("symbol"); a = a[~a.index.duplicated()]
    s = lib.sample(); cal = pd.concat([x[["date"]].assign(b=i) for i, x in enumerate(lib.spy())], ignore_index=True); ix = {x: i for i, x in enumerate(cal.date)}; blk = cal.b.to_numpy()
    sp = d[d.sym == "SPY"].set_index("day"); d = d[d.day.isin(ix)]; sy = np.array(sorted(d.sym.unique())); si = {x: i for i, x in enumerate(sy)}; M = {}
    r, c = d.sym.map(si).to_numpy(), d.day.map(ix).to_numpy()
    for k in ("o", "h", "l", "c", "rc", "rv"): M[k] = np.full((len(sy), len(ix)), np.nan, np.float32); M[k][r, c] = d[k].to_numpy()
    name = a.name.reindex(sy).fillna("").to_numpy(); fund = pd.Series(name).str.contains(FUND, case=False, regex=True).to_numpy(); fund = (fund & ~np.isin(sy, KEEP)) | np.isin(sy, DROP)
    ar, rr = M["c"][:, 1:].astype(float) / M["c"][:, :-1], M["rc"][:, 1:].astype(float) / M["rc"][:, :-1]
    BAD = np.c_[np.zeros(len(sy), bool), (np.abs(np.log(ar / rr)) > .05) & (np.abs(ar - 1) > np.abs(rr - 1) + .05)]   # adjusted price jumps where the traded price did not: wrong spin-off adjustment
    global one; ETB = pd.Index(sy).isin(a.index[a.easy_to_borrow.astype(bool)]); DEAD = ~pd.Index(sy).isin(a.index[a.status == 'active']); IDX = pd.Index(sy).isin(['SPY', 'QQQ']); big = pd.DataFrame(M['rc'] * M['rv']).T.rolling(20, min_periods=1).mean().max().to_numpy() >= 4e7; keep = np.flatnonzero((big & ~fund) | IDX)
    for k in M: M[k] = M[k][keep]
    BAD, sy, name, fund, ETB, DEAD, IDX = (x[keep] for x in (BAD, sy, name, fund, ETB, DEAD, IDX)); si = {x: i for i, x in enumerate(sy)}; print(len(sy), 'symbols that can ever be eligible', flush=True)
    def one(date):
        t = ix[date]; b0 = np.flatnonzero(blk == blk[t])[0]
        lo = max(b0, t - 61); C = M["c"][:, lo:t].astype(float); R = C[:, 1:] / C[:, :-1] - 1; m = R[si["SPY"]]; n = np.isfinite(R).sum(1); need = min(60, t - 1 - lo)
        ok = (n == need) & (need >= 20) & ~BAD[:, lo + 1:t].any(1)                                                    # after the locked block the memory starts short: at least 20 returns
        x = m - m.mean(); Z = np.where(ok[:, None], R, 0); beta = (Z * x).sum(1) / (x * x).sum(); y = Z - Z.mean(1, keepdims=True); r2 = (y * x).sum(1) ** 2 / np.maximum((y * y).sum(1) * (x * x).sum(), 1e-12)
        w = slice(max(b0, t - 20), t); adv = np.nanmean(M["rc"][:, w] * M["rv"][:, w], 1); rc = M["rc"][:, t - 1]; pc = M["c"][:, t - 1]
        H, L, P = M["h"][:, t - 20:t], M["l"][:, t - 20:t], M["c"][:, t - 21:t - 1]; atr = np.mean(np.fmax(H, P) - np.fmin(L, P), 1) / pc
        e = ok & (rc >= 5) & (adv >= 5e7) & ~fund & ~((name == "") & (r2 > .7)) & np.isfinite(atr); e |= IDX
        j = np.flatnonzero(e); return pd.DataFrame(dict(date=date, sym=sy[j], beta=np.clip(beta[j], .2, 3), braw=beta[j], nret=need, rc=rc[j], adv=adv[j], atrp=atr[j], prev=pc[j] / M["c"][j, t - 2] - 1, prevm=m[-1], gap=M["o"][j, t] / pc[j] - 1, etb=ETB[j], dead=DEAD[j]))
    with get_context("fork").Pool(3) as p: E = pd.concat(p.map(_one, list(s.date), chunksize=20)); E = E.sort_values(["date", "adv", "dead", "sym"]).drop_duplicates(["date", "rc", "adv"]); E.to_parquet(D + "/elig.parquet")   # same company under an old and a new ticker
    print(len(E), E.groupby("date").size().describe(), E.dead.mean(), s.groupby([lib.period(s.date), "use"]).size())
def job(a):
    day, sy = a; r = []
    for i in range(0, len(sy), 250):
        off = pd.Timestamp(day, tz="America/New_York"); x = net.pages("bars", sy[i:i + 250], (off + pd.Timedelta(minutes=570)).isoformat(), (off + pd.Timedelta(minutes=959)).isoformat(), timeframe="10Min", adjustment="raw")
        z = off.tz_convert("UTC").hour * 60
        for k, v in x.items():
            o = np.full((3, NB), np.nan, np.float32)
            for b in v:
                j = (int(b["t"][11:13]) * 60 + int(b["t"][14:16]) - z - 570) // 10
                if 0 <= j < NB: o[:, j] = b["o"], b["c"], b["v"]
            r.append((day, k, o))
    return r
def batch(b):
    with ThreadPoolExecutor(4) as ex: r = [y for x in ex.map(job, b) for y in x]
    f = f"{D}/bars/{b[0][0]}.npz"; np.savez(f, day=np.array([x[0] for x in r]), sym=np.array([x[1] for x in r]), x=np.stack([x[2] for x in r])); return len(r)
def bars():
    t = pd.Timestamp.now(tz="America/New_York"); assert t.dayofweek > 4 or not 565 <= t.hour * 60 + t.minute <= 965, "market hours"
    os.makedirs(D + "/bars", exist_ok=True); E = pd.read_parquet(D + "/elig.parquet"); J = [(d, sorted(g.sym)) for d, g in E.groupby("date")]; B = [J[i:i + 8] for i in range(0, len(J), 8)]; B = [b for b in B if not os.path.exists(f"{D}/bars/{b[0][0]}.npz")]; t0 = time.time(); n = 0
    with ProcessPoolExecutor(4) as ex:
        for i, k in enumerate(ex.map(batch, B)): n += k; print(i, len(B), n, round(time.time() - t0), flush=True) if i % 10 == 0 else None
    print("done", n, round(time.time() - t0))
if __name__ == "__main__": {"elig": elig, "bars": bars}[sys.argv[1]]()
