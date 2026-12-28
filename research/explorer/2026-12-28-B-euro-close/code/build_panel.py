"""B20 panel builder: one 5-minute panel per session from the stored SIP 1-minute bar packs (GitHub releases; no Alpaca / MarcoFlow calls).
Source label for everything downstream: "2-year history bars".

Sessions: 2024-09-16..2024-10-31 and 2025-03-04..latest pack. LOCKED BLOCK 2024-11-01..2025-02-28 is never downloaded or read:
  * release tags for 2024-11..2025-02 are never listed; any asset whose name carries a locked date is refused;
  * every parquet's ts min/max is checked from the file footer BEFORE any row is loaded, and again on the loaded rows;
  * 1day packs dated 2025-03-xx are never requested (they could reach back into the block).
March 2025: previous close / ADV / ATR / daily returns come only from EARLIER March 2025 1-minute packs, reduced to a daily proxy
  (09:30-15:59 bars: open, high, low, last close, summed volume; the closing-auction print is not in the minute packs, so the proxy
  close is the 15:59 bar close and proxy volume is a little low = conservative for the dollar-volume screen). Those panels carry
  mar25=1 and n_prior = number of earlier sessions available (1..20). 2025-03-03 has no earlier session and cannot be built.
Universe per session (known the evening before): mean dollar volume (close x volume) of the last 20 earlier sessions >= $3M and
  last close >= $3, traded on the last earlier session, >= 14 earlier daily bars (March 2025: >= min(14, n_prior)); ALWAYS list kept.
Each npz: sym, adv, atr (mean true range, last 14 earlier sessions), pc (previous close), prev (date of pc), n_prior, mar25,
  d_ret [n x 60] prior daily close-to-close returns on COMMON dates d_dates (oldest first, NaN = none; never the session itself),
  o h l c v [n x 78] float32 (bar k starts 09:30 + 5k min ET, NaN = no print), last_min (last print, minutes after 09:30),
  late_share (share of 1-minute rows at/after 13:05), half_day / truncated flags.
Usage: B20_DATA=<dir> python build_panel.py        Educational only - not financial advice."""
import json, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np, pandas as pd, pyarrow.parquet as pq

OUT = os.environ["B20_DATA"]; REPO = "repos/misiti15/mcf/releases"
LOCK0, LOCK1 = "2024-11-01", "2025-02-28"
MONTHS = [f"bars2y-{m}" for m in ["2024-09", "2024-10"] + [f"2025-{k:02d}" for k in range(3, 13)] + [f"2026-{k:02d}" for k in range(1, 11)]] \
    + ["bars-2026-10", "bars-2026-11", "bars-2026-12"]
ALWAYS = ("SPY QQQ IWM XLB XLC XLE XLF XLI XLK XLP XLRE XLU XLV XLY XBI SMH KRE XOP GDX XME VGK EZU FEZ EWU EWG EWQ EWL EWP EWI EWN EWD "
          "EWJ FXI EWT EWY INDA FXE FXB UUP").split()
ADV_MIN, PX_MIN, NRET = 3e6, 3.0, 60
NY = "America/New_York"


def locked(day): return LOCK0 <= day <= LOCK1
def is_mar25(day): return day.startswith("2025-03")
def gh(*a): return subprocess.run(["gh", "api", *a], capture_output=True, check=True).stdout


def read_pack(path):
    """Read a parquet only after its footer says no ts falls in the locked block; re-assert on the rows."""
    md = pq.ParquetFile(path).metadata
    i = [k for k in range(md.num_columns) if md.schema.column(k).name == "ts"][0]
    st = [md.row_group(g).column(i).statistics for g in range(md.num_row_groups)]
    assert all(s is not None and s.has_min_max for s in st), "no ts statistics: refuse to load"
    lo = pd.Timestamp(min(s.min for s in st)).tz_convert(NY).strftime("%Y-%m-%d"); hi = pd.Timestamp(max(s.max for s in st)).tz_convert(NY).strftime("%Y-%m-%d")
    assert hi < LOCK0 or lo > LOCK1, f"LOCKED BLOCK in footer of {path}: {lo}..{hi}"
    d = pd.read_parquet(path); d["symbol"] = d.symbol.astype(str)
    u = pd.Series(d.ts.unique()); d["date"] = d.ts.map(dict(zip(u, u.dt.tz_convert(NY).dt.strftime("%Y-%m-%d"))))
    assert not ((d.date >= LOCK0) & (d.date <= LOCK1)).any(), "LOCKED BLOCK rows loaded"
    return d


def pull(asset_id, name, path):
    day = name[5:15]
    assert not locked(day), f"locked asset {name}"
    assert not (name.startswith("1day-") and is_mar25(day)), f"March 2025 daily pack refused: {name}"
    for k in range(6):
        try:
            b = gh("-H", "Accept: application/octet-stream", f"{REPO}/assets/{asset_id}"); open(path, "wb").write(b); return read_pack(path)
        except AssertionError: raise
        except Exception as e: err = e; time.sleep(3 * 2 ** k)
    raise RuntimeError(err)


def minute_frame(day, asset_id, path):
    m = pull(asset_id, f"1min-{day}.parquet", path)
    assert (m.date == day).all(), f"{day}: minute pack holds other dates"
    t = m.ts.dt.tz_convert(NY); m["mi"] = (t.dt.hour * 60 + t.dt.minute - 570).to_numpy()
    return m[(m.mi >= 0) & (m.mi < 390)]


def mar_daily(x):
    """Phase 1 (March 2025 only): reduce a 1-minute pack to a daily proxy row per symbol."""
    day, i1 = x; f = f"{OUT}/mar25_daily/{day}.parquet"
    if os.path.exists(f): return day, "have"
    assert is_mar25(day); t = f"{OUT}/tmp/{day}.md"
    m = minute_frame(day, i1, t).sort_values(["symbol", "ts"])
    g = m.groupby("symbol").agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"), volume=("volume", "sum")).reset_index()
    g["date"] = day; g.to_parquet(f + ".tmp"); os.rename(f + ".tmp", f); os.remove(t); return day, len(g)


def daily_history(day, id_, tmp):
    """Daily bars strictly before `day` (columns symbol date open high low close volume) + flags."""
    if is_mar25(day):
        fs = sorted(q for q in os.listdir(f"{OUT}/mar25_daily") if q.endswith(".parquet") and q[:10] < day)
        assert fs and all(q.startswith("2025-03") for q in fs), f"{day}: no earlier March 2025 session"
        d = pd.concat([pd.read_parquet(f"{OUT}/mar25_daily/{q}") for q in fs], ignore_index=True)
    else:
        d = pull(id_, f"1day-{day}.parquet", tmp)
    assert not ((d.date >= LOCK0) & (d.date <= LOCK1)).any(), "LOCKED BLOCK rows"
    d = d[d.date < day]                                                     # the pack also holds the session's own daily bar: drop it (no look-ahead)
    assert len(d) and d.date.max() < day
    return d.sort_values(["symbol", "date"]).reset_index(drop=True)


def job(x):
    day, i1, id_ = x; f = f"{OUT}/panel/{day}.npz"
    assert not locked(day)
    if os.path.exists(f): return day, "have"
    t1, t2 = f"{OUT}/tmp/{day}.d", f"{OUT}/tmp/{day}.m"
    d = daily_history(day, id_, t1); dates = sorted(d.date.unique()); last = dates[-1]; n_prior = len(dates)
    g = d.groupby("symbol"); d["pc"] = g.close.shift(1)
    d["tr"] = np.maximum(d.high, d.pc.fillna(d.high)) - np.minimum(d.low, d.pc.fillna(d.low)); d["dv"] = d.close * d.volume; d["ret"] = d.close / d.pc - 1
    g = d.groupby("symbol")
    a = pd.DataFrame(dict(adv=g.dv.apply(lambda s: s.iloc[-20:].mean()), atr=g.tr.apply(lambda s: s.iloc[-14:].mean()), n=g.size(), pc=g.close.last(), last=g.date.last()))
    need = min(14, n_prior) if is_mar25(day) else 14
    keep = a[(a["last"] == last) & (((a.n >= need) & (a.adv >= ADV_MIN) & (a.pc >= PX_MIN)) | a.index.isin(ALWAYS))]
    m = minute_frame(day, i1, t2)
    last_min = int(m.mi.max()); late_share = float((m.mi >= 215).mean())      # 215 = 13:05
    m = m[m.symbol.isin(set(keep.index))].assign(k=lambda z: z.mi // 5).sort_values(["symbol", "ts"])
    b = m.groupby(["symbol", "k"]).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), v=("volume", "sum"))
    have = set(m.symbol); syms = [s for s in keep.index if s in have]
    P = {q: b[q].unstack("k").reindex(index=syms, columns=range(78)).to_numpy(float) for q in "ohlcv"}
    dd = dates[-NRET:]; R = d[d.date.isin(dd)].pivot(index="symbol", columns="date", values="ret").reindex(index=syms, columns=dd).to_numpy(float)
    dr = np.full((len(syms), NRET), np.nan); dr[:, NRET - len(dd):] = R
    ddp = np.array([""] * (NRET - len(dd)) + dd)
    k = keep.loc[syms]
    truncated = last_min < 205                                               # pack stops before 12:55 ET: incomplete, not a real half day
    half = (not truncated) and late_share < 0.15                             # essentially no prints after 13:00
    np.savez_compressed(f + ".tmp.npz", sym=np.array(syms), adv=k.adv.to_numpy(), atr=k.atr.to_numpy(), pc=k.pc.to_numpy(), prev=last, n_prior=n_prior,
                        mar25=int(is_mar25(day)), d_ret=dr.astype("f4"), d_dates=ddp, last_min=last_min, late_share=late_share, half_day=int(half),
                        truncated=int(truncated), **{q: P[q].astype("f4") for q in "ohlcv"})
    os.rename(f + ".tmp.npz", f)
    for t in (t1, t2):
        if os.path.exists(t): os.remove(t)
    return day, len(syms)


def catalog():
    J, nodaily = {}, []
    for tag in MONTHS:
        assert not any(tag.endswith(m) for m in ("2024-11", "2024-12", "2025-01", "2025-02"))
        rid = json.loads(gh(f"{REPO}/tags/{tag}"))["id"]; A = {}; p = 1
        while True:
            z = json.loads(gh(f"{REPO}/{rid}/assets?per_page=100&page={p}")); A.update({q["name"]: q["id"] for q in z}); p += 1
            if len(z) < 100: break
        for n, i in A.items():
            if not n.startswith("1min-"): continue
            day = n[5:15]
            if locked(day): continue
            if is_mar25(day): J[day] = (day, i, None)                        # the March 2025 1day asset id is never even stored
            elif f"1day-{day}.parquet" in A: J[day] = (day, i, A[f"1day-{day}.parquet"])
            else: nodaily.append(day)
    return J, nodaily


def run(fn, items, label):
    bad = []
    with ProcessPoolExecutor(4) as ex:
        F = {ex.submit(fn, v): v[0] for v in items}
        for n, q in enumerate(as_completed(F)):
            try:
                r = q.result()
                if n % 40 == 0: print(label, n, r, flush=True)
            except Exception as e: bad.append(F[q]); print("BAD", label, F[q], repr(e)[:300], flush=True)
    return sorted(bad)


if __name__ == "__main__":
    for s in ("panel", "tmp", "mar25_daily"): os.makedirs(f"{OUT}/{s}", exist_ok=True)
    J, nodaily = catalog(); print("sessions listed", len(J), "no daily pack:", nodaily, flush=True)
    json.dump(dict(listed=sorted(J), nodaily=nodaily), open(f"{OUT}/catalog.json", "w"))
    mar = sorted(k for k in J if is_mar25(k))
    bad1 = run(mar_daily, [(k, J[k][1]) for k in mar], "mar25")
    todo = [v for k, v in sorted(J.items()) if k != mar[0]]                 # first March 2025 session has no earlier session
    bad2 = run(job, todo, "panel")
    for q in os.listdir(f"{OUT}/tmp"): os.remove(f"{OUT}/tmp/{q}")
    json.dump(dict(bad_mar_daily=bad1, bad_panel=bad2), open(f"{OUT}/bad.json", "w")); print("done; bad:", bad1, bad2, flush=True)
