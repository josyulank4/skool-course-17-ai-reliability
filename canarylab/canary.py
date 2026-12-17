"""Lab 10 — Canary the New Version Safely.

New versions must reach traffic to prove themselves, but
as found the desk freezes changes whenever the budget
burns, so new versions starve. The engineered canary
exposes every new version that carries an SLO and a
runbook to a small slice first. Exposure is measured on
the register's newest versions; cold-start action choice
reuses the incident histories.
"""

import reliabilitycommon as rc
from incidentlab.incident import assoc_stats

NEW_FROM = 13  # versions 13-15 of each surface are "new"


def exposure(cases, config):
    new = [v for v in rc.VERSIONS if v["version"] >= NEW_FROM]
    if config is rc.UNAIDED:
        # Change freeze: only complaint-free, fully
        # documented versions ship, and only every other one.
        exposed = sum(1 for i, v in enumerate(new)
                      if not v["defects"] and i % 2 == 0)
    else:
        exposed = sum(1 for v in new if not v["defects"])
    return {"new_versions": len(new), "exposed": exposed,
            "rate": round(exposed / len(new), 3)}


def cold_stats(method):
    mapped = "affinity" if "family" in method else "popularity"
    s = assoc_stats(mapped)
    return {"method": method, "hit_rate": s["hit_rate"]}


def demo():
    for config in (rc.UNAIDED, rc.ENGINEERED):
        e = exposure(rc.GOLDEN, config)
        print(f"{config['name']}: {e['exposed']}/"
              f"{e['new_versions']} new versions exposed, "
              f"rate {e['rate']}")
    print(f"cold-start action choice: global popularity "
          f"{cold_stats('global popularity')['hit_rate']} vs "
          f"family evidence "
          f"{cold_stats('family evidence (built)')['hit_rate']}")
    print("canarylab demo complete")
