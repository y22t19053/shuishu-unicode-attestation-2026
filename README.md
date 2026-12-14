# Shuishu (`水书`) Unicode Empirical Attestation, Cross-WG2 Provenance & `852`-Volume IIIF Master Catalog (`EAP143` + `EAP460`, 2026)

**Author:** Jason Yao (Independent Researcher)

## Overview

This repository provides the complete, machine-verifiable empirical foundation for resolving the Unicode / ISO/IEC JTC 1/SC 2/WG 2 encoding deadlock on the **Sui script (`水书`, ISO 15924 `Shui / 530`)** following `WG2 N4956` and `WG2 N5110`, together with the first full-corpus IIIF v3 master catalog and blind-manuscript colophon errata across the British Library Endangered Archives Programme *Shuishu* collections (`EAP143` and `EAP460`).

- **Primary Standard Working Document:** [`proposal/UTC_WG2_SUI_SCRIPT_EMPIRICAL_PROPOSAL_2026.md`](proposal/UTC_WG2_SUI_SCRIPT_EMPIRICAL_PROPOSAL_2026.md)
- **Strict Zero-Image-Redistribution Architecture:** Zero raw British Library scan files or raster crops are stored in this repository. Every paleographic attestation resolves directly to an official British Library **IIIF ImageService2 pixel-coordinate URL** (`https://images.eap.bl.uk/{PROJECT}/{ARCHIVE_ID}/{CANVAS}.jp2/{x},{y},{w},{h}/full/0/default.jpg`) paired with Manifest SHA-256 checksums.

## Key Empirical Findings (Verified by `python run_all_verifiers.py`)

| Research Dimension | Verified Quantitative Result | Primary Dataset / Proof |
| :--- | :--- | :--- |
| **1. Live EAP Server vs. Literature Census** | **`852` live IIIF v3 item manifests (`18,839` canvases)** = `636` `EAP143` (+ `10` Series + `16` Fonds = `662` nodes, resolving the `662 - 16 = 646` count discrepancy) + `216` `EAP460` (+ `38` Fonds = `254` nodes) | `catalog/shuishu_eap143_eap460_master_catalog.json` & `.tsv` |
| **2. Rescued Blind & Undated Manuscripts** | **`38 / 38` volumes rescued** (`14 / 14` dated volumes pass closed-form `(Y - 4) mod 60` *Ganzhi* checks; `EAP460/13/1` `Unrecognizible` $\to$ `《八山忌山龍》`; `EAP460/31` anonymous owner $\to$ Bailai master **Yang Changren `楊昌仁`**; `EAP460/32/4` `[1912]` $\to$ `1911 辛亥`) | `targets/RESCUED_BLIND_MANUSCRIPTS_CATALOG.tsv` |
| **3. `WG2 N4758` Smoking-Gun Provenance** | **`115 / 221` (`52.0%`)** of source-tagged unattested `PDAM 2.2` entries trace to **one rhymed folk-song verse manuscript `S6` (`《贪巨九星歌本》`)**, explaining the `105` ad-hoc oral rebus verbs in Category 26 | `unicode_baseline/shuishu_n4922_486_and_n4758_provenance.json` |
| **4. Six-Font Partition of `PDAM 2.2` (`486` CPs)** | **`147` Class A** (`WSF` cognates) + **`20` Class B** (secondary-source allographs) + **`46` Class C** (unmatched/orphan shapes) + **`273` Class D** (lexically unattested); plus **`47` `N4922` radicals** & **`53` CJK derivations** | `unicode_baseline/shuishu_pdam486_6font_4class_audit.json` |
| **5. Four Mathematical Dead Judges & Disunification** | Across **`54 / 54` sub-fonds (`363` folios, `48,575` glyph vectors, `23,964` strict `1-NN` tokens at `cos_sim >= 0.83`)**, **`40 / 49` over-unified pairs** (`39` automated + `#088 张月鹿` manual `420`-matrix cell lock; `26 / 29 = 89.7%` Core low-IoU pairs) attest **both** Pictographic and Linearized traditions in real manuscripts | `targets/STAGE2_DISUNIFICATION_29PAIRS_AND_MANSIONS_ATTESTATION.tsv` |
| **6. `273` Disputed vs. `286` Omitted Triage** | **`273` Disputed:** `75` Tier-A Retain (`>= 10` dual-corpus hits) / `100` Tier-B Variant Review / `98` Tier-C Zero-Hit Defer (`46` from `S6`). **`286` Omitted Dict:** `198 / 264` (`75.0%`) `WSF` templates & `51 / 64` Cat-29 clause headings detected $\to$ `173` Priority-1 + `74` Priority-2 additions (**`575` Phase-1 Core Logograms**) | `targets/STAGE2_PDAM22_273_UNATTESTED_EMPIRICAL_AUDIT.tsv` & `STAGE2_DICT_286_MISSING_EMPIRICAL_AUDIT.tsv` |

## Repository Layout

- `proposal/`: Joint UTC / ISO WG2 working document (`UTC_WG2_SUI_SCRIPT_EMPIRICAL_PROPOSAL_2026.md`) and 4 pure-vector zero-EXIF comparison atlases (`proposal/figures/`).
- `catalog/`: Complete 852-volume IIIF v3 master catalog (`.json` and `.tsv`) and 64-node Fonds/Series provenance hierarchy.
- `targets/`: All Stage-1 and Stage-2 empirical IIIF coordinate tables (`RESCUED_BLIND_MANUSCRIPTS_CATALOG.tsv`, `CALENDRICAL_GRID_TARGETS.tsv`, `STAGE1_GLYPH_AND_CELL_IIIF_POINTERS.tsv`, `STAGE2_DISUNIFICATION_29PAIRS_AND_MANSIONS_ATTESTATION.tsv`, `STAGE2_PDAM22_273_UNATTESTED_EMPIRICAL_AUDIT.tsv`, `STAGE2_DICT_286_MISSING_EMPIRICAL_AUDIT.tsv`).
- `unicode_baseline/`: Machine-readable `WG2 N4956` 772-row table, `486 + 471` pure font-stream `64 × 64` vector & Euler topology bank, 5-appendix relational database, `N4922` 47-radical table, `N4758` `S1..S8` provenance join, and 6-font 4-class partition.
- `reports/`: Stage-1 Blind Errata Report, Stage-2 Empirical Unicode Attestation Report, and zero-EXIF statistical charts.
- `tools/`: Modular Python pipeline (`<= 650` lines per module; polite `<= 4`-thread IIIF crawler and 32-thread local morphological/vector engine).

## One-Command Verification

```bash
python run_all_verifiers.py
```

Executes `verify_stage1_catalog.py` (7 gates), `verify_stage2_attestation.py` (8 gates), and `verify_stage3_proposal_synthesis.py` (6 gates), confirming `exit code 0` across all 21 deterministic checks.
