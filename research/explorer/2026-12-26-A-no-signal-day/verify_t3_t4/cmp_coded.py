"""Verifier: own coded recompute against the Live journal rows and the poll logs. Educational only."""
from gates import *; import gzip; from pop import d as POP
H = pd.concat([pd.read_pickle(W / f"coded-{d}.pkl") for d in DAYS]); J = pd.read_csv("/home/user/rs/research/explorer/2026-12-24-A-seat-use/data/signals_arena.csv.gz", keep_default_na=False); J = J[(J.date >= DAYS[0]) & J.setup.isin(H.setup.unique())]; key = ["setup", "date", "symbol"]
SD = POP[(POP.type != "lab") & ~POP.setup.str.startswith("IDX")]; print("coded seated", (POP.type != "lab").sum(), "silent", (POP[POP.type != "lab"].nosig).sum(), "non-IDX silent", SD.nosig.sum()); ac = SD.groupby("setup").account.unique().map(list).to_dict()
J = J[[a in ac[s] for a, s in zip(J.account, J.setup)]]; l = set(map(tuple, J[key].to_numpy())); h = set(map(tuple, H[key].to_numpy())); print("Live names", len(l), "found", len(l & h), "recomputed", len(h), "without Live row", len(h - l)); print("Live not found", sorted(l - h))
da = {(r.setup, r.date) for r in SD.itertuples() if not r.nosig}; dl = {(s, d) for s, d, _ in l}; dh = {(s, d) for s, d, _ in h}; print("active days", len(da), "with rows", len(dl), "found", len(dl & dh)); one = [k for k in dl if sum(x[:2] == k for x in l) == 1]; print("one-name days", len(one), sum((*k, next(x[2] for x in l if x[:2] == k)) in h for k in one))
print(pd.DataFrame([(s, sum(x[0] == s for x in l), sum(x[0] == s for x in l & h), sum(x[0] == s for x in h)) for s in ac], columns=["setup", "live", "found", "mine"]).to_string())
def polls(a, d):
    r = []
    for f in (S / f"polls/{a}/polls/{d}").glob("*.jsonl.gz"): r += [json.loads(i) for i in gzip.open(f, "rt")]
    return sorted(r, key=lambda x: x["t"])
C = {}; T = []
for r in H.itertuples():
    if (r.setup, r.date, r.symbol) in l: continue
    k = (r.account, r.date); C.setdefault(k, polls(*k)); L = [int(p["lm"][:2]) * 60 + int(p["lm"][-2:]) - 570 for p in C[k]]; T.append((r.setup, r.date, r.symbol, f"{(570 + r.bar) // 60:02d}:{(570 + r.bar) % 60:02d}", r.x, "before first poll" if r.bar < min(L) else "poll on it" if r.bar in L else "no poll", next((p["t"] for p, q in zip(C[k], L) if q > r.bar), ""), (r.setup, r.date) not in da))
T = pd.DataFrame(T, columns=["setup", "date", "symbol", "bar", "x", "why", "next_poll", "silent"]); print(T.sort_values(["setup", "date"]).to_string()); print(T.why.value_counts().to_dict())
mt = {(q.setup, q.date, q.symbol) for q in pd.read_csv(Path(__file__).parent.parent / "t4_coded/trace_not_journaled.csv").itertuples()}; me = set(zip(T.setup, T.date, T.symbol)); print("T4 list not mine", mt - me, "mine not T4", me - mt)
print({d: len({int(p["lm"][:2]) * 60 + int(p["lm"][-2:]) for p in polls("explore1", d)} & set(range(590, 660))) for d in DAYS}); T.to_csv(Path(__file__).parent / "coded_not_journaled.csv", index=False)
