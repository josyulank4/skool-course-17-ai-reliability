"""Lab 5 — Benchmark Fallback Policies.

Four ways to answer when the primary provider degrades,
graded on the golden exam: no fallback (as found),
cache-only, smaller-model fallback, and the full ladder
(model, cache, human). Each policy is a mitigation set;
the exam decides.
"""

import reliabilitycommon as rc


def _policy(name, **mitigation):
    base = {d: 0.0 for d in rc.DEFECTS}
    base.update(mitigation)
    return {"name": name, "mitigation": base}


POLICIES = [
    _policy("no fallback (as found)"),
    _policy("cache only", stale_cache=0.75,
            provider_outage=0.35),
    _policy("smaller-model fallback", provider_outage=0.80,
            quota_pressure=0.55, traffic_surge=0.40),
    _policy("full ladder (model, cache, human)",
            **rc.ENGINEERED["mitigation"]),
]


def bench_stats():
    return [(p["name"], rc.evaluate(rc.GOLDEN, p))
            for p in POLICIES]


def demo():
    print("Fallback policies on the golden exam (64 batches)")
    for name, r in bench_stats():
        print(f"  {name}: accuracy {r['accuracy']}, "
              f"SLO violation {r['violation_rate']}, "
              f"mean latency {r['mean_latency_ms']} ms")
    print("fallbackbench demo complete")
