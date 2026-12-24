"""Labels read from the nightly SEATFILL notes only, written before opening t1_ledger or t3_supply.
Order H G A B C D E F. code: b1 share>1%, b2 setup>=10 signals >5%, b3 only <10 signals, P pass, N not audited;
second table = seats declared free after fills. Educational only - not financial advice."""
ACC = ["H","G","A","B","C","D","E","F"]
AUD = {
"2026-12-07": "b1 b3 b1 P b2 b2 P b2",
"2026-12-08": "b1 b3 b1 P b3 b2 b3 b3",
"2026-12-09": "b1 b2 b1 P b2 b1 b3 b2",
"2026-12-10": "b1 b2 P P b2 P b3 b2",
"2026-12-11": "b1 b3 P P b2 P b3 b2",
"2026-12-14": "b1 b3 P P P b2 b2 b2",
"2026-12-15": "b1 P P P P b2 b2 P",
"2026-12-16": "b1 P P P P P b2 P",
"2026-12-17": "N N P P P P b2 P",
"2026-12-18": "b1 P b3 P P P b2 P",
"2026-12-21": "b1 P b3 P P P b2 b2",
"2026-12-22": "b1 b3 b3 P P b2 b2 b2",
"2026-12-23": "b1 b2 P P P b2 b2 b2",
"2026-12-24": "P b2 P P b2 b2 P b2"}
FREE = {
"2026-12-07": [0]*8, "2026-12-08": [0]*8, "2026-12-09": [0]*8,
"2026-12-10": [0,0,9,0,0,8,0,0], "2026-12-11": [0,0,9,0,0,8,0,0],
"2026-12-14": [0,0,10,0,7,0,0,0], "2026-12-15": [0,12,8,0,3,0,0,6],
"2026-12-16": [0,12,8,0,3,4,0,6], "2026-12-17": [0,0,7,0,2,6,0,5],
"2026-12-18": [0,11,0,0,2,6,0,5], "2026-12-21": [0,7,0,1,0,3,0,0],
"2026-12-22": [0,0,0,1,1,0,0,0], "2026-12-23": [0,0,11,1,1,0,0,0],
"2026-12-24": [12,0,11,1,0,0,3,0]}
RESERVED = {("2026-12-15","G"),("2026-12-16","G")}
