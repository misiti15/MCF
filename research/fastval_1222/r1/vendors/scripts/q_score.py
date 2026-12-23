import json, os, sys
from q_common import *
which = sys.argv[1]
sec = json.load(open(os.path.join(B, "tools/replay_aslive_scores.json"))) if os.path.exists(os.path.join(B, "tools/replay_aslive_scores.json")) else None
# speed: replay ~ 643 s fixed + 27 s per setup per account-session (baseline); quotes: measured wall s per point x points per setup-session
fs = json.load(open(os.path.join(V, "fetch_stats.json")))
q_s_per_pt = (fs["seconds"] + fs["second_pass"]["seconds"]) / (fs["points"] + fs["second_pass"]["points"])
out = {}
for n in ["base", "Q1_k0", "Q1_fit", "Q2_k0", "Q2_fit"]:
    P = pd.read_parquet(os.path.join(B, "tools/replay_aslive_pred.parquet")) if n == "base" else pd.read_parquet(os.path.join(V, f"pred_{n}.parquet"))
    pts_per_ss = len(P) * 2 / max(1, P.groupby(["setup", "date"]).ngroups)  # ~2 quote lookups per trade
    for sc in ["all", "clean"]:
        # B4 seconds per setup-session: batched replay marginal 27 s (+ 643 s fixed per account-session spread over ~20 setups) + quotes
        sps = 27 + 643 / 20 + (0 if n == "base" else q_s_per_pt * pts_per_ss)
        m = SM.score(P, cover=cv, which=which, scope=sc, seconds_per_setup_session=sps)
        m.pop("per_setup", None)
        out[f"{n}/{sc}"] = m
        print(n, sc, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in m.items() if k in ("match", "extra", "r_bias", "r_bias_ci", "setup_pearson", "setup_sign_agree", "level_bias_trade_weighted", "bars")})
json.dump(out, open(os.path.join(V, f"scores_{which}.json"), "w"), indent=1, default=str)
