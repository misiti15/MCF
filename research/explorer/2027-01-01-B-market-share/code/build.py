"""Educational only — not financial advice
B26 build: Live lots + what SPY (and the average liquid stock) did in each lot's OWN entry-to-exit window. Adapted from
B15 (research/explorer/2026-12-26-B-long-loss/code/build.py); no new simulator (ENG1-A): bookkeeping on real fills and
1-minute bars. Source: Live journals (run kind paper), Testing A-H + Setup Generator, no Graveyard. R = LR8 on every row.

Split per lot, exact, in R:   net (r) = market + rest ;  market = w x beta x SPY return in the window,
w = side x entry / stop distance, beta = slope of the stock's daily returns on SPY's over up to 40 prior sessions.
B15's finer split is kept too:  net = market + group + pick + fill - cost.

Env: B26 = scratch folder with j/<branch>.db, bars/1min-*.parquet, bars/1day-*.parquet (release packs bars-2026-10/11/12);
MCF_ROOT = untracked export of the code branch (mcf/, config/); MCF_ROOT_EOW (optional) = export of the code branch as it
stood for the last session of the window (arena_now.csv). Writes B26/lots.pkl, B26/setup_days.pkl, B26/arena_now.csv and
results/build_counts.md. PRINTS AND SAVES COUNTS ONLY: no average of R, no per-setup R.

    B26=<scratch>/b26 MCF_ROOT=<scratch>/b26/trunk MCF_ROOT_EOW=<scratch>/b26/trunk_1231 python build.py
"""
import glob, json, os, sqlite3, subprocess, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
S = Path(os.environ["B26"]); sys.path.insert(0, os.environ["MCF_ROOT"])
from mcf.config import load_config
from mcf.costs import cost_r_lr8
A, Z = "2026-10-06", "2026-12-31"; K = 20; ARENA = "2026-12-02"; B15_Z = "2026-12-24"
FAULT = ["2026-12-02", "2026-12-03", "2026-12-15", "2026-12-16"]; HALF = ["2026-11-27", "2026-12-24"]
OUT = Path(__file__).resolve().parents[1] / "results" / "build_counts.md"
ACCTS = {"mcf-data": "primary", "testing": "testing", "testing2": "testing2", "explore1": "explore1", "livelab": "livelab", "testingd": "testingd", "testinge": "testinge", "testingf": "testingf", "gen": "gen"}
def lots():
    P = []; cfg = load_config(); fs = sorted(glob.glob(str(S / "j/*.db"))); assert len(fs) == 9 and not any("graveyard" in f for f in fs), fs
    for f in fs:
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True); q = pd.read_sql("select t.* from trades t join runs r on r.id=t.run_id where r.kind='paper' and exit_time is not null", c); c.close()
        q["date"] = q.date.str[:10]; q = q[q.date.between(A, Z)].reset_index(drop=True); q["r"] = cost_r_lr8(q, cfg).astype(float); q["account"] = Path(f).stem.replace("mcf-data-", ""); P.append(q)
    t = pd.concat(P, ignore_index=True).rename(columns={"strategy": "setup"}); D = (t.entry - t.stop).abs(); t["D"] = D; t["gross"] = pd.to_numeric(t.pnl) / (D * t.shares.abs())
    for k in ("entry", "exit"):
        e = pd.to_datetime(t[k + "_time"], utc=True, format="mixed").dt.tz_convert("America/New_York"); t[k + "_d"] = e.dt.strftime("%Y-%m-%d"); t[{"entry": "es", "exit": "xs"}[k]] = (e.dt.hour * 3600 + e.dt.minute * 60 + e.dt.second - 34200).astype(float)
    bad = t.r.isna() | ~np.isfinite(t.gross) | (t.entry_d != t.date) | (t.exit_d != t.date); n0 = (len(t), int(bad.sum())); print("rows", n0[0], "dropped (no R / risk / not same day)", n0[1]); t = t[~bad]
    # one signal copied in DIFFERENT accounts within 5 minutes = one lot (B14/B15 rule), R averaged, first row's fill times kept
    t = t.sort_values(["setup", "side", "date", "symbol", "es"]).reset_index(drop=True); g = np.zeros(len(t), int); n = -1; prev = None; acc = set(); t0 = 0
    for i, (k, s, a) in enumerate(zip(zip(t.setup, t.side, t.date, t.symbol), t.es, t.account)):
        if k != prev or s - t0 > 300 or a in acc: n += 1; prev, t0, acc = k, s, set()
        acc.add(a); g[i] = n
    t["lot"] = g; t["copies"] = t.groupby("lot").id.transform("size"); return t, n0
def px(M, sec, j):
    """last completed 1-minute close at each time (bars that ended by then); before the first bar -> that bar's open (row 0)"""
    m = np.clip((sec // 60).astype(int), 0, M.shape[0] - 1); return M[m, j]
def one(a):
    d, x = a; h = pd.read_parquet(S / f"bars/1day-{d}.parquet"); h["d"] = h.ts.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d"); h = h[h.d < d].sort_values(["symbol", "ts"]); h = h[h.d >= sorted(h.d.unique())[-40:][0]]
    h["pc"] = h.groupby("symbol").close.shift(); h["tr"] = np.maximum(h.high, h.pc) - np.minimum(h.low, h.pc); h["ret"] = h.close / h.pc - 1; h["dv"] = h.close * h.volume
    spy = h[h.symbol == "SPY"].set_index("d").ret; h["m"] = h.d.map(spy); g = h.groupby("symbol"); l20 = h[g.cumcount(ascending=False) < 20].groupby("symbol"); u = pd.DataFrame(dict(n=g.size(), close=g.close.last(), last=g.d.last(), atr=l20.tr.mean(), adv=l20.dv.mean()))   # last 20 sessions before today
    q = h.dropna(subset=["ret", "m"]); q = q.assign(rm=q.ret * q.m, mm=q.m ** 2); s = q.groupby("symbol")[["ret", "m", "rm", "mm"]].mean(); u["beta"] = (s.rm - s.ret * s.m) / (s.mm - s.m ** 2); u["atrp"] = u.atr / u.close; u["nret"] = q.groupby("symbol").size().reindex(u.index).fillna(0)
    b = pd.read_parquet(S / f"bars/1min-{d}.parquet", columns=["symbol", "ts", "open", "close"]); ts = b.ts.dt.tz_convert("America/New_York"); b["m"] = ts.dt.hour * 60 + ts.dt.minute - 570; b = b[(b.m >= 0) & (b.m < 390)]
    pack = dict(date=d, spy_bars=int((b.symbol == "SPY").sum()), spy_last=int(b.m[b.symbol == "SPY"].max()), pack_last=int(b.m.max()), symbols=int(b.symbol.nunique()), daily_sessions=int(h.d.nunique()), daily_last=h.d.max())
    u = u[(u.n >= 30) & np.isfinite(u.beta) & (u.atrp > 0)]; pool = u[(u.adv >= 20e6) & (u.close >= 5)].index; keep = pool.union(x.symbol.unique()).union(["SPY"]); b = b[b.symbol.isin(keep)]
    C = b.pivot(index="m", columns="symbol", values="close").reindex(range(390)); O = b.sort_values("m").groupby("symbol").open.first(); cnt = C.notna().sum(); last = b.groupby("symbol").m.max()
    M = np.vstack([O.reindex(C.columns).to_numpy()[None], C.ffill().to_numpy()]); sy = {s: i for i, s in enumerate(C.columns)}                 # row m = price known m minutes after 9:30
    M = np.where(np.isnan(M), np.nan, M); pool = [s for s in pool if s in sy and cnt[s] >= 60 and s != "SPY"]; pj = np.array([sy[s] for s in pool]); U = u.loc[pool]
    x = x.copy(); x["has_1min"] = x.symbol.isin(sy); x["has_bars"] = x.has_1min & x.symbol.isin(u.index); y = x[x.has_bars]; j = y.symbol.map(sy).to_numpy(); es, xs = y.es.to_numpy(), y['xs'].to_numpy()
    own0, own1 = px(M, es, j), px(M, xs, j); R = own1 / own0 - 1; w = (y.entry / y.D).to_numpy() * y.side.to_numpy(); me = np.clip((es // 60).astype(int), 0, 390); mx = np.clip((xs // 60).astype(int), 0, 390)
    P0 = M[:, pj]; ret = P0[mx] / P0[me] - 1; spyr = M[mx, sy["SPY"]] / M[me, sy["SPY"]] - 1
    V = u.loc[y.symbol]; z = lambda f, v: (f(v) - f(U).mean()) / f(U).std(); F = [lambda q: np.log(q.atrp), lambda q: np.log(q.adv), lambda q: q.beta.clip(-4, 6)]
    dist = sum((z(f, V).to_numpy()[:, None] - z(f, U).to_numpy()[None]) ** 2 for f in F); own = j[:, None] == pj[None]; dist[own] = np.inf; bad = ~np.isfinite(ret); dist[bad] = np.inf
    sim = np.take_along_axis(ret, np.argpartition(dist, K, 1)[:, :K], 1).mean(1)                    # B15's 20 most similar stocks (volatility, dollar volume, beta)
    r_all = np.where(own | bad, np.nan, ret); y = y.assign(adv=V.adv.to_numpy(), atrp=V.atrp.to_numpy(), beta=V.beta.to_numpy(), nret=V.nret.to_numpy(), w=w, ret_own=R, ret_spy=spyr, ret_avg=np.nanmean(r_all, 1), ret_sim=sim,
                                                       me=me, mx=mx, spy_last=pack["spy_last"], own_last=y.symbol.map(last).to_numpy(), own_bars=y.symbol.map(cnt).to_numpy())
    y["pool"] = len(pool); return pd.concat([y, x[~x.has_bars]]), pack
def counts(u, packs, n0, rows):
    """counts only, never an average of R"""
    L = ["Educational only — not financial advice", "", "# B26 build counts (Live journals, 2026-10-06 .. 2026-12-31) — counts only, no averages",
         "", "Source: **Live** (run kind paper), Testing A–H + Setup Generator, Graveyard left out. R after LR8 on every row. One signal copied across accounts within 5 minutes = one lot.",
         "Rule changes inside the window: LR8 booking 11-12 (applied to all rows), burst brake 11-23, ARENA rulebook 12-02, HALT-SCALE 12-03, lineup changes (research/ledger.jsonl).",
         "Nothing below is a result: no R average, no per-setup R was printed or saved here.", ""]
    def T(df):
        d = df.reset_index(); L.extend(["", "| " + " | ".join(map(str, d.columns)) + " |", "|" + "---|" * d.shape[1]] + ["| " + " | ".join(map(str, r)) + " |" for r in d.itertuples(index=False)] + [""])
    f = u[u.full_split]; days = sorted(u.date.unique()); N = len(days); cut = days[N // 2]; L.append("## Journals"); L.append("")
    L.append(f"- Journal snapshots (branch, commit): " + "; ".join(x.split()[0] + " @ " + x.split()[1][:10] for x in open(S / "j/SHAS.txt") if x.strip()))
    L.append(f"- Account rows read (closed, paper, in window): {n0[0]:,}; dropped (no R / no risk / entry or exit not on the trade day): {n0[1]:,}; kept {rows:,}")
    L.append(f"- Sessions: **{N}** ({days[0]} .. {days[-1]}); sessions by account: " + ", ".join(f"{a} {n}" for a, n in sorted(u.assign(a=u.accounts.str.split(",")).explode("a").groupby("a").date.nunique().items())))
    L.append(f"- Lots: **{len(u):,}**; with full split: **{len(f):,}** ({len(u) - len(f):,} without); lots with more than one account copy: {int((u.copies > 1).sum()):,}")
    L.append("- By side (lots / full split): " + "; ".join(f"{'long' if s == 1 else 'short'} {len(g):,} / {int(g.full_split.sum()):,}" for s, g in u.groupby("side")))
    m = u[~u.full_split]; L.append(f"- Lots without a full split, by reason: no 1-minute bars for the stock that day {int((~m.has_1min).sum())}; bars but no beta (< 30 daily returns in the 40 prior sessions, or no daily history) {int(m.has_1min.sum())}. Counted, never filled in.")
    L.append(f"- Of the full-split lots, {int(f.cut.sum()):,} end after the last SPY 1-minute bar of a truncated pack (flag `cut`: their market part stops at the last bar; kept in, flagged)")
    L.append(f"- Beta of full-split lots (not R): quartiles {', '.join(f'{v:.2f}' for v in f.beta.quantile([.25, .5, .75]))}; below 0: {int((f.beta < 0).sum()):,}; above 3: {int((f.beta > 3).sum()):,}; leveraged / inverse ETFs are not singled out, they get their beta the same way")
    L.append(f"- Pool behind 'average liquid stock' (price ≥ $5, ≥ $20M a day, ≥ 60 bars): min {int(u.pool.min())}, median {int(u.pool.median())} stocks a session")
    L += ["", "## Identity checks", ""]
    e1 = (f.market + f.rest - f.r).abs().max(); e2 = (f.market + f.group + f.pick + f["fill"] - f.cost - f.r).abs().max(); e3 = (f.rest_gross - f.rest - f.cost).abs().max(); b = f[f.b15_ok]
    L.append(f"- net = market + rest: max abs error {e1:.2e} R over {len(f):,} full-split lots (by construction)")
    L.append(f"- rest_gross = rest + cost: max abs error {e3:.2e} R")
    L.append(f"- B15's full identity net = market + group + pick + fill − cost: max abs error {(b.market + b.group + b.pick + b['fill'] - b.cost - b.r).abs().max():.2e} R over the {len(b):,} lots that also have B15's similar-stock parts ({len(f) - len(b)} full-split lots lack them)")
    L += ["", "## Setups", ""]; sd = f.groupby("setup").agg(days=("date", "nunique"), lots=("lot", "size")); q = sd[sd.days >= 15]; q30 = q[q.lots >= 30]
    L.append(f"- Setups with at least one lot: {u.setup.nunique()}; with at least one full-split lot: {len(sd)}")
    L.append(f"- **Qualifying (≥ 15 active days): {len(q)}**; of those with ≥ 30 lots: **{len(q30)}**. Full-split lots of qualifying setups (the P1 / P2 pool): **{int(q.lots.sum()):,}** on {f[f.setup.isin(q.index)].date.nunique()} sessions")
    L.append(f"- Qualifying by side: " + ", ".join(f"{'long' if s == 1 else 'short'} {n}" for s, n in f[f.setup.isin(q.index)].groupby("setup").side.first().value_counts().sort_index(ascending=False).items()) + f"; setups with lots on both sides: {int((f.groupby('setup').side.nunique() > 1).sum())} (of them qualifying: {int((f[f.setup.isin(q.index)].groupby('setup').side.nunique() > 1).sum())}; side above = the setup's first lot)")
    ar = pd.read_csv(S / "arena_now.csv"); now = set(ar[ar.in_arena_1231 == 1].setup); top = set(ar[ar.top30_rank.notna()].setup)
    L.append(f"- Qualifying setups still in the arena on the last session ({days[-1]}; enabled or benched-for-the-day in an arena account's config): {len(set(q.index) & now)}; removed: {len(set(q.index) - now)} (both groups kept)")
    L.append(f"- Top-30 list (`arena_priority`): {len(top)} names; qualifying {len(top & set(q.index))}, traded but not qualifying {len((top & set(sd.index)) - set(q.index))}, no lot in the window {len(top - set(sd.index))}")
    L.append(f"- Active days per qualifying setup: min {q.days.min()}, quartiles {', '.join(str(int(v)) for v in q.days.quantile([.25, .5, .75]))}, max {q.days.max()}"); T(pd.cut(q.days, [14, 19, 24, 29, 39, 49, 61], labels=["15-19", "20-24", "25-29", "30-39", "40-49", "50-61"]).value_counts().sort_index().rename("setups").to_frame().T)
    L.append(f"- Lots per qualifying setup: min {q.lots.min()}, quartiles {', '.join(str(int(v)) for v in q.lots.quantile([.25, .5, .75]))}, max {q.lots.max()}"); T(pd.cut(q.lots, [0, 29, 49, 99, 199, 499, 999, 10 ** 6], labels=["<30", "30-49", "50-99", "100-199", "200-499", "500-999", "1000+"]).value_counts().sort_index().rename("setups").to_frame().T)
    L += ["## Halves (P4 / P5 floors)", ""]
    def half(c, lab):
        e = f[f.date < c].groupby("setup").date.nunique(); l = f[f.date >= c].groupby("setup").date.nunique(); k = pd.DataFrame(dict(e=e, l=l)).fillna(0); ne, nl = sum(d < c for d in days), sum(d >= c for d in days)
        both = k[(k.e >= 8) & (k.l >= 8)].index; L.append(f"- {lab}: early = {ne} sessions before {c}, late = {nl} sessions from {c}. Setups with ≥ 8 active days early: {int((k.e >= 8).sum())}; late: {int((k.l >= 8).sum())}; **in both: {len(both)}** (of them qualifying: {len(set(both) & set(q.index))}, qualifying with ≥ 30 lots: {len(set(both) & set(q30.index))})")
    half(cut, f"Median session (early = first floor({N}/2) = {N // 2} sessions)"); half(ARENA, "ARENA rulebook date (described only)")
    L += ["", "## Sessions", "", f"Fault days {', '.join(FAULT)}; half days {', '.join(HALF)}. Lots on the 4 fault days: {int(u.date.isin(FAULT).sum()):,}; on the 2 half days: {int(u.date.isin(HALF).sum()):,}; qualifying setups that keep ≥ 15 active days without those 6 sessions: {int((f[~f.date.isin(FAULT + HALF)].groupby('setup').date.nunique() >= 15).sum())}", ""]
    pk = pd.DataFrame(packs).set_index("date"); full = 390; tr = pk[(pk.spy_last < 389) & ~pk.index.isin(HALF)]; hf = pk[pk.index.isin(HALF)]
    L.append(f"- 1-minute packs: {len(pk)} sessions, all present. **Truncated packs (SPY's last bar before 15:59, not a half day): {len(tr)}** — " + ("; ".join(f"{d} (last SPY bar {570 + r.spy_last:.0f} min = {int((570 + r.spy_last) // 60):02d}:{int((570 + r.spy_last) % 60):02d}, {r.spy_bars} SPY bars, {r.symbols} symbols)" for d, r in tr.iterrows()) or "none"))
    L.append("- Half days: " + "; ".join(f"{d} (last SPY bar {int((570 + r.spy_last) // 60):02d}:{int((570 + r.spy_last) % 60):02d}, {r.spy_bars} SPY bars)" for d, r in hf.iterrows()))
    L.append(f"- SPY bars per full session: min {int(pk.drop(index=list(tr.index) + HALF).spy_bars.min())} of {full}; symbols per pack: min {int(pk.symbols.min())}, median {int(pk.symbols.median())}")
    L.append(f"- Daily packs: every session has ≥ {int(pk.daily_sessions.min())} prior sessions of daily bars; days where the daily history does not end on the prior session: {int(sum(pk.daily_last.to_numpy()[1:] != np.array(days[:-1])))}")
    L += ["", "Lots per session (all lots / full split / cut / long / short / setups trading):"]
    g = u.groupby("date"); T(pd.DataFrame(dict(lots=g.size(), full=g.full_split.sum(), cut=g.cut.sum(), long=g.side.apply(lambda s: int((s == 1).sum())), short=g.side.apply(lambda s: int((s == -1).sum())), setups=g.setup.nunique(), qual_setups=f[f.setup.isin(q.index)].groupby("date").setup.nunique())).fillna(0).astype(int))
    L += ["## Overlap with B15 (2026-10-06 .. 2026-12-24)", ""]; o = u[u.date <= B15_Z]
    L.append(f"- B15 reported 31,764 lots, 31,696 with its full split. This build, same window: **{len(o):,} lots**, {int(o.b15_ok.sum()):,} with B15's split definition (all of market, group, pick, fill, cost present), {int(o.full_split.sum()):,} with B26's full split (market + rest only).")
    L.append(f"- Difference in lots: {len(o) - 31764:+,}; in B15-definition full splits: {int(o.b15_ok.sum()) - 31696:+,}. The journals are later snapshots of the same branches (B15 used them as of 12-26); the code path for rows, lots, prices and beta is B15's, unchanged.")
    L += ["", "## Files (scratch, not in git)", "", "- `lots.pkl` one row per lot; `setup_days.pkl` per setup × day sums; `arena_now.csv` names only; `README.txt` columns. Rebuild: `code/build.py` (docstring).", ""]
    OUT.parent.mkdir(exist_ok=True); OUT.write_text("\n".join(L)); print("\n".join(L))
def arena_now(last):
    """names only: setups enabled (or benched for the day) in an arena account for the last session, and the top-30 list"""
    root = os.environ.get("MCF_ROOT_EOW", os.environ["MCF_ROOT"]); code = ("import json,os,sys; sys.path.insert(0, sys.argv[1]); from mcf.config import load_config; o = {}\n"
        "for a in sys.argv[3:]:\n    os.environ['MCF_ACCOUNT'] = a; c = load_config(asof=sys.argv[2]); r = c.get('rotation') or {}\n"
        "    o[a] = dict(on=[k for k, v in c['strategies'].items() if isinstance(v, dict) and v.get('enabled')], benched=list(r.get('benched') or []) + list((r.get('away') or {})), top=list((c.get('arena_priority') or {}).get('setups') or []))\nprint(json.dumps(o))")
    o = json.loads(subprocess.run([sys.executable, "-c", code, root, last] + list(ACCTS.values()), capture_output=True, text=True, check=True).stdout); R = {}
    for a, v in o.items():
        for k in v["on"]: R.setdefault(k, dict(playing=[], benched=[]))["playing"].append(a)
        for k in v["benched"]: R.setdefault(k, dict(playing=[], benched=[]))["benched"].append(a)
    top = o["primary"]["top"]; top = [x if isinstance(x, str) else (x.get("id") or x.get("setup") or list(x)[0]) for x in top]
    for k in top: R.setdefault(k, dict(playing=[], benched=[]))
    d = pd.DataFrame([dict(setup=k, in_arena_1231=int(bool(v["playing"] or v["benched"])), playing_accounts=",".join(v["playing"]), benched_accounts=",".join(v["benched"]), top30_rank=top.index(k) + 1 if k in top else None) for k, v in sorted(R.items())])
    d["top30_rank"] = d.top30_rank.astype("Int64"); d.to_csv(S / "arena_now.csv", index=False); return d
if __name__ == "__main__":
    t, n0 = lots(); days = sorted(t.date.unique()); print("account rows", len(t), "lots", t.lot.nunique(), "sessions", len(days))
    with Pool(4) as p: res = p.map(one, [(d, t[t.date == d]) for d in days], chunksize=1)
    x = pd.concat([r[0] for r in res], ignore_index=True); packs = [r[1] for r in res]
    # exact splits of each row's R:  net = market + rest   and (B15)  net = market + group + pick + fill - cost
    x["market"] = x.w * x.beta * x.ret_spy; x["rest"] = x.r - x.market; x["cost"] = x.gross - x.r; x["rest_gross"] = x.gross - x.market; x["market_b1"] = x.w * x.ret_spy; x["market_half"] = x.w * (0.5 + 0.5 * x.beta) * x.ret_spy; x["avg_stock"] = x.w * x.ret_avg
    x["group"] = x.w * x.ret_sim - x.market; x["pick"] = x.w * (x.ret_own - x.ret_sim); x["fill"] = x.gross - x.w * x.ret_own; x["own_move"] = x.w * x.ret_own
    core = ["r", "gross", "cost", "market", "rest", "rest_gross", "market_b1", "market_half"]; num = core + ["avg_stock", "own_move", "group", "pick", "fill"]
    allrows = lambda ok: x.groupby("lot")["lot"].transform("size") == ok.groupby(x.lot).transform("sum")
    ok = x[core].notna().all(axis=1) & (x.nret >= 30); x["full_split"] = ok & allrows(ok); ok2 = x[num].notna().all(axis=1); x["b15_ok"] = ok2 & allrows(ok2)
    x["cut"] = x.full_split & (x.mx > x.spy_last + 1)                                # exit after the last SPY bar of the pack (truncated packs)
    m = x.groupby("lot")[num + ["w", "beta", "ret_spy", "ret_own", "ret_avg"]].mean(); u = x.sort_values(["lot", "es"]).groupby("lot").first(); u[m.columns] = m; u["accounts"] = x.groupby("lot").account.agg(lambda v: ",".join(sorted(v))); u["xs_last"] = x.groupby("lot").xs.max()
    u = u.reset_index().drop(columns=["broker_order_id", "account", "run_id", "id"]); u["arena"] = u.date >= ARENA; u["fault_day"] = u.date.isin(FAULT); u["half_day"] = u.date.isin(HALF); u["late_half"] = u.date >= days[len(days) // 2]
    u.to_pickle(S / "lots.pkl"); f = u[u.full_split]; cols = ["r", "market", "rest", "rest_gross", "cost", "market_b1", "market_half", "avg_stock", "gross"]
    sd = f.groupby(["setup", "date"]).agg(side=("side", "first"), lots=("lot", "size"), long_lots=("side", lambda v: int((v == 1).sum())), cut_lots=("cut", "sum"), **{c: (c, "sum") for c in cols}).reset_index(); sd = sd.merge(u.groupby(["setup", "date"]).size().rename("lots_all").reset_index(), how="left")
    sd["arena"] = sd.date >= ARENA; sd["late_half"] = sd.date >= days[len(days) // 2]; sd["fault_day"] = sd.date.isin(FAULT); sd["half_day"] = sd.date.isin(HALF); sd.to_pickle(S / "setup_days.pkl")
    arena_now(days[-1]); counts(u, packs, n0, len(t))
