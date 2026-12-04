"""Round 5 lane membership, fixed by PREREG.md (pushed before scoring). Lane 2's 12 = the WB-TOP30 parents with >= 300
as-is 2Y bench trades and as-is 2Y gross avg R > 0, ranked by gross avg R w/o best day (rule in PREREG section 3; the
ranking uses only the published as-is bench, research/workbench scored parents, never a restructured number).
Educational only - not financial advice."""
LANE_T = [
    "GEN-261023-06-RSI7le38-Ret15mge0p54-EMAdiffge0p29-LAM-SPYltm0p25-t1s05-short",
    "GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long",
    "GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long",
    "NM-ETF-late-dip-di-long",
    "NM-RWN5-ns3-mon-weakrs-short-WB3",
]
# as-is 2Y gross avg R w/o best day (n): 0.1449 (762), 0.1335 (458), 0.1317 (967), 0.1206 (754), 0.1170 (1460),
# 0.0997 (454), 0.0880 (5631), 0.0844 (401), 0.0764 (1005), 0.0752 (3147), 0.0724 (851), 0.0562 (2506)
LANE2 = [
    "ST4-emadn-long-am-t1s05-FD",
    "NM-ETF-late-dip-di-long",
    "GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long",
    "GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long",
    "GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long",
    "GEN-261021-04-NewHOD-PDHdistlem0p65-LAM-QQQltm0p6-hold-short",
    "GEN-261029-01-ORBfailUp-RSI14le41-ADX7le29-LAM-QQQgt0p3-hold-long",
    "NM-RWN4-ns2-spyup05-notfri-short",
    "GEN-261026-03-NewLOD-Flow3lem0p37-FromOpenATRlem0p78-LUNCH-BRopgt0p5-holdtr-short",
    "GEN-261023-07-RSIslopege9p1-BarRngATRge0p087-VWAPcrossesge8-LUNCH-BRvwgt0p7-hold-long",
    "GEN-261027-03-NewLOD-DayPosle0p19-SMA20dlem0p59-LAM-SPYgt0p5-hold-long",
    "GEN-261125-10-ORBfailUp-VWAPatrge0p25-PM-QQQgt0p3-holdtr-long",
]
BOOK = ["L3-gap-slope-fromopen-FD", "RW3-gapdn-rsi5pop-flowsell-short-FD", "RW5-heat30-flowsell-rsi5pop-gapdn-short-FD"]


def restructure(p, st):
    """PREREG section 3: stop at 2x the parent's risk distance, no target, no trail, flat 15:55."""
    if st["struct"]:
        return {"parent": p, "stop_scale": 2.0, "geom_up": float("nan"), "trail": None}
    return {"parent": p, "r_frac": 0.5, "geom": "hold", "trail": None}
