"""KH-02 skeptic: halt census from 1-minute bar gaps. A "halt-like gap" = a run of >= 5 consecutive minutes with
no bar, between 09:50 and 15:30, in a symbol-session whose other minutes have a bar >= 97% of the time (so the
gap is not just thin / odd-lot-only trading). Counts only; no forward outcome. Educational only - not financial advice."""
from skeptic_costs_lib import *
news = pd.read_parquet(f"{S}/news_all.parquet")
news["et"] = news.created_at.dt.tz_convert("America/New_York")
news["m"] = news.et.dt.hour * 60 + news.et.dt.minute - 570
ses = pd.read_csv(f"{S}/sessions.csv"); ses = ses[ses.scored]
rows = []
for r in ses.itertuples():
    z = np.load(f"{S}/bars/{r.session}.npz", allow_pickle=False)
    syms = z["syms"].astype(str); pres = ~np.isnan(z["C"])
    nd = news[(news.et_date == r.session)]
    for i in np.flatnonzero(pres.sum(axis=1) >= 350):
        miss = np.flatnonzero(~pres[i, 20:360]) + 20
        if len(miss) < 5:
            continue
        # runs
        brk = np.flatnonzero(np.diff(miss) != 1)
        starts = np.r_[miss[0], miss[brk + 1]]; ends = np.r_[miss[brk], miss[-1]]
        for a, b in zip(starts, ends):
            L = b - a + 1
            if L >= 5 and (pres[i].sum() / (390 - L)) >= 0.97:
                it = nd[nd.symbol == syms[i]]
                near = it[(it.m >= a - 40) & (it.m <= b + 40)]
                rows.append(dict(session=r.session, split=r.split, symbol=syms[i], start=int(a), len=int(L),
                                 items_day=len(it), items_near=len(near),
                                 near_stamps=",".join(str(int(x)) for x in near.m.tolist()[:5]),
                                 jump_bp=float(abs(np.log(z["O"][i, b + 1] / z["C"][i, a - 1])) * 1e4) if b + 1 < 390 and pres[i, a - 1] and pres[i, b + 1] else np.nan))
h = pd.DataFrame(rows)
h.to_csv("../skeptic_costs/halt_census.csv", index=False)
print(h.groupby("split").agg(n=("symbol", "size"), sessions=("session", "nunique"), with_item_day=("items_day", lambda x: (x > 0).sum()),
                             with_item_near=("items_near", lambda x: (x > 0).sum()), med_len=("len", "median"), med_jump=("jump_bp", "median")))
print(h[h.items_near > 0].to_string())
