"""B19 step 2: eligible stocks per session from prior-day facts (B18 rules). SW_DATA=<scratch> python s2_elig.py -> elig.parquet (all sessions, ADV >= $30M)
Educational only - not financial advice."""
import sys
from multiprocessing import get_context
import numpy as np, pandas as pd, lib
D = lib.D
FUND = r"\bETF|\bETN|\bFund|Exchange[- ]Traded|ProShares|iShares|Direxion|SPDR|Invesco|VanEck|Vanguard|WisdomTree|Index\b|\b[23]x\b|-?[123]X |UltraPro|UltraShort|\bBull\b|\bBear\b|Global X|First Trust .*(?:Index|Portfolio)|GraniteShares|T-REX|Defiance|YieldMax|Grayscale|Bitcoin Trust|Gold Trust|Silver Trust|\bVIX\b|\biPath\b|MicroSectors|Warrant|\bUnits?\b|\bRights?\b|Preferred"
KEEP = "PATH ENVX UCTT RLX AMX BBD BAK IVZ IVR WT APTS ET PAA PAGP SUN BPY".split(); DROP = "TVIX XIV ZIV UGAZ DGAZ UWTI DWTI FLGE RSX AMJ ARKB BIVV CSJ CIU SCPB IBDP IBDQ IBTD IBTE BSCO BSCP BSCQ BSJP PIN POTX JAGG TSNU OEG MOON HTA".split()
FAKE = {("BTI", "2017"), ("CCEP", "2016"), ("ALV", "2018"), ("PNR", "2018"), ("ETP", "2017"), ("BAM", "2022"), ("VYX", "2023")}      # one-day falls that were corporate actions Alpaca never adjusted: no loser rank that year
CLS = {"GOOG": "GOOGL", "BRK.A": "BRK.B", "FOX": "FOXA", "NWS": "NWSA", "UA": "UAA", "ZG": "Z", "HEI.A": "HEI", "LBTYK": "LBTYA", "RDS.B": "RDS.A", "BELFA": "BELFB", "BH.A": "BH", "TMH": "TM"}
def main():
    d = pd.read_parquet(D + "/daily.parquet"); a = pd.read_parquet(D + "/assets.parquet").set_index("symbol"); a = a[~a.index.duplicated()]; s = lib.cal(); ix = {x: i for i, x in enumerate(s.date)}; blk = s.b.to_numpy()
    d = d[d.day.isin(ix) & (d.rv > 0)]; sy = np.array(sorted(d.sym.unique())); si = {x: i for i, x in enumerate(sy)}; r, c = d.sym.map(si).to_numpy(), d.day.map(ix).to_numpy(); global M, G
    M = {}
    for k in ("o", "h", "l", "c", "rc", "rv"): M[k] = np.full((len(sy), len(ix)), np.nan, np.float32); M[k][r, c] = d[k].to_numpy()
    del d; name = a.name.reindex(sy).fillna("").to_numpy(); fund = pd.Series(name).str.contains(FUND, case=False, regex=True).to_numpy(); fund = (fund & ~np.isin(sy, KEEP)) | np.isin(sy, DROP); spy = si["SPY"]
    ar, rr = M["c"][:, 1:].astype(float) / M["c"][:, :-1], M["rc"][:, 1:].astype(float) / M["rc"][:, :-1]; BAD = np.c_[np.zeros(len(sy), bool), (np.abs(np.log(ar / rr)) > .05) & (np.abs(ar - 1) > np.abs(rr - 1) + .05)]
    G = dict(sy=sy, fund=fund, BAD=BAD, spy=spy, blk=blk, dates=s.date.to_numpy(), noname=name == "", etb=pd.Index(sy).isin(a.index[a.easy_to_borrow.astype(bool)]), dead=~pd.Index(sy).isin(a.index[a.status == "active"]))
    with get_context("fork").Pool(4) as p: E = pd.concat([x for x in p.imap(one, range(22, len(s)), chunksize=40) if x is not None])
    E = E.sort_values(["date", "adv", "dead", "sym"]).drop_duplicates(["date", "rc", "adv"]); E.loc[[(s, y[:4]) in FAKE for s, y in zip(E.sym, E.date)], "ytd"] = np.nan; E.loc[[(s, str(int(y[:4]) - 1)) in FAKE for s, y in zip(E.sym, E.date)], "lastyr"] = np.nan; E["co"] = E.sym.replace(CLS); E = E.sort_values("adv", ascending=False).drop_duplicates(["date", "co"]).drop(columns="co").sort_values(["date", "sym"]); E.to_parquet(D + "/elig.parquet"); print(len(E), E.groupby("date").size().describe(), "dead share", E.dead.mean())
def one(t):
    b0 = int(np.flatnonzero(G["blk"] == G["blk"][t])[0])
    if t - b0 < 22: return None
    lo = max(b0, t - 61); C = M["c"][:, lo:t].astype(float); R = C[:, 1:] / C[:, :-1] - 1; m = R[G["spy"]]; n = np.isfinite(R).sum(1); need = min(60, t - 1 - lo); ok = (n == need) & ~G["BAD"][:, lo + 1:t].any(1)
    x = m - m.mean(); Z = np.where(ok[:, None], R, 0); beta = (Z * x).sum(1) / (x * x).sum(); y = Z - Z.mean(1, keepdims=True); r2 = (y * x).sum(1) ** 2 / np.maximum((y * y).sum(1) * (x * x).sum(), 1e-12)
    V = M["rv"][:, t - 20:t]; P = M["rc"][:, t - 20:t]; adv = (V * P).mean(1); rc = M["rc"][:, t - 1]; pc = M["c"][:, t - 1]; H, L, Q = M["h"][:, t - 20:t], M["l"][:, t - 20:t], M["c"][:, t - 21:t - 1]; atr = np.mean(np.fmax(H, Q) - np.fmin(L, Q), 1) / pc
    e = ok & (rc >= 5) & (adv >= 3e7) & ~G["fund"] & ~(G["noname"] & ((r2 > .7) | ((atr < .004) & (beta < .5)))) & np.isfinite(atr)
    # year-to-date return (prior close against last close of the previous year; 2025 from the first session after the locked block)
    yr = G["dates"][t][:4]; p = np.flatnonzero((np.array([q[:4] for q in G["dates"]]) < yr) & (G["blk"] == G["blk"][t])); base = p[-1] if len(p) else b0; ytd = np.where(G["BAD"][:, base + 1:t].any(1), np.nan, pc / M["c"][:, base] - 1)
    pyr = np.flatnonzero(np.array([q[:4] for q in G["dates"]]) == str(int(yr) - 1)); bb = np.flatnonzero(np.array([q[:4] for q in G["dates"]]) < str(int(yr) - 1)); last = np.full(len(pc), np.nan)
    if len(pyr) and G["blk"][pyr[-1]] == G["blk"][t]: b1 = bb[-1] if len(bb) and G["blk"][bb[-1]] == G["blk"][t] else pyr[0]; last = np.where(G["BAD"][:, b1 + 1:pyr[-1] + 1].any(1), np.nan, M["c"][:, pyr[-1]] / M["c"][:, b1] - 1)      # finished previous year; 2016 from its first session, 2025 from 2025-03-03
    j = np.flatnonzero(e); return pd.DataFrame(dict(date=G["dates"][t], sym=G["sy"][j], beta=np.clip(2 / 3 * beta[j] + 1 / 3, .2, 3), rc=rc[j], adv=adv[j], atrp=atr[j], ytd=ytd[j], lastyr=last[j], pc_adj=pc[j], rng=(M["h"][j, t] - M["l"][j, t]) / pc[j], roff=M["rc"][j, t], rfac=(M["rc"][j, t] / M["c"][j, t]), etb=G["etb"][j], dead=G["dead"][j]))      # rng, roff and rfac are SAME-DAY: rng only screens which 1-minute bars to fetch, rfac only converts split-adjusted to raw units, roff is the official close of the day
if __name__ == "__main__": main()
