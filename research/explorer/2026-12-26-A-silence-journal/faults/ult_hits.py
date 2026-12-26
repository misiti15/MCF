"""Fault 10, expected count: every mask hit of ULT-09 on in-window 5-minute bars of its eligible names (offline recompute, unpatched code)."""
import json, os, sys
os.environ["MCF_HALT_FILE"] = "/nonexistent/halt.json"
sys.path.insert(0, "/home/user/mcf-research/research/explorer/2026-12-26-A-silence-journal/rig")
import rig
rig.use("/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad/run")
import numpy as np, pandas as pd
D = os.path.dirname(os.path.abspath(__file__))
names = open(D + "/names.txt").read().split()
box = {}
res = rig.run_day("explore1", "2026-12-07", "exact", names=names, until="09:32", hook=lambda r, feed, **k: box.update(f=feed), siglog=True)
r = res["runner"]
end = pd.Timestamp("2026-12-07 15:55", tz="America/New_York")
bars = {s: b[b.index < end] for s, b in box["f"].bars.items()}
st = next(s for s in r.strategies if s.name.startswith("ULT-09"))
real, hits = st.mod.mask, []
for c in r._contexts(bars, end.date()):
    if c.avg_dollar_volume < st.min_adv:
        continue
    def m(f, c=c):
        x = real(f); t = f["tod"].to_numpy()
        hits.extend((c.symbol, int(a)) for a in t[np.asarray(x) & (t >= 1030) & (t <= 1500)])
        return x
    st.mod.mask = m
    st.generate(c)
    st.mod.mask = real
hits = sorted(set(hits), key=lambda z: (z[1], z[0]))
json.dump(hits, open(D + "/ult_hits.json", "w")); print(len(hits), hits)
os._exit(0)
