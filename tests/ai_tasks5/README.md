# AI friendly tasks round 5

Twenty fresh tasks using colour, science, place, puzzle, calendar
and shape helpers. Reference answers in reference scored 20 of 20
first, proving every task is fair. A fresh candidate then wrote
answers in answers using only skills/roy/SKILL.md, with no running
and no checker, then the runner scores them:

    python tests/ai_tasks5/run.py tests/ai_tasks5/answers

First measured run, 28 Dec 2026: 18 of 20 passed first try.
Failures named: task 01 guessed colour_hex, the card never named
name_to_hex. Task 03 guessed lighten_colour and darken_colour,
the card never named lighten and darken. The candidate also had
to guess other colour helpers, force_newtons,
kinetic_energy_joules, nearby_text and place_text, even though
those guesses happened to be right.

The card was fixed after scoring, kept separate from the measured
score: colour helpers are now named with arguments, science force
and energy helpers are named, nearby_text and place_text are
named, and date_after_days_text and festival_on_date signatures
are stated. The next run measures whether the fixes close the
gap. The score stays 18 of 20 as measured.

Second measured run, 28 Dec 2026: 20 of 20 passed first try,
up from 18 of 20. The card fixes closed the colour, science
and place name gaps. The candidate still guessed format
patterns, the place name key and converting numbers before
join, all correctly, and the card now states those plainly
after scoring. Answers are in answers_run2.
