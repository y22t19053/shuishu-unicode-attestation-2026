#!/usr/bin/env python3
"""
Stage-2 Deliverable 1: Rescued Blind & Undated Shuishu Manuscripts Master Errata Catalog
with Closed-Form Modulo-60 Sexagenary (Ganzhi) Chronological Self-Consistency Proofs.

Author: Jason Yao (Independent Researcher)
Compliance:
  - Zero raw EAP scan image redistribution; emits pure official IIIF ImageService2 slice URLs
  - Mathematical Modulo-60 audit: idx60(Y) = (Y - 4) mod 60 -> STEMS[idx%10] + BRANCHES[idx%12]
"""

import csv
import json
import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLIND_STAGE1_TSV = os.path.join(ROOT_DIR, "targets", "BLIND_CATALOG_TARGETS.tsv")
OUT_RESCUED_TSV = os.path.join(ROOT_DIR, "targets", "RESCUED_BLIND_MANUSCRIPTS_CATALOG.tsv")

STEMS = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
BRANCHES = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]
GANZHI_60 = [STEMS[i % 10] + BRANCHES[i % 12] for i in range(60)]


def year_to_ganzhi(year: int) -> str:
    return GANZHI_60[(year - 4) % 60]


# Structured chronological & English/Pinyin metadata per shelfmark
# (reign_or_era, attested_gz, resolved_gregorian_year_or_0, multi_eq_checks, rescued_title_zh, rescued_title_en)
CHRONO_ANNOTATIONS = {
    "EAP460/1/4": (
        "Qing 19th c. (undated cloth cover)",
        "",
        0,
        [],
        "十二月五行干支择吉书",
        "Shi'er yue wuxing ganzhi zeji shu [Twelve-Month Five-Element Auspicious Day Manual]",
    ),
    "EAP460/1/5": (
        "20th c. (cover title ink inscription)",
        "",
        0,
        [],
        "初学",
        "Chu xue [Primer of Shuishu Divination and Talismans — resolves BL '(?)']",
    ),
    "EAP460/1/6": (
        "20th c. (pictographic star-spirit handbook)",
        "",
        0,
        [],
        "水书象形星禽符印择吉书",
        "Shuishu xiangxing xingqin fuyin zeji shu [Pictographic Star-Spirit & Seal Divination Manual]",
    ),
    "EAP460/1/7": (
        "20th c. (60-Jiazi day register)",
        "",
        0,
        [],
        "六十甲子干支水书日课吉凶书",
        "Liushi jiazi ganzhi shuishu rike jixiong shu [Sixty-Jiazi Day Divination Register]",
    ),
    "EAP460/1/8": (
        "20th c. (mountain-dragon diagram manual)",
        "",
        0,
        [],
        "水书星神山龙择吉图卷",
        "Shuishu xingshen shanlong zeji tujuan [Star-Spirit & Mountain-Dragon Illustrated Almanac]",
    ),
    "EAP460/1/9": (
        "20th c. (Five-Element Jin-Yong manual)",
        "",
        0,
        [],
        "水书五行金用择吉日书",
        "Shuishu wuxing jinyong zejiri shu [Five-Element Nayin Auspicious Usage Manual]",
    ),
    "EAP460/1/10": (
        "20th c. (bilingual 12-Branch 5-category table)",
        "",
        0,
        [],
        "十二支年仓白盗青明禄命择吉书",
        "Shi'er zhinian cang-bai-dao-qing-ming zeji shu [Twelve-Branch Five-Fate Bilingual Almanac]",
    ),
    "EAP460/5/1": (
        "Mid-20th c. red-ruled paper",
        "",
        0,
        [],
        "生犯占解",
        "Sheng fan zhan jie [Natal Collision Divination Manual — cover signed Meng Xuefang]",
    ),
    "EAP460/7/1": (
        "公元一九六三年古历二月十三日",
        "",
        1963,
        [(1963, "癸卯")],
        "潘再标记水书干支星禽朱墨彩绘择吉书",
        "Pan Zaibiao shuishu ganzhi xingqin zeji shu [Polychrome Star-Beast & Red-Grid Divination Book]",
    ),
    "EAP460/11/2": (
        "Late Qing–Early Republic (Pan Wenjun corpus)",
        "",
        0,
        [],
        "潘文均订水书灵兽象形干支择吉书",
        "Pan Wenjun ding shuishu lingshou xiangxing zeji shu [Zoomorphic Spirit-Beast Divination Manual]",
    ),
    "EAP460/11/4": (
        "光緒二十四年戊戌(1898)至大漢元年辛亥(1911)",
        "戊戌;壬寅;甲辰;辛亥",
        1898,
        [(1898, "戊戌"), (1902, "壬寅"), (1904, "甲辰"), (1911, "辛亥")],
        "子午卯酉年订吉书",
        "Ziwu maoyou nian dingji shu [Cardinal-Branch Almanac — 4 Mod-60 flyleaf dates 1898–1911]",
    ),
    "EAP460/12/1": (
        "Late 19th c. (Bailai No. 48)",
        "",
        0,
        [],
        "潘家益藏水汉合璧十二生年葬课吉凶书",
        "Pan Jiayi cang shui-han hebi sangke jixiong shu [Bilingual Natal & Funerary Divination Manual]",
    ),
    "EAP460/13/1": (
        "一九八零年庚申岁四月廿六日",
        "庚申",
        1980,
        [(1980, "庚申")],
        "八山忌山龍（封面题：這本坐山）",
        "Ba shan ji shan long [Taboo Stem-Branch Almanac of the Eight Mountain Dragons]",
    ),
    "EAP460/19/2": (
        "清光緒廿五年己亥歲",
        "己亥",
        1899,
        [(1899, "己亥")],
        "戌山起午方",
        "Xu shan qi wu fang [Auspicious Directions from Xu-Mountain — resolves BL '?']",
    ),
    "EAP460/20/5": (
        "公元一九八二年三月八日",
        "",
        1982,
        [(1982, "壬戌")],
        "日時記大葬",
        "Rishi ji dazang [Day-and-Hour Grand Burial Register — corrects BL truncated 'Liu']",
    ),
    "EAP460/23/3": (
        "清光緒廿六年八月十九日亥時 (1900-09-12)",
        "",
        1900,
        [(1900, "庚子")],
        "造書堂看大吉",
        "Zao shutang kan daji [Auspicious Almanac for Building a Study/Hall — 1900 Yang Youde]",
    ),
    "EAP460/23/4": (
        "Late Qing ca. 1895–1905 (Yang Youde corpus)",
        "",
        0,
        [],
        "杨有德书水书二十四山罗盘圆图择吉书",
        "Yang Youde shu ershisi shan luopan yuantu shu [Twenty-Four-Mountain Circular Compass Manual]",
    ),
    "EAP460/24/2": (
        "八七丁卯年十二月五日",
        "丁卯",
        1987,
        [(1987, "丁卯")],
        "五鬼［人神］生年月日時图书",
        "Wugui sheng nian yue ri shi tushu [Twelve-Branch Anthropomorphic Body-Spirit Divination Book]",
    ),
    "EAP460/24/4": (
        "公元一九八七丁卯年",
        "丁卯",
        1987,
        [(1987, "丁卯")],
        "分手出行吉凶方掌诀书",
        "Fenshou chuxing jixiongfang zhangjue shu [Palm-Joint Mnemonic & Travel Direction Manual]",
    ),
    "EAP460/27/2": (
        "中華民國三年正月廿日",
        "",
        1914,
        [(1914, "甲寅")],
        "丧葬作棺裁衣忌时书",
        "Sangzang zuoguan caiyi jishi shu [Coffin & Shroud Taboo-Hour Manual — ROC Year 3 = 1914]",
    ),
    "EAP460/27/4": (
        "Late Qing–Early Republic (Bailai No. 68)",
        "",
        0,
        [],
        "杨光禄朱署水书六栏甲子择吉总簿",
        "Yang Guanglu zhushu liulan jiazi zeji zongbu [Six-Column Rubricated Sexagenary Register]",
    ),
    "EAP460/27/5": (
        "癸丑年正月十五日 (unique Mod-60 match 1913)",
        "癸丑",
        1913,
        [(1913, "癸丑")],
        "癸丑年杨光禄计六乘五格干支朱圈历算表",
        "Guichou nian Yang Guanglu liuchengwu ge lisuan biao [1913 6x5 Ruled Rubricated Almanac]",
    ),
    "EAP460/28/3": (
        "20th c. (Bitong Village No. 6)",
        "",
        0,
        [],
        "貪四吉",
        "Tan si ji [Four-Auspiciousness Ritual Manual — Bitong Village Yang Guangming]",
    ),
    "EAP460/28/5": (
        "20th c. (Bitong Village No. 1)",
        "",
        0,
        [],
        "這本觀天罡平吉",
        "Zhe ben guan tiangang pingji [Tiangang Star Divination Manual — restores truncated title]",
    ),
    "EAP460/28/6": (
        "20th c. (Bitong Village tag 324)",
        "",
        0,
        [],
        "看接親",
        "Kan jie qin [Bridal Procession Auspicious Day Manual — illustrated umbrella cover]",
    ),
    "EAP460/28/7": (
        "20th c. (Bitong Village tag 325)",
        "",
        0,
        [],
        "看立房",
        "Kan li fang [House-Raising Auspicious Day Manual — illustrated shrine cover]",
    ),
    "EAP460/28/8": (
        "20th c. (Bitong Village No. 43)",
        "",
        0,
        [],
        "貪五九吉（附看白点分阴阳诀）",
        "Tan wu jiu ji [Fifth-and-Ninth Auspiciousness Manual with White-Dot Yin-Yang Key]",
    ),
    "EAP460/28/9": (
        "20th c. (Bitong Village No. 46)",
        "",
        0,
        [],
        "這本看生年用日安葬大吉·六十甲子",
        "Zhe ben kan shengnian yongri anzang daji [Natal-Year & Sixty-Jiazi Burial Almanac]",
    ),
    "EAP460/28/10": (
        "20th c. (Bitong Village No. 47)",
        "",
        0,
        [],
        "這本分富貴",
        "Zhe ben fen fugui [Wealth-and-Rank Divination Manual — Bitong Village No. 47]",
    ),
    "EAP460/29/2": (
        "Mid-to-late 20th c. (Rongjiang tag 263)",
        "",
        0,
        [],
        "年用男女日用品（五角宫室六十甲子格图）",
        "Nian yong nannv riyong pin [Sixty-Jiazi Pentagon Shrine Diagram Almanac]",
    ),
    "EAP460/30/9": (
        "公元一九八八年正月",
        "",
        1988,
        [(1988, "戊辰")],
        "姚昌棓钞水书干支横格日课书",
        "Yao Changbang [Changpei] chao shuishu hengge rike shu [1988 Fifteen-Row Ruled Register]",
    ),
    "EAP460/31/2": (
        "清光緒二十八年歲次壬寅六月十一日 (1902-07-15)",
        "壬寅",
        1902,
        [(1902, "壬寅")],
        "戌山忌午方",
        "Xu shan ji wu fang [Taboo Wu-Direction from Xu-Mountain — Pan [Tai] to Yang Changren]",
    ),
    "EAP460/31/3": (
        "Early 20th c. ca. 1900–1915 (Yang Changren)",
        "",
        0,
        [],
        "子午年卯酉方",
        "Zi wu nian mao you fang [Mao-You Directions in Zi-Wu Years — resolves BL '?' & owner]",
    ),
    "EAP460/31/5": (
        "Late 19th–early 20th c. (Bailai No. 78)",
        "",
        0,
        [],
        "杨昌仁藏双栏朱圈五行干支历算大本",
        "Yang Changren cang shuanglan wuxing ganzhi daben [Two-Tier Rubricated Five-Element Codex]",
    ),
    "EAP460/32/4": (
        "清宣統三年二月十九日立 (BL misconverted to 1912)",
        "",
        1911,
        [(1911, "辛亥")],
        "宣統三年杨光顺字记六十甲子纳音生年吉凶书",
        "Xuantong sannian Yang Guangshun liushi jiazi shu [1911 Xinhai Nayin Almanac — fixes BL 1912]",
    ),
    "EAP460/34/1": (
        "壬申年 (60-year cycle = 1872 or 1932)",
        "壬申",
        1872,
        [(1872, "壬申"), (1932, "壬申")],
        "壬申年六十甲子朱丝栏择吉通书·附探病忌企方位",
        "Renshen nian liushi jiazi zhusilan tongshu [83-Folio Red-Ruled Sixty-Jiazi Bilingual Almanac]",
    ),
    "EAP460/36/4": (
        "20th c. (Yao Changxi family corpus)",
        "",
        0,
        [],
        "斷單吉凶（附双幅二十四向辐射罗盘图）",
        "Duan dan ji xiong [Omen Divination Manual with Twin 24-Spoke Compass Wheels]",
    ),
    "EAP460/38/5": (
        "Early 20th c. (Bailai No. 121)",
        "",
        0,
        [],
        "姚昌周记水书日轮星象干支择吉书",
        "Yao Changzhou ji shuishu rilun xingxiang shu [Solar-Wheel & Stem-Branch Divination Manual]",
    ),
}


def main() -> int:
    with open(BLIND_STAGE1_TSV, "r", encoding="utf-8") as f:
        stage1_rows = list(csv.DictReader(f, delimiter="\t"))

    out_cols = [
        "shelfmark",
        "url_slug",
        "iiif_manifest_url",
        "bl_official_title",
        "bl_official_date",
        "blind_defect_category",
        "village_accession_tag",
        "scribe_or_custodian",
        "colophon_diplomatic_transcription",
        "attested_era_or_reign",
        "attested_ganzhi_year",
        "resolved_gregorian_year",
        "mod60_expected_ganzhi",
        "mod60_consistency_proof",
        "rescued_title_zh",
        "rescued_title_pinyin_en",
        "scan_orientation_note",
        "cover_colophon_bbox",
        "cover_colophon_iiif_slice_url",
        "inner_title_bbox",
        "inner_title_iiif_slice_url",
        "manifest_sha256",
    ]

    mod60_verified_cnt = 0
    with open(OUT_RESCUED_TSV, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(out_cols)

        for r in stage1_rows:
            sh = r["shelfmark"]
            reign, att_gz, greg_y, checks, title_zh, title_en = CHRONO_ANNOTATIONS[sh]

            if checks:
                proof_parts = []
                exp_gz_list = []
                for y_val, expected_gz in checks:
                    calc_gz = year_to_ganzhi(y_val)
                    if calc_gz != expected_gz:
                        raise AssertionError(f"Mod-60 mismatch on {sh}: {y_val} -> {calc_gz} != {expected_gz}")
                    idx60 = (y_val - 4) % 60
                    exp_gz_list.append(calc_gz)
                    proof_parts.append(f"({y_val}-4) mod 60 = {idx60} -> {calc_gz} [PASS]")
                if att_gz:
                    for g_tok in att_gz.split(";"):
                        assert g_tok in exp_gz_list, f"Attested {g_tok} not in {exp_gz_list}"
                    status = "MOD60_GANZHI_LOCKED: " + " ; ".join(proof_parts)
                else:
                    status = "REIGN_OR_GREGORIAN_DERIVED: " + " ; ".join(proof_parts)
                if sh == "EAP460/32/4":
                    status = "ERRATUM_BL_1912_FIXED_TO_1911: " + " ; ".join(proof_parts)
                exp_gz_str = ";".join(dict.fromkeys(exp_gz_list))
                mod60_verified_cnt += 1
            else:
                exp_gz_str = ""
                status = "NO_EXPLICIT_YEAR_ON_FOLIO (Dated by Fonds/codicology)"

            w.writerow([
                sh,
                r["url_slug"],
                f"https://eap.bl.uk/archive-file/{r['url_slug']}/manifest",
                r["official_title"],
                r["official_date_recorded"],
                r["blind_category"],
                r["verified_village_and_code"],
                r["verified_scribe_or_owner"],
                r["verified_colophon_transcription"],
                reign,
                att_gz,
                str(greg_y) if greg_y else "",
                exp_gz_str,
                status,
                title_zh,
                title_en,
                r["scan_orientation_note"],
                r["cover_colophon_bbox"],
                r["cover_colophon_iiif_slice_url"],
                r["inner_evidence_bbox"],
                r["inner_evidence_iiif_slice_url"],
                r["manifest_sha256"],
            ])

    print(
        f"Built {OUT_RESCUED_TSV}: {len(stage1_rows)} rescued volumes "
        f"({mod60_verified_cnt} dated volumes passed closed-form Mod-60 Ganzhi verification)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
