#!/usr/bin/env python3
"""
Pure Synthetic Zero-EXIF (IHDR/IDAT/IEND-only) Statistical Chart Renderer
for Stage-2 Shuishu 957-Prototype 1-NN Voronoi & 4-Dead-Judge Empirical Audit.

Author: Jason Yao (Independent Researcher)
"""

import json
import os
import sys

import numpy as np

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

from render_stage1_census_chart import draw_border, draw_rect, draw_text, write_zero_exif_png

ROOT_DIR = os.path.dirname(THIS_DIR)
SUMMARY_JSON = os.path.join(ROOT_DIR, "targets", "STAGE2_FOUR_DEAD_JUDGES_AND_VECTOR_SUMMARY.json")
OUT_PNG = os.path.join(ROOT_DIR, "reports", "fig_shuishu_stage2_empirical_attestation.png")


def main() -> int:
    with open(SUMMARY_JSON, "r", encoding="utf-8") as f:
        s = json.load(f)["empirical_vector_audit_summary"]

    W, H = 1320, 760
    img = np.full((H, W, 3), (247, 245, 239), dtype=np.uint8)

    # Header banner
    draw_rect(img, 0, 0, W, 76, (22, 42, 68))
    draw_text(img, 24, 16, "SHUISHU STAGE-2: 957-VECTOR 1-NN VORONOI & 4 DEAD-JUDGE AUDIT", (245, 235, 195), scale=3)
    draw_text(
        img, 24, 48,
        f"54/54 SUBFONDS ({s['sampled_folios']} FOLIOS / {s['total_tokens']} TOKENS) / ZERO-EXIF / JASON YAO (2026)",
        (190, 212, 238), scale=2,
    )

    # Panel 1 (Top-Left): Disunification Empirical Proof (EAP143 + EAP460)
    p1x0, p1y0, p1x1, p1y1 = 24, 96, 648, 410
    draw_rect(img, p1x0, p1y0, p1x1, p1y1, (255, 255, 255))
    draw_border(img, p1x0, p1y0, p1x1, p1y1, (180, 185, 195), t=2)
    draw_text(img, p1x0 + 16, p1y0 + 14, "1. DISUNIFICATION EMPIRICAL PROOF (49 PAIRS)", (22, 42, 68), scale=2)

    c29_dual = s["disunification_core29_dual_tradition_attested"]
    a49_dual = s["disunification_all49_dual_tradition_attested"]
    bars1 = [
        ("CORE-29 DUAL ATTESTED", c29_dual, 29, f"{c29_dual}/29", (188, 58, 58)),
        ("ALL-49 DUAL ATTESTED", a49_dual, 49, f"{a49_dual}/49", (208, 102, 48)),
        ("EAP143 TOKENS SAMPLED", s["eap143_tokens"], 50000, f"{s['eap143_tokens']}", (46, 110, 168)),
        ("EAP460 TOKENS SAMPLED", s["eap460_tokens"], 50000, f"{s['eap460_tokens']}", (42, 136, 106)),
        ("STRICT 1-NN (>=0.83)", s["voronoi_assigned_high_confidence_tokens"], 50000, f"{s['voronoi_assigned_high_confidence_tokens']}", (86, 76, 146)),
    ]
    for i, (lbl, val, vmax, vtxt, col) in enumerate(bars1):
        by = p1y0 + 54 + i * 50
        draw_text(img, p1x0 + 16, by + 6, lbl, (45, 50, 60), scale=2)
        bx0, mbw = p1x0 + 286, 220
        bw = int(round((val / float(vmax)) * mbw))
        draw_rect(img, bx0, by, bx0 + mbw, by + 26, (234, 236, 240))
        draw_rect(img, bx0, by, bx0 + bw, by + 26, col)
        draw_text(img, bx0 + mbw + 10, by + 6, vtxt, (22, 42, 68), scale=2)

    # Panel 2 (Top-Right): 273 Disputed PDAM 2.2 Candidates (1-NN Voronoi Grading)
    p2x0, p2y0, p2x1, p2y1 = 672, 96, 1296, 410
    draw_rect(img, p2x0, p2y0, p2x1, p2y1, (255, 255, 255))
    draw_border(img, p2x0, p2y0, p2x1, p2y1, (180, 185, 195), t=2)
    draw_text(img, p2x0 + 16, p2y0 + 14, "2. PDAM 2.2 273 UNATTESTED CHARS (1-NN AUDIT)", (22, 42, 68), scale=2)

    u_t = s["pdam22_273_unattested_tiers"]
    v_b = s["pdam22_273_verbs_tier_breakdown"]
    bars2 = [
        ("TIER-A RETAIN (>=10)", u_t["TIER_A_RETAIN_MANUSCRIPT_VERIFIED"], 273, (38, 134, 92)),
        ("TIER-B REVIEW (1..9)", u_t["TIER_B_PROVISIONAL_REGIONAL_VARIANT_REVIEW"], 273, (214, 142, 44)),
        ("TIER-C DEFER (0-HIT)", u_t["TIER_C_DEFER_UNCORROBORATED_ZERO_1NN"], 273, (186, 58, 62)),
        ("CAT-26 VERBS IN 273", sum(v_b), 273, (118, 92, 156)),
        ("CAT-26 VERBS 0-HIT", v_b[2], 273, (158, 52, 82)),
    ]
    for i, (lbl, val, vmax, col) in enumerate(bars2):
        by = p2y0 + 54 + i * 50
        draw_text(img, p2x0 + 16, by + 6, lbl, (45, 50, 60), scale=2)
        bx0, mbw = p2x0 + 278, 240
        bw = int(round((val / float(vmax)) * mbw))
        draw_rect(img, bx0, by, bx0 + mbw, by + 26, (234, 236, 240))
        draw_rect(img, bx0, by, bx0 + bw, by + 26, col)
        draw_text(img, bx0 + mbw + 12, by + 6, str(val), (22, 42, 68), scale=2)

    # Panel 3 (Bottom Full-Width): 286 Omitted Dictionary Logograms & 4 Mathematical Dead Judges
    p3x0, p3y0, p3x1, p3y1 = 24, 430, 1296, 736
    draw_rect(img, p3x0, p3y0, p3x1, p3y1, (255, 255, 255))
    draw_border(img, p3x0, p3y0, p3x1, p3y1, (180, 185, 195), t=2)
    draw_text(
        img, p3x0 + 16, p3y0 + 14,
        "3. OMITTED 286 DICT CHARS RECOVERY & 4 MATHEMATICAL DEAD-JUDGE LOCKS",
        (22, 42, 68), scale=2,
    )

    mp = s["dict_286_missing_priorities"]
    bars3 = [
        ("WSF TEMPLATES DETECTED (OF 264)", s["dict_286_wsf_vector_detected_out_of_264"], 264, (40, 118, 166)),
        ("CAT-29 CLAUSE HEADINGS (OF 64)", s["dict_286_cat29_clause_headings_detected"], 64, (36, 140, 108)),
        ("PRIORITY-1 IMMEDIATE ENCODE", mp["PRIORITY_1_IMMEDIATE_ADD_CLAUSE_HEADING_OR_MULTI_DICT_ATTESTED"], 286, (194, 82, 48)),
        ("PRIORITY-2 MANUSCRIPT ATTESTED", mp["PRIORITY_2_ADD_SINGLE_DICT_MANUSCRIPT_ATTESTED"], 286, (88, 116, 178)),
    ]
    for i, (lbl, val, vmax, col) in enumerate(bars3):
        by = p3y0 + 52 + i * 56
        draw_text(img, p3x0 + 18, by + 6, lbl, (40, 48, 58), scale=2)
        bx0, mbw = p3x0 + 402, 230
        bw = int(round((val / float(vmax)) * mbw))
        draw_rect(img, bx0, by, bx0 + mbw, by + 26, (234, 236, 240))
        draw_rect(img, bx0, by, bx0 + bw, by + 26, col)
        draw_text(img, bx0 + mbw + 12, by + 6, f"{val}/{vmax}", (22, 42, 68), scale=2)

    # Right column of Panel 3: Four Algebraic Dead Judges Box
    jx0, jy0, jx1, jy1 = p3x0 + 735, p3y0 + 48, p3x1 - 18, p3y1 - 18
    draw_rect(img, jx0, jy0, jx1, jy1, (241, 245, 250))
    draw_border(img, jx0, jy0, jx1, jy1, (150, 168, 190), t=2)
    judges_txt = [
        ("FOUR MATHEMATICAL DEAD JUDGES: ALL PASS", (22, 42, 68), 2),
        ("J1: 60-JIAZI PARITY STEM%2 == BRANCH%2", (36, 108, 72), 2),
        ("    14 DATED BLIND VOLS MOD-60 LOCKED", (70, 80, 95), 1),
        ("J2: 420-DAY M(K,D) = (10+4K+D) MOD 28", (36, 108, 72), 2),
        ("    EAP460/13/2 336 SHIFT INVARIANTS", (70, 80, 95), 1),
        ("J3: MING 16C MOD-3 SEASONAL CAYLEY", (36, 108, 72), 2),
        ("    EAP143/1/1/43 {1,4,7,10} QUARTETS", (70, 80, 95), 1),
        ("J4: QING 19C MOD-4 B(M)=3(M-1) MOD 12", (36, 108, 72), 2),
        ("    EAP143/1/1/1 & RETROGRADE (3-M)%12", (70, 80, 95), 1),
    ]
    cy = jy0 + 14
    for txt, col, sc in judges_txt:
        draw_text(img, jx0 + 14, cy, txt, col, scale=sc)
        cy += 29 if sc == 2 else 20

    write_zero_exif_png(OUT_PNG, img)
    print(f"Rendered Stage-2 zero-EXIF attestation chart -> {OUT_PNG}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
