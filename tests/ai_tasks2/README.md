# Harder AI friendly tasks

Twenty harder tasks: websites, charts, tables, promises, change
lines, packages and error handling. A fresh candidate writes answers
using only skills/roy/SKILL.md, with no running and no checker, then
the runner scores them:

    python tests/ai_tasks2/run.py tests/ai_tasks2/answers

First measured run, 28 Dec 2026: 14 of 20 passed first try.
Failures were tasks 03, 04, 19, chart argument order guessed title
first because the card never stated it, and tasks 05, 06, 07, 19,
real line breaks inside CSV text because the card example itself
showed a broken line. The card was fixed after scoring: chart and
table signatures with argument order, the CSV example now shows the
new line escape inside one line of text, and drawing helpers were
added. The score stays 14 of 20 as measured. The next run measures
whether the fixes close the gap.

Second measured run, 28 Dec 2026: 20 of 20 passed first try, up
from 14 of 20, with a fresh candidate using only the fixed skill
file. Answers are in answers_run2. No card gap was left by this
run, so no fix followed it.
