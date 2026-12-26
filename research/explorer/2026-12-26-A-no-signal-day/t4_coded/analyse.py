"""Compare recompute with the Live journal rows (run 1) for the coded setups; writes setup_days.csv, name_diffs.csv, results.json."""
from t4_lib import *
J = pd.read_pickle(OUT / "coded_rows.pkl"); J = J[(J.run_id == 1) & (J.day >= "2026-12-02") & ~J.strategy.str.startswith("IDX")]
H = pd.concat([pd.read_pickle(f) for f in sorted(OUT.glob("hits-*.pkl"))]); done = sorted(f.name[5:15] for f in OUT.glob("hits-*.pkl"))
sd, nd = [], []
for a, names in CODED.items():
    for n in names:
        for d in done:
            if not account_cfg(a, d)["strategies"][n].get("enabled"): continue
            h = H[(H.setup == n) & (H.date == d)]; mi = h[h["pass"] == "minute"].drop_duplicates("symbol").set_index("symbol"); po = h[h["pass"] == "polls"].drop_duplicates("symbol").set_index("symbol")
            l = J[(J.strategy == n) & (J.day == d) & (J.acc == a)].drop_duplicates("symbol").set_index("symbol"); L, M, Q = set(l.index), set(mi.index), set(po.index)
            sd.append(dict(setup=n, account=a, date=d, live=len(L), minute=len(M), polls=len(Q), live_and_minute=len(L & M), live_and_polls=len(L & Q), side_same=sum(l.side[s] == mi.side[s] for s in L & M)))
            for s in sorted(L | M | Q):
                if not (s in L and s in M and s in Q): nd.append(dict(setup=n, date=d, symbol=s, live=f"{l.ts[s][11:19]} {l.reason[s][:45]}" if s in L else "", minute=f"{mi.when[s] // 60:02d}:{mi.when[s] % 60:02d} bar {mi.bar[s]} {mi.kind[s]}" if s in M else "", polls=f"{po.when[s]} bar {po.bar[s]} {po.kind[s]}" if s in Q else ""))
t = pd.DataFrame(sd); q = pd.DataFrame(nd); t.to_csv("setup_days.csv", index=False); q.to_csv("name_diffs.csv", index=False)
act, sil = t[t.live > 0], t[t.live == 0]; one = act[act.live == 1]
def line(g): return pd.Series(dict(active_days=len(g), day_found=(g.minute > 0).sum(), names=g.live.sum(), found_minute=g.live_and_minute.sum(), found_polls=g.live_and_polls.sum(), recompute_names=g.minute.sum(), poll_names=g.polls.sum(), one_name_days=(g.live == 1).sum(), one_found=((g.live == 1) & (g.live_and_minute == 1)).sum()))
c = act.groupby("setup").apply(line); print(c.to_string()); print("ALL", line(act).to_dict()); print("days", len(done)); print("SILENT"); print(sil.to_string()); print(q.to_string())
json.dump(dict(days=len(done), all=line(act).astype(int).to_dict(), per_setup={k: v.astype(int).to_dict() for k, v in c.iterrows()}, silent=sil.to_dict("records")), open("calibration.json", "w"), indent=1, default=int)
# trace: was there any poll whose last completed minute was the deciding bar? (all recompute-only names, silent days included)
acc = {n: a for a, L in CODED.items() for n in L}; tr = []
for r in q[(q.live == "") & (q.minute != "")].itertuples():
    P_ = polls(acc[r.setup], r.date); bar = r.minute.split()[2]; at = [p for p in P_ if p["lm"].replace(":", "") == bar]; after = next((p for p in P_ if p["lm"].replace(":", "") > bar), None); first = P_[0]["lm"].replace(":", "")
    tr.append(dict(setup=r.setup, date=r.date, symbol=r.symbol, deciding_bar=bar, poll_on_it=len(at) > 0, name_late_in_it=any(r.symbol in L for p in at for L in p["late"].values()), first_poll_lm=first, next_poll=f"{after['t']} (lm {after['lm']})" if after else "", silent_day=bool(((sil.setup == r.setup) & (sil.date == r.date)).any()),
                   cause="M2 before the first poll" if bar < first else "M2 no poll on the deciding minute" if not at else "M1 name late" if any(r.symbol in L for p in at for L in p["late"].values()) else "poll landed: see notes"))
tr = pd.DataFrame(tr); tr.to_csv("trace_not_journaled.csv", index=False); print(tr.to_string()); print(tr.groupby(["setup", "cause"]).size())
g = tr[tr.setup.str.startswith("BEG-GNG")]; print("GNG fires", t[t.setup.str.startswith("BEG-GNG")][["live", "minute"]].sum().to_dict())
pl = []
for d in done:
    lm = {hm(p["lm"]) for p in polls("explore1", d)}; w = set(range(20, 90)); pl.append((d, len(w & lm), sorted(collections_mod[0] for collections_mod in __import__("collections").Counter((m % 5) for m in w - lm).most_common(1))))
print("explore1 minutes 09:50-10:59 polled of 70 (and the most often lost minute, mod 5):", pl)
