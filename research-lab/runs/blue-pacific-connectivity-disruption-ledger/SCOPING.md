# Scoping: Pacific connectivity disruption ledger

Feasibility and novelty probes before the plan. Times are NZDT.

## Novelty (2026-12-07 11:40)

- OpenAlex (2024-2026; Pacific/small island × outage/disruption/cable × IODA/measurement/census): 8 hits, none an
  outage census or cause composition (cable-sensing and unrelated papers).
- Web search: 2026 incident reports only (Manatua fault, Aug 2026; PNG DataCo landing-station power fault, Sep 2026;
  Vanuatu landing-station fire, Dec 2024, in an EIAS brief). The EIAS brief notes that risk frameworks record
  telecom losses only in aggregate, which hides whether the cable or the landing station failed. No open,
  event-level Pacific ledger was found. Prior art stays as listed in the lead (Yeo et al. 2026 counts cable
  faults; Cloudflare Radar and ISOC Pulse annotate some outages).

## Feasibility probes (what has been seen)

- **IODA raw signals, Vanuatu, 2024-12-16 to 2024-12-30** (one request, 11:41): datasources gtr (30 min), gtr-norm,
  merit-nt (5 min), bgp (5 min), ping-slash24 (10 min), mozilla (hourly). BGP ranged 38-86 visible prefixes and
  ping-slash24 10-34 /24s over the window, so the December 2024 landing-station event is visible in both. merit-nt
  (network telescope) was only 0-1 for Vanuatu, so it is unusable for micro-states; mozilla was all 0.
  This is one known event, seen before the plan; it is disclosed here and in plan.md.
- **TeleGeography country endpoint** (Tonga): cable names and landing points, but `rfs` is null at country level, so
  ready-for-service years need the per-cable endpoints.
- **IODA raw signals, Tonga, 2022-01-10 to 2022-01-24** (one request, 11:41): gtr and gtr-norm complete (672 of
  672 half-hours; minimum 0, so the eruption outage is visible); bgp 1,593 of 4,032 points non-null (27-55
  prefixes); merit-nt 2,196 non-null, at most 0.4; **no ping-slash24 series at all**. So the lead's two-signal rule
  over {bgp, ping-slash24, merit-nt} would miss the best-known Pacific outage. The plan should consider Google
  Transparency Report traffic (gtr), which IODA serves, as a third independent signal and drop merit-nt. Gaps per
  country-month must be audited (coverage table) before detection.
- **TeleGeography per-cable endpoint** (`/api/v3/cable/tonga-cable.json`): landing points, owners, `rfs_year`
  (2013 for Tonga Cable), `is_planned`. A country-month cable count can be built from country endpoints plus one
  request per cable. Licence CC BY-NC-SA: the derived panel is released under the same terms.
