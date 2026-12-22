"""Build SETUPS.md, setups.csv, results/all_results.csv and charts/*.png from the scored summaries."""
import os, re, json, inspect, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import setups, setups2, setups3, meta
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
R = f"{BASE}/results"; C = f"{BASE}/charts"; os.makedirs(C, exist_ok=True)
BLUE, ORANGE, GRAY, INK, INK2 = "#257de0", "#f47230", "#9c9c9c", "#191919", "#666666"
DT = "/home/user/outsider_data/trades"

def name_of(k):
    return re.sub(r"^[srt]\d+b?_", "", k).replace("_", " ").replace("xs", "cross-section").replace("vwap", "VWAP").replace("orb", "ORB") \
        .replace("letf", "LETF").replace("fomc", "FOMC").replace("eod", "end-of-day").replace("hod", "high-of-day").replace("lod", "low-of-day") \
        .replace("rsi2", "RSI(2)").replace("bb", "Bollinger").replace("ibs", "IBS").replace("etf", "ETF").replace("vxx", "VXX").replace("uvxy", "UVXY") \
        .replace("iwm spy", "IWM/SPY").replace("qqq", "QQQ").replace("moc", "MOC").replace("tom", "turn-of-month").replace("20d", "20-day").capitalize()

def main():
    S = pd.concat([pd.read_csv(f"{R}/summary_setups{x}.csv").assign(round=r) for x, r in [("", 1), ("2", 2), ("3", 3)]], ignore_index=True)
    grids = {**setups.GRID, **setups2.GRID, **setups3.GRID}
    rows = []
    for _, r in S.iterrows():
        fn, cfgs = grids[r.setup]; fam, side, mech, cond, src = meta.META[r.setup]
        doc = re.sub(r"\s+", " ", inspect.getdoc(fn) or "")
        if r.setup == "r10b_sell_on_gap": doc = "Mirror of r10 (short=True): " + doc
        rows.append(dict(id=r.setup, name=name_of(r.setup), round=r["round"], family=fam, side=side, rules=doc, mechanism=mech,
                         expected_conditions=cond, sources="; ".join(meta.SRC[s] for s in src), configs_tried=len(cfgs),
                         all_configs=json.dumps(cfgs), selected_config=r.config, verdict=r.verdict,
                         **{c: r[c] for c in S.columns if c.startswith(("fit_", "chk_"))}))
    T = pd.DataFrame(rows)
    T["derived_after_check"] = T.id.isin(["t07_event_gap_failure", "t10_event_gap_vwap_pullback", "t12_event_gap_long_only"])
    T.to_csv(f"{BASE}/setups.csv", index=False, float_format="%.4f")
    T.to_csv(f"{R}/all_results.csv", index=False, float_format="%.4f")

    # ---------------- SETUPS.md
    L = ["# SETUPS — 84 intraday setups (outsider study, 2026-12-22)", "", "Educational only — not financial advice.", "",
         "Rounds: **1** = 51 setups designed first (time-of-day, ORB, VWAP, gaps, cross-section, lead-lag, calendar, technical);",
         "**2** = 21 setups built from the outside-source scout results; **3** = 12 'large-move event' setups after rounds 1–2 showed",
         "costs eat small edges (t07/t10/t12 designed after s51's check result — not independent). All rules were pre-registered",
         "(PREREG.md) before scoring. Times are ET; minute m = minutes after 09:30. Entries are at the next 1-min bar's OPEN after the",
         "signal bar closes. Default universe for stock setups: 159 fixed names (see PREREG) filtered to prior close >= $5 and",
         "20-day average dollar volume >= $20M ('liquid'). ATR = 14-day ATR from RTH bars, known at the open. relvol = cumulative",
         "volume so far / its 20-day average at the same minute. Costs in every number (PREREG.md). Results: FIT 2021-01..2024-10,",
         "CHECK 2025-03..2026-12 (scored once). bp = basis points of price per trade after costs.", "",
         "## Overview (sorted by check-period day-clustered t)", "",
         "| # | Setup | Round | Family | Side | Configs | Check trades | Check avg bp | Check avg R | Win % | Day t | w/o best day bp | Best-day share | Verdict |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    T2 = T.sort_values("chk_day_t", ascending=False, na_position="last").reset_index(drop=True)
    f = lambda x, p=1: "" if pd.isna(x) else f"{x:.{p}f}"
    for i, r in T2.iterrows():
        L.append(f"| {i+1} | `{r.id}` {r['name']} | {r['round']} | {r.family} | {r.side} | {r.configs_tried} | {int(r.chk_trades) if pd.notna(r.chk_trades) else 0} | "
                 f"{f(r.chk_avg_bp)} | {f(r.chk_avg_R, 3)} | {f(100*r.chk_win, 0)} | {f(r.chk_day_t, 2)} | {f(r.chk_avg_bp_wo_best_day)} | "
                 f"{f(r.chk_best_day_share, 2) if pd.notna(r.chk_best_day_share) and 0 <= r.chk_best_day_share <= 1 else ('>1' if pd.notna(r.chk_best_day_share) else 'n/a (total<=0)')} | {r.verdict}{' (derived after check)' if r.derived_after_check else ''} |")
    L += ["", "Best-day share '>1' means the best day is larger than the whole (small positive) total.", "", "## Setup cards", ""]
    for _, r in T.iterrows():
        L += [f"### `{r.id}` — {r['name']}", "",
              f"- **Round / family / side:** {r['round']} / {r.family} / {r.side}",
              f"- **Rules:** {r.rules}",
              f"- **Mechanism (why it should work):** {r.mechanism}",
              f"- **Expected conditions:** {r.expected_conditions}",
              f"- **Sources:** {r.sources}",
              f"- **Configs tried:** {r.configs_tried} `{r.all_configs}` → selected on fit: `{r.selected_config}`",
              f"- **Fit:** {int(r.fit_trades) if pd.notna(r.fit_trades) else 0} trades, {f(r.fit_avg_bp)} bp/trade, day t {f(r.fit_day_t, 2)}",
              f"- **Check:** {int(r.chk_trades) if pd.notna(r.chk_trades) else 0} trades, {f(r.chk_avg_bp)} bp/trade ({f(r.chk_avg_R, 3)} R), win {f(100*r.chk_win, 0)}%, "
              f"w/o best day {f(r.chk_avg_bp_wo_best_day)} bp, day t {f(r.chk_day_t, 2)} (day-sum t {f(r.chk_day_sum_t, 2)}); SPY up/flat/down days: "
              f"{f(r.chk_up_bp)} / {f(r.chk_flat_bp)} / {f(r.chk_down_bp)} bp (n {f(r.chk_up_n,0)}/{f(r.chk_flat_n,0)}/{f(r.chk_down_n,0)})",
              f"- **Verdict:** {r.verdict}{' — derived after seeing s51 check (not independent)' if r.derived_after_check else ''}", ""]
    open(f"{BASE}/SETUPS.md", "w").write("\n".join(L))
    charts(T)
    print("setups:", len(T), T.verdict.value_counts().to_dict(), "check avg>0:", int((T.chk_avg_bp > 0).sum()), "check day t>0:", int((T.chk_day_t > 0).sum()))

def style(ax):
    for s in ["top", "right"]: ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]: ax.spines[s].set_color("#cccccc")
    ax.tick_params(colors=INK2, labelsize=8); ax.grid(axis="y", color="#eeeeee", lw=0.8); ax.set_axisbelow(True)

def charts(T):
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK, "axes.labelcolor": INK2})
    # 1) check-period day t for all 84 setups
    d = T.sort_values("chk_day_t").dropna(subset=["chk_day_t"])
    fig, ax = plt.subplots(figsize=(9, 13), dpi=150)
    col = [BLUE if v == "PASS" else (ORANGE if v == "PROMISING" else GRAY) for v in d.verdict]
    ax.barh(range(len(d)), d.chk_day_t, color=col, height=0.7)
    ax.set_yticks(range(len(d))); ax.set_yticklabels([i for i in d.id], fontsize=6.5, color=INK2)
    for x in (-2, 2): ax.axvline(x, color="#bbbbbb", lw=0.8, ls="--")
    ax.axvline(0, color=INK2, lw=0.8); style(ax); ax.grid(axis="x", color="#eeeeee"); ax.grid(axis="y", visible=False)
    ax.set_xlabel("Check period (2025-03 → 2026-12) day-clustered t-stat, after costs")
    vc = T.verdict.value_counts()
    ax.set_title(f"84 intraday setups on the untouched check period (2025-03 → 2026-12), costs in:\n"
                 f"{vc.get('PASS', 0)} PASS (blue), {vc.get('PROMISING', 0)} PROMISING (orange), the rest fail. Dashed lines = t of ±2;\n"
                 "by pure chance ~2 of 84 would clear +2. (r09's +4.3 is a per-day-mean artifact: its daily P&L t is −3.7)", fontsize=9.5, loc="left")
    fig.tight_layout(); fig.savefig(f"{C}/01_check_t_all_setups.png"); plt.close(fig)
    # 2) fit vs check avg bp
    fig, ax = plt.subplots(figsize=(7, 6), dpi=150)
    d = T.dropna(subset=["fit_avg_bp", "chk_avg_bp"]); clip = lambda x: np.clip(x, -60, 160)
    ax.scatter(clip(d.fit_avg_bp), clip(d.chk_avg_bp), s=30, color=GRAY, edgecolor="white", lw=1, zorder=2)
    for k in ["s51_earnings_gap_drift", "s37_pre_holiday"]:
        r = d[d.id == k].iloc[0]; ax.scatter(clip(r.fit_avg_bp), clip(r.chk_avg_bp), s=60, color=BLUE, edgecolor="white", lw=1.5, zorder=3)
        ax.annotate(k, (clip(r.fit_avg_bp), clip(r.chk_avg_bp)), xytext=(6, -10), textcoords="offset points", fontsize=8, color=INK)
    ax.axhline(0, color=INK2, lw=0.8); ax.axvline(0, color=INK2, lw=0.8); style(ax)
    rho = d[["fit_avg_bp", "chk_avg_bp"]].corr(method="spearman").iloc[0, 1]
    ax.set_xlabel("Fit period avg net bp per trade (2021-01 → 2024-10)"); ax.set_ylabel("Check period avg net bp per trade")
    ax.set_title(f"Fit results barely predict check results (Spearman rho = {rho:.2f}, n = {len(d)})\nValues clipped to [-60, 160] bp", fontsize=10, loc="left")
    fig.tight_layout(); fig.savefig(f"{C}/02_fit_vs_check.png"); plt.close(fig)
    # 3) s51 cumulative net (per trade, bp) fit + check
    tr = pd.read_parquet(f"{DT}/s51_earnings_gap_drift.parquet").sort_values(["date", "entry_min"])
    fig, ax = plt.subplots(figsize=(9, 4.5), dpi=150)
    for per, colr, a, b in [("Fit", GRAY, "2021-01-01", "2024-10-31"), ("Check", BLUE, "2025-03-01", "2026-12-31")]:
        x = tr[(tr.date >= a) & (tr.date <= b)]
        ax.plot(x.date, (x.net * 1e4).cumsum(), color=colr, lw=2, label=f"{per}: {len(x)} trades, {x.net.mean()*1e4:.0f} bp avg")
    ax.axhline(0, color=INK2, lw=0.8); style(ax); ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.set_ylabel("Cumulative net bp (sum of per-trade returns)")
    v = T.set_index("id").loc["s51_earnings_gap_drift"]
    ax.set_title(f"s51 earnings-type gap drift ({v.verdict}): equal weight per trade, costs in; locked block 2024-11 → 2025-02 left out.\n"
                 f"Check: {int(v.chk_trades)} trades, day t {v.chk_day_t:.2f}, best day = {100*v.chk_best_day_share:.0f}% of the total. Fit profit came from one AMC day.", fontsize=9.5, loc="left")
    fig.tight_layout(); fig.savefig(f"{C}/03_s51_cumulative.png"); plt.close(fig)
    # 4) time-of-day map fit vs check (equal-weight all symbols, gross)
    m = pd.read_csv(f"{R}/map_time_of_day.csv"); m = m[m.slot != "overnight"]
    agg = m.groupby(["slot", "period"]).mean_bp.mean().unstack()
    fig, ax = plt.subplots(figsize=(9, 4), dpi=150); x = np.arange(len(agg))
    ax.bar(x - 0.2, agg["fit"], width=0.38, color=GRAY, label="Fit 2021-24"); ax.bar(x + 0.2, agg["check"], width=0.38, color=BLUE, label="Check 2025-26")
    ax.set_xticks(x); ax.set_xticklabels(agg.index, fontsize=8); ax.axhline(0, color=INK2, lw=0.8); style(ax)
    ax.axhspan(-4, 4, color="#f47230", alpha=0.08, lw=0); ax.text(len(agg) - 0.5, 3.4, "typical round-trip cost ≈ ±4 bp", ha="right", fontsize=7.5, color=INK2)
    ax.legend(frameon=False, fontsize=8); ax.set_ylabel("Avg gross return in the half hour (bp)")
    ax.set_title("Time-of-day map, all 159 symbols equal-weighted: half-hour drifts are ~1 bp and flip sign\nbetween periods — far below trading costs", fontsize=10, loc="left")
    fig.tight_layout(); fig.savefig(f"{C}/04_time_of_day_map.png"); plt.close(fig)

if __name__ == "__main__":
    main()
