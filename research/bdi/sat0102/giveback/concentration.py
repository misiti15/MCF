"""BDI sat 0102 (descriptive, 0 configs): on the week's real give-back account-days (intraday peak >= +5R), how concentrated
was the open book at the peak? Per account-day: open lots at the peak, the biggest setup's lots / share of open R, its
exit style (hold / holdtr / target), and what that setup's lots open at the peak gave back by their booked exit.
Source: Live (journals run 1, LR8 cost basis via out/trades_*.parquet from week.py) + the runner's per-poll marks.
Usage: python concentration.py <git dir with the data branches>. Educational only - not financial advice."""
import gzip, json, subprocess, sys
from pathlib import Path
import pandas as pd
DR = sys.argv[1]; HERE = Path(__file__).resolve().parent; OUT = HERE.parent / "out"
AC = {"primary": ("Testing H", "mcf-data"), "testing": ("Testing G", "mcf-data-testing"), "testing2": ("Testing A", "mcf-data-testing2"),
      "explore1": ("Testing B", "mcf-data-explore1"), "livelab": ("Testing C", "mcf-data-livelab"), "testingd": ("Testing D", "mcf-data-testingd"),
      "testinge": ("Testing E", "mcf-data-testinge"), "testingf": ("Testing F", "mcf-data-testingf"), "gen": ("Setup Generator", "mcf-data-gen")}
NM = {v[0]: (k, v[1]) for k, v in AC.items()}
git = lambda *a: subprocess.run(["git", "-C", DR, *a], capture_output=True).stdout
G = pd.read_csv(OUT / "giveback_week.csv", dtype={"day": str}); G = G[(G.peak >= 5) & (G.acct != "Graveyard")]
S = pd.read_csv(OUT / "giveback_setups.csv", dtype={"day": str})
rows = []
for r in G.itertuples():
    a, br = NM[r.acct]; d = "2026-" + r.day; best = None
    for n in sorted(git("ls-tree", "-r", "--name-only", f"origin/{br}", f"polls/{d}/").decode().split()):
        for line in gzip.decompress(git("show", f"origin/{br}:{n}")).decode().splitlines():
            try:
                j = json.loads(line); m = j.get("mtm")
            except Exception:
                continue
            if m and "rr" in m and j["t"] >= "09:30" and (best is None or m["rr"] + m["ur"] > best[0]):
                best = (m["rr"] + m["ur"], j["t"], m["pos"], m["rr"], m["ur"])
    pos = pd.DataFrame([(p[1], p[2], p[5]) for p in best[2]], columns=["stg", "side", "ur"])
    by = pos.groupby("stg").agg(lots=("ur", "size"), ur=("ur", "sum")).sort_values("lots", ascending=False)
    top = by.index[0]; sw = S[(S.acct == r.acct) & (S.day == r.day) & (S.strategy == top)].open_win.sum()
    style = "holdtr" if "-holdtr-" in top else "hold" if "-hold-" in top else "target/FD"
    rows.append(dict(acct=r.acct, day=r.day, peak=r.peak, peak_t=r.peak_t, close=r.close, giveback=r.giveback, closed_at_peak=round(best[3], 1), open_at_peak=round(best[4], 1),
                     open_lots=len(pos), short_share=round((pos.side < 0).mean(), 2), setups_open=len(by), top_setup=top[:44], top_style=style, top_lots=int(by.lots.iloc[0]),
                     top_lot_share=round(by.lots.iloc[0] / len(pos), 2), top_open_R=round(by.ur.iloc[0], 1), top_gave_back=round(sw, 1)))
R = pd.DataFrame(rows).sort_values("giveback", ascending=False); R.to_csv(HERE / "concentration.csv", index=False)
pd.set_option("display.width", 320); pd.set_option("display.max_columns", 40)
big = R[R.top_lots >= 40]
txt = ("Real give-back account-days (peak >= +5R), A-H + Gen, 12-28..12-31 (Live, LR8 basis)\n" + R.to_string(index=False) +
       f"\n\n{len(R)} account-days, give-back {R.giveback.sum():.1f}R; closed red {int((R.close < 0).sum())}; top setup's lots open at the peak gave back {-R.top_gave_back.sum():.1f}R "
       f"({-R.top_gave_back.sum() / R.giveback.sum():.0%} of it)\naccount-days where ONE setup held >= 40 open lots at the peak: {len(big)}, give-back {big.giveback.sum():.1f}R, "
       f"of which that setup {-big.top_gave_back.sum():.1f}R\n\nEducational only - not financial advice.\n")
(HERE / "concentration_out.txt").write_text(txt); print(txt)
