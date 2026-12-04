# Blind labelling brief: correction notices (G7)

You are one of two independent labellers. You do not know, and must not try to find out, anything about the
articles these notices correct, about the study's hypothesis, or about the other labeller's work. Read only the one
input file named in your task. Do not open any other file in the run folder, and do not use the web.

For each notice in the input file (a JSON list of {id, title, text}), assign exactly one label using the definitions
below. Read each notice's full text. Work through every item; do not sample or stop early.

DEFINITIONS

(the contents of code/class_definitions.txt are pasted here by the orchestrator)

OUTPUT

Write one JSON object to the output path named in your task: {"<id>": {"label": "substantive" | "minor" | "unclear"},
...} with every id from the input exactly once. Then reply with the count of each label and nothing else.
