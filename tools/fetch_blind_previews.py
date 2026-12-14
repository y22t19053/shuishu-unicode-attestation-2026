#!/usr/bin/env python3
"""
Polite Working-Thumbnail Fetcher & Native-Coordinate Contact-Sheet Builder
for Stage-1 Blind / Unidentified / Undated Shuishu Volumes.

STRICT COMPLIANCE:
  - Writes ONLY into _local_iiif_cache/ (gitignored; NEVER committed or redistributed)
  - Strictly <= 4 concurrent threads with polite spacing & exponential backoff
"""

import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

from PIL import Image, ImageDraw

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASTER_JSON = os.path.join(ROOT_DIR, "catalog", "shuishu_eap143_eap460_master_catalog.json")
MANIFEST_DIR = os.path.join(ROOT_DIR, "_local_iiif_cache", "manifests")
PREVIEW_DIR = os.path.join(ROOT_DIR, "_local_iiif_cache", "blind_previews")
SHEET_DIR = os.path.join(ROOT_DIR, "_local_iiif_cache", "blind_sheets")

os.makedirs(PREVIEW_DIR, exist_ok=True)
os.makedirs(SHEET_DIR, exist_ok=True)

HEADERS = {
    "User-Agent": (
        "ShuishuUnicodeAttestationCensus/1.0 "
        "(Academic Cover Colophon Verification; max 4 polite threads)"
    )
}

_lock = threading.Lock()
_last_req = 0.0
MIN_GAP = 0.12


def fetch_thumb(url: str, out_path: str) -> bool:
    if os.path.exists(out_path) and os.path.getsize(out_path) > 500:
        return True
    global _last_req
    backoff = 1.0
    for _ in range(5):
        with _lock:
            now = time.monotonic()
            wait = MIN_GAP - (now - _last_req)
            if wait > 0:
                time.sleep(wait)
            _last_req = time.monotonic()
        req = urllib.request.Request(url, headers=HEADERS)
        try:
            with urllib.request.urlopen(req, timeout=35) as r:
                if r.status == 200:
                    data = r.read()
                    if len(data) > 500:
                        with open(out_path, "wb") as f:
                            f.write(data)
                        time.sleep(0.18)
                        return True
            time.sleep(backoff)
            backoff *= 2.0
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return False
            time.sleep(backoff)
            backoff *= 2.0
        except Exception:
            time.sleep(backoff)
            backoff *= 2.0
    return False


def get_canvases(slug: str) -> list[dict]:
    path = os.path.join(MANIFEST_DIR, f"{slug}.json")
    with open(path, "r", encoding="utf-8") as f:
        m = json.load(f)
    out = []
    for idx, c in enumerate(m.get("items") or []):
        w = int(c.get("width") or 0)
        h = int(c.get("height") or 0)
        svc = ""
        try:
            svc_list = c["items"][0]["items"][0]["body"]["service"]
            if isinstance(svc_list, dict):
                svc_list = [svc_list]
            svc = svc_list[0].get("id") or svc_list[0].get("@id") or ""
        except Exception:
            pass
        out.append({"idx": idx + 1, "w": w, "h": h, "svc": svc})
    return out


def annotate_panel(im: Image.Image, native_w: int, native_h: int, header_txt: str) -> Image.Image:
    im = im.convert("RGB")
    pw, ph = im.size
    sx = pw / float(native_w) if native_w else 1.0
    sy = ph / float(native_h) if native_h else 1.0

    bar_h = 28
    out = Image.new("RGB", (pw, ph + bar_h), (30, 30, 30))
    out.paste(im, (0, bar_h))
    draw = ImageDraw.Draw(out)
    draw.text((6, 7), header_txt, fill=(245, 245, 220))

    for nx in range(500, native_w, 500):
        px = int(round(nx * sx))
        draw.line([(px, bar_h), (px, bar_h + ph)], fill=(140, 180, 220), width=1)
        draw.text((px + 3, bar_h + 4), str(nx), fill=(200, 30, 30))
    for ny in range(500, native_h, 500):
        py = bar_h + int(round(ny * sy))
        draw.line([(0, py), (pw, py)], fill=(140, 180, 220), width=1)
        draw.text((4, py + 2), str(ny), fill=(200, 30, 30))
    return out


def main() -> int:
    with open(MASTER_JSON, "r", encoding="utf-8") as f:
        vols = json.load(f)["volumes"]

    suspicious_re = re.compile(
        r"unrecogniz|unknown|untitled|unnamed|illegib|unclear|unidentif|fragment|\(\?\)|\?",
        re.I,
    )

    targets = []
    for v in vols:
        t = v["official_title"]
        t_clean = re.sub(r"\[[^\]]*\]", "", t).strip()
        is_title_blind = bool(suspicious_re.search(t) or len(t_clean) <= 3)
        is_eap460_nodate = (v["project"] == "EAP460" and not v["date_recorded"].strip())
        if is_title_blind or is_eap460_nodate:
            reason = []
            if is_title_blind:
                reason.append("TITLE_BLIND_OR_CORRUPT")
            if is_eap460_nodate:
                reason.append("DATE_MISSING")
            targets.append((v, "+".join(reason)))

    print(f"Selected {len(targets)} blind / corrupted / EAP460-undated volumes for cover+3p inspection.")

    jobs = []
    vol_canvases = {}
    for v, _ in targets:
        slug = v["url_slug"]
        clist = get_canvases(slug)
        vol_canvases[slug] = clist
        idxs_to_pull = [0, 1, 2, 3]
        if len(clist) > 4:
            idxs_to_pull.append(len(clist) - 1)
        for ci in idxs_to_pull:
            if ci < len(clist) and clist[ci]["svc"]:
                cobj = clist[ci]
                url = f"{cobj['svc']}/full/800,/0/default.jpg"
                out_p = os.path.join(PREVIEW_DIR, f"{slug}_c{cobj['idx']:03d}.jpg")
                jobs.append((url, out_p))

    print(f"Fetching {len(jobs)} working thumbnails (<= 4 threads, cached in _local_iiif_cache/blind_previews/)...")
    ok_cnt = 0
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(fetch_thumb, u, p) for u, p in jobs]
        for fut in as_completed(futs):
            if fut.result():
                ok_cnt += 1
    print(f"Downloaded/verified {ok_cnt}/{len(jobs)} working thumbnails.")

    manifest_index = []
    for i, (v, reason) in enumerate(targets, 1):
        slug = v["url_slug"]
        clist = vol_canvases[slug]
        idxs = [0, 1, 2, 3] + ([len(clist) - 1] if len(clist) > 4 else [])
        panels = []
        for ci in idxs:
            if ci >= len(clist):
                continue
            cobj = clist[ci]
            img_p = os.path.join(PREVIEW_DIR, f"{slug}_c{cobj['idx']:03d}.jpg")
            if not os.path.exists(img_p):
                continue
            try:
                im = Image.open(img_p)
            except Exception:
                continue
            hdr = f"{v['shelfmark']} c{cobj['idx']}/{len(clist)} ({cobj['w']}x{cobj['h']})"
            panels.append(annotate_panel(im, cobj["w"], cobj["h"], hdr))

        if not panels:
            continue
        max_h = max(p.size[1] for p in panels)
        sep_w = 8
        tot_w = sum(p.size[0] for p in panels) + sep_w * (len(panels) - 1)
        top_h = 34
        full_sheet = Image.new("RGB", (tot_w, max_h + top_h), (242, 242, 242))
        draw = ImageDraw.Draw(full_sheet)
        draw.rectangle([(0, 0), (tot_w, top_h)], fill=(25, 45, 75))
        banner = (
            f"[{i:02d}/{len(targets)}] {v['shelfmark']} | Official: {v['official_title']} "
            f"| Reason: {reason} | Prov: {v['provenance_village_or_collector'][:80]}"
        )
        draw.text((10, 10), banner, fill=(255, 245, 200))

        cur_x = 0
        for k, p in enumerate(panels):
            if k > 0:
                draw.rectangle([(cur_x, top_h), (cur_x + sep_w, top_h + max_h)], fill=(60, 60, 60))
                cur_x += sep_w
            full_sheet.paste(p, (cur_x, top_h))
            cur_x += p.size[0]

        sheet_path = os.path.join(SHEET_DIR, f"{i:02d}_{slug}.jpg")
        full_sheet.save(sheet_path, format="JPEG", quality=86)
        manifest_index.append({
            "index": i,
            "shelfmark": v["shelfmark"],
            "url_slug": slug,
            "official_title": v["official_title"],
            "date_recorded": v["date_recorded"],
            "reason": reason,
            "provenance": v["provenance_village_or_collector"],
            "sheet_path": sheet_path,
            "canvases": clist[:4] + ([clist[-1]] if len(clist) > 4 else []),
        })

    idx_out = os.path.join(SHEET_DIR, "blind_sheets_index.json")
    with open(idx_out, "w", encoding="utf-8") as f:
        json.dump(manifest_index, f, ensure_ascii=False, indent=2)
    print(f"Built {len(manifest_index)} annotated contact sheets in {SHEET_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
