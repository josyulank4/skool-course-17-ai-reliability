"""Lab 11 — The Reliability Cost Ledger.

What a month of Compass costs under each configuration:
model spend per request plus the incident cost the
penalties carry, scaled to monthly volume. Reliability
is insurance; this is the premium and the payout.
"""

import reliabilitycommon as rc


def monthly(config):
    r = rc.evaluate(rc.GOLDEN, config)
    per_request = r["mean_cost"]
    return {
        "config": config["name"],
        "per_request": per_request,
        "monthly_total": round(
            per_request * rc.MONTHLY_REQUESTS, 2),
        "requests": rc.MONTHLY_REQUESTS,
    }


def demo():
    print(f"Monthly ledger at {rc.MONTHLY_REQUESTS} requests")
    u = monthly(rc.UNAIDED)
    e = monthly(rc.ENGINEERED)
    for m in (u, e):
        print(f"  {m['config']}: ${m['per_request']:.6f} per "
              f"request, ${m['monthly_total']:,.2f} per month")
    print(f"  saved per month: "
          f"${u['monthly_total'] - e['monthly_total']:,.2f}")
    print("costincident demo complete")
