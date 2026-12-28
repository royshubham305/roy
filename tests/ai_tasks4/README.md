# AI friendly tasks round 4

Twenty fresh tasks using sport, travel, music, weather, home and
health helpers. Reference answers in reference scored 20 of 20
first, proving every task is fair. A fresh candidate then wrote
answers in answers using only skills/roy/SKILL.md, with no running
and no checker, then the runner scores them:

    python tests/ai_tasks4/run.py tests/ai_tasks4/answers

First measured run, 28 Dec 2026: 19 of 20 passed first try.
Failure named: task 02 guessed target_score, because the card
never named target_from_score. The candidate also had to guess
several other helper names the card had not named, even though
those guesses happened to be right.

The card was fixed after scoring, kept separate from the measured
score: target_from_score, runs_needed, match_winner, economy_rate
argument order, trip_cost_text, song_structure_text,
practice_minutes, practice_text, celsius_to_kelvin,
clothes_message, temperature list helpers, rainy_days, dry_days,
chores_message and saving_goal_message are now named with their
arguments. The next run measures whether the fixes close the
gap. The score stays 19 of 20 as measured.

Rerun, 28 Dec 2026: a fresh candidate using only
skills/roy/SKILL.md wrote answers_run2 with no running and no
checker. Measured score: 20 of 20 passed first try, up from
19 of 20. The card fixes closed the gap, and the candidate
reported no helper names had to be guessed. No card fix
followed this scoring.
