# P2-B3 round 2 (selection unit corrected) - pre-registration record
*Educational only - not financial advice.*

Round 1 measured stop-scaled copies in their own (wider) stop unit ("equal $ risk"). After round-1 VALIDATE it was clear
this is a unit artifact: a wider stop shrinks every R number toward 0, so a NEGATIVE-expectancy setup "improves" just by
being measured in a bigger unit (= trading it smaller), and a positive one is penalised. Round 2 re-scores the SAME 855 FIT
simulations with the SAME finalist rule and pass bar, but every variant in the BASE R unit (r x k = equal notional).
The rule is in code/b3_fit2.py; FROZEN_R2.json + FROZEN_R2_SHA256.txt were written before any round-2 VALIDATE
simulation. Contamination note: for the 24 setups whose round-2 finalist equals round 1, VALIDATE base + that config had
already been seen (round 1); only 7 round-2 finalists were new. Round 2 can only make verdicts stricter for stop-scaled
configs; no round-1 FAIL was upgraded by it.
