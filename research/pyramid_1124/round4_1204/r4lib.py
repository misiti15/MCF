"""Pyramid round 4 (2026-12-04/05) shared helpers. Engine = the lab-label engine of the 2-year screen
(mcf.research.setup_lab outcome labels on research/history2y 5-minute frames: R = 0.25 x daily ATR, target/stop first
touch on 5-minute bars, timed exit 15:55), re-costed with LIVE-L (primshorts_1126 cells_live.json, as steady_1201) and
LR8 alongside. No new simulator: entries/outcomes are the screen's own labels (ENG1-A).
Windows: FIT = 2024-10 + 2025-03..2025-09; CHECK = 2025-10-01..2026-12-03; T2 = 2023-01-03..2024-09-13 (rebuilt
tonight from GET-only SIP bars, 488 names = the retained list of every earlier T2 + 4 ETFs).
Locked block 2024-11-01..2025-02-28 is NEVER read (history2y lib refuses it; asserted on every load).
Educational only - not financial advice."""
from __future__ import annotations
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as pads

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "research" / "history2y"))
import lib as HL  # noqa: E402
T1DATA = Path("/home/user/MCF/research/history2y/data")
T2DATA = Path(os.environ.get("R4_T2", "/tmp/claude-0/s/804116598332/scratchpad/t2/data"))
HT = Path("/home/user/MCF/research/bdi/cwt/test_b/data/headtail.parquet")
T2HEAD = Path(os.environ.get("R4_T2HEAD", "/tmp/claude-0/s/804116598332/scratchpad/t2/head.parquet"))
ETB = Path(os.environ.get("R4_ETB", "/tmp/claude-0/s/804116598332/scratchpad/borrow/etb_rate.parquet"))
LOCK = ("2024-11-01", "2025-02-28")
CELLS = json.load(open(ROOT / "research/primshorts_1126/cells_live.json"))
PB = [5, 10, 20, 50, 100, 1e9]; PBL = ["5-10", "10-20", "20-50", "50-100", "100+"]
GEOMS = {"t1s1": (1.0, 1.0), "t05s1": (0.5, 1.0), "t1s05": (1.0, 0.5)}
BASE = ["symbol", "date", "tod", "close", "high", "low", "gap", "fromOpen", "atr_d", "adv20"]


def split_of(d):
    d = np.asarray(d).astype(str)
    return np.select([(d >= "2023-01-03") & (d <= "2024-09-13"), (d >= "2024-10-01") & (d <= "2024-10-31"),
                      (d >= "2025-03-01") & (d <= "2025-09-30"), (d >= "2025-10-01") & (d <= "2026-12-03")],
                     ["T2", "FIT", "FIT", "CHECK"], "OUT")


def no_locked(dates):
    d = pd.Series(np.asarray(list(dates)).astype(str))
    assert not ((d >= LOCK[0]) & (d <= LOCK[1])).any(), "locked block row found"


def months(win):
    if win == "T2":
        return sorted(p.name.split("=", 1)[1] for p in (T2DATA / "frames").glob("month=*"))
    HL.DATA = T1DATA
    ms = [m for m in HL.months() if m not in HL.LOCKED_MONTHS]
    return [m for m in ms if (win == "T1") or (win == "FIT" and (m == "2024-10" or "2025-03" <= m <= "2025-09"))
            or (win == "CHECK" and m >= "2025-10")]


def load_month(month, cols=None, context=True, head=False):
    """frames of one month (T1 or T2 by date), only `cols` (+ BASE + labels), context joined; head rows (09:35-09:45
    5-minute bars, close/high/low/vwapDistPct) appended when head=True (CWT rules)."""
    t2 = month <= "2024-09"
    HL.DATA = T2DATA if t2 else T1DATA
    assert month not in HL.LOCKED_MONTHS
    want = None
    if cols is not None:
        lab = [f"{k}_{s}_{g}" for k in ("r", "win") for s in ("long", "short") for g in GEOMS]
        want = list(dict.fromkeys(BASE + list(cols) + lab))
        have = pads.dataset(str(HL.DATA / "frames" / f"month={month}"), format="parquet").schema.names
        want = [c for c in want if c in have]
    f = HL.load_month(month, columns=want, context=context)
    f["symbol"] = f["symbol"].astype(str); f["date"] = f["date"].astype(str)
    if t2:
        f = f[(f.date >= "2023-01-03") & (f.date <= "2024-09-13")]
    no_locked(f["date"].unique())
    if head:
        f = with_head(f, head_rows(month, t2))
    return f.reset_index(drop=True)


def head_rows(month, t2):
    a = pd.Timestamp(month + "-01")
    src = T2HEAD if t2 else HT
    ht = pd.read_parquet(src, filters=[("date", ">=", a), ("date", "<", a + pd.offsets.MonthBegin(1))])
    ht = ht[ht["tod"] < 950].copy()
    ht["symbol"] = ht["symbol"].astype(str); ht["date"] = pd.to_datetime(ht["date"]).dt.date.astype(str)
    return pd.DataFrame({"symbol": ht["symbol"], "date": ht["date"], "tod": ht["tod"].astype(int), "close": ht["c"],
                         "high": ht["h"], "low": ht["l"], "vwapDistPct": (ht["c"] / ht["vwap"] - 1) * 100, "_head": True})


def with_head(f, h):
    h = h.merge(f[["symbol", "date"]].drop_duplicates(), on=["symbol", "date"], how="inner")
    x = pd.concat([f.assign(_head=False), h], ignore_index=True)
    for c in ("gap", "atr_d", "adv20"):  # day constants for the head rows
        if c in x:
            x[c] = x.groupby(["symbol", "date"])[c].transform("max" if c != "gap" else "first")
    x = x.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    x["_head"] = x["_head"].fillna(False).astype(bool)
    return x


def chain(sym, date, tod, refire=False, cooldown=1):
    """first qualifying bar per symbol-day, or a refire chain (next hit >= cooldown bars after the previous ENTRY)."""
    key = np.char.add(np.char.add(np.asarray(sym).astype(str), "|"), np.asarray(date).astype(str))
    if not len(key):
        return np.zeros(0, int)
    first = np.r_[True, key[1:] != key[:-1]]
    if not refire:
        return np.flatnonzero(first)
    bn = ((np.asarray(tod) // 100) * 60 + np.asarray(tod) % 100) // 5
    keep, last = [], None
    for i in range(len(key)):
        if first[i] or bn[i] - last >= cooldown:
            keep.append(i); last = bn[i]
    return np.asarray(keep, int)


def livel_cost(price, width_bps, kind):
    price = np.asarray(price, float); w = np.asarray(width_bps, float); kind = np.asarray(kind).astype(str)
    pb = pd.cut(price, PB, labels=PBL, right=False).astype(str)
    a = np.empty(len(price)); b = np.empty(len(price))
    for p in PBL + ["nan"]:
        for k in ("market", "stop", "target"):
            m = (pb == p) & (kind == k)
            if m.any():
                ab = CELLS.get(f"{p}|{k}", CELLS[f"*|{k}"])
                a[m], b[m] = ab[0], ab[1]
    return a / w + b


def lr8_cost(price, width_bps, kind, side):
    p = np.asarray(price, float); w = np.asarray(width_bps, float) * p / 1e4; kind = np.asarray(kind).astype(str)
    ex = np.where(kind == "stop", np.maximum(0.02, 4e-4 * p), np.where(kind == "market", np.maximum(0.01, 1e-4 * p), 0.0))
    fees = 20.6e-6 * p + 0.000195 + 2 * 0.00005
    return (1e-4 * p + ex + fees) / w


def outcomes(sig, geom, side):
    """sig rows hold close, atr_d and the label columns of their bar. Returns gross R, kind, LIVE-L net, LR8 net."""
    up, dn = GEOMS[geom]
    s = "long" if side == 1 else "short"
    R = 0.25 * sig["atr_d"].to_numpy(float); px = sig["close"].to_numpy(float)
    r = sig[f"r_{s}_{geom}"].to_numpy(float); win = sig[f"win_{s}_{geom}"].to_numpy(float)
    gross = r + 2 * 0.01 / R
    kind = np.where(win == 1, "target", np.where(np.isclose(gross, -dn, atol=1e-6), "stop", "market"))
    wbps = R / px * 1e4
    borrow = np.where(side == -1, 1.2e-4 * px / R, 0.0)
    net = gross - livel_cost(px, wbps, kind) - borrow
    net8 = gross - lr8_cost(px, wbps, kind, side) - borrow
    return gross, kind, net, net8


_ETB = None


def etb_ok(sym):
    global _ETB
    if _ETB is None:
        _ETB = pd.read_parquet(ETB)["rate"]
    return np.asarray(pd.Series(np.asarray(sym)).map(_ETB).fillna(0).to_numpy() >= 0.9)


def dstats(r, dates):
    r = np.asarray(r, float); dates = np.asarray(dates).astype(str)
    n = len(r)
    if not n:
        return dict(n=0)
    d = pd.Series(r).groupby(dates).sum()
    nd = len(d); tot = r.sum()
    o = dict(n=n, days=nd, avg=round(r.mean(), 4), tot=round(tot, 1))
    if nd > 2:
        o["day_t"] = round(d.mean() / (d.std(ddof=1) / np.sqrt(nd)), 2)
        b = d.idxmax(); top2 = d.nlargest(2).index
        nb = (dates == b).sum(); n2 = np.isin(dates, top2).sum()
        o["wo_best"] = round((tot - d.max()) / max(n - nb, 1), 4)
        o["wo_top2"] = round((tot - d.nlargest(2).sum()) / max(n - n2, 1), 4)
        o["best_share"] = round(d.max() / tot, 3) if tot > 0 else None
        o["green_days"] = round((d > 0).mean(), 3)
    return o


def summarize(T, col="net"):
    """T: trades with date, net, net8, gross, win(kind=='target'), split."""
    out = {}
    for w in ("FIT", "CHECK", "T2"):
        x = T[T.split == w]
        st = dstats(x[col], x.date)
        if len(x):
            st["lr8"] = round(x["net8"].mean(), 4); st["gross"] = round(x["gross"].mean(), 4)
            st["win"] = round((x["net"] > 0).mean(), 3)
        out[w] = st
    return out
