"""ROUND 10 book: concentration on a combined momentum score, market-neutral pairing / ETF hedges, path exits.
Pricing (all at real NBBO quotes at grid time + 2 s; long buys the ask and sells the bid, short the reverse):
  stock leg   gross = realised quote-to-quote bps; cost = LIVE-L non-spread (r6lib.nonspread: 1 bp cushion,
              max(1 bp, $0.01) exit, SEC/TAF/CAT, b x w live market-exit slippage, 1.2 bp borrow on shorts)
  hedge leg   (pair = 'spy' / 'sec') the opposite side in SPY (ratio beta60) or the best-correlated SPDR sector ETF
              (ratio beta60 to that ETF), ratio clipped to [0, 2], same entry / exit times, its own real spread and
              its own LIVE-L non-spread cost with w_h = max(10, 2 sigma30_etf sqrt(H)); expressed in stock-notional bps
  R           = (stock net + ratio x hedge net) / w,  w = max(10 bps, 2 sigma30 sqrt(H)), H = planned minutes held
              (time stops: to the exit time; path exits and TC: to 15:55)
  LR8 + spread (secondary) = the same without the two b x w terms.
Selection:
  score 'abs'   S = mean of clip(z_rs,+-3)/3, clip(z_ret,+-3)/3, clip(vwap,+-3)/3, orb  (in [-1, 1])
  score 'rank'  S = mean of the four inputs' centred cross-sectional ranks (2 x pct-rank - 1) among the day's top-K
                in-play names at that decision time (orb ties share a rank)
  agree         all four inputs have the sign of S
  time          a fixed decision time g, or 'scan': each name's first qualifying decision in 10:00-11:30, the day's N
                earliest (ties by |S|)
  pair 'none'   the N largest |S| (>= theta), either side;  'bal': the N largest S >= theta long AND the N most
                negative S <= -theta short, as many pairs as both sides allow (no trade if one side is empty);
                'spy' / 'sec': as 'none' plus the ETF hedge leg.
Educational only - not financial advice."""
import numpy as np, pandas as pd
import r10lib as L

RULES = ["T60", "T120", "T240", "TC", "TR1", "TR2", "TR3", "VW", "VWTR2", "ST"]
HOLD = {"T60": 60, "T120": 120, "T240": 240}


def needed_keys(R, rules=RULES, hedge=True, sides=("L", "S")):
    keys = set(zip(R.date, R.sym, R.g))
    for r in rules:
        for t in sides:
            keys |= set(zip(R.date, R.sym, R[f"x_{r}_{t}"]))
    if hedge:
        for e in (R.sector.where(R.sector.isin(L.SECTORS), "SPY"), pd.Series("SPY", index=R.index)):
            keys |= set(zip(R.date, e, R.g))
            for r in rules:
                for t in sides:
                    keys |= set(zip(R.date, e, R[f"x_{r}_{t}"]))
    return keys


def leg(bid_e, ask_e, bid_x, ask_x, side):
    """realised gross bps (long buys ask / sells bid) and mid move bps, signed by side."""
    gl = (bid_x - ask_e) / ask_e * 1e4
    gs = (bid_e - ask_x) / bid_e * 1e4
    me, mx = (bid_e + ask_e) / 2, (bid_x + ask_x) / 2
    return np.where(side > 0, gl, gs), side * (mx / me - 1) * 1e4


def price(T, QC, rule, pair="none", keep_all=False):
    """T: selected rows with a 'side' column. -> trade table with R (LIVE-L) and R_lr8."""
    if not len(T):
        return pd.DataFrame(columns=["date", "sym", "g", "side", "R", "R_lr8"])
    s = T.side.to_numpy()
    tag = np.where(s > 0, "L", "S")
    xq = np.where(s > 0, T[f"x_{rule}_L"].to_numpy(), T[f"x_{rule}_S"].to_numpy()).astype(int)
    g = T.g.to_numpy()
    H = (xq - g) if rule in HOLD else (385 - g)
    w = np.maximum(10.0, 2.0 * T.sig_bps.to_numpy() * np.sqrt(H))
    d, sy = T.date.to_numpy(), T.sym.to_numpy()
    be, ae = QC.arrays(d, sy, g); bx, ax = QC.arrays(d, sy, xq)
    gross, mm = leg(be, ae, bx, ax, s)
    px = T.px.to_numpy()
    cost = L.nonspread(px, w, s); bw = L.bterm(px) * w
    net, net8 = gross - cost, gross - (cost - bw)
    hnet = np.zeros(len(T)); hnet8 = np.zeros(len(T))
    if pair in ("spy", "sec"):
        if pair == "spy":
            e = np.full(len(T), "SPY", object); ratio = np.clip(T.beta.to_numpy(), 0, 2)
            epx, esig = T.spy_px.to_numpy(), T.spy_sig_bps.to_numpy()
        else:
            e = T.sector.where(T.sector.isin(L.SECTORS), "SPY").to_numpy(); ratio = np.clip(T.bsec.to_numpy(), 0, 2)
            epx, esig = T.sec_px.to_numpy(), T.sec_sig_bps.to_numpy()
        hb, ha = QC.arrays(d, e, g); hbx, hax = QC.arrays(d, e, xq)
        hg, _ = leg(hb, ha, hbx, hax, -s)
        wh = np.maximum(10.0, 2.0 * np.nan_to_num(esig, nan=1.0) * np.sqrt(H))
        hc = L.nonspread(epx, wh, -s); hbw = L.bterm(epx) * wh
        hnet = ratio * (hg - hc); hnet8 = ratio * (hg - (hc - hbw))
        ok = np.isfinite(hnet)
    else:
        ok = np.ones(len(T), bool)
    ok &= np.isfinite(net)
    out = pd.DataFrame({"date": d, "sym": sy, "g": g, "x": xq, "side": s, "daytype": T.daytype.to_numpy(),
                        "gross": gross, "mid_move": mm, "spread": gross - mm, "cost": cost, "hedge": hnet,
                        "net": net + hnet, "net_lr8": net8 + hnet8, "w": w, "px": px,
                        "spr_bps": (ae - be) / ((ae + be) / 2) * 1e4, "be": be, "ae": ae, "bx": bx, "ax": ax})
    out["R"] = out.net / out.w; out["R_lr8"] = out.net_lr8 / out.w
    out["mid_R"] = out.mid_move / out.w; out["spread_R"] = -out.spread / out.w; out["cost_R"] = out.cost / out.w
    out["hedge_R"] = out.hedge / out.w
    if keep_all:
        return out.assign(ok=ok)
    return out[ok].reset_index(drop=True)


def topk(R, sel, K):
    n = R[["date", "sym", f"k_{sel}"]].drop_duplicates(["date", "sym"])
    n = n.sort_values(["date", f"k_{sel}"], ascending=[True, False]).groupby("date").head(K)
    return set(zip(n.date, n.sym))


def scored(R, sel, K, score):
    """rows of the day's top-K in-play names with the combined momentum score S and agreement flag."""
    key = pd.Series(list(zip(R.date, R.sym)), index=R.index)
    M = R[key.isin(topk(R, sel, K))].copy()
    comps = {"z_rs": M.z_rs.clip(-3, 3) / 3, "z_ret": M.z_ret.clip(-3, 3) / 3, "vwap": M.vwap.clip(-3, 3) / 3,
             "orb": M.orb.astype(float)}
    if score == "abs":
        X = pd.DataFrame(comps)
    else:
        X = pd.DataFrame({k: 2 * M.groupby(["date", "g"])[k].rank(pct=True) - 1 for k in ("z_rs", "z_ret", "vwap", "orb")})
        X = X.where(M.groupby(["date", "g"]).sym.transform("size") > 1, 0.0)
    M["S"] = X.mean(axis=1)
    sg = np.sign(M.S)
    M["agree"] = (np.sign(pd.DataFrame(comps)).eq(sg, axis=0)).all(axis=1) & (sg != 0)
    return M[np.isfinite(M.S)]


def select(M, time, N, theta, agree, pair, sides="LS"):
    """-> rows with 'side'."""
    q = M[(M.S.abs() >= theta) & (M.S != 0)]
    if agree:
        q = q[q.agree]
    q = q.assign(side=np.sign(q.S).astype(int), aS=q.S.abs())
    if sides == "L":
        q = q[q.side > 0]
    elif sides == "S":
        q = q[q.side < 0]
    if time == "scan":
        q = q.sort_values(["date", "sym", "g"]).drop_duplicates(["date", "sym"])
        order = ["date", "g", "aS"]; asc = [True, True, False]
    else:
        q = q[q.g == time]
        order = ["date", "aS"]; asc = [True, False]
    q = q.sort_values(order, ascending=asc)
    if pair != "bal":
        return q.groupby("date").head(N)
    Lg = q[q.side > 0].groupby("date").head(N); Sg = q[q.side < 0].groupby("date").head(N)
    Lg = Lg.assign(_k=Lg.groupby("date").cumcount()); Sg = Sg.assign(_k=Sg.groupby("date").cumcount())
    nL = Lg.groupby("date").size(); nS = Sg.groupby("date").size()
    npair = pd.concat([nL, nS], axis=1).fillna(0).min(axis=1)
    Lg = Lg[Lg._k < Lg.date.map(npair)]; Sg = Sg[Sg._k < Sg.date.map(npair)]
    return pd.concat([Lg, Sg]).drop(columns="_k")


def trades(R, QC, cfg, M=None):
    if M is None:
        M = scored(R, cfg["sel"], cfg["K"], cfg["score"])
    S = select(M, cfg["time"], cfg["N"], cfg["theta"], cfg["agree"], cfg["pair"], cfg.get("sides", "LS"))
    return price(S, QC, cfg["rule"], cfg["pair"])


def random_entry(R, QC, T, cfg, reps=200, seed=0):
    """random-entry control: for every traded (date, sym) a random decision time in the whole 10:00-11:30 window and a
    random side; same exit rule, same hedge, same pricing. Pairs ('bal') are randomised leg by leg (unhedged).
    -> array of mean R per rep."""
    if not len(T):
        return np.array([np.nan])
    key = pd.Series(list(zip(R.date, R.sym)), index=R.index)
    E = R[key.isin(set(zip(T.date, T.sym)))]
    rr = {}
    for s in (1, -1):
        P = price(E.assign(side=s), QC, cfg["rule"], cfg["pair"] if cfg["pair"] != "bal" else "none")
        rr[s] = P.set_index(["date", "sym", "g"]).R
    J = pd.concat([rr[1].rename("rl"), rr[-1].rename("rs")], axis=1).dropna().reset_index()
    grp = pd.factorize(J.date.astype(str) + "|" + J.sym)[0]
    order = np.argsort(grp, kind="stable"); grp = grp[order]
    rl, rs = J.rl.to_numpy()[order], J.rs.to_numpy()[order]
    starts = np.searchsorted(grp, np.arange(grp.max() + 1)); cnt = np.diff(np.append(starts, len(grp)))
    # one draw per traded (date, sym) occurrence, weighted like the system's trades
    occ = T.groupby(["date", "sym"]).size()
    ids = pd.Series(np.arange(len(starts)), index=pd.MultiIndex.from_arrays(
        [J.date.to_numpy()[order][starts], J.sym.to_numpy()[order][starts]]))
    rep_ids = np.repeat(ids.reindex(occ.index).dropna().astype(int).to_numpy(),
                        occ.reindex(ids.reindex(occ.index).dropna().index).to_numpy())
    rng = np.random.default_rng(seed); out = []
    for _ in range(reps):
        pick = starts[rep_ids] + (rng.random(len(rep_ids)) * cnt[rep_ids]).astype(int)
        side = rng.random(len(rep_ids)) < 0.5
        out.append(np.where(side, rl[pick], rs[pick]).mean())
    return np.array(out)


def price_table(R, QC, rules=RULES, hedges=("none", "spy", "sec")):
    """every row priced for every rule x side x hedge (rows aligned with R's index) -> dict (rule, side, hedge) ->
    DataFrame(R, R_lr8, mid_R, spread_R, cost_R, hedge_R, ok)."""
    out = {}
    for r in rules:
        for s in (1, -1):
            for h in hedges:
                P = price(R.assign(side=s), QC, r, h, keep_all=True)
                P.index = R.index
                out[(r, s, h)] = P[["R", "R_lr8", "mid_R", "spread_R", "cost_R", "hedge_R", "ok", "x"]]
    return out


def lookup(PT, S, rule, pair):
    """trades for selected rows S (with 'side') from a price table."""
    h = pair if pair in ("spy", "sec") else "none"
    parts = []
    for s in (1, -1):
        idx = S.index[S.side == s]
        if len(idx):
            parts.append(PT[(rule, s, h)].loc[idx].assign(date=S.date.loc[idx].values, sym=S.sym.loc[idx].values,
                                                           g=S.g.loc[idx].values, side=s,
                                                           daytype=S.daytype.loc[idx].values))
    if not parts:
        return pd.DataFrame(columns=["date", "R", "R_lr8", "side", "ok"])
    T = pd.concat(parts)
    return T[T.ok.astype(bool)]
