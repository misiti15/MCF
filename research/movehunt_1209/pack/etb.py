"""ETB rate per symbol from the live universe.csv snapshots on the data branches (shortable & easy_to_borrow)."""
import io, subprocess, pandas as pd
R = "/home/user/MCF"
def git(*a): return subprocess.run(["git", "-C", R, *a], capture_output=True, text=True).stdout
snaps = []
for br in ("mcf-data", "mcf-data-testing", "mcf-data-testing2"):
    for h in git("log", "--format=%H", f"origin/{br}", "--", "universe.csv").split():
        try: snaps.append(pd.read_csv(io.StringIO(git("show", f"{h}:universe.csv")), usecols=["symbol", "shortable", "easy_to_borrow", "built_at"]))
        except Exception: pass
U = pd.concat(snaps).drop_duplicates(["symbol", "built_at"])
U["ok"] = (U.shortable.astype(str).str.lower().eq("true") & U.easy_to_borrow.astype(str).str.lower().eq("true")).astype(float)
g = U.groupby("symbol").ok.agg(["mean", "size"]).rename(columns={"mean": "etb_rate", "size": "etb_snaps"})
g.to_csv("etb_rate.csv")
print(len(snaps), "snapshots", U.built_at.min(), U.built_at.max(), len(g), "symbols")
