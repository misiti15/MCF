"""I16 / T3 Live, step 1 (BLIND): which Live setups USE A PRIOR-DAY LEVEL OR A ROUND-NUMBER DISTANCE = an entry condition that really runs reads the stock's own prior-day high / low
(`dist_pdh_atr`, `dist_pdl_atr`, the levels rebuilt from them, `prev_high` / `prev_low`) or `dist_round_atr` (PREREG.md "T3").
Written BEFORE any trade R is looked at: the SQL below reads setup ids and trade COUNTS only (never R, never prices).
Adapted from ../../ind-bb/code/t3_live_rules.py (I14; same setup list, same parsers). How each rule is decided (every module was opened, 2027-01-02; not a word search):
  1. Generator modules (CONDS evaluated by `for nm, op, v in CONDS`) and Workbench layers (`m &= (_wb_ind(df, "<col>") <op> <v>)`): conditions parsed from the module.
     A condition on `dist_pdh_atr` / `dist_pdl_atr` = USES (sub PD_DIST); on `dist_round_atr` = USES (sub ROUND). The indicator registry (mcf/research/arena/indicators.py) was read:
     the only other columns built from the prior-day high / low are `prev_range_atr` (= dist_pdh_atr + dist_pdl_atr = yesterday's range in ATRs) and `day_vs_prev_range`
     (today's range / yesterday's range). They read the SIZE of yesterday's range, not where the price sits against either level -> NOT, sub PD_RANGE (the nearest relative, shown apart).
     Prior-CLOSE columns (`gap`, `gap_atr`, `from_pc`, `from_pc_atr`) are the gap indicator's subject, not a prior-day high / low -> NOT (listed in `rel_cols` for the reader).
  2. CWT live modules (cwt_live_lib): `b3(level='PD')` = price trades p ATR beyond the prior-day high (short) / low (long) and closes back inside within 3 bars -> USES, sub FAILBRK_PD.
     `b3(level='OR')` uses the 09:30-10:00 range -> NOT. The library's `x.pdh` / `x.pdl` are read in b3 only (line-checked below); `x.pc` is never read.
     The two R2A modules (pdl1a_lib) are the same PD kernel plus a market regime (SPY's prior-day range / ATR, `spy_prng`) -> USES, sub FAILBRK_PD (the SPY part alone would be NOT).
  3. LIQ modules (liq_live_lib.sweep): level='PD' -> USES, sub SWEEP_PD; level='OR' -> NOT.
  4. ST stack modules (one shared trigger function that DEFINES pdh / pdl for every module): USES only if the module's own TRIGGER family is `pdbrk` / `pdfail` or a FILTER is
     `pd_out_with` / `pd_inside` (sub ST_PD); read from the module's TRIGGER / FILTERS literals.
  5. Every other hand-read module: the code (docstrings and free-text strings stripped) must not contain a prior-day or round-number read (`dist_pd*`, `dist_round*`, `prev_high`,
     `prev_low`, `.pdh`, `.pdl`, level 'PD', `pdl1a_lib`, `prev_range_atr`, `day_vs_prev_range`): asserted below. Hits of "prev" / "prior" in those modules were all opened: previous-BAR
     shifts (`prev(x)`, `rsi_prev`, `qprev`), a running count (`prior`), ETFDISP's `disp_prev` (yesterday's sector dispersion) and the POD bull flag's prior close. None is a level read.
  6. Classes (heat, ORB, gap-and-go, SR votes, index dip, intraday momentum): mcf/strategies reads `ctx.prev_high` / `prev_low` in ONE place, the lab frame (setups.py: the two
     dist columns); no class-based Live setup reads them. NOT.
Market-only use (SPY's prior-day range as day context, `spy_prng`) is NOT by PREREG; here it only occurs together with the stock's own PD level (R2A), flagged in `market_pd`.
Groups:  USES  sub PD_DIST | FAILBRK_PD | SWEEP_PD | ST_PD | ROUND        NOT  sub PD_RANGE | NONE        unknown = could not be read (left out, counted)
`pd_vs_trade` (for the reader, nothing is scored with it): what the rule asks in terms of the level AHEAD of the trade (long: prior-day high, short: prior-day low) or BEHIND it.
usage: MCF_ROOT=/home/user/mcf-code python t3_live_rules.py JOURNALS I14_RULES_CSV OUT_CSV      Educational only - not financial advice."""
import ast, glob, os, re, sqlite3, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "ind-bb" / "code"))
from t3_live_rules import configs, lits, conds, code_only, TYPE_RULE, R        # I14's parsers, unchanged
PDC = {"dist_pdh_atr": "PD_DIST", "dist_pdl_atr": "PD_DIST", "dist_round_atr": "ROUND"}; RNG = {"prev_range_atr", "day_vs_prev_range"}; REL = {"gap", "gap_atr", "from_pc", "from_pc_atr"} | RNG
LEV = re.compile(r"dist_pd|dist_round|prev_high|prev_low|\.pdh|\.pdl|'PD'|\"PD\"|pdl1a_lib|prev_range_atr|day_vs_prev_range")
NOLV = "read by hand: the mask reads no prior-day high / low and no round-number distance"
STPD = {"pdbrk": "close crosses beyond the prior-day high (up) / low (dn)", "pdfail": "close crosses back inside the prior-day low (up) / high (dn)", "pd_out_with": "close beyond the prior-day level on the trade's side", "pd_inside": "close inside yesterday's range"}


def hand(s, m, side):
    """(group, subgroup, rule, by, market_pd) for a non-generator module, or None"""
    src = (R / m).read_text(); k = code_only(m)
    if "TRIGGER" in lits(src) and "pd_out_with" in k:                      # ST stack: decided by the module's own TRIGGER / FILTERS
        L = lits(src); tr, fl = L["TRIGGER"], L["FILTERS"]; u = [tr[0]] * (tr[0] in ("pdbrk", "pdfail")) + [f[0] for f in fl if f[0] in ("pd_out_with", "pd_inside")]
        rule = f"TRIGGER {tr}; FILTERS {fl}"
        return ("USES", "ST_PD", rule + " -> " + "; ".join(STPD[x] for x in u), "ST trigger / filter literals", "") if u else ("NOT", "NONE", rule, "ST trigger / filter literals", "")
    b3 = re.search(r"L\.b3\(df, level='(\w+)', p=([\d.]+), lowvol=(\w+), side='(\w+)'\)", k)
    if b3: return ("USES", "FAILBRK_PD", f"price trades {b3.group(2)} ATR beyond the prior-day {'high' if b3.group(4) == 'short' else 'low'}, closes back inside within 3 bars (lowvol={b3.group(3)})", "cwt_live_lib.b3 level", "") if b3.group(1) == "PD" else ("NOT", "NONE", f"failed break of the 09:30-10:00 range ({b3.group(1)}), not a prior-day level", "cwt_live_lib.b3 level", "")
    if "pdl1a_lib" in k: return "USES", "FAILBRK_PD", "CWT14 failed prior-day-low break (first bar, cost <= 5% of R) + side by SPY's prior-day range / ATR (spy_prng regime)", "pdl1a_lib", "spy_prng"
    sw = re.search(r"L\.sweep\(df, level='(\w+)'", k)
    if sw: return ("USES", "SWEEP_PD", "sweep under the prior-day low, then reclaim", "liq_live_lib.sweep level", "") if sw.group(1) == "PD" else ("NOT", "NONE", "sweep of the opening-range low, not a prior-day level", "liq_live_lib.sweep level", "")
    assert not LEV.search(k), (s, m, LEV.search(k).group(0)); return "NOT", "NONE", NOLV, "read by hand (no level read)", ""


if __name__ == "__main__":
    J, I14, OUT = (Path(a) for a in sys.argv[1:4]); n, acc = {}, {}
    lib = (R / "research/bdi/cwt/live/cwt_live_lib.py").read_text(); b3s = lib[lib.index("def b3("):lib.index("def b4a(")]; rest = lib.replace(b3s, "")
    assert len(re.findall(r"x\.pd[hl]\b", rest)) == 2 and "x.pdh = " in rest and "x.pdl = " in rest and "x.pdh if upper else x.pdl" in b3s and len(re.findall(r"x\.pc\b", lib)) == 1      # the levels are read in b3 only
    st = (R / "mcf/strategies").glob("*.py"); hits = sorted(f.name for f in st if re.search(r"prev_high|prev_low", f.read_text())); assert hits == ["base.py", "lab_context.py", "setups.py"], hits
    for f in sorted(glob.glob(str(J / "*.db")) + glob.glob(str(J / "graveyard/*.db"))):          # counts only: no R, no prices
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
        for s, k in c.execute("select t.strategy, count(*) from trades t join runs r on r.id=t.run_id where r.kind='paper' and t.exit_time is not null group by 1"): n[s] = n.get(s, 0) + k; acc.setdefault(s, []).append(Path(f).stem.replace("mcf-data-", "").replace("mcf-data", "primary"))
    P = pd.read_csv(I14).set_index("setup"); cf = configs(); rows = []
    for s in sorted(n):
        v = cf.get(s, (0, {}))[1]; m = v.get("module"); ty = v.get("type") or v.get("class") or ""
        r = dict(setup=s, group="unknown", subgroup="", pd_cols="", pd_vs_trade="", trade_side="", market_pd="", rel_cols="", rule="", by="", source_file=m or "", live_trades=n[s], accounts=",".join(sorted(acc.get(s, []))), type=ty, on_I14_list=s in P.index, yaml_context=",".join(v.get("context") or []))
        if not m and not v.get("class") and not v.get("formula"):
            h = sorted(glob.glob(str(R / f"research/**/{s}.py"), recursive=True)); m = str(Path(h[0]).relative_to(R)) if h else None; r["source_file"] = m or ""
        c = conds(m) if m else None
        if c is not None:
            c, side = c; cols = {x[0] for x in c}; w = sorted(cols & set(PDC)); r.update(rule="; ".join(f"{x[0]} {x[1]} {x[2]:g}" for x in c), by="conditions", rel_cols=",".join(sorted(cols & REL)), trade_side=side or "")
            if w:
                assert side in ("long", "short"); ah = "dist_pdh_atr" if side == "long" else "dist_pdl_atr"; d = []
                for x in c:
                    if x[0] in ("dist_pdh_atr", "dist_pdl_atr"): d.append(f"{'ahead' if x[0] == ah else 'behind'}: {'near / beyond' if x[1] in ('<=', '<') else 'away from'} the prior-day {'high' if x[0] == 'dist_pdh_atr' else 'low'} ({x[1]} {x[2]:g} ATR)")
                    elif x[0] == "dist_round_atr": d.append(f"round number {x[1]} {x[2]:g} ATR")
                r.update(group="USES", subgroup="+".join(sorted({PDC[x] for x in w})), pd_cols=",".join(w), pd_vs_trade="; ".join(d))
            else: r.update(group="NOT", subgroup="PD_RANGE" if cols & RNG else "NONE")
        elif m:
            side = lits((R / m).read_text()).get("SIDE") or ""; a, b, rule, by, mk = hand(s, m, side); r.update(group=a, subgroup=b, rule=rule, by=by, market_pd=mk, trade_side=side if isinstance(side, str) else "")
        elif ty in TYPE_RULE or s in TYPE_RULE: r.update(group="NOT", subgroup="NONE", rule=TYPE_RULE.get(ty) or TYPE_RULE[s], by="read by hand (class)")
        if r["group"] == "unknown" and not r["rule"]: r["rule"] = "no module / class / formula for this id in the current code (an 'enabled: false' stub); left out of both groups"
        if r["group"] != "USES" and "spy_prng" in r["yaml_context"]: r["market_pd"] = "spy_prng (market only -> NOT)"
        rows.append(r)
    d = pd.DataFrame(rows); d.to_csv(OUT, index=False); pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 150); pd.set_option("display.max_rows", 200)
    print(len(d), "setups with closed Live trades"); print(d.groupby(["group", "subgroup"]).live_trades.agg(["size", "sum"]).rename(columns={"size": "setups", "sum": "closed_live_trades_all_dates_all_accounts"})); print(d.groupby(["group", "by"]).size())
    print(d[(d.group == "USES") | (d.group == "unknown") | (d.market_pd != "")][["setup", "group", "subgroup", "trade_side", "by", "live_trades", "accounts", "pd_vs_trade", "rule"]].to_string())
    print("setups with >= 20 closed trades (all accounts, all dates) per group:"); print(d[d.live_trades >= 20].groupby(["group", "subgroup"]).size()); print("not on I14's list:", list(d[~d.on_I14_list].setup))
    print("group changes against nothing: this list is new. NOT setups with a relative (rel_cols):", int(((d.group == "NOT") & (d.rel_cols != "")).sum()), d[(d.group == "NOT") & (d.rel_cols != "")].rel_cols.str.split(",").explode().value_counts().to_dict())
