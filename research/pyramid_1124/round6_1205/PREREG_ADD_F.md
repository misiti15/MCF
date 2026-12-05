# Round 6 census — ADD-F (intraday "personality" family), pre-registered 2026-12-05 ~03:00 ET before it is scored
Educational only — not financial advice. Written after the 2024-26 check of family X (X1a FIT -0.570 / CHECK -0.226;
X1b FIT -0.471 / CHECK +0.036; X1c/X1d negative) -> family X dead.

Mechanism: stocks differ in whether their morning move persists or reverses into the close (holder base / liquidity
provision / news flow); estimate each stock's personality on its own PRIOR 60 sessions and trade with it at 10:30.
New column: pcorr60 = correlation over the prior 60 sessions (min 40) between the open->10:30 and 10:30->15:55 returns
(1-minute cache, point-in-time, shift 1).
| id | side | window | conditions | geom |
|---|---|---|---|---|
| P1 PERSMOM-L | long | 10:30 | pcorr60 >= 0.2, fromOpen_atr >= 0.5 | hold |
| P2 PERSMOM-S | short | 10:30 | pcorr60 >= 0.2, fromOpen_atr <= -0.5 | hold |
| P3 PERSREV-S | short | 10:30 | pcorr60 <= -0.2, fromOpen_atr >= 0.5 | hold |
| P4 PERSREV-L | long | 10:30 | pcorr60 <= -0.2, fromOpen_atr <= -0.5 | hold |
ADD-C stricter finalist bar applies. Configs tried: 65 + 4 = 69.
