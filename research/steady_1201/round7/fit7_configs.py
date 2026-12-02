"""ROUND 7 registered configurations (frozen before CHECK / T2 are built; PREREG.md). FIT walk-forward OOF numbers
that led to each choice are in out/wf_fit.csv and out/explore_fit.txt. Book: round-4 balanced daily-rank book (K/2
longs + K/2 shorts per day, split over the decision times), 0.05R cost gate, hold to ~15:55, stop = stop/10 x ATR20.
mode M = market entry at the next minute's open, LIVE-L cost (primary); LR8 + quoted spread reported as secondary.
Educational only - not financial advice."""
CUM_BEFORE = 3068981          # cumulative configurations before this round (round 4 report)

# fold-stable distilled features: selected in >= 4 of the 5 FIT folds by SPARSE10 (out/fold_selections.json)
SPARSE5 = ["hu_pressure", "m1_clv", "m5_body", "m5_clv", "m5_ret1"]

CONFIGS = {
    "R7A_HGB_all_ctx": dict(kind="hgb", fs=None, ctx=True, K=10, times=None, mode="M", stop="05"),
    "R7B_HGB_fs100_ctx_3t": dict(kind="hgb", fs=100, ctx=True, K=6, times=[0, 2, 4], mode="M", stop="05"),
    "R7C_HGB_LIB_3t": dict(kind="hgb", fs=None, ctx=False, grp="LIB", K=6, times=[0, 2, 4], mode="M", stop="05"),
    "R7D_HGB_fs40_ctx_1030": dict(kind="hgb", fs=40, ctx=True, K=10, times=[1], mode="M", stop="10"),
    "R7E_SPARSE5_logit": dict(kind="logit", fixed=SPARSE5, ctx=False, K=10, times=None, mode="M", stop="05"),
}

# diagnostic group models (IC only, no book, no pass / fail)
GROUP_MODELS = {f"GRP_{g}": dict(kind="hgb", fs=None, ctx=False, grp=g) for g in ("LIB", "XA", "MCF")}
GROUP_MODELS.update({f"SUB_{s}": dict(kind="hgb" if s in ("hunch", "setups") else "ridge", fs=None, ctx=False, sub=s)
                     for s in ("hunch", "turns", "setups", "c20/top30", "k6", "compass x beta")})
