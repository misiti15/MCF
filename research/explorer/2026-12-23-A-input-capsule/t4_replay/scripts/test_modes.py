"""Functional check of the lag plug-in and quote modes on one CAL setup-session (no scoring). Educational only."""
import json, os, subprocess, sys
S = "/tmp/claude-0/-home-user-MCF/eb9fdbf1-da90-55f4-a89d-075c91a83b7d/scratchpad/eng"
open(f"{S}/lagdemo.py", "w").write("def f(c):\n    assert c['own'] is not None and (c['symbol'], c['side']) in c['own'], c\n    return 5.0 + 2 * c['own'].index((c['symbol'], c['side']))\n")
for tag, env in (("const51", {"KA_LAG": "const:51"}), ("plug", {"KA_LAG": f"{S}/lagdemo.py:f", "KA_OWN": f"{S}/runs/fv_K0"}), ("leak", {"KA_QUOTES": "leak"}), ("leak_sip", {"KA_QUOTES": "leak_sip", "KA_LAG": "const:51"}), ("famhide", {"KA_BOOK": "family"})):
    c = f"import engine as E; E.load_sip(); s=E.run_one('RW3-gapdn-rsi5pop-flowsell-short-FD','primary','2026-12-17','{S}/runs/modes_{tag}'); import json; print(json.dumps(s['ka_quotes']), s['live_cal']); print(json.load(open('{S}/runs/modes_{tag}/primary/2026-12-17/RW3-gapdn-rsi5pop-flowsell-short-FD.quotes.json'))[:4])"
    r = subprocess.run([sys.executable, "-W", "ignore", "-c", c], capture_output=True, text=True, env={**os.environ, "KA_ROOT": f"{S}/roots/fv", **env}); print(tag, r.stdout, r.stderr[-800:])
