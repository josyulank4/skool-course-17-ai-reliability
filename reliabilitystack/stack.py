"""Labs 12-13 — Build the Full Reliability Stack; Capstone.

Assembles the whole desk — SLI pipeline, error-budget
gate, fallback ladder, canary, burn-rate alerts, cost
ledger — over the frozen exam and the register, then
computes the readiness verdict from evidence bands.
The verdict is computed, never asserted: SHIP requires
high SLO coverage, high runbook coverage and no provider
without a fallback contract.
"""

import sys

import reliabilitycommon as rc
from budgetgate.gate import gate_stats
from costincident.ledger import monthly
from slopipe.pipe import sli_stats


def _band(rate):
    if rate >= 0.90:
        return "HIGH"
    if rate >= 0.65:
        return "MID"
    return "LOW"


def build_report():
    versions = rc.VERSIONS
    slo_coverage = round(
        sum(1 for v in versions if "no_slo" not in v["defects"])
        / len(versions), 3)
    runbook_coverage = round(
        sum(1 for v in versions
            if "no_runbook" not in v["defects"]) / len(versions), 3)
    unowned = [p["name"] for p in rc.PROVIDERS if not p["fallback"]]
    compliance = _band(slo_coverage)
    lifecycle = _band(runbook_coverage)
    verdict = "SHIP" if (compliance == "HIGH"
                         and lifecycle == "HIGH"
                         and not unowned) else "HOLD"
    return {
        "exam": rc.evaluate(rc.GOLDEN, rc.ENGINEERED),
        "unaided": rc.evaluate(rc.GOLDEN, rc.UNAIDED),
        "held_back": rc.evaluate(rc.HELD_BACK, rc.ENGINEERED),
        "sli": sli_stats(rc.ENGINEERED),
        "gate": gate_stats(),
        "cost_unaided": monthly(rc.UNAIDED),
        "cost_engineered": monthly(rc.ENGINEERED),
        "slo_coverage": slo_coverage,
        "runbook_coverage": runbook_coverage,
        "compliance": compliance,
        "lifecycle": lifecycle,
        "unowned": unowned,
        "verdict": verdict,
    }


def demo():
    r = build_report()
    e, u = r["exam"], r["unaided"]
    print("Full reliability stack over the golden exam")
    print(f"  accuracy {u['accuracy']} -> {e['accuracy']}, "
          f"SLO violation {u['violation_rate']} -> "
          f"{e['violation_rate']}, wrong action "
          f"{u['wrong_rate']} -> {e['wrong_rate']}")
    print(f"  held-back accuracy {r['held_back']['accuracy']}")
    print(f"  quality SLI {r['sli']['quality_sli']}, latency SLI "
          f"{r['sli']['latency_sli']}")
    print(f"  register gate: {r['gate']['quarantined']} "
          f"quarantined, {r['gate']['surfaced_gated']} surfaced")
    print(f"  cost per request "
          f"${r['cost_unaided']['per_request']:.6f} -> "
          f"${r['cost_engineered']['per_request']:.6f}")
    print("reliabilitystack demo complete")


def review():
    r = build_report()
    print("Capstone readiness review — Compass reliability desk")
    print(f"  SLO coverage {r['slo_coverage']} "
          f"(compliance {r['compliance']})")
    print(f"  runbook coverage {r['runbook_coverage']} "
          f"(lifecycle {r['lifecycle']})")
    print(f"  providers with no fallback: "
          f"{len(r['unowned'])} ({', '.join(r['unowned'])})")
    print(f"  engineered accuracy {r['exam']['accuracy']} vs "
          f"as-found {r['unaided']['accuracy']}")
    print(f"READINESS VERDICT: {r['verdict']}")
    print("reliabilitystack review complete")


if __name__ == "__main__":
    if "review" in sys.argv:
        review()
    else:
        demo()
