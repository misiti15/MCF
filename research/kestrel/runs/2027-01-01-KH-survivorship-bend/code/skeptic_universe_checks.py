"""KH-20 skeptic (universe / leak lens), step 3: universe checks on names, dates and prices.
(1) duplicate companies in the 2-year packs (old + new symbol, identical bars) and their effect on the rates,
(2) the ACTUAL 2-year pack (pulled 2026-11-17..20) against the Live packs at the 2026-10-05 / 10-06 seam,
(3) renames the builder's strict rule missed (Alpaca corporate actions),
(4) price basis of every dropped row against Alpaca raw daily bars,
(5) locked-block guard over every file in scratch.
BAR STUDY: Live session bars / 2-year history bars, never mixed.  Educational only - not financial advice."""
import json, glob, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skeptic_universe_rates as K
S, SC = K.S, K.SC
res = {}
ent = pd.read_csv(f"{S}/entities.csv"); E = ent.set_index("symbol")
ref = json.load(open(f"{SC}/alpaca_ref.json"))
ses = pd.read_csv(f"{S}/sessions.csv")

# ---------- (1) duplicates in the 2-year tier ----------
U = K.load("2y"); G = K.groups_of(U)
k = ["session", "mv_up", "mv_dn", "or20", "gap", "atr_pct"]
dup = U[U.duplicated(k, keep=False)].copy()
dup["pair"] = dup.groupby(k).symbol.transform(lambda s: "/".join(sorted(s)))
res["dup_2y"] = dup.groupby("pair").agg(rows=("session", "size"), sessions=("session", "nunique"), first=("session", "min"), last=("session", "max"),
                                        mover_rows=("y_p", "sum"), rep_rows=("rep5_p", "sum")).reset_index().to_dict("records")
drop_dup = U.duplicated(k, keep="first")            # second symbol of each pair (A-Z) on the sessions where both exist
res["dup_2y_dropped_symbols"] = U[drop_dup].symbol.value_counts().to_dict()
ok2 = set(sorted(U.session.unique())[5:])
P = K.rates(G, None)
def cmpu(full, surv):
    o = {}
    for c in ("R1", "R2", "R3", "R4", "R5", "R6"):
        ix = [s for s in full.index if (c not in ("R2", "R3")) or s in ok2]
        d = full.loc[ix, c] - surv.loc[ix, c]
        o[c] = dict(full=float(full.loc[ix, c].mean()), surv=float(surv.loc[ix, c].mean()), rel=float(d.mean() / surv.loc[ix, c].mean()), **K.stat(d))
    return o
PD = K.rates(G, K.mask(U, G, ~drop_dup))
res["Y_PACK_vs_PACK_deduplicated"] = cmpu(P, PD)
# clean survivorship cut: both sides de-duplicated; PSKY is the same company as SKYD (rename), so it is not 'gone'
keep_clean = ~drop_dup & (U.in_pgone | (U.symbol == "PSKY"))
PGC = K.rates(G, K.mask(U, G, keep_clean))
res["Y_dedupPACK_vs_PGONE_clean"] = cmpu(PD, PGC) | {"dropped": [int(U[~drop_dup & ~keep_clean].entity.nunique()), int((~drop_dup & ~keep_clean).sum())]}
# dropped-vs-kept pooled rates, with and without the duplicate name
for nm, m in (("pgone_removed_all15", ~U.in_pgone), ("pgone_removed_without_PSKY", ~U.in_pgone & (U.symbol != "PSKY")), ("PSKY_only", U.symbol == "PSKY"), ("kept", U.in_pgone)):
    x = U[m & U.session.isin(ok2)]
    res["pooled_" + nm] = dict(rows=len(x), names=int(x.symbol.nunique()), mover_pct=float(100 * x.y_p.mean()), rep_rows=int(x.rep5_p.sum()),
                               repeat_pct=float(100 * x[x.rep5_p == 1].y_p.mean()) if x.rep5_p.sum() else None)
del U, G

# ---------- (2) the actual 2-year pack against the Live packs at the seam ----------
def pack(s):
    return set(pd.read_parquet(f"{S}/daily/{s}.parquet", columns=["symbol"]).symbol)
y_last = sorted(ses[(ses.block == "2Y")].session)[-20:]
l_first = sorted(ses[(ses.block == "LIVE") & ses.good].session)[:10]
Y20 = set().union(*[pack(s) for s in y_last]); Yall_recent = Y20
Y1 = pack(y_last[-1]); L1 = pack(l_first[0]); L10 = set().union(*[pack(s) for s in l_first])
st = E.list_status.to_dict(); succ = E.successor.to_dict(); cand = E.is_candidate.to_dict()
def split(names):
    names = sorted(names)
    return dict(n=len(names), active=sum(st.get(x) == "active" for x in names), inactive=sum(st.get(x) == "inactive" for x in names),
                off_list=sum(st.get(x) == "off_list" for x in names), candidate_today=sum(bool(cand.get(x)) for x in names))
res["seam_pack"] = {"2y_2026-10-05": len(Y1), "live_2026-10-06": len(L1), "both": len(Y1 & L1),
                    "live_only": split(L1 - Y1), "2y_only": split(Y1 - L1),
                    "live_first10_not_in_any_of_last20_2y_packs": split(L10 - Y20)}
UL = pd.read_parquet(f"{S}/universe_live.parquet", columns=["session", "symbol", "entity", "in_slist", "in_srebuild", "adv20", "atr_pct", "y_t"])
UY = pd.read_parquet(f"{S}/universe_2y.parquet", columns=["session", "symbol", "entity", "in_pgone", "adv20"])
EL = UL[UL.session.isin(l_first)]; EY = UY[UY.session.isin(y_last)]
el, ey = set(EL.symbol), set(EY.symbol)
miss = sorted(el - Y20)          # eligible in the first 10 Live sessions, in NO 2-year pack of the last 20 sessions
res["seam_eligible"] = {"live_first10_eligible_names": len(el), "2y_last20_eligible_names": len(ey), "both": len(el & ey),
                        "live_eligible_not_in_any_recent_2y_pack": {x: dict(rows=int((EL.symbol == x).sum()), status=st.get(x), successor=succ.get(x) if isinstance(succ.get(x), str) else None,
                                                                          in_slist=bool(EL[EL.symbol == x].in_slist.iloc[0]), in_srebuild=bool(EL[EL.symbol == x].in_srebuild.iloc[0])) for x in miss},
                        "2y_eligible_not_in_any_first10_live_pack": {x: dict(rows=int((EY.symbol == x).sum()), status=st.get(x), in_pgone=bool(EY[EY.symbol == x].in_pgone.iloc[0])) for x in sorted(ey - L10)}}
# names S-LIST / S-REBUILD drop on the first 10 Live sessions: did the real Nov rebuild carry them (present in the 2-year packs)?
d10 = EL[~EL.in_srebuild].groupby("symbol").agg(rows=("session", "size"), slist_drop=("in_slist", lambda v: bool((~v).any()))).reset_index()
d10["in_recent_2y_pack"] = d10.symbol.isin(Y20); d10["in_2y_eligible"] = d10.symbol.isin(ey)
res["seam_dropped_vs_actual_2y"] = d10.to_dict("records")
# whole Live block: every symbol S-REBUILD drops, is it anywhere in the 2-year packs (all 398 sessions)?
Yany = set(ent[(ent.first_pack <= "2026-10-05")].symbol)
dl = UL[~UL.in_srebuild].groupby("symbol").agg(rows=("session", "size"), first=("session", "min"), last=("session", "max"), slist_drop=("in_slist", lambda v: bool((~v).any()))).reset_index()
dl["in_any_2y_pack"] = dl.symbol.isin(Yany); dl["status"] = dl.symbol.map(st); dl["cand_fail"] = dl.symbol.map(E.cand_fail_reason.to_dict())
res["srebuild_dropped_vs_actual_2y"] = dl.to_dict("records")

# ---------- (3) renames the strict rule missed ----------
ca = ref["ca"]; ren = {}
for r in ca.get("name_changes", []):
    if r["old_symbol"] != r["new_symbol"]: ren[r["old_symbol"]] = (r["new_symbol"], r["process_date"], "name_change")
for r in ca.get("reverse_splits", []):
    if isinstance(r.get("new_symbol"), str) and r["new_symbol"] != r["symbol"]: ren.setdefault(r["symbol"], (r["new_symbol"], r["process_date"], "reverse_split+rename"))
for r in ca.get("reorganizations", []):
    m = r.get("stock_movements") or []
    if len(m) == 1 and m[0].get("new_rate") == 1 and m[0].get("source_rate") == 1: ren.setdefault(r["symbol"], (m[0]["symbol"], r["process_date"], "reorganization"))
A = pd.read_csv(f"{S}/assets_snapshot.csv").drop_duplicates("symbol").set_index("symbol")
rows = []
for x in ent[ent.list_status == "off_list"].itertuples():
    new = ren.get(x.symbol)
    rows.append(dict(symbol=x.symbol, builder_successor=x.successor if isinstance(x.successor, str) else None, ca_new_symbol=new[0] if new else None, ca_date=new[1] if new else None, ca_type=new[2] if new else None,
                     new_on_list=bool(new and new[0] in A.index), new_is_candidate=bool(new and new[0] in A.index and A.is_candidate.get(new[0])), n_elig=int(x.n_elig_sessions), last_pack=x.last_pack))
R = pd.DataFrame(rows); R.to_csv(f"{SC}/off_list_renames.csv", index=False)
res["off_list"] = dict(symbols=len(R), builder_carried=int(R.builder_successor.notna().sum()), ca_rename=int(R.ca_new_symbol.notna().sum()),
                       ca_rename_to_candidate=int(R.new_is_candidate.sum()), ca_rename_to_candidate_missed_by_builder=R[R.new_is_candidate & R.builder_successor.isna()].symbol.tolist(),
                       builder_carried_without_ca=R[R.builder_successor.notna() & R.ca_new_symbol.isna()].symbol.tolist(),
                       builder_vs_ca_disagree=R[R.builder_successor.notna() & R.ca_new_symbol.notna() & (R.builder_successor != R.ca_new_symbol)].symbol.tolist(),
                       missed_and_ever_eligible=R[R.new_is_candidate & R.builder_successor.isna() & (R.n_elig > 0)][["symbol", "ca_new_symbol", "ca_date", "n_elig"]].to_dict("records"))
deaths = {}
for typ in ("cash_mergers", "stock_mergers", "stock_and_cash_mergers"):
    for r in ca.get(typ, []): deaths[r["acquiree_symbol"]] = (typ, r["effective_date"], r.get("acquirer_symbol"))
res["eligible_dropped_reason"] = {x: dict(merger=deaths.get(x), rename=ren.get(x), alpaca_single_lookup=ref["asset"].get(x, {}).get("status"), last_alpaca_bar=(ref["bars_raw"].get(x) or ref["bars2_raw"].get(x) or [[None]])[-1][0])
                                  for x in sorted(ent[(ent.drop_slist | ent.drop_pgone) & (ent.n_elig_sessions > 0)].symbol)}

# ---------- (4) price basis of dropped rows against Alpaca RAW daily bars ----------
bars = {}
for kq in ("bars2_raw", "bars_raw"):
    for s, v in ref[kq].items():
        if s != "_err" and s not in bars: bars[s] = pd.DataFrame(v, columns=["d", "o", "h", "l", "c", "v"]).set_index("d")
out = []
for tier, f, flag in (("live", "universe_live.parquet", "in_slist"), ("2y", "universe_2y.parquet", "in_pgone")):
    X = pd.read_parquet(f"{S}/{f}", columns=["session", "symbol", flag, "prev_close", "atr14", "mv_up", "mv_dn", "gap", "y_t" if tier == "live" else "y_p"]).rename(columns={"y_t": "y", "y_p": "y"})
    X = X[~X[flag]]
    for r in X.itertuples():
        b = bars.get(r.symbol)
        if b is None or r.session not in b.index: out.append(dict(tier=tier, session=r.session, symbol=r.symbol, y=bool(r.y), no_bar=True)); continue
        i = b.index.get_loc(r.session); pc = b.c.iloc[i - 1] if i > 0 else np.nan; t = b.iloc[i]
        out.append(dict(tier=tier, session=r.session, symbol=r.symbol, y=bool(r.y), no_bar=False, prev_ratio=r.prev_close / pc, gap_ok=abs(abs(t.o - pc) / r.atr14 - r.gap) < 0.15,
                        move_up_px=r.mv_up * r.atr14, move_dn_px=r.mv_dn * r.atr14, day_range=t.h - t.l, inside=max(r.mv_up, r.mv_dn) * r.atr14 <= (t.h - t.l) * 1.0001 + 0.011))
B = pd.DataFrame(out); B.to_csv(f"{SC}/dropped_price_basis.csv", index=False)
for tier, x in B.groupby("tier"):
    y = x[~x.no_bar]
    res[f"price_basis_{tier}"] = dict(rows=len(x), no_alpaca_bar=int(x.no_bar.sum()), prev_close_off_by_over_0p5pct=int((abs(y.prev_ratio - 1) > 0.005).sum()), max_abs_prev_dev=float(abs(y.prev_ratio - 1).max()),
                                      best_move_bigger_than_raw_day_range=int((~y.inside).sum()), mover_rows=int(y.y.sum()), mover_rows_failing_any=int((y.y & ((abs(y.prev_ratio - 1) > 0.005) | ~y.inside)).sum()),
                                      off_names=sorted(y[(abs(y.prev_ratio - 1) > 0.005)].symbol.unique().tolist()))

# ---------- (5) locked-block guard ----------
mins = []
for f in glob.glob(f"{S}/meta/*.json"):
    m = json.load(open(f))
    if "footer_min_utc" not in m: continue
    mins.append((m["footer_min_utc"][:10], m.get("d1_min_date") or "9999", m["session"], m.get("release_tag")))
M = pd.DataFrame(mins, columns=["min1", "mind1", "session", "tag"])
d1 = sorted(os.path.basename(x)[:10] for x in glob.glob(f"{S}/d1/*.parquet"))
d1min = min(str(pd.read_parquet(x, columns=["date"]).date.min())[:10] for x in glob.glob(f"{S}/d1/*.parquet"))
res["lock"] = dict(packs=len(M), earliest_1min_stamp=M.min1.min(), earliest_1day_stamp_meta=M.mind1.min(), d1_files=len(d1), d1_first_session=d1[0], d1_earliest_row=d1min,
                   tags=sorted(M.tag.dropna().unique().tolist())[:3] + ["..."] + sorted(M.tag.dropna().unique().tolist())[-3:], any_2024_tag=bool(M.tag.fillna("").str.contains("2024").any()),
                   daily_files_before_2025_03=len([x for x in glob.glob(f"{S}/daily/*.parquet") if os.path.basename(x) < "2025-03-03"]),
                   quote_cache_dates=[min(k[:10] for k in json.load(open("/home/user/kh20-scratch/analyst_c/quotes_cache.json"))), max(k[:10] for k in json.load(open("/home/user/kh20-scratch/analyst_c/quotes_cache.json")))],
                   skeptic_alpaca_bar_min=min(v[0][0] for kq in ("bars_raw", "bars2_raw") for s, v in ref[kq].items() if s != "_err"))
json.dump(res, open(f"{SC}/checks.json", "w"), indent=1, default=str)
print(json.dumps(res, indent=1, default=str))
