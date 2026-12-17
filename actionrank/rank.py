"""Lab 6 — Turn Evidence into Actions.

Three evidence levels for choosing mitigations, graded on
the golden exam: as found (no evidence), family evidence
only (mitigations tuned per request family), and the full
reliability desk (family evidence plus budget gate,
canary and drift watch).
"""

import reliabilitycommon as rc


def rank_stats():
    return [
        ("as found", rc.evaluate(rc.GOLDEN, rc.UNAIDED)),
        ("family only", rc.evaluate(rc.GOLDEN, rc.FAMILY_ONLY)),
        ("full desk", rc.evaluate(rc.GOLDEN, rc.ENGINEERED)),
    ]


def demo():
    print("Evidence levels on the golden exam (64 batches)")
    for name, r in rank_stats():
        print(f"  {name}: accuracy {r['accuracy']}, "
              f"exact {r['exact_rate']}, "
              f"SLO violation {r['violation_rate']}")
    print("actionrank demo complete")
