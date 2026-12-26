"""Before scoring: does a name's trigger still exist in the bars the runner keeps after the hole? Unpatched code, 5 names."""
import os, sys
os.environ["MCF_HALT_FILE"] = "/nonexistent/halt.json"
sys.path.insert(0, "/home/user/mcf-research/research/explorer/2026-12-26-A-silence-journal/rig")
import rig
rig.use("/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad/run")
import pandas as pd
"""args: until, then SYM:SEAT:HH:MM-HH:MM... (first and last bar taken away)"""
until, Q = sys.argv[1], [x.split("|") for x in sys.argv[2:]]
H = {s: pd.date_range(f"2026-12-07 {a}", f"2026-12-07 {b}", freq="1min", tz="America/New_York") for s, _, a, b in Q}
for hole in (False, True):
    def hook(r, **k):
        g = r.fetch
        r.fetch = lambda now: {s: (b[~b.index.isin(H[s])] if s in H and hole else b) for s, b in g(now).items()}
    res = rig.run_day("explore1", "2026-12-07", "exact", names=[*H, "SPY", "QQQ", "IWM", "DIA"], until=until, hook=hook, siglog=True)
    sig = res["signals"]
    for s, seat, a, b in Q:
        print("hole " if hole else "clean", s, a, b, {k[2]: v for k, v in res["siglog"].items() if seat in k[0] and k[1] == s},
              "rows", list(sig[(sig.symbol == s) & sig.strategy.str.contains(seat)].ts.str[11:16]), "minutes printed", len(res["runner"].bars[s]), flush=True)
os._exit(0)
