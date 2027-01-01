"""KQ-16 skeptic: own lot table straight from the raw journals. Educational only - not financial advice.
usage (cwd = checkout of the code branch): python sk_build.py <dbdir> <run folder> <outdir> <spy 1min parquet>
Own SQL (meta INCLUDED so mcf.costs sees multi-part exits), own time conversion, own duplicate rule, own flags from the
frozen breakpoints, own tide tag from SPY 1-minute bars. Prints counts, source / cost-basis / drop checks."""
import sys, sqlite3, json, hashlib
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, ".")
from mcf.costs import cost_r_lr8, cost_r
from mcf.config import load_config
D, RUN, O, SPY = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
ORDER = ["primary", "testing", "testing2", "gen", "graveyard", "livelab", "explore1", "testingd", "testinge", "testingf"]
FILE = {a: ("journal.db" if a == "primary" else f"mcf-data-{a}.db") for a in ORDER}
out = {}
# hashes of the journals vs the committed list
want = dict((l.split()[1], l.split()[0]) for l in (RUN / "data/hashes.txt").read_text().splitlines() if l.strip())
out["journal_hash_match"] = all(hashlib.sha256((D / FILE[a]).read_bytes()).hexdigest() == want["db/" + FILE[a]] for a in ORDER)
parts = []; kinds = {}; openlots = {}
for a in ORDER:
    con = sqlite3.connect(f"file:{D / FILE[a]}?mode=ro", uri=True)
    kinds[a] = dict(con.execute("select r.id||':'||r.kind, count(*) from trades t join runs r on r.id=t.run_id group by 1").fetchall())
    x = pd.read_sql("select t.*, r.kind from trades t join runs r on r.id = t.run_id where r.kind = 'paper'", con)
    con.close(); x["acct"] = a; parts.append(x)
T = pd.concat(parts, ignore_index=True)
out["run_kinds"] = kinds
out["paper_rows"] = len(T); out["paper_run_ids"] = sorted(map(int, T.run_id.unique()))
op = T[T.exit_time.isna()]; out["open_lots_dropped"] = int(len(op)); out["open_by_date"] = op.date.astype(str).str[:10].value_counts().to_dict()
T = T[T.exit_time.notna()].copy()
et = pd.to_datetime(T.entry_time, utc=True, format="mixed").dt.tz_convert("America/New_York")
T["jdate"] = T.date.astype(str).str[:10]; T["date"] = et.dt.strftime("%Y-%m-%d"); T["hm"] = et.dt.hour * 60 + et.dt.minute
out["journal_date_ne_entry_date"] = int((T.jdate != T.date).sum())
cfg = load_config()
T["r"] = cost_r_lr8(T, cfg).astype(float)                 # meta present -> multi-part exits costed per part
T["r_booked"] = cost_r(T).astype(float)
T["r_nometa"] = cost_r_lr8(T.drop(columns="meta"), cfg).astype(float)   # what the KQ-10 loader does
out["no_finite_r"] = int((~np.isfinite(T.r)).sum())
T["hhmm"] = et.dt.strftime("%H:%M")
T["rank"] = T.acct.map({a: i for i, a in enumerate(ORDER)})
T = T.sort_values(["rank", "id"]).reset_index(drop=True)
T["dup"] = T.duplicated(["strategy", "symbol", "date", "hhmm"])
dd = T[T.dup]
k = T.merge(dd[["strategy", "symbol", "date", "hhmm"]], on=["strategy", "symbol", "date", "hhmm"])
out["dups"] = dict(n=int(len(dd)), accts=dd.acct.value_counts().to_dict(), mean_r_dropped=float(dd.r.mean()), mean_r_kept_twin=float(k[~k.dup].r.mean()))
T = T[~T.dup].copy()
sg = np.sign(T.side.astype(float)); rps = (T.entry - T.stop).abs()
T["side_lbl"] = np.where(sg > 0, "long", "short"); T["graveyard"] = (T.acct == "graveyard").astype(int)
T["r_gross"] = sg * (T.exit - T.entry) / rps; T["stop_pct"] = 100 * rps / T.entry
def mj(m):
    m = m or ""; i = m.rfind("}")
    try: return json.loads(m[:i + 1]) if i >= 0 else {}
    except Exception: return {}
J = T.meta.map(mj)
T["bid"] = pd.to_numeric(J.map(lambda j: j.get("bid")), errors="coerce"); T["ask"] = pd.to_numeric(J.map(lambda j: j.get("ask")), errors="coerce")
T["spread_frac"] = (T.ask - T.bid) / rps
T["multi"] = T.meta.fillna("").str.contains("exit_parts=")
# is the stop column the ORIGINAL stop? r_multiple (booked at exit from the initial risk) vs r_gross from the stop column
ok = T.r_multiple.notna() & ~T.multi
rel = (T.r_gross[ok] - T.r_multiple[ok]).abs()
out["stop_column_check"] = dict(n=int(ok.sum()), share_within_0p02R=float((rel < 0.02).mean()), n_off_gt_0p2R=int((rel > 0.2).sum()))
# tide tag from SPY bars (own)
b = pd.read_parquet(SPY); b = b[b.symbol == "SPY"]; e = b.ts.dt.tz_convert("America/New_York")
b = b.assign(d=e.dt.strftime("%Y-%m-%d"), t=e.dt.strftime("%H:%M"))
HALF = {"2026-11-27", "2026-12-24"}; tide = {}
for d, g in b.groupby("d"):
    g = g[(g.t >= "09:30") & (g.t < ("13:00" if d in HALF else "16:00"))]
    a0 = g[g.t <= "09:49"].close.iloc[-1]; mv = 100 * (g.close.iloc[-1] / a0 - 1)
    tide[d] = "up" if mv > 0.25 else "down" if mv < -0.25 else "flat"
T["tide3"] = T.date.map(tide)
T["c1_third"] = np.where(T.stop_pct <= 0.8487, "tight", np.where(T.stop_pct > 1.6256, "wide", "mid"))
T["c3_third"] = np.where(T.spread_frac.isna(), "", np.where(T.spread_frac <= 0.04782, "low", np.where(T.spread_frac > 0.09724, "high", "mid")))
keep = ["acct", "id", "strategy", "symbol", "date", "hm", "side_lbl", "graveyard", "tide3", "r", "r_booked", "r_nometa", "r_gross", "r_multiple",
        "stop_pct", "spread_frac", "bid", "ask", "entry", "stop", "exit", "exit_reason", "multi", "c1_third", "c3_third", "shares", "pnl", "pnl_adj", "slip_bps", "signal_time", "entry_time"]
T[keep].to_parquet(O / "sk_lots.parquet")
out["lots"] = len(T); out["sessions"] = int(T.date.nunique()); out["setups"] = int(T.strategy.nunique())
out["arena"] = int((T.graveyard == 0).sum()); out["graveyard"] = int(T.graveyard.sum()); out["min_hm"] = int(T.hm.min())
# compare with the committed study table
Sx = pd.read_csv(RUN / "data/study_lots.csv.gz", dtype={"c3_third": str}, keep_default_na=False, na_values=[""])
m = T.merge(Sx, on=["acct", "id"], how="outer", suffixes=("", "_st"), indicator=True)
out["merge"] = m._merge.value_counts().to_dict()
b2 = m[m._merge == "both"]
d = (b2.r - b2.r_st).abs()
out["r_vs_study"] = dict(within_0p0005=float((d < 0.0005).mean()), n_diff=int((d >= 0.0005).sum()), mean_abs_on_diff=float(d[d >= 0.0005].mean()), max=float(d.max()),
                         diff_all_multi=bool(b2[d >= 0.0005].multi.all()), diff_dates_max=str(b2[d >= 0.0005].date.max()),
                         mean_signed_diff_skeptic_minus_study=float((b2.r - b2.r_st)[d >= 0.0005].mean()))
out["r_nometa_vs_study_max"] = float((b2.r_nometa - b2.r_st).abs().max())
out["r_gross_vs_study_max"] = float((b2.r_gross - b2.r_gross_st).abs().max())
for c in ("date", "hm", "strategy", "side_lbl", "graveyard", "tide3", "c1_third"):
    out["eq_" + c] = float((b2[c] == b2[c + "_st"]).mean())
out["eq_c3_third"] = float((b2.c3_third.fillna("") == b2.c3_third_st.fillna("")).mean())
# booked basis from 11-12: r must equal pnl_adj / risk exactly (journals not rewritten by the re-cost)
post = T[T.date >= "2026-11-12"]
out["post_1112_r_equals_booked"] = float(((post.r - post.r_booked).abs() < 1e-9).mean())
pre = T[T.date < "2026-11-12"]
out["pre_1112"] = dict(n=int(len(pre)), mean_lr8_minus_booked=float((pre.r - pre.r_booked).mean()), share_recosted=float(((pre.r - pre.r_booked).abs() > 1e-9).mean()))
out["no_quote"] = dict(n=int(T.spread_frac.isna().sum()), dates=T[T.spread_frac.isna()].date.tolist())
print(json.dumps(out, indent=1, default=str)); (O / "sk_build.json").write_text(json.dumps(out, indent=1, default=str))
