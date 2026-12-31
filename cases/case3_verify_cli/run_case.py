#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Case 3 runner: self-check for tools/verify_revision.py (netlist diff + DRC report).

Usage:
  python cases/case3_verify_cli/run_case.py
Exit 0 if all checks pass.
"""
import json
import os
import subprocess
import sys
import tempfile

CASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(CASE_DIR))
TOOL = os.path.join(REPO, "tools", "verify_revision.py")
INP = os.path.join(CASE_DIR, "inputs")
PY = sys.executable


def run(args):
    p = subprocess.run([PY, TOOL] + args, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def main():
    ok = True
    tmp = tempfile.mkdtemp(prefix="case3_verify_")

    # 1) real Case 2 netlists: must PASS with 80 nets / 392 pins
    out1 = os.path.join(tmp, "diff_case2.json")
    rc, so, se = run(["netlist-diff",
                      os.path.join(INP, "case2_sch.protel.txt"),
                      os.path.join(INP, "case2_pcb.protel.txt"),
                      "--json", out1])
    r1 = json.load(open(out1, encoding="utf-8"))
    c1 = (rc == 0 and r1["same"] and r1["sch_nets"] == 80 and r1["pcb_nets"] == 80
          and r1["sch_total_pins"] == 382 and r1["pcb_total_pins"] == 382
          and not r1["net_pin_diffs"])
    print("[%s] T1 real Case2 sch vs pcb -> PASS (80 nets / 382 pins / 0 diff), exit=%d"
          % ("PASS" if c1 else "FAIL", rc))
    ok &= c1

    # 2) injected defect: remove J5-2 from SD_CS -> must FAIL on exactly that pin
    out2 = os.path.join(tmp, "diff_mutated.json")
    rc, so, se = run(["netlist-diff",
                      os.path.join(INP, "case2_sch.protel.txt"),
                      os.path.join(INP, "case2_pcb_mutated_missing_J5-2.protel.txt"),
                      "--json", out2])
    r2 = json.load(open(out2, encoding="utf-8"))
    hit = any(d["net"] == "SD_CS" and d["only_sch"] == ["J5-2"] and not d["only_pcb"]
              for d in r2["net_pin_diffs"])
    c2 = (rc == 1 and not r2["same"] and r2["pcb_total_pins"] == 381 and hit)
    print("[%s] T2 injected defect (J5-2 removed from SD_CS) -> FAIL expected, detected: %s, exit=%d"
          % ("PASS" if c2 else "FAIL", r2["net_pin_diffs"], rc))
    ok &= c2

    # 3) DRC report on real evidence JSONs (3 shapes) -> all PASS with total 0
    drc_cases = [
        (os.path.join(REPO, "cases", "case1_gnss_v69_to_v615", "evidence", "drc_summary.json"), 128, 529, 951, 154),
        (os.path.join(REPO, "cases", "case1_gnss_v69_to_v615", "evidence", "final_verify_raw.json"), 128, 529, 951, 154),
        (os.path.join(REPO, "cases", "case2_gnss_v69_relayout", "evidence", "drc_final.json"), 115, 514, 1265, 245),
        (os.path.join(REPO, "cases", "case2_gnss_v69_relayout", "evidence", "final_verify_raw.json"), 115, 514, 1265, 245),
    ]
    for idx, (fp, comps, pads, lines, vias) in enumerate(drc_cases, 1):
        outj = os.path.join(tmp, "drc_%d.json" % idx)
        rc, so, se = run(["drc-report", fp, "--json", outj])
        r = json.load(open(outj, encoding="utf-8"))
        c = (rc == 0 and r["passed"] and r["drc_total"] == 0 and r["comps"] == comps
             and r["pads"] == pads and r["lines"] == lines and r["vias"] == vias)
        print("[%s] T3.%d drc-report %s -> PASS (comps=%s pads=%s lines=%s vias=%s total=%s), exit=%d"
              % ("PASS" if c else "FAIL", idx, os.path.relpath(fp, REPO), r["comps"], r["pads"], r["lines"], r["vias"], r["drc_total"], rc))
        ok &= c

    # 4) negative control for DRC report: 1 injected violation must FAIL (exit 1)
    mut = os.path.join(INP, "drc_mutated_one_violation.json")
    out4 = os.path.join(tmp, "drc_mutated.json")
    rc, so, se = run(["drc-report", mut, "--json", out4])
    r4 = json.load(open(out4, encoding="utf-8"))
    c4 = (rc == 1 and not r4["passed"] and r4["drc_total"] == 1
          and r4["drc_by"].get("Safe Spacing / copperThickness1oz") == 1)
    print("[%s] T4 negative control: injected 1 DRC violation -> FAIL expected (total=%s, by=%s), exit=%d"
          % ("PASS" if c4 else "FAIL", r4["drc_total"], r4["drc_by"], rc))
    ok &= c4

    print("RESULT:", "ALL PASS" if ok else "SOME FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
