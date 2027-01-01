# Educational only — not financial advice
"""KH-10 leak skeptic, step 0: re-download the 1-minute Live session bar packs of the 40 scored sessions
(16 DEV + 24 HOLDOUT; public GitHub release assets, GET only; no Alpaca, no MarcoFlow) into scratch.
Never a session after 2026-12-23, never the locked block.  Research only."""
import json, os, subprocess, sys
import pandas as pd

SCR = "/home/user/kh10-scratch"
RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
st = pd.read_csv(os.path.join(RUN, "build", "sessions.csv"))
ses = sorted(st[st.block10.isin(["dev", "holdout"]) & st.good].session.astype(str))
assert len(ses) == 40 and ses[0] == "2026-10-20" and ses[-1] == "2026-12-23"
assets = json.load(open(os.path.join(SCR, "meta", "assets.json")))
n = 0
for s in ses:
    tag, name = f"bars-{s[:7]}", f"1min-{s}.parquet"
    dest = os.path.join(SCR, "skl", "raw", name)
    if os.path.exists(dest) and os.path.getsize(dest) == assets[tag][name]:
        continue
    r = subprocess.run(["curl", "-sSL", "--fail", "--retry", "5", "--retry-delay", "3", "-o", dest + ".tmp",
                        f"https://github.com/misiti15/mcf/releases/download/{tag}/{name}"], capture_output=True, text=True)
    assert r.returncode == 0 and os.path.getsize(dest + ".tmp") == assets[tag][name], (s, r.stderr[:200])
    os.replace(dest + ".tmp", dest)
    n += 1
    print(s, "ok", flush=True)
print("downloaded", n, "of", len(ses))
