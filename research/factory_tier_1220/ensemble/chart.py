import pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, ast
R = pd.read_csv('RESULTS_test_all.csv'); R = R[R.W == 33]
order = ['B1_record_so_far','B2_most_common_tier','B3_c3bar2_shrunk','b1_shrink','b2_replay_anchor','b3_trend','b4_ml','b5_peer','b6_bands','E1','E2']
lab = {'B1_record_so_far':'Record so far (bar)','B2_most_common_tier':'Call everything REMOVE (bar)','B3_c3bar2_shrunk':"Today's shrunk score (bar)",
 'b1_shrink':'b1 backtest prior + shrink','b2_replay_anchor':'b2 replay-anchored','b3_trend':'b3 early trend','b4_ml':'b4 machine learning',
 'b5_peer':'b5 nearest peers','b6_bands':'b6 simple bands','E1':'E1 ensemble (majority)','E2':'E2 ensemble (any dissent)'}
fig, axes = plt.subplots(1, 2, figsize=(11, 5.6), sharey=True); fig.patch.set_facecolor('#ffffff')
for ax, k in zip(axes, (15, 20)):
    for i, m in enumerate(order):
        r = R[(R.model == m) & (R.k == k)].iloc[0]; lo, hi = ast.literal_eval(r.hit_rate_exact_ci)
        c = '#f47230' if m == 'B1_record_so_far' else ('#666666' if m.startswith('B') else '#257de0')
        y = len(order) - 1 - i
        ax.plot([lo*100, hi*100], [y, y], color=c, lw=2, solid_capstyle='round')
        ax.plot(r.hit_rate*100, y, 'o', ms=9, color=c, mec='#ffffff', mew=2)
        ax.text(104, y, f"{int(r.hits)}/{int(r.n)}", va='center', fontsize=9, color='#191919')
    ax.axvline(96, color='#191919', ls='--', lw=1); ax.text(95, -0.9, "96% target", ha="right", fontsize=9, color='#191919')
    ax.set_xlim(0, 112); ax.set_ylim(-1.4, len(order)-0.5); ax.set_title(f"Call at live session {k}, checked on sessions {k+1}-33", fontsize=10, color="#191919", pad=8)
    ax.set_xlabel('Calls right on TEST (%), dot = result, line = 95% range', fontsize=9, color='#666666')
    ax.grid(axis='x', color='#e5e5e5'); [ax.spines[s].set_visible(False) for s in ('top','right','left')]; ax.tick_params(colors='#666666', length=0)
axes[0].set_yticks(range(len(order))); axes[0].set_yticklabels([lab[m] for m in order][::-1], fontsize=9, color='#191919')
fig.suptitle('Early call (REMOVE / CONTINUE / LEVERAGE) vs what the setup did next - 6 TEST setups\nOrange = record so far, gray = other simple bars, blue = new methods. Educational only - not financial advice.', fontsize=10, color="#191919")
fig.tight_layout(); fig.savefig('tier_hit_test.png', dpi=130)
