export const meta = {
  name: 'research-lead-scout-round3',
  description: 'Round 3 (2026-12-02): 8 scouts over the six UoA Signature Research Areas (Energy Movement re-scoped), GPU/prospective leads and new domains, then one calibration critic',
  phases: [
    { title: 'Scout', detail: '8 scouts, web research only, 3-4 leads each in the leads.json schema' },
    { title: 'Critique', detail: 'one critic: novelty spot-checks, feasibility, score calibration, dedup' },
  ],
}

const DOMAINS = [
  { slug: 'energy-movement', brief: 'The University of Auckland Signature Research Area "Pungao Toitu | The Energy Movement" (https://www.auckland.ac.nz/en/research/signature-research-areas/energy-movement.html). SCOPE: the transition to cleaner, more resilient, affordable and accessible ENERGY SYSTEMS - how energy is generated, shared, regulated, distributed, accessed and used: geothermal, hydro, wind, solar, power systems and grids, energy technologies, electricity and gas market design, legal and policy settings, energy security, resilience, infrastructure investment, affordability and equitable access (energy hardship). It is NOT about transport or mobility: do not propose transport leads (an EV lead only if the energy-system question is the point, e.g. charging load on distribution networks). New Zealand as a small, fast-changing, highly renewable system is a natural test bed, but European/global open energy data are fine. Open angles from earlier critics: hydro inflow non-stationarity versus the system operator risk-curve assumption (EA hydrological record from 1932); gas market prices and demand response (emsTradepoint, First Gas, Methanex idling); energy hardship and household affordability; distribution hosting capacity; market-power or price-cap questions in wholesale markets. Avoid duplicating the existing energy leads (hydro marginal emissions, geothermal decline, major-event days, curtailment ledger, gas forecast calibration, EDB quality ratchet, embedded solar).' },
  { slug: 'blue-pacific-horizons', brief: 'UoA Signature Research Area Blue Pacific Horizons: Pacific Ocean, climate, island nations, ocean and Earth systems. Open angles from earlier critics: climate and ocean service DELIVERY rather than product skill (verify ENSO/seasonal forecasts actually issued to Pacific met services against outcomes); undersea-cable and connectivity resilience; shipping emissions and fuel-cost exposure on island routes; marine-heatwave products and their skill. Systems and institutions; Pacific community data is a care note (record who should be engaged), not a reason to skip.' },
  { slug: 'ancestral-futures', brief: 'UoA Signature Research Area Ancestral Futures: indigenous knowledge, heritage, language, culture and their futures, approached through open systems and institutions. Open angles: repository- and funder-level machine-readability of CARE principles and ethics commitments (re3data policy fields, DMP templates, RO-Crate and schema.org provenance); leads that do NOT depend on an engagement process the lab cannot run (the lab cannot do community engagement itself; record needed engagement as a care note, never a gate). Avoid duplicating Local Contexts / TK-notice leads already in the lab.' },
  { slug: 'frontier-technologies', brief: 'UoA Signature Research Area Frontier Technologies: AI, computing, quantum, advanced materials and engineering. Open angles: agentic-AI and software supply-chain security beyond existing leads; RF/spectrum (open spectrum-monitoring or satellite data); materials characterisation and fabrication-constrained design; trustworthy evaluation of frontier systems. Prefer constructive leads (new method, new measurement, new open dataset).' },
  { slug: 'future-health', brief: 'UoA Signature Research Area Future Health. Open angles: devices and diagnostics in the New Zealand system (Medsafe recalls and adverse-device events are published), beyond medicines which dominate existing leads; health-system performance with open NZ data (Te Whatu Ora/Health NZ quarterly reporting, waiting times); prospective, preregistered forecasts that can be scored later. Systems-level open data only; no individual-level data needing ethics approval.' },
  { slug: 'advancing-trust-in-knowledge', brief: 'UoA Signature Research Area Advancing Trust in Knowledge: research integrity, misinformation, the reliability of the scholarly and public record. Open angles: the peer-review PROCESS itself (open review reports from eLife, EMBO Press, Copernicus, PeerJ, F1000 are a large open corpus); truthfulness of data- and code-availability statements at corpus scale (does the named repository hold a resolvable deposit?); resource-building leads rather than more audits of PMC OA / PubMed / Retraction Watch, which existing leads already use heavily.' },
  { slug: 'cross-cutting-gpu-prospective', brief: 'Cross-cutting gap: the lab has few leads that make serious use of its A100 80 GB GPU beyond inference campaigns, and few genuine sealed, prospective forecasts scored within 3-12 months. Find leads in any domain that (a) need the GPU for training or large-scale simulation (e.g. ML weather models, protein or materials foundation models, differentiable simulators, GPU tensor-network or Monte Carlo methods), or (b) freeze a forecast now and score it against outcomes due by late 2027. Set the domain field to the closest existing domain slug from the existing-lead ids, or a new short slug.' },
  { slug: 'new-domains', brief: 'Domains the lab has never scouted: genomics and population genetics (GWAS Catalog, gnomAD v4 constraint drift), remote sensing (label noise and temporal leakage in open Earth-observation benchmarks such as BigEarthNet or SSL4EO), clinical-trial registries (ClinicalTrials.gov outcome switching, results-reporting timeliness 2024-2026), patents (USPTO/PatentsView, AI-assisted drafting), software ecosystems beyond npm/PyPI (crates.io, Go modules), education and psychometrics (PISA/TIMSS public-use files), physics (CERN Open Data, LIGO glitch labels). Pick the 3-4 strongest leads across at least 3 of these domains; set domain to a short new slug per domain (e.g. genomics, remote-sensing, trials-registries, patents).' },
]

const LEAD = {
  type: 'object',
  properties: {
    id: { type: 'string', description: 'kebab-case, prefixed with the domain slug' },
    title: { type: 'string' },
    domain: { type: 'string' },
    hypothesis: { type: 'string', description: 'one falsifiable, quantitative hypothesis' },
    gap: { type: 'string', description: 'why this is open as of the given date, naming the closest prior work found' },
    value_score: { type: 'number' },
    cost_score: { type: 'number' },
    value_rationale: { type: 'string' },
    cost_rationale: { type: 'string' },
    est_wall_time: { type: 'string' },
    est_data_gb: { type: 'number' },
    feasibility: { type: 'string', enum: ['local', 'stretch', 'out_of_reach'] },
    requirements_if_out_of_reach: { type: 'string' },
    datasets: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, url: { type: 'string' }, access: { type: 'string' }, size: { type: 'string' } }, required: ['name', 'url', 'access', 'size'] } },
    lit_for: { type: 'array', items: { type: 'string' } },
    lit_against: { type: 'array', items: { type: 'string' }, description: 'closest prior work / reasons it may already be answered or may fail' },
    method: { type: 'string' },
    plan: { type: 'array', items: { type: 'string' } },
    risks: { type: 'string' },
    plain_summary: { type: 'string', description: '1-3 sentences for non-experts: what question, why it matters' },
  },
  required: ['id', 'title', 'domain', 'hypothesis', 'gap', 'value_score', 'cost_score', 'value_rationale', 'cost_rationale', 'est_wall_time', 'est_data_gb', 'feasibility', 'requirements_if_out_of_reach', 'datasets', 'lit_for', 'lit_against', 'method', 'plan', 'risks', 'plain_summary'],
}
const SCOUT_OUT = { type: 'object', properties: { leads: { type: 'array', items: LEAD }, searches_run: { type: 'number' }, notes: { type: 'string' } }, required: ['leads', 'searches_run'] }

const RUBRIC = 'value_score: 2-3 minor replication | 4-5 solid incremental | 6-7 fills an actively discussed gap | 8-10 major open question / broad impact. cost_score: 1-2 hours-to-a-day CPU-only | 3-4 days, some GPU, <50GB | 5-6 one-two weeks, 50-300GB | 7-8 weeks, near hardware limits | 9-10 exceeds this machine (then feasibility out_of_reach and fill requirements_if_out_of_reach).'

const existing = Array.isArray(args.existing) ? args.existing.map(e => `- ${e.id}: ${e.title}`).join('\n') : String(args.existing)

phase('Scout')
const scouted = await parallel(DOMAINS.map(d => () => agent(
`You are a research-lead scout for an autonomous in-silico research lab. Today is ${args.date}. Area: ${d.slug}.
Brief: ${d.brief}

Find 3-4 NEW research leads in this area that one machine can execute end to end. Machine: ${args.hardware}. Only open data and open-source tools (no logins, paywalls, or data-use agreements that need human approval). The lab never contacts researchers or communities itself. The lab preregisters each study, so each lead needs one sharp, falsifiable, quantitative hypothesis.

Required process:
1. Use web search (and fetch where useful) to find what is actively debated and where the gaps are; prefer 2024-2026 work.
2. For EACH candidate lead, search specifically for prior work that may already answer it (arXiv, journals, preprints, 2025-2026 especially). Drop candidates that are already answered. Record the closest prior work in lit_against and say in gap what remains open.
3. Verify each dataset URL exists and is openly downloadable; give a realistic size. Note any host that is slow or rate-limited.
4. Mix lead styles: at most half may be "audit / re-measure an existing claim"; include constructive leads (new method, new measurement, new dataset built from open sources, prospective test).

Scoring rubric: ${RUBRIC}
Score honestly; most leads are 5-7 value. Cost must reflect this machine.
plain_summary: 1-3 sentences a non-expert can follow.
plan: 5-8 concrete steps a subagent could execute.

Do NOT duplicate these existing leads:
${existing}

Constraints on you: research only. Do not download large files, run models, or use the GPU.
Return the leads in the schema; set searches_run to the number of searches you made.`,
  { label: `scout:${d.slug}`, phase: 'Scout', schema: SCOUT_OUT })))

const leads = scouted.filter(Boolean).flatMap(r => r.leads || [])
const failed = DOMAINS.filter((d, i) => !scouted[i]).map(d => d.slug)
if (failed.length) log(`scouts with no result: ${failed.join(', ')}`)
log(`${leads.length} candidate leads from ${scouted.filter(Boolean).length} scouts`)

const CRITIQUE = {
  type: 'object',
  properties: {
    assessments: { type: 'array', items: { type: 'object', properties: {
      id: { type: 'string' },
      keep: { type: 'boolean' },
      value_score: { type: 'number' },
      cost_score: { type: 'number' },
      feasibility: { type: 'string', enum: ['local', 'stretch', 'out_of_reach'] },
      domain: { type: 'string', description: 'corrected domain slug if the scout misfiled it, else the same' },
      critic_note: { type: 'string', description: 'what the critic checked and why scores changed (or not)' },
      duplicate_of: { type: 'string', description: 'id of an existing or new lead it duplicates, or empty' },
    }, required: ['id', 'keep', 'value_score', 'cost_score', 'feasibility', 'domain', 'critic_note', 'duplicate_of'] } },
    overall: { type: 'string', description: 'assessment of the batch: coverage, style mix, calibration' },
    unscouted_angles: { type: 'array', items: { type: 'string' } },
  },
  required: ['assessments', 'overall', 'unscouted_angles'],
}

phase('Critique')
const critique = await agent(
`You are the completeness and calibration critic for a batch of new research leads. Today is ${args.date}. Machine: ${args.hardware}.
Rubric: ${RUBRIC}

Scope reminder: the energy-movement area (UoA "Pungao Toitu | The Energy Movement") is about the energy transition - generation, grids, markets, regulation, security, affordability and access - NOT transport. Move any transport lead out of energy-movement (set domain to auckland-nz for New Zealand transport, otherwise a fitting slug) and say so.

For EVERY lead below:
- Spot-check novelty with your own web searches (at least one targeted search per lead for 2025-2026 work that may already answer it). If answered, keep=false and say by what.
- Check feasibility on this machine with open data only (no logins or human-approved data agreements); fix feasibility and cost_score if unrealistic.
- Calibrate value_score against the rubric and against each other; scouts tend to over-score.
- Flag duplicates of each other or of these existing leads:
${existing}
Write a concrete critic_note for each (what you checked, what changed).

Then give an overall assessment of the batch and list angles still unscouted (do not premise any angle on the energy-movement area covering transport).

New leads (JSON):
${JSON.stringify(leads)}`,
  { label: 'critic', phase: 'Critique', schema: CRITIQUE, effort: 'high' })

return { leads, critique, failed_scouts: failed }
