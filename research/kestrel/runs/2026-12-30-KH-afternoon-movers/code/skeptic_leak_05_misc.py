# Educational only — not financial advice
"""KH-05 leak skeptic, step 5: session-level data audit from the skeptic's own reduce (no outcome statistic except
where marked). Half-days / afternoon holes, pack metadata (universe build date, fetch date, feed, adjustment),
volume and range basis across the tier seam at 2026-10-06, survivorship counts, clone days.
Bar study on 2-year history bars and Live session bars. Run: python skeptic_leak_05_misc.py --mine <dir> --skl <dir> --out <dir>
"""
import argparse, glob, json, os, re
import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--mine", required=True); ap.add_argument("--skl", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args()
u = pd.read_parquet(os.path.join(a.mine, "mine.parquet"))
u["session"] = u.session.astype(str)
st = pd.read_csv(os.path.join(a.mine, "mine_sessions.csv"))
bs = pd.read_csv("/home/user/kh05-scratch/sessions.csv")
out = {}
out["session_table_equal_to_builder"] = bool((st.set_index("session").good == bs.set_index("session").good).all()
                                             and (st.set_index("session").gidx == bs.set_index("session").gidx).all())
rows = []
for p in sorted(glob.glob(os.path.join(a.skl, "red", "*.json"))):
    m = json.load(open(p)); pk = m["pack"]; b = np.array(m["bars_per_minute"], float)
    src = pk.get("universe_source", ""); dts = re.findall(r"built (\d{4}-\d{2}-\d{2})", src)
    rows.append(dict(session=m["session"], tag=m["tag"], spy_bars=m["spy_bars"], n_symbols=m["n_symbols"],
                     footer_min=m["footer_min"], footer_max=m["footer_max"], n_outside_rth=m["n_outside"], n_dup=m["n_dup"],
                     n_bad_price=m["n_bad"], n_not_on_minute=m["n_not_on_minute"],
                     pm_worst_minute_vs_median=float(b[150:385].min() / np.median(b[150:385])) if np.median(b[150:385]) > 0 else 0.0,
                     am_worst_minute_vs_median=float(b[20:150].min() / np.median(b[20:150])),
                     bars_1300_plus=int(b[210:].sum()), universe_built=dts[0] if dts else "",
                     universe_kind=("live universe.csv" if "universe.csv" in src else "point-in-time, first 20 post-block sessions"
                                    if "first 20" in src else "point-in-time, prior 20 sessions"),
                     fetched=str(pk.get("fetched_at"))[:16], feed=pk.get("feed"), adjustment=pk.get("adjustment"),
                     inactive_now=len(pk.get("inactive_now", []) or []), asked=pk.get("asked")))
pm = pd.DataFrame(rows).merge(st[["session", "good", "block"]], on="session")
pm.to_csv(os.path.join(a.out, "04_pack_audit.csv"), index=False)
g = pm[pm.good]
out["packs"] = int(len(pm)); out["good_sessions"] = int(len(g))
out["earliest_footer"] = pm.footer_min.min()
out["bars_outside_0930_1559_all_packs"] = int(pm.n_outside_rth.sum())
out["stamps_not_on_the_minute"] = int(pm.n_not_on_minute.sum()); out["duplicates"] = int(pm.n_dup.sum())
out["good_sessions_worst_afternoon_minute_vs_median"] = g.sort_values("pm_worst_minute_vs_median")[["session", "pm_worst_minute_vs_median"]].head(5).round(3).values.tolist()
out["excluded_sessions"] = pm[~pm.good][["session", "spy_bars", "footer_max", "pm_worst_minute_vs_median"]].round(3).values.tolist()
out["good_sessions_spy_bars_min"] = int(g.spy_bars.min())
out["feed_adjustment"] = pm.groupby(["feed", "adjustment"]).size().reset_index().values.tolist()
out["universe_kind"] = pm.groupby(["tag", "universe_kind"]).size().reset_index().assign(tag=lambda d: d.tag.str[:6]).groupby(["tag", "universe_kind"])[0].sum().reset_index().values.tolist()
lv = pm[pm.universe_kind == "live universe.csv"].copy()
lv["lag_days"] = (pd.to_datetime(lv.universe_built) - pd.to_datetime(lv.session)).dt.days
out["live_universe_built_minus_session_days"] = lv.lag_days.value_counts().sort_index().to_dict()
out["live_universe_built_after_session"] = lv[lv.lag_days > 0].session.tolist()
out["live_fetched_same_day"] = int((lv.fetched.str[:10] == lv.session).sum()); out["live_backfilled"] = int((lv.fetched.str[:10] != lv.session).sum())
out["twoyear_fetched_range"] = [pm[pm.universe_kind != "live universe.csv"].fetched.min(), pm[pm.universe_kind != "live universe.csv"].fetched.max()]
out["twoyear_inactive_now_per_pack_mean"] = float(pm[pm.universe_kind != "live universe.csv"].inactive_now.mean())
# exits: share of eligible names with a valid 12:01 entry and CLOSE exit, per scored session
sc = u[u.split.isin(["dev", "holdout"])]
v = sc.groupby("session").validcl.mean()
out["valid_entry_exit_share_min_session"] = [v.idxmin(), float(v.min())]
out["entries_before_1201"] = int(((sc.m_e >= 0) & (sc.m_e < 151)).sum()); out["exit_before_1550"] = int(((sc.m_x >= 0) & (sc.m_x < 380)).sum())
out["eligible_names_last_bar_before_1500_share_max_session"] = float((sc.d_lastmin < 330).groupby(sc.session).mean().max())
# feature basis across the tier seam (no outcome): per-session medians, last 15 2-year sessions vs first 25 Live
h = u[(u.session >= "2026-09-14") & (u.session <= "2026-11-09")]
seam = h.groupby("session").agg(tier=("tier", "first"), n=("symbol", "size"), med_rvol_am=("rvol_am", "median"), med_rvol_60=("rvol_60", "median"),
                                med_rrng_am=("rrng_am", "median"), med_rvol20=("rvol20", "median"), med_pdv=("pdv", "median"),
                                med_vol_am_m=("vol_am", lambda x: float(np.median(x)) / 1e6), hist_gap=("hist_gap", "sum"))
seam.round(3).to_csv(os.path.join(a.out, "05_tier_seam_features.csv"))
out["seam_median_rvol_am_last15_2y_vs_first20_live_vs_later"] = [float(seam[seam.tier == "2y"].med_rvol_am.mean()),
                                                                  float(seam[seam.tier == "live"].med_rvol_am.iloc[:20].mean()),
                                                                  float(seam[seam.tier == "live"].med_rvol_am.iloc[20:].mean())]
out["seam_median_pdv"] = [float(seam[seam.tier == "2y"].med_pdv.mean()), float(seam[seam.tier == "live"].med_pdv.iloc[:20].mean())]
# survivorship counts (names only)
last20 = set(u[u.gidx > u.gidx.max() - 20].symbol)
for sp in ("dev", "holdout"):
    x = u[u.split == sp]
    out[f"{sp}_rows_of_names_absent_from_last_20_sessions_E12"] = int((~x.symbol.isin(last20)).sum())
out["rows_by_split_tier"] = u.groupby(["split", "tier"]).size().reset_index().values.tolist()
json.dump(out, open(os.path.join(a.out, "04_data_audit.json"), "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
