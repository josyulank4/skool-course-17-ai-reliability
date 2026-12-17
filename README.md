# AI Reliability Engineering — companion code

SRE discipline for AI systems: SLIs and SLOs for model
quality and latency, error budgets, degradation and
fallback ladders, change management for prompt and model
releases, chaos and fault injection for models, incident
command, capacity headroom, and postmortems that land.
This is the reliability discipline and operations layer —
distinct from observability (tracing and logging) and
from platform engineering (building the platform).

Running example: **Compass**, the AI dispatch assistant at
**Harborline Freight** — it answers shipment-status
questions, drafts exception notices, triages carrier
messages and summarises escalations for a freight network,
and the reliability desk owns its promises.

## The frozen exam

`reliabilitycommon.py` freezes the estate deterministically
(stdlib only, seeded):

- 96 incident-window request batches (8 request families
  x 12; 64 golden + 32 held-back), each with a required
  response tier, a request volume, reliability defects
  (provider outage in 25 batches, drift spike in 24,
  prompt regression in 23, traffic surge in 27, stale
  cache in 29, quota pressure in 26) and ground truth.
- A register of 120 deployed versions over 8 product
  surfaces: 36 with no SLO, 32 with no runbook, 57
  defective in all.
- 24 incident histories with held-out next actions.
- A provider estate of 7, of which 2 have no fallback
  contract: legacy-ocr-api and partner-eta-feed.

Exam fingerprint (SHA-256):
`9451b341dd98c376e9773c319838dbcc0b19b2c7c8a8ff4bf0cce4483ff8e634`

Two configurations are graded on the same cases by the
same deterministic rules — as found (one provider, no
fallback, big-bang releases, no budget gate) versus the
engineered reliability desk (fallback ladder, error-budget
gate, canary, load shedding, drift watch). On the golden
exam: accuracy 0.422 -> 0.953, exact handling 0.328 ->
0.516, SLO violations 0.453 -> 0.0, wrong actions 0.281
-> 0.0, mean latency 1257.8 ms -> 850.8 ms. Held-back
accuracy under the desk: 0.938. Cost per request:
$0.025388 -> $0.009873. The capstone readiness verdict is
computed, not asserted: **HOLD** (SLO coverage 0.7,
runbook coverage 0.733, 2 providers without fallback).

## Labs

Thirteen hands-on labs on eleven packages, every program
executed for real; `RUNS.md` pins every headline number.

- `reliabilitycommon` — tour the reliability estate
- `reliabilitygap` — measure the reliability gap
- `slopipe` — build the SLI pipeline
- `budgetgate` — gate changes on the error budget
- `fallbackbench` — benchmark fallback policies
- `actionrank` — turn evidence into actions
- `incidentlab` — learn what fails together
- `burnlab` — calibrate the burn-rate alert
- `postmortemlab` — audit the incident queue
- `canarylab` — canary the new version safely
- `costincident` — the reliability cost ledger
- `reliabilitystack` — build the full stack; capstone review

Run any lab from the repo root, e.g.
`python3 labs/lab-NN/demo.py`, or a package directly,
e.g. `python3 -m reliabilitygap`. The capstone review:
`python3 -m reliabilitystack review`.

## Validate

`python3 validate.py` runs every package and every lab
program for real, twice each for determinism, and checks
the numbers the course teaches against the numbers the
code produces. It must end `OVERALL: PASS`.

© 2026 AISoltrics Technologies Inc. All rights reserved.
