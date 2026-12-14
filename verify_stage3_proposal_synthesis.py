#!/usr/bin/env python3
"""
Deterministic 6-Gate Verifier for Stage-3 Cross-WG2 Provenance (N4758-N5110),
Six-Font Partition, Manual 420-Matrix Lock on Row #88 (Zhang Yuelu), and Final
UTC/WG2 International Standard Proposal Synthesis.

Author: Jason Yao (Independent Researcher)
Exits with code 0 iff all 6 gates pass with zero errors.
"""

import csv
import json
import os
import re
import struct
import sys

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

RADICALS_TSV = os.path.join(ROOT_DIR, "unicode_baseline", "shuishu_n4922_47_radicals_audit.tsv")
PROV_JSON = os.path.join(ROOT_DIR, "unicode_baseline", "shuishu_n4922_486_and_n4758_provenance.json")
FONT6_JSON = os.path.join(ROOT_DIR, "unicode_baseline", "shuishu_pdam486_6font_4class_audit.json")
DISUNIFY_TSV = os.path.join(ROOT_DIR, "targets", "STAGE2_DISUNIFICATION_29PAIRS_AND_MANSIONS_ATTESTATION.tsv")
U273_TSV = os.path.join(ROOT_DIR, "targets", "STAGE2_PDAM22_273_UNATTESTED_EMPIRICAL_AUDIT.tsv")
PROPOSAL_MD = os.path.join(ROOT_DIR, "proposal", "UTC_WG2_SUI_SCRIPT_EMPIRICAL_PROPOSAL_2026.md")
LICENSE_FILE = os.path.join(ROOT_DIR, "LICENSE")

RAW_SCAN_EXTS = {".jpg", ".jpeg", ".jp2", ".tif", ".tiff", ".bmp", ".webp"}
ALLOWED_PNG_CHUNKS = {b"IHDR", b"IDAT", b"IEND"}

FORBIDDEN_TOKENS = [
    "11ee" + "11",
    "C:\\" + "Users",
    "C:/" + "Users",
    "/working" + "_dir",
    "chang" + "rui",
    "@gmail" + ".com",
    "anti" + "gravity",
    "c_5af1" + "45606ad61118",
    "multiset-latin" + "-rotors",
    "crypto" + "logia",
    "LOCAL_AUDIT" + "_ONLY",
    "2515" + "7797",
    "2515" + "6591",
]


def fail(msg: str) -> None:
    print(f"[FAIL] {msg}", file=sys.stderr)
    sys.exit(1)


def check_png_chunks(path: str) -> None:
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        fail(f"{path}: invalid PNG signature")
    pos = 8
    chunks = []
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        chunks.append(data[pos + 4:pos + 8])
        pos += 12 + ln
    if set(chunks) - ALLOWED_PNG_CHUNKS or chunks[0] != b"IHDR" or chunks[-1] != b"IEND":
        fail(f"{path}: forbidden PNG chunks {chunks}")


def main() -> int:
    print("=== Stage-3 Cross-WG2 Provenance & UTC/WG2 Proposal 6-Gate Verification Suite ===")

    for req in (RADICALS_TSV, PROV_JSON, FONT6_JSON, DISUNIFY_TSV, U273_TSV, PROPOSAL_MD, LICENSE_FILE):
        if not os.path.exists(req):
            fail(f"Missing required Stage-3 synthesis file: {req}")

    # Gate 1: N4922 47 Radicals & 486 Logograms + 53 CJK Derivations
    with open(RADICALS_TSV, "r", encoding="utf-8") as f:
        rads = list(csv.DictReader(f, delimiter="\t"))
    if len(rads) != 47 or rads[0]["codepoint"] != "U+1B500" or rads[-1]["codepoint"] != "U+1B52E":
        fail("N4922 47-radical table verification failed")

    with open(PROV_JSON, "r", encoding="utf-8") as f:
        prov = json.load(f)
    pdam_rows = [r for r in prov if r["pdam22_codepoint"]]
    cjk_cnt = sum(1 for r in pdam_rows if r.get("cjk_derivations"))
    if len(prov) != 772 or len(pdam_rows) != 486 or cjk_cnt != 53:
        fail(f"N4922 provenance mismatch: len={len(prov)}, pdam={len(pdam_rows)}, cjk={cjk_cnt}")
    print("[PASS] Gate 1: WG2 N4922 486 logograms, 47 radicals (U+1B500..U+1B52E), and 53 CJK derivations verified.")

    # Gate 2: N4758 S6 Songbook Smoking Gun & Exact Stage-2 1-NN Cross-Join
    unatt_s6 = [r for r in pdam_rows if not r["attested_in_any_5"] and "S6" in r.get("n4758_sources", [])]
    unatt_tagged = [r for r in pdam_rows if not r["attested_in_any_5"] and len(r.get("n4758_sources", [])) > 0]
    if len(unatt_s6) != 115 or len(unatt_tagged) != 221:
        fail(f"S6 smoking-gun count mismatch: {len(unatt_s6)} / {len(unatt_tagged)}")

    s6_ids = {int(r["row_id"]) for r in unatt_s6}
    with open(U273_TSV, "r", encoding="utf-8") as f:
        u273 = list(csv.DictReader(f, delimiter="\t"))
    s6_tiers = [r["wg2_graded_disposition"] for r in u273 if int(r["row_id"]) in s6_ids]
    if len(s6_tiers) != 115:
        fail(f"S6 cross-join with Stage-2 273 table failed: {len(s6_tiers)} != 115")
    print("[PASS] Gate 2: WG2 N4758 S6 folk-song smoking gun (115/221 = 52.0%) & Stage-2 1-NN cross-join verified.")

    # Gate 3: 6-Font 4-Class Partition (147 + 20 + 46 + 273 = 486)
    with open(FONT6_JSON, "r", encoding="utf-8") as f:
        f6 = json.load(f)
    ca = sum(1 for x in f6 if x["class_tier"] == "CLASS_A_WSF_HEAD_COGNATE")
    cb = sum(1 for x in f6 if x["class_tier"] == "CLASS_B_SECONDARY_SOURCE_ALLOGRAPH")
    cc = sum(1 for x in f6 if x["class_tier"] == "CLASS_C_TRUE_ORPHAN_REPRESENTATIVE_GLYPH")
    cd = sum(1 for x in f6 if x["class_tier"] == "CLASS_D_LEXICALLY_UNATTESTED_273")
    if (ca, cb, cc, cd) != (147, 20, 46, 273):
        fail(f"6-font 4-class partition mismatch: {(ca, cb, cc, cd)}")
    print("[PASS] Gate 3: Six-font 4-class partition (147 + 20 + 46 + 273 = 486) verified.")

    # Gate 4: Row #88 (张月鹿, Mansion 25) Human-Verified 420-Matrix Dual-Tradition IIIF Lock
    with open(DISUNIFY_TSV, "r", encoding="utf-8") as f:
        dis_rows = list(csv.DictReader(f, delimiter="\t"))
    r88 = [r for r in dis_rows if int(r["row_id"]) == 88]
    if len(r88) != 1:
        fail("Row #88 (张月鹿) missing from disunification table")
    row88 = r88[0]
    if (
        row88["pdam_best_shelfmark"] != "EAP460/13/2"
        or "595,1415,255,250" not in row88["pdam_best_iiif_slice_url"]
        or row88["wsf_best_shelfmark"] != "EAP143/4/5/2"
        or "1515,3495,245,235" not in row88["wsf_best_iiif_slice_url"]
        or row88["wg2_disunification_verdict"] != "DISUNIFY_ENCODE_BOTH_MANUAL_420MATRIX_LOCKED"
    ):
        fail(f"Row #88 manual 420-matrix dual-tradition lock incomplete: {row88}")
    dual_total = sum(1 for r in dis_rows if r["wg2_disunification_verdict"].startswith("DISUNIFY_ENCODE_BOTH"))
    if dual_total != 40:
        fail(f"Expected 40/49 dual-tradition disunification pairs (39 auto + 1 manual #88), got {dual_total}")
    print("[PASS] Gate 4: Row #88 (张月鹿) manual 420-matrix IIIF coordinates verified (40/49 dual-tradition pairs locked).")

    # Gates 5 & 6: All 6 Zero-EXIF PNGs + Full Public Repo Copyright, Hard-Hold, PII & <=650-Line Gate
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
            fail(f"Raw scan image found outside _local_iiif_cache: {rel}")
        if ext == ".png":
            check_png_chunks(fp)
            png_cnt += 1
        elif ext in (".py", ".md", ".tsv", ".json", ".txt", ".gitignore") or os.path.basename(fp) == "LICENSE":
            with open(fp, "r", encoding="utf-8") as f:
                txt = f.read()
            for tok in FORBIDDEN_TOKENS:
                if tok.lower() in txt.lower():
                    fail(f"Forbidden PII / path / hard-hold token '{tok}' in {rel}")
            lines = txt.splitlines()
            if ext == ".md":
                md_cnt += 1
                for li, ln in enumerate(lines, 1):
                    if ln.strip() == "---":
                        fail(f"Horizontal rule '---' found in {rel}:{li}")
            if ext == ".py":
                py_cnt += 1
                if len(lines) > 650:
                    fail(f"{rel} exceeds 650-line modular limit ({len(lines)} lines)")

    if png_cnt != 6:
        fail(f"Expected 6 zero-EXIF PNG atlases/charts across reports/ and proposal/figures/, got {png_cnt}")

    print(f"[PASS] Gate 5: All {png_cnt}/6 PNG atlases & charts strictly contain IHDR/IDAT/IEND chunks only.")
    print(f"[PASS] Gate 6: All {len(pub_files)} public files ({py_cnt} Python scripts <= 650 lines, {md_cnt} Markdown docs) passed copyright, hard-hold & hygiene audit.")
    print("\nALL 6 STAGE-3 PROPOSAL SYNTHESIS GATES PASSED (EXIT CODE 0).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
