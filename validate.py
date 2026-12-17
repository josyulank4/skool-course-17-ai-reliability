#!/usr/bin/env python3
"""validate.py — the companion repo's own checker.

Runs every package and every lab program for real, and
checks the numbers the course teaches against the numbers
the code produces. If a check fails, the course and the
code disagree, and one of them is wrong — that is the point
of running it. Usage: python3 validate.py (from the repo
root). Exit code 0 only when every check passes.
"""

import ast
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
CHECKS = 0
FAILURES = []

EXAM_SHA = ("9451b341dd98c376e9773c319838dbcc0b19b2c7c8a8ff4"
            "bf0cce4483ff8e634")

PACKAGES = ["reliabilitygap", "slopipe", "budgetgate",
            "fallbackbench", "actionrank", "incidentlab",
            "burnlab", "postmortemlab", "canarylab",
            "costincident", "reliabilitystack"]

LOCAL_MODULES = set(PACKAGES) | {"reliabilitycommon", "validate"}


def check(name, ok, detail=""):
    global CHECKS
    CHECKS += 1
    print(f"[{'PASS' if ok else 'FAIL'}] {name}"
          + (f" — {detail}" if detail else ""))
    if not ok:
        FAILURES.append(name)


def run(args):
    r = subprocess.run([sys.executable] + args,
                       capture_output=True, text=True, cwd=ROOT)
    return r.returncode, r.stdout


def last_line(out):
    lines = [l for l in out.splitlines() if l.strip()]
    return lines[-1] if lines else ""


def main():
    import reliabilitycommon as rc

    # --- the frozen exam -------------------------------------
    check("frozen exam: 96 cases in total", len(rc.CASES) == 96)
    check("frozen exam: 64 golden cases", len(rc.GOLDEN) == 64)
    check("frozen exam: 32 held-back cases",
          len(rc.HELD_BACK) == 32)
    check("frozen exam: sha-256 pinned", rc.exam_sha() == EXAM_SHA,
          rc.exam_sha()[:12])
    rc_, out = run(["reliabilitycommon.py", "--fingerprint"])
    check("fingerprint: --fingerprint run prints the pinned sha",
          rc_ == 0 and out.strip() == EXAM_SHA)
    check("register: 120 deployed versions, 8 surfaces x 15",
          len(rc.VERSIONS) == 120
          and all(sum(1 for v in rc.VERSIONS
                      if v["surface"] == s) == 15
                  for s in rc.SURFACES))
    check("truth: families valid, tiers run 1-3, volumes positive",
          all(c["family"] in rc.FAMILIES
              and c["required_tier"] in (1, 2, 3)
              and c["volume"] > 0
              for c in rc.CASES))
    check("defects: case and register defect flags are valid",
          all(set(c["defects"]) <= set(rc.DEFECTS)
              and all(1 <= s <= 3
                      for s in c["defects"].values())
              for c in rc.CASES)
          and all(set(v["defects"])
                  <= {"no_slo", "no_runbook"}
                  for v in rc.VERSIONS))

    def wrong_set(config):
        r = rc.evaluate(rc.GOLDEN, config)
        return {row["case_id"] for row in r["rows"]
                if not row["correct"]}

    check("common random numbers: engineered failures are "
          "a subset of unaided failures, case by case",
          wrong_set(rc.ENGINEERED) <= wrong_set(rc.UNAIDED))

    unaided = rc.evaluate(rc.GOLDEN, rc.UNAIDED)
    eng = rc.evaluate(rc.GOLDEN, rc.ENGINEERED)
    check("the gap is real (engineered accuracy higher)",
          eng["accuracy"] > unaided["accuracy"],
          f"{unaided['accuracy']} -> {eng['accuracy']}")
    check("the gap is real (engineered exact rate higher)",
          eng["exact_rate"] > unaided["exact_rate"],
          f"{unaided['exact_rate']} -> {eng['exact_rate']}")
    check("the gap is real (engineered SLO violations lower)",
          eng["violation_rate"] < unaided["violation_rate"],
          f"{unaided['violation_rate']} -> "
          f"{eng['violation_rate']}")
    check("the gap is real (engineered wrong actions lower)",
          eng["wrong_rate"] < unaided["wrong_rate"],
          f"{unaided['wrong_rate']} -> {eng['wrong_rate']}")

    # --- the labs' pinned comparisons -------------------------
    from budgetgate.gate import gate_stats
    g = gate_stats()
    check("error-budget gate: quarantines the undocumented "
          "and surfaces more of the rest",
          g["quarantined"] > 0
          and g["surfaced_gated"] > g["surfaced_raw"],
          f"quarantined {g['quarantined']}, surfaced "
          f"{g['surfaced_raw']} -> {g['surfaced_gated']}")
    from actionrank.rank import rank_stats
    rs = dict(rank_stats())
    check("evidence: family evidence alone already beats "
          "the as-found desk",
          rs["family only"]["accuracy"] > unaided["accuracy"],
          f"{unaided['accuracy']} -> "
          f"{rs['family only']['accuracy']}")
    from incidentlab.incident import assoc_stats
    check("association: affinity beats global popularity "
          "(leave-one-out)",
          assoc_stats("affinity")["hit_rate"]
          > assoc_stats("popularity")["hit_rate"],
          f"{assoc_stats('popularity')['hit_rate']} -> "
          f"{assoc_stats('affinity')['hit_rate']}")
    from burnlab.burn import calib_stats
    cs = calib_stats()
    check("calibration: per-family thresholds beat the "
          "generic burn-rate alert",
          cs["calibrated_accuracy"] > cs["generic_accuracy"],
          f"generic {cs['generic_accuracy']} -> calibrated "
          f"{cs['calibrated_accuracy']}")
    from postmortemlab.audit import policy_stats, policies
    stats = {name: policy_stats(rc.GOLDEN, name)
             for name in policies()}
    built = stats["margin gate (built)"]
    check("review queue: built policy spends fewer human "
          "touches than both extremes",
          built["touches"]
          < stats["publish everything (as found)"]["touches"]
          and built["touches"]
          < stats["hold every request (review all)"]["touches"],
          f"touches {built['touches']}")
    from canarylab.canary import exposure, cold_stats
    check("canary: engineered exposes more new versions, "
          "and family evidence beats the global chart",
          exposure(rc.GOLDEN, rc.ENGINEERED)["rate"]
          > exposure(rc.GOLDEN, rc.UNAIDED)["rate"]
          and cold_stats("family evidence (built)")["hit_rate"]
          > cold_stats("global popularity")["hit_rate"],
          f"exposure {exposure(rc.GOLDEN, rc.UNAIDED)['rate']} "
          f"-> {exposure(rc.GOLDEN, rc.ENGINEERED)['rate']}")
    from costincident.ledger import monthly
    check("ledger: engineered costs less per request than "
          "unaided",
          monthly(rc.ENGINEERED)["per_request"]
          < monthly(rc.UNAIDED)["per_request"],
          f"${monthly(rc.UNAIDED)['per_request']:.6f} -> "
          f"${monthly(rc.ENGINEERED)['per_request']:.6f}")
    from reliabilitystack.stack import build_report
    rep = build_report()
    check("capstone: report supports the computed verdict "
          "(engineering up, 2 providers without fallback)",
          rep["exam"]["accuracy"] > rep["unaided"]["accuracy"]
          and len(rep["unowned"]) == 2)

    # --- every package runs -----------------------------------
    outputs = {}
    for pkg in PACKAGES:
        rc_, out = run(["-m", pkg])
        outputs[pkg] = out
        check(f"package {pkg} runs, ends 'demo complete'",
              rc_ == 0 and last_line(out) == f"{pkg} demo complete")
    # --- determinism: identical second runs -------------------
    for pkg in PACKAGES:
        rc_, out = run(["-m", pkg])
        check(f"package {pkg} is deterministic (run twice, "
              f"identical output)", rc_ == 0 and out == outputs[pkg])

    # --- capstone review, the tour, the lab programs ----------
    rc_, out = run(["-m", "reliabilitystack", "review"])
    check("capstone review computes READINESS VERDICT: HOLD",
          rc_ == 0 and "READINESS VERDICT: HOLD" in out
          and last_line(out) == "reliabilitystack review complete")
    rc_, out = run(["reliabilitycommon.py"])
    check("lab 1 tour runs and prints the fingerprint",
          rc_ == 0
          and last_line(out) == "reliabilitycommon demo complete"
          and EXAM_SHA in out)
    labs_ok = True
    for n in range(1, 14):
        rc_, out = run([f"labs/lab-{n:02d}/demo.py"])
        want = "reliabilitystack review complete" if n == 13 else \
            ("reliabilitycommon demo complete" if n == 1 else None)
        if rc_ != 0 or (want and last_line(out) != want) \
                or (not want and not last_line(out).endswith(
                        "demo complete")):
            labs_ok = False
    check("all 13 lab programs run end to end", labs_ok)

    # --- repo hygiene ------------------------------------------
    hygiene = True
    for fname in ("README.md", "RUNS.md"):
        path = os.path.join(ROOT, fname)
        if not os.path.exists(path) \
                or EXAM_SHA not in open(path).read():
            hygiene = False
    stdlib = set(sys.stdlib_module_names) | LOCAL_MODULES
    for dirpath, _, files in os.walk(ROOT):
        if "__pycache__" in dirpath or ".git" in dirpath:
            continue
        for f in files:
            if not f.endswith(".py"):
                continue
            tree = ast.parse(open(os.path.join(dirpath, f)).read())
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    mods = [a.name.split(".")[0] for a in node.names]
                elif isinstance(node, ast.ImportFrom):
                    if node.level:  # relative import: local
                        continue
                    mods = [(node.module or "").split(".")[0]]
                else:
                    continue
                if any(m and m not in stdlib for m in mods):
                    hygiene = False
    check("hygiene: README and RUNS carry the fingerprint; "
          "stdlib-only imports everywhere", hygiene)

    print(f"CHECKS: {CHECKS}, FAILURES: {len(FAILURES)}")
    if FAILURES:
        print("OVERALL: FAIL —", "; ".join(FAILURES))
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
