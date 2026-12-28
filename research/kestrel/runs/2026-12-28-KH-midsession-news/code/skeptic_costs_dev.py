"""KH-02 skeptic (costs / universe / data lens): DEV-only re-scores of the primary test P0 under data / cost
exclusions. Bar study on 2-year history bars, 93 DEV sessions; not Live trades. Costed numbers reuse the
builder's columns (engine "KH-02 bar-return event study with costs"); nothing is re-simulated.
Educational only - not financial advice."""
from skeptic_costs_lib import *
import json, re
o = pd.read_parquet(f"{S}/skeptic_costs_bars_dev.parquet")
ev, ct = load("dev")
cl = pd.read_csv("/home/user/MCF-research/research/explorer/2026-12-26-B-tradable-shorts/results/classes.csv").set_index("symbol")
fac = ["gap_pre", "gap_stamp", "gap_post", "pres_day", "dec_rng_bp", "norm_rng_bp", "dec_vol", "med_vol_pre", "first_open", "day_hi", "day_lo"]
oe = o[o.kind == "event"].set_index("event_id")[fac]
ock = o[o.kind == "ctrl"][["event_id", "symbol"] + fac]
C = ct[(ct.variant == "P") & (ct.delay == 0)].merge(ock, on=["event_id", "symbol"], how="left")
E0 = ev[(ev.delay == 0) & (~ev.is_earn) & (ev.absX >= 0.10)].join(oe, on="event_id")
OUT = {}

def score(E, Cc, tag, col="adj_atr_60"):
    cm = Cc.groupby("event_id")[col].mean().rename("ctrl")
    e = E.join(cm, on="event_id", how="inner").copy()
    e["ex"] = e[col] - e["ctrl"]
    e["net_str_bp"] = e.raw_60 * 1e4 - e.cost_strict_bp
    e["gross_bp"] = e.raw_60 * 1e4
    r = {k: stats(e, c) for k, c in [("excess_atr", "ex"), ("gross_bp", "gross_bp"), ("net_strict_bp", "net_str_bp"),
                                     ("t1_gross_R", "t1_gross_R_60"), ("t1_net_R", "t1_R_60")]}
    OUT[tag] = r
    print(f"\n[{tag}]"); [print(f"  {k:14s}", fmt(v, 4 if k == "excess_atr" else 3)) for k, v in r.items()]
    return e

e = score(E0, C, "P0 as frozen (DEV)")
# ---- 1. gaps / halts
score(E0[(E0.gap_stamp < 3) & (E0.gap_post < 5)], C[(C.gap_stamp < 3) & (C.gap_post < 5)], "no gap >=3 at stamp, none >=5 in next 60 (events+controls)")
score(E0[E0.pres_day >= 0.95], C[C.pres_day >= 0.95], "bars on >=95% of minutes (events+controls)")
score(E0[E0.m_ent == E0.m_d], C[C.m_ent == C.m_d], "entry bar exists at m_d (no 1-4 min wait)")
# ---- 2. decision-bar range vs normal
for nm, d in [("events", e), ("controls", C[C.event_id.isin(e.event_id)])]:
    rr = (d.dec_rng_bp / d.norm_rng_bp).replace([np.inf, -np.inf], np.nan)
    print(f"{nm}: decision-bar range bp mean {d.dec_rng_bp.mean():.2f} med {d.dec_rng_bp.median():.2f}; same symbol+minute other DEV sessions med {d.norm_rng_bp.median():.2f}; ratio med {rr.median():.3f} mean(log) {np.exp(np.log(rr[rr>0]).mean()):.3f}; vol/medvol med {(d.dec_vol/d.med_vol_pre).median():.2f}; pre10 proxy med {d.spread_proxy_bp.median():.2f}; strict cost med {d.cost_strict_bp.median():.2f}")
e["lr"] = np.log((e.dec_rng_bp / e.norm_rng_bp).where(lambda x: x > 0))
cc = C[C.event_id.isin(e.event_id)].copy(); cc["lr"] = np.log((cc.dec_rng_bp / cc.norm_rng_bp).where(lambda x: x > 0))
e["lr_c"] = e.event_id.map(cc.groupby("event_id").lr.mean()); e["dlr"] = e.lr - e.lr_c
print("log range-ratio event minus controls:", fmt(stats(e, "dlr"), 3), "; event own log ratio:", fmt(stats(e, "lr"), 3))
OUT["dec_bar_range"] = dict(event_med_bp=float(e.dec_rng_bp.median()), ctrl_med_bp=float(cc.dec_rng_bp.median()),
                            event_ratio_med=float((e.dec_rng_bp / e.norm_rng_bp).median()), ctrl_ratio_med=float((cc.dec_rng_bp / cc.norm_rng_bp).median()),
                            dlr=stats(e, "dlr"), lr=stats(e, "lr"))
# cost stress: charge half the decision-bar range per side when it exceeds LR8-strict
e["cost_alt_bp"] = np.maximum(e.cost_strict_bp, e.dec_rng_bp.fillna(0)); e["net_alt_bp"] = e.raw_60 * 1e4 - e.cost_alt_bp
print("cost stress max(strict, decision-bar range) mean bp", e.cost_alt_bp.mean().round(2), fmt(stats(e, "net_alt_bp"), 2))
for c_bp in (0, 1, 2, 3.08):
    e["tmp"] = e.raw_60 * 1e4 - c_bp; print(f"  flat cost {c_bp} bp:", fmt(stats(e, "tmp"), 2))
# cheapest names
for lab, m in [("strict cost <= 4 bp", e.cost_strict_bp <= 4), ("price >= 100", e.p_dec >= 100), ("price < 20", e.p_dec < 20), ("dv tercile top", e.dv_terc == 2)]:
    d = e[m]; print(f"  {lab}: gross", fmt(stats(d, "gross_bp"), 2), "| net strict", fmt(stats(d, "net_str_bp"), 2), "| excess", fmt(stats(d, "ex")))
# ---- 3. split / scale artefacts
E0["gap_open"] = np.log(E0.first_open / E0.prev_close).abs(); C["gap_open"] = np.log(C.first_open / C.prev_close).abs()
E0["day_rng_atr"] = (E0.day_hi - E0.day_lo) / E0.atr14; C["day_rng_atr"] = (C.day_hi - C.day_lo) / C.atr14
print("\nopen vs prior daily close |ln| > 20%: events", int((E0.gap_open > .2).sum()), "controls", int((C.gap_open > .2).sum()),
      "; >10%:", int((E0.gap_open > .1).sum()), int((C.gap_open > .1).sum()),
      "; session range / ATR14 > 4:", int((E0.day_rng_atr > 4).sum()), int((C.day_rng_atr > 4).sum()), " < 0.15:", int((E0.day_rng_atr < .15).sum()), int((C.day_rng_atr < .15).sum()),
      "; median range/ATR events", E0.day_rng_atr.median().round(3), "controls", C.day_rng_atr.median().round(3))
print(E0[E0.gap_open > .2][["session", "symbol", "prev_close", "first_open", "atr14", "absX", "headline"]].to_string())
score(E0[(E0.gap_open <= .1) & (E0.day_rng_atr <= 4)], C[(C.gap_open <= .1) & (C.day_rng_atr <= 4)], "no open gap >10% vs prior close, range <= 4 ATR")
# ---- 4. ADRs / foreign names / shared URLs / not-tradable
name = cl["name"].reindex(E0.symbol).fillna("").to_numpy()
adr = np.array([bool(re.search(r"\bADR\b|\bADS\b|Depositar|American Dep|N\.V\.|\bS\.A\b|\bplc\b|Ltd|Limited|\bAG\b|\bSE\b|\bASA\b", n, re.I)) for n in name])
E0["foreign"] = adr
news = pd.read_parquet(f"{S}/news_all.parquet")
usym = news.groupby("url").symbol.nunique()
E0["url_syms"] = E0.url.map(usym).fillna(1)
dom = E0.url.str.extract(r"https?://(?:www\.)?([^/]+)")[0]
E0["dom"] = dom
print("P0-size events: foreign/ADR-like name", int(E0.foreign.sum()), "; url shared by >1 symbol", int((E0.url_syms > 1).sum()), ">5", int((E0.url_syms > 5).sum()),
      "; tradable False", int((~cl.tradable.reindex(E0.symbol).fillna(False).to_numpy()).sum()), "; kind", cl.kind.reindex(E0.symbol).value_counts().to_dict())
print("top url domains:", dom.value_counts().head(12).to_dict())
score(E0[~E0.foreign], C, "excluding foreign / ADR-like names")
score(E0[E0.foreign], C, "foreign / ADR-like names only")
score(E0[E0.url_syms == 1], C, "url unique to the symbol")
score(E0[E0.url_syms > 1], C, "url shared with other symbols")
# ---- 5. ETB / shorts
sh = E0[E0.side < 0]
print("shorts", len(sh), "ETB", int(sh.etb.sum()), "non-ETB symbols", sorted(sh[~sh.etb].symbol.unique()))
score(E0[(E0.side < 0) & E0.etb], C, "short side, ETB")
score(E0[E0.side > 0], C, "long side")
# ---- 6. batch
E0["batch"] = np.where(E0.m_s.between(270, 275), "14:00", np.where(E0.m_s.between(90, 95), "11:00", "other"))
for b in ("14:00", "11:00", "other"):
    score(E0[E0.batch == b], C, f"batch {b}")
# ---- 7. month
E0["month"] = E0.session.str[:7]
for mth, d in E0.groupby("month"):
    score(d, C, f"month {mth}")
json.dump(OUT, open("../skeptic_costs/dev_rescore.json", "w"), indent=1, default=float)
