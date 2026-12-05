# Deviations from plan.md

Each entry has an NZ timestamp taken from `date` and says whether it came before or after the results it touches.

## D1 (2026-12-06 08:36 NZDT, before any platform name of a cohort feature is read)

plan.md says the 2017-2024 Gazetteer references are page references. Only those before 2014 are ("2013 (150)
p.4163"). From 2014 they are Gazette notice IDs ("2019-ln1234"), like the 2025-26 ones. Two consequences:
- The pilot set (section 5) is drawn from official names without macrons whose `nzgb_ref` year is 2017-2024, in
  either format. The first filter matched page references only and found fewer than 300 names.
- S5 still uses the year in `nzgb_ref`, which needs no notice date. Nothing else changes.
- Gazette notice 2026-ln6418 ("Notice of a Final Determination to Alter an Undersea Feature Name", 17 November 2026)
  is an undersea notice that plan.md did not list. Its one cohort name (a basin) carries no GEBCO or SCUFN code in the
  Gazetteer, so the plan's rule missed it. It is added to the excluded undersea notices, following the rule's intent.
