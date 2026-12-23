import json, os
from q_common import *
lv, pv = pairs("calibration")
risk = (lv.entry - lv.stop).abs(); s = lv.side
qa = np.array([q(a, t) for a, t in zip(lv.symbol, lv.entry_utc)]); qr = np.array([q(a, t) for a, t in zip(pv.symbol, pv.entry_utc)])
touch = lambda qq: np.where(s > 0, qq[:, 1], qq[:, 0]); mid = lambda qq: qq.mean(1)
# positive = source enters BETTER than live (optimistic), in R
f = lambda px: (-(px - lv.entry) * s / risk)
out = {"n_pairs": len(lv),
 "replay_entry_vs_live_R": f(pv.entry).mean(),
 "touch_at_live_time_vs_live_R": np.nanmean(f(touch(qa))), "mid_at_live_time_vs_live_R": np.nanmean(f(mid(qa))),
 "touch_at_replay_time_vs_live_R": np.nanmean(f(touch(qr))), "mid_at_replay_time_vs_live_R": np.nanmean(f(mid(qr))),
 "abs_err_R": {"replay": f(pv.entry).abs().median(), "touch_live_time": np.nanmedian(np.abs(f(touch(qa)))), "touch_replay_time": np.nanmedian(np.abs(f(touch(qr))))},
 "live_slip_vs_touch_bps_median": float(np.nanmedian((lv.entry - touch(qa)) * s / lv.entry * 1e4)),
 "replay_time_minus_live_time_s_median": float((pv.entry_utc - lv.entry_utc).dt.total_seconds().median()),
 "half_spread_R_median": float(np.nanmedian((qa[:, 1] - qa[:, 0]) / 2 / risk))}
# flatten: live exit vs NBBO at live exit time, and replay flatten exit vs live
fl = lv.exit_reason.astype(str).str.contains("flatten") & pv.exit_reason.astype(str).str.contains("flatten")
lf, pf = lv[fl], pv[fl]; rk = risk[fl]; sf = s[fl]
qx = np.array([q(a, t) for a, t in zip(lf.symbol, pd.to_datetime(lf.exit_time, utc=True))])
tx = np.where(sf > 0, qx[:, 0], qx[:, 1])  # sell long at bid, buy short at ask
g = lambda px: ((px - lf.exit) * sf / rk)  # + = better exit than live
delay = (pd.to_datetime(lf.exit_time, utc=True).dt.tz_convert(SM.NY) - pd.to_datetime(lf.date + " 15:55").dt.tz_localize(SM.NY)).dt.total_seconds()
out.update({"flatten_pairs": int(fl.sum()), "replay_flatten_exit_vs_live_R": g(pf.exit).mean(), "touch_at_live_flatten_vs_live_R": np.nanmean(g(tx)),
 "live_flatten_slip_vs_touch_bps_median": float(np.nanmedian((tx - lf.exit) * sf / lf.exit * 1e4)), "live_flatten_delay_s_median": float(delay[delay.between(0, 600)].median())})
print(json.dumps(out, indent=1, default=float)); json.dump(out, open(os.path.join(V, "q0_diag_calibration.json"), "w"), indent=1, default=float)
