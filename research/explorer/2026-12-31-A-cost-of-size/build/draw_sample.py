"""A21 cost of size: draw the fixed sample (AMENDMENTS 5, seed 2112) from _scratch/live.pkl and write sample.csv + population.csv.
Must be run (and its files written) before the first data request. No scoring.  usage: python3 build/draw_sample.py
Educational only - not financial advice."""
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.abspath(HERE + "/..")
t = pd.read_pickle(TOP + "/_scratch/live.pkl")
for k in ("signal_time", "entry_time", "exit_time"):
    t[k] = pd.to_datetime(t[k], utc=True, format="mixed")
t = t.sort_values(["acct", "id"]).reset_index(drop=True)          # (data branch name, journal id)
t["is_stop"] = (t.exit_reason == "stop") & ~t.multi_part            # single-part stop exits

# same symbol, same order direction, same clock minute, all 9 accounts (sampled or not), AMENDMENTS 9
em = t.signal_time.dt.floor("min"); t["agg_entry"] = t.groupby([t.symbol, t.side, em]).shares.transform("sum")
s = t[t.exit_reason == "stop"]; xm = s.exit_time.dt.floor("min")
t["agg_stop"] = s.groupby([s.symbol, s.side, xm]).shares.transform("sum")

rng = np.random.default_rng(2112); picks = []; pop = {}
setups = sorted(t.setup.unique())
for leg, n_of in (("entry", lambda N: min(N, max(20, -(-N // 10)))),          # max(20, ceil(0.10 N))
                  ("stop", lambda N: min(N, max(2, -(-22 * N // 100))))):     # max(2, ceil(0.22 N))
    for su in setups:
        g = t[(t.setup == su) & (t.is_stop if leg == "stop" else True)]
        N = len(g); pop.setdefault(su, {})[leg] = (N, 0)
        if N == 0: continue
        n = n_of(N); ix = rng.choice(N, n, replace=False); pop[su][leg] = (N, n)
        d = g.iloc[np.sort(ix)].copy(); d["leg"] = leg; d["N"] = N; d["n"] = n; picks.append(d)
S = pd.concat(picks, ignore_index=True)
perm = rng.permutation(len(S)); order = np.empty(len(S), int); order[perm] = np.arange(len(S)); S["order"] = order
ent = S.leg == "entry"
S["o"] = np.where(ent, S.side, -S.side)
S["clock"] = np.where(ent, S.signal_time, S.exit_time); S["clock_kind"] = np.where(ent, "signal_time", "exit_time (t0 set by the trigger rule at pull time)")
S["agg_shares"] = np.where(ent, S.agg_entry, S.agg_stop).astype(int)
S["weight"] = S.N / S.n
iso = lambda c: pd.to_datetime(c, utc=True).dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
for k in ("clock", "signal_time", "entry_time", "exit_time"): S[k] = iso(S[k])
S["stop_tight"] = S.stop_tight.astype(int)
cols = ["order", "acct", "account", "id", "setup", "symbol", "side", "leg", "o", "date", "clock", "clock_kind", "shares", "entry", "stop",
        "exit", "risk_ps", "exit_reason", "signal_time", "entry_time", "exit_time", "stop_tight", "agg_shares", "N", "n", "weight"]
S = S.sort_values("order")[cols]
assert not S.duplicated(["acct", "id", "leg"]).any() and (S.risk_ps > 0).all() and (S.shares > 0).all()
S.to_csv(TOP + "/sample.csv", index=False, float_format="%.10g")
P = pd.DataFrame({"lots": t.groupby("setup").size(), "accounts": t.groupby("setup").account.agg(lambda x: " ".join(sorted(set(x)))),
                  "sessions": t.groupby("setup").date.nunique(), "stop_exits_all": t[t.exit_reason == "stop"].groupby("setup").size(),
                  "stop_exits": t[t.is_stop].groupby("setup").size()}).fillna(0)
P["n_entry"] = [pop[s]["entry"][1] for s in P.index]; P["n_stop"] = [pop[s]["stop"][1] for s in P.index]
P["w_entry"] = P.lots / P.n_entry; P["w_stop"] = (P.stop_exits / P.n_stop).where(P.n_stop > 0)
P["carry_list"] = (P.n_entry >= 20).astype(int)
for k in ("lots", "stop_exits_all", "stop_exits"): P[k] = P[k].astype(int)
P.index.name = "setup"; P.to_csv(TOP + "/population.csv", float_format="%.6g")
ne, ns = int(ent.sum()), int((~ent).sum()); w = S.weight
ess = lambda x: x.sum() ** 2 / (x ** 2).sum()
print(f"population: lots {len(t)}, single-part stop exits {int(t.is_stop.sum())}, setups {len(setups)}, setups with a stop {int((P.stop_exits > 0).sum())}")
print(f"sample: entries {ne}, stops {ns}, events {len(S)}, setups with >= 20 entries {int(P.carry_list.sum())}"
      f" ({P.lots[P.carry_list == 1].sum() / len(t):.1%} of lots)")
print(f"equal-weight-equivalent: entries {ess(w[ent]):.0f}, stops {ess(w[~ent]):.0f}; weights sum to {w[ent].sum():.0f} / {w[~ent].sum():.0f}")
print("sample by date:"); print(S.groupby(["date", "leg"]).size().unstack(fill_value=0).to_string())
print("symbols", S.symbol.nunique(), "| first 5 in pull order:"); print(S.head(5)[["order", "acct", "id", "symbol", "leg", "clock"]].to_string(index=False))
