# Shuishu (EAP143 + EAP460) Zero-Redistribution IIIF Unicode Attestation & Master Catalog Corpus (2026)

**Author:** Jason Yao (Independent Researcher)

## Overview

This repository establishes the Stage-1 archival census, cover-colophon errata table, and 32-thread morphological grid/glyph coordinate index across the British Library Endangered Archives Programme *Shuishu* (`水书`) manuscript collections:

- **`EAP143`** (*Preservation of the last hieroglyphic manuscripts in China: Shui archives in Libo, Guizhou*, 16 Fonds + 10 Series): **636** live IIIF v3 manuscript volumes (**13,539** high-resolution JP2 canvases; `662` total catalogue nodes, reconciling prior `662 - 16 = 646` non-fond node counts).
- **`EAP460`** (*Collection and preservation of Shui manuscripts from private collections in South Guizhou*, 38 private priest Fonds across Duyun, Rongjiang, Congjiang, Leishan, and Dushan): **216** live IIIF v3 manuscript volumes (**5,300** high-resolution JP2 canvases; `254` total catalogue nodes, matching British Library's official Outcomes statement verbatim).
- **Combined Live IIIF Holdings:** **852** IIIF v3 manuscript manifests (**18,839** canvases) and **64** Fonds/Series container nodes (**916** total official British Library EAP records), verified with zero internal sequence gaps (`1..N`) and SHA-256 manifest digests.

## Copyright & Zero-Image-Redistribution Architecture

In strict compliance with the British Library EAP `requiredStatement` copyright terms, **zero raw British Library scan images or image crops are stored or redistributed in this repository**. All paleographic colophon readings, calendrical grid folios, and segmented *Shuishu* character bounding boxes are published exclusively as deterministic **IIIF ImageService2 coordinate pointers**:

`https://images.eap.bl.uk/{PROJECT}/{ARCHIVE_ID}/{CANVAS}.jp2/{x},{y},{w},{h}/full/0/default.jpg`

Temporary low-resolution working thumbnails used during local analysis are strictly isolated inside `.gitignore`-excluded `_local_iiif_cache/`.

## Repository Structure

- `catalog/shuishu_eap143_eap460_master_catalog.json` & `.tsv`: Complete 852-volume IIIF v3 master catalog with Fonds/Series provenance, canvas dimensions, first/last IIIF ImageService2 endpoints, SHA-256 manifest digests, and live archival reconciliation header.
- `catalog/shuishu_fonds_and_series_hierarchy.tsv`: Complete 64-node Fonds & Series provenance register across `EAP143/1..16` and `EAP460/1..38`.
- `targets/BLIND_CATALOG_TARGETS.tsv`: All **38** title-blind (`Unrecognizible`, `Unnamed`, `Unknown`, `?`-corrupted, truncated) and `EAP460` date-missing volumes with paleographically verified village tags, scribe/collector names, reign/lunar date conversions, true inner titles, and native-pixel IIIF slice pointers.
- `targets/CALENDRICAL_GRID_TARGETS.tsv`: All **296** periodic/calendrical manuscripts classified across six mathematical periodicity families (`28-Mansion`, `Han-Shui Bilingual Almanac`, `16th–18th Century Benchmark`, `60-Jiazi Cycle`, `7-Qiyuan / 5-Wuxing / 9-Jiuxing`, and `Funerary Zeri`), led by **49** Tier-1 benchmark volumes scored via the 32-thread morphological line & ink-glyph detector.
- `targets/STAGE1_GLYPH_AND_CELL_IIIF_POINTERS.tsv`: **2,887** high-confidence native-coordinate *Shuishu* ink-glyph IIIF slice URLs (selected from **23,183** segmented glyph bounding boxes across 146 Tier-1 canvases) prepared for Stage-2 `WG2 N4956` bidirectional mathematical cycle attestation.
- `reports/STAGE1_BLIND_VOLUMES_ERRATA_REPORT.md`: Scholarly errata report detailing cover colophon transcriptions, the identification of `Unnamed Private Collection 2` (`EAP460/31`) as Bailai Village master Yang Changren (`楊昌仁`), and the `EAP460/32/4` Xuantong 3 (`1911` vs `1912`) date correction.
- `reports/fig_shuishu_stage1_census_overview.png`: Pure synthetic zero-EXIF (`IHDR/IDAT/IEND`-only) statistical summary chart.
- `verify_stage1_catalog.py`: Deterministic 7-gate compliance, schema, IIIF coordinate boundary, zero-raw-image, zero-EXIF, and privacy verifier (`exit code 0`).

## Verification

Run the deterministic Stage-1 self-test suite:

```bash
python verify_stage1_catalog.py
```
