# AI friendly tasks round 3

Twenty fresh tasks using the new libraries: story, school, money,
game, draw, charts, websites and health. Reference answers in
reference scored 20 of 20 first, proving every task is fair. A fresh
candidate then wrote answers in answers using only
skills/roy/SKILL.md, with no running and no checker, then the runner
scores them:

    python tests/ai_tasks3/run.py tests/ai_tasks3/answers

First measured run, 28 Dec 2026: 18 of 20 passed first try.
Failures named: task 08, split_bill return shape was not stated on
the card, so the candidate printed a list item without as_int and
money_text refused a val. Task 20, sleep_message takes decimal
hours and the card never said to wrap sleep_hours in to_float.

The card was fixed after scoring, kept separate from the measured
score: split_bill now states it gives back a list of paise shares
with money_text(as_int(shares[0])) for the first share, and
sleep_message now shows sleep_message(to_float(sleep_hours(22, 6))).
The next run measures whether the fixes close the gap. The score
stays 18 of 20 as measured.

Second measured run, 28 Dec 2026: a fresh candidate using only
skills/roy/SKILL.md wrote answers_run2 and scored 20 of 20 first
try, up from 18 of 20. The split_bill and sleep_message card fixes
closed both gaps, so no card fix followed this scoring.
