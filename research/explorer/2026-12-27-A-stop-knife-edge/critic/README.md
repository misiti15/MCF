Educational only — not financial advice

# A16 critic: checks made before scoring
- Unshifted replica versus Live: 7,671 of 7,673 labels, first refusal exact on 176 of 177 stop days (Live). The 95% bar was easy.
- 3,275 of 3,421 first refusals have a matching Yardstick row; 56% have an unknown spread, 28% would have been stopped by another rule (offline coverage counts, no R read).
- 67 setups qualify; 16 had no stop day; 7 sit within 0.10 standard errors of zero, 17 within 0.25 (Live).
- Closed lots drop out of the stop's R until booked: 1,430 of 2,890 falls, median jump 0.7R (Live). The planned 0.10R and 0.25R shifts do not cover this.
- No shifted list, stop range or shifted record was computed. Configurations tried: 0. The rules are in ../AMENDMENTS.md.
- Failure on the way: a first replica run dropped the open-loss leg through a time-zone bug (68% match); fixed before the figures above.

Run: `PYTHONPATH=/home/user/MCF python replica_check.py` (also counts.py, booking_gap.py).
