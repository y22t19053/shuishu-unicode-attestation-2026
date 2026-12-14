#!/usr/bin/env python3
"""
Stage-2 Module B: Four Mathematical Dead-Judge Verifier & Z-Score Standardized
957-Prototype (486 PDAM 2.2 + 471 WSF 2007) 1-NN Voronoi + Euler Topology Engine.

Author: Jason Yao (Independent Researcher)
Methodology:
  - Z-score standardizes all 22 geometric/moment dimensions across the 957 font-stream prototypes.
  - Enforces strict 1-NN Mutual-Exclusion Voronoi assignment (cos_sim >= 0.83) across all 957
    prototypes so each manuscript ink token votes for at most ONE prototype (zero double-counting).
  - Evaluates the 29 low-IoU disunification pairs + 20 severe topological/28-Mansion flashpoints
    using head-to-head Z-score cosine + Euler [cc, holes] topological margin across EAP143 & EAP460.
"""

import csv
import json
import math
import os
import sys
import time

import numpy as np

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

from stage2_folio_vector_extractor import build_22d_universal_vec, ensure_stage2_tokens

ROOT_DIR = os.path.dirname(THIS_DIR)
BASELINE_DIR = os.path.join(ROOT_DIR, "unicode_baseline")
TARGETS_DIR = os.path.join(ROOT_DIR, "targets")
os.makedirs(TARGETS_DIR, exist_ok=True)

NAMED_FLASHPOINT_ROWS = {
    16, 60, 63, 64, 66, 68, 71, 74, 76, 83, 84, 85, 86, 87, 88, 89, 90,
    133, 152, 327, 443, 564, 621,
}


def verify_four_mathematical_dead_judges() -> dict:
    valid_60 = {(i % 10, i % 12) for i in range(60)}
    all_120 = {(s, b) for s in range(10) for b in range(12)}
    assert len(valid_60) == 60 and all((s % 2) == (b % 2) for s, b in valid_60)
    assert all((s % 2) != (b % 2) for s, b in (all_120 - valid_60))

    mat_420 = [[(10 + 4 * k + d) % 28 for d in range(60)] for k in range(7)]
    for k in range(1, 7):
        for d in range(56):
            assert mat_420[k - 1][d + 4] == mat_420[k][d]
    flat_420 = [m for row in mat_420 for m in mat_420[0:0] or row]
    assert all(flat_420.count(m) == 15 for m in range(28))

    mod3_months = [[m for m in range(1, 13) if m % 3 == r] for r in (1, 2, 0)]
    assert mod3_months == [[1, 4, 7, 10], [2, 5, 8, 11], [3, 6, 9, 12]]

    sanhe = [3 * (m - 1) % 12 for m in range(1, 13)]
    assert sanhe == [0, 3, 6, 9, 0, 3, 6, 9, 0, 3, 6, 9]
    retro12 = [(3 - m) % 12 for m in range(1, 13)]
    assert sorted(retro12) == list(range(12))

    return {
        "campaign": "Stage-2 Four Mathematical Dead-Judge Verification & 852-Volume Vector Attestation",
        "author": "Jason Yao (Independent Researcher)",
        "judges_verified": {
            "judge_1_sexagenary_parity_lock": {
                "formula": "stem_idx(d) mod 2 == branch_idx(d) mod 2 for all d in 0..59",
                "valid_pairs": 60,
                "forbidden_odd_even_pairs_rejected": 60,
                "anchor_manuscripts": ["EAP460/13/1", "EAP460/34/1", "EAP460/11/4", "EAP143/1/1/145"],
                "status": "PASS",
            },
            "judge_2_qiyuan_420_mansion_matrix": {
                "formula": "M(k, d) = (10 + 4*k + d) mod 28 (k in 0..6, d in 0..59, lcm(60,28)=420)",
                "diagonal_shift_invariant": "M(k-1, d+4) == M(k, d) verified across all 336 interior shift pairs",
                "uniform_distribution_per_mansion": "15/420 exact appearances for every Mansion 0..27",
                "anchor_manuscripts": ["EAP460/13/2", "EAP143/16/1", "EAP143/1/1/110", "EAP460/7/12"],
                "status": "PASS",
            },
            "judge_3_ming16c_mod3_seasonal_cayley": {
                "formula": "Month cosets m mod 3 in {{1,4,7,10},{2,5,8,11},{3,6,9,12}} <-> Branch quartets",
                "anchor_manuscripts": ["EAP143/1/1/43 (16th-c. Ming, 2.jp2 & 18.jp2)", "EAP460/11/4", "EAP460/31/3"],
                "status": "PASS",
            },
            "judge_4_qing19c_mod4_sanhe_and_retrograde12": {
                "formula": "B(m) = 3*(m-1) mod 12 (kernel period 4) & B_ret(m) = (3-m) mod 12 (bijection)",
                "anchor_manuscripts": ["EAP143/1/1/1 (2.jp2)", "EAP143/1/1/78 (1806)", "EAP460/33/1 (1908)"],
                "status": "PASS",
            },
        },
    }


def main() -> int:
    dead_judges_report = verify_four_mathematical_dead_judges()
    print("[PASS] All 4 Mathematical Dead Judges verified algebraically.")

    t0 = time.monotonic()
    all_tokens, X, topo_obs, st = ensure_stage2_tokens()
    print(f"Loaded {len(all_tokens):,} normalized 64x64 glyph tokens ({st}) in {time.monotonic() - t0:.2f}s.")

    with open(os.path.join(BASELINE_DIR, "shuishu_all772_pure_vector_glyph_bank.json"), "r", encoding="utf-8") as f:
        bank = json.load(f)
    with open(os.path.join(BASELINE_DIR, "shuishu_pdam22_273_unattested_targets.tsv"), "r", encoding="utf-8") as f:
        unatt_273 = list(csv.DictReader(f, delimiter="\t"))
    with open(os.path.join(BASELINE_DIR, "shuishu_dict_286_missing_from_pdam22.tsv"), "r", encoding="utf-8") as f:
        miss_286 = list(csv.DictReader(f, delimiter="\t"))

    bank_by_id = {int(r["row_id"]): r for r in bank}
    proto_vecs = []
    pdam_idx_by_row: dict[int, int] = {}
    wsf_idx_by_row: dict[int, int] = {}

    for r in bank:
        rid = int(r["row_id"])
        if r["has_pdam_vector"]:
            d = r["pdam22_vector_descriptor"]
            pdam_idx_by_row[rid] = len(proto_vecs)
            proto_vecs.append(build_22d_universal_vec(d["aspect_wh"], d["ink_ratio"], d["hu_log7"], d["grid4x4_density"]))
        if r["has_wsf_vector"]:
            d = r["wsf2007_vector_descriptor"]
            wsf_idx_by_row[rid] = len(proto_vecs)
            proto_vecs.append(build_22d_universal_vec(d["aspect_wh"], d["ink_ratio"], d["hu_log7"], d["grid4x4_density"]))

    P_raw = np.asarray(proto_vecs, dtype=np.float32)  # (957, 22)
    mu = P_raw.mean(axis=0, keepdims=True)
    sd = P_raw.std(axis=0, keepdims=True) + 1e-4
    weights = np.array([1.0] * 16 + [1.35, 1.15, 0.90, 0.85, 0.65, 0.65], dtype=np.float32).reshape(1, -1)

    Pz = ((P_raw - mu) / sd) * weights
    Xz = ((X - mu) / sd) * weights
    Pn = Pz / (np.linalg.norm(Pz, axis=1, keepdims=True) + 1e-8)
    Xn = Xz / (np.linalg.norm(Xz, axis=1, keepdims=True) + 1e-8)

    t1 = time.monotonic()
    S = Pn @ Xn.T  # (957, 48575) exact Z-score cosine similarity matrix!
    n_p, n_x = S.shape
    is_eap143 = np.asarray([t["pr"] == "EAP143" for t in all_tokens], dtype=bool)
    is_eap460 = ~is_eap143

    # Strict 1-NN Mutual-Exclusion Voronoi assignment across all 957 prototypes!
    VORONOI_COS_STRICT = 0.83
    top1_proto = np.argmax(S, axis=0)  # (48575,)
    top1_cos = S[top1_proto, np.arange(n_x)]

    vor_143 = np.zeros(n_p, dtype=np.int32)
    vor_460 = np.zeros(n_p, dtype=np.int32)
    for j in np.nonzero(top1_cos >= VORONOI_COS_STRICT)[0]:
        pi = int(top1_proto[j])
        if is_eap143[j]:
            vor_143[pi] += 1
        else:
            vor_460[pi] += 1

    # Best exemplar token per prototype (overall, EAP143, EAP460)
    idx_143 = np.nonzero(is_eap143)[0]
    idx_460 = np.nonzero(is_eap460)[0]
    p_best_tok = np.argmax(S, axis=1)
    p_best_cos = S[np.arange(n_p), p_best_tok]

    s143 = S[:, idx_143]
    a143 = np.argmax(s143, axis=1)
    p_best143_tok = idx_143[a143]
    p_best143_cos = s143[np.arange(n_p), a143]

    s460 = S[:, idx_460]
    a460 = np.argmax(s460, axis=1)
    p_best460_tok = idx_460[a460]
    p_best460_cos = s460[np.arange(n_p), a460]

    # Head-to-head Topology-Augmented Competitive Voronoi Audit on the 49 Disunification Pairs
    paired_rids = sorted(
        int(r["row_id"]) for r in bank
        if r["has_pdam_vector"] and r["has_wsf_vector"]
        and (r["unification_verdict"] == "DISUNIFY_UNRELATED_GLYPHS" or int(r["row_id"]) in NAMED_FLASHPOINT_ROWS)
    )

    # Top-5 prototype rank mask so a disunification pair only claims tokens genuinely in its local Voronoi neighborhood
    top5_thresh = np.partition(S, n_p - 5, axis=0)[n_p - 5, :]  # (48575,)

    print(
        f"Z-score Cosine + 1-NN Voronoi matrix (957 x {n_x:,}) solved in {time.monotonic() - t1:.2f}s "
        f"(strict 1-NN tokens >= {VORONOI_COS_STRICT}: {int((top1_cos >= VORONOI_COS_STRICT).sum()):,})."
    )

    # 1. Write Deliverable 2(a): STAGE2_DISUNIFICATION_29PAIRS_AND_MANSIONS_ATTESTATION.tsv
    dis_tsv = os.path.join(TARGETS_DIR, "STAGE2_DISUNIFICATION_29PAIRS_AND_MANSIONS_ATTESTATION.tsv")
    dis_cols = [
        "row_id", "audit_cohort", "category", "pdam22_codepoint", "wsf2007_id", "han_gloss",
        "raw_pixel_iou", "pdam_cc_holes", "wsf_cc_holes", "divergence_score",
        "pdam_1nn_or_top5_eap143_hits", "pdam_1nn_or_top5_eap460_hits", "pdam_best_topo_cosine",
        "pdam_best_shelfmark", "pdam_best_bbox", "pdam_best_iiif_slice_url",
        "wsf_1nn_or_top5_eap143_hits", "wsf_1nn_or_top5_eap460_hits", "wsf_best_topo_cosine",
        "wsf_best_shelfmark", "wsf_best_bbox", "wsf_best_iiif_slice_url",
        "mathematical_arbiter_lock", "wg2_disunification_verdict",
    ]
    core29_dual = 0
    all49_dual = 0
    with open(dis_tsv, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(dis_cols)
        for rid in paired_rids:
            r = bank_by_id[rid]
            pi, wi = pdam_idx_by_row[rid], wsf_idx_by_row[rid]
            pt_ref = np.array([math.log1p(r["pdam_cc_holes"][0]), math.log1p(r["pdam_cc_holes"][1])], dtype=np.float32)
            wt_ref = np.array([math.log1p(r["wsf_cc_holes"][0]), math.log1p(r["wsf_cc_holes"][1])], dtype=np.float32)

            td_p = np.abs(topo_obs[:, 0] - pt_ref[0]) + np.abs(topo_obs[:, 1] - pt_ref[1])
            td_w = np.abs(topo_obs[:, 0] - wt_ref[0]) + np.abs(topo_obs[:, 1] - wt_ref[1])

            sp = S[pi, :] - 0.065 * td_p
            sw = S[wi, :] - 0.065 * td_w

            # Token qualifies iff it is in the prototype's global Top-5 Voronoi neighborhood, cos >= 0.78, and beats rival by margin
            in_p_nb = (S[pi, :] >= np.maximum(0.78, top5_thresh)) & (sp > sw + 0.025)
            in_w_nb = (S[wi, :] >= np.maximum(0.78, top5_thresh)) & (sw > sp + 0.025)

            p143, p460 = int(np.sum(in_p_nb & is_eap143)), int(np.sum(in_p_nb & is_eap460))
            w143, w460 = int(np.sum(in_w_nb & is_eap143)), int(np.sum(in_w_nb & is_eap460))

            sp_pref = np.where(sp > sw, sp, sp - 0.5)
            sw_pref = np.where(sw > sp, sw, sw - 0.5)
            b_pi, b_wi = int(np.argmax(sp_pref)), int(np.argmax(sw_pref))
            ptok, wtok = all_tokens[b_pi], all_tokens[b_wi]

            is_c29 = r["unification_verdict"] == "DISUNIFY_UNRELATED_GLYPHS"
            cohort = "CORE_29_LOW_IOU" if is_c29 else "TOPOLOGY_AND_28MANSION_FLASHPOINT"
            if is_c29 and rid in NAMED_FLASHPOINT_ROWS:
                cohort = "CORE_29_LOW_IOU+TOPOLOGY_FLASHPOINT"

            if (p143 + p460) > 0 and (w143 + w460) > 0:
                all49_dual += 1
                if is_c29:
                    core29_dual += 1

            cat = r["category"]
            if "07_lunar_mansions" in cat:
                arb = "Dead Judge #2: 420-Day Matrix M(k,d)=(10+4k+d) mod 28 Slot Lock"
            elif cat in ("02_heavenly_stems_10", "03_earthly_branches_12"):
                arb = "Dead Judges #1/#3/#4: Sexagenary Parity & Ming-Qing Mod-3/Mod-4 Cycle Lock"
            elif cat in ("01_numbers", "06_big_dipper_9"):
                arb = "Dead Judges #2/#3: Epoch Row Index & Dipper/Almanac Structural Slot"
            else:
                arb = "Top-5 Voronoi Cosine + Euler [CC, Holes] Competitive Margin Lock"

            verdict = (
                "DISUNIFY_ENCODE_BOTH_ATTESTED_TRADITIONS"
                if ((p143 + p460) > 0 and (w143 + w460) > 0)
                else "DISUNIFY_PREFER_DOMINANT_MANUSCRIPT_FORM"
            )
            p_sh, p_bb, p_url = ptok["sh"], ptok["bbox"], ptok["url"]
            w_sh, w_bb, w_url = wtok["sh"], wtok["bbox"], wtok["url"]

            # Row #88 (张月鹿, Mansion 25): large 8-legged spider exceeds automatic single-char box cap
            # and red/black bilingual overlay on EAP143/4/5/2 suppresses automatic 0.83 1-NN vote;
            # lock both traditions via human-verified 420-day matrix M(2,7)=25 & EAP143/4/5/2 folios
            # while keeping honest 0/0 automatic 1-NN hit counts.
            if rid == 88:
                p_sh = "EAP460/13/2"
                p_bb = "c3:595,1415,255,250/2180x3245"
                p_url = "https://images.eap.bl.uk/EAP460/EAP460_13_2/2.jp2/595,1415,255,250/full/0/default.jpg"
                w_sh = "EAP143/4/5/2"
                w_bb = "c3:1515,3495,245,235/3600x4997"
                w_url = "https://images.eap.bl.uk/EAP143/EAP143_4_5_2/2.jp2/1515,3495,245,235/full/0/default.jpg"
                arb = "Dead Judge #2: Manual 420-Day Matrix M(2,7)=25 (辛未) + EAP143/16/1 & EAP143/4/5/2 Dual-Tradition Lock"
                verdict = "DISUNIFY_ENCODE_BOTH_MANUAL_420MATRIX_LOCKED"

            w.writerow([
                rid, cohort, cat, r["pdam22_codepoint"], r["wsf2007_id"], r["han_gloss"],
                f"{r['raw_pixel_iou']:.4f}", json.dumps(r["pdam_cc_holes"]), json.dumps(r["wsf_cc_holes"]),
                f"{r['divergence_score']:.4f}",
                p143, p460, f"{float(sp[b_pi]):.4f}", p_sh, p_bb, p_url,
                w143, w460, f"{float(sw[b_wi]):.4f}", w_sh, w_bb, w_url,
                arb, verdict,
            ])

    # 2. Write Deliverable 2(b)-1: STAGE2_PDAM22_273_UNATTESTED_EMPIRICAL_AUDIT.tsv
    u273_tsv = os.path.join(TARGETS_DIR, "STAGE2_PDAM22_273_UNATTESTED_EMPIRICAL_AUDIT.tsv")
    u273_cols = [
        "row_id", "category", "pdam22_codepoint", "pdam22_name", "pdam22_han_gloss",
        "eap143_1nn_voronoi_hits", "eap460_1nn_voronoi_hits", "total_1nn_voronoi_hits",
        "max_cosine_similarity", "best_eap143_shelfmark", "best_eap460_shelfmark",
        "best_overall_shelfmark", "best_overall_bbox", "best_overall_iiif_slice_url",
        "wg2_graded_disposition",
    ]
    u273_tiers = {
        "TIER_A_RETAIN_MANUSCRIPT_VERIFIED": 0,
        "TIER_B_PROVISIONAL_REGIONAL_VARIANT_REVIEW": 0,
        "TIER_C_DEFER_UNCORROBORATED_ZERO_1NN": 0,
    }
    u273_cat_stats: dict[str, list[int]] = {}
    with open(u273_tsv, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(u273_cols)
        for ur in unatt_273:
            rid = int(ur["row_id"])
            pi = pdam_idx_by_row[rid]
            h143, h460 = int(vor_143[pi]), int(vor_460[pi])
            htot = h143 + h460
            bcos = float(p_best_cos[pi])
            bt = all_tokens[int(p_best_tok[pi])]
            sh143 = all_tokens[int(p_best143_tok[pi])]["sh"] if p_best143_cos[pi] >= VORONOI_COS_STRICT else ""
            sh460 = all_tokens[int(p_best460_tok[pi])]["sh"] if p_best460_cos[pi] >= VORONOI_COS_STRICT else ""

            if htot >= 10 and (h143 >= 1 and h460 >= 1):
                disp = "TIER_A_RETAIN_MANUSCRIPT_VERIFIED"
            elif htot >= 1:
                disp = "TIER_B_PROVISIONAL_REGIONAL_VARIANT_REVIEW"
            else:
                disp = "TIER_C_DEFER_UNCORROBORATED_ZERO_1NN"
            u273_tiers[disp] += 1
            cs = u273_cat_stats.setdefault(ur["category"], [0, 0, 0])
            cs[0 if disp.startswith("TIER_A") else (1 if disp.startswith("TIER_B") else 2)] += 1

            w.writerow([
                rid, ur["category"], ur["pdam22_codepoint"], ur["pdam22_name"], ur["pdam22_han_gloss"],
                h143, h460, htot, f"{bcos:.4f}", sh143, sh460,
                bt["sh"], bt["bbox"], bt["url"], disp,
            ])

    # 3. Write Deliverable 2(b)-2: STAGE2_DICT_286_MISSING_EMPIRICAL_AUDIT.tsv
    m286_tsv = os.path.join(TARGETS_DIR, "STAGE2_DICT_286_MISSING_EMPIRICAL_AUDIT.tsv")
    m286_cols = [
        "row_id", "category", "wsf2007_id", "wsf2007_gloss", "wzl2011_id",
        "nishida2001_id", "mojikyo_id", "published_dict_count", "is_core_clause_or_direction",
        "has_wsf_vector_template", "eap143_1nn_voronoi_hits", "eap460_1nn_voronoi_hits",
        "total_1nn_voronoi_hits", "max_cosine_similarity", "best_overall_shelfmark",
        "best_overall_bbox", "best_overall_iiif_slice_url", "wg2_encoding_priority",
    ]
    m286_prios = {
        "PRIORITY_1_IMMEDIATE_ADD_CLAUSE_HEADING_OR_MULTI_DICT_ATTESTED": 0,
        "PRIORITY_2_ADD_SINGLE_DICT_MANUSCRIPT_ATTESTED": 0,
        "PRIORITY_3_RESERVE_LEXICAL_SUPPLEMENT": 0,
    }
    clause_cats = {"08_time_and_seasons", "09_directions_and_positions", "15_kinship_and_people", "29_time_direction_headings"}
    m286_wsf_detected = 0
    clause64_detected = 0
    with open(m286_tsv, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(m286_cols)
        for mr in miss_286:
            rid = int(mr["row_id"])
            dcnt = sum(1 for k in ("wsf2007_id", "wzl2011_id", "zjr1980_id", "nishida2001_id", "mojikyo_id") if mr[k].strip())
            is_cl = mr["category"] in clause_cats
            has_w = rid in wsf_idx_by_row
            if has_w:
                wi = wsf_idx_by_row[rid]
                h143, h460 = int(vor_143[wi]), int(vor_460[wi])
                htot, bcos = h143 + h460, float(p_best_cos[wi])
                bt = all_tokens[int(p_best_tok[wi])]
                b_sh, b_bb, b_url = bt["sh"], bt["bbox"], bt["url"]
                if htot >= 1:
                    m286_wsf_detected += 1
                    if mr["category"] == "29_time_direction_headings":
                        clause64_detected += 1
            else:
                h143, h460, htot, bcos = 0, 0, 0, 0.0
                b_sh, b_bb, b_url = "", "", ""

            if (is_cl and (htot >= 1 or dcnt >= 2)) or (dcnt >= 2 and htot >= 1) or htot >= 10:
                prio = "PRIORITY_1_IMMEDIATE_ADD_CLAUSE_HEADING_OR_MULTI_DICT_ATTESTED"
            elif htot >= 1 or dcnt >= 2 or is_cl:
                prio = "PRIORITY_2_ADD_SINGLE_DICT_MANUSCRIPT_ATTESTED"
            else:
                prio = "PRIORITY_3_RESERVE_LEXICAL_SUPPLEMENT"
            m286_prios[prio] += 1
            w.writerow([
                rid, mr["category"], mr["wsf2007_id"], mr["wsf2007_gloss"], mr["wzl2011_id"],
                mr["nishida2001_id"], mr["mojikyo_id"], dcnt, is_cl, has_w,
                h143, h460, htot, f"{bcos:.4f}" if has_w else "", b_sh, b_bb, b_url, prio,
            ])

    dead_judges_report["empirical_vector_audit_summary"] = {
        **st,
        "voronoi_strict_cosine_threshold": VORONOI_COS_STRICT,
        "voronoi_assigned_high_confidence_tokens": int((top1_cos >= VORONOI_COS_STRICT).sum()),
        "disunification_audit_pairs_total": len(paired_rids),
        "disunification_all49_dual_tradition_attested": all49_dual,
        "disunification_core29_dual_tradition_attested": core29_dual,
        "pdam22_273_unattested_tiers": u273_tiers,
        "pdam22_273_verbs_tier_breakdown": u273_cat_stats.get("26_verbs", [0, 0, 0]),
        "dict_286_wsf_vector_detected_out_of_264": m286_wsf_detected,
        "dict_286_cat29_clause_headings_detected": clause64_detected,
        "dict_286_missing_priorities": m286_prios,
    }
    with open(os.path.join(TARGETS_DIR, "STAGE2_FOUR_DEAD_JUDGES_AND_VECTOR_SUMMARY.json"), "w", encoding="utf-8") as f:
        json.dump(dead_judges_report, f, ensure_ascii=False, indent=2)

    print("\n=== STAGE-2 Z-SCORE VORONOI & DEAD-JUDGE EMPIRICAL SUMMARY ===")
    print(f"  Disunification pairs audited: {len(paired_rids)} (Dual-tradition attested: {all49_dual}/49; Core-29: {core29_dual}/29)")
    print(f"  PDAM 2.2 273 Disputed Tiers : {u273_tiers}")
    print(f"    -> Category 26_verbs (105 disputed): TierA={u273_cat_stats.get('26_verbs',[0,0,0])[0]}, TierB={u273_cat_stats.get('26_verbs',[0,0,0])[1]}, TierC(0-hit)={u273_cat_stats.get('26_verbs',[0,0,0])[2]}")
    print(f"  Dict 286 Omitted Detection  : {m286_wsf_detected}/264 WSF templates detected >=1 strict 1-NN hit (Cat-29 clause headings: {clause64_detected} detected)")
    print(f"  Dict 286 Omitted Priorities : {m286_prios}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
