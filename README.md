# Shuishu (EAP143 + EAP460) Zero-Redistribution IIIF Unicode Attestation & Master Catalog Corpus (2026)

**Author:** Jason Yao (Independent Researcher)

## Overview

This repository contains the complete **Stage-1 + Stage-2** archival census, Modulo-60 blind-volume colophon rescue, Four Mathematical Dead-Judge proofs, and `486 + 471 = 957` pure font-stream vector `1-NN` Voronoi empirical Unicode attestation across the British Library Endangered Archives Programme *Shuishu* (`水书`, ISO 15924 `Shui / 530`) manuscript collections:

- **`EAP143`** (*Shui archives in Libo, Guizhou*, 16 Fonds + 10 Series): **636** live IIIF v3 manuscript volumes (**13,539** JP2 canvases; `662` total catalogue nodes, reconciling prior `662 - 16 = 646` non-fond counts).
- **`EAP460`** (*Shui manuscripts from private collections in South Guizhou*, 38 private priest Fonds across Duyun, Rongjiang, Congjiang, Leishan, and Dushan): **216** live IIIF v3 manuscript volumes (**5,300** JP2 canvases; `254` total catalogue nodes, matching British Library's official Outcomes statement verbatim).
- **Combined Live IIIF Holdings:** **852** IIIF v3 manuscript manifests (**18,839** canvases) and **64** Fonds/Series container nodes (**916** total official British Library EAP records).
- **Stage-2 Multi-Era Vector & Dead-Judge Coverage:** **54 / 54** sub-fonds (**363** folios across **105** manuscripts from 16th-century Ming `EAP143/1/1/43` to `1988` `EAP460/30/9`, **48,575** normalized `64 × 64` ink-glyph vectors, **23,964** strict `1-NN` mutual-exclusion Voronoi tokens at `cos_sim >= 0.83`).

## Copyright & Zero-Image-Redistribution Architecture

In strict compliance with British Library EAP `requiredStatement` copyright terms, **zero raw British Library scan images or image crops are stored or redistributed in this repository**. Every paleographic colophon reading, calendrical folio, and segmented *Shuishu* character attestation resolves directly to an official **IIIF ImageService2 pixel-coordinate URL**:

`https://images.eap.bl.uk/{PROJECT}/{ARCHIVE_ID}/{CANVAS}.jp2/{x},{y},{w},{h}/full/0/default.jpg`

## Key Deliverables

### Stage-1 Master Census & Blind Rescue
- `catalog/shuishu_eap143_eap460_master_catalog.json` & `.tsv`: All **852** live IIIF v3 manifests with Fonds/Series provenance, canvas dimensions, IIIF endpoints, and SHA-256 digests.
- `catalog/shuishu_fonds_and_series_hierarchy.tsv`: All **64** Fonds & Series provenance records.
- `targets/RESCUED_BLIND_MANUSCRIPTS_CATALOG.tsv` & `targets/BLIND_CATALOG_TARGETS.tsv`: All **38** rescued `"Unrecognizible"`, `"Unnamed"`, `"Unknown"`, `?`-corrupted, and `EAP460` undated volumes with diplomatic colophon transcriptions, closed-form `(Y - 4) mod 60` Sexagenary chronological proofs (**14** dated volumes verified, including `EAP460/32/4` `宣統三年` `1911` vs `1912` erratum and `EAP460/11/4` `1898–1911` flyleaf dates), identification of `EAP460/31` (`Unnamed Private Collection 2`) as Bailai master **Yang Changren (`楊昌仁`)**, and live IIIF slice URLs.
- `targets/CALENDRICAL_GRID_TARGETS.tsv` & `targets/STAGE1_GLYPH_AND_CELL_IIIF_POINTERS.tsv`: **296** periodic calendrical manuscripts and **2,887** Tier-1 glyph IIIF slice pointers.

### Stage-2 Pure Vector (`486 + 471`) & Four Dead-Judge Unicode Attestation
- `unicode_baseline/`: Canonical `WG2 N4956` 772-row repertoire, `486 PDAM 2.2 + 471 WSF 2007` pure font-stream `64 × 64` vector & Euler topology bank, and 5-appendix relational database.
- `targets/STAGE2_DISUNIFICATION_29PAIRS_AND_MANSIONS_ATTESTATION.tsv`: Empirical `EAP143` vs. `EAP460` hit counts and IIIF slice proofs across **49** over-unified pairs (**29** Core low-IoU pairs + **20** topological & 28-Mansion flashpoints such as `#505 往下走`, `#016 万`, `#060 破军星`, `#071 牛金牛`, `#133 星辰`, `#066 房日兔`, `#087 星日马`), proving dual-tradition coexistence in **26 / 29** Core pairs and **39 / 49** pairs overall.
- `targets/STAGE2_PDAM22_273_UNATTESTED_EMPIRICAL_AUDIT.tsv`: Strict `1-NN` Voronoi grading of all **273** dictionary-unattested `PDAM 2.2` candidates (**75** Tier-A Retain / **100** Tier-B Provisional Review / **98** Tier-C Zero-Hit Defer).
- `targets/STAGE2_DICT_286_MISSING_EMPIRICAL_AUDIT.tsv`: Strict `1-NN` Voronoi recovery of all **286** omitted dictionary logograms (**198 / 264** `WSF` templates and **51 / 64** Category-29 clause headings detected -> **173** Priority-1 Immediate Encode / **74** Priority-2 Encode / **39** Priority-3 Supplement).
- `targets/STAGE2_FOUR_DEAD_JUDGES_AND_VECTOR_SUMMARY.json`: Machine-readable verification proofs of all Four Mathematical Dead Judges.
- `reports/STAGE1_BLIND_VOLUMES_ERRATA_REPORT.md` & `reports/STAGE2_EMPIRICAL_UNICODE_ATTESTATION_REPORT.md`: Formal analytical reports with zero-EXIF (`IHDR/IDAT/IEND`-only) statistical figures `fig_shuishu_stage1_census_overview.png` and `fig_shuishu_stage2_empirical_attestation.png`.

## Deterministic Verification

```bash
python verify_stage1_catalog.py
python verify_stage2_attestation.py
```
