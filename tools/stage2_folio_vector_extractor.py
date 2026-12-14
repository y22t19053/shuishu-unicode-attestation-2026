#!/usr/bin/env python3
"""
Stage-2 Module A: Multi-Era 54-Subfond Folio Discovery & 32-Thread Calibrated
64x64 Glyph Feature + Euler Topology Extractor.

Author: Jason Yao (Independent Researcher)
Compliance:
  - Network fetches strictly <= 4 polite threads into gitignored _local_iiif_cache/
  - Zero raw EAP image redistribution; caches token descriptors only in _local_iiif_cache/
"""

import json
import math
import os
import shutil
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASTER_JSON = os.path.join(ROOT_DIR, "catalog", "shuishu_eap143_eap460_master_catalog.json")
MANIFEST_DIR = os.path.join(ROOT_DIR, "_local_iiif_cache", "manifests")
CLOUD_P1 = os.path.join(ROOT_DIR, "_local_iiif_cache", "cloud_baseline", "pkg01")
CLOUD_P2 = os.path.join(ROOT_DIR, "_local_iiif_cache", "cloud_baseline", "pkg02")

GRID_PREV_DIR = os.path.join(ROOT_DIR, "_local_iiif_cache", "grid_previews")
BLIND_PREV_DIR = os.path.join(ROOT_DIR, "_local_iiif_cache", "blind_previews")
S2_PREV_DIR = os.path.join(ROOT_DIR, "_local_iiif_cache", "stage2_previews")
TOKEN_CACHE_JSON = os.path.join(ROOT_DIR, "_local_iiif_cache", "stage2_tokens_meta.json")
TOKEN_CACHE_NPY = os.path.join(ROOT_DIR, "_local_iiif_cache", "stage2_tokens_feat.npz")
BASELINE_DIR = os.path.join(ROOT_DIR, "unicode_baseline")

os.makedirs(S2_PREV_DIR, exist_ok=True)
os.makedirs(BASELINE_DIR, exist_ok=True)

HEADERS = {"User-Agent": "ShuishuUnicodeAttestationCensus/2.0 (max 4 polite threads)"}
_net_lock = threading.Lock()
_last_net_ts = 0.0


def stage_cloud_baselines() -> None:
    copies = [
        (CLOUD_P1, "shuishu_wg2_n4956_master_772.json"),
        (CLOUD_P1, "shuishu_wg2_n4956_master_772.tsv"),
        (CLOUD_P1, "shuishu_pdam22_273_unattested_targets.tsv"),
        (CLOUD_P1, "shuishu_dict_286_missing_from_pdam22.tsv"),
        (CLOUD_P1, "shuishu_stage1_dead_judge_proofs.json"),
        (CLOUD_P2, "shuishu_all772_pure_vector_glyph_bank.json"),
        (CLOUD_P2, "shuishu_all_appendices_relational_db.json"),
        (CLOUD_P2, "shuishu_30cat_forensic_partition.tsv"),
        (CLOUD_P2, "shuishu_4century_diachronic_dead_judges.json"),
    ]
    for src_dir, fn in copies:
        src = os.path.join(src_dir, fn)
        dst = os.path.join(BASELINE_DIR, fn)
        if os.path.exists(src) and not os.path.exists(dst):
            shutil.copyfile(src, dst)


def fetch_preview(url: str, out_path: str) -> bool:
    if os.path.exists(out_path) and os.path.getsize(out_path) > 500:
        return True
    global _last_net_ts
    backoff = 1.0
    for _ in range(5):
        with _net_lock:
            now = time.monotonic()
            if 0.12 - (now - _last_net_ts) > 0:
                time.sleep(0.12 - (now - _last_net_ts))
            _last_net_ts = time.monotonic()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=35) as r:
                if r.status == 200:
                    raw = r.read()
                    if len(raw) > 500:
                        with open(out_path, "wb") as f:
                            f.write(raw)
                        time.sleep(0.16)
                        return True
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return False
        except Exception:
            pass
        time.sleep(backoff)
        backoff *= 2.0
    return False


def get_manifest_canvases(slug: str) -> list[dict]:
    with open(os.path.join(MANIFEST_DIR, f"{slug}.json"), "r", encoding="utf-8") as f:
        m = json.load(f)
    out = []
    for idx, c in enumerate(m.get("items") or [], 1):
        w, h = int(c.get("width") or 0), int(c.get("height") or 0)
        svc = ""
        try:
            s = c["items"][0]["items"][0]["body"]["service"]
            s = [s] if isinstance(s, dict) else s
            svc = s[0].get("id") or s[0].get("@id") or ""
        except Exception:
            pass
        out.append({"idx": idx, "w": w, "h": h, "svc": svc})
    return out


def build_22d_universal_vec(aspect_wh: float, ink_ratio: float, hu7: list[float], grid16: list[float]) -> list[float]:
    g_arr = [float(g) * 2.2 for g in grid16]
    asp = math.log(max(0.20, min(5.0, float(aspect_wh)))) * 0.95
    ink = float(ink_ratio) * 3.2
    hu4 = [max(-15.0, min(25.0, float(h))) * 0.085 for h in hu7[:4]]
    return g_arr + [asp, ink] + hu4


def compute_hu_log7_255(mask64_bool: np.ndarray) -> list[float]:
    arr = mask64_bool.astype(np.float64) * 255.0
    m00 = float(arr.sum())
    if m00 <= 0.0:
        return [0.0] * 7
    y, x = np.mgrid[:64, :64].astype(np.float64)
    cx, cy = float((x * arr).sum()) / m00, float((y * arr).sum()) / m00
    dx, dy = x - cx, y - cy
    dx2, dy2 = dx * dx, dy * dy
    p2, p25 = m00 ** 2.0, m00 ** 2.5
    n20, n02, n11 = float((dx2 * arr).sum()) / p2, float((dy2 * arr).sum()) / p2, float((dx * dy * arr).sum()) / p2
    n30, n03 = float((dx2 * dx * arr).sum()) / p25, float((dy2 * dy * arr).sum()) / p25
    n21, n12 = float((dx2 * dy * arr).sum()) / p25, float((dx * dy2 * arr).sum()) / p25
    t1, t2, t3, t4 = n30 - 3.0 * n12, 3.0 * n21 - n03, n30 + n12, n21 + n03
    t3_2, t4_2 = t3 * t3, t4 * t4
    hs = [
        n20 + n02,
        (n20 - n02) ** 2 + 4.0 * (n11 ** 2),
        t1 * t1 + t2 * t2,
        t3_2 + t4_2,
        t1 * t3 * (t3_2 - 3.0 * t4_2) + t2 * t4 * (3.0 * t3_2 - t4_2),
        (n20 - n02) * (t3_2 - t4_2) + 4.0 * n11 * t3 * t4,
        t2 * t3 * (t3_2 - 3.0 * t4_2) - t1 * t4 * (3.0 * t3_2 - t4_2),
    ]
    return [0.0 if abs(h) < 1e-30 else -math.copysign(1.0, h) * math.log10(abs(h)) for h in hs]


def count_cc_and_holes(mask64_bool: np.ndarray) -> tuple[int, int]:
    _, n_cc = ndimage.label(mask64_bool, structure=np.ones((3, 3), dtype=np.int32))
    bg_lbl, n_bg = ndimage.label(~mask64_bool, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], dtype=np.int32))
    if n_bg <= 1:
        return int(n_cc), 0
    bset = set(np.unique(bg_lbl[0, :]).tolist() + np.unique(bg_lbl[-1, :]).tolist()
               + np.unique(bg_lbl[:, 0]).tolist() + np.unique(bg_lbl[:, -1]).tolist())
    bset.discard(0)
    return int(n_cc), max(0, int(n_bg) - len(bset))


def extract_folio_worker(task: dict) -> list[dict]:
    im = Image.open(task["img_path"]).convert("RGB")
    pw, ph = im.size
    arr = np.asarray(im, dtype=np.float32)
    nw_full, nh_full = task["native_w"], task["native_h"]
    sx, sy = nw_full / float(pw), nh_full / float(ph)

    gray = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    sy0 = int(ph * 0.18)
    sub = gray[sy0:, :]
    pmask = ndimage.binary_closing(
        ndimage.binary_opening(sub > max(85.0, float(np.percentile(sub, 35))), structure=np.ones((9, 9))),
        structure=np.ones((15, 15)),
    )
    lbl_p, n_p = ndimage.label(pmask)
    ry0, ry1, rx0, rx1 = int(ph * 0.21), int(ph * 0.90), int(pw * 0.09), int(pw * 0.91)
    if n_p > 0:
        cnts = np.bincount(lbl_p.ravel())
        if len(cnts) > 1:
            bl = int(np.argmax(cnts[1:])) + 1
            op = ndimage.find_objects(lbl_p)
            if bl - 1 < len(op) and op[bl - 1] is not None:
                ys, xs = op[bl - 1]
                ty0, ty1 = sy0 + ys.start + int((ys.stop - ys.start) * 0.03), sy0 + ys.stop - int((ys.stop - ys.start) * 0.03)
                tx0, tx1 = xs.start + int((xs.stop - xs.start) * 0.03), xs.stop - int((xs.stop - xs.start) * 0.03)
                if (ty1 - ty0) >= 120 and (tx1 - tx0) >= 120:
                    ry0, ry1, rx0, rx1 = ty0, ty1, tx0, tx1

    roi_rgb, roi_gray = arr[ry0:ry1, rx0:rx1, :], gray[ry0:ry1, rx0:rx1]
    rh, rw = roi_gray.shape
    raw_dark = (ndimage.uniform_filter(roi_gray, size=39) - roi_gray) > 21.0
    red_ink = (roi_rgb[:, :, 0] - np.maximum(roi_rgb[:, :, 1], roi_rgb[:, :, 2])) > 26.0

    cl = ndimage.binary_closing(raw_dark | red_ink, structure=np.ones((3, 3)))
    hl = ndimage.binary_opening(cl, structure=np.ones((1, max(35, int(rw * 0.16)))))
    vl = ndimage.binary_opening(cl, structure=np.ones((max(35, int(rh * 0.16)), 1)))
    clean_ink = ndimage.binary_opening(raw_dark & (~ndimage.binary_dilation(hl | vl, structure=np.ones((3, 3)))), structure=np.ones((2, 2)))

    g_lbl, _ = ndimage.label(ndimage.binary_closing(clean_ink, structure=np.ones((5, 5))))
    min_s, max_s = max(11, int(min(rw, rh) * 0.017)), int(min(rw, rh) * 0.145)

    out = []
    for sl in ndimage.find_objects(g_lbl):
        if sl is None:
            continue
        ys, xs = sl
        bw, bh = xs.stop - xs.start, ys.stop - ys.start
        if bw < min_s or bh < min_s or bw > max_s or bh > max_s or not (0.22 <= bw / float(bh) <= 4.6):
            continue
        patch = clean_ink[ys, xs]
        nzy, nzx = np.nonzero(patch)
        if len(nzx) < 12:
            continue
        x0, x1, y0, y1 = int(nzx.min()), int(nzx.max()) + 1, int(nzy.min()), int(nzy.max()) + 1
        tight = patch[y0:y1, x0:x1]
        tw, th = tight.shape[1], tight.shape[0]
        if tw < 5 or th < 5 or not (0.08 <= float(tight.mean()) <= 0.86):
            continue

        sc = 56.0 / float(max(tw, th))
        nw64, nh64 = max(1, min(56, int(round(tw * sc)))), max(1, min(56, int(round(th * sc))))
        rsz = np.asarray(Image.fromarray(tight.astype(np.uint8) * 255).resize((nw64, nh64), Image.Resampling.BILINEAR)) > 115
        c64 = np.zeros((64, 64), dtype=bool)
        ox, oy = (64 - nw64) // 2, (64 - nh64) // 2
        c64[oy:oy + nh64, ox:ox + nw64] = rsz
        ink_r = float(c64.mean())
        if not (0.025 <= ink_r <= 0.68):
            continue

        grid16 = c64.reshape(4, 16, 4, 16).mean(axis=(1, 3)).ravel().tolist()
        hu7 = compute_hu_log7_255(c64)
        cc, holes = count_cc_and_holes(c64)

        nx0 = max(0, min(nw_full - 2, int(round((rx0 + xs.start + x0) * sx)) - 4))
        ny0 = max(0, min(nh_full - 2, int(round((ry0 + ys.start + y0) * sy)) - 4))
        nx1 = max(nx0 + 2, min(nw_full, int(round((rx0 + xs.start + x1) * sx)) + 4))
        ny1 = max(ny0 + 2, min(nh_full, int(round((ry0 + ys.start + y1) * sy)) + 4))

        out.append({
            "sh": task["shelfmark"],
            "pr": task["project"],
            "bbox": f"c{task['canvas_idx']}:{nx0},{ny0},{nx1 - nx0},{ny1 - ny0}/{nw_full}x{nh_full}",
            "url": f"{task['svc']}/{nx0},{ny0},{nx1 - nx0},{ny1 - ny0}/full/0/default.jpg",
            "vec": build_22d_universal_vec(tw / float(th), ink_r, hu7, grid16),
            "cc": cc,
            "hl": holes,
        })
    return out


def ensure_stage2_tokens() -> tuple[list[dict], np.ndarray, np.ndarray, dict]:
    stage_cloud_baselines()
    if os.path.exists(TOKEN_CACHE_JSON) and os.path.exists(TOKEN_CACHE_NPY):
        with open(TOKEN_CACHE_JSON, "r", encoding="utf-8") as f:
            payload = json.load(f)
        npz = np.load(TOKEN_CACHE_NPY)
        return payload["tokens"], npz["X"], npz["topo"], payload["stats"]

    with open(MASTER_JSON, "r", encoding="utf-8") as f:
        vols = json.load(f)["volumes"]
    vol_by_slug = {v["url_slug"]: v for v in vols}
    tasks_map: dict[tuple[str, int], dict] = {}

    for dpath, skip_c1 in [(GRID_PREV_DIR, False), (BLIND_PREV_DIR, True), (S2_PREV_DIR, False)]:
        if not os.path.exists(dpath):
            continue
        for fn in sorted(os.listdir(dpath)):
            if not fn.endswith(".jpg") or "_c" not in fn:
                continue
            slug, cp = fn[:-4].rsplit("_c", 1)
            if not cp.isdigit() or slug not in vol_by_slug:
                continue
            ci = int(cp)
            if skip_c1 and ci == 1:
                continue
            v = vol_by_slug[slug]
            clist = get_manifest_canvases(slug)
            if 1 <= ci <= len(clist):
                co = clist[ci - 1]
                tasks_map[(slug, ci)] = {
                    "shelfmark": v["shelfmark"], "url_slug": slug, "project": v["project"],
                    "subfond_id": v["subfond_id"], "canvas_idx": ci, "native_w": co["w"],
                    "native_h": co["h"], "svc": co["svc"], "img_path": os.path.join(dpath, fn),
                }

    valid = [t for _, t in sorted(tasks_map.items()) if os.path.exists(t["img_path"]) and os.path.getsize(t["img_path"]) > 500]
    all_toks = []
    with ThreadPoolExecutor(max_workers=32) as pool:
        for lst in pool.map(extract_folio_worker, valid):
            all_toks.extend(lst)

    X = np.asarray([t.pop("vec") for t in all_toks], dtype=np.float32)
    topo = np.asarray([[math.log1p(t["cc"]), math.log1p(t["hl"])] for t in all_toks], dtype=np.float32)
    stats = {
        "sampled_folios": len(valid),
        "sampled_volumes": len({t["shelfmark"] for t in valid}),
        "sampled_subfonds": len({t["subfond_id"] for t in valid}),
        "total_tokens": len(all_toks),
        "eap143_tokens": sum(1 for t in all_toks if t["pr"] == "EAP143"),
        "eap460_tokens": sum(1 for t in all_toks if t["pr"] == "EAP460"),
    }
    np.savez_compressed(TOKEN_CACHE_NPY, X=X, topo=topo)
    with open(TOKEN_CACHE_JSON, "w", encoding="utf-8") as f:
        json.dump({"stats": stats, "tokens": all_toks}, f, ensure_ascii=False)
    return all_toks, X, topo, stats


if __name__ == "__main__":
    toks, X_mat, topo_mat, st = ensure_stage2_tokens()
    print("Cached Stage-2 token bank ready:", st, X_mat.shape, topo_mat.shape)
    sys.exit(0)
