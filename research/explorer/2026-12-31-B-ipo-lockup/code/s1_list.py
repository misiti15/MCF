"""B23 step 1: the list of US IPOs 2016-02..2026-06 with their first trading day, built from Alpaca alone (no IPO calendar is reachable).
Rules and their limits: results/list_method.md. NOTHING here looks at a price near a lock-up day: only the first 45 sessions of a
listing, the last month of tickers that went away, month stamps and announcement lists are read.

  python s1_list.py assets    2 requests, any time        -> assets.parquet (active + inactive us_equity)
  python s0_dead.py           after 16:05 ET, ~980 req    -> dead_segs.parquet (tickers missing from the asset list, as traded)
  python s1_list.py months    after 16:05 ET, ~900 req    -> segs.parquet (as traded, asof="-") + mapped_segs.parquet (Alpaca's rename map)
  python s1_list.py actions   after 16:05 ET, ~25 req     -> act_*.parquet (name changes, spin-offs, mergers, unit splits; thin before 2020)
  python s1_list.py first     after 16:05 ET, ~600 req    -> first.parquet (daily raw bars, first 45 sessions) + ends.parquet (last day of ended runs)
  python s1_list.py precheck  after 16:05 ET, ~35 req     -> results/precheck.csv; EXITS 1 when a known case is dated or classed wrong
                                                             (placeholder months, reused tickers, day-1 open step on every smoke case)
  python s1_list.py open      after 16:05 ET, ~2,500 req  -> open.parquet (first regular-session trade on day 1 and pre-market prints, 5-minute bars from 04:00 ET)
  python s1_list.py list      no requests                 -> ipo_list.parquet (every candidate with its class) + events.parquet (lock-up days) + results/list_counts.csv
  python s1_list.py sample    no requests                 -> results/validate_sample.csv (blind list check: PREREG step 3)
  python s1_list.py smoke     slow single-ticker probes   -> results/smoke.csv (known cases; first sessions only; cached, re-running costs 0 requests)
Every pull is checkpointed (lib.run_parts): a restart skips finished jobs. Zero-volume placeholder bars are dropped at ingestion.
Educational only - not financial advice."""
import os, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, lib

D = lib.D; NB = 45; TH = 16
ACT = "name_change,spin_off,stock_merger,stock_and_cash_merger,unit_split"
BAR = ["sym", "seg", "day", "o", "h", "l", "c", "v", "n", "vw"]
# fixed thresholds (set 2026-12-31 before any lock-up outcome exists; ONE configuration, see list_method.md)
PIN_LO, PIN_HI, PIN_RNG, TIGHT = 9.4, 11.0, 0.12, 0.06      # shell fingerprint over the first 20 sessions
VR_MIN, LATE_MIN = 2.0, 15                                  # day-1 volume / median of the next 20 sessions; first regular trade >= 09:45 ET
TC_PX, TC_VOL = 0.03, 3.0                                   # ticker-change match: price within 3%, volume within 3x


def pmap(f, J, tag):
    out = []
    with ThreadPoolExecutor(lib.workers(TH)) as ex:
        for i, x in enumerate(ex.map(f, J)):
            out.append(x); print(tag, i + 1, len(J), "requests", lib.N[0], flush=True) if (i + 1) % 50 == 0 else None
    return out


# ---------------------------------------------------------------- steps with requests
def assets():
    a = pd.DataFrame([x for st in ("active", "inactive") for x in lib.get(lib.REF + "assets", dict(status=st, asset_class="us_equity"))])
    a["attributes"] = a["attributes"].map(lambda x: ",".join(x or []))
    a = a[["symbol", "name", "exchange", "status", "tradable", "shortable", "easy_to_borrow", "attributes"]]
    a = a[a.symbol.str.fullmatch(r"[A-Z]{1,5}(\.[A-Z]{1,2})?")].sort_values("status").drop_duplicates("symbol")      # active row wins for a reused ticker
    a.to_parquet(D + "/assets.parquet"); print(len(a), "symbols", a.status.value_counts().to_dict(), a.exchange.value_counts().to_dict()); return a


def months():
    lib.assert_closed(); sy = sorted(pd.read_parquet(D + "/assets.parquet").symbol); J = [sy[i:i + 200] for i in range(0, len(sy), 200)]
    print(len(sy), "symbols", len(J) * len(lib.W), "requests + paging (est. +120), then the same again for the rename map (est. 300)", flush=True)
    d = lib.run_parts("months", [((j[0], j[-1], len(j)), j) for j in J], lib.scan_months, lib.SEG_COLS).sort_values(["sym", "seg"])
    d.to_parquet(D + "/segs.parquet"); print("as traded:", d.sym.nunique(), "symbols with bars", len(d), "runs", flush=True)
    sy = sorted(d.sym.unique()); J = [sy[i:i + 150] for i in range(0, len(sy), 150)]            # the rename map only matters for tickers that have bars
    m = lib.run_parts("mapped", [((j[0], j[-1], len(j)), j) for j in J], lambda q: lib.scan_months(q, asof=None), lib.SEG_COLS).sort_values(["sym", "seg"])
    m.to_parquet(D + "/mapped_segs.parquet"); print("mapped:", m.sym.nunique(), "symbols; requests logged", lib.nreq())


def all_segs():
    s = pd.read_parquet(D + "/segs.parquet").assign(dead=False)
    if os.path.exists(D + "/dead_segs.parquet"): s = pd.concat([s, pd.read_parquet(D + "/dead_segs.parquet").assign(dead=True)])
    else: print("WARNING: dead_segs.parquet missing - run s0_dead.py (delisted names not on the asset list are absent)")
    a = pd.read_parquet(D + "/assets.parquet").set_index("symbol"); last = s.groupby("sym").seg.transform("max")
    s["last_run"] = s.seg == last; s["trading"] = s.last_run & (s.m1 >= lib.LAST[:7])   # trading = this run is still going
    s["name"] = np.where(s.last_run, s.sym.map(a.name).fillna(""), "")             # the asset name belongs to the ticker's LAST owner only
    s["ncls"] = [lib.name_class(n, y) for n, y in zip(s.name, s.sym)]
    return mapped_flag(prev_run(s.reset_index(drop=True)), pd.read_parquet(D + "/mapped_segs.parquet"))


def prev_run(s):
    """For a later run of a ticker: last month of the run before it and the months in between (the locked-block hole is not counted)."""
    s = s.sort_values(["sym", "seg"]).reset_index(drop=True); p = s.groupby("sym").m1.shift(1); s["prev_m1"] = p.fillna("")
    hole = lambda a, b: 4 if a <= "2024-10" and b >= "2025-03" else 0
    s["gap_months"] = [lib._mi(m0) - lib._mi(q) - 1 - hole(q, m0) if isinstance(q, str) and q else -1 for m0, q in zip(s.m0, p)]; return s


def mapped_flag(s, m):
    """mapped_earlier = under Alpaca's rename map the same ticker has one unbroken run that starts BEFORE this as-traded run and
    covers its first month: the company already traded under an older ticker, so this first bar is a ticker change, not a listing."""
    M = {}
    for r in m.itertuples(): M.setdefault(r.sym, []).append((r.m0, r.m1))
    s["mapped_earlier"] = [(not d) and any(a < m0 <= b for a, b in M.get(y, [])) for y, m0, d in zip(s.sym, s.m0, s.dead)]; return s


def candidates(s):
    """Runs that start inside the study range: the first run when it starts after 2016-01 (a first bar in 2016-01 = unknown, already
    listed), and every later run of a reused ticker. Funds / units by name are classed without any bars."""
    return s[(s.m0 >= lib.IPO_A[:7]) & (s.m0 <= lib.IPO_B[:7]) & s.ncls.isin(["", "noname", "spac"])]


def _first_job(a):
    m0, g = a; x0 = m0 + "-01"; x1 = str((pd.Timestamp(x0) + pd.Timedelta(days=100)).date()); seg = dict(zip(g.sym, g.seg)); r = []
    for p, q in lib.split_range(x0, x1):
        for k, v in lib.pages("bars", list(g.sym), p, q, timeframe="1Day", adjustment="raw", asof="-").items():
            r += [(k, seg[k], b["t"][:10], b["o"], b["h"], b["l"], b["c"], b["v"], b["n"], b["vw"]) for b in lib.live(v)]
    return r


def _end_job(a):
    m1, g = a; x0 = m1 + "-01"; x1 = str((pd.Timestamp(x0) + pd.offsets.MonthEnd(0)).date()); seg = dict(zip(g.sym, g.seg)); r = []
    for p, q in lib.split_range(x0, x1):
        for k, v in lib.pages("bars", list(g.sym), p, q, timeframe="1Day", adjustment="raw", asof="-").items():
            v = lib.live(v)                                   # the last REAL bar: placeholder rows after a ticker left are not its last day
            if v: r.append((k, seg[k], v[-1]["t"][:10], v[-1]["c"], float(np.median([b["v"] for b in v[-10:]]))))
    return r


def first():
    lib.assert_closed(); s = all_segs(); c = candidates(s)
    J = [(m, g.iloc[i:i + 100]) for m, g in c.groupby("m0") for i in range(0, len(g), 100)]
    e = s[(s.m1 < lib.LAST[:7]) & s.ncls.isin(["", "noname", "spac"])]; K = [(m, g.iloc[i:i + 300]) for m, g in e.groupby("m1") for i in range(0, len(g), 300)]
    print(len(c), "candidate runs ->", len(J), "requests;", len(e), "ended runs ->", len(K), "requests (+ a few for windows cut by the locked block)", flush=True)
    key = lambda a: (a[0], a[1].sym.iloc[0], a[1].sym.iloc[-1], len(a[1]))
    f = lib.run_parts("first", [(key(j), j) for j in J], _first_job, BAR).sort_values(["sym", "seg", "day"])
    assert (f.v > 0).all(); f = f[f.groupby(["sym", "seg"]).cumcount() < NB]; lib.guard_dates(f.day); f.to_parquet(D + "/first.parquet")
    z = lib.run_parts("ends", [(key(j), j) for j in K], _end_job, ["sym", "seg", "last_day", "last_c", "last_v"]); z.to_parquet(D + "/ends.parquet")
    print(f.groupby(["sym", "seg"]).ngroups, "candidates with bars;", len(z), "ended runs; requests logged", lib.nreq())


def actions():
    lib.assert_closed(); out = {}; J = [(str(a.date()), min(str((a + pd.offsets.YearEnd(0)).date()), lib.LAST)) for a in pd.date_range("2016-01-01", lib.LAST, freq="YS")]
    J = [r for a, b in J for r in lib.split_range(a, b)]
    for x in pmap(lambda r: lib.actions(ACT, *r), J, "actions"):
        for k, v in x.items(): out.setdefault(k, []).extend(v)
    for k, v in out.items(): pd.DataFrame(v).astype(str).to_parquet(f"{D}/act_{k}.parquet"); print(k, len(v), pd.DataFrame(v).process_date.str[:4].value_counts().sort_index().to_dict())
    print("requests logged", lib.nreq())


OPEN = ["sym", "seg", "day", "open_min", "open_v", "nbar", "pre"]


def _open_job(a):
    """Day 1 in 5-minute raw bars from 04:00 ET: minute of the first regular-session trade (after 09:30), regular bars, and the number
    of PRE-MARKET bars with volume. A new issue is halted on every venue until its opening cross, so any pre-market print = not an IPO."""
    day, g = a; off = pd.Timestamp(day, tz="America/New_York"); seg = dict(zip(g.sym, g.seg)); lib.guard(day); r = []
    x = lib.pages("bars", list(g.sym), (off + pd.Timedelta(minutes=240)).isoformat(), (off + pd.Timedelta(minutes=959)).isoformat(), timeframe="5Min", adjustment="raw", asof="-")
    for k, v in x.items():
        v = lib.live(v); m = [int((pd.Timestamp(b["t"]).tz_convert("America/New_York") - off).total_seconds() // 60) - 570 for b in v]; reg = [(q, b) for q, b in zip(m, v) if 0 <= q < 390]
        r.append((k, seg[k], day, reg[0][0] if reg else np.nan, reg[0][1]["v"] if reg else np.nan, len(reg), sum(q < 0 for q in m)))
    return r


def open_jobs(L):
    """Every candidate whose class the day-1 tape can still change: volume test passed, enough bars, and not already decided by name,
    date, action list or Alpaca's own rename map. That includes names that are ticker_change / despac ONLY through a price-and-volume
    match with a ticker that ended the day before (from_sym): the IPO fingerprint may overturn such a match."""
    return L[(L.vr >= VR_MIN) & (L.nbar >= 15) & L.cls.isin(["ipo_unconfirmed", "direct", "ticker_change", "despac"]) & ~L.mapped_earlier.astype(bool)]


def open_():
    lib.assert_closed(); c = open_jobs(classify(open_df=False))
    J = [(d, g) for d, g in c.groupby("first_day")]; print(len(c), "candidates on", len(J), "first days =", len(J), "requests", c.cls.value_counts().to_dict(), flush=True)
    o = lib.run_parts("open", [((d, tuple(g.sym)), (d, g)) for d, g in J], _open_job, OPEN); o.to_parquet(D + "/open.parquet")
    print(len(o), "rows;", int((o.pre > 0).sum()), "with pre-market prints; requests logged", lib.nreq())


# ---------------------------------------------------------------- classification (no requests)
def features(f):
    """One row per candidate run from its first sessions (raw daily bars)."""
    R = []
    for (sym, seg), g in f.groupby(["sym", "seg"], sort=False):
        g = g[g.v > 0].sort_values("day")                    # placeholder bars are no bars (also dropped at ingestion)
        if not len(g): continue
        h = g.iloc[:20]; nx = g.v.iloc[1:21]; med = float(h.c.median())
        R.append(dict(sym=sym, seg=seg, first_day=g.day.iloc[0], nbar=len(g), o1=g.o.iloc[0], c1=g.c.iloc[0], v1=g.v.iloc[0], dv1=g.vw.iloc[0] * g.v.iloc[0],
                      vmed=float(nx.median()) if len(nx) else np.nan, med20=med, rng20=float((h.h.max() - h.l.min()) / med)))
    x = pd.DataFrame(R); x["vr"] = x.v1 / x.vmed.replace(0, np.nan)
    x["pinned"] = (x.nbar >= 15) & (((x.med20 >= PIN_LO) & (x.med20 <= PIN_HI) & (x.rng20 <= PIN_RNG)) | (x.rng20 <= TIGHT)); return x


def _act(kind):
    f = f"{D}/act_{kind}.parquet"; return pd.read_parquet(f) if os.path.exists(f) else pd.DataFrame()


def _near(a, b, k):
    return abs((pd.Timestamp(a) - pd.Timestamp(b)).days) <= k


def classify(first_df=None, ends_df=None, open_df=None, seg_df=None, verbose=True):
    """Every candidate run (a ticker as it traded) gets ONE class, first match wins:
    before_2016 / unknown_block (first bar on the first session after the locked block, or first 45 sessions cut by it) / after_range /
    unit / fund (name) / spin_off (action list: when-issued line or spin-off record) /
    despac (ticker change whose old ticker was a shell) / ticker_change (Alpaca's rename map, or - unless the IPO fingerprint says
    otherwise - a name-change record or an old ticker that ended the session before at the same price and volume) /
    spac (shell by name, or unnamed and pinned) / despac_shell (pinned shell whose ticker now carries an operating name) /
    merger_newco / relist_suspect (the same ticker traded up to 6 months earlier and comes back within 3x of its old price) /
    thin (< 15 bars) / direct (hand list) / uplist_like when it traded PRE-MARKET on day 1 /
    ipo (day-1 volume >= 2x the next-20-session median AND first regular trade >= 09:45 ET AND no pre-market print) /
    ipo_unconfirmed (volume ok, open time not pulled yet) / uplist_like (everything else: uplistings, relistings, unrecorded spin-offs)."""
    s = all_segs() if seg_df is None else seg_df; cal = lib.Cal()
    f = pd.read_parquet(D + "/first.parquet") if first_df is None else first_df; x = features(f)
    x = x.merge(s[["sym", "seg", "m0", "m1", "nmon", "maxdv", "jump", "dead", "name", "ncls", "mapped_earlier"] + [c for c in ("last_run", "trading", "prev_m1", "gap_months") if c in s]], on=["sym", "seg"], how="left")
    if "gap_months" not in x: x["prev_m1"] = ""; x["gap_months"] = -1
    e = (pd.read_parquet(D + "/ends.parquet") if os.path.exists(D + "/ends.parquet") else pd.DataFrame(columns=["sym", "seg", "last_day", "last_c", "last_v"])) if ends_df is None else ends_df
    if open_df is None and os.path.exists(D + "/open.parquet"): open_df = pd.read_parquet(D + "/open.parquet")
    if open_df is not None and open_df is not False and len(open_df):
        if "pre" not in open_df: open_df = open_df.assign(pre=np.nan)          # old smoke cache (09:30 start): pre-market not looked at
        x = x.merge(open_df[["sym", "seg", "open_min", "open_v", "pre"]], on=["sym", "seg"], how="left")
    else: x["open_min"] = np.nan; x["open_v"] = np.nan; x["pre"] = np.nan
    pc = {(r.sym, r.seg + 1): r.last_c for r in e.itertuples()}; x["prev_c"] = [pc.get((y, g), np.nan) for y, g in zip(x.sym, x.seg)]
    nc, so, sm, sc = _act("name_changes"), _act("spin_offs"), _act("stock_mergers"), _act("stock_and_cash_mergers")
    wi = {r.new_symbol: r.process_date for r in nc.itertuples() if r.old_symbol.endswith((".WI", ".V")) or (r.old_symbol.endswith("V") and r.old_symbol[:-1] == r.new_symbol)} if len(nc) else {}
    spin = dict(zip(so.new_symbol, so.ex_date)) if len(so) else {}
    mrg = {r.acquirer_symbol: r.effective_date for m in (sm, sc) if len(m) for r in m.itertuples() if r.acquirer_symbol}
    ren = {}                                                        # new ticker -> [(old ticker, date)]
    for r in (nc.itertuples() if len(nc) else []):
        if r.new_symbol not in wi: ren.setdefault(r.new_symbol, []).append((r.old_symbol, r.process_date))
    eb = {}
    for r in e.itertuples(): eb.setdefault(r.last_day, []).append(r)
    shell = set(s.sym[s.ncls == "spac"]) | set(x.sym[x.pinned & x.ncls.isin(["noname", "spac"])])
    first_after = cal.on_or_after("2025-03-01"); C = []; FROM = []; BY = []
    for r in x.itertuples():
        frm = ""; by = ""; prev = cal.shift(r.first_day, -1) if r.first_day in cal.ix else None
        for q in (eb.get(prev, []) + eb.get(r.first_day, [])) if prev else []:      # an old ticker that stopped the session before (or that day) at the same price
            vol_ok = r.vmed > 0 and q.last_v > 0 and 1 / TC_VOL <= r.vmed / q.last_v <= TC_VOL
            if q.sym != r.sym and ((abs(q.last_c / r.o1 - 1) <= TC_PX and vol_ok) or (r.mapped_earlier and abs(q.last_c / r.o1 - 1) <= 0.05)): frm = q.sym; by = "price match"
        for old, d in ren.get(r.sym, []):
            if _near(d, r.first_day, 5): frm = old; by = "name-change record"
        ipo_fp = r.vr >= VR_MIN and r.open_min >= LATE_MIN and not r.pre > 0        # late first trade AND no pre-market print on day 1
        cut = r.first_day < lib.LOCK[0] and r.first_day in cal.ix and cal.shift(r.first_day, NB - 1) is None   # first 45 sessions run into the locked block
        relist = r.seg > 0 and 0 <= r.gap_months <= 6 and not (r.prev_c > 0 and not 1 / 3 <= r.o1 / r.prev_c <= 3)   # back within 6 months near the old price (or old price unknown)
        if r.first_day < lib.IPO_A: c = "before_2016"
        elif r.first_day == first_after or cut: c = "unknown_block"
        elif r.first_day > lib.IPO_B: c = "after_range"
        elif r.ncls in ("unit", "fund"): c = r.ncls
        elif (r.sym in wi and _near(wi[r.sym], r.first_day, 10)) or (r.sym in spin and _near(spin[r.sym], r.first_day, 10)): c = "spin_off"
        elif r.mapped_earlier or (frm and not ipo_fp): c = "despac" if frm in shell else "ticker_change"
        elif r.ncls == "spac" or (r.pinned and r.ncls == "noname"): c = "spac"
        elif r.pinned: c = "despac_shell"
        elif r.sym in mrg and _near(mrg[r.sym], r.first_day, 5): c = "merger_newco"
        elif relist: c = "relist_suspect"
        elif r.nbar < 15: c = "thin"
        elif r.sym in lib.DIRECT: c = "direct"
        elif r.vr >= VR_MIN and r.pre > 0: c = "uplist_like"                       # traded before the bell on day 1: not a new issue
        elif r.vr >= VR_MIN and np.isnan(r.open_min): c = "ipo_unconfirmed"
        elif ipo_fp: c = "ipo"
        else: c = "uplist_like"
        C.append(c); FROM.append(frm); BY.append(by)
    x["cls"] = C; x["from_sym"] = FROM; x["from_by"] = BY; x["adr"] = [lib.is_adr(n) for n in x.name]; lib.guard_dates(x.first_day)
    if verbose: print(pd.crosstab(x.first_day.str[:4], x.cls).to_string())
    return x


EVENT_CLS = ["ipo", "ipo_unconfirmed", "direct", "despac"]      # main test = ipo only; direct and despac are flagged and kept apart


def make_list():
    x = classify(); cal = lib.Cal(); a = pd.read_parquet(D + "/assets.parquet").set_index("symbol")
    x["trading"] = x.trading.fillna(False).astype(bool); x["last_run"] = x.last_run.fillna(False).astype(bool)
    x["etb_today"] = x.sym.map(a.easy_to_borrow).fillna(False).astype(bool) & x.trading    # TODAY's borrow flag (Alpaca keeps no history); False for every name that no longer trades
    x["gone"] = ~x.trading; x["exchange"] = np.where(x.last_run, x.sym.map(a.exchange).fillna(""), "")      # gone = delisted, acquired, renamed away or ticker reused since
    s = all_segs(); nm = s[(s.m0 >= lib.IPO_A[:7]) & (s.m0 <= lib.IPO_B[:7]) & s.ncls.isin(["unit", "fund"])]
    print("classed by name without bars:", nm.ncls.value_counts().to_dict(), "| first bar 2016-01 (unknown, already listed):", int(((s.seg == 0) & (s.m0 == "2016-01")).sum()),
          "| no-gap handover suspects (flag only, handover_suspects.parquet):", int((s.jump != "").sum()))
    x.to_parquet(D + "/ipo_list.parquet"); s[s.jump != ""].to_parquet(D + "/handover_suspects.parquet")
    ev = x[x.cls.isin(EVENT_CLS)].copy(); L = [lib.lockup_day(d, cal) for d in ev.first_day]
    ev["lock_day"] = [l[0] for l in L]; ev["drop"] = [l[1] for l in L]; W = [cal.window(l, -25, 8) if l else None for l in ev.lock_day]
    ev.loc[ev["drop"].eq("") & np.array([w is None for w in W], bool), "drop"] = "window -25..+8 crosses the locked block or runs past the last session"
    W2 = [cal.window(l, -32, 8) if l else None for l in ev.lock_day]            # ATR20 / DV20 / eligibility at D-11 and the action check need D-32..D-11
    ev.loc[ev["drop"].eq("") & np.array([w is None for w in W2], bool), "drop"] = "rolling inputs D-32..D-26 cross the locked block"
    ev["w0"] = [w[0] if w else None for w in W]; ev["w1"] = [w[-1] if w else None for w in W]; ev["main"] = ev.cls.eq("ipo")
    lib.guard_dates(ev.lock_day.dropna()); ev.to_parquet(D + "/events.parquet")
    t = pd.crosstab(ev.first_day.str[:4], [ev.cls, ev["drop"].eq("").map({True: "kept", False: "dropped"})]); print(t.to_string()); print(ev["drop"].value_counts().to_string())
    os.makedirs(lib.RES, exist_ok=True); pd.crosstab(x.first_day.str[:4], x.cls).to_csv(lib.RES + "/list_counts.csv"); t.to_csv(lib.RES + "/event_counts.csv")
    k = ev[ev.main & ev["drop"].eq("")]; print("kept main events:", len(k), "| easy to borrow today:", int(k.etb_today.sum()), "| no longer trading under this ticker:", int(k.gone.sum()), "| ADR by name:", int(k.adr.sum()))
    m = x[(x.from_sym != "") & ~x.mapped_earlier.astype(bool)]; print("price / record matches with an older ticker:", len(m), "| overturned by the day-1 tape (now ipo):", int(m.cls.eq("ipo").sum()), "| stood:", int(m.cls.isin(["ticker_change", "despac"]).sum()))
    print("pre-market prints on day 1 among candidates with an open pull:", int((x.pre > 0).sum()), "of", int(x.pre.notna().sum()))
    r = x[x.seg > 0].assign(px_ratio=lambda q: (q.o1 / q.prev_c).round(2))[["sym", "seg", "first_day", "cls", "prev_m1", "gap_months", "px_ratio", "vr", "open_min", "pre", "name"]]
    r.to_csv(lib.RES + "/reused_ticker_runs.csv", index=False); print("later runs of a reused ticker:", len(r), r.cls.value_counts().to_dict(), "-> results/reused_ticker_runs.csv (first-day facts only)")
    q = a.reset_index(); q["ncls"] = [lib.name_class(n, y) for n, y in zip(q.name, q.symbol)]
    q = q[q.ncls.isin(["unit", "fund"]) & q.name.str.contains("Common Stock|Common Units|Common Shares", na=False) & q.symbol.str.len().le(4)][["symbol", "name", "ncls"]]
    q.to_csv(lib.RES + "/name_filter_eyeball.csv", index=False); print("names classed unit / fund that say 'Common Stock / Units / Shares' (1-4 letter tickers):", len(q), "-> results/name_filter_eyeball.csv")


def sample():
    """Blind list check (PREREG step 3): 60 random kept ipo events (30 FIT, 30 CHECK by lock-up day, seed 23), 20 uplist_like, plus
    EVERY kept ipo event on a reused ticker (seg > 0) and every one without a name, as separate strata. First-20-session facts only."""
    x = pd.read_parquet(D + "/ipo_list.parquet"); ev = pd.read_parquet(D + "/events.parquet"); k = ev[ev.main & ev["drop"].eq("")]; seed = int(sys.argv[2]) if len(sys.argv) > 2 else 23
    P = [k[k.lock_day < "2021-01-01"].sample(min(30, (k.lock_day < "2021-01-01").sum()), random_state=seed).assign(stratum="random FIT"),
         k[k.lock_day >= "2021-01-01"].sample(min(30, (k.lock_day >= "2021-01-01").sum()), random_state=seed).assign(stratum="random CHECK")]
    u = x[x.cls == "uplist_like"]; P.append(u.sample(min(20, len(u)), random_state=seed).assign(stratum="uplist_like"))
    P += [k[k.seg > 0].assign(stratum="ipo on a reused ticker"), k[(k.name == "") & (k.seg == 0)].assign(stratum="ipo without a name")]
    c = ["stratum", "sym", "seg", "name", "first_day", "cls", "dead", "nbar", "o1", "c1", "vr", "med20", "rng20", "open_min", "pre", "exchange"]
    o = pd.concat(P)[[q for q in c if q in P[0] or q == "stratum"]]; o["label"] = ""; o["reason_code"] = ""
    f = lib.RES + (f"/validate_sample_seed{seed}.csv" if seed != 23 else "/validate_sample.csv"); o.to_csv(f, index=False); print(o.stratum.value_counts().to_string(), "->", f)
    print("labels: real_ipo / not / unknown; reason codes for 'not': direct listing, uplisting, spin-off, fund, ticker change, other")


# ---------------------------------------------------------------- smoke test (market-hours safe: slow single-ticker probes of first sessions only)
# (ticker as traded, expected first day, expected class). "~" = the expected day is approximate. "must not be ipo" = any class but ipo passes.
CASES = [("ABNB", "2020-12-10", "ipo"), ("SNOW", "2020-09-16", "ipo"), ("UBER", "2019-05-10", "ipo"), ("RIVN", "2021-11-10", "ipo"),
         ("ZI", "2020-06-04", "ipo (ZoomInfo; ticker became GTM in 2025, ZI is not on the asset list)"),
         ("AI", "2020-12-09", "ipo (C3.ai; the ticker AI belonged to Arlington Asset until 2020-10: placeholder bars before the IPO)"),
         ("S", "2021-06-30", "ipo (SentinelOne; the ticker S was Sprint's until 2020-04: placeholder bars before the IPO)"),
         ("CART", "2023-09-19", "ipo (Instacart; placeholder bars before the IPO)"),
         ("APRN", "2017-06-29", "ipo (dead: Blue Apron, acquired 2023)"), ("SWCH", "2017-10-06", "ipo (dead: Switch, acquired 2022)"),
         ("ZY", "2021-04-22", "ipo (dead: Zymergen, acquired 2022)"), ("PS", "2018-05-17", "ipo (dead: Pluralsight; ticker PS reused by Pershing Square Inc. in 2026)"),
         ("SPOT", "2018-04-03", "direct"), ("COIN", "2021-04-14", "direct"),
         ("WTRE", "2019-03-28", "direct (Watford; the ticker is a WisdomTree fund today)"), ("SRFM", "2023-07-27", "direct"), ("BGXX", "2022-05-17", "direct"),
         ("CARR", "2020-04-03", "spin_off"), ("OTIS", "2020-04-03", "spin_off"),
         ("GTX", "2018-10-01", "spin-off before the action list has rows: must not be ipo"), ("BHF", "2017-08-07", "spin-off: must not be ipo"),
         ("ALC", "2019-04-09", "spin-off: must not be ipo"), ("DVMT", "2016-09-07", "tracking stock issued in a merger: must not be ipo"),
         ("LIN", "2018-10-31", "merger new company: must not be ipo"), ("DELL", "2018-12-28", "relisting by share exchange: must not be ipo"),
         ("FYBR", "2021-05-04", "new shares after bankruptcy: must not be ipo"), ("DEN", "2020-09-21", "new shares after bankruptcy: must not be ipo"),
         ("CHK", "2021-02-10", "new shares after bankruptcy on the old ticker: must not be ipo"), ("VAL", "2021-05-03", "new shares after bankruptcy: must not be ipo"),
         ("PSTH", "2020-09-11", "spac ($20 shell without 'Acquisition' in its name): must not be ipo"),
         ("SRNG", "~2021-04", "spac (shell that became Ginkgo)"), ("DNA", "2021-09-17", "despac (ticker change from SRNG)"),
         ("SPCE", "~2017-09", "despac_shell [mapped probe: first bar = shell IPOA; 2017-09-29 in the bars]"),
         ("META", "2021-06-30", "fund under a reused ticker (a Roundhill ETF traded as META 2021-06..2022, before Facebook took it 2022-06-09): must not be ipo"),
         ("XYZ", "2016-01-04", "before_2016 [mapped probe: SQ renamed 2025]"),
         ("AAIC", "2020-10-26", "ticker_change NOT in Alpaca's map (Arlington Asset, was AI): must not be ipo")]
RAW = ["ZI", "PS", "META", "DNA", "SRNG"]            # probed as traded (asof="-") on 2026-12-31 a.m.; the other first cases were probed with the default map
RAW2 = {"S": "2021-05-17", "AI": "2020-10-27", "CART": "2023-08-01"}     # as-traded probes from a start date (placeholder bars before the real first day)
BORROWED = ["GTX", "BHF", "ALC", "DVMT", "LIN", "DELL", "FYBR", "DEN", "CHK", "VAL", "WTRE", "SRFM", "BGXX"]   # first-session bars cached by the data skeptic (as traded)
MAPPED_FIRST = {"DNA": "2021-04"}   # first month under Alpaca's rename map (from the mapped probes), for the mapped_earlier flag


def probe(sym, n=30, asof="-", since=None):
    """Single-ticker stand-in for months + first: the first n daily raw bars in the first window that has any (1 request, limit n).
    since = start date for a reused ticker (the first bars of an as-traded request are otherwise the EARLIER owner's)."""
    k = dict(asof=asof) if asof else {}
    for a, b in lib.W:
        if since and b < since: continue
        v = lib.pages("bars", [sym], max(a, since or a), b, cap=1, timeframe="1Day", adjustment="raw", limit=n, **k).get(sym)
        if v: return [(sym, 0, x["t"][:10], x["o"], x["h"], x["l"], x["c"], x["v"], x["n"], x["vw"]) for x in v]
    return []


def smoke_bars():
    """First-session daily bars of the smoke cases from the caches (missing probes are pulled: slow mode in market hours)."""
    f = D + "/smoke_first.parquet"; fr = D + "/smoke_raw.parquet"; f2 = D + "/smoke_raw2.parquet"; fb = D + "/../skep_d/probe.parquet"
    F = pd.read_parquet(f) if os.path.exists(f) else pd.DataFrame([r for s, _, _ in CASES if s not in RAW + list(RAW2) + BORROWED for r in probe(s, asof=None)], columns=BAR)
    F.to_parquet(f); F = F[~F.sym.isin(RAW + list(RAW2) + BORROWED)]
    if os.path.exists(fr): R0 = pd.read_parquet(fr)
    else: R0 = pd.DataFrame([r for s in RAW for r in probe(s)], columns=BAR); R0.to_parquet(fr)
    if os.path.exists(f2): R2 = pd.read_parquet(f2)
    else:
        B = pd.read_parquet(fb) if os.path.exists(fb) else pd.DataFrame(columns=BAR); B = B[B.sym.isin(BORROWED)]
        R2 = pd.concat([B] + [pd.DataFrame(probe(s, 60, since=d), columns=BAR) for s, d in RAW2.items()] + [pd.DataFrame(probe(s, 60), columns=BAR) for s in BORROWED if s not in set(B.sym)])
        R2.to_parquet(f2)
    A = pd.concat([F, R0, R2]); lib.guard_dates(A.day); ph = A[A.v <= 0].groupby("sym").size()
    return A[A.v > 0].copy(), ph


def smoke_table(O, final=False):
    a = pd.read_parquet(D + "/assets.parquet").set_index("symbol"); F, ph = smoke_bars(); fd = F.groupby("sym").day.min()
    s = pd.DataFrame(dict(sym=fd.index, seg=0, m0=fd.str[:7].values, m1="", nmon=0, maxdv=0.0, jump="", dead=~fd.index.isin(a.index)))
    s.loc[s.sym.isin(["PS", "META", "WTRE"]), "dead"] = True                                   # an EARLIER owner of a reused ticker: the asset name is not its name
    s["name"] = np.where(s.dead, "", s.sym.map(a.name).fillna("")); s["ncls"] = [lib.name_class(n, y) for n, y in zip(s.name, s.sym)]
    s = mapped_flag(s, pd.DataFrame([(k, v, "9999-12") for k, v in MAPPED_FIRST.items()], columns=["sym", "m0", "m1"]))
    if not os.path.exists(D + "/act_name_changes.parquet"):                    # three narrow announcement windows (3 requests); the full `actions` step overwrites them
        out = {}
        for w in (("2020-03-28", "2020-04-08"), ("2021-09-10", "2021-09-20"), ("2019-10-21", "2019-10-31")):
            for k, v in lib.actions(ACT, *w).items(): out.setdefault(k, []).extend(v)
        for k, v in out.items(): pd.DataFrame(v).astype(str).to_parquet(f"{D}/act_{k}.parquet")
    x = classify(F, pd.DataFrame(columns=["sym", "seg", "last_day", "last_c", "last_v"]), O if O is not None and len(O) else False, s, verbose=False).set_index("sym"); cal = lib.Cal(); R = []
    for k, exp, what in CASES:
        if k not in x.index: R.append(dict(sym=k, expected_first=exp, found_first="no bars", day_ok=False, expected_class=what, class_ok=False)); continue
        r = x.loc[k]; lk = lib.lockup_day(r.first_day, cal) if r.cls in EVENT_CLS else ("", ""); want = what.split(" ")[0].rstrip(":")
        ok = (r.cls == want) or ("must not be ipo" in what and not r.cls.startswith("ipo")); pend = r.cls == "ipo_unconfirmed" and not final
        R.append(dict(sym=k, expected_first=exp, found_first=r.first_day, day_ok=r.first_day.startswith(exp.lstrip("~")), expected_class=what, found_class=r.cls,
                      class_ok=("pending open step" if pend and (want == "ipo" or "must not" in what) else bool(ok)), placeholder_bars_dropped=int(ph.get(k, 0)),
                      on_asset_list=k in a.index, name=r["name"][:28], vol_ratio=round(r.vr, 1), med20=round(r.med20, 2), rng20=round(r.rng20, 3), pinned=bool(r.pinned),
                      open_et=("" if np.isnan(r.open_min) else f"{9 + (30 + int(r.open_min)) // 60:02d}:{(30 + int(r.open_min)) % 60:02d}"),
                      premarket_bars=("" if np.isnan(r.pre) else int(r.pre)), from_sym=r.from_sym, lock_day_rule=lk[0] or lk[1]))
    return pd.DataFrame(R), fd, s


def smoke():
    g = D + "/smoke_open2.parquet"; g0 = D + "/smoke_open.parquet"; O = pd.read_parquet(g) if os.path.exists(g) else pd.read_parquet(g0) if os.path.exists(g0) else None
    R, _, _ = smoke_table(O); os.makedirs(lib.RES, exist_ok=True); R.to_csv(lib.RES + "/smoke.csv", index=False)
    print(R.drop(columns=["expected_class", "name"]).to_string()); bad = R[~R.day_ok.astype(bool)]
    print("requests this run", lib.N[0], "| logged in all", lib.nreq(), "| wrong first day:", list(bad.sym), "| class pending the after-close open step:", int((R.class_ok == "pending open step").sum()), "| class wrong:", list(R.sym[R.class_ok.astype(str) == "False"]))
    if len(bad): raise SystemExit("SMOKE FAILED: wrong first day for " + ", ".join(bad.sym))


def precheck():
    """After 16:05 ET, BEFORE the bulk list: (1) monthly as-traded bars of reused / dead tickers: are gap months zero-volume rows, and
    do the runs split and end where they should; (2) the real day-1 open step (5-minute bars from 04:00 ET) on every smoke case.
    Exits 1 on a wrong first day, a wrong run or a wrong class, so that the list is never built on a rule that fails a known case."""
    lib.assert_closed(); T = ["S", "AI", "HTZ", "CART", "TWTR", "APRN"]; z = {}; bad = []
    for a, b in lib.W:
        for k, v in lib.pages("bars", T, a, b, timeframe="1Month", adjustment="raw", asof="-").items(): z.setdefault(k, []).extend(v)
    print("zero-volume placeholder MONTHS returned:", {k: sum(1 for b in v if not b["v"] > 0) for k, v in z.items()})
    m = pd.DataFrame(lib.month_rows(z), columns=lib.SEG_COLS); print(m.drop(columns=["maxdv"]).to_string())
    for k, col, want in (("S", "m0", "2021-06"), ("AI", "m0", "2020-12"), ("CART", "m0", "2023-09"), ("TWTR", "m1", "2022-10"), ("APRN", "m1", "2023-11")):
        if want not in set(m[m.sym == k][col]): bad.append(f"{k}: no run with {col} = {want}")
    if m[m.sym == "HTZ"].seg.max() < 1: print("NOTE: HTZ shows one unbroken run (expected a break after 2020-10)")
    R, fd, s = smoke_table(None); J = [(k, (fd[k], s[s.sym == k])) for k in R.sym if k in fd.index and fd[k] >= lib.IPO_A]
    O = lib.run_parts("smoke_open", J, _open_job, OPEN); O.to_parquet(D + "/smoke_open2.parquet"); R, _, _ = smoke_table(O, final=True)
    R.to_csv(lib.RES + "/precheck.csv", index=False); R.to_csv(lib.RES + "/smoke.csv", index=False); print(R.drop(columns=["expected_class", "name"]).to_string())
    bad += [f"{r.sym}: first day {r.found_first}, expected {r.expected_first}" for r in R.itertuples() if not r.day_ok]
    bad += [f"{r.sym}: class {r.found_class}, expected {r.expected_class[:40]}" for r in R.itertuples() if r.class_ok is not True and str(r.class_ok) != "True"]
    print("requests this run", lib.N[0], "| logged in all", lib.nreq())
    if bad: print("PRECHECK FAILED - do not build the list; a fix is list rule 2 (counted) and may use only first-day facts:\n  " + "\n  ".join(bad)); raise SystemExit(1)
    print("PRECHECK OK: placeholder months handled, every known case dated and classed as expected")


if __name__ == "__main__":
    {"assets": assets, "months": months, "first": first, "actions": actions, "open": open_, "list": make_list, "smoke": smoke, "sample": sample, "precheck": precheck}[sys.argv[1]]()
