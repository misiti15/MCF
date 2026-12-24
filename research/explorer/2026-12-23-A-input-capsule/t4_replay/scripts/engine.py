"""FASTSIG-KA port: fastval's frozen lone-setup engine reading ONLY one input root (an unpacked capsule), with a pluggable
clock for the quote second.
  KA_ROOT    folder that holds <day>/ capsule folders (layout: build_root.py docstring; file names are globbed)
  KA_QUOTES  lfo_sip (KA: other families' recorded quote at that decision, else SIP at the fetch second) | leak (own
             recorded quotes too, else params_v2) | leak_sip (own recorded quotes, else SIP at the fetch second) | model
  KA_LAG     K0: "zero" (default) | "const:<seconds>" | "<file.py>:<function>" -> f(ctx) returning seconds after the decision
             ctx = {root, account, day, setup, family, symbol, side, now (NY Timestamp of the decision poll),
                    own (this setup's predicted signals of that poll [(symbol, side), ...] from KA_OWN, or None)}
  KA_OWN     optional: runs folder of an earlier arm (K0); gives ctx["own"]
  KA_SIP     SIP cache folder (default <scratch>/sip, jsonl lines [symbol, utc_ns_of_the_second, [bid, ask, quote_time, bps] | null])
  KA_NET=0   no network: a quote that is not cached raises (counted run)
  KA_BOOK=family  hide the setup's own -FD/-WB/-RQ twins from the frozen book too (default: only the exact setup, as fastval)
Quotes at non-decision moments (fills / exits inside a poll with no decision on that symbol) keep lag 0 in every arm.
Educational only - not financial advice. Research only (simulated broker; GET-only market data)."""
import glob, gzip, hashlib, importlib.util, io, json, os, pickle, resource, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fs_lib as F  # noqa: E402  (chdir to the code copy)
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402
from ka_root import root  # noqa: E402
from mcf.replay import store, livecal, harness as H  # noqa: E402

NY = "America/New_York"
ROOT = Path(os.environ.get("KA_ROOT", str(F.ENG / "roots/fv")))
MODE = os.environ.get("KA_QUOTES", "lfo_sip")
SIPDIR = Path(os.environ.get("KA_SIP", str(F.ENG.parent / "sip")))
NET = os.environ.get("KA_NET", "1") != "0"
NONLAB = os.environ.get("KA_NONLAB") == "1"      # [added] also run non-lab setups on the whole universe (slow; off = fastval)
BOOKHIDE = os.environ.get("KA_BOOK", "setup")
ACCS = ("primary", "testing", "testing2", "gen", "graveyard", "livelab", "explore1", "testingd", "testinge", "testingf")
BR2ACC = {H.data_branch(a): a for a in ACCS}
CUR: dict = {"day": None}


# ------------------------------------------------------------------ no git, ever: every input comes from the root
def _nogit(*a, **k):
    raise RuntimeError(f"subprocess blocked inside the engine: {a[:1]}")


subprocess.run = _nogit
subprocess.Popen = _nogit


def _one(day, *pats):
    for p in pats:
        g = sorted(glob.glob(str(ROOT / str(day) / p)))
        if g:
            return Path(g[0])
    raise FileNotFoundError(f"capsule {ROOT}/{day}: no {pats}")


def D(day):
    return str(pd.Timestamp(str(day)).date())


def set_day(day):
    d = D(day)
    if CUR["day"] == d:
        return
    CUR.update(day=d, bars=_one(d, f"bars/1min-{d}.parquet", "bars/1min*.parquet"), day1=_one(d, f"bars/1day-{d}.parquet", "bars/1day*.parquet"))
    store.PACKS = CUR["bars"].parent
    # caches (frames, breadth, keep-sets) are keyed by the capsule's manifest hash: a rebuilt capsule never meets a stale cache
    fp = hashlib.sha256((ROOT / d / "manifest.json").read_bytes()).hexdigest()[:10]
    CUR["cache"] = F.ENG / "cache" / ROOT.name / f"{d}_{fp}"; F.CACHE = CUR["cache"]; os.environ["TM_BREADTH"] = str(F.CACHE); F.CACHE.mkdir(parents=True, exist_ok=True)
    _U.clear(); F._PRI.clear(); F._BOOK.clear(); _RAW.clear(); _CFG.clear()
    from mcf.strategies import lab_context as LC
    LC._CACHE.clear()


def _chk(d):
    if D(d) != CUR["day"]:
        raise RuntimeError(f"input asked for {d}, capsule is {CUR['day']}")


def pack_path(d, kind="1min"):
    _chk(d)
    return CUR["bars"] if kind == "1min" else CUR["day1"]


store.pack_path = pack_path
_U: dict = {}
_CFG: dict = {}
_RAW: dict = {}


def cap_universe(acc):
    if acc not in _U:
        _U[acc] = pd.read_csv(_one(CUR["day"], f"universe/{acc}.csv.gz", f"universe/{acc}.csv"), keep_default_na=False)
    return _U[acc]


def live_universe(d, branch="origin/mcf-data"):
    _chk(d)
    return set(cap_universe(BR2ACC[branch]).symbol.astype(str))


def shortable_on(branch, day):
    _chk(day)
    u = cap_universe(BR2ACC[branch]); t = lambda x: str(x).strip().lower() == "true"
    return {str(s): (t(a), t(b)) for s, a, b in zip(u.symbol, u.shortable, u.easy_to_borrow)}


def earnings_blackout(d, branch="origin/mcf-data"):
    _chk(d)
    return set(json.loads(_one(d, f"earnings/{BR2ACC[branch]}.json").read_text()).get("symbols", {}))


def frozen_setups(d, branch="origin/mcf-data"):
    _chk(d)
    return json.loads(_one(d, f"setups/{BR2ACC[branch]}.json").read_text())


def config_at(account, day):
    _chk(day)
    if account not in _CFG:
        f = _one(day, f"config/{account}.yaml", f"config/merged/{account}.json", f"config/merged/{account}.yaml")
        _CFG[account] = json.loads(f.read_text()) if f.suffix == ".json" else yaml.safe_load(f.read_text())
        _CFG[account].setdefault("_commit", "capsule")
    return json.loads(json.dumps(_CFG[account], default=str))


def _chunks(branch, folder):
    kind, day = folder.split("/"); _chk(day)
    fs = sorted((ROOT / day / kind / BR2ACC[branch]).glob("*.jsonl*")) or sorted((ROOT / day / kind).glob(f"{BR2ACC[branch]}.jsonl*"))
    if not fs:
        raise FileNotFoundError(f"capsule {day}: no {kind} for {BR2ACC[branch]}")
    for f in fs:
        b = f.read_bytes()
        yield gzip.decompress(b).decode() if f.suffix == ".gz" else b.decode()


def poll_log(branch, day):
    k = ("polls", branch, str(day))
    if k not in _RAW:
        out = []
        for txt in _chunks(branch, f"polls/{day}"):
            for line in txt.splitlines():
                try:
                    x = json.loads(line)
                except ValueError:
                    continue
                late = {s: hhmm for hhmm, syms in (x.get("late") or {}).items() for s in syms}
                out.append((pd.Timestamp(f"{day} {x['t']}", tz=NY), float(x.get("ms") or 0) / 1000.0, late))
        out.sort(key=lambda p: p[0])
        _RAW[k] = tuple(out)
    return _RAW[k]


store.live_universe, store.earnings_blackout, store.frozen_setups = live_universe, earnings_blackout, frozen_setups
livecal.shortable_on, livecal.poll_log, livecal._branch_chunks = shortable_on, poll_log, _chunks
H.config_at = config_at


def full_priors(day):
    k = D(day)
    if k not in F._PRI:
        F._PRI.clear()
        f = _one(k, f"priors/{k}.pkl.gz", "priors/live.pkl", "priors/live.pkl.gz")
        with (gzip.open if f.suffix == ".gz" else open)(f, "rb") as fh:
            F._PRI[k] = pickle.load(fh)
    return F._PRI[k]


F.full_priors = full_priors


def journal(folder):
    """(trades, signals) of the capsule's journal slice: parquet pair or one sqlite file per account; run 1 (Live) only."""
    f = Path(folder) / "journal"
    if (f / "trades.parquet").exists():
        t, s = pd.read_parquet(f / "trades.parquet"), pd.read_parquet(f / "signals.parquet")
    else:
        import sqlite3
        T, G = [], []
        for x in sorted(f.glob("*.db")):
            c = sqlite3.connect(f"file:{x}?mode=ro", uri=True)
            T.append(pd.read_sql("select * from trades where run_id=1", c).assign(account=x.stem)); G.append(pd.read_sql("select * from signals where run_id=1", c).assign(account=x.stem)); c.close()
        if not T:
            raise FileNotFoundError(f"{f}: no journal slice")
        t, s = pd.concat([x for x in T if len(x)], ignore_index=True), pd.concat([x for x in G if len(x)], ignore_index=True)
    return t[t.run_id == 1], s[s.run_id == 1]


# ------------------------------------------------------------------ frozen live book from the journal slice of the capsule
def live_book(account, day, setup):
    _chk(day)
    if "pool" not in F._BOOK:
        p, a = journal(ROOT / D(day))
        if "run_id" in p:
            p = p[p.run_id == 1]
        p = p.rename(columns={"strategy": "setup"}); p = p[p.exit_time.notna()].sort_values("account").drop_duplicates(["setup", "symbol", "entry_time"])
        p["eu"] = pd.to_datetime(p.entry_time, utc=True, format="ISO8601").dt.as_unit("ns").astype("int64")
        p["xu"] = pd.to_datetime(p.exit_time, utc=True, format="ISO8601").dt.as_unit("ns").astype("int64")
        p["fam"] = p.setup.map(root)
        F._BOOK["pool"] = p
        if "run_id" in a:
            a = a[a.run_id == 1]
        F._BOOK["nsig"] = a.groupby("account").size().to_dict()
        a = a[a.reason.fillna("").str.contains("halted|scaled loss limit|shock-v|^daily loss limit", regex=True)].copy()
        a["t"] = pd.to_datetime(a.ts, utc=True, format="ISO8601").dt.as_unit("ns").astype("int64")
        F._BOOK["halt"] = a.groupby("account").t.min().to_dict()
    if not F._BOOK["nsig"].get(account):
        raise RuntimeError(f"journal slice has 0 live signals for {account} {day}")
    p = F._BOOK["pool"]
    x = p[(p.account == account) & (p.date.astype(str) == D(day)) & (p.setup != setup)]
    own = x.fam == root(setup)
    CUR["stats"]["book_lots"], CUR["stats"]["book_own_family_lots"] = int(len(x)), int(own.sum())
    if BOOKHIDE == "family":
        x = x[~own]
    return {s: (g.side.to_numpy(), g.eu.to_numpy(), g.xu.to_numpy()) for s, g in x.groupby("symbol")}, F._BOOK["halt"].get(account)


F.live_book = live_book


# ------------------------------------------------------------------ recorded quotes, attributed to their setup
def raw_quotes(branch, day):
    k = ("quotes", branch, str(day))
    if k not in _RAW:
        rows = []
        for txt in _chunks(branch, f"quotes/{day}"):
            for line in txt.splitlines():
                try:
                    x = json.loads(line); bid, ask = x.get("bid"), x.get("ask")
                    if bid is None or ask is None or not (float(bid) > 0 and float(ask) >= float(bid)):
                        continue
                    t = pd.Timestamp(x["t"]).tz_convert(NY).floor("s")
                    qts = pd.Timestamp(x["qts"]) if x.get("qts") else None
                    bps = x.get("bps")
                    if bps is None:
                        mid = (float(bid) + float(ask)) / 2; bps = (float(ask) - float(bid)) / mid * 1e4
                    rows.append((str(x["sym"]), t.as_unit("ns").value, root(x.get("strat", "")), (float(bid), float(ask), qts, float(bps))))
                except (ValueError, KeyError, TypeError, AttributeError):
                    continue
        _RAW[k] = rows
    return _RAW[k]


def quote_log(branch, day):
    if MODE == "model":
        return {}
    out = {}
    for s, tv, fam, v in raw_quotes(branch, str(day)):
        if MODE == "lfo_sip" and fam == CUR["fam"]:
            CUR["stats"]["own_dropped"] += 1
            continue
        out.setdefault((s, tv), v)
    if MODE in ("lfo_sip", "leak_sip"):
        out[("__force_install__", 0)] = (1.0, 1.0, None, 0.0)
    return out


livecal.quote_log = quote_log

# ------------------------------------------------------------------ SIP NBBO as of a second
_SIP: dict = {}
_SIPF = {"fh": None}
_SESS = {"s": None}


def load_sip(files=None):
    for f in files or glob.glob(str(SIPDIR / "*.jsonl")):
        for line in open(f):
            try:
                x = json.loads(line)
                if isinstance(x, list) and len(x) == 3 and isinstance(x[1], int):
                    s, tv, v = x
                    _SIP[(s, tv)] = None if v is None else (float(v[0]), float(v[1]), v[2], float(v[3]))
            except (ValueError, TypeError, IndexError):
                continue
    return len(_SIP)


def _get(sym, t):
    import requests
    if _SESS["s"] is None:
        s = requests.Session()
        s.headers.update({"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
        _SESS["s"] = s
    tu = t.tz_convert("UTC")
    for w in (5, 120, 900):
        q = None
        for a in range(8):
            try:
                r = _SESS["s"].get(f"https://data.alpaca.markets/v2/stocks/{sym}/quotes",
                                   params={"start": (tu - pd.Timedelta(seconds=w)).isoformat().replace("+00:00", "Z"),
                                           "end": tu.isoformat().replace("+00:00", "Z"), "feed": "sip", "limit": 20, "sort": "desc"}, timeout=30)
                if r.status_code == 429 or r.status_code >= 500:
                    time.sleep(min(2 + 2 * a, 20)); continue
                q = (r.json().get("quotes") or []) if r.ok else []
                break
            except Exception:
                time.sleep(1 + a)
        if q is None:
            raise RuntimeError(f"SIP quote fetch failed after retries: {sym} {tu}")      # never cached as "no quote"
        for x in q:
            if x["ap"] > 0 and x["bp"] > 0 and x["ap"] >= x["bp"]:
                mid = (x["ap"] + x["bp"]) / 2
                return (float(x["bp"]), float(x["ap"]), x["t"], (x["ap"] - x["bp"]) / mid * 1e4)
    return None


def sip_quote(sym, sec):
    k = (sym, int(sec.as_unit("ns").value))
    if k not in _SIP:
        if not NET:
            raise RuntimeError(f"KA_NET=0 and no cached SIP quote for {sym} {sec}")
        v = _get(sym, sec); _SIP[k] = v
        if _SIPF["fh"] is None or _SIPF["pid"] != os.getpid():
            SIPDIR.mkdir(parents=True, exist_ok=True)
            _SIPF.update(fh=open(SIPDIR / f"t4_{os.getpid()}.jsonl", "a"), pid=os.getpid())
        _SIPF["fh"].write(json.dumps([sym, k[1], None if v is None else [v[0], v[1], str(v[2]), v[3]]]) + "\n"); _SIPF["fh"].flush()
        CUR["stats"]["sip_fetched"] += 1
    else:
        CUR["stats"]["sip_cached"] += 1
    CUR["sipkeys"].add(k)
    v = _SIP[k]
    return None if v is None else (v[0], v[1], pd.Timestamp(v[2]) if v[2] else None, v[3])


# ------------------------------------------------------------------ the clock
def make_lag(spec):
    if not spec or spec == "zero":
        return lambda c: 0.0
    if spec.startswith("const:"):
        x = float(spec.split(":", 1)[1])
        return lambda c: x
    f, fn = spec.rsplit(":", 1)
    sp = importlib.util.spec_from_file_location("ka_lagmod", f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return getattr(m, fn)


LAG = make_lag(os.environ.get("KA_LAG"))
OWN = os.environ.get("KA_OWN")


def own_signals(account, day, setup):
    """This setup's predicted signals per poll second from an earlier arm: {ns: [(symbol, side), ...]} in engine order."""
    if not OWN:
        return None
    try:
        x = pd.read_csv(Path(OWN) / account / D(day) / f"{setup}.signals.csv.gz", keep_default_na=False, na_values=[""], dtype={"symbol": str})
    except pd.errors.EmptyDataError:
        return {}
    out = {}
    for t, s, sd in zip(pd.to_datetime(x.ts, utc=True, format="ISO8601"), x.symbol, x.side):
        out.setdefault(t.floor("s").as_unit("ns").value, []).append((s, int(sd)))
    return out


_orig_rec = livecal.Calibrator._recorded_at


def _recorded_at(self, r, sym):
    now = getattr(r, "_now", None)
    dec = CUR["dec"] if (CUR["dec"] is not None and CUR["dec"][0] == sym) else None
    rec = _orig_rec(self, r, sym)
    if rec is not None:
        CUR["stats"]["other_family_quote" if dec else "other_family_quote_nondecision"] += 1
        return rec
    if MODE not in ("lfo_sip", "leak_sip") or now is None:
        return None
    now = pd.Timestamp(now); now = (now if now.tzinfo else now.tz_localize(NY)).tz_convert(NY)
    k = (sym, now.floor("s").as_unit("ns").value)
    if dec:
        own = None if CUR["own"] is None else CUR["own"].get(k[1], [])
        lag = float(LAG({"root": ROOT, "account": CUR["account"], "day": CUR["day"], "setup": CUR["setup"], "family": CUR["fam"],
                         "symbol": sym, "side": dec[1], "now": now, "own": own}))
        q = sip_quote(sym, (now + pd.Timedelta(seconds=lag)).floor("s"))
        CUR["memo"][k] = q
        CUR["log"].append((sym, dec[1], now.isoformat(), round(lag, 2), *(q[:2] if q else (None, None))))
        CUR["stats"]["decisions_sip"] += 1
        CUR["stats"]["decisions_model_fallback"] += q is None
        return q
    return CUR["memo"][k] if k in CUR["memo"] else sip_quote(sym, now.floor("s"))


livecal.Calibrator._recorded_at = _recorded_at


# ------------------------------------------------------------------ keep-sets (prefilter result; quotes and the book do not affect it)
def keep_path(account, day, setup):
    return CUR["cache"] / "keep" / account / f"{setup}.json"


def keep_set(setup, account, day, cfg=None, pri=None, syms=None, st=None):
    p = keep_path(account, day, setup)
    if p.exists():
        return json.loads(p.read_text())
    if isinstance(st, F.SS.LabStrategy):
        # fs_lib proves once per setup that its mask is row-wise (stacked = per symbol, every symbol of the first session it
        # meets with a hit) and then stops testing; that verdict is kept on disk per module text instead of per process
        mod = Path(str(cfg["strategies"][setup].get("module") or "")); h = hashlib.sha256(mod.read_bytes() if mod.is_file() else b"").hexdigest()[:10]
        rw = F.ENG / "cache" / "rowwise" / f"{setup}__{h}"
        if setup not in F.ROWWISE and rw.exists():
            F.ROWWISE[setup] = rw.read_text() == "1"
        keep, _, pf = F.prefilter_cached(st, cfg, pd.Timestamp(D(day)).date(), syms, pri)
        if setup in F.ROWWISE and not rw.exists():
            rw.parent.mkdir(parents=True, exist_ok=True); rw.write_text("1" if F.ROWWISE[setup] else "0")
    else:                                          # [added, KA_NONLAB=1] no lab mask: the whole universe (or the setup's own symbols)
        own = getattr(st, "symbols", None); keep = [s for s in syms if not own or s in own]; pf = {"kept": len(keep), "nonlab": True}
    p.parent.mkdir(parents=True, exist_ok=True); t = p.with_suffix(f".{os.getpid()}")
    t.write_text(json.dumps({"keep": sorted(keep), "pf": pf})); t.replace(p)
    return {"keep": sorted(keep), "pf": pf}


def run_one(setup, account, day, out_dir=None, keep_only=False):
    """fs_lib.run_one with the prefilter result cached; otherwise the same steps in the same order."""
    ru = lambda: sum(resource.getrusage(resource.RUSAGE_SELF)[:2])
    t0, c0 = time.time(), ru(); set_day(day); d = pd.Timestamp(CUR["day"]).date(); branch = H.data_branch(account)
    CUR.update(fam=root(setup), setup=setup, account=account, dec=None, memo={}, log=[], sipkeys=set(),
               stats={k: 0 for k in ("own_dropped", "other_family_quote", "other_family_quote_nondecision", "sip_fetched", "sip_cached", "decisions_sip", "decisions_model_fallback")})
    os.environ["MCF_ASOF"] = CUR["day"]
    cfg = F.lone_cfg(account, d, setup)
    if cfg is None:
        return {"setup": setup, "account": account, "day": CUR["day"], "enabled": False}
    pri = full_priors(d); syms = F.universe(cfg, d, branch, pri)
    st = [s for s in F.SS.build_strategies(cfg) if s.name == setup]
    if not st or (not isinstance(st[0], F.SS.LabStrategy) and not NONLAB):
        raise NotImplementedError(f"{setup}: not a lab setup, FASTSIG cannot run it")
    st = st[0]
    from mcf.strategies.lab_context import BREADTH_COLS
    if set(getattr(st, "context", None) or ()) & set(BREADTH_COLS):
        F._inject_breadth(d)
    t1 = time.time(); hit = keep_path(account, d, setup).exists()
    K = keep_set(setup, account, d, cfg, pri, syms, st); t2 = time.time()
    if keep_only:
        return {"setup": setup, "account": account, "day": CUR["day"], "enabled": True, "prefilter": K["pf"], "wall": round(t2 - t0, 2)}
    extra = (set(getattr(st, "context_symbols", None) or ()) | set(getattr(st, "daily_context_symbols", None) or ()) | F.pinned_symbols(cfg)) & set(pri)
    use = set(K["keep"]) | extra
    bars = dict(sorted(store.load_day(d, sorted(use)).items())) if use else {}
    priors = {s: pri[s] for s in use if s in pri}
    cal = livecal.Calibrator(F.PARAMS, branch, CUR["day"])
    if not cal.polls:
        raise RuntimeError("empty poll log")
    CUR["own"] = own_signals(account, d, setup)
    inner = F.book_hook(account, d, setup, cal)

    def hook(r, **kw):
        inner(r=r, **kw)
        o = r._enter

        def enter(sig, px, key, ctx, now):
            CUR["dec"] = (sig.symbol, int(sig.side))
            try:
                return o(sig, px, key, ctx, now)
            finally:
                CUR["dec"] = None
        r._enter = enter
    t3 = time.time()
    res = H.run_session(cfg, d, bars, priors, fills="costs", limit_fill="through", exact=False, check=0, log=lambda m: None, hook=hook,
                        shortable=livecal.shortable_for(F.PARAMS, branch, CUR["day"]))
    t4 = time.time()
    miss = sorted(set(getattr(st, "daily_context_symbols", None) or ()) - set(pri))
    s = {"setup": setup, "account": account, "day": CUR["day"], "enabled": True, "universe": len(syms), "prefilter": K["pf"], "keep_cached": hit,
         "symbols_run": len(bars), "polls": res["stats"]["polls"], "t_prefilter": round(t2 - t1, 2), "t_run": round(t4 - t3, 2),
         "wall": round(t4 - t0, 2), "cpu": round(ru() - c0, 2), "live_cal": cal.notes, "book": inner.stats, "daily_context_missing": miss,
         "ka_quotes": {"mode": MODE, "lag": os.environ.get("KA_LAG", "zero"), "sip_points": len(CUR["sipkeys"]), **CUR["stats"]}}
    if out_dir is not None:
        o = Path(out_dir) / account / CUR["day"]; o.mkdir(parents=True, exist_ok=True)
        for k in ("signals", "trades", "whatif"):
            x = res[k]
            if len(x) and "strategy" in x:
                x = x[x.strategy == setup]
            x.to_csv(o / f"{setup}.{k}.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
        (o / f"{setup}.quotes.json").write_text(json.dumps(CUR["log"]))
        (o / f"{setup}.stats.json").write_text(json.dumps(s, default=str))
    return s
