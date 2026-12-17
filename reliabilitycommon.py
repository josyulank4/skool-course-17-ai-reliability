#!/usr/bin/env python3
"""reliabilitycommon.py — the frozen exam for Course 17.

Running example: Compass, the AI dispatch assistant at
Harborline Freight, and the reliability desk that owns its
promises. This module freezes, deterministically:

- 96 incident-window request batches (8 request families
  x 12; 64 golden + 32 held-back), each with a required
  response tier, a request volume, reliability defects
  (provider outage, drift spike, prompt regression,
  traffic surge, stale cache, quota pressure) and ground
  truth;
- a 120-version deployment register (8 product surfaces
  x 15) with register defects (no SLO, no runbook);
- 24 incident histories with held-out next actions;
- a 7-provider estate, 2 providers with no fallback.

Two configurations are graded on the same cases by the
same deterministic rules: UNAIDED (as found: one provider,
no fallback, big-bang releases, no budget gate) and
ENGINEERED (fallback ladder, error-budget gate, canary,
load shedding, drift watch). Mitigations only ever shrink
a defect's penalty, so engineered failures are always a
subset of unaided failures, case by case (common random
numbers).

Stdlib only. Run it: python3 reliabilitycommon.py
Fingerprint:    python3 reliabilitycommon.py --fingerprint
"""

import hashlib
import json
import random
import sys

SEED = 17017

FAMILIES = [
    "status-lookup", "exception-notice", "carrier-triage",
    "quote-draft", "document-extract", "eta-answer",
    "billing-query", "escalation-summary",
]

SURFACES = [
    "compass-web", "compass-mobile", "dispatch-console",
    "carrier-portal", "customer-api", "warehouse-tablet",
    "support-desk", "partner-feed",
]

DEFECTS = [
    "provider_outage", "drift_spike", "prompt_regression",
    "traffic_surge", "stale_cache", "quota_pressure",
]

# How much each unmitigated defect hurts, per severity point.
DEFECT_WEIGHT = {
    "provider_outage": 0.95,
    "drift_spike": 0.80,
    "prompt_regression": 0.85,
    "traffic_surge": 0.75,
    "stale_cache": 0.60,
    "quota_pressure": 0.70,
}

# Fraction of a defect's penalty each configuration removes.
UNAIDED = {
    "name": "as found (unaided)",
    "mitigation": {d: 0.0 for d in DEFECTS},
}
FAMILY_ONLY = {
    "name": "family evidence only",
    "mitigation": {
        "provider_outage": 0.45, "drift_spike": 0.40,
        "prompt_regression": 0.45, "traffic_surge": 0.40,
        "stale_cache": 0.40, "quota_pressure": 0.35,
    },
}
ENGINEERED = {
    "name": "engineered (reliability desk)",
    "mitigation": {
        "provider_outage": 0.90, "drift_spike": 0.80,
        "prompt_regression": 0.85, "traffic_surge": 0.80,
        "stale_cache": 0.75, "quota_pressure": 0.70,
    },
}

# Grading thresholds on a case's residual penalty.
CORRECT_MAX = 1.20    # inside the SLO: correct action taken
EXACT_MAX = 0.35      # textbook handling, no visible scar
VIOLATION_MIN = 2.20  # SLO breached for the window
WRONG_MIN = 3.20      # wrong action: users harmed, page fires

MONTHLY_REQUESTS = 2_400_000
TIER_PRICE = {1: 0.004, 2: 0.009, 3: 0.018}  # $ per request


def _build_cases():
    rng = random.Random(SEED)
    cases = []
    for fam in FAMILIES:
        for i in range(12):
            defects = {}
            if i % 6 != 0:  # every sixth batch is a clean window
                for d in DEFECTS:
                    if rng.random() < 0.36:
                        defects[d] = rng.randint(1, 3)
            cases.append({
                "case_id": f"{fam}-{i:02d}",
                "family": fam,
                "split": "golden" if i < 8 else "held-back",
                "required_tier": 1 + (i % 3),
                "volume": rng.randint(400, 9000),
                "defects": defects,
            })
    return cases


def _build_register():
    rng = random.Random(SEED + 1)
    versions = []
    for surface in SURFACES:
        for v in range(1, 16):
            defects = []
            if rng.random() < 0.30:
                defects.append("no_slo")
            if rng.random() < 0.35:
                defects.append("no_runbook")
            versions.append({
                "version_id": f"{surface}-v{v:02d}",
                "surface": surface,
                "version": v,
                "defects": defects,
            })
    return versions


ACTIONS = ["fallback", "shed-load", "rollback", "page-human",
           "serve-cache", "throttle"]


def _build_histories():
    """24 incident histories; next action is family-typical
    most of the time, so affinity can beat popularity."""
    rng = random.Random(SEED + 2)
    typical = {fam: ACTIONS[i % len(ACTIONS)]
               for i, fam in enumerate(FAMILIES)}
    histories = []
    for h in range(24):
        fam = FAMILIES[h % len(FAMILIES)]
        past = [rng.choice(ACTIONS) for _ in range(5)]
        nxt = typical[fam] if rng.random() < 0.78 \
            else rng.choice(ACTIONS)
        histories.append({"history_id": f"hist-{h:02d}",
                          "family": fam, "past": past,
                          "next": nxt})
    return histories


PROVIDERS = [
    {"name": "northcloud-llm", "fallback": True},
    {"name": "vertex-relay", "fallback": True},
    {"name": "atlas-inference", "fallback": True},
    {"name": "cobalt-models", "fallback": True},
    {"name": "harbor-selfhost", "fallback": True},
    {"name": "legacy-ocr-api", "fallback": False},
    {"name": "partner-eta-feed", "fallback": False},
]

CASES = _build_cases()
GOLDEN = [c for c in CASES if c["split"] == "golden"]
HELD_BACK = [c for c in CASES if c["split"] == "held-back"]
VERSIONS = _build_register()
VERSION_BY_ID = {v["version_id"]: v for v in VERSIONS}
HISTORIES = _build_histories()


def penalty(case, config):
    total = 0.0
    for defect, severity in case["defects"].items():
        keep = 1.0 - config["mitigation"][defect]
        total += severity * DEFECT_WEIGHT[defect] * keep
    return round(total, 4)


def latency_ms(case, config):
    base = 380 + 170 * case["required_tier"]
    return round(base + 240 * penalty(case, config)
                 + case["volume"] / 90.0, 1)


def cost_per_request(case, config):
    if config is UNAIDED:
        # Flagship model for everything, plus incident cost
        # amortised over the window's requests.
        return round(0.018 + 0.0035 * penalty(case, config), 6)
    tiered = TIER_PRICE[case["required_tier"]]
    return round(tiered + 0.0012 * penalty(case, config), 6)


def evaluate(cases, config):
    rows = []
    for case in cases:
        p = penalty(case, config)
        rows.append({
            "case_id": case["case_id"],
            "family": case["family"],
            "penalty": p,
            "correct": p <= CORRECT_MAX,
            "exact": p <= EXACT_MAX,
            "violation": p >= VIOLATION_MIN,
            "wrong": p >= WRONG_MIN,
            "latency_ms": latency_ms(case, config),
            "cost": cost_per_request(case, config),
        })
    n = len(rows)
    return {
        "config": config["name"],
        "n": n,
        "accuracy": round(sum(r["correct"] for r in rows) / n, 3),
        "exact_rate": round(sum(r["exact"] for r in rows) / n, 3),
        "violation_rate": round(
            sum(r["violation"] for r in rows) / n, 3),
        "wrong_rate": round(sum(r["wrong"] for r in rows) / n, 3),
        "mean_latency_ms": round(
            sum(r["latency_ms"] for r in rows) / n, 1),
        "mean_cost": round(sum(r["cost"] for r in rows) / n, 6),
        "rows": rows,
    }


def exam_sha():
    payload = json.dumps(
        {"cases": CASES, "versions": VERSIONS,
         "histories": HISTORIES, "providers": PROVIDERS},
        sort_keys=True).encode()
    return hashlib.sha256(payload).hexdigest()


def demo():
    print("Compass at Harborline Freight — reliability estate tour")
    print(f"exam: {len(CASES)} incident-window batches "
          f"({len(GOLDEN)} golden + {len(HELD_BACK)} held-back), "
          f"{len(FAMILIES)} request families")
    counts = {d: sum(1 for c in CASES if d in c["defects"])
              for d in DEFECTS}
    for d in DEFECTS:
        print(f"  defect {d}: present in {counts[d]} batches")
    print(f"register: {len(VERSIONS)} deployed versions over "
          f"{len(SURFACES)} surfaces; "
          f"{sum(1 for v in VERSIONS if 'no_slo' in v['defects'])} "
          f"with no SLO, "
          f"{sum(1 for v in VERSIONS if 'no_runbook' in v['defects'])} "
          f"with no runbook")
    print(f"histories: {len(HISTORIES)} incident histories")
    no_fb = [p["name"] for p in PROVIDERS if not p["fallback"]]
    print(f"providers: {len(PROVIDERS)}, "
          f"{len(no_fb)} with no fallback contract: "
          f"{', '.join(no_fb)}")
    for config in (UNAIDED, ENGINEERED):
        r = evaluate(GOLDEN, config)
        print(f"{r['config']}: accuracy {r['accuracy']}, "
              f"exact {r['exact_rate']}, "
              f"SLO violation {r['violation_rate']}, "
              f"wrong action {r['wrong_rate']}, "
              f"mean latency {r['mean_latency_ms']} ms")
    print(f"exam fingerprint (sha-256): {exam_sha()}")
    print("reliabilitycommon demo complete")


if __name__ == "__main__":
    if "--fingerprint" in sys.argv:
        print(exam_sha())
    else:
        demo()
