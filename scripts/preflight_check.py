#!/usr/bin/env python3
"""
Hypit Shop Pre-flight Gate Script
在提交任何付费生成/渲染前，执行零成本自动化预检：
1. SKU 事实与真实商品素材检查（防 AI 幻觉畸变）
2. 平台广告政策违禁词与跨平台引流冲突检查（TikTok Shop / Meta / Shorts）
3. 站点货币与度量衡本地化一致性检查
4. 批量变体预算上限检查（batch_budget_cap_usd）
5. 自动生成标准化投放命名清单（{SKU}_{Site}_{Platform}_{Lang}_{Format}_{HookID}_{OfferID}_{Profile}_{Ratio}.mp4）
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any


# 高危阻断级广告违禁词（默认直接触发 error）
BLOCKING_CLAIM_PATTERNS: list[tuple[str, str]] = [
    (r"\b(cure|cures|cured|heal|heals|treat disease|prevent cancer)\b", "医疗/疾病治疗宣称（高危封户项）"),
    (r"\bfda\s+approved\b", "未经资质核验的 FDA Approved 宣称"),
    (r"\b(100%\s*(effective|guaranteed|works)|guaranteed\s+results?)\b", "绝对化效果保证宣称"),
    (r"\b(miracle|permanent\s+fix|instant\s+weight\s+loss|burn\s+belly\s+fat\s+overnight)\b", "夸大功效/减重敏感词"),
    (r"\b(only\s+\d+\s+left\s+in\s+stock|ending\s+in\s+\d+\s+minutes?|free\s+forever)\b", "疑似虚假稀缺/倒计时促销陷阱"),
    (r"(根治|包治百病|100%有效|绝对有效|国家级|全网第一|三天瘦|一夜祛痘)", "中文绝对化/医疗夸大宣称"),
    (r"(รักษาหายขาด|การันตีผล\s*100%|ผอมทันใจใน\s*\d+\s*วัน|เห็นผล\s*100%)", "泰语绝对化/医疗减肥夸大宣称"),
]

# 警告级提示词（需人工核实是否有真实依据）
WARNING_CLAIM_PATTERNS: list[tuple[str, str]] = [
    (r"\b(clinically\s+proven|doctor\s+recommended|#1\s+best)\b", "权威背书/排名类宣称，需确保具备真实证明材料"),
    (r"\b(dupe|knockoff|killer)\b", "疑似影射竞品词，注意平台知识产权风险"),
]

# 平台专属引流冲突检查
TKSHOP_FORBIDDEN_REDIRECTS = [
    (r"\b(amazon|shopify|link\s+in\s+bio|my\s+website|go\s+to\s+www\.)\b", "TikTok Shop 视频禁止引导站外购买，请改为站内小黄车引导"),
]
META_FORBIDDEN_TERMS = [
    (r"\b(orange\s+cart|yellow\s+basket|tiktok\s+shop|tiktok\s+made\s+me)\b", "Meta 广告素材不应出现 TikTok 平台专属术语"),
]

SITE_CURRENCY_SYMBOL = {
    "US": "$",
    "UK": "£",
    "DE": "€",
    "FR": "€",
    "ES": "€",
    "IT": "€",
    "JP": "¥",
    "TH": "฿",
    "PH": "₱",
    "VN": "₫",
}

DEFAULT_UNIT_COSTS = {
    "full": 1.00,
    "hook_only": 0.30,
    "overlay_only": 0.00,
    "dub_only": 0.15,
}


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def check_text_patterns(
    text: str,
    patterns: list[tuple[str, str]],
    severity: str,
    context: str,
    issues: list[dict[str, str]],
) -> None:
    for pattern, reason in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            issues.append(
                {
                    "severity": severity,
                    "context": context,
                    "matched": match.group(0),
                    "message": reason,
                }
            )


def build_output_filename(sku_id: str, variant: dict[str, Any], profile: str) -> str:
    profile_short = profile.split("-")[0]
    parts = [
        sku_id,
        variant.get("site", "US"),
        variant.get("platform", "TKShop"),
        variant.get("language", "en-US"),
        variant.get("format", "PAS"),
        variant.get("hook_id", "H1"),
        variant.get("offer_id", "STD"),
        profile_short,
        variant.get("ratio", "9x16"),
    ]
    sanitized = [re.sub(r"[^A-Za-z0-9\-]", "", str(p)) for p in parts]
    return "_".join(sanitized) + ".mp4"


def run_preflight(
    sku_data: dict[str, Any],
    matrix_data: dict[str, Any],
    base_dir: Path,
    check_files: bool,
) -> dict[str, Any]:
    issues: list[dict[str, str]] = []
    planned_variants: list[dict[str, Any]] = []

    sku_id = str(sku_data.get("sku_id", "")).strip()
    if not sku_id:
        issues.append({"severity": "error", "context": "sku", "matched": "", "message": "缺少 sku_id"})

    matrix_sku = str(matrix_data.get("sku_id", "")).strip()
    if matrix_sku and sku_id and matrix_sku != sku_id:
        issues.append(
            {
                "severity": "error",
                "context": "matrix",
                "matched": matrix_sku,
                "message": f"matrix.sku_id ({matrix_sku}) 与 sku.sku_id ({sku_id}) 不一致",
            }
        )

    # 1. 检查真实商品资产，防范 AI 凭空生成导致货不对板
    real_assets = sku_data.get("real_assets", {})
    asset_paths: list[str] = []
    for key in ("cutout_images", "studio_images", "raw_video_clips"):
        vals = real_assets.get(key, [])
        if isinstance(vals, list):
            asset_paths.extend(vals)
    if not asset_paths:
        issues.append(
            {
                "severity": "error",
                "context": "sku.real_assets",
                "matched": "",
                "message": "未提供任何真实产品图片或实拍视频素材，禁止纯靠 AI 臆造商品外观",
            }
        )
    elif check_files:
        for rel_path in asset_paths:
            full_path = (base_dir / rel_path).resolve()
            if not full_path.exists():
                issues.append(
                    {
                        "severity": "error",
                        "context": "sku.real_assets",
                        "matched": rel_path,
                        "message": f"真实商品素材文件不存在: {full_path}",
                    }
                )

    forbidden_competitors = [
        c.strip()
        for c in sku_data.get("compliance_notes", {}).get("forbidden_competitor_mentions", [])
        if isinstance(c, str) and c.strip()
    ]

    # 2. 检查变体矩阵、文案合规、站点本地化与预算上限
    profile = str(matrix_data.get("profile", "draft-cheap"))
    budget_cap = float(matrix_data.get("batch_budget_cap_usd", 0.0))
    unit_costs = {**DEFAULT_UNIT_COSTS, **matrix_data.get("unit_cost_estimates_usd", {})}
    master_build_id = str(matrix_data.get("master_build_id", "")).strip()
    variants = matrix_data.get("variants", [])

    if not variants:
        issues.append({"severity": "error", "context": "matrix.variants", "matched": "", "message": "变体列表为空"})

    total_estimated_cost = 0.0
    seen_filenames: set[str] = set()

    for idx, v in enumerate(variants):
        vid = str(v.get("variant_id") or f"variant_{idx + 1}")
        platform = str(v.get("platform", "TKShop"))
        site = str(v.get("site", "US")).upper()
        reuse_mode = str(v.get("reuse_mode", "full"))

        if reuse_mode not in unit_costs:
            issues.append(
                {
                    "severity": "error",
                    "context": vid,
                    "matched": reuse_mode,
                    "message": f"不支持的 reuse_mode: {reuse_mode}，可选: {', '.join(unit_costs.keys())}",
                }
            )
            est_cost = unit_costs["full"]
        else:
            est_cost = float(unit_costs[reuse_mode])

        if reuse_mode != "full" and (not master_build_id or "REPLACE_WITH" in master_build_id):
            issues.append(
                {
                    "severity": "warning",
                    "context": vid,
                    "matched": master_build_id,
                    "message": f"reuse_mode='{reuse_mode}' 依赖母版 build_id，实际构建前请填入真实 master_build_id",
                }
            )

        total_estimated_cost += est_cost

        # 汇总该变体的全部文本（口播 + 画面贴纸）
        script_obj = v.get("script", {})
        overlays_obj = v.get("overlays", {})
        combined_text = " ".join(
            str(x)
            for x in [
                script_obj.get("hook", ""),
                script_obj.get("body", ""),
                script_obj.get("cta", ""),
                overlays_obj.get("hook_title", ""),
                overlays_obj.get("price_badge", ""),
                overlays_obj.get("cta_text", ""),
            ]
            if x
        )

        check_text_patterns(combined_text, BLOCKING_CLAIM_PATTERNS, "error", f"{vid}.compliance", issues)
        check_text_patterns(combined_text, WARNING_CLAIM_PATTERNS, "warning", f"{vid}.compliance", issues)

        if platform.lower() == "tkshop":
            check_text_patterns(combined_text, TKSHOP_FORBIDDEN_REDIRECTS, "error", f"{vid}.platform", issues)
        elif platform.lower() == "meta":
            check_text_patterns(combined_text, META_FORBIDDEN_TERMS, "error", f"{vid}.platform", issues)

        for comp in forbidden_competitors:
            if re.search(rf"\b{re.escape(comp)}\b", combined_text, flags=re.IGNORECASE):
                issues.append(
                    {
                        "severity": "error",
                        "context": f"{vid}.competitor",
                        "matched": comp,
                        "message": f"文案中提及了禁用竞品品牌词: {comp}",
                    }
                )

        # 检查美区度量衡与站点货币符号一致性
        if site == "US" and re.search(r"\b\d+(\.\d+)?\s*(cm|mm|ml)\b", combined_text, flags=re.IGNORECASE):
            issues.append(
                {
                    "severity": "warning",
                    "context": f"{vid}.localization",
                    "matched": "metric unit in US",
                    "message": "美区（US）脚本/贴纸中出现公制单位（cm/mm/ml），建议优先换算为英制（in/oz）",
                }
            )

        expected_sym = SITE_CURRENCY_SYMBOL.get(site)
        price_badge = str(overlays_obj.get("price_badge", ""))
        if expected_sym and price_badge:
            other_syms = [s for s in set(SITE_CURRENCY_SYMBOL.values()) if s != expected_sym]
            for other in other_syms:
                if other in price_badge:
                    issues.append(
                        {
                            "severity": "error",
                            "context": f"{vid}.currency",
                            "matched": price_badge,
                            "message": f"{site} 站点价格贴纸使用了错误货币符号 '{other}'，应使用 '{expected_sym}'",
                        }
                    )

        output_name = build_output_filename(sku_id or "SKU", v, profile)
        if output_name in seen_filenames:
            issues.append(
                {
                    "severity": "error",
                    "context": f"{vid}.naming",
                    "matched": output_name,
                    "message": f"变体导出文件名冲突: {output_name}，请区分 hook_id/offer_id/platform",
                }
            )
        seen_filenames.add(output_name)

        planned_variants.append(
            {
                "variant_id": vid,
                "reuse_mode": reuse_mode,
                "estimated_cost_usd": round(est_cost, 4),
                "output_filename": output_name,
            }
        )

    total_estimated_cost = round(total_estimated_cost, 4)
    if budget_cap <= 0:
        issues.append(
            {
                "severity": "error",
                "context": "matrix.budget",
                "matched": str(budget_cap),
                "message": "必须设置大于 0 的 batch_budget_cap_usd 预算上限",
            }
        )
    elif total_estimated_cost > budget_cap:
        issues.append(
            {
                "severity": "error",
                "context": "matrix.budget",
                "matched": f"${total_estimated_cost} > ${budget_cap}",
                "message": f"批产预估总费用 (${total_estimated_cost}) 超出预算上限 (${budget_cap})，请减少变体或切换至 draft-cheap 档位",
            }
        )

    error_count = sum(1 for i in issues if i["severity"] == "error")
    warning_count = sum(1 for i in issues if i["severity"] == "warning")

    return {
        "passed": error_count == 0,
        "sku_id": sku_id,
        "profile": profile,
        "variant_count": len(planned_variants),
        "estimated_total_usd": total_estimated_cost,
        "budget_cap_usd": budget_cap,
        "error_count": error_count,
        "warning_count": warning_count,
        "issues": issues,
        "planned_variants": planned_variants,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Hypit Shop 跨境电商合规、本地化与预算前置门禁检查")
    parser.add_argument("--sku", required=True, help="sku-brief.json 路径")
    parser.add_argument("--matrix", required=True, help="variant-matrix.json 路径")
    parser.add_argument("--check-files", action="store_true", help="同时校验真实商品素材文件是否存在于磁盘")
    parser.add_argument("--json-out", help="可选：输出结构化 JSON 报告路径（供 Headless 流水线消费）")
    args = parser.parse_args()

    sku_path = Path(args.sku).resolve()
    matrix_path = Path(args.matrix).resolve()

    sku_data = load_json(sku_path)
    matrix_data = load_json(matrix_path)

    report = run_preflight(sku_data, matrix_data, base_dir=sku_path.parent, check_files=args.check_files)

    if args.json_out:
        out_path = Path(args.json_out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    status = "PASS" if report["passed"] else "BLOCKED"
    print(f"[Hypit Shop Pre-flight] {status}")
    print(
        f"SKU: {report['sku_id']} | Profile: {report['profile']} | "
        f"Variants: {report['variant_count']} | "
        f"Est. Cost: ${report['estimated_total_usd']:.2f} / Cap: ${report['budget_cap_usd']:.2f}"
    )

    if report["issues"]:
        print("\nIssues:")
        for item in report["issues"]:
            tag = "ERROR" if item["severity"] == "error" else "WARN"
            extra = f" ({item['matched']})" if item["matched"] else ""
            print(f"  [{tag}] {item['context']}{extra}: {item['message']}")

    print("\nPlanned Output Naming:")
    for pv in report["planned_variants"]:
        print(f"  - {pv['variant_id']} [{pv['reuse_mode']}, ${pv['estimated_cost_usd']:.2f}] -> {pv['output_filename']}")

    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
