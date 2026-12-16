import sys, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
W = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/tod1216work"
OUT = sys.argv[1]
SURF, INK, INK2, BLUE, ORANGE, RED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#2a78d6", "#eb6834", "#e34948", "#e4e3df"
plt.rcParams.update({"figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF, "font.size": 13,
                     "axes.edgecolor": INK2, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": 0.8, "axes.titlesize": 15, "axes.titlecolor": INK, "axes.titleweight": "bold"})
FOOT = "Educational only — not financial advice"
def finish(fig, name, src):
    fig.text(0.01, 0.01, src, color=INK2, fontsize=11, ha="left")
    fig.text(0.99, 0.01, FOOT, color=INK2, fontsize=11, ha="right")
    fig.savefig(f"{OUT}/{name}", dpi=100); plt.close(fig)

# ---- chart 0: candidates' early dip
p = pd.read_csv(f"{W}/p0_paths.csv"); parts = pd.read_csv(f"{W}/p0_parts.csv")
fig, ax = plt.subplots(1, 2, figsize=(20, 8.5), gridspec_kw={"width_ratios": [1.15, 1]})
fig.subplots_adjust(left=0.05, right=0.98, top=0.86, bottom=0.12, wspace=0.28)
fig.suptitle("Why the top-10 candidates dip early (11 sessions, 12-02 to 12-16)", x=0.01, ha="left", fontsize=19, fontweight="bold", color=INK)
times = sorted(p.time.unique()); x = np.arange(len(times))
mt = p.pivot(index="time", columns="date", values="mtm_r"); cl = p.pivot(index="time", columns="date", values="closed_r")
for d in mt.columns:
    ax[0].plot(x, mt[d].values, color=BLUE, lw=1, alpha=0.25)
ax[0].plot(x, mt.mean(1).values, color=BLUE, lw=2.5, label="Open + closed R (marked to market), average day")
ax[0].plot(x, cl.mean(1).values, color=ORANGE, lw=2.5, label="Closed R only (what the booked total shows), average day")
ax[0].axhline(0, color=INK2, lw=1)
tk = [i for i, t in enumerate(times) if t.endswith(":00") or t == "09:30"]
ax[0].set_xticks(tk); ax[0].set_xticklabels([times[i] for i in tk])
ax[0].set_ylabel("Group R after costs"); ax[0].set_title("Intraday path, 5-minute steps (thin lines = single days)", loc="left")
ax[0].legend(frameon=False, loc="upper left")
cols = [("market", "Market direction (SPY × book beta)", BLUE), ("stop_exits_at_low", "Stop / −2R latch exits at the low", RED),
        ("costs", "Costs of lots already open", INK2), ("clustered_entries", "Clustered entries (busiest 15 min)", ORANGE),
        ("rest", "Stock-specific moves (rest)", "#b9b7b0")]
pp = parts[parts.trough_r < -0.3].sort_values("date").copy()
pp["rest"] = pp.shorts_stock_specific + pp.longs_stock_specific
y = np.arange(len(pp))
left_neg = np.zeros(len(pp)); left_pos = np.zeros(len(pp))
for k, lab, c in cols:
    v = pp[k].values
    st = np.where(v < 0, left_neg, left_pos)
    ax[1].barh(y, v, left=st, color=c, edgecolor=SURF, linewidth=2, height=0.7, label=lab)
    left_neg += np.where(v < 0, v, 0); left_pos += np.where(v >= 0, v, 0)
for i, (_, r) in enumerate(pp.iterrows()):
    ax[1].text(min(left_neg[i], 0) - 0.3, i, f"{r.trough_r:+.1f}R at {r.trough_time}", va="center", ha="right", color=INK, fontsize=11)
ax[1].set_yticks(y); ax[1].set_yticklabels(pp.date.str[5:]); ax[1].invert_yaxis(); ax[1].axvline(0, color=INK2, lw=1)
ax[1].set_xlim(left_neg.min() - 6, max(left_pos.max(), 1) + 1)
tot = parts.trough_r.sum()
ax[1].set_title(f"Open-to-early-low split per day (sum {tot:.1f}R: market {parts.market.sum():.1f}, stops {parts.stop_exits_at_low.sum():.1f})", loc="left", fontsize=14)
ax[1].set_xlabel("R after costs, 09:30 to the day's low before 13:00   (worst day 12-15 = {:.0%} of the summed dips)".format(parts.trough_r.min() / tot))
ax[1].legend(frameon=False, loc="upper left", fontsize=10.5, ncol=3, bbox_to_anchor=(-0.05, -0.12))
fig.subplots_adjust(bottom=0.25)
finish(fig, "tod0_candidates_early_dip.png", "Live lots (run 1, LR8 R after costs) + Alpaca 1-minute marks; matches the poll-log marks exactly on 4 checked snapshots")

# ---- chart 1: per-setup time of day
B = pd.read_csv(f"{W}/p1_setup_bucket.csv")
fig, ax = plt.subplots(1, 2, figsize=(20, 8.5)); fig.subplots_adjust(left=0.06, right=0.98, top=0.84, bottom=0.14, wspace=0.25)
fig.suptitle("Is the same setup worse at midday? A little, pooled — but no single setup shows it clearly yet", x=0.01, ha="left", fontsize=19, fontweight="bold", color=INK)
order = ["open-10:30", "10:30-12:30", "12:30-close"]
book, same = [], []
for b in order:
    z = B[(B.bucket == b)].dropna(subset=["rest_avg"])
    book.append((z.avg_r * z.n).sum() / z.n.sum()); same.append((z.rest_avg * z.n).sum() / z.n.sum())
xx = np.arange(3); w = 0.36
ax[0].bar(xx - w / 2 - 0.01, book, w, color=BLUE, label="Trades in this window")
ax[0].bar(xx + w / 2 + 0.01, same, w, color=ORANGE, label="Same setups, their other windows")
for i in range(3):
    ax[0].text(i - w / 2, book[i] - 0.006, f"{book[i]:+.3f}", ha="center", va="top", color=INK, fontsize=11)
    ax[0].text(i + w / 2, same[i] - 0.006, f"{same[i]:+.3f}", ha="center", va="top", color=INK, fontsize=11)
ax[0].set_xticks(xx); ax[0].set_xticklabels(order); ax[0].axhline(0, color=INK2, lw=1); ax[0].set_ylabel("Avg R per trade after costs")
ax[0].set_title("Same setups, inside vs outside each window (10-06..12-16)\nmidday gap −0.038R/trade, day t −1.36; since ARENA 12-02: −0.18R, day t −3.3 (one setup = 45%)", loc="left", fontsize=13); ax[0].legend(frameon=False, loc="lower right")
ax[0].set_ylim(min(book + same) - 0.04, 0.02)
mid = B[B.bucket == "10:30-12:30"].dropna(subset=["vs_rest_day_t"])
bins = np.arange(-3.5, 3.6, 0.5)
ax[1].hist(mid.vs_rest_day_t, bins=bins, color=BLUE, edgecolor=SURF, linewidth=2)
ax[1].axvline(-1.5, color=RED, lw=2, ls="--"); ax[1].axvline(1.5, color=INK2, lw=1.5, ls="--")
nlo = (mid.vs_rest_day_t <= -1.5).sum(); nhi = (mid.vs_rest_day_t >= 1.5).sum()
ax[1].text(-3.4, ax[1].get_ylim()[1] * 0.97, f"{nlo} setups worse at midday (t ≤ −1.5)\n~{0.067*len(mid):.0f} expected by chance alone;\nnone passes the 15-day / 30-trade bar", ha="left", va="top", color=INK, fontsize=11, bbox=dict(fc=SURF, ec="none"))
ax[1].text(1.55, ax[1].get_ylim()[1] * 0.92, f"{nhi} better at midday", ha="left", va="top", color=INK, fontsize=11)
ax[1].set_xlabel("Day-clustered t: midday day-mean R vs the same setup's other hours"); ax[1].set_ylabel("Setups")
ax[1].set_title(f"Within-setup midday test ({len(mid)} setups with midday trades)", loc="left", fontsize=14)
finish(fig, "tod1_per_setup_time_of_day.png", "Live lots, non-Graveyard accounts, run 1, LR8 R after costs; ARENA rules from 12-02 (−2R per-setup stop everywhere)")

# ---- chart 2: 2-year vs live per bucket
R = pd.read_csv(f"{W}/p2_2y_bucket.csv")
R = R[R.live_n > 0].copy()
R["lab"] = R.setup.str.slice(0, 34) + "  " + R.bucket
R = R.sort_values("bt2y_avg")
fig, ax = plt.subplots(figsize=(20, 8.5)); fig.subplots_adjust(left=0.33, right=0.97, top=0.84, bottom=0.14)
fig.suptitle("2-year backtest vs live, by time window (10 Workbench parents with stored 2-year trade lists)", x=0.01, ha="left", fontsize=19, fontweight="bold", color=INK)
y = np.arange(len(R))
for i, (_, r) in enumerate(R.iterrows()):
    ax.plot([r.bt2y_avg, r.live_avg], [i, i], color=GRID, lw=2, zorder=1)
ax.scatter(R.bt2y_avg, y, s=110, color=BLUE, edgecolor=SURF, linewidth=2, zorder=3, label="2-year backtest avg R")
ax.scatter(R.live_avg, y, s=110, color=ORANGE, edgecolor=SURF, linewidth=2, zorder=3, label="Live avg R")
for i, (_, r) in enumerate(R.iterrows()):
    ax.text(max(r.bt2y_avg, r.live_avg) + 0.03, i, f"n 2y {int(r.bt2y_n)} / live {int(r.live_n)}", va="center", color=INK2, fontsize=10.5)
ax.set_yticks(y); ax.set_yticklabels(R.lab, fontsize=11); ax.axvline(0, color=INK2, lw=1); ax.set_xlim(-0.5, 1.0)
ax.set_xlabel("Avg R per trade after costs"); ax.legend(frameon=False, loc="lower right")
ax.set_title("Only 2 of these setups trade in more than one window; in both, 2-year midday ≈ their other hours", loc="left", fontsize=14)
finish(fig, "tod2_two_year_vs_live.png", "2-year backtest = lab frames + 1-minute walk (Workbench scorer WB-TOP25-1216, read only), locked block 2024-11-01..2025-02-28 excluded; live = LR8")

# ---- chart 3: let it ride
P = pd.read_csv(f"{W}/p3_setup.csv")
P = P[(P.days >= 15) & (P.n >= 30)].sort_values("ride_delta_avg").reset_index(drop=True)
fig, ax = plt.subplots(figsize=(20, 8.5)); fig.subplots_adjust(left=0.06, right=0.98, top=0.84, bottom=0.14)
fig.suptitle("Letting trades ride to 15:55 (stop kept, no target, no time exit): no book-wide edge", x=0.01, ha="left", fontsize=19, fontweight="bold", color=INK)
edge = (P.ride_day_t >= 1.5) & (P.ride_delta_wo_best_day > 0)
cols_ = np.where(P.ride_delta_avg >= 0, BLUE, RED)
ax.bar(P.index, P.ride_delta_avg, color=cols_, edgecolor=SURF, linewidth=1, width=0.9)
lines = []
for k, (i, r) in enumerate(P[edge].sort_values("ride_day_t", ascending=False).iterrows(), 1):
    ax.text(i, r.ride_delta_avg + 0.008, str(k), ha="center", va="bottom", fontsize=11, color=INK, fontweight="bold")
    lines.append(f"{k}. {r.setup[:34]}: {r.ride_delta_avg:+.3f}R/trade, day t {r.ride_day_t:+.1f}, w/o best day {r.ride_delta_wo_best_day:+.3f}, best day {r.ride_best_day_share:.0%}")
ax.text(0.01, 0.97, "Setups with a ride edge (day t >= +1.5, w/o best day > 0):\n" + "\n".join(lines), transform=ax.transAxes, va="top", ha="left", fontsize=10.5, color=INK)
nz = int((P.ride_delta_avg == 0).sum())
ax.text(P.index[(P.ride_delta_avg == 0)].values.mean() if nz else 0, -0.03, f"{nz} setups already hold to the close\n(no target, no time exit): no change", ha="center", va="top", fontsize=10.5, color=INK2)
ax.axhline(0, color=INK2, lw=1); ax.set_xticks([]); ax.set_xlabel(f"{len(P)} setups with >= 15 active days and >= 30 trades, sorted")
ax.set_ylabel("Ride minus actual exits, R per trade")
ax.set_title(f"Book-wide −0.004R per trade (−86R on 22,932 trades, day t −0.85); {int(edge.sum())} setups pass day t ≥ +1.5 with w/o-best-day > 0, fit→check picks net −6R", loc="left", fontsize=13.5)
finish(fig, "tod3_let_it_ride.png", "Live entries re-run in the Backtester exit engine (mcf.backtest.engine.simulate, bt costs) on Alpaca 1-minute bars, paired with the engine's replay of the actual exits")
