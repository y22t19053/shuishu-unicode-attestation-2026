#!/usr/bin/env python3
"""
Master End-to-End Verification Runner for shuishu-unicode-attestation-2026.

Author: Jason Yao (Independent Researcher)
Runs Stage-1 (7 gates), Stage-2 (8 gates), and Stage-3 (6 gates) deterministic
verifiers sequentially and exits 0 iff all 21 gates pass.
"""

import os
import subprocess
import sys

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

SUITES = [
    ("Stage-1 Full-Corpus IIIF Census & Blind Targets (7 Gates)", "verify_stage1_catalog.py"),
    ("Stage-2 Mod-60 Rescue, 4 Dead Judges & 957-Vector 1-NN Voronoi (8 Gates)", "verify_stage2_attestation.py"),
    ("Stage-3 Cross-WG2 S6 Provenance, #88 Manual Lock & UTC Proposal (6 Gates)", "verify_stage3_proposal_synthesis.py"),
]


def main() -> int:
    print("==========================================================================")
    print("  Shuishu (EAP143 + EAP460) Master 21-Gate Verification Runner (v1.0.0)   ")
    print("==========================================================================")
    for title, script in SUITES:
        print(f"\n>>> Running {title}: {script}")
        res = subprocess.run([sys.executable, os.path.join(ROOT_DIR, script)], cwd=ROOT_DIR)
        if res.returncode != 0:
            print(f"\n[FATAL] Suite failed: {script} (exit code {res.returncode})", file=sys.stderr)
            return res.returncode
    print("\n==========================================================================")
    print("  ALL 3 SUITES / 21 DETERMINISTIC GATES PASSED (EXIT CODE 0)              ")
    print("==========================================================================")
    return 0


if __name__ == "__main__":
    sys.exit(main())
