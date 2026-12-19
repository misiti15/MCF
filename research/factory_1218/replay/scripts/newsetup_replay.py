"""Never-live replay of brand-new setups with the existing Session replay engine (mcf.replay.harness.run_session +
livecal params_v2): for one session, today's Setup Generator account config with every account setup OFF and only the
listed candidate setups ON (their current strategies: blocks, i.e. the version that later went live). No new simulator.
Usage: python newsetup_replay.py <day> <setups.json> <out_dir>   (run with cwd = code checkout)
Educational only - not financial advice."""
import json, sys, os, time
from pathlib import Path
import pandas as pd
from mcf.replay import harness, livecal
day, sfile, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
acct = os.environ.get('NS_ACCOUNT', 'gen')
o = out / day
if (o / 'stats.json').exists():
    sys.exit(0)
blocks = json.load(open(sfile))[day]          # {setup: block}
cfg = harness.account_config(acct)
for k in cfg['strategies']:
    cfg['strategies'][k] = {**(cfg['strategies'][k] or {}), 'enabled': False}
for n, b in blocks.items():
    cfg = harness.add_setup(cfg, n, block=b)
# setups evaluated side by side: no cross-setup account halt / SHOCK-V (one setup's losses must not cut another's
# session); the per-setup -2R latch, burst brake, cost filter, caps and fills stay as in live
cfg['account']['max_daily_loss_r'] = 1e9
cfg.setdefault('risk', {}).setdefault('shock_v', {})['enabled'] = False
branch = harness.data_branch(acct)
t = time.time()
bars, priors, notes = harness.session_inputs(cfg, day, universe='live', branch=branch)
params = livecal.load_params('research/replay_cal/params_v2.json')
hook = livecal.Calibrator(params, branch, day)
short = livecal.shortable_for(params, branch, day)
res = harness.run_session(cfg, day, bars, priors, fills='costs', limit_fill='through', check=0, log=lambda m: None,
                          hook=hook, shortable=short)
res['stats']['inputs'] = notes
res['stats']['setups_n'] = len(blocks)
harness.write(res, o)
print(day, len(blocks), 'setups', len(res['trades']), 'trades', round(time.time() - t), 's', flush=True)
import resource
print('maxrss_mb', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, flush=True)
