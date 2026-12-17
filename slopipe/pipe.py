"""Lab 3 — Build the SLI Pipeline.

Turns raw incident-window batches into service-level
indicators: quality SLI (correct-action rate), latency
SLI (share of windows inside the latency objective) and
the error budget each SLI leaves for the month.
"""

import reliabilitycommon as rc

LATENCY_OBJECTIVE_MS = 1200
QUALITY_SLO = 0.95
LATENCY_SLO = 0.90


def sli_stats(config):
    r = rc.evaluate(rc.GOLDEN, config)
    rows = r["rows"]
    latency_sli = round(
        sum(1 for row in rows
            if row["latency_ms"] <= LATENCY_OBJECTIVE_MS)
        / len(rows), 3)
    return {
        "config": config["name"],
        "quality_sli": r["accuracy"],
        "latency_sli": latency_sli,
        "quality_budget_left": round(
            1 - (1 - r["accuracy"]) / (1 - QUALITY_SLO), 3),
        "latency_budget_left": round(
            1 - (1 - latency_sli) / (1 - LATENCY_SLO), 3),
    }


def demo():
    print(f"SLI pipeline: quality SLO {QUALITY_SLO}, "
          f"latency SLO {LATENCY_SLO} inside "
          f"{LATENCY_OBJECTIVE_MS} ms")
    for config in (rc.UNAIDED, rc.ENGINEERED):
        s = sli_stats(config)
        print(f"{s['config']}: quality SLI {s['quality_sli']}, "
              f"latency SLI {s['latency_sli']}, "
              f"quality budget left {s['quality_budget_left']}, "
              f"latency budget left {s['latency_budget_left']}")
    print("slopipe demo complete")
