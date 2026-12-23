"""Skeptic check: at the k=8 rung, do setups the posterior rule kills earn worse forward Live R than
setups that reach the same rung and are kept? (Live run 1, LR8 after costs.) Educational only."""
import sys, json, random, numpy as np
sys.path.insert(0, ".")
from sim import *
END = "2026-12-21"
cfg = [c for c in CONFIGS if c["name"] == "SH-k8-post"][0]
# Use the P0 (actual) path: for each setup, the date of its 8th active session and the rule evaluated there.
rung = []
for s, g in tr.sort_values(["date"]).groupby("setup"):
    dd = g.groupby("date")["r"].agg(["sum", "size"]).reset_index()
    if len(dd) < 8: continue
    st = St(None)
    for i in range(8):
        st.days.append((float(dd["sum"].iat[i]), int(dd["size"].iat[i]))); st.n += int(dd["size"].iat[i]); st.tot += float(dd["sum"].iat[i]); st.act += 1
    x = stats(st); d8 = dd.date.iat[7]
    r, n = fwd(s, d8, END)
    rung.append(dict(setup=s, d8=d8, part=PART.get(s), kill=x["p"] < 0.20, fr=r, fn=n, lab=V.loc[s, "verdict"] if s in V.index else "NA"))
R = pd.DataFrame(rung)
out = {}
for nm, sub in [("test", R[R.part == "test"]), ("fit", R[R.part == "fit"]), ("all_d8_from_1202", R[R.d8 >= "2026-12-02"]), ("all_d8_before_1202", R[R.d8 < "2026-12-02"])]:
    o = {}
    for k in (True, False):
        g = sub[sub.kill == k]; gg = g[g.fn >= 5]
        o["killed" if k else "kept"] = dict(n=len(g), fwd_r=round(g.fr.sum(), 1), fwd_n=int(g.fn.sum()),
            per_trade=round(g.fr.sum() / max(1, g.fn.sum()), 4), per_setup_mean=round(float((gg.fr / gg.fn).mean()), 4) if len(gg) else None,
            n_bad=int((g.lab == "BAD").sum()), n_notbad=int(g.lab.isin(["UNDECIDED", "GOOD"]).sum()), n_good=int((g.lab == "GOOD").sum()))
    # permutation test on per-setup forward mean (setups with >=5 fwd trades)
    gg = sub[sub.fn >= 5].copy(); gg["m"] = gg.fr / gg.fn
    obs = gg[gg.kill].m.mean() - gg[~gg.kill].m.mean()
    rng = np.random.default_rng(1); lab = gg.kill.values; m = gg.m.values; c = 0
    for _ in range(5000):
        p = rng.permutation(lab); c += (m[p].mean() - m[~p].mean()) <= obs
    o["diff_per_setup_killed_minus_kept"] = round(float(obs), 4); o["perm_p_one_sided"] = round(c / 5000, 4); o["n_with5fwd"] = len(gg)
    out[nm] = o
print(json.dumps(out, indent=1))
json.dump(out, open("skill_rung8.json", "w"), indent=1)
