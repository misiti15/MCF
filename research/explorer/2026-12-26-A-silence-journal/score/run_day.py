"""A12 scorer: one account-day, cached mode, on a given checkout; closing sweep with the real code after the session. Session replay."""
import sys, os, json, time, shutil
S = '/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad'
sys.path.insert(0, '/home/user/mcf-research/research/explorer/2026-12-26-A-silence-journal/rig')
import rig
a, d, side, out = sys.argv[1:5]          # side: patched | run ; optional 5th: half (exchange close 13:00)
opt = sys.argv[5] if len(sys.argv) > 5 else ''; half = opt == 'half'
assert os.environ.get("PYTHONHASHSEED") == "0"
rig.use(f"{S}/{side}")
shutil.rmtree(out, ignore_errors=True)
if opt == "daily":                       # rig repair: the daily market column (disp_prev) was empty when the whole-day masks were built
    from pathlib import Path; import pandas as pd
    rig.CACHE = Path(S) / "score/cache"
    warm = rig.Cached.warm
    def warm2(self):
        r = self.r; keep = (r.index_priors, r._index_tries, dict(r.health))
        r._load_index_priors(pd.Timestamp(self.day).date())
        try:
            return warm(self)
        finally:
            r.index_priors, r._index_tries = keep[:2]; r.health.clear(); r.health.update(keep[2])
    rig.Cached.warm = warm2
def hook(r, client, **k):
    if side == "patched":
        r.silence.dir = out + "/sil"
    if half:
        real = client.get_clock
        import pandas as pd
        def get_clock():
            c = real(); n = pd.Timestamp(c.timestamp).tz_convert("America/New_York")
            e = n.normalize() + pd.Timedelta(hours=13)
            c.next_close = e.tz_convert("UTC").to_pydatetime(); c.is_open = c.is_open and n < e
            return c
        client.get_clock = get_clock
res = rig.run_day(a, d, "cached", hook=hook, out=out, siglog=True)
r = res["runner"]
x = {"tail": res["stats"]["log_tail"], "flatten": str(r.flatten), "setups": res["stats"]["setups"], "health": r.health.get("flatten_at")}
if side == "patched":
    s = r.silence
    before = json.dumps(rig.state(r), default=str)
    x["broken_before_finish"] = s.broken; x["save_error"] = s.save_error
    # time limit lifted (one process here, 4 helpers in the design): the limit belongs to B5, not to B2-B7
    x["path"] = s.finish(workers=0, budget_s=7200.0); x["sweep_s"] = s.sweep_s; x["broken"] = s.broken
    x["state_same_after_sweep"] = before == json.dumps(rig.state(r), default=str)
    x["polls"] = s.polls
    json.dump(s.lines, open(out + "/lines.json", "w"))
json.dump(x, open(out + "/extra.json", "w"), default=str)
print(a, d, side, "done", res["rig"]["session_s"], x.get("sweep_s"), flush=True)
os._exit(0)
