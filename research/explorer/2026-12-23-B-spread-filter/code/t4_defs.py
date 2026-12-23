"""B3 Task 4c: plain-English definitions of the frozen finalists, and two consistency checks. Educational only - not financial advice.
t4_defs.py <score dir> <results dir>"""
import sys; from t4_common import *
OUT = Path(sys.argv[2]); T = pd.read_csv(OUT / "finalists_frozen.csv"); T = T[T.id.str.startswith("F")]
X = {"t1s1": "target +1R, stop 1R", "t05s1": "target +0.5R, stop 1R"}
D = {"F01": "09:50-10:30, QQQ down more than 0.6% since its open: SHORT a choppy, quiet stock (volume under about half of normal) in which buying has just jumped versus the bars before. Fading a small bounce in a falling market.",
"F02": "14:00-15:00, QQQ down more than 0.6%: BUY a stock making a new low of the day on a down bar. Buying the late washout.",
"F03": "10:30-12:00, over 60% of stocks above VWAP: BUY a stock well above yesterday's high (0.65 daily ATR or more) and still near its day high, when it dips to the bottom of its last-hour band.",
"F04": "09:50-11:00, QQQ up since its open: BUY a quiet stock up 0.35% or more in 15 minutes while its fast RSI(7) is still 37 or lower. Turn up after a dip in an up market.",
"F05": "14:00-15:00, under 35% of stocks above their open: BUY a stock that broke above its opening range earlier, has fallen back below that range high, and is still dropping.",
"F06": "14:00-15:00, SPY down more than 0.25%: BUY a stock at a 20-bar low with RSI above its own low, no new day high for 44+ bars, volume 1.5 times normal or more.",
"F07": "09:50-10:30, under 40% of stocks above VWAP: SHORT a stock that broke below its opening range and has moved back above the range low in a near-straight line. Fading the failed breakdown's bounce.",
"F08": "11:00-13:00, over 50% of stocks above their open: BUY a stock going sideways over 30 minutes after one unusually wide bar (2 times normal or more) that leaves it down on the last 15 minutes.",
"F09": "14:00-15:00, QQQ down more than 0.6%: BUY a stock near the bottom of its last-hour band, with net selling, whose range today is under 61% of yesterday's.",
"F10": "14:00-15:00, SPY down more than 0.5%: SHORT a stock in a short-term uptrend with strong buying in the last 15 minutes. Fading strength in a weak market."}
T["definition"] = [f"{D[i]} First qualifying 5-minute bar per stock per day, average daily dollar volume at least ${json.loads(c)['min_adv']/1e6:.0f}M, {X[json.loads(c)['geom']]}, 1R = a quarter of the daily ATR, flat 15:55." for i, c in zip(T.id, T.canon)] if (json := __import__("json")) else 0
T[["id", "definition", "canon"]].to_csv(OUT / "finalists_definitions.csv", index=False)
# check 1: same finalists under relative.py's tie handling of R6 (percent ranks)
z, o, days, specs = load(sys.argv[1]); m = days <= "2025-12-31"; np.seterr(all="ignore"); import warnings; warnings.filterwarnings("ignore")
fs = day_stats(z["N"][:, o[m]], z["S"][:, o[m]]); nf = m.sum(); b = np.flatnonzero((fs.n >= 60) & (fs.days >= 20) & (fs.n / nf >= 1) & (fs.n / nf <= 40) & (fs.avg > 0))
c = np.array([specs[i][1]["side"] + ("c" if specs[i][4] in ("t05s1", "t1s1", "t05s05") else "o") + next(q[1] for q in specs[i][1]["conds"] if q[0] in CONTEXT) for i in b])
q = fs.iloc[b]; r = pd.DataFrame({"a": q["share"], "b": -q["eff"], "c": -q["eq"]}).groupby(c).rank(pct=True).mean(axis=1); r = r.groupby(c).rank(pct=True); alt = q[r <= 1 / 3 + 1e-9].sort_values("eq_t", ascending=False).index[:10]
print("R6 alt n", int((r <= 1 / 3 + 1e-9).sum()), "same ten:", list(alt) == T.spec.tolist())
# check 2: best day of each finalist by block
t = pd.read_pickle(Path(sys.argv[1]).parent / "t4/trades.pkl"); t["b"] = np.where(t.date <= "2025-12-31", "FIT", "VALID"); g = t.groupby(["id", "b", "date"]).r.agg(["sum", "size"]).reset_index()
print(g.loc[g.groupby(["id", "b"])["sum"].idxmax()].pivot(index="id", columns="b", values=["date", "sum", "size"]).to_string())
