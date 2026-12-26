"""A12 B7 TRUTH: triggers the replayed runner never decided, worked out WITHOUT the prototype. Educational only - not financial advice.
Offline recompute (not Session replay output, not Live). usage: python truth.py <checkout> <account> <YYYY-MM-DD> <out dir>
Inputs: session pack, priors and universe through mcf.replay.harness.session_inputs; poll times and late lists through livecal.poll_log (which parses the
account's Live poll log). Setup modules, feature maths and universe rules are MCF's own (shared with everybody: this file does not prove masks are right).
NOT used: the runner, its bookkeeping (r.bars, lab_bucket, moments), mcf.replay.fast, the prototype or anything it writes. See README.md for the rules."""
import sys, json, time, warnings, collections, random
ROOT, ACC, DAY, OUT = sys.argv[1:5]; sys.path.insert(0, ROOT); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from mcf.replay import harness, livecal
from mcf.strategies import setups as SS, lab_context as LC
from mcf.strategies.base import DayContext
from mcf.strategies.steady_research import _SRBase, SECTOR_ETFS
from mcf.strategies.index_dip import IndexDipBounce
from mcf.strategies.beginner_setups import BegGapAndGo
from mcf.backtest import engine as EN
from mcf import spy_exit, burst_tight
from mcf.data.bars import resample
NY = "America/New_York"; t0 = time.time(); say = lambda *a: print(ACC, DAY, round(time.time() - t0), "s", *a, flush=True)
BASE = pd.Timestamp(DAY + " 00:00", tz=NY).value; MIN = 60_000_000_000; hm = lambda m: f"{m // 60:02d}:{m % 60:02d}"
FLAT = 12 * 60 + 55 if DAY == "2026-12-24" else 15 * 60 + 55          # half day: 13:00 close, flatten 5 minutes before

# ---------------------------------------------------------------- inputs exactly as the replay harness builds them
cfg = harness.account_config(ACC, DAY, as_live=True); br = harness.data_branch(ACC)
raw, priors, notes = harness.session_inputs(cfg, DAY, universe="live", branch=br)
strats = SS.build_strategies(cfg); lab = [s for s in strats if isinstance(s, SS.LabStrategy)]; coded = [s for s in strats if s not in lab]
assert cfg["live"].get("same_setup_reentry") and not any(getattr(s, "ticker_split", None) for s in strats) and not any(s.daily_context_symbols for s in lab)
assert not any(isinstance(s, SS.HeatStrategy) for s in strats) and not cfg["universe"].get("top_n")
extra = set().union(*(getattr(s, "context_symbols", None) or set() for s in strats)) | ({"SPY"} if spy_exit.enabled(strats) or burst_tight.enabled(strats) else set())
if (cfg["live"].get("split_tape_short_gate") or {}).get("enabled"): extra |= {"QQQ", "IWM"}
watch = set(priors) | extra
bars = {s: b for s, b in raw.items() if s in watch and len(b)}; SY = list(bars)
mins = {s: ((b.index.as_unit("ns").asi8 - BASE) // MIN).astype(int) for s, b in bars.items()}
mcols = tuple(dict.fromkeys(c for s in lab for c in s.market_daily_cols)); IPRI = {LC.MARKET_KEY: LC.market_daily(priors, mcols)} if mcols else None
short_ok = livecal.shortable_for(livecal.load_params(f"{ROOT}/research/replay_cal/params_v2.json"), br, DAY) or {}
PIN = EN.pinned_symbols(cfg)

# ---------------------------------------------------------------- polls: what each one could see (cut minute per name)
P = []; prev = -1.0
for ts, sec, late in livecal.poll_log(br, DAY):
    x = (ts.value - BASE) / MIN
    if x < 570 or x >= FLAT or x <= prev: continue                    # the replay clock has moved past it (fetch time) or the session is over
    prev = x + sec / 60; P.append((x, int(x), {s: min(int(x), int(h[:2]) * 60 + int(h[2:]) + 1) for s, h in late.items()}, str(ts)[11:19]))
stale_min = int(cfg["live"].get("data_stale_min", (cfg["live"].get("outage") or {}).get("enter_pause_min", 5))); ffrac = float(cfg["live"].get("data_stale_fresh_frac", 0.05))
LASTI = np.full((len(P), len(SY)), -1, int)                          # index of the newest bar of name j at poll i (-1: none)
HID = np.zeros(len(P), int)
for j, s in enumerate(SY):
    cuts = np.array([p[2].get(s, p[1]) for p in P]); full = np.array([p[1] for p in P])
    LASTI[:, j] = np.searchsorted(mins[s], cuts) - 1; HID += (np.searchsorted(mins[s], full) - 1 != LASTI[:, j])
LASTM = np.stack([np.where(LASTI[:, j] >= 0, mins[s][np.maximum(LASTI[:, j], 0)], -1) for j, s in enumerate(SY)], 1)
STALE = np.array([p[0] >= 570 + stale_min and (LASTM[i] >= p[1] - stale_min).sum() < max(1.0, ffrac * max(len(watch), len(SY))) for i, p in enumerate(P)])
PM = np.array([p[1] for p in P]); JX = {s: j for j, s in enumerate(SY)}
say("names", len(SY), "polls", len(P), "stale polls", int(STALE.sum()), "hidden bars", int(HID.sum()), "first poll", P[0][3], "lab", len(lab), "coded", len(coded))

def ctx_of(s, n, peers=None):
    p, b = priors[s], bars[s].iloc[:n]
    return DayContext(symbol=s, date=pd.Timestamp(DAY).date(), bars=b, prev_close=p.prev_close, prev_high=p.prev_high, prev_low=p.prev_low, atr=p.atr, avg_dollar_volume=p.adv,
                      avg_cum_volume=p.avg_cum, avg_move=p.avg_move, prior5=getattr(p, "tail5", None), sma20=getattr(p, "sma20", float("nan")), peers=peers, index_priors=IPRI)
RV = {}
def rv(s):
    if s not in RV: RV[s] = ctx_of(s, len(bars[s])).rvol()
    return RV[s]
UOK = {s for s in SY if s in priors and EN.universe_ok(ctx_of(s, 1), cfg)}
def tradable(s, n):                                                  # universe rule + in-play rule with n bars on the table
    if s not in UOK: return False
    c = ctx_of(s, n); return bool(EN.in_play_filter([c], [rv(s).iloc[min(4, n - 1)]], cfg)[0])

# ---------------------------------------------------------------- market context: full table, and the table as each poll saw it
A = {k: np.concatenate([bars[s][k].to_numpy(float) for s in SY]) for k in ("open", "high", "low", "close", "volume")}
Am = np.concatenate([mins[s] for s in SY]); As = np.repeat(np.arange(len(SY)), [len(mins[s]) for s in SY]); G = As * 400 + Am // 5
def breadth(cuts):
    k = Am < cuts[As]; g = G[k]; st = np.flatnonzero(np.r_[True, g[1:] != g[:-1]]); en = np.r_[st[1:], len(g)] - 1
    o, c, v = A["open"][k][st], A["close"][k][en], np.add.reduceat(A["volume"][k], st); h, l = np.maximum.reduceat(A["high"][k], st), np.minimum.reduceat(A["low"][k], st)
    s, b = g[st] // 400, g[st] % 400; first = st * 0 + np.maximum.accumulate(np.where(np.r_[True, s[1:] != s[:-1]], np.arange(len(s)), 0))
    def cum(x): q = np.zeros((len(SY), 200)); q[s, b] = x; return np.cumsum(q, 1)[s, b]      # one running sum per name (a single long sum loses digits and breaks exact ties)
    with np.errstate(all="ignore"):
        cv = cum(v); vw = cum((h + l + c) / 3 * v) / np.where(cv != 0, cv, np.nan); vd = (c - vw) / vw * 100; fo = (c / o[first] - 1) * 100
    out = {}
    for n, x in (("breadth", vd), ("breadth_open", fo)):
        ok = np.isfinite(x); a = np.bincount(b[ok], (x[ok] > 0).astype(float), 400); q = np.bincount(b[ok], minlength=400); out[n] = np.where(q > 0, a / np.maximum(q, 1), np.nan)
    return out
def table(cuts):
    T = breadth(cuts)
    for c, s, fn in (("spy_fo", "SPY", LC._index_fo), ("qqq_fo", "QQQ", LC._index_fo), ("qqq_vwap", "QQQ", LC._index_vwap)):
        a = np.full(400, np.nan)
        if s in bars:
            x = fn(bars[s].iloc[: int(np.searchsorted(mins[s], cuts[JX[s]]))]); a[((x.index.as_unit("ns").asi8 - BASE) // MIN // 5).astype(int)] = x.to_numpy(float)
        T[c] = a
    return T
need = bool(any(s.context for s in lab)); FULL = table(np.full(len(SY), 2000)); CN = ("breadth", "breadth_open", "spy_fo", "qqq_fo", "qqq_vwap")
cuts_at = lambda i: np.array([P[i][2].get(s, P[i][1]) for s in SY])
TP = {i: table(cuts_at(i)) for i in range(len(P)) if need and not STALE[i] and P[i][1] >= 585 and P[i][1] <= 965} if need else {}
SEEN = {c: FULL[c].copy() for c in CN}                               # each 5-minute value as the FIRST poll after its close saw it
for b in range(114, 192):
    i = next((i for i in TP if P[i][1] >= b * 5 + 5), None)
    if i is not None:
        for c in CN: SEEN[c][b] = TP[i][c][b]
ref = LC._breadth(bars); rb = ((ref.index.as_unit("ns").asi8 - BASE) // MIN // 5).astype(int)
chk_b = float(max(np.nanmax(np.abs(FULL[c][rb] - ref[c].to_numpy(float))) for c in ("breadth", "breadth_open"))); say("breadth table built; largest difference to MCF's own", chk_b)

# ---------------------------------------------------------------- lab setups: frames, masks, refire chain
class _Grab:                                                         # lets the real generate() build its frame; no mask is asked
    SIDE, GEOM, LAYERS = "long", "t1s1", []
    @staticmethod
    def mask(f): return np.zeros(len(f), bool)
def frame(s):
    st = lab[0]; keep = (st.mod, st.context); st.mod, st.context = _Grab, (); SS._LAB_FRAMES.clear(); SS._LAB_D5[:] = [None, None]; c = ctx_of(s, len(bars[s]))
    try: SS.LabStrategy.generate(st, c)
    finally: st.mod, st.context = keep
    return c, SS._LAB_D5[1], next(iter(SS._LAB_FRAMES.values()), None)
def with_ctx(st, f, bk, T):
    if not st.context: return f
    g = f.copy()
    for c in st.context: g[c] = T[c][bk] if c in CN else float((IPRI or {}).get(LC.MARKET_KEY, {}).get(c, np.nan))
    return g
def chain(st, c, d5, g):
    """(raw hits in the window, emitting decision bars) on frame g under the setup's own refire rule."""
    tod = g["tod"].to_numpy(); lo, hi = st.window or (950, 1500); m = np.asarray(st.mod.mask(g), bool) & (tod >= max(950, lo)) & (tod <= min(1500, hi)); h = np.flatnonzero(m)
    if not len(h): return h, []
    ok = lambda i: st._signal(c, c.bars, d5, g, i) is not None
    return h, (SS.refire_select(h, st.refire_cooldown, valid=ok) if st.refire else ([int(h[0])] if ok(h[0]) else []))
ROWS, RAW, REAL, diffs, mask_err = [], [], [], 0, collections.Counter()   # REAL = signals the replay should have journaled
SAMPLE = []; rnd = random.Random(12)
for n, s in enumerate(SY):
    if s not in UOK or not lab: continue
    use = [st for st in lab if priors[s].adv >= st.min_adv and (st.symbols is None or s in st.symbols)]
    if not use or not any(tradable(s, q) for q in range(1, min(5, len(mins[s])) + 1)): continue   # in-play value is fixed from the 5th bar on
    c, d5, f = frame(s)
    if f is None: continue
    bk = ((d5.index.as_unit("ns").asi8 - BASE) // MIN // 5).astype(int); M = mins[s]; j = JX[s]; di = np.searchsorted(M, bk * 5 + 4)   # di = index of the deciding bar
    DM = np.where(di < len(M), M[np.minimum(di, len(M) - 1)], 9999); lm = np.where(STALE, -9, LASTM[:, j]); live = [np.flatnonzero(lm == d) for d in DM]
    for st in use:
        try: g = with_ctx(st, f, bk, FULL); h, ch = chain(st, c, d5, g)
        except Exception as e: mask_err[st.name, type(e).__name__] += 1; continue
        em = {}                                                      # bar -> poll that really emitted it
        same = True
        if st.context:
            h2, ch2 = chain(st, c, d5, with_ctx(st, f, bk, SEEN)); same = ch2 == ch and np.array_equal(h, h2)
        def fires(i): return bool(DM[i] + 1 < FLAT and tradable(s, di[i] + 1) and st.eligible(ctx_of(s, di[i] + 1)))
        if same: em = {i: int(live[i][0]) for i in ch if len(live[i]) and fires(i)}
        else:                                                        # market inputs differed at some poll: replay every deciding poll of this name
            diffs += 1; q0 = {st.name}
            for i in range(len(d5)):
                if not len(live[i]) or int(live[i][0]) not in TP: continue
                q = int(live[i][0]); jn = int(np.searchsorted(bk * 5 + 5, DM[i] + 1, side="right"))
                _, cq = chain(st, c, d5.iloc[:jn], with_ctx(st, f.iloc[:jn], bk[:jn], TP[q]))
                if i in cq and fires(i): em[i] = q
        for i in em: REAL.append((st.name, s, hm(bk[i] * 5 + 5), hm(DM[i]), P[em[i]][3], st.side))
        for i in h:
            i = int(i)
            if DM[i] + 1 >= FLAT: continue                           # could only be decided at or after the flatten (or no later bar at all)
            if len(live[i]) and i in em: continue
            d, b4 = int(DM[i]), int(bk[i] * 5 + 4); isc = i in ch; f_ = isc and fires(i)
            if len(live[i]):
                if not f_: continue                                  # decided at a poll; the refire rule or eligible() said no
                cause = "born later"
            elif (STALE & (LASTM[:, j] == d)).any(): cause = "entries off"
            elif d < P[0][1] - 1: cause = "before first poll"
            elif ((PM - 1 == d) & (LASTM[:, j] < d)).any(): cause = "missing/late bar"
            elif d != b4: cause = "thin minute"
            else: cause = "no poll"
            nx = next((p[3] for p in P if p[1] > d), None); r = dict(account=ACC, date=DAY, setup=st.name, kind="lab", symbol=s, side=st.side, bucket_close=hm(b4 + 1), decision_minute=hm(d), cause=cause,
                 poll_on_4th_minute=bool((PM - 1 == b4).any()), next_poll=nx, context=" ".join(st.context), i=i)
            RAW.append(dict(r, emits=bool(f_), why="" if f_ else ("refire rule: silenced by an earlier hit" if not isc else "not eligible at that bar")))
            if f_: ROWS.append(r)
        if rnd.random() < 0.004 and len(d5) > 10:                    # self-check sample (mostly quiet names; hits are checked one by one below)
            i = rnd.randrange(4, len(d5))
            if DM[i] + 1 < FLAT: SAMPLE.append((st, s, i, int(di[i]), bool(i in ch and fires(i))))
        for i in list(h[:1]) + [x for x in h if x not in ch][:1]:
            if rnd.random() < 0.05 and DM[i] + 1 < FLAT: SAMPLE.append((st, s, int(i), int(di[i]), bool(i in ch and fires(int(i)))))
say("lab done: emitted at a poll", len(REAL), "lost", len(ROWS), "raw undecided hits", len(RAW), "names replayed poll by poll", diffs, "mask errors", dict(mask_err))
# short-only setup on a name the broker will not lend: only the first signal of the day gets a row, later ones are silent by rule, not lost
noborrow = lambda s: not all(short_ok.get(s, (False, False))); first_real = {}
for r in sorted(REAL, key=lambda r: r[3]): first_real.setdefault(r[:2], r[3])
drop = [r for r in ROWS if r["side"] == -1 and noborrow(r["symbol"]) and first_real.get((r["setup"], r["symbol"]), "99") < r["decision_minute"]]; ROWS = [r for r in ROWS if r not in drop]
for r in RAW:
    if r["emits"] and any(r["setup"] == x["setup"] and r["symbol"] == x["symbol"] and r["i"] == x["i"] for x in drop): r.update(emits=False, why="not lendable, already written once today")

# every lab row again with the class itself on bars really cut at the deciding minute (name and peers), no cache shared
def direct(st, s, n, m, peers): c = ctx_of(s, n, peers); SS._LAB_FRAMES.clear(); return bool(tradable(s, n) and st.eligible(c) and any(x.entry_type == "market" and x.bar_index == n - 1 for x in st.signals(c)))
byname = {st.name: st for st in lab}; todo = collections.defaultdict(list)
for k, r in enumerate(ROWS): n = int(np.searchsorted(mins[r["symbol"]], int(r["decision_minute"][:2]) * 60 + int(r["decision_minute"][3:]))) + 1; todo[int(mins[r["symbol"]][n - 1])].append((byname[r["setup"]], r["symbol"], n, True, k))
rnd.shuffle(SAMPLE)
for st, s, i, d, exp in SAMPLE[:400]: todo[int(mins[s][d])].append((st, s, d + 1, exp, None))
bad = []; smp = [0, 0]
for m in sorted(todo):
    peers = {x: bars[x].iloc[:q] for x in SY if (q := int(np.searchsorted(mins[x], m + 1)))} if any(z[0].context for z in todo[m]) else None
    for st, s, n, exp, k in todo[m]:
        got = direct(st, s, n, m, peers)
        if k is not None: ROWS[k]["class_call_agrees"] = got
        else: smp[0] += 1; smp[1] += got != exp
        if got != exp: bad.append((st.name, s, hm(m), "expected", exp, "got", got, "row" if k is not None else "sample"))
say("class called on cut bars: rows", len(ROWS), "not confirmed", sum(not r["class_call_agrees"] for r in ROWS), "| sample", smp, bad[:8])

# ---------------------------------------------------------------- coded setups: the class called minute by minute
PEER = {"SPY", *SECTOR_ETFS} | {x for s in coded for x in [*(s.params.get("symbols") or []), *(s.params.get("trade_candidates") or []), s.params.get("signal_symbol")] if x}   # the only peers coded classes read
def state_ctx(last, names=None):
    """Contexts of one look at the market; last = index of each name's newest bar. Ranks as the runner sets them."""
    peers = {s: bars[s].iloc[:last[j] + 1] for s in PEER if s in JX and last[(j := JX[s])] >= 0}; C = []
    for s in (names if names is not None else UOK):
        if s in UOK and last[JX[s]] >= 0: c = ctx_of(s, last[JX[s]] + 1, peers); c._cache["rvol"] = rv(s).iloc[: last[JX[s]] + 1]; C.append(c)
    C, _ = EN.in_play_filter(C, [c.rvol().iloc[min(4, len(c.bars) - 1)] for c in C], cfg)
    if names is None: EN.rank_contexts(C)
    return C
def emits(st, C):
    """The rows the runner would write for this setup at this look: (name, moment, side, how)."""
    out = []
    for c in C:
        if not st.eligible(c): continue
        last = len(c.bars) - 1
        for g in st.signals(c):
            if g.entry_type == "market":
                if g.bar_index != last: continue
                how = "fresh"
            else:
                if g.bar_index >= last or last - g.bar_index > g.entry_valid_bars: continue
                seg = c.bars.iloc[g.bar_index + 1:]; x = (seg["high"] >= g.entry_price) if g.side == 1 else (seg["low"] <= g.entry_price)
                if not x.any(): continue
                how = "fresh" if int(np.argmax(x.to_numpy())) == len(seg) - 1 else "late row (missed: triggered at)"
            out.append((c.symbol, g.meta.get("bar_time") or f"{c.bars.index[g.bar_index]:%H%M}", g.side, how))
    return out
def looks(st):
    """Minutes worth looking at (cut minute): the class cannot write a row outside them."""
    if isinstance(st, _SRBase): return sorted({570 + g + k for g in st.decisions() for k in range(0, 13)})
    if isinstance(st, IndexDipBounce): return list(range(575, 720))
    return list(range(590, 692 if not isinstance(st, BegGapAndGo) else 664))
def names_for(st):
    if isinstance(st, IndexDipBounce): return [s for s in st.tradeable() if s in bars]
    if isinstance(st, BegGapAndGo): return [s for s in UOK if priors[s].prev_close and (float(bars[s]["open"].iloc[0]) / priors[s].prev_close - 1) * 100 >= st._pp()["gap_min"] - 1e-6]
    return None
for st in coded:
    L = [m for m in looks(st) if m < FLAT]; nm = names_for(st); ideal, real = {}, {}
    for m in L:
        for s, mo, sd, how in emits(st, state_ctx([int(np.searchsorted(mins[x], m)) - 1 for x in SY], nm)): ideal.setdefault((s, mo), (m, sd, how))
    for i, p in enumerate(P):
        if STALE[i] or not L[0] <= p[1] <= L[-1] + 15: continue
        for s, mo, sd, how in emits(st, state_ctx(LASTI[i], nm)): real.setdefault((s, mo), (i, sd, how))
    for (s, mo), (i, sd, how) in real.items(): REAL.append((st.name, s, "", f"{mo[:2]}:{mo[2:]}", P[i][3], sd))
    for (s, mo), (m, sd, how) in ideal.items():
        if m >= FLAT: continue
        d = int(mins[s][np.searchsorted(mins[s], m) - 1]); got = real.get((s, mo)); r = dict(account=ACC, date=DAY, setup=st.name, kind="coded", symbol=s, side=sd, bucket_close=hm(d + 1), decision_minute=hm(d), moment=mo, context="")
        if got and not (how == "fresh" and got[2] != "fresh"): continue
        late = ((PM - 1 == d) & (LASTM[:, JX[s]] < d)).any(); stale = (STALE & (LASTM[:, JX[s]] == d)).any()
        r["cause"] = "entries off" if stale else "before first poll" if d < P[0][1] - 1 else "missing/late bar" if late else "no poll"
        r["next_poll"] = next((p[3] for p in P if p[1] > d), None); r["poll_on_4th_minute"] = None
        if got: RAW.append(dict(r, emits=False, why="coded: trigger not acted on, but a later poll wrote a 'missed: triggered at' row"))
        elif (LASTM[~STALE, JX[s]] == d).any(): ROWS.append(dict(r, cause="born later", class_call_agrees=True))
        else: ROWS.append(dict(r, class_call_agrees=True)); RAW.append(dict(r, emits=True, why=""))
    say("coded", st.name, type(st).__name__, "one-minute looks", len(L), "ideal rows", len(ideal), "real", len(real))

# ---------------------------------------------------------------- write
emitted = {r[0] for r in REAL}; cols = ["account", "date", "setup", "kind", "symbol", "side", "bucket_close", "decision_minute", "cause", "silent_seat", "poll_on_4th_minute", "next_poll", "context", "class_call_agrees"]
T = pd.DataFrame(ROWS, columns=[c for c in cols if c != "silent_seat"]); T["silent_seat"] = np.where(T.setup.isin(emitted), "no", "yes")
T[cols].sort_values(["setup", "symbol", "decision_minute"]).to_csv(f"{OUT}/truth_{ACC}_{DAY}.csv", index=False)
X = pd.DataFrame(RAW, columns=["account", "date", "setup", "kind", "symbol", "bucket_close", "decision_minute", "cause", "emits", "why"]); X.to_csv(f"{OUT}/raw_{ACC}_{DAY}.csv", index=False)
pd.DataFrame(REAL, columns=["setup", "symbol", "bucket_close", "decision_minute", "poll", "side"]).to_csv(f"{OUT}/emitted_{ACC}_{DAY}.csv", index=False)
json.dump(dict(account=ACC, date=DAY, seats=[s.name for s in strats], coded=[s.name for s in coded], silent=[s.name for s in strats if s.name not in emitted], names=len(SY), polls=len(P), stale_polls=int(STALE.sum()),
     hidden_bars=int(HID.sum()), first_poll=P[0][3], breadth_max_diff=chk_b, mask_errors={str(k): v for k, v in mask_err.items()}, rows_unconfirmed=int((T.class_call_agrees != True).sum()), sample=smp, bad=bad[:20], no_borrow_dropped=len(drop),
     by_cause=T.cause.value_counts().to_dict(), seconds=round(time.time() - t0)), open(f"{OUT}/meta_{ACC}_{DAY}.json", "w"), indent=0)
say("WROTE", len(T), T.cause.value_counts().to_dict(), "silent-seat rows", int((T.silent_seat == "yes").sum()))
