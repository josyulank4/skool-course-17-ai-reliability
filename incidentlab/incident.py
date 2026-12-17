"""Lab 7 — Learn What Fails Together.

24 incident histories, each with a held-out next action.
Two predictors, leave-one-out: global popularity (always
guess the most common next action) versus family affinity
(guess the most common next action among histories from
the same request family).
"""

from collections import Counter

import reliabilitycommon as rc


def assoc_stats(method):
    hits = 0
    for held in rc.HISTORIES:
        others = [h for h in rc.HISTORIES if h is not held]
        if method == "affinity":
            pool = [h for h in others
                    if h["family"] == held["family"]] or others
        else:
            pool = others
        guess = Counter(h["next"] for h in pool).most_common(1)[0][0]
        hits += guess == held["next"]
    return {"method": method, "hits": hits,
            "n": len(rc.HISTORIES),
            "hit_rate": round(hits / len(rc.HISTORIES), 3)}


def demo():
    print(f"Next-action prediction, leave-one-out over "
          f"{len(rc.HISTORIES)} incident histories")
    for method in ("popularity", "affinity"):
        s = assoc_stats(method)
        print(f"  {method}: {s['hits']}/{s['n']} hits, "
              f"hit rate {s['hit_rate']}")
    print("incidentlab demo complete")
