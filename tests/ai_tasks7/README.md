# AI friendly tasks round 7

Twenty fresh tasks using study, party, india, space, cook and
shape helpers. Reference answers in reference scored first,
proving every task is fair. A fresh candidate then writes answers
in answers using only skills/roy/SKILL.md, with no running and no
checker, then the runner scores them:

    python tests/ai_tasks7/run.py tests/ai_tasks7/answers

Measured run, 28 Dec 2026: 19 of 20 passed first try. Task 03
printed the next flashcard record itself, because the card never
said next_flashcard gives back a card record to read with
flashcard_front. The candidate also had to guess a few party and
study signatures. The card now states those shapes plainly after
scoring. The score stays 19 of 20 as measured.

Rerun, 28 Dec 2026: answers_run2 scored 20 of 20 first try,
up from 19 of 20, so the card fixes are measured working.
Honest note: a project instruction made the candidate also read
the repo AGENTS.md house rules, so it was not strictly skill
file only. It read no answers, no reference and no library code.
