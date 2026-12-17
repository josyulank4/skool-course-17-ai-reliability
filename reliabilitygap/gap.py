"""Lab 2 — Measure the Reliability Gap.

Grades the golden exam under both configurations and
reports the gap family by family: where Compass breaks
today, and what the reliability desk's mitigations buy.
"""

import reliabilitycommon as rc


def gap_stats():
    unaided = rc.evaluate(rc.GOLDEN, rc.UNAIDED)
    eng = rc.evaluate(rc.GOLDEN, rc.ENGINEERED)
    held = rc.evaluate(rc.HELD_BACK, rc.ENGINEERED)
    per_family = {}
    for fam in rc.FAMILIES:
        cases = [c for c in rc.GOLDEN if c["family"] == fam]
        per_family[fam] = (
            rc.evaluate(cases, rc.UNAIDED)["accuracy"],
            rc.evaluate(cases, rc.ENGINEERED)["accuracy"],
        )
    return {"unaided": unaided, "engineered": eng,
            "held_back": held, "per_family": per_family}


def demo():
    g = gap_stats()
    u, e = g["unaided"], g["engineered"]
    print("The reliability gap, golden exam (64 batches)")
    print(f"  accuracy:        {u['accuracy']} -> {e['accuracy']}")
    print(f"  exact handling:  {u['exact_rate']} -> {e['exact_rate']}")
    print(f"  SLO violations:  {u['violation_rate']} -> "
          f"{e['violation_rate']}")
    print(f"  wrong actions:   {u['wrong_rate']} -> {e['wrong_rate']}")
    print(f"  mean latency ms: {u['mean_latency_ms']} -> "
          f"{e['mean_latency_ms']}")
    print(f"  held-back accuracy (engineered): "
          f"{g['held_back']['accuracy']}")
    for fam, (a, b) in g["per_family"].items():
        print(f"  family {fam}: accuracy {a} -> {b}")
    print("reliabilitygap demo complete")
