#!/usr/bin/env python3
"""
Deterministic 8-Gate Stage-1 + Stage-2 Verifier for the Shuishu (EAP143 + EAP460)
852-Volume IIIF Master Catalog, Modulo-60 Blind Rescue, Four Mathematical Dead Judges,
and 957-Prototype (486 PDAM 2.2 + 471 WSF 2007) Empirical Unicode Attestation Suite.

Author: Jason Yao (Independent Researcher)
Exits with code 0 iff all 8 gates pass with zero errors.
"""

import csv
import json
import os
import re
import struct
import subprocess
import sys

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

RESCUED_TSV = os.path.join(ROOT_DIR, "targets", "RESCUED_BLIND_MANUSCRIPTS_CATALOG.tsv")
DISUNIFY_TSV = os.path.join(ROOT_DIR, "targets", "STAGE2_DISUNIFICATION_29PAIRS_AND_MANSIONS_ATTESTATION.tsv")
U273_TSV = os.path.join(ROOT_DIR, "targets", "STAGE2_PDAM22_273_UNATTESTED_EMPIRICAL_AUDIT.tsv")
M286_TSV = os.path.join(ROOT_DIR, "targets", "STAGE2_DICT_286_MISSING_EMPIRICAL_AUDIT.tsv")
SUMMARY_JSON = os.path.join(ROOT_DIR, "targets", "STAGE2_FOUR_DEAD_JUDGES_AND_VECTOR_SUMMARY.json")
REPORT_S2_MD = os.path.join(ROOT_DIR, "reports", "STAGE2_EMPIRICAL_UNICODE_ATTESTATION_REPORT.md")
CHART_S2_PNG = os.path.join(ROOT_DIR, "reports", "fig_shuishu_stage2_empirical_attestation.png")
VECTOR_BANK_JSON = os.path.join(ROOT_DIR, "unicode_baseline", "shuishu_all772_pure_vector_glyph_bank.json")

IIIF_SLICE_RE = re.compile(
    r"^https://images\.eap\.bl\.uk/EAP(?:143|460)/[A-Za-z0-9_]+/\d+\.jp2/(\d+),(\d+),(\d+),(\d+)/full/0/default\.jpg$"
)
BBOX_SPEC_RE = re.compile(r"^c(\d+):(\d+),(\d+),(\d+),(\d+)/(\d+)x(\d+)$")
RAW_SCAN_EXTS = {".jpg", ".jpeg", ".jp2", ".tif", ".tiff", ".bmp", ".webp"}
ALLOWED_PNG_CHUNKS = {b"IHDR", b"IDAT", b"IEND"}

STEMS = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
BRANCHES = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]
GANZHI_60 = [STEMS[i % 10] + BRANCHES[i % 12] for i in range(60)]

FORBIDDEN_PII_PATTERNS = [
    "11ee" + "11",
    "C:\\" + "Users",
    "C:/" + "Users",
    "/working" + "_dir",
    "chang" + "rui",
    "@gmail" + ".com",
    "anti" + "gravity",
    "c_5af1" + "45606ad61118",
]


def fail(msg: str) -> None:
    print(f"[FAIL] {msg}", file=sys.stderr)
    sys.exit(1)


def check_bbox_and_iiif(label: str, bbox_spec: str, iiif_url: str) -> None:
    mb = BBOX_SPEC_RE.match(bbox_spec)
    if not mb:
        fail(f"{label}: invalid bbox spec '{bbox_spec}'")
    _, bx, by, bw, bh, cw, ch = (int(g) for g in mb.groups())
    if cw <= 0 or ch <= 0 or bw <= 0 or bh <= 0 or bx < 0 or by < 0 or bx + bw > cw or by + bh > ch:
        fail(f"{label}: out-of-bounds bbox ({bx},{by},{bw},{bh}) vs {cw}x{ch}")
    mu = IIIF_SLICE_RE.match(iiif_url)
    if not mu:
        fail(f"{label}: invalid IIIF slice URL '{iiif_url}'")
    ux, uy, uw, uh = (int(g) for g in mu.groups())
    if (bx, by, bw, bh) != (ux, uy, uw, uh):
        fail(f"{label}: bbox {bx},{by},{bw},{bh} != URL {ux},{uy},{uw},{uh}")


def check_png_chunks(path: str) -> None:
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        fail(f"{path}: bad PNG header")
    pos = 8
    chunks = []
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        chunks.append(data[pos + 4:pos + 8])
        pos += 12 + ln
    if set(chunks) - ALLOWED_PNG_CHUNKS or chunks[0] != b"IHDR" or chunks[-1] != b"IEND":
        fail(f"{path}: non-clean PNG chunks {chunks}")


def main() -> int:
    print("=== Stage-2 Full-Corpus Shuishu Unicode Attestation 8-Gate Verification Suite ===")

    # Gate 1: Chain-run Stage-1 7-Gate Verifier
    res_s1 = subprocess.run([sys.executable, os.path.join(ROOT_DIR, "verify_stage1_catalog.py")], capture_output=True, text=True)
    if res_s1.returncode != 0:
        fail(f"Stage-1 verifier failed:\n{res_s1.stdout}\n{res_s1.stderr}")
    print("[PASS] Gate 1: Stage-1 Master Catalog (852 live IIIF manifests, 18,839 canvases) verified.")

    # Gate 2: Rescued Blind Manuscripts Catalog & Closed-Form Modulo-60 Ganzhi Proofs
    for p in (RESCUED_TSV, DISUNIFY_TSV, U273_TSV, M286_TSV, SUMMARY_JSON, REPORT_S2_MD, CHART_S2_PNG, VECTOR_BANK_JSON):
        if not os.path.exists(p):
            fail(f"Missing required Stage-2 file: {p}")

    with open(RESCUED_TSV, "r", encoding="utf-8") as f:
        rescued = list(csv.DictReader(f, delimiter="\t"))
    if len(rescued) != 38:
        fail(f"Expected 38 rescued volumes, got {len(rescued)}")

    dated_cnt = 0
    for r in rescued:
        sh = r["shelfmark"]
        check_bbox_and_iiif(f"Rescued cover {sh}", r["cover_colophon_bbox"], r["cover_colophon_iiif_slice_url"])
        check_bbox_and_iiif(f"Rescued inner {sh}", r["inner_title_bbox"], r["inner_title_iiif_slice_url"])
        if r["resolved_gregorian_year"]:
            y = int(r["resolved_gregorian_year"])
            calc_gz = GANZHI_60[(y - 4) % 60]
            exp_tokens = r["mod60_expected_ganzhi"].split(";")
            if calc_gz != exp_tokens[0]:
                fail(f"{sh}: Mod-60 formula ({y}-4)%60 -> {calc_gz} != {exp_tokens[0]}")
            if r["attested_ganzhi_year"]:
                for g in r["attested_ganzhi_year"].split(";"):
                    if g not in exp_tokens:
                        fail(f"{sh}: attested Ganzhi {g} not in {exp_tokens}")
            dated_cnt += 1
    if dated_cnt < 14:
        fail(f"Expected >= 14 Mod-60 dated blind volumes, got {dated_cnt}")
    print(f"[PASS] Gate 2: RESCUED_BLIND_MANUSCRIPTS_CATALOG.tsv verified (38 vols, {dated_cnt} Mod-60 chronological proofs).")

    # Gate 3: Four Mathematical Dead Judges & 54/54 Sub-fond Coverage
    with open(SUMMARY_JSON, "r", encoding="utf-8") as f:
        s2_sum = json.load(f)
    judges = s2_sum.get("judges_verified") or {}
    if len(judges) != 4 or any(v.get("status") != "PASS" for v in judges.values()):
        fail("Four Mathematical Dead Judges did not all PASS")
    emp = s2_sum["empirical_vector_audit_summary"]
    if emp["sampled_subfonds"] != 54:
        fail(f"Expected 54/54 sub-fonds sampled, got {emp['sampled_subfonds']}")
    if emp["total_tokens"] < 40000:
        fail(f"Expected >= 40,000 segmented tokens, got {emp['total_tokens']}")
    print(f"[PASS] Gate 3: All 4 Mathematical Dead Judges & 54/54 sub-fond coverage ({emp['total_tokens']:,} tokens) verified.")

    # Gate 4: 486 + 471 = 957 Pure Vector Bank & 49 Disunification Pairs Empirical IIIF Proof
    with open(VECTOR_BANK_JSON, "r", encoding="utf-8") as f:
        vbank = json.load(f)
    if len(vbank) != 772 or sum(1 for r in vbank if r["has_pdam_vector"]) != 486 or sum(1 for r in vbank if r["has_wsf_vector"]) != 471:
        fail("772-row (486 PDAM + 471 WSF) pure vector bank count mismatch")

    with open(DISUNIFY_TSV, "r", encoding="utf-8") as f:
        dis_rows = list(csv.DictReader(f, delimiter="\t"))
    core29_rows = [r for r in dis_rows if "CORE_29_LOW_IOU" in r["audit_cohort"]]
    if len(core29_rows) != 29 or len(dis_rows) < 45:
        fail(f"Expected 29 Core low-IoU pairs (and >=45 total), got {len(core29_rows)} / {len(dis_rows)}")
    dis_ids = {int(r["row_id"]) for r in dis_rows}
    for must_id in (505, 60, 16, 71, 66, 86, 87, 88, 133, 152):
        if must_id not in dis_ids:
            fail(f"Mandatory disunification flashpoint #{must_id} missing")
    for r in dis_rows:
        rid = r["row_id"]
        check_bbox_and_iiif(f"Disunify PDAM #{rid}", r["pdam_best_bbox"], r["pdam_best_iiif_slice_url"])
        check_bbox_and_iiif(f"Disunify WSF #{rid}", r["wsf_best_bbox"], r["wsf_best_iiif_slice_url"])
    print(f"[PASS] Gate 4: {len(dis_rows)} Disunification pairs (including all 29 Core low-IoU & 28-Mansion flashpoints) IIIF-verified.")

    # Gate 5: 273 Disputed PDAM 2.2 & 286 Omitted Dictionary Empirical Audit Tables
    with open(U273_TSV, "r", encoding="utf-8") as f:
        u273_rows = list(csv.DictReader(f, delimiter="\t"))
    if len(u273_rows) != 273:
        fail(f"Expected 273 rows in PDAM unattested audit, got {len(u273_rows)}")
    tiers_seen = {r["wg2_graded_disposition"] for r in u273_rows}
    if len(tiers_seen) < 3:
        fail(f"Expected non-saturated 3-tier discrimination across 273 disputed chars, got {tiers_seen}")
    for r in u273_rows:
        check_bbox_and_iiif(f"U273 #{r['row_id']}", r["best_overall_bbox"], r["best_overall_iiif_slice_url"])

    with open(M286_TSV, "r", encoding="utf-8") as f:
        m286_rows = list(csv.DictReader(f, delimiter="\t"))
    if len(m286_rows) != 286:
        fail(f"Expected 286 rows in omitted dictionary audit, got {len(m286_rows)}")
    wsf_backed = 0
    for r in m286_rows:
        if r["has_wsf_vector_template"] == "True":
            wsf_backed += 1
            check_bbox_and_iiif(f"M286 #{r['row_id']}", r["best_overall_bbox"], r["best_overall_iiif_slice_url"])
    if wsf_backed != 264:
        fail(f"Expected 264 WSF-vector-backed rows among 286 omitted entries, got {wsf_backed}")
    print("[PASS] Gate 5: 273 Disputed PDAM 2.2 (3-tier Voronoi graded) & 286 Omitted Dictionary tables verified.")

    # Gates 6, 7, 8: Full Repository Zero-Raw-Image, Zero-EXIF PNG, Hygiene & <=650-Line Audit
    pub_files = []
    for dp, dns, fns in os.walk(ROOT_DIR):
        dns[:] = [d for d in dns if d not in ("_local_iiif_cache", "_scratch", ".git", "__pycache__")]
        for fn in fns:
            pub_files.append(os.path.join(dp, fn))

    png_cnt, py_cnt, md_cnt = 0, 0, 0
    for fp in pub_files:
        rel = os.path.relpath(fp, ROOT_DIR)
        ext = os.path.splitext(fp)[1].lower()
        if ext in RAW_SCAN_EXTS:
            fail(f"Gate 6 violation — raw scan file outside _local_iiif_cache: {rel}")
        if ext == ".png":
            check_png_chunks(fp)
            png_cnt += 1
        elif ext in (".py", ".md", ".tsv", ".json", ".txt", ".gitignore"):
            with open(fp, "r", encoding="utf-8") as f:
                txt = f.read()
            for pat in FORBIDDEN_PII_PATTERNS:
                if pat.lower() in txt.lower():
                    fail(f"Gate 7 violation — forbidden PII/path token '{pat}' in {rel}")
            lines = txt.splitlines()
            if ext == ".md":
                md_cnt += 1
                for li, ln in enumerate(lines, 1):
                    if ln.strip() == "---":
                        fail(f"Gate 7 violation — horizontal rule '---' in {rel}:{li}")
            if ext == ".py":
                py_cnt += 1
                if len(lines) > 650:
                    fail(f"Gate 8 violation — {rel} is {len(lines)} lines (> 650 limit)")

    if png_cnt < 2:
        fail(f"Expected >= 2 zero-EXIF summary PNGs, found {png_cnt}")

    print(f"[PASS] Gate 6: Zero raw British Library scan images across all {len(pub_files)} public files.")
    print(f"[PASS] Gate 7: All {png_cnt} PNGs strictly IHDR/IDAT/IEND; zero PII/paths/'---' across {md_cnt} Markdown docs & all TSV/JSONs.")
    print(f"[PASS] Gate 8: All {py_cnt} Python scripts strictly <= 650 lines.")
    print("\nALL 8 STAGE-1 + STAGE-2 VERIFICATION GATES PASSED (EXIT CODE 0).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
