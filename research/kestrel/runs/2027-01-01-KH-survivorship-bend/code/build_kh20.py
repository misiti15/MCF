# Educational only — not financial advice
"""Educational only — not financial advice

KH-20 data builder (PREREG.md sections 3-5 and 9).  Research only: a BAR STUDY on "Live session bars"
(bars-2026-10/11/12, 1min + 1day packs of 2026-10-06..2026-12-31) and "2-year history bars" (bars2y-2025-03..
bars2y-2026-10, 1min packs only, to 2026-10-05).  Public GitHub release assets only; no Alpaca request, no order,
no config.  THIS FILE SCORES NOTHING: it prints counts, coverage and missing-data shares only.

Helpers are imported from the byte-identical copies next to this file: build_kh04.py (reduce_arrays,
daily_features, rank_desc, pct_rank) and build_kh03.py (asset listing, download, footer check, minute grid).

Stages (re-runnable / resume-safe)
  list      release assets -> <out>/meta/assets.json
  reduce    per pack session 2025-03-03..2026-12-31: download the 1min pack, footer check BEFORE reading, write
              <out>/daily/<day>.parquet    every pack symbol: minute-built daily bar + the 09:30-09:49 facts
              <out>/catraw/<day>.parquet   every pack symbol: best 90-minute move per side from 09:50
              <out>/meta/<day>.json        session facts + the pack's own metadata (universe list, asked, ...)
            Live sessions only (>= 2026-10-06): also the SAME session's 1day pack ->
              <out>/d1/<day>.parquet       daily bars dated BEFORE the session (the only part features may read)
              <out>/d1own/<day>.parquet    the session's own daily bar (never a feature; rename test / profile)
            and DELETE the raw packs.
  assemble  sessions.csv, assets_snapshot.csv, entities.csv, universe_live.parquet, universe_2y.parquet,
            dropped_per_session.csv, build_counts.json

Universes (PREREG section 4): LIVE block t = TRUE, sl = S-LIST, sr = S-REBUILD; 2Y block p = PACK, pg = P-GONE.
Inside a survivor-style universe everything is rebuilt among the kept names: n_E, both top-25 lists, the
percentile ranks, the repeat flags (from that universe's own earlier lists), the score and the top-50 lists.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import time

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_kh03 as K3  # noqa: E402  (local copy, unchanged)
import build_kh04 as K4  # noqa: E402  (local copy, unchanged; its own "import build_kh03" resolves to the module above)

ROOT = K4.ROOT
LAST_DAY = dt.date(2026, 12, 31)
K3.LAST_DAY = LAST_DAY
K4.LAST_DAY = LAST_DAY
LIVE_FROM = dt.date(2026, 10, 6)
FOOTER_MIN = dt.date(2025, 3, 1)
SNAP_DATE = dt.date(2027, 1, 2)
WARM_END, Y2_END = "2025-04-04", "2026-10-05"
KH04_LAST = "2026-12-23"
FIXED_EXCL = K4.FIXED_EXCL
ADV_LIVE = 95e6                                # LIVE block, daily basis (PREREG section 4)
ADV_2Y = K4.ADV_E                              # 2Y block, minute basis: KH-04's $75M
LN_BREAK = K4.LN_BREAK
BASE9 = K4.BASE9
LAGS = K4.LAGS
EXCHANGES = {"NYSE", "NASDAQ", "ARCA", "AMEX", "BATS"}      # mcf/data/universe.py EXCHANGES
ET = "America/New_York"
RENAME_TOL, RENAME_MIN, RENAME_MIN_SHORT = 0.005, 5, 3
RENAME_STRICT_DEV = 0.001                      # builder deviation, see rename_matches()
COEF_PATH = os.path.join(ROOT, "research", "kestrel", "runs", "2026-12-30-KH-repeat-movers", "frozen",
                         "ranker_coefs.json")
CAT_COLS = ["symbol", "mv_u", "mv_d", "mdec_u", "mdec_d", "mext_u", "mext_d"]

log = K3.log


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ----------------------------------------------------------------------------------------------------------
# reduce
# ----------------------------------------------------------------------------------------------------------
def pack_meta(path: str) -> dict:
    md = pq.ParquetFile(path).schema_arrow.metadata or {}
    return json.loads(md.get(b"mcf_pack", b"{}"))


def download_1day(assets: dict, day: dt.date, dest: str) -> str:
    """The session's own 1day pack.  Live tier only: no 1day pack of the 2-year tier is ever opened."""
    assert LIVE_FROM <= day <= LAST_DAY, f"1day pack of {day} refused (Live tier only)"
    tag = f"bars-{day:%Y-%m}"
    name = f"1day-{day}.parquet"
    assert name in assets.get(tag, {}), f"asset {tag}/{name} not in the release"
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = f"{dest}.{os.getpid()}.tmp"
    for attempt in range(5):
        r = subprocess.run(["curl", "-sSL", "--fail", "--retry", "5", "--retry-delay", "3", "-o", tmp,
                            K3.URL.format(tag=tag, name=name)], capture_output=True, text=True)
        if r.returncode == 0 and os.path.getsize(tmp) == assets[tag][name]:
            os.replace(tmp, dest)
            return dest
        time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"download failed: {tag}/{name}: {r.stderr[:200]}")


def reduce_1day(path: str, day: dt.date) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Split a Live 1day pack into (bars dated before the session, the session's own bar).  Footer first."""
    assert day >= LIVE_FROM, "1day packs before 2026-10-06 are never opened"
    lo, hi = K3.footer_range(path)
    lo_d, hi_d = lo.tz_convert(ET).date(), hi.tz_convert(ET).date()
    assert lo_d >= FOOTER_MIN and lo_d >= dt.date(2026, 5, 20) and hi_d <= day, f"{path}: footer {lo}..{hi} refused"
    d = pd.read_parquet(path)
    d["symbol"] = d["symbol"].astype(str)
    d["date"] = d["ts"].dt.tz_convert(ET).dt.strftime("%Y-%m-%d")
    assert d.date.max() <= str(day) and d.date.min() >= "2026-05-20"
    dup = d.duplicated(["symbol", "date"], keep="last")
    d = d[~dup]
    bad = ~((d.low > 0) & (d.close > 0))
    d = d[~bad].sort_values(["symbol", "date"])
    cols = ["symbol", "date", "open", "high", "low", "close", "volume"]
    prior, own = d.loc[d.date < str(day), cols], d.loc[d.date == str(day), cols]
    st = {"d1_rows": int(len(d)), "d1_symbols": int(d.symbol.nunique()), "d1_dup": int(dup.sum()),
          "d1_badpx": int(bad.sum()), "d1_footer_min_utc": str(lo), "d1_footer_max_utc": str(hi),
          "d1_min_date": d.date.min(), "d1_own_rows": int(len(own))}
    return prior.reset_index(drop=True), own.reset_index(drop=True), st


def reduce_session(day: dt.date, out: str, assets: dict, force: bool = False, raw_1min: str | None = None,
                   raw_1day: str | None = None) -> None:
    """raw_1min / raw_1day: already-downloaded (or deliberately perturbed) packs, used by check_build.py."""
    meta_path = os.path.join(out, "meta", f"{day}.json")
    if os.path.exists(meta_path) and not force:
        return
    assert K4.FIRST_DAY <= day <= LAST_DAY and day >= FOOTER_MIN, f"{day} out of the allowed window"
    t0 = time.time()
    tier, tag = K3.tier_tag(day)
    for sub in ("daily", "catraw", "d1", "d1own", "raw", "meta"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    p1m = raw_1min or K3.download(assets, day, os.path.join(out, "raw", f"1min-{day}.parquet"))
    pm = pack_meta(p1m)
    syms, arr, stats = K3.load_minute_grid(p1m, day)     # footer check (min ts on the session date) before reading
    if not raw_1min:
        os.remove(p1m)
    daily, cat, _, _ = K4.reduce_arrays(syms, arr)
    daily.to_parquet(os.path.join(out, "daily", f"{day}.parquet"), index=False)
    cat[CAT_COLS].to_parquet(os.path.join(out, "catraw", f"{day}.parquet"), index=False)
    pres = ~np.isnan(arr["close"])
    spy_bars = int(daily.n_bars[daily.symbol == "SPY"].sum())
    n_late = int(pres[:, 330:].any(axis=1).sum())
    meta = {"session": str(day), "tier": tier, "release_tag": tag, "full": bool(spy_bars >= 385 and n_late >= 2000),
            "spy_bars": spy_bars, "n_symbols": int(len(syms)), "n_late330": n_late, **stats,
            "pack": {k: v for k, v in pm.items() if not isinstance(v, (list, dict))},
            "pack_lists": {k: v for k, v in pm.items() if isinstance(v, (list, dict))}}
    if tier == "live":
        p1d = raw_1day or download_1day(assets, day, os.path.join(out, "raw", f"1day-{day}.parquet"))
        pmd = pack_meta(p1d)
        prior, own, st = reduce_1day(p1d, day)
        if not raw_1day:
            os.remove(p1d)
        prior.to_parquet(os.path.join(out, "d1", f"{day}.parquet"), index=False)
        own.to_parquet(os.path.join(out, "d1own", f"{day}.parquet"), index=False)
        meta.update(st)
        meta["pack_1day"] = {k: v for k, v in pmd.items() if not isinstance(v, (list, dict))}
    json.dump(meta, open(meta_path + ".tmp", "w"))
    os.replace(meta_path + ".tmp", meta_path)
    log(f"reduce {day} {tier} full={meta['full']} syms={len(syms)} {time.time() - t0:.1f}s")


# ----------------------------------------------------------------------------------------------------------
# assemble: sessions, snapshot
# ----------------------------------------------------------------------------------------------------------
def block_of(s: str) -> str:
    return "warmup" if s <= WARM_END else ("2Y" if s <= Y2_END else "LIVE")


def session_table(red: str, assets: dict, last: str | None = None) -> tuple[pd.DataFrame, dict]:
    rows, lists = [], {}
    for d in K3.pack_days(assets):
        s = str(d)
        if last and s > last:
            continue
        m = json.load(open(os.path.join(red, "meta", f"{s}.json")))
        pk, pl = m.get("pack", {}), m.get("pack_lists", {})
        lists[s] = pl
        reason = FIXED_EXCL.get(s, "") or ("" if m["full"] else "not FULL")
        asked = pk.get("asked")
        rows.append({"session": s, "block": block_of(s), "tier": m["tier"], "good": reason == "", "excluded": reason,
                     "spy_bars": m["spy_bars"], "n_symbols": m["n_symbols"], "n_late330": m["n_late330"],
                     "asked": asked, "no_bars": (asked - pk["symbols"]) if asked is not None and "symbols" in pk else None,
                     "n_universe_meta": len(pl.get("universe", [])) if "universe" in pl else None,
                     "universe_source": pk.get("universe_source", ""), "fetched_at": pk.get("fetched_at", ""),
                     "footer_min_utc": m["footer_min_utc"], "d1_footer_min_utc": m.get("d1_footer_min_utc", ""),
                     "n_pack_meta_symbols": pk.get("symbols")})
    st = pd.DataFrame(rows)
    st["gidx"] = np.where(st.good, st.good.cumsum() - 1, -1)
    after = st.good[::-1].cumsum()[::-1] - st.good.astype(int)      # good pack sessions strictly after this one
    st["dist_sessions"] = after.astype(int)
    st["dist_cal_days"] = [(SNAP_DATE - dt.date.fromisoformat(s)).days for s in st.session]
    st["scored_base"] = st.good & st.block.isin(["2Y", "LIVE"])
    lrank = (st.good & (st.block == "LIVE")).cumsum()                # 1 = first good Live session
    st["scored_repeat"] = st.good & ((st.block == "2Y") | ((st.block == "LIVE") & (lrank >= 6)))
    return st, lists


def load_snapshot(path: str) -> pd.DataFrame:
    """One row per listed symbol with the verdict of mcf/replay/packs.py candidate_assets() on this list.
    candidate_assets() walks the active rows, then the inactive rows, keeps a row when: exchange in EXCHANGES,
    no '.' or '/' in the symbol, (active -> tradable), no partnership ('ptp') attribute; a symbol is a candidate
    when any of its rows is kept."""
    A = pd.read_parquet(path)
    A["symbol"] = A.symbol.astype(str)
    A["attributes"] = A.attributes.fillna("").astype(str)
    A["tradable"] = A.tradable.fillna(False).astype(bool)
    A["ptp"] = A.attributes.str.lower().str.contains("ptp")
    ex_ok = A.exchange.isin(EXCHANGES)
    badch = A.symbol.str.contains(r"[./]", regex=True) | (A.symbol == "")
    nt = (A.status == "active") & ~A.tradable
    A["row_pass"] = ex_ok & ~badch & ~nt & ~A.ptp
    A["row_reason"] = np.select([~ex_ok, badch, nt, A.ptp], ["exchange", "symbol_chars", "not_tradable", "ptp"], "")
    A["_o"] = (A.status != "active").astype(int)
    A = A.sort_values(["symbol", "_o"], kind="stable")
    g = A.groupby("symbol", sort=True)
    S = g.first()[["status", "exchange", "tradable", "ptp", "row_reason"]]
    S["n_rows"] = g.size()
    S["is_candidate"] = g.row_pass.any()
    S["cand_status"] = A[A.row_pass].groupby("symbol").status.first().reindex(S.index)   # status candidate_assets() reports
    S["cand_fail_reason"] = np.where(S.is_candidate, "", S.row_reason)
    return S.drop(columns="row_reason").reset_index()


# ----------------------------------------------------------------------------------------------------------
# assemble: entities (symbols followed through a rename) and who is dropped
# ----------------------------------------------------------------------------------------------------------
def load_daily_all(red: str, sessions: list[str]) -> pd.DataFrame:
    cols = ["symbol", "open", "high", "low", "close", "volume"]
    return pd.concat([pd.read_parquet(os.path.join(red, "daily", f"{s}.parquet"), columns=cols).assign(session=s)
                      for s in sessions], ignore_index=True)


def load_d1_latest(red: str, live_sessions: list[str]) -> pd.DataFrame:
    """Every (symbol, date) daily close of the Live 1day packs, taken from the LATEST pack that holds it
    (own-session bars included).  Used only for the rename test, never for a feature."""
    parts = []
    for s in live_sessions:
        for sub in ("d1", "d1own"):
            p = os.path.join(red, sub, f"{s}.parquet")
            if os.path.exists(p):
                parts.append(pd.read_parquet(p, columns=["symbol", "date", "close"]).assign(ps=s))
    x = pd.concat(parts, ignore_index=True).sort_values(["symbol", "date", "ps"], kind="stable")
    return x.drop_duplicates(["symbol", "date"], keep="last").reset_index(drop=True)


def rename_matches(pk: pd.DataFrame, d1: pd.DataFrame, snap: pd.DataFrame) -> pd.DataFrame:
    """PREREG section 4 rename test.  pk: symbol, session, close (minute-built) for every pack symbol-session.
    For X off today's list: Y on today's list whose daily closes, in a 1day Live pack of a session AFTER X's last
    pack session, are within 0.5% of X's closes on >= 5 dates on which X was in the packs (all common dates if
    fewer than 5, minimum 3), Y not in the packs on those dates.  Names and prices only; no outcome.

    BUILDER DEVIATION (BUILD.md section 5, decided on names and prices only, before any score): the literal rule
    ("literal" column) also accepts chance look-alikes (5 of 50 closes within 0.5% among ~8,000 listed symbols).
    The entity map uses the STRICT rule ("strict" column): the literal rule AND every common date matches AND the
    largest deviation on those dates is <= 0.1% (a renamed symbol carries the SAME price series: every accepted
    match has deviation 0.000000).  y_first_pack is informative only: a successor symbol is often in the 2-year
    packs already, because those packs were rebuilt from the later list and carry the history under the new name."""
    onlist = set(snap.symbol)
    present = set(zip(pk.symbol, pk.session))
    last_pack = pk.groupby("symbol").session.max()
    first_pack = pk.groupby("symbol").session.min()
    xs = sorted(set(pk.symbol) - onlist)
    d1x = d1.set_index(["symbol", "date"]).close
    ycand = d1[d1.symbol.isin(onlist)]
    out = []
    for x in xs:
        L = last_pack[x]
        a = pk.loc[pk.symbol == x, ["session", "close"]].rename(columns={"session": "date", "close": "cx_min"})
        a["cx_d1"] = [d1x.get((x, d), np.nan) for d in a.date]
        a["cx"] = a.cx_d1.fillna(a.cx_min)
        c = ycand[(ycand.ps > L) & ycand.date.isin(a.date)].merge(a[["date", "cx"]], on="date")
        if c.empty:
            continue
        c = c[[(y, d) not in present for y, d in zip(c.symbol, c.date)]]
        if c.empty:
            continue
        c["dev"] = (c.close / c.cx - 1).abs()
        c["hit"] = c.dev <= RENAME_TOL
        g = c.groupby("symbol").agg(n_common=("hit", "size"), n_match=("hit", "sum"))
        g["max_dev"] = c[c.hit].groupby("symbol").dev.max().reindex(g.index)
        ok = (g.n_match >= RENAME_MIN) | ((g.n_common < RENAME_MIN) & (g.n_match == g.n_common)
                                          & (g.n_common >= RENAME_MIN_SHORT))
        g = g[ok].copy()
        g["y_first_pack"] = first_pack.reindex(g.index)
        g["strict"] = (g.n_match == g.n_common) & (g.max_dev <= RENAME_STRICT_DEV)
        g = g.sort_values(["strict", "n_match", "max_dev"], ascending=[False, False, True])
        for rank, (y, r) in enumerate(g.iterrows()):
            out.append({"symbol": x, "successor": y, "rename_match_n": int(r.n_match), "n_common": int(r.n_common),
                        "rename_max_dev": float(r.max_dev), "n_x_dates": int(len(a)), "x_last_pack": L,
                        "y_first_pack": r.y_first_pack, "literal": True, "strict": bool(r.strict),
                        "best": bool(rank == 0 and r.strict), "n_candidates": int(len(g)),
                        "n_strict_candidates": int(g.strict.sum())})
    return pd.DataFrame(out, columns=["symbol", "successor", "rename_match_n", "n_common", "rename_max_dev",
                                      "n_x_dates", "x_last_pack", "y_first_pack", "literal", "strict", "best",
                                      "n_candidates", "n_strict_candidates"])


def build_entities(red: str, st: pd.DataFrame, lists: dict, snap: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    ses = st.session.tolist()
    pk = load_daily_all(red, ses)
    pk["symbol"] = pk.symbol.astype(str)
    live = st[st.tier == "live"].session.tolist()
    d1 = load_d1_latest(red, live)
    rn = rename_matches(pk, d1, snap)
    best = rn[rn.best].set_index("symbol") if len(rn) else rn.set_index("symbol")
    # descriptive profile from the minute-built daily bars of the symbol's own pack sessions (D1 type guess)
    pk = pk.sort_values(["symbol", "session"]).reset_index(drop=True)
    g = pk.groupby("symbol", sort=False)
    pc = g.close.shift()
    pk["trp"] = np.fmax(pk.high - pk.low, np.fmax((pk.high - pc).abs(), (pk.low - pc).abs())) / pk.close * 100
    pk["rn"] = g.cumcount(ascending=False)
    pk["n"] = g.symbol.transform("size")
    c20 = g.close.shift(20)
    pk["ret20"] = pk.close / c20.where(c20.notna(), g.close.transform("first")) - 1
    e = g.agg(first_pack=("session", "min"), last_pack=("session", "max"), n_pack_sessions=("session", "size"))
    e["last10_tr_pct"] = pk[pk.rn < 10].groupby("symbol").trp.mean()
    lastrow = pk[pk.rn == 0].set_index("symbol")
    e["last_price"] = lastrow.close
    e["ret20_last"] = lastrow.ret20.where(lastrow.n >= 2)
    e["n_last20_basis"] = np.minimum(lastrow.n - 1, 20)
    e = e.reset_index()
    sn = snap.set_index("symbol")
    e["on_list"] = e.symbol.isin(sn.index)
    e["successor"] = e.symbol.map(best.successor) if len(best) else None
    e["successor"] = e.successor.where(~e.on_list)
    e["rename_match_n"] = e.symbol.map(best.rename_match_n) if len(best) else np.nan
    e["rename_max_dev"] = e.symbol.map(best.rename_max_dev) if len(best) else np.nan
    e["entity"] = e.successor.fillna(e.symbol)
    ref = e.entity                                       # the symbol whose list row decides (itself or its successor)
    e["list_status"] = np.where(e.on_list, e.symbol.map(sn.status), "off_list")
    e["entity_on_list"] = ref.isin(sn.index)
    e["entity_status"] = ref.map(sn.status).fillna("off_list")
    ent_cand = ref.map(sn.is_candidate).fillna(False).astype(bool)
    e["is_candidate"] = e.symbol.map(sn.is_candidate).fillna(False).astype(bool)
    e["cand_fail_reason"] = np.where(e.on_list, e.symbol.map(sn.cand_fail_reason).fillna(""),
                                     np.where(e.successor.notna(), "off_list_rename_carried", "off_list"))
    e["drop_slist"] = ~e.entity_on_list
    e["drop_srebuild"] = ~ent_cand
    e["drop_pgone"] = (~e.entity_on_list) | (e.entity_status == "inactive")
    ina = set()
    for s, pl in lists.items():
        for k, v in pl.items():
            if "inactive" in k and isinstance(v, list):
                ina |= set(map(str, v))
    e["inactive_now_meta"] = e.symbol.isin(ina)
    e["type_guess"] = np.where(e.last10_tr_pct <= 0.5, "pinned",
                               np.where((e.last_price < 5) | (e.ret20_last <= -0.5), "distress", "other"))
    return e, rn


# ----------------------------------------------------------------------------------------------------------
# assemble: eligible rows
# ----------------------------------------------------------------------------------------------------------
def live_prior_facts(d1: pd.DataFrame) -> pd.DataFrame:
    """Per symbol, from daily bars dated BEFORE the session (the session's own 1day pack, own bar already
    removed): n_daily, prev_close, atr14 (mean of the last 14 true ranges = mcf/features.py atr(daily, 14) at the
    last bar), adv20 (mean close x volume of the last 20 bars), and the pieces of prng / rr5 / pdv / rvol20."""
    d = d1.sort_values(["symbol", "date"]).reset_index(drop=True)
    g = d.groupby("symbol", sort=False)
    pc = g.close.shift()
    d["tr"] = np.fmax(d.high - d.low, np.fmax((d.high - pc).abs(), (d.low - pc).abs()))
    d["dv"] = d.close * d.volume
    with np.errstate(all="ignore"):
        d["brk"] = (np.log(d.open / pc).abs() >= LN_BREAK).fillna(False)
    d["rn"] = g.cumcount(ascending=False)
    n = g.size().rename("n_daily")
    last = d[d.rn == 0].set_index("symbol")
    f = pd.DataFrame({"n_daily": n})
    f["prev_close"], f["tr_prev"], f["dv_prev"], f["prev_date"] = last.close, last.tr, last.dv, last.date
    f["atr14"] = d[d.rn < 14].groupby("symbol").tr.mean().where(n >= 14)
    f["adv20"] = d[d.rn < 20].groupby("symbol").dv.mean().where(n >= 20)
    f["tr5_prev"] = d[d.rn < 5].groupby("symbol").tr.mean().where(n >= 5)
    f["volmean20"] = d[d.rn < 20].groupby("symbol").volume.mean().where(n >= 20)
    f["brk_prior14"] = d[d.rn < 14].groupby("symbol").brk.any()
    return f.reset_index()


def add_facts(u: pd.DataFrame, volden: str) -> None:
    u["atr_pct"] = u.atr14 / u.prev_close
    u["ladv"] = np.log(u.adv20)
    u["prng"] = u.tr_prev / u.atr14
    u["rr5"] = u.tr5_prev / u.atr14
    u["pdv"] = u.dv_prev / u.adv20
    u["gap"] = ((u.o930 - u.prev_close) / u.atr14).abs()
    u["or20"] = (u.hi20 - u.lo20) / u.atr14
    with np.errstate(all="ignore"):
        u["rvol20"] = np.where(u[volden] > 0, u.vol20 / u[volden], np.nan)
    u["fo20"] = ((u.c950 - u.o930) / u.atr14).abs()
    for f in BASE9:
        u[f"{f}_miss"] = u[f].isna()
    u["mv_up"] = u.mv_u / u.atr14
    u["mv_dn"] = u.mv_d / u.atr14


def build_live_rows(red: str, st: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """LIVE block, daily basis: one row per eligible name-session of every good Live session."""
    rows, funnel = [], {"pack_rows": 0, "no_1day_rows": 0, "base_rows": 0, "base_dropped_break": 0,
                        "base_dropped_coverage": 0, "kept": 0, "break_list": []}
    for s, gi in st.loc[st.good & (st.block == "LIVE"), ["session", "gidx"]].itertuples(index=False):
        dm = pd.read_parquet(os.path.join(red, "daily", f"{s}.parquet"))
        cat = pd.read_parquet(os.path.join(red, "catraw", f"{s}.parquet"), columns=["symbol", "mv_u", "mv_d"])
        pf = live_prior_facts(pd.read_parquet(os.path.join(red, "d1", f"{s}.parquet")))
        assert pf.prev_date.max() < s, "a daily bar dated on or after the session reached the features"
        d = dm.merge(pf, on="symbol", how="left").merge(cat, on="symbol", how="left")
        d["session"], d["gidx"] = s, gi
        with np.errstate(all="ignore"):
            d["brk_today"] = (np.log(d.open / d.prev_close).abs() >= LN_BREAK).fillna(False)
            base = (d.n_daily >= 20) & (d.prev_close >= 5) & (d.atr14 / d.prev_close >= 0.01) & (d.adv20 >= ADV_LIVE)
        brk = d.brk_today | d.brk_prior14.fillna(False).astype(bool)
        cover = (d.n20 >= 15) & d.has_late5
        funnel["pack_rows"] += len(d)
        funnel["no_1day_rows"] += int(d.n_daily.isna().sum())
        funnel["base_rows"] += int(base.sum())
        funnel["base_dropped_break"] += int((base & brk).sum())
        funnel["base_dropped_coverage"] += int((base & ~brk & ~cover).sum())
        funnel["break_list"] += [{"session": s, "symbol": a, "today": bool(b)} for a, b in
                                 zip(d.symbol[base & brk], d.brk_today[base & brk])]
        rows.append(d[base & ~brk & cover])
    u = pd.concat(rows, ignore_index=True)
    funnel["kept"] = int(len(u))
    u["symbol"] = u.symbol.astype(str)
    add_facts(u, "volmean20")
    return u.sort_values(["gidx", "symbol"]).reset_index(drop=True), funnel


def build_2y_rows(red: str, st: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """KH-04's build, unchanged (build_kh04.daily_features + the build_universe filter): minute-built daily bars
    chained over ALL good sessions, adv20 >= $75M, break hold 14 sessions.  Returned for every good session from
    index 20 on (the Live dates too: they serve only the minute-basis comparison of the checks)."""
    good = st[st.good].session.tolist()
    W = {"daily": {s: pd.read_parquet(os.path.join(red, "daily", f"{s}.parquet")) for s in good}}
    d = K4.daily_features(W, good)
    d["symbol"] = d.symbol.astype(str)
    k4 = d.session <= KH04_LAST
    counts = {"pack_symbol_sessions_good_to_1223": int(k4.sum()), "pack_symbol_sessions_good": int(len(d))}
    d = d[d.gidx >= 20].copy()
    with np.errstate(all="ignore"):
        base = (d.n_daily >= 20) & (d.prev_close >= 5) & (d.atr14 / d.prev_close >= 0.01) & (d.adv20 >= ADV_2Y)
    cover = (d.n20 >= 15) & d.has_late5
    k4 = d.session <= KH04_LAST
    counts.update(base_rows_to_1223=int((base & k4).sum()),
                  base_dropped_break_hold_to_1223=int((base & d.brk_hold & k4).sum()),
                  base_dropped_coverage_to_1223=int((base & ~d.brk_hold & ~cover & k4).sum()))
    u = d[base & ~d.brk_hold & cover].copy()
    u["hist_gap"] = u.span20 != 20
    cat = pd.concat([pd.read_parquet(os.path.join(red, "catraw", f"{s}.parquet"),
                                     columns=["symbol", "mv_u", "mv_d"]).assign(session=s) for s in good[20:]],
                    ignore_index=True)
    cat["symbol"] = cat.symbol.astype(str)
    u = u.merge(cat, on=["session", "symbol"], how="left")
    add_facts(u, "vol20_mean20")
    return u.sort_values(["gidx", "symbol"]).reset_index(drop=True), counts


# ----------------------------------------------------------------------------------------------------------
# assemble: one universe (everything rebuilt among the kept names)
# ----------------------------------------------------------------------------------------------------------
def load_coefs() -> tuple[float, dict, str]:
    j = json.load(open(COEF_PATH))["holdout"]["main"]["B"]
    assert sorted(j["coef"]) == sorted(f"{f}_pr" for f in BASE9)
    return float(j["intercept"]), {k: float(v) for k, v in j["coef"].items()}, sha256(COEF_PATH)


def add_universe(u: pd.DataFrame, keep: np.ndarray, tag: str, icpt: float, coef: dict) -> None:
    """Writes the per-universe columns <name>_<tag> into u (null where the row is not in the universe).
    Repeat flags: membership of the ENTITY on the universe's own list of good session gidx - k, k = 1..5, inside
    the rows of u only (a lag session that is not in u sets no flag)."""
    x = u.loc[keep, ["gidx", "symbol", "entity", "mv_up", "mv_dn"] + list(BASE9)].copy()
    assert not x.duplicated(["gidx", "entity"]).any(), f"universe {tag}: an entity twice in one session"
    sym = x.symbol.to_numpy().astype(str)
    gs = x.groupby("gidx", sort=False)
    x["n_E"] = gs.symbol.transform("size")
    for f in BASE9:
        x[f"{f}_pr"] = gs[f].transform(K4.pct_rank)
    x["score"] = icpt + sum(coef[f"{f}_pr"] * x[f"{f}_pr"] for f in BASE9)
    allok = np.ones(len(x), bool)
    for col, src in (("rank_up", "mv_up"), ("rank_dn", "mv_dn"), ("_rs", "score"), ("_ro", "or20_pr"),
                     ("_rg", "gap_pr")):
        r = np.zeros(len(x), int)
        v = x[src].to_numpy(float)
        for _, ix in gs.indices.items():
            r[ix] = K4.rank_desc(v[ix], sym[ix], allok[ix])      # rank 1 = largest, ties A-Z, 0 = no finite value
        x[col] = r
    x["y_up"], x["y_dn"] = x.rank_up.between(1, 25), x.rank_dn.between(1, 25)
    x["y"] = x.y_up | x.y_dn
    x["top50_score"], x["top50_or"], x["top50_gap"] = (x[c].between(1, 50) for c in ("_rs", "_ro", "_rg"))
    g0, g1 = int(x.gidx.min()), int(x.gidx.max())
    ents = np.unique(x.entity.to_numpy().astype(str))
    ei = pd.Series(np.arange(len(ents)), index=ents).reindex(x.entity.to_numpy().astype(str)).to_numpy()
    r = x.gidx.to_numpy() - g0
    M = np.zeros((g1 - g0 + 1, len(ents)), bool)
    M[r, ei] = x.y.to_numpy()
    cnt = np.zeros(len(x), int)
    for k in LAGS:
        ok = r - k >= 0
        mem = ok & M[np.maximum(r - k, 0), ei]
        x[f"mem{k}"] = mem
        cnt += mem
    x["cnt5"], x["rep5"] = cnt, cnt > 0
    ints = ["n_E", "rank_up", "rank_dn", "cnt5"]
    bools = ["y", "y_up", "y_dn", "rep5", "top50_score", "top50_or", "top50_gap"] + [f"mem{k}" for k in LAGS]
    floats = [f"{f}_pr" for f in BASE9] + ["score"]
    order = (["n_E", "y", "y_up", "y_dn", "rank_up", "rank_dn"] + [f"{f}_pr" for f in BASE9]
             + [f"mem{k}" for k in LAGS] + ["rep5", "cnt5", "score", "top50_score", "top50_or", "top50_gap"])
    for c in order:
        v = x[c].reindex(u.index)
        u[f"{c}_{tag}"] = v.astype("Int32") if c in ints else (v.astype("boolean") if c in bools else v.astype(float))
    assert set(order) == set(ints + bools + floats)


def overlap_checks(ul: pd.DataFrame, um: pd.DataFrame) -> dict:
    """Names only: the Live block's TRUE universe on the daily basis (ul, tag t) against KH-04's minute basis
    (um, tag m: minute-built daily bars, $75M) on the sessions both have.  No mover rate, no recall."""
    res = []
    for s in sorted(set(ul.session) & set(um.session)):
        a, b = ul[ul.session == s], um[um.session == s]
        ea, eb = set(a.symbol), set(b.symbol)
        ca, cb = set(a.symbol[a.y_t.astype(bool)]), set(b.symbol[b.y_m.astype(bool)])
        ta, tb = set(a.symbol[a.top50_score_t.astype(bool)]), set(b.symbol[b.top50_score_m.astype(bool)])
        res.append({"session": s, "n_E_daily": len(ea), "n_E_minute": len(eb), "E_shared": len(ea & eb),
                    "cat_daily": len(ca), "cat_minute": len(cb), "cat_shared": len(ca & cb),
                    "top50_shared": len(ta & tb)})
    return res


# ----------------------------------------------------------------------------------------------------------
# assemble
# ----------------------------------------------------------------------------------------------------------
LIVE_RAW = ["prev_close", "atr14", "adv20", "n_daily"] + list(BASE9) + [f"{f}_miss" for f in BASE9] + ["mv_up", "mv_dn"]
PER_U = (["n_E", "y", "y_up", "y_dn", "rank_up", "rank_dn"] + [f"{f}_pr" for f in BASE9]
         + [f"mem{k}" for k in LAGS] + ["rep5", "cnt5", "score", "top50_score", "top50_or", "top50_gap"])
# columns known at 09:50:00 ET of the row's session (the look-ahead check compares exactly these); the list flags
# in_* and entity come from the 2027-01-02 list by design (that IS the survivorship being measured)
FEAT_PER_U = [c for c in PER_U if c not in ("y", "y_up", "y_dn", "rank_up", "rank_dn")]


def feature_cols(tags: tuple[str, ...], extra: tuple[str, ...] = ()) -> list[str]:
    f = ["session", "symbol", "entity", "gidx", "prev_close", "atr14", "adv20", "n_daily"] + list(BASE9)
    f += [f"{x}_miss" for x in BASE9] + list(extra)
    for t in tags:
        f += [f"{c}_{t}" for c in FEAT_PER_U]
    return f


def assemble(out: str, red: str, snap_path: str, last: str | None, entities_path: str | None,
             only: str | None = None) -> None:
    os.makedirs(out, exist_ok=True)
    assets = K3.list_assets(red)
    st, lists = session_table(red, assets, last)
    st.drop(columns=["d1_footer_min_utc", "n_pack_meta_symbols"]).to_csv(os.path.join(out, "sessions.csv"), index=False)
    foot = pd.to_datetime(st.footer_min_utc).min()
    d1foot = pd.to_datetime(st.d1_footer_min_utc[st.d1_footer_min_utc != ""]).min()
    assert foot >= pd.Timestamp("2025-03-01", tz="UTC")
    assert (st.d1_footer_min_utc[st.session < str(LIVE_FROM)] == "").all(), "a 1day pack before 2026-10-06 was opened"
    log("sessions: " + json.dumps(st.groupby(["block", "excluded"]).size().rename("n").reset_index().to_dict("records")))
    snap = load_snapshot(snap_path)
    snap[["symbol", "status", "exchange", "tradable", "ptp", "is_candidate", "cand_fail_reason"]].to_csv(
        os.path.join(out, "assets_snapshot.csv"), index=False)
    if entities_path:
        ent = pd.read_csv(entities_path, keep_default_na=False, na_values=[""])
        ent["symbol"] = ent.symbol.astype(str)
        rn = None
    else:
        ent, rn = build_entities(red, st, lists, snap)
    em = ent.set_index("symbol")
    icpt, coef, coef_sha = load_coefs()
    C: dict = {"sessions": {}, "configurations_scored": 0, "alpaca_requests_by_this_stage": 0,
               "ranker": {"path": os.path.relpath(COEF_PATH, ROOT), "sha256": coef_sha, "intercept": icpt, "coef": coef}}

    def tagrows(u):
        u["entity"] = u.symbol.map(em.entity).fillna(u.symbol)
        for c in ("drop_slist", "drop_srebuild", "drop_pgone"):
            u[c] = u.symbol.map(em[c]).fillna(False).astype(bool)

    # ---------------- LIVE block ----------------
    ul = None
    if only in (None, "live") and (st.good & (st.block == "LIVE")).any():
        ul, fl = build_live_rows(red, st)
        tagrows(ul)
        ul["in_slist"], ul["in_srebuild"] = ~ul.drop_slist, ~ul.drop_srebuild
        every = np.ones(len(ul), bool)
        for tag, keep in (("t", every), ("sl", ul.in_slist.to_numpy()), ("sr", ul.in_srebuild.to_numpy())):
            add_universe(ul, keep, tag, icpt, coef)
        cols = (["session", "symbol", "entity", "gidx", "in_slist", "in_srebuild"] + LIVE_RAW
                + [f"{c}_{t}" for t in ("t", "sl", "sr") for c in PER_U])
        ul[cols].to_parquet(os.path.join(out, "universe_live.parquet"), index=False)
        C["live_funnel"] = fl
        log(f"universe_live: rows {len(ul)} sessions {ul.session.nunique()}")
    # ---------------- 2Y block (and the minute-basis rows of the Live dates, for the checks only) ----------------
    u2 = um = None
    if only in (None, "2y"):
        ua, c2 = build_2y_rows(red, st)
        tagrows(ua)
        C["kh04_basis_counts"] = c2
        C["kh04_basis_rows"] = {"2025-03-31..2026-10-05": int((ua.session <= Y2_END).sum()),
                                "2026-10-06..2026-12-23": int(((ua.session > Y2_END) & (ua.session <= KH04_LAST)).sum())}
        u2 = ua[ua.session <= Y2_END].reset_index(drop=True)          # warm-up 2 + 2Y block
        u2["in_pgone"] = ~u2.drop_pgone
        add_universe(u2, np.ones(len(u2), bool), "p", icpt, coef)
        add_universe(u2, u2.in_pgone.to_numpy(), "pg", icpt, coef)
        u2 = u2[u2.session > WARM_END].reset_index(drop=True)
        cols = (["session", "symbol", "entity", "gidx", "in_pgone", "hist_gap"] + LIVE_RAW
                + [f"{c}_{t}" for t in ("p", "pg") for c in PER_U])
        u2[cols].to_parquet(os.path.join(out, "universe_2y.parquet"), index=False)
        log(f"universe_2y: rows {len(u2)} sessions {u2.session.nunique()}")
        um = ua[ua.session > Y2_END].reset_index(drop=True)
        if len(um):
            add_universe(um, np.ones(len(um), bool), "m", icpt, coef)
    if entities_path:
        return                                           # check mode: tables only
    # ---------------- entities, dropped counts, build_counts ----------------
    ne = pd.concat([x.groupby("symbol").size() for x in (ul, u2) if x is not None]).groupby(level=0).sum()
    ent["n_elig_sessions"] = ent.symbol.map(ne).fillna(0).astype(int)
    ecols = ["symbol", "entity", "first_pack", "last_pack", "n_pack_sessions", "n_elig_sessions", "on_list",
             "list_status", "is_candidate", "cand_fail_reason", "successor", "rename_match_n", "rename_max_dev",
             "drop_slist", "drop_srebuild", "drop_pgone", "inactive_now_meta", "last10_tr_pct", "last_price",
             "ret20_last", "type_guess"]
    ent[ecols].to_csv(os.path.join(out, "entities.csv"), index=False)
    rn.to_csv(os.path.join(out, "rename_matches.csv"), index=False)
    # per-session counts of dropped names: in the pack and in E(s)
    pk = load_daily_all(red, st.session.tolist())[["symbol", "session"]]
    pk["symbol"] = pk.symbol.astype(str)
    for c in ("on_list", "drop_slist", "drop_srebuild", "drop_pgone"):
        pk[c] = pk.symbol.map(em[c]).astype(bool)
    pk["rename_carried"] = pk.symbol.map(em.successor).notna()
    dp = pk.groupby("session").agg(n_pack=("symbol", "size"), n_pack_off_list=("on_list", lambda v: int((~v).sum())),
                                   n_pack_rename_carried=("rename_carried", "sum"),
                                   n_pack_drop_slist=("drop_slist", "sum"),
                                   n_pack_drop_srebuild=("drop_srebuild", "sum"),
                                   n_pack_drop_pgone=("drop_pgone", "sum"))
    eu = pd.concat([x[["session", "symbol", "drop_slist", "drop_srebuild", "drop_pgone"]]
                    .assign(rename_carried=x.symbol.map(em.successor).notna()) for x in (ul, u2) if x is not None])
    de = eu.groupby("session").agg(n_E=("symbol", "size"), n_E_rename_carried=("rename_carried", "sum"),
                                   n_E_drop_slist=("drop_slist", "sum"), n_E_drop_srebuild=("drop_srebuild", "sum"),
                                   n_E_drop_pgone=("drop_pgone", "sum"))
    dps = st[["session", "block", "tier", "good", "gidx", "dist_sessions", "dist_cal_days"]].merge(
        dp.reset_index(), on="session", how="left").merge(de.reset_index(), on="session", how="left")
    dps.to_csv(os.path.join(out, "dropped_per_session.csv"), index=False)
    C["sessions"] = {
        "pack_sessions": int(len(st)), "good": int(st.good.sum()),
        "by_block": {b: {"pack": int((st.block == b).sum()), "good": int((st.good & (st.block == b)).sum())}
                     for b in ("warmup", "2Y", "LIVE")},
        "excluded": st.loc[~st.good, ["session", "excluded"]].to_dict("records"),
        "live_scored_base": int((st.scored_base & (st.block == "LIVE")).sum()),
        "live_scored_repeat": int((st.scored_repeat & (st.block == "LIVE")).sum()),
        "y2_scored": int((st.scored_base & (st.block == "2Y")).sum()),
        "earliest_1min_footer_utc": str(foot), "earliest_1day_footer_utc": str(d1foot),
        "one_day_packs_opened": int((st.d1_footer_min_utc != "").sum()),
        "one_day_packs_before_2026_10_06": int((st.d1_footer_min_utc[st.session < str(LIVE_FROM)] != "").sum())}
    lv = st[st.block == "LIVE"]
    C["live_asked_no_bars"] = {"max_share_any_live_session": float((lv.no_bars / lv.asked).max()),
                               "max_count": int(lv.no_bars.max()), "sum": int(lv.no_bars.sum()),
                               "sessions_with_asked": int(lv.asked.notna().sum())}
    C["snapshot"] = {"rows": int(len(pd.read_parquet(snap_path))), "symbols": int(len(snap)),
                     "active": int((snap.status == "active").sum()), "inactive": int((snap.status == "inactive").sum()),
                     "candidates": int(snap.is_candidate.sum()),
                     "fail_reasons": snap.cand_fail_reason[~snap.is_candidate].value_counts().to_dict(),
                     "sha256": sha256(snap_path)}
    if ul is not None:
        sb = set(st.session[st.scored_base]), set(st.session[st.scored_repeat])
        nE = ul.groupby("session").size()
        rep = ul[ul.session.isin(sb[1])].groupby("session").rep5_t.sum()
        miss = ul[[f"{f}_miss" for f in BASE9]]
        C["live"] = {
            "rows": int(len(ul)), "symbols": int(ul.symbol.nunique()), "entities": int(ul.entity.nunique()),
            "n_E_median": float(nE.median()), "n_E_min": int(nE.min()), "n_E_max": int(nE.max()),
            "n_E_sl_median": float(ul[ul.in_slist].groupby("session").size().median()),
            "n_E_sr_median": float(ul[ul.in_srebuild].groupby("session").size().median()),
            "rep5_names_median_TRUE": float(rep.median()), "rep5_names_min_TRUE": int(rep.min()),
            "missing_cells": {f: int(miss[f"{f}_miss"].sum()) for f in BASE9},
            "rows_with_a_missing_fact": int(miss.any(axis=1).sum()),
            "share_rows_with_a_missing_fact": float(miss.any(axis=1).mean()),
            "rows_without_a_move": {"up": int(ul.mv_up.isna().sum()), "dn": int(ul.mv_dn.isna().sum())},
            "movers_per_session_min_max": {t: [int(v.min()), int(v.max())] for t, v in
                                           ((t, ul.groupby("session")[f"y_{t}"].sum()) for t in ("t", "sl", "sr"))},
            "dropped_S_LIST": {"entities": int(ul.entity[ul.drop_slist].nunique()),
                               "name_sessions": int(ul.drop_slist.sum()),
                               "name_sessions_repeat_scored": int((ul.drop_slist & ul.session.isin(sb[1])).sum()),
                               "sessions_with_any": int(ul.session[ul.drop_slist].nunique())},
            "dropped_S_REBUILD": {"entities": int(ul.entity[ul.drop_srebuild].nunique()),
                                  "name_sessions": int(ul.drop_srebuild.sum()),
                                  "sessions_with_any": int(ul.session[ul.drop_srebuild].nunique())},
            "rename_carried": {"symbols": int(ul.symbol[ul.symbol != ul.entity].nunique()),
                               "name_sessions": int((ul.symbol != ul.entity).sum())}}
    if u2 is not None:
        nE = u2.groupby("session").size()
        C["y2"] = {
            "rows": int(len(u2)), "symbols": int(u2.symbol.nunique()), "n_E_median": float(nE.median()),
            "n_E_min": int(nE.min()), "rep5_names_median_PACK": float(u2.groupby("session").rep5_p.sum().median()),
            "hist_gap_rows": int(u2.hist_gap.sum()),
            "missing_cells": {f: int(u2[f"{f}_miss"].sum()) for f in BASE9},
            "dropped_P_GONE": {"entities": int(u2.entity[u2.drop_pgone].nunique()),
                               "name_sessions": int(u2.drop_pgone.sum()),
                               "sessions_with_any": int(u2.session[u2.drop_pgone].nunique()),
                               "of_which_off_list_entities": int(u2.entity[u2.drop_slist].nunique()),
                               "of_which_off_list_name_sessions": int(u2.drop_slist.sum())},
            "inactive_now_meta_symbols_eligible": int(u2.symbol[u2.symbol.map(em.inactive_now_meta)].nunique()),
            "inactive_now_meta_symbols_eligible_not_in_P_GONE_drop": sorted(
                u2.symbol[u2.symbol.map(em.inactive_now_meta) & ~u2.drop_pgone].unique().tolist())}
    if ul is not None and um is not None and len(um):
        ov = overlap_checks(ul, um)
        pd.DataFrame(ov).to_csv(os.path.join(out, "basis_overlap.csv"), index=False)
        o = pd.DataFrame(ov)
        o = o[o.session <= KH04_LAST]
        C["basis_overlap_to_1223"] = {
            "sessions": int(len(o)), "E_daily_in_minute_share": float(o.E_shared.sum() / o.n_E_daily.sum()),
            "E_minute_in_daily_share": float(o.E_shared.sum() / o.n_E_minute.sum()),
            "catalogue_names_shared_share_of_daily": float(o.cat_shared.sum() / o.cat_daily.sum()),
            "catalogue_shared_lowest_session": float((o.cat_shared / o.cat_daily).min()),
            "top50_score_names_shared_share": float(o.top50_shared.sum() / (50 * len(o)))}
    C["entities"] = {
        "symbols_ever_in_a_pack": int(len(ent)), "off_list": int((~ent.on_list).sum()),
        "off_list_rename_carried": int(ent.successor.notna().sum()), "drop_slist": int(ent.drop_slist.sum()),
        "drop_srebuild": int(ent.drop_srebuild.sum()), "drop_pgone": int(ent.drop_pgone.sum()),
        "inactive_now_meta": int(ent.inactive_now_meta.sum()),
        "inactive_now_meta_by_list_status": ent.list_status[ent.inactive_now_meta].value_counts().to_dict(),
        "rename_literal_rule_symbols": int(rn.symbol.nunique()) if len(rn) else 0,
        "rename_strict_rule_symbols": int(rn.symbol[rn.strict].nunique()) if len(rn) else 0,
        "rename_strict_more_than_one_candidate": int((rn.best & (rn.n_strict_candidates > 1)).sum()) if len(rn) else 0,
        "off_list_not_testable_last_pack_before_2026_07_20": int(((~ent.on_list) & (ent.last_pack < "2026-07-20")).sum())}
    F = {}
    if "live" in C and "y2" in C:
        F = {"good LIVE sessions, base >= 50": [C["sessions"]["live_scored_base"], C["sessions"]["live_scored_base"] >= 50],
             "good LIVE sessions, repeat >= 45": [C["sessions"]["live_scored_repeat"], C["sessions"]["live_scored_repeat"] >= 45],
             "good 2Y scored sessions >= 350": [C["sessions"]["y2_scored"], C["sessions"]["y2_scored"] >= 350],
             "median eligible LIVE >= 800": [C["live"]["n_E_median"], C["live"]["n_E_median"] >= 800],
             "median eligible 2Y >= 800": [C["y2"]["n_E_median"], C["y2"]["n_E_median"] >= 800],
             "median REP5 names TRUE >= 40": [C["live"]["rep5_names_median_TRUE"], C["live"]["rep5_names_median_TRUE"] >= 40],
             "LIVE rows with a missing fact <= 5%": [C["live"]["share_rows_with_a_missing_fact"],
                                                     C["live"]["share_rows_with_a_missing_fact"] <= 0.05],
             "asked with no bars, any LIVE session <= 1%": [C["live_asked_no_bars"]["max_share_any_live_session"],
                                                            C["live_asked_no_bars"]["max_share_any_live_session"] <= 0.01],
             "snapshot: both statuses, >= 10,000 active": [C["snapshot"]["active"], C["snapshot"]["active"] >= 10000
                                                           and C["snapshot"]["inactive"] > 0],
             "earliest stamp >= 2025-03-01": [str(min(foot, d1foot)), bool(min(foot, d1foot) >= pd.Timestamp("2025-03-01", tz="UTC"))],
             "no 1day pack before 2026-10-06": [C["sessions"]["one_day_packs_before_2026_10_06"],
                                                C["sessions"]["one_day_packs_before_2026_10_06"] == 0]}
        C["infra_floors"] = {k: {"value": v[0], "pass": bool(v[1])} for k, v in F.items()}
        C["infra_all_pass"] = bool(all(v[1] for v in F.values()))
        C["verdict_inputs_not_floors"] = {"dropped_entities_S_LIST": C["live"]["dropped_S_LIST"]["entities"],
                                          "dropped_eligible_name_sessions_S_LIST": C["live"]["dropped_S_LIST"]["name_sessions"],
                                          "fail_if_below": [8, 100]}
    C["feature_cols_live"] = feature_cols(("t", "sl", "sr"), ("in_slist", "in_srebuild"))
    C["feature_cols_2y"] = feature_cols(("p", "pg"), ("in_pgone", "hist_gap"))
    C["script_sha256"] = {f: sha256(os.path.join(HERE, f)) for f in ("build_kh20.py", "build_kh04.py", "build_kh03.py")}
    C["files"] = {f: {"sha256": sha256(os.path.join(out, f)), "bytes": os.path.getsize(os.path.join(out, f))}
                  for f in ("sessions.csv", "assets_snapshot.csv", "entities.csv", "rename_matches.csv",
                            "dropped_per_session.csv", "universe_live.parquet", "universe_2y.parquet")
                  if os.path.exists(os.path.join(out, f))}
    json.dump(C, open(os.path.join(out, "build_counts.json"), "w"), indent=1, default=str)
    log("INFRA floors: " + json.dumps(C.get("infra_floors", {}), default=str))
    log("verdict inputs (not floors): " + json.dumps(C.get("verdict_inputs_not_floors", {})))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["list", "reduce", "assemble"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--red", default=None, help="directory of the reduced pack data (default: --out)")
    ap.add_argument("--snapshot", default=None)
    ap.add_argument("--last", default=None, help="assemble only sessions up to this date (check mode)")
    ap.add_argument("--entities", default=None, help="reuse this entities.csv (check mode: tables only)")
    ap.add_argument("--only", default=None, choices=["live", "2y"])
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    red = a.red or a.out
    os.makedirs(os.path.join(red, "meta"), exist_ok=True)
    if a.stage == "list":
        K3.list_assets(red, refresh=True)
        return
    assets = K3.list_assets(red)
    if a.stage == "reduce":
        days = K3.pack_days(assets)
        i, n = map(int, a.shard.split("/"))
        days = [d for k, d in enumerate(days) if k % n == i]
        log(f"reduce: {len(days)} sessions (shard {a.shard})")
        for d in days:
            reduce_session(d, red, assets, a.force)
        log("reduce: shard finished")
    else:
        snap = a.snapshot or os.path.join(os.path.dirname(os.path.abspath(a.out)), "scout", "assets_2027-01-02.parquet")
        assemble(a.out, red, snap, a.last, a.entities, a.only)


if __name__ == "__main__":
    main()
