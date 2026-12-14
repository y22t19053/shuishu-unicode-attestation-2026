#!/usr/bin/env python3
"""
Polite hierarchical discovery of British Library EAP143 (16 sub-fonds)
and EAP460 (38 sub-fonds) collections, series, and archive-file slugs.

Network etiquette:
  - Strictly <= 4 concurrent threads
  - Polite per-request spacing + exponential backoff on HTTP 429 / 5xx
  - 100% disk-cached under _local_iiif_cache/html/ (gitignored)
"""

import html as html_lib
import json
import os
import re
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML_CACHE_DIR = os.path.join(ROOT_DIR, "_local_iiif_cache", "html")
META_CACHE_DIR = os.path.join(ROOT_DIR, "_local_iiif_cache", "hierarchy")
os.makedirs(HTML_CACHE_DIR, exist_ok=True)
os.makedirs(META_CACHE_DIR, exist_ok=True)

HEADERS = {
    "User-Agent": (
        "ShuishuUnicodeAttestationCensus/1.0 "
        "(Independent Paleographic & IIIF Metadata Research; max 4 polite threads)"
    )
}

_rate_lock = threading.Lock()
_last_req_ts = 0.0
MIN_GLOBAL_INTERVAL = 0.08  # ~12 req/sec ceiling across max 4 workers


def polite_fetch(url: str, cache_key: str) -> tuple[int, str]:
    cache_path = os.path.join(HTML_CACHE_DIR, f"{cache_key}.json")
    if os.path.exists(cache_path):
        with open(cache_path, "r", encoding="utf-8") as f:
            obj = json.load(f)
        return obj["status"], obj["body"]

    global _last_req_ts
    backoff = 0.6
    for attempt in range(5):
        with _rate_lock:
            now = time.monotonic()
            wait = MIN_GLOBAL_INTERVAL - (now - _last_req_ts)
            if wait > 0:
                time.sleep(wait)
            _last_req_ts = time.monotonic()

        req = urllib.request.Request(url, headers=HEADERS)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                status = resp.status
                body = resp.read().decode("utf-8", errors="replace")
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump({"url": url, "status": status, "body": body}, f, ensure_ascii=False)
            time.sleep(0.18)
            return status, body
        except urllib.error.HTTPError as e:
            if e.code == 404:
                with open(cache_path, "w", encoding="utf-8") as f:
                    json.dump({"url": url, "status": 404, "body": ""}, f)
                return 404, ""
            if e.code in (429, 500, 502, 503, 504) and attempt < 4:
                time.sleep(backoff)
                backoff *= 2.0
                continue
            return e.code, ""
        except Exception:
            if attempt < 4:
                time.sleep(backoff)
                backoff *= 2.0
                continue
            return 0, ""
    return 0, ""


def strip_tags(s: str) -> str:
    s = re.sub(r"<script.*?</script>", "", s, flags=re.S)
    s = re.sub(r"<style.*?</style>", "", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html_lib.unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def parse_collection_html(slug: str, raw_html: str) -> dict:
    m_main = re.search(r"<main[^>]*>(.*?)</main>", raw_html, re.S)
    body = m_main.group(1) if m_main else raw_html

    m_h1 = re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S)
    title = strip_tags(m_h1.group(1)) if m_h1 else ""

    m_count = re.search(r"View archives from this collection\s*\((\d+)\)", body)
    solr_child_count = int(m_count.group(1)) if m_count else 0

    # Extract narrative paragraphs before Collection details
    idx_details = body.find("Collection details")
    narrative_part = body[:idx_details] if idx_details != -1 else body
    paras = [
        strip_tags(p)
        for p in re.findall(r"<p[^>]*>(.*?)</p>", narrative_part, re.S)
    ]
    paras = [p for p in paras if p and not p.startswith("View archives from this collection")]
    description = " ".join(paras)

    # Extract key-value fields in Collection details
    details = {}
    if idx_details != -1:
        tail = body[idx_details:]
        # Clean line-based parse
        txt = re.sub(r"<script.*?</script>", "", tail, flags=re.S)
        txt = re.sub(r"<[^>]+>", "\n", txt)
        lines = [html_lib.unescape(x).strip() for x in txt.splitlines() if x.strip()]
        keys = {
            "Creation date:",
            "Languages:",
            "Scripts:",
            "Originals information:",
            "Reference:",
            "Level:",
            "Extent:",
            "Legal:",
        }
        for i, ln in enumerate(lines):
            if ln in keys and i + 1 < len(lines):
                details[ln.rstrip(":")] = lines[i + 1]

    return {
        "slug": slug,
        "reference": details.get("Reference", slug.replace("-", "/")),
        "title": title,
        "level": details.get("Level", ""),
        "creation_date": details.get("Creation date", ""),
        "extent": details.get("Extent", ""),
        "originals_info": details.get("Originals information", ""),
        "solr_child_count": solr_child_count,
        "description": description,
    }


def parse_search_cards(raw_html: str) -> tuple[int, list[dict]]:
    m_tot = re.search(r"Showing\s*<strong>\d+</strong>\s*to\s*<strong>\d+</strong>\s*of\s*<strong>(\d+)\s*results?</strong>", raw_html)
    if not m_tot:
        m_tot = re.search(r"<strong>(\d+)\s*results?</strong>", raw_html)
    total = int(m_tot.group(1)) if m_tot else 0

    cards = []
    for li in re.findall(r'<li class="pnl[^"]*">(.*?)</li>', raw_html, re.S):
        m_a = re.search(r'<h3 class="pnl-title">\s*<a href="([^"]+)">(.*?)</a>', li, re.S)
        if not m_a:
            continue
        href = m_a.group(1).strip()
        title = strip_tags(m_a.group(2))
        m_type = re.search(r'pnl-field-type">\s*<span class="pf-txt">(.*?)</span>', li, re.S)
        item_type = strip_tags(m_type.group(1)) if m_type else ""
        m_ref = re.search(r'pnl-field-id">\s*<span class="pf-txt">Ref:\s*(.*?)</span>', li, re.S)
        ref = strip_tags(m_ref.group(1)) if m_ref else ""
        cards.append({
            "href": href,
            "slug": href.rstrip("/").split("/")[-1],
            "type": item_type,
            "reference": ref,
            "title": title,
        })
    return total, cards


def crawl_project_search(project: str) -> list[dict]:
    url0 = f"https://eap.bl.uk/project/{project}/search"
    st, html0 = polite_fetch(url0, f"proj_search_{project}_p0")
    if st != 200:
        raise RuntimeError(f"Failed {url0}: HTTP {st}")
    total, all_cards = parse_search_cards(html0)
    per_page = 15
    num_pages = (total + per_page - 1) // per_page
    print(f"[{project}] Solr project search total={total}, pages={num_pages}")

    page_indices = list(range(1, num_pages))
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {
            ex.submit(
                polite_fetch,
                f"https://eap.bl.uk/project/{project}/search?page={p}",
                f"proj_search_{project}_p{p}",
            ): p
            for p in page_indices
        }
        for fut in as_completed(futs):
            p = futs[fut]
            st_p, html_p = fut.result()
            if st_p == 200:
                _, cards_p = parse_search_cards(html_p)
                all_cards.extend(cards_p)
            else:
                print(f"  WARN page {p} status {st_p}")
    return all_cards


def main():
    # 1. Crawl project Solr search for EAP143 and EAP460
    eap143_cards = crawl_project_search("EAP143")
    eap460_cards = crawl_project_search("EAP460")

    # Deduplicate by href
    by_href = {}
    for c in eap143_cards + eap460_cards:
        by_href[c["href"]] = c

    collections_to_fetch = set()
    for i in range(1, 18):
        collections_to_fetch.add(f"EAP143-{i}")
    for i in range(1, 40):
        collections_to_fetch.add(f"EAP460-{i}")
    for c in by_href.values():
        if c["href"].startswith("/collection/"):
            collections_to_fetch.add(c["slug"])

    print(f"Fetching {len(collections_to_fetch)} collection/series HTML pages (max 4 threads)...")
    coll_meta = {}
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {
            ex.submit(
                polite_fetch,
                f"https://eap.bl.uk/collection/{slug}",
                f"coll_{slug}",
            ): slug
            for slug in sorted(collections_to_fetch)
        }
        for fut in as_completed(futs):
            slug = futs[fut]
            st, body = fut.result()
            if st == 200 and body:
                coll_meta[slug] = parse_collection_html(slug, body)

    eap143_files_solr = sorted(
        [c for c in by_href.values() if c["href"].startswith("/archive-file/EAP143-")],
        key=lambda x: x["slug"],
    )
    eap460_files_solr = sorted(
        [c for c in by_href.values() if c["href"].startswith("/archive-file/EAP460-")],
        key=lambda x: x["slug"],
    )

    print(f"Solr File count: EAP143={len(eap143_files_solr)}, EAP460={len(eap460_files_solr)}")
    print(f"Valid Collection/Series pages fetched: {len(coll_meta)}")

    # Print per-subfond summary to check where the 646 vs 636 and 375 vs 216 deltas come from!
    print("\n--- EAP143 Sub-fonds (1..16) ---")
    for i in range(1, 18):
        slug = f"EAP143-{i}"
        if slug not in coll_meta:
            continue
        cm = coll_meta[slug]
        prefix = f"EAP143-{i}-"
        cnt = sum(1 for c in eap143_files_solr if c["slug"].startswith(prefix))
        print(f"  {cm['reference']:10s} | level={cm['level']:6s} | solr_files={cnt:3d} | view_cnt={cm['solr_child_count']:3d} | extent={cm['extent']} | {cm['title'][:55]}")

    print("\n--- EAP460 Sub-fonds (1..38) ---")
    for i in range(1, 40):
        slug = f"EAP460-{i}"
        if slug not in coll_meta:
            continue
        cm = coll_meta[slug]
        prefix = f"EAP460-{i}-"
        cnt = sum(1 for c in eap460_files_solr if c["slug"].startswith(prefix))
        print(f"  {cm['reference']:10s} | level={cm['level']:6s} | solr_files={cnt:3d} | view_cnt={cm['solr_child_count']:3d} | extent={cm['extent']} | {cm['title'][:55]}")

    out = {
        "collections": coll_meta,
        "solr_eap143_files": eap143_files_solr,
        "solr_eap460_files": eap460_files_solr,
    }
    out_path = os.path.join(META_CACHE_DIR, "hierarchy_discovery.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"\nSaved discovery snapshot -> {out_path}")


if __name__ == "__main__":
    main()
