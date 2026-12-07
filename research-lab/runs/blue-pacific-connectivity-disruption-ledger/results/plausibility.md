# Plausibility gate (G3)

`plan.md` set no numeric expected ranges in advance. The ranges below come from the probe (`SCOPING.md`), from
known cases, and from the synthetic check. They are written after the run and labelled as such.

## 1. Headline numbers against expectation

| quantity | value | expected range and source | plausible? | notes |
|---|---|---|---|---|
| detected events, 22 countries, Feb 2022 to Nov 2026 | 22 | a handful a year: near-total national blackouts are rare and newsworthy (known cases from G1: Vanuatu Dec 2024; Tonga 2019 and 2022 are outside the window) | yes | strict rule; S4 shows IODA's alerting flags many more partial episodes |
| platform artefacts (6+ countries within 1 h) | 0 | 0 to a few | yes | |
| synthetic recall, 2/4/8 h complete outages | 0.95 / 0.95 / 0.95 | near 1 where signals are dense; low where thin | yes | Tokelau 0.13 matches its coverage (0.55 of slots with 2+ usable signals) |
| known event (Vanuatu Dec 2024) | detected (E013, 30.2 h, plus E014) | must be detected | yes | the cable link was down about 10 days (Lowy); the event ends when routes and probing recover past half (Figure 2) |
| known degradations (Manatua Aug 2026, PNG Sep 2026) | not detected; second-lowest signal 0.59 (CK) to 0.92 (PF) | not national blackouts if satellite failover held (Niue: services "remained available") | yes | exploratory, D4 |
| coder agreement | 86%, kappa 0.79 | kappa 0.6-0.9 for a clear codebook | yes | 3 adjudicated |
| share of events with an outage confirmed by any source (S7) | 14 of 22 | well under 1 for micro-states with thin news coverage | yes | all 8 unconfirmed events are also code 8 |
| events overlapping an IODA alert (S4) | 20 of 22 | most, if both see the same blackouts | yes | E009 (operator-confirmed) and E002 have no IODA alert |
| H2 rates per country-month | single 0.022, multi 0.014, none 0.016 | similar order; dominated by a few countries | yes | all 8 multi events are Guam typhoons |

## 2. Units traced end to end

`code/hand_trace.py` re-implements the detector without importing `detect.py`, reading the raw IODA files with plain
dictionaries. It covers E013, E008 and E010 (chosen: the known event, the longest event and a Marshall Islands
event) and E004, E005 and E022 (random, seed 20261207). All six match `events.csv` exactly on start, end and each
signal's minimum fraction of baseline (`results/tables/hand_traces.json`).

| unit | raw input | intermediate values | output | matches? |
|---|---|---|---|---|
| E013 Vanuatu | VU raw files Dec 2024 | minimum fractions bgp 0.442, ping 0.303, gtr 0.044 | 2024-12-17 02:10 to 12-18 08:20, 30.17 h | yes |
| E008 Palau | PW raw files Jul 2023 | bgp 0.857 (routes stayed up), ping 0.045, gtr 0.006 | 2023-07-17 22:30 to 07-21 09:30, 83.0 h | yes |
| E010 Marshall Is. | MH raw files Feb 2024 | bgp 0.842, ping 0.111, gtr 0.020 | 2024-02-04 14:10 to 02-05 00:00, 9.83 h | yes |

Coding traces: for E009, E013 and E008, the cited sources were downloaded and read (ledger A3-A5). Each supports
the final code: Cook Islands grid failure (3); Vanuatu landing-station power loss after a fire (2); Palau cable plant
damaged at Piti, Guam (1; sea or shore end not stated).

## 3. Invariants

| invariant | where | holds? |
|---|---|---|
| every non-artefact event is coded exactly once | `coverage_build.py` stage events_to_coding (22/22) | yes |
| H1 denominator = single-cable events coded 1-5 | `coverage_build.py` single_cable_h1 (6 of 11; 5 dropped as code 8) | yes |
| country-months in H2 = cable panel rows | `analyse.py` H2 (507 + 585 + 184 = 1,276) | yes |
| all signal requests fetched and hashed | `coverage_build.py` ioda_signal_requests (660/660) | yes |
| detector settings are the plan's | `detect.py` constants; `test_detect.py` unit tests | yes |
| events.csv is the frozen file | SHA-256 61c2b6a8... recorded in D3 | yes |
