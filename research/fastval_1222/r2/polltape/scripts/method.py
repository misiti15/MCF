"""POLLTAPE method: build a prediction for one configuration (T, E, Q, B) from the join table.
Educational only - not financial advice. Research only."""
import sys, functools
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import *

C0 = pd.read_parquet(HERE + "/data/cand.parquet")
C0 = C0[(C0.kind == "lot") | (C0.skip_why.fillna("").str.contains("not shortable|ETB", regex=True) & (C0.side == -1))].reset_index(drop=True)
C0["risk"] = (C0.entry - C0.stop).abs()
C0["cost"] = (C0.r_raw - C0.r).fillna(0)
day0 = pd.to_datetime(C0.date).dt.tz_localize(NY)
C0["sig_s"] = (SM._utc(C0.signal_time).dt.tz_convert(NY) - day0).dt.total_seconds()
C0["exit_s"] = (SM._utc(C0.exit_time).dt.tz_convert(NY) - day0).dt.total_seconds()
C0["ent0_s"] = (SM._utc(C0.entry_time).dt.tz_convert(NY) - day0).dt.total_seconds() + np.where(C0.kind == "lot", 0, 15)
for c in ("ent_T1g", "ent_T1q", "ent_T3g", "ent_T3q"):
    C0[c + "_s"] = (SM._utc(C0[c]).dt.tz_convert(NY) - day0).dt.total_seconds()
C0["flat"] = C0.exit_reason.astype(str).str.contains("flatten|eod", regex=True)
ETBD = pd.read_csv(FV + "/r1/livepath/etb_dated.csv")
ETBS = set(zip(ETBD.day.astype(str).str[:10], ETBD.symbol))
C0["etb_dated"] = [(d, s) in ETBS for d, s in zip(C0.date, C0.symbol)]

VQ = pd.concat([pd.read_parquet(FV + "/r1/vendors/quotes.parquet"), pd.read_parquet(HERE + "/data/quotes_new.parquet")])
VQ["t"] = SM._utc(VQ.t).dt.floor("ms")
QD = {(s, t): (b, a) for s, t, b, a in zip(VQ.symbol, VQ.t, VQ.bid, VQ.ask)}

P = pd.read_parquet(HERE + "/data/polls.parquet")
P["tsec"] = P.t.str[:2].astype(int) * 3600 + P.t.str[3:5].astype(int) * 60 + P.t.str[6:8].astype(int)
P["lmm"] = P.lm.str[:2].astype(int) * 60 + P.lm.str[3:5].astype(int)
PT = {k: (g.tsec.to_numpy(), g.lmm.to_numpy()) for k, g in P.sort_values("tsec").groupby(["account", "date"])}
P["acc_r"] = P.rr.fillna(0) + P.ur.fillna(0)
HALT = {}
for (a, d), g in P.sort_values("tsec").groupby(["account", "date"]):
    if a != "primary" and d < "2026-12-02":
        continue
    h = g[g.acc_r <= -20]
    if len(h):
        HALT[(a, d)] = int(h.tsec.iloc[0])
M = pd.read_parquet(HERE + "/data/marks_1min.parquet")
MK = {k: (g.mm.to_numpy(), g.close.to_numpy()) for k, g in M.sort_values("mm").groupby(["date", "symbol"])}


def touch(sym, t_utc, buy):
    b, a = QD.get((sym, t_utc), (np.nan, np.nan))
    return a if buy else b


def _apply_T(C, T):
    if T == "T0":
        C["ent_s"] = C.ent0_s; C["dec_s"] = C.sig_s
        C["q_t"] = SM._utc(C.entry_time) + pd.to_timedelta(np.where(C.kind == "lot", 30, 45), unit="s")
        return C
    k, lag = T[1], T[2]
    src = "3" if k == "3" else "1"
    C = C[C[f"ent_T{src}{lag}_s"].notna()].copy()
    if k in ("2", "3"):
        C = C[~C[f"lost{src}"]]
    C["ent_s"] = C[f"ent_T{src}{lag}_s"]; C["dec_s"] = C[f"t{src}"].astype(float)
    C["q_t"] = SM._utc(C[f"ent_T{src}{lag}"]).dt.floor("ms")
    return C


def _apply_E(C, E):
    sh = C.side == -1
    base = E.rstrip("r")
    if base == "E0":
        drop = pd.Series(False, index=C.index)
    elif base == "E1":
        drop = sh & C.borrow_ok.eq(False)
    elif base == "E2":
        drop = sh & np.where(C.snap_age > 5, C.etb_dated, C.borrow_ok.eq(False))
    else:  # E3
        drop = sh & (C.borrow_ok.eq(False) | C.etb_dated)
    C = C[~drop]
    if not E.endswith("r"):
        C = C[C.kind == "lot"]
    else:
        C = C[(C.kind == "lot") | C.borrow_ok.eq(True)]
    return C


def _apply_Q(C, Q, const=0.0):
    C = C.copy()
    if Q == "Q0":
        C["rq"] = C.r; C["eq"] = C.entry
        return C
    e = np.array([touch(s, t, sd > 0) for s, t, sd in zip(C.symbol, C.q_t, C.side)], float)
    e = np.where(np.isfinite(e), e, C.entry)
    rq = C.r - C.side * (e - C.entry) / C.risk
    fx = C.flat.values
    ft = [(pd.Timestamp(f"{d} 15:55", tz=NY) + pd.Timedelta(seconds=57)).tz_convert("UTC").floor("ms") for d in C.date]
    x = np.array([touch(s, t, sd < 0) if f else np.nan for s, t, sd, f in zip(C.symbol, ft, C.side, fx)], float)
    x = np.where(np.isfinite(x), x, C.exit)
    rq = rq + np.where(fx, C.side * (x - C.exit) / C.risk, 0.0)
    C["rq"] = rq + (const if Q == "Q3" else 0.0); C["eq"] = e
    return C


def _latch_group(g, polls, use_open, date, sym_marks):
    """g: lots of one setup-account-day sorted by ent_s. Returns kept index list."""
    tsec, lmm = polls
    keep = []
    acc = []  # (ent_s, exit_s, rq, side, eq, risk, cost, symbol)
    for i, row in zip(g.index, g.itertuples()):
        lim = row.dec_s
        ps = (tsec <= lim)
        fired = False
        if acc and ps.any():
            tt = tsec[ps]; ll = lmm[ps]
            tot = np.zeros(len(tt))
            for (es, xs, rq, sd, eq, rk, cs, sym) in acc:
                tot += np.where(tt >= xs, rq, 0.0)
                if use_open and rk > 0:
                    mm, cl = sym_marks.get((date, sym), (None, None))
                    if mm is not None:
                        op = (tt >= es) & (tt < xs)
                        if op.any():
                            j = np.searchsorted(mm, ll[op], side="right") - 1
                            px = np.where(j >= 0, cl[np.clip(j, 0, None)], eq)
                            tot[op] += sd * (px - eq) / rk - cs
            fired = (tot <= -2.0).any()
        if fired:
            break
        keep.append(i)
        acc.append((row.ent_s, row.exit_s, row.rq, row.side, row.eq, row.risk, row.cost, row.symbol))
    return keep


def _apply_B(C, B):
    if B == "B0":
        return C
    use_open = B in ("B2", "B3")
    keep = []
    for (a, d, s), g in C.sort_values("ent_s").groupby(["account", "date", "setup"]):
        if a != "primary" and d < "2026-12-02":
            keep += list(g.index); continue
        polls = PT.get((a, d))
        if polls is None:
            keep += list(g.index); continue
        keep += _latch_group(g, polls, use_open, d, MK)
    C = C.loc[keep]
    if B == "B3":
        h = np.array([HALT.get((a, d), 10 ** 9) for a, d in zip(C.account, C.date)])
        C = C[C.dec_s.values < h]
    return C


def build(T, E, Q, B, const=0.0):
    C = _apply_T(C0.copy(), T)
    C = _apply_E(C, E)
    C = _apply_Q(C, Q, const)
    C = _apply_B(C, B)
    day0 = pd.to_datetime(C.date).dt.tz_localize(NY)
    out = pd.DataFrame({"setup": C.setup, "symbol": C.symbol, "side": C.side, "account": C.account, "date": C.date,
                        "entry_time": day0 + pd.to_timedelta(C.ent_s, unit="s"), "r": C.rq, "kind": C.kind,
                        "exit_reason": C.exit_reason})
    return out.reset_index(drop=True)


COVER = pd.read_csv(BASE + "/tools/replay_aslive_cover.csv"); COVER["date"] = COVER.date.astype(str)
LIVE = SM.load_live()
_bsd = SM.bound_setup_days()
SM.bound_setup_days = lambda: _bsd
