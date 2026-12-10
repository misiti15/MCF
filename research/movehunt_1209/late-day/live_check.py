"""Live capture check for the LATE-DAY finalists. (1) LIVE_OOS bars (2-year screen data on live dates 11-02..12-03) matched
to the Live Move Hunt catalogue (moves.csv, top-25 per side): a live move counts as caught if the rule fired on that
symbol-day, same side, at a bar between (decision - 15 min) and the move's extreme. (2) 12-04..12-09 (no bars): the
catalogue's own decision-time features for late (>= 14:00) moves, rule conditions that the catalogue carries only.
Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent
sys.argv = sys.argv[:1]
sys.path.insert(0, str(H)); import score_ld as S  # noqa  (loads D, cfgs)
M = pd.read_csv("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/mh/pack_src/moves_latest.csv")
M = M[M["rank"] <= 25].copy()
hm = lambda s: int(s.replace(":", ""))
M["dec"] = M.decision.map(hm); M["ext"] = M.extreme.map(hm)
def mm(t): return (t // 100) * 60 + t % 100
res = json.load(open(H / "results.json"))
C = {c["id"]: c for c in S.cfgs()}
for r in res["results"]:
    if r["cfg"] not in C:
        b = r["cfg"].replace("eods2", "eods1"); C[r["cfg"]] = dict(C[b], ex="eods2", id=r["cfg"])
out = {}
cov = M[(M.date >= "2026-11-02") & (M.date <= "2026-12-03")]
n_all = len(cov); n_late = int((cov.dec >= 1400).sum())
for st, cid in res["finalists"].items():
    c = C[cid]; s = c["side"]; W = S.D[(S.D.split == "LIVE_OOS") & S.D.tod.between(*c["win"])]
    if s == "short":
        W = W[W.shortable_etb]
    F = W[W.eval(c["q"]).fillna(False)]
    F = F.sort_values(["date", "symbol", "tod"]).drop_duplicates(["date", "symbol"])
    mv = cov[cov.side == s].merge(F[["date", "symbol", "tod"]], on=["date", "symbol"], how="inner")
    ok = mv[(mv.tod.map(mm) >= mv.dec.map(mm) - 15) & (mv.tod <= mv.ext)]
    out[st] = dict(cfg=cid, live_moves_covered=n_all, live_late_moves=n_late, fired_symbol_days=int(len(F)),
                   caught=int(len(ok)), caught_late=int((ok.dec >= 1400).sum()), lift_pp=round(100 * len(ok) / n_all, 2),
                   caught_list=ok[["date", "symbol", "side", "decision", "extreme", "move_atr", "tod"]].to_dict("records"))
# 12-04..12-09 late moves: approximate feature check
L = M[(M.date >= "2026-12-04") & (M.dec >= 1400)].copy()
L["fo_atr"] = L.fromOpen / L.atr_pct_d
approx = {}
for st, cid in res["finalists"].items():
    c = C[cid]; s = c["side"]; x = L[L.side == s]
    if st == "LD1":
        A = float(cid.split("-A")[1].split("-")[0]); Lf = float(cid.split("-L")[1].split("-")[0])
        hit = x[(x.fo_atr <= -A) & (x.dist_lod_atr >= Lf)]
    elif st in ("LD2", "LD4"):
        A = float(cid.split("-A")[1].split("-")[0])
        hit = x[(x.fo_atr >= A) & (x.dist_hod_atr <= 0.15)] if s == "long" else x[(x.fo_atr <= -A) & (x.dist_lod_atr <= 0.15)]
    else:
        hit = x[(x.gap <= -2) & (x.vwapDistPct >= 0)]
    approx[st] = dict(late_moves_side=int(len(x)), meet_partial_conditions=int(len(hit)), note="partial conditions only (no LOD age / 30-min turn / sector in moves.csv)",
                      list=hit[["date", "symbol", "decision", "move_atr", "fo_atr"]].round(2).to_dict("records"))
json.dump(dict(oos_bars=out, dec04_09_approx=approx), open(H / "live_check.json", "w"), indent=1, default=str)
print(json.dumps({k: {kk: v for kk, v in d.items() if kk != "caught_list"} for k, d in out.items()}, indent=1))
print(json.dumps({k: {kk: v for kk, v in d.items() if kk != "list"} for k, d in approx.items()}, indent=1))
