# RUNS — measured numbers, pinned

Every figure below is copied from a real run of the code
in this repo (deterministic, seeded, stdlib only). If a
number here ever disagrees with a fresh run, one of them
is wrong — that is what `validate.py` is for.

Exam fingerprint (SHA-256):
`9451b341dd98c376e9773c319838dbcc0b19b2c7c8a8ff4bf0cce4483ff8e634`

## The estate (reliabilitycommon tour)

- Exam: 96 incident-window batches (64 golden + 32
  held-back), 8 request families.
- Defect presence: provider outage 25 batches, drift
  spike 24, prompt regression 23, traffic surge 27,
  stale cache 29, quota pressure 26.
- Register: 120 deployed versions over 8 surfaces; 36
  with no SLO, 32 with no runbook.
- Incident histories: 24.
- Providers: 7, with 2 lacking a fallback contract
  (legacy-ocr-api, partner-eta-feed).

## The gap (reliabilitygap, golden exam)

- Accuracy: 0.422 -> 0.953
- Exact handling: 0.328 -> 0.516
- SLO violations: 0.453 -> 0.0
- Wrong actions: 0.281 -> 0.0
- Mean latency: 1257.8 ms -> 850.8 ms
- Held-back accuracy (engineered): 0.938
- Per family, accuracy as found -> engineered:
  status-lookup 0.25 -> 0.875; exception-notice 0.375 ->
  0.875; carrier-triage 0.625 -> 1.0; quote-draft 0.375
  -> 1.0; document-extract 0.375 -> 1.0; eta-answer 0.5
  -> 1.0; billing-query 0.375 -> 0.875;
  escalation-summary 0.5 -> 1.0.

## SLI pipeline (slopipe)

Quality SLO 0.95; latency SLO 0.9 inside 1200 ms.

- As found: quality SLI 0.422, latency SLI 0.469,
  quality budget left -10.56, latency budget left -4.31.
- Engineered: quality SLI 0.953, latency SLI 0.969,
  quality budget left 0.06, latency budget left 0.69.

## Error-budget gate (budgetgate)

- Register: 120 versions, 57 defective (36 no SLO, 32
  no runbook).
- As found, complaint-driven review surfaces 19
  defective versions.
- Gated: 11 quarantined (no SLO and no runbook), 46
  surfaced for repair.

## Fallback policies (fallbackbench, golden exam)

- No fallback (as found): accuracy 0.422, SLO violation
  0.453, mean latency 1257.8 ms.
- Cache only: accuracy 0.453, SLO violation 0.391, mean
  latency 1165.6 ms.
- Smaller-model fallback: accuracy 0.562, SLO violation
  0.266, mean latency 1078.1 ms.
- Full ladder (model, cache, human): accuracy 0.953, SLO
  violation 0.0, mean latency 850.8 ms.

## Evidence levels (actionrank, golden exam)

- As found: accuracy 0.422, exact 0.328, SLO violation
  0.453.
- Family only: accuracy 0.5, exact 0.328, SLO violation
  0.203.
- Full desk: accuracy 0.953, exact 0.516, SLO violation
  0.0.

## What fails together (incidentlab)

Leave-one-out next-action prediction over 24 incident
histories: popularity 7/24 hits, hit rate 0.292;
affinity 12/24 hits, hit rate 0.5.

## Burn-rate alerts (burnlab)

Graded on 64 golden windows with 29 true SLO breaches
as found: generic severity threshold accuracy 0.859;
per-family calibrated threshold accuracy 0.875.

## Incident queue (postmortemlab, golden exam)

Human touches: publish everything (as found) 29; hold
every request (review all) 64; margin gate (built) 12.

## Canary exposure (canarylab)

- As found: 8/24 new versions exposed, rate 0.333.
- Engineered: 16/24 new versions exposed, rate 0.667.
- Cold-start action choice: global popularity 0.292
  versus family evidence 0.5.

## Cost ledger (costincident)

Monthly ledger at 2400000 requests:

- As found: $0.025388 per request, $60,931.20 per month.
- Engineered: $0.009873 per request, $23,695.20 per
  month.
- Saved per month: $37,236.00.

## Capstone (reliabilitystack)

- Accuracy 0.422 -> 0.953, SLO violation 0.453 -> 0.0,
  wrong action 0.281 -> 0.0; held-back accuracy 0.938.
- Quality SLI 0.953, latency SLI 0.969.
- Register gate: 11 quarantined, 46 surfaced.
- Cost per request $0.025388 -> $0.009873.
- SLO coverage 0.7 (compliance MID); runbook coverage
  0.733 (lifecycle MID); providers with no fallback: 2.
- READINESS VERDICT: HOLD (computed).

© 2026 AISoltrics Technologies Inc. All rights reserved.
