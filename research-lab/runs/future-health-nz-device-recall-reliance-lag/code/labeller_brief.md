# Labelling brief: do two device safety notices describe the same recall?

You are one of two independent labellers. You will not see the other labeller's answers, and you must not look for
them, for any model's answers, or for any other file in the study folder. Work only from the file you are given.

## The task

Each item shows two medical-device safety notices, **Record A** and **Record B**, from regulators in different
countries (New Zealand, Australia or the United States). For each item, decide:

- **SAME**: both notices concern the same recall problem in the same product or product family. That is the same
  fault, defect or labelling issue in the same device line, even if:
  - the wording, the language style or the level of detail differs;
  - the firm's name differs because one notice names a local subsidiary or distributor;
  - the lists of models, catalogue numbers, lots or serial numbers differ or only partly overlap;
  - one notice covers more models or more issues than the other, as long as it includes this problem.
- **DIFFERENT**: anything else, including:
  - a different fault in the same product, even when model numbers overlap (a device can have several recalls);
  - the same kind of fault (for example, sterile packaging) in a different product line of the same firm;
  - notices too vague to say they concern the same problem.

Judge identity, not timing. Some notices mention dates; ignore them. No other information about the pair (scores,
dates, which country each record is from, or anyone's earlier judgement) is available to you, and the order of
items and the A/B sides are randomised.

## Output

Write a JSON list to the output path you are given, one object per item, in any order:

```json
[{"id": "p0001", "label": "SAME"}, {"id": "p0002", "label": "DIFFERENT"}]
```

Use exactly `SAME` or `DIFFERENT` for every item. Do not add other fields. Do not quote notice text in your reply;
just say how many items you labelled and how many of each label.
