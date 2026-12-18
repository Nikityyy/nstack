# Working on nstack

When you add, rename or remove a skill in `skills/`, update the Skills table in `README.md` in the same commit. Its
columns are the skill's folder name, what the user says to start it ("(automatic)" when the agent picks it from its
description) and one sentence on what it does.

`scripts/check_readme.py` fails when the table and `skills/` disagree. Run it before you commit.
