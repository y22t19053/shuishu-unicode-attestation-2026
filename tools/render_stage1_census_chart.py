#!/usr/bin/env python3
"""
Pure Synthetic Zero-EXIF (IHDR/IDAT/IEND-only) Statistical Chart Renderer
for Stage-1 Shuishu (EAP143 + EAP460) IIIF Census & Grid Detection Summary.

Author: Jason Yao (Independent Researcher)
Compliance:
  - 100% synthetic statistical plot (ZERO British Library scan pixels embedded)
  - Custom minimal PNG encoder emitting ONLY IHDR, IDAT, and IEND chunks
"""

import csv
import json
import os
import struct
import sys
import zlib

import numpy as np

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASTER_JSON = os.path.join(ROOT_DIR, "catalog", "shuishu_eap143_eap460_master_catalog.json")
BLIND_TSV = os.path.join(ROOT_DIR, "targets", "BLIND_CATALOG_TARGETS.tsv")
CAL_TSV = os.path.join(ROOT_DIR, "targets", "CALENDRICAL_GRID_TARGETS.tsv")
OUT_PNG = os.path.join(ROOT_DIR, "reports", "fig_shuishu_stage1_census_overview.png")

# Complete 5x7 ASCII bitmap font (verified A-Z, 0-9, and punctuation including +, J, Z)
FONT_5X7 = {
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "=": ["00000", "00000", "11111", "00000", "11111", "00000", "00000"],
    ":": ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ",": ["00000", "00000", "00000", "00000", "00100", "00100", "01000"],
    "/": ["00001", "00010", "00100", "00100", "01000", "10000", "00000"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    "[": ["01110", "01000", "01000", "01000", "01000", "01000", "01110"],
    "]": ["01110", "00010", "00010", "00010", "00010", "00010", "01110"],
    "%": ["11001", "11010", "00100", "00100", "01011", "10011", "00000"],
    "_": ["00000", "00000", "00000", "00000", "00000", "00000", "11111"],
    "#": ["01010", "11111", "01010", "01010", "11111", "01010", "00000"],
    "&": ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    "?": ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
    ">": ["10000", "01000", "00100", "00010", "00100", "01000", "10000"],
    "<": ["00001", "00010", "00100", "01000", "00100", "00010", "00001"],
    "{": ["00110", "00100", "00100", "01000", "00100", "00100", "00110"],
    "}": ["01100", "00100", "00100", "00010", "00100", "00100", "01100"],
    ";": ["00000", "00100", "00100", "00000", "00100", "00100", "01000"],
}


def draw_rect(img: np.ndarray, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int]):
    h, w, _ = img.shape
    xa, xb = max(0, min(w, x0)), max(0, min(w, x1))
    ya, yb = max(0, min(h, y0)), max(0, min(h, y1))
    if xb > xa and yb > ya:
        img[ya:yb, xa:xb] = color


def draw_border(img: np.ndarray, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int], t: int = 1):
    draw_rect(img, x0, y0, x1, y0 + t, color)
    draw_rect(img, x0, y1 - t, x1, y1, color)
    draw_rect(img, x0, y0, x0 + t, y1, color)
    draw_rect(img, x1 - t, y0, x1, y1, color)


def draw_text(img: np.ndarray, x: int, y: int, text: str, color: tuple[int, int, int], scale: int = 2):
    cx = x
    for ch in text.upper():
        glyph = FONT_5X7.get(ch, FONT_5X7[" "])
        for ry, row in enumerate(glyph):
            for rx, bit in enumerate(row):
                if bit == "1":
                    draw_rect(img, cx + rx * scale, y + ry * scale, cx + (rx + 1) * scale, y + (ry + 1) * scale, color)
        cx += 6 * scale


def write_zero_exif_png(path: str, rgb: np.ndarray):
    h, w, c = rgb.shape
    assert c == 3
    raw_rows = bytearray()
    for y in range(h):
        raw_rows.append(0)  # filter type 0 (None)
        raw_rows.extend(rgb[y].tobytes())
    compressed = zlib.compress(bytes(raw_rows), level=9)

    def make_chunk(chunk_type: bytes, payload: bytes) -> bytes:
        crc = zlib.crc32(chunk_type + payload) & 0xFFFFFFFF
        return struct.pack(">I", len(payload)) + chunk_type + payload + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png_bytes = (
        b"\x89PNG\r\n\x1a\n"
        + make_chunk(b"IHDR", ihdr)
        + make_chunk(b"IDAT", compressed)
        + make_chunk(b"IEND", b"")
    )
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png_bytes)


def main() -> int:
    with open(MASTER_JSON, "r", encoding="utf-8") as f:
        master = json.load(f)
    rec = master["corpus_reconciliation"]

    with open(BLIND_TSV, "r", encoding="utf-8") as f:
        blind_rows = list(csv.DictReader(f, delimiter="\t"))

    with open(CAL_TSV, "r", encoding="utf-8") as f:
        cal_rows = list(csv.DictReader(f, delimiter="\t"))

    W, H = 1320, 760
    img = np.full((H, W, 3), (247, 245, 239), dtype=np.uint8)

    # Header banner
    draw_rect(img, 0, 0, W, 76, (24, 39, 64))
    draw_text(img, 26, 16, "SHUISHU (EAP143 + EAP460) STAGE-1 IIIF CENSUS & GRID BENCHMARK", (245, 235, 195), scale=3)
    draw_text(img, 26, 48, "ZERO-IMAGE-REDISTRIBUTION / PURE IIIF COORDINATE POINTERS / JASON YAO (2026)", (190, 210, 235), scale=2)

    # Panel 1 (Left): Live British Library IIIF Reconciliation
    p1x0, p1y0, p1x1, p1y1 = 24, 96, 648, 412
    draw_rect(img, p1x0, p1y0, p1x1, p1y1, (255, 255, 255))
    draw_border(img, p1x0, p1y0, p1x1, p1y1, (180, 185, 195), t=2)
    draw_text(img, p1x0 + 16, p1y0 + 14, "1. LIVE SERVER VS LITERATURE RECONCILIATION", (24, 39, 64), scale=2)

    bars_p1 = [
        ("EAP143 LIVE FILES", rec["live_bl_eap143_archive_file_manifests"], 950, (44, 108, 168)),
        ("EAP143 +10 SERIES", rec["live_bl_eap143_non_fond_nodes_636_plus_10_series"], 950, (98, 152, 201)),
        ("EAP460 LIVE FILES", rec["live_bl_eap460_archive_file_manifests"], 950, (196, 92, 58)),
        ("TOTAL LIVE MANIFESTS", rec["live_bl_total_archive_file_manifests"], 950, (38, 128, 92)),
        ("TOTAL BL EAP NODES", rec["live_bl_eap_total_catalogue_nodes"], 950, (82, 74, 138)),
    ]
    for idx, (lbl, val, vmax, col) in enumerate(bars_p1):
        by = p1y0 + 52 + idx * 50
        draw_text(img, p1x0 + 16, by + 6, lbl, (45, 50, 60), scale=2)
        bx0 = p1x0 + 272
        max_bw = 250
        bw = int(round((val / float(vmax)) * max_bw))
        draw_rect(img, bx0, by, bx0 + max_bw, by + 26, (234, 236, 240))
        draw_rect(img, bx0, by, bx0 + bw, by + 26, col)
        draw_text(img, bx0 + max_bw + 12, by + 6, str(val), (24, 39, 64), scale=2)

    # Panel 2 (Right): 38 Blind / Corrupted / Undated Volumes Resolved
    p2x0, p2y0, p2x1, p2y1 = 672, 96, 1296, 412
    draw_rect(img, p2x0, p2y0, p2x1, p2y1, (255, 255, 255))
    draw_border(img, p2x0, p2y0, p2x1, p2y1, (180, 185, 195), t=2)
    draw_text(img, p2x0 + 16, p2y0 + 14, "2. BLIND & UNDATED VOLUMES RESOLVED (N = 38)", (24, 39, 64), scale=2)

    cat_counts = {}
    for r in blind_rows:
        c = r["blind_category"]
        cat_counts[c] = cat_counts.get(c, 0) + 1

    bars_p2 = [
        ("DATE_MISSING (EAP460)", cat_counts.get("DATE_MISSING", 0), 15, (86, 130, 178)),
        ("TITLE_UNNAMED", cat_counts.get("TITLE_UNNAMED", 0), 15, (204, 102, 56)),
        ("TITLE_UNKNOWN", cat_counts.get("TITLE_UNKNOWN", 0), 15, (186, 62, 62)),
        ("TITLE_CORRUPT (?)", cat_counts.get("TITLE_CORRUPT_QUERY", 0), 15, (142, 96, 168)),
        ("TITLE+DATE / OTHER", cat_counts.get("TITLE_AND_DATE_BLIND", 0) + cat_counts.get("TITLE_UNRECOGNIZABLE", 0) + cat_counts.get("TITLE_TRUNCATED", 0), 15, (48, 138, 108)),
    ]
    for idx, (lbl, val, vmax, col) in enumerate(bars_p2):
        by = p2y0 + 52 + idx * 50
        draw_text(img, p2x0 + 16, by + 6, lbl, (45, 50, 60), scale=2)
        bx0 = p2x0 + 278
        max_bw = 250
        bw = int(round((val / float(vmax)) * max_bw))
        draw_rect(img, bx0, by, bx0 + max_bw, by + 26, (234, 236, 240))
        draw_rect(img, bx0, by, bx0 + bw, by + 26, col)
        draw_text(img, bx0 + max_bw + 12, by + 6, str(val), (24, 39, 64), scale=2)

    # Panel 3 (Bottom Full-Width): Top 10 Ruled Calendrical Grid Benchmark Scores (32-Core Pipeline)
    p3x0, p3y0, p3x1, p3y1 = 24, 432, 1296, 736
    draw_rect(img, p3x0, p3y0, p3x1, p3y1, (255, 255, 255))
    draw_border(img, p3x0, p3y0, p3x1, p3y1, (180, 185, 195), t=2)
    draw_text(
        img,
        p3x0 + 16,
        p3y0 + 14,
        "3. TOP RULED CALENDRICAL GRIDS (32-THREAD PIPELINE: 296 VOLS / 23,183 GLYPH BOXES)",
        (24, 39, 64),
        scale=2,
    )

    top10 = [r for r in cal_rows if r["max_grid_score"]][:8]
    for idx, r in enumerate(top10):
        col_idx = idx // 4
        row_idx = idx % 4
        gx0 = p3x0 + 18 + col_idx * 625
        gy0 = p3y0 + 52 + row_idx * 58
        sc = float(r["max_grid_score"])
        lbl = f"{r['shelfmark']} ({r['detected_ruled_lines_HxV']})"
        draw_text(img, gx0, gy0 + 4, lbl, (35, 45, 58), scale=2)
        bx0 = gx0 + 305
        max_bw = 210
        bw = int(round((sc / 100.0) * max_bw))
        draw_rect(img, bx0, gy0, bx0 + max_bw, gy0 + 24, (234, 236, 240))
        draw_rect(img, bx0, gy0, bx0 + bw, gy0 + 24, (42, 122, 140))
        draw_text(img, bx0 + max_bw + 10, gy0 + 5, f"{sc:.1f}", (24, 39, 64), scale=2)
        draw_text(img, gx0, gy0 + 27, f"GLYPHS SAMPLED: {r['segmented_glyph_boxes_in_sample']}", (110, 118, 128), scale=1)

    write_zero_exif_png(OUT_PNG, img)
    print(f"Rendered zero-EXIF statistical overview PNG -> {OUT_PNG}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
