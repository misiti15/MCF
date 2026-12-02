"""ROUND 9 book: in-play selection + small indicator ensembles -> trades priced at real quotes, LIVE-L cost.
A config: sel (in-play score), K (top-K in-play names of the day by that score, ranks known at 09:45), fam (signal
family), k (vote threshold where used), win (first, last decision minute after 09:30), H (hold), sides.
Each selected name trades at most once a day: the first decision time in the window where the family's signal is
non-zero, in that direction. Entry at the real quote at g + 2 s (long buys the ask, short sells the bid), exit at the
real quote at the exit grid time + 2 s (15:55 cap). Cost = LIVE-L non-spread (r6lib.nonspread); 'lr8' = the same
without the b x w term. R = net bps / w, w = max(10 bps, 2 sigma30 sqrt(minutes held)).
Educational only - not financial advice."""
import numpy as np, pandas as pd
import r9lib as L

HOLDS = (15, 30, 60, 120, 240, "close")
SELS = ("agap", "gapz", "rv15", "pm", "rx", "comp")


def sgn(x):
    return np.sign(np.nan_to_num(np.asarray(x, float)))


def prep(R):
    """add per-hold long / short gross, cost, R arrays (columns) to the decision rows."""
    R = R.copy()
    mid = (R.bid + R.ask) / 2
    R["spr_bps"] = (R.ask - R.bid) / mid * 1e4
    for H in HOLDS:
        xb, xa, hm = R[f"xb_{H}"], R[f"xa_{H}"], R[f"hm_{H}"]
        w = np.maximum(10.0, 2.0 * R.sig_bps * np.sqrt(hm))
        gl = (xb - R.ask) / R.ask * 1e4
        gs = (R.bid - xa) / R.bid * 1e4
        mm = ((xb + xa) / 2 - mid) / mid * 1e4
        R[f"w_{H}"] = w; R[f"mm_{H}"] = mm
        R[f"gL_{H}"] = gl; R[f"gS_{H}"] = gs
        R[f"cL_{H}"] = L.cost_bps(R.px, w, 1); R[f"cS_{H}"] = L.cost_bps(R.px, w, -1)
        R[f"bw_{H}"] = L.R6.bterm(R.px) * w
    votes = np.stack([sgn(R.gap), sgn(R.vwap), R.orb.to_numpy(float), sgn(R.rs_spy), sgn(R.rs_sec),
                      R.ema.to_numpy(float)], 1)
    R["v6"] = votes.sum(1)
    R["v8"] = R.v6 + sgn(R.r15) + sgn(R.spy)
    return R


def signal(R, fam, k=None):
    g = sgn(R.gap)
    if fam == "mom6":            # 6 votes: gap, VWAP side, OR break, RS vs SPY, RS vs sector, EMA trend
        return np.where(np.abs(R.v6) >= k, sgn(R.v6), 0)
    if fam == "fade6":
        return np.where(np.abs(R.v6) >= k, -sgn(R.v6), 0)
    if fam == "mom8":            # + last-15-min return and SPY trend
        return np.where(np.abs(R.v8) >= k, sgn(R.v8), 0)
    if fam == "fade8":
        return np.where(np.abs(R.v8) >= k, -sgn(R.v8), 0)
    if fam == "gapgo":           # gap direction confirmed by OR break, VWAP side, RS vs sector, rising volume
        ok = (R.orb == g) & (sgn(R.vwap) == g) & (sgn(R.rs_sec) == g) & (R.rvt >= k) & (g != 0)
        return np.where(ok, g, 0)
    if fam == "gapfade":         # failed OR break in the gap direction, back across VWAP, RS vs SPY against the gap
        ok = (R.ofail == -g) & (sgn(R.vwap) == -g) & (sgn(R.rs_spy) == -g) & (g != 0)
        return np.where(ok, -g, 0)
    if fam == "pullback":        # trend (VWAP, RS vs SPY, EMA agree) + pullback toward EMA20 on a falling last 15 min
        t = sgn(R.vwap)
        ok = (t != 0) & (sgn(R.rs_spy) == t) & (R.ema == t) & (t * R.pb < k) & (t * R.r15 < 0)
        return np.where(ok, t, 0)
    if fam == "vwaprev":         # stretched from VWAP with volume fading -> back toward VWAP
        ok = (np.abs(R.vwap) >= k) & (R.rvt < 1.0)
        return np.where(ok, -sgn(R.vwap), 0)
    raise ValueError(fam)


def topk(R, sel, K):
    """the day's top-K pool names by the in-play score (ranks among all liquid names, known at 09:45)."""
    names = R[R.kind == "inplay"][["date", "sym", f"k_{sel}"]].drop_duplicates(["date", "sym"])
    names = names.sort_values(["date", f"k_{sel}"], ascending=[True, False]).groupby("date").head(K)
    return set(zip(names.date, names.sym))


def trades_rsz(R, cfg):
    """fixed decision time g: z = rs_sec / (sigma30 sqrt(g)); the N largest |z| of the day's top-K in-play names,
    side = sign(z) (mom) or -sign(z) (fade), kept only if |v6| >= k in that direction (k = 0: no filter)."""
    H = cfg["H"]; g = cfg["g"]
    M = R[pd.Series(list(zip(R.date, R.sym)), index=R.index).isin(topk(R, cfg["sel"], cfg["K"]))]
    z = M.rs_sec / (M.sig_bps / 1e4 * np.sqrt(M.g))
    S = M[(M.g == g) & np.isfinite(M[f"gL_{H}"]) & np.isfinite(M[f"gS_{H}"]) & np.isfinite(z)]
    z = z.loc[S.index]
    side = np.sign(z) * (1 if cfg["dir"] == "mom" else -1)
    ok = (np.sign(S.v6) * np.sign(z) * S.v6.abs() >= cfg["k"]) if cfg["k"] else pd.Series(True, index=S.index)
    S = S[ok].assign(side=side[ok], az=z.abs()[ok])
    S = S.sort_values(["date", "az"], ascending=[True, False]).groupby("date").head(cfg["N"])
    return price(S[S.side != 0], H)


def trades(R, cfg, sig=None):
    if cfg.get("fam") == "rsz" and sig is None:
        return trades_rsz(R, cfg)
    H = cfg["H"]; a, b = cfg["win"]
    sel = topk(R, cfg["sel"], cfg["K"]) if cfg.get("sel") else None
    m = (R.g >= a) & (R.g <= b)
    if sel is not None:
        m &= pd.Series(list(zip(R.date, R.sym)), index=R.index).isin(sel)
    else:
        m &= R.kind == "base"
    s = signal(R, cfg["fam"], cfg.get("k")) if sig is None else sig
    s = pd.Series(s, index=R.index)
    if cfg.get("sides") == "L":
        s = s.where(s > 0, 0)
    elif cfg.get("sides") == "S":
        s = s.where(s < 0, 0)
    m &= (s != 0) & np.isfinite(R[f"gL_{H}"]) & np.isfinite(R[f"gS_{H}"])
    D = R[m].assign(side=s[m]).sort_values(["date", "sym", "g"]).drop_duplicates(["date", "sym"])
    return price(D, H)


def price(D, H):
    side = D.side.to_numpy()
    lg = side > 0
    gross = np.where(lg, D[f"gL_{H}"], D[f"gS_{H}"])
    cost = np.where(lg, D[f"cL_{H}"], D[f"cS_{H}"])
    w = D[f"w_{H}"].to_numpy()
    mm = side * D[f"mm_{H}"].to_numpy()
    T = pd.DataFrame({"date": D.date.to_numpy(), "sym": D.sym.to_numpy(), "g": D.g.to_numpy(), "side": side,
                      "daytype": D.daytype.to_numpy(), "gross": gross, "mid_move": mm, "spread": gross - mm,
                      "cost": cost, "net": gross - cost, "net_lr8": gross - (cost - D[f"bw_{H}"].to_numpy()), "w": w,
                      "px": D.px.to_numpy(), "spr_bps": D.spr_bps.to_numpy()})
    T["R"] = T.net / T.w
    T["R_lr8"] = T.net_lr8 / T.w
    return T


def random_entry(R, T, cfg, reps=200, seed=0):
    """random-entry control on the same in-play names: for every traded (date, sym) draw a random decision time in
    the config's window and a random side; same hold, same pricing. -> array of mean R per rep."""
    H = cfg["H"]; a, b = cfg.get("rwin", cfg["win"])
    if not len(T):
        return np.array([np.nan])
    key = pd.Series(list(zip(R.date, R.sym)), index=R.index)
    E = R[key.isin(set(zip(T.date, T.sym))) & (R.g >= a) & (R.g <= b) & np.isfinite(R[f"gL_{H}"])
          & np.isfinite(R[f"gS_{H}"])]
    rl = ((E[f"gL_{H}"] - E[f"cL_{H}"]) / E[f"w_{H}"]).to_numpy()
    rs = ((E[f"gS_{H}"] - E[f"cS_{H}"]) / E[f"w_{H}"]).to_numpy()
    grp = pd.factorize((E.date.astype(str) + "|" + E.sym).to_numpy())[0]
    order = np.argsort(grp, kind="stable"); grp = grp[order]; rl = rl[order]; rs = rs[order]
    starts = np.searchsorted(grp, np.arange(grp.max() + 1)); cnt = np.diff(np.append(starts, len(grp)))
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(reps):
        pick = starts + (rng.random(len(starts)) * cnt).astype(int)
        side = rng.random(len(starts)) < 0.5
        out.append(np.where(side, rl[pick], rs[pick]).mean())
    return np.array(out)
