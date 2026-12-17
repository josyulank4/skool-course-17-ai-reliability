"""Lab 4 — Gate Changes on the Error Budget.

The deployment register holds 120 versions; some have no
SLO and some have no runbook. As found, only versions
users complained about get surfaced for review. The gate
quarantines versions with neither SLO nor runbook (no
change may ship on them) and surfaces every other
defective version for repair.
"""


import reliabilitycommon as rc


def gate_stats():
    versions = rc.VERSIONS
    defective = [v for v in versions if v["defects"]]
    quarantined = [v for v in versions
                   if "no_slo" in v["defects"]
                   and "no_runbook" in v["defects"]]
    # As found: a defective version is surfaced only when a
    # complaint lands — modelled as every third defective
    # version in register order.
    surfaced_raw = sum(1 for i, v in enumerate(defective)
                       if i % 3 == 0)
    surfaced_gated = len(defective) - len(quarantined)
    return {
        "versions": len(versions),
        "defective": len(defective),
        "quarantined": len(quarantined),
        "surfaced_raw": surfaced_raw,
        "surfaced_gated": surfaced_gated,
        "no_slo": sum(1 for v in versions
                      if "no_slo" in v["defects"]),
        "no_runbook": sum(1 for v in versions
                          if "no_runbook" in v["defects"]),
    }


def demo():
    g = gate_stats()
    print(f"register: {g['versions']} versions, "
          f"{g['defective']} defective "
          f"({g['no_slo']} no SLO, {g['no_runbook']} no runbook)")
    print(f"as found: complaint-driven review surfaces "
          f"{g['surfaced_raw']} defective versions")
    print(f"gated: {g['quarantined']} quarantined (no SLO and "
          f"no runbook), {g['surfaced_gated']} surfaced for repair")
    print("budgetgate demo complete")
