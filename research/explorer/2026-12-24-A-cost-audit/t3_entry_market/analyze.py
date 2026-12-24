"""A5 t3: entries and market exits, TAPE vs paper vs LR8; displayed size; fee arithmetic. Educational only - not financial advice.
Usage: python3 analyze.py <table.parquet> <outdir> <chart.png>.  Live (paper) vs SIP tape."""
import json, sys
import numpy as np, pandas as pd
from math import lgamma, exp, pi, sqrt
T, OUT, PNG = sys.argv[1:4]
B = 2000; rng = np.random.default_rng(20261224)
d = pd.read_parquet(T); GY = d[d.usable & ~d.testing]; d = d[d.usable & d.testing].copy()
days = np.sort(d.date.unique()); code = pd.Series(np.arange(len(days)), index=days)
W = rng.multinomial(len(days), np.full(len(days), 1 / len(days)), size=B)   # one joint draw of sessions for every cell

def tsf(t, v):
    """upper tail of Student t by numerical integration (no scipy here)"""
    if not np.isfinite(t): return np.nan
    u = np.linspace(0, abs(t), 20001); y = exp(lgamma((v + 1) / 2) - lgamma(v / 2)) / sqrt(v * pi) * (1 + u * u / v) ** (-(v + 1) / 2)
    a = max(0.0, .5 - float(((y[1:] + y[:-1]) / 2 * np.diff(u)).sum())); return a if t > 0 else 1 - a

def st(x, date, w=None):
    """mean, session-clustered 90% two-sided range (= one-sided 95% each side), clustered t."""
    x = pd.Series(np.asarray(x, float)); w = pd.Series(np.ones(len(x)) if w is None else np.asarray(w, float))
    k = code.reindex(np.asarray(date)).to_numpy(); ok = x.notna() & np.isfinite(x) & ~np.isnan(k)
    x, w, k = x[ok].to_numpy(), w[ok].to_numpy(), k[ok].astype(int)
    if not len(x): return dict(n=0)
    s = np.bincount(k, x * w, len(days)); c = np.bincount(k, w, len(days)); m = s.sum() / c.sum()
    with np.errstate(all="ignore"): bs = (W @ s) / (W @ c)
    bs = bs[np.isfinite(bs)]; G = int((c > 0).sum()); e = s - m * c
    se = np.sqrt((e ** 2).sum() * G / max(G - 1, 1)) / c.sum(); t = m / se if se > 0 else np.nan
    p = max(float((bs <= 0).mean()), tsf(t, G - 1)) if G > 1 else np.nan
    return dict(n=len(x), sessions=G, mean=m, lo=np.quantile(bs, .05), hi=np.quantile(bs, .95), t=t, p_le0=p)

def leg(g, kind, tape="l025"):
    """one leg: paper flattery (TAPE add-on), LR8 charge and margin, in cents / bp / R"""
    if kind == "entry": ps, tr, lp, lr, px = g[f"tape_entry_ps_{tape}"], g[f"tape_entry_r_{tape}"], g.lr8_entry_ps, g.lr8_entry_r, g.entry
    else: ps, tr, lp, lr, px = g[f"tape_exit_ps_{tape}"], g[f"tape_exit_r_{tape}"], g.lr8_market_ps, g.lr8_market_r, g.exit
    D = g.date; sh = g.shares
    return dict(tape_cents=st(ps * 100, D), tape_bps=st(ps / px * 1e4, D), lr8_bps=st(lp / px * 1e4, D), tape_R=st(tr, D), lr8_R=st(lr, D),
                margin_cents=st((lp - ps) * 100, D), margin_bps=st((lp - ps) / px * 1e4, D), margin_R=st(lr - tr, D), margin_R_dollar_weighted=st(lr - tr, D, g.risk_usd),
                median_margin_R=float((lr - tr).median()), median_tape_cents=float(ps.median() * 100),
                share_lots_undercharged=float((lp < ps - 1e-9).mean()), notional_weighted_tape_bps=float((ps * sh).sum() / (px * sh).sum() * 1e4),
                p95_tape_bps=float((ps / px * 1e4).quantile(.95)))

R = {"note": "Live (paper) vs SIP tape. Ranges: session bootstrap, 5th-95th percentile. Positive tape = paper flattered; positive margin = LR8 charged enough. 9 testing accounts.", "sessions": len(days)}
mk = d[d.exit_kind.isin(["flatten", "timestop", "spy_exit"])].copy()
R["entry"] = leg(d, "entry"); R["entry_latency"] = {l: leg(d, "entry", l) for l in ("l0", "l1", "l2")}
R["market"] = leg(mk, "exit"); R["market_latency"] = {l: leg(mk, "exit", l) for l in ("l1", "l2")}
R["market_by_kind"] = {k: leg(g, "exit") for k, g in mk.groupby("exit_kind")}
def cells(g, by, kind): return {str(k): leg(x, kind) for k, x in g.groupby(by, observed=True)}
d["entry_min"] = d.signal_time.dt.hour * 60 + d.signal_time.dt.minute
d["entry_clock"] = pd.cut(d.entry_min, [0, 600, 630, 720, 840, 960], right=False, labels=["before 10:00", "10:00-10:30", "10:30-12:00", "12:00-14:00", "after 14:00"])
d["spread_cell"] = pd.cut(d.spread_bps, [-1, 5, 10, 20, 1e9], labels=["0-5bp", "5-10bp", "10-20bp", "20bp+"]); d["sd"] = np.where(d.side > 0, "long", "short")
mk = mk.join(d[["entry_clock", "spread_cell", "sd"]])
for nm, by in dict(account="account", size="size_cell", price="price_cell", side="sd", period="period", spread="spread_cell", clock="entry_clock").items(): R[f"entry_by_{nm}"] = cells(d, by, "entry")
for nm, by in dict(account="account", size="size_cell", price="price_cell", side="sd", period="period", time="time_cell", spread="spread_cell").items(): R[f"market_by_{nm}"] = cells(mk, by, "exit")

# closing flatten: normal sessions minute by minute; half-day (12:55) and late / next-day apart
fl = mk[mk.exit_kind == "flatten"].copy(); half = fl.date.astype(str).str[:10] == "2026-11-27"; m = fl.exit_min.astype(int)
fl["bucket"] = np.select([fl.next_day_exit.astype(bool), fl.after_close.astype(bool), half, m < 955, m == 955, m == 956, m == 957, m >= 958],
                         ["next morning", "after close", "half-day 12:55", "before 15:55", "15:55", "15:56", "15:57", "15:58-15:59"], "?")
R["flatten_by_minute"] = cells(fl, "bucket", "exit"); R["flatten_side"] = cells(fl, "sd", "exit")
nw = fl[~fl.wide_stale]; R["flatten_no_wide_stale"] = leg(nw, "exit"); R["entry_no_wide_stale"] = leg(d[~d.wide_stale], "entry")

# where inside the quote did paper fill? 0 = near (bad) side for us .. exact / better / worse shares
def pos(diff): return {"paper_better_than_quote": float((diff > 1e-6).mean()), "at_quote": float((diff.abs() <= 1e-6).mean()), "paper_worse": float((diff < -1e-6).mean())}
R["fill_vs_quote"] = {"entry_l0": pos(d.tape_entry_ps_l0), "entry_l025": pos(d.tape_entry_ps_l025), "market_exit": pos(mk.tape_exit_ps_l025)}
lag = (d.entry_time - d.signal_time).dt.total_seconds(); R["entry_paper_lag_s"] = {q: float(lag.quantile(v)) for q, v in dict(p10=.1, median=.5, p90=.9, p99=.99).items()}

# concentration
def conc(g, x):
    s = x.groupby(g.date).agg(["sum", "count"]); b = s["sum"].idxmax(); w = s["sum"].idxmin(); f = lambda q: float(q["sum"].sum() / q["count"].sum())
    return dict(best=str(b)[:10], worst=str(w)[:10], mean_wo_best=f(s.drop(b)), mean_wo_worst=f(s.drop(w)), sessions_negative=int((s["sum"] < 0).sum()), sessions=len(s))
R["entry_concentration"] = conc(d, d.M_entry); R["market_concentration"] = conc(mk, mk.M_exit)
R["equal_account_margin_R"] = {"entry": float(d.groupby("account").M_entry.mean().mean()), "market": float(mk.groupby("account").M_exit.mean().mean())}
# biggest single-lot shortfalls
for nm, g, c in (("entry", d, "M_entry"), ("market", mk, "M_exit")):
    w = g.nsmallest(5, c); R[f"{nm}_worst_lots"] = [f"{r.symbol} {str(r.date)[:10]} {r.account} {r.exit_kind} M {getattr(r, c):.2f}R" for r in w.itertuples()]

# displayed size (shares). TAPE price is only good for the displayed size
SZ = {}
def big(sh, q, D): return st((sh.to_numpy() > q.to_numpy()).astype(float) * 100, D)
for nm, g, q, a in (("entry", d, "ent_disp_size", "ent_agg_shares"), ("market_exit", mk, "ex_disp_size", "ex_agg_shares"), ("flatten", fl, "ex_disp_size", "ex_agg_shares"), ("stop_exit", d[d.exit_kind == "stop"], "ex_disp_size", "ex_agg_shares")):
    g = g[g[q].notna()]; SZ[nm] = {f"{k}x_pct_bigger_than_quote": big(g.shares * k, g[q], g.date) for k in (1, 10, 50)}
    SZ[nm]["added_up_1x_pct"] = big(g[a], g[q], g.date); SZ[nm]["median_order"] = float(g.shares.median()); SZ[nm]["median_displayed"] = float(g[q].median())
    SZ[nm]["dollar_share_bigger_pct"] = {f"{k}x": float((g.notional * (g.shares * k > g[q])).sum() / g.notional.sum() * 100) for k in (1, 10, 50)}
    SZ[nm]["dollar_share_beyond_quote_pct"] = {f"{k}x": float((g.notional / g.shares * (g.shares * k - g[q]).clip(lower=0)).sum() / (g.notional * k).sum() * 100) for k in (1, 10, 50)}
    SZ[nm]["by_size_cell_1x_10x_50x"] = {str(c): [round(float((x.shares * k > x[q]).mean() * 100), 1) for k in (1, 10, 50)] + [len(x)] for c, x in g.groupby("size_cell", observed=True)}
R["size"] = SZ
one = d[~d.wide_stale]; bg = one.shares > one.ent_disp_size; R["entry_margin_R_when_order_bigger_than_quote"] = {"bigger": st(one.M_entry[bg], one.date[bg]), "fits": st(one.M_entry[~bg], one.date[~bg])}

# fees: booked in LR8 vs published rates (see NOTES). one-third CAT per side
sell = np.where(d.side > 0, d.exit, d.entry) * d.shares
bk = pd.DataFrame({"sec": 20.60 * sell / 1e6, "taf": np.minimum(d.shares * .000195, 9.79), "cat": .00005 * 2 * d.shares})
R["fees"] = {"booked_usd_total": float(d.lr8_fees_usd.sum()), "recomputed_unrounded_usd": {k: float(v) for k, v in bk.sum().items()}, "mean_R": st(d.lr8_fees_r, d.date),
  "max_diff_recompute_usd": float((bk.sum(axis=1) - d.lr8_fees_usd).abs().max()), "cat_at_published_2026_1_usd": float((d.shares * 2 * 1e-6 / 3).sum()),
  "cat_2026_1_plus_hist_1A_usd": float((d.shares * 2 * 3e-6 / 3).sum()), "cat_plus_hist_1A_and_2_usd": float((d.shares * 2 * 24e-6 / 3).sum()),
  "penny_roundup_per_lot_R": st((np.ceil(bk.sec * 100 - 1e-9) / 100 + np.ceil(bk.taf * 100 - 1e-9) / 100 + .02 - d.lr8_fees_usd) / d.risk_usd, d.date),
  "borrow_1p2bp_shorts_R": st((1.2e-4 * d.entry / d.risk_ps)[d.side < 0], d.date[d.side < 0])}
R["graveyard_info_only"] = {"entry_margin_R": st(GY.M_entry, GY.date), "market_margin_R": st(GY.M_exit[GY.exit_kind.isin(["flatten", "timestop", "spy_exit"])], GY.date[GY.exit_kind.isin(["flatten", "timestop", "spy_exit"])])}
def rd(o): return {k: rd(v) for k, v in o.items()} if isinstance(o, dict) else [rd(v) for v in o] if isinstance(o, list) else (round(float(o), 5) if isinstance(o, (float, np.floating)) else int(o) if isinstance(o, np.integer) else o)
json.dump(rd(R), open(f"{OUT}/results.json", "w"), indent=1)

f = lambda s: f"{s['mean']:+.4f} [{s['lo']:+.4f},{s['hi']:+.4f}] n={s['n']} s={s['sessions']} p={s['p_le0']:.3f}" if s.get("n") else "n=0"
def show(nm, x): print(f"{nm:26s} tape c {x['tape_cents']['mean']:+.2f} | tape bp {f(x['tape_bps'])} | lr8 bp {x['lr8_bps']['mean']:.2f} | M R {f(x['margin_R'])} | med {x['median_margin_R']:+.4f} under {x['share_lots_undercharged']:.2f} $w {x['margin_R_dollar_weighted']['mean']:+.4f}")
for k, v in R.items():
    if isinstance(v, dict) and "margin_R" in v: show(k, v)
    elif isinstance(v, dict) and v and all(isinstance(q, dict) and "margin_R" in q for q in v.values()): print("--", k); [show(a, b) for a, b in v.items()]
    elif k not in ("size",): print(k, json.dumps(rd(v)))
print(json.dumps(rd(SZ)))

# ---- chart: SVG rendered with headless Chrome (no matplotlib here)
import subprocess, tempfile, os
BL, OR, INK, SEC, GR = "#257de0", "#d95926", "#191919", "#666666", "#e7e7e7"; o = []
def tx(x, y, s, sz=17, c=INK, a="start", b=400): o.append(f'<text x="{x}" y="{y}" font-size="{sz}" fill="{c}" text-anchor="{a}" font-weight="{b}">{s}</text>')
def ln(x1, y1, x2, y2, c=GR, w=1): o.append(f'<line x1="{x1:.1f}" y1="{y1}" x2="{x2:.1f}" y2="{y2}" stroke="{c}" stroke-width="{w}"/>')
tx(40, 48, "Entries and closing exits: the cost model charges more than the real quotes ask for", 25, b=600)
tx(40, 78, f"{len(d):,} paper trades, 9 testing accounts, 29 sessions, Nov 12 to Dec 23, 2026. Paper fills compared with real market quotes.", 16, SEC)
tx(40, 128, "Extra cost on top of the paper fill, in basis points of price (0.01%)", 18, b=600)
o.append(f'<circle cx="48" cy="152" r="7" fill="{BL}"/><circle cx="430" cy="152" r="7" fill="{OR}"/>')
tx(62, 158, "Real quote vs paper fill (line = likely range)", 15, SEC); tx(444, 158, "What our cost model charges", 15, SEC)
tx(310, 182, "trades", 14, SEC, "end")
X = lambda v: 330 + (v + .5) / 3.5 * 780
for v in (0, 1, 2, 3): ln(X(v), 175, X(v), 385, SEC if v == 0 else GR); tx(X(v), 407, v, 15, SEC, "middle")
rows = [("Entries", R["entry"]), ("End-of-day close-outs", R["market_by_kind"]["flatten"]), ("Time-limit exits", R["market_by_kind"]["timestop"]), ("SPY-turn exits", R["market_by_kind"]["spy_exit"])]
for i, (nm, r) in enumerate(rows):
    y = 205 + i * 50; a, l = r["tape_bps"], r["lr8_bps"]["mean"]; tx(40, y + 6, nm); tx(310, y + 6, f"{a['n']:,}", 15, SEC, "end")
    ln(X(a["lo"]), y, X(a["hi"]), y, BL, 3); o.append(f'<circle cx="{X(a["mean"]):.1f}" cy="{y}" r="7" fill="{BL}" stroke="#fff" stroke-width="2"/><circle cx="{X(l):.1f}" cy="{y}" r="7" fill="{OR}"/>')
    tx(X(l) + 14, y + 6, f"{l:.1f}", 15); tx(X(a["hi"]) + 12, y + 6, f"{a['mean']:.2f}", 15)
tx(40, 465, "But the quote only covers small orders: % of orders bigger than the shares on offer", 18, b=600)
o.append(f'<rect x="41" y="482" width="14" height="14" fill="{BL}"/><rect x="141" y="482" width="14" height="14" fill="{OR}"/>'); tx(62, 495, "Entries", 15, SEC); tx(162, 495, "Close-outs and timed exits", 15, SEC)
Z = lambda v: v / 100 * 780
for v in (0, 25, 50, 75, 100): ln(330 + Z(v), 510, 330 + Z(v), 700, SEC if v == 0 else GR); tx(330 + Z(v), 722, f"{v}%", 15, SEC, "middle")
for i, k in enumerate((1, 10, 50)):
    y = 518 + i * 62; tx(40, y + 28, ["Today's order size", "10 times bigger", "50 times bigger"][i])
    for j, (nm, c) in enumerate((("entry", BL), ("market_exit", OR))):
        v = SZ[nm][f"{k}x_pct_bigger_than_quote"]["mean"]; o.append(f'<rect x="330" y="{y + j * 24}" width="{max(Z(v), 1.5):.1f}" height="22" fill="{c}"/>'); tx(330 + Z(v) + 9, y + j * 24 + 17, f"{v:.2f}%" if v < 1 else f"{v:.1f}%", 15)
tx(40, 765, "Educational only, not financial advice. Quotes ignore queues and the price impact of our own orders.", 14, SEC)
svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="790" font-family="Arial,Helvetica,sans-serif"><rect width="1200" height="790" fill="#fff"/>{"".join(o)}</svg>'
with tempfile.TemporaryDirectory() as td:
    open(f"{td}/c.html", "w").write(f'<body style="margin:0">{svg}</body>')
    subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", f"--user-data-dir={td}/p", "--hide-scrollbars", "--window-size=1200,790", f"--screenshot={os.path.abspath(PNG)}", f"file://{td}/c.html"], check=True, capture_output=True, timeout=60)
