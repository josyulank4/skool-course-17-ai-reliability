"""Lab 8 — Calibrate the Burn-Rate Alert.

An alert should fire exactly when a window breaches the
SLO, judged on the early signal available at page time:
the raw defect severity sum. A generic alert uses one
severity threshold for every family. A calibrated alert
learns a threshold per request family (leave-one-out:
the severity threshold that grades the family's other
windows best). Both are graded
against the true breach label on the golden exam, under
the as-found configuration the alert must protect.
"""

import reliabilitycommon as rc

GENERIC_THRESHOLD = 4  # raw severity points, every family


def _severity(case):
    return sum(case["defects"].values())


def _breach(case):
    return rc.penalty(case, rc.UNAIDED) >= rc.VIOLATION_MIN


def calib_stats():
    generic_hits = calibrated_hits = 0
    breaches = 0
    for case in rc.GOLDEN:
        breach = _breach(case)
        breaches += breach
        generic_hits += (_severity(case)
                         >= GENERIC_THRESHOLD) == breach
        others = [c for c in rc.GOLDEN
                  if c is not case and c["family"] == case["family"]]
        # Calibrate: the severity threshold that grades the
        # family's other windows best (ties keep the generic).
        best_t, best_hits = GENERIC_THRESHOLD, -1
        for t in range(0, 13):
            hits = sum(1 for c in others
                       if (_severity(c) >= t) == _breach(c))
            if hits > best_hits:
                best_t, best_hits = t, hits
        threshold = best_t
        calibrated_hits += (_severity(case) >= threshold) == breach
    n = len(rc.GOLDEN)
    return {
        "n": n, "breaches": breaches,
        "generic_accuracy": round(generic_hits / n, 3),
        "calibrated_accuracy": round(calibrated_hits / n, 3),
    }


def demo():
    s = calib_stats()
    print(f"Burn-rate alerts graded on {s['n']} golden windows "
          f"({s['breaches']} true SLO breaches as found)")
    print(f"  generic severity threshold: accuracy "
          f"{s['generic_accuracy']}")
    print(f"  per-family calibrated threshold: accuracy "
          f"{s['calibrated_accuracy']}")
    print("burnlab demo complete")
