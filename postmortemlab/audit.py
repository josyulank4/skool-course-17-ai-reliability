"""Lab 9 — Audit the Incident Queue.

Human review is the scarcest reliability resource. Three
policies for spending it on the golden exam: review
everything, review only after users are harmed (as
found: every SLO violation and wrong action escalates),
and the built margin gate (review windows whose residual
penalty sits in the uncertain band, before they breach).
"""

import reliabilitycommon as rc

MARGIN_LOW = 0.80
MARGIN_HIGH = rc.VIOLATION_MIN


def policies():
    return ["publish everything (as found)",
            "hold every request (review all)",
            "margin gate (built)"]


def policy_stats(cases, name):
    if name == "hold every request (review all)":
        touches = len(cases)
    elif name == "publish everything (as found)":
        rows = rc.evaluate(cases, rc.UNAIDED)["rows"]
        touches = sum(1 for r in rows
                      if r["violation"] or r["wrong"])
    else:
        touches = sum(
            1 for c in cases
            if MARGIN_LOW <= rc.penalty(c, rc.ENGINEERED)
            < MARGIN_HIGH)
    return {"policy": name, "touches": touches, "n": len(cases)}


def demo():
    print("Human touches on the golden exam (64 windows)")
    for name in policies():
        s = policy_stats(rc.GOLDEN, name)
        print(f"  {name}: {s['touches']} touches")
    print("postmortemlab demo complete")
