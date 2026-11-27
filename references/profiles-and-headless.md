# 成本分级路由、商品数字资产包与 Headless 无头契约

本文档面向跨境电商研发与自动化工程团队，解决三个落地难题：**如何按投流阶段控成本**、**如何跨项目复用商品资产**、**如何把 Hypit 接入 n8n / 飞书 / 自研素材中台**。

---

## 1. 两档成本分级路由策略（Draft vs Production Profiles）

跨境测品的铁律是：**90% 的素材死在测 CTR 阶段，只有跑出高点击/高完播的 10% 才值得花钱精修。** 建议在 Hypit Runtime 中维护两套独立 Profile，并在 `variant-matrix.json` 中按任务指定：

| 维度 | `draft-cheap`（测品草稿档） | `prod-hd`（放量精修档） |
| --- | --- | --- |
| **适用阶段** | 新品冷启动、批量测 10–30 个 Hook、跑通脚本节奏与安全区 | 已验证高 CTR 结构、准备加大广告预算放量、达人合作标杆片 |
| **画布分辨率** | `720 × 1280`（30fps，渲染快、体积小） | `1080 × 1920`（30fps/60fps，高清清晰度） |
| **画面策略** | 优先 **真实产品图 `still-video` 运镜 + 实拍片段 + 强动效字幕 + 低成本 Mini 视频模型** | 高表现力视频模型（如 Seedance / 可灵 / Veo 精修）+ 2K 角色定妆图 + 精细产品合成 |
| **配音与对齐** | 标准高性价比 TTS + 词级对齐 | 定制品牌达人音色 / 强情绪表现力语音 + 精细对齐与背景音乐 Ducking 混音 |
| **单条目标成本** | `$0.05 ~ $0.35`（纯图文动效可低至 `$0.02` 以内） | `$0.80 ~ $2.00`（复用 Body 换 Hook 可压至 `$0.30` 以内） |
| **升级路径** | 测出高 CTR 变体后，保留同一套 `.svml` 脚本与语义结构，**仅切换 Profile 为 `prod-hd` 升级画质重渲染** | — |

> **国内/跨境混合网关实践**：
> 团队常用统一 API 网关（如 HypiHub、HiAPI、Monid、OpenRouter 或自建中转站）或国内供应商（即梦/Seedance、可灵、海螺）配合海外语音（ElevenLabs）。所有密钥统一通过 `hypit auth` 或凭证存储管理，**严禁将任何 API Key 硬编码进 `sku-brief.json`、`variant-matrix.json` 或 `.svml` 文件中**。

---

## 2. 跨项目商品数字资产包（Product Asset Kit）

为避免同一商品每次做新视频都重复抠图、找字体、配品牌色、写片尾 CTA，为每个主力 SKU 建立一次性的 `kit/` 目录，供全店所有视频项目引用：

```text
assets-library/products/<sku-id>/
├── kit.json                  # 资产索引：主图、透明底图、实拍片段列表、品牌色、允许宣称列表
├── cutouts/
│   ├── front-transparent.png # 正面透明底高清抠图（用于画中画/卡片弹出）
│   ├── angle-transparent.png # 45° 透明底抠图
│   └── package-contents.png  # 全家福配件图
├── raw-footage/
│   ├── demo-01.mp4           # 真实使用演示片段（无字幕原片）
│   └── detail-02.mp4         # 材质/接口实拍近景
├── brand/
│   ├── palette.svs           # 品牌主色、强调色、价格贴纸配方
│   └── logo.svg              # 矢量 Logo（严禁 AI 重画）
└── personas/
    └── host-anchor.png       # 固定品牌达人/主理人形象锚点图（跨视频保持人设一致）
```

**工程收益**：新立项一条该 SKU 的广告视频时，直接挂载 `assets-library/products/<sku-id>/`，开箱即用，天然保证全店视觉统一与商品 100% 保真。

---

## 3. Headless 无头流水线契约（CI / 中台集成）

当需要通过脚本、n8n、飞书多维表格或内部素材系统自动驱动 Hypit 批产时，跳过人工 Studio 交互，严格执行以下 **5 步确定性流水线**：

### Step 1：输入契约
传入两个 JSON 文件：
- `sku-brief.json`（商品事实与素材路径）
- `variant-matrix.json`（变体组合、平台、Profile 档位、预算上限 `batch_budget_cap`）

### Step 2：前置门禁（Zero-Cost Gate）
执行：
```bash
python3 scripts/preflight_check.py \
  --sku ./sku-brief.json \
  --matrix ./variant-matrix.json \
  --json-out ./out/preflight-report.json
```
- 退出码 `0`：全部通过，进入 Step 3；
- 退出码非 `0`：存在合规红线词、缺失实拍文件、单位本地化冲突或预算超限，**直接终止流水线并返回结构化错误 JSON**，不消耗任何模型 API 费用。

### Step 3：语法校验与计划检查
对生成的每个变体执行：
```bash
hypit check ./variants/<variant-id>.svrun
hypit plan ./variants/<variant-id>.svrun --json
```
确认依赖图合法、`<build-record>` 缓存命中符合预期。

### Step 4：批产渲染与容错
- 单个变体构建失败**不得阻塞整批队列**；记录失败原因及已产出的中间 `Outputs`（方便后续重试时通过 `<build-record>` 续跑，避免重复扣费）。
- 每个变体完成后自动截取 3 张关键验收帧（`t=1.0s` Hook 帧、中段 `Product` 帧、结尾 `CTA` 帧）用于自动化或飞书卡片快速人工抽检。

### Step 5：标准化输出契约（`out/manifest.json`）

流水线结束后统一写入 `out/manifest.json`，供上游业务系统直接读取入库：

```json
{
  "sku_id": "MGDK01",
  "run_at": "2026-11-27T12:30:00+08:00",
  "profile": "draft-cheap",
  "master_build_id": "bld_example_master",
  "budget_cap_usd": 5.0,
  "estimated_total_usd": 1.45,
  "summary": {
    "total": 4,
    "succeeded": 4,
    "failed": 0
  },
  "variants": [
    {
      "variant_id": "H1_US_TKShop",
      "output_filename": "MGDK01_US_TKShop_en-US_PAS_H1_OFF30_draft_9x16.mp4",
      "output_path": "./out/exports/MGDK01_US_TKShop_en-US_PAS_H1_OFF30_draft_9x16.mp4",
      "status": "succeeded",
      "reuse_mode": "hook_only",
      "reused_body_build_id": "bld_example_master",
      "estimated_cost_usd": 0.35,
      "snapshots": [
        "./out/snapshots/H1_US_TKShop_hook.png",
        "./out/snapshots/H1_US_TKShop_product.png",
        "./out/snapshots/H1_US_TKShop_cta.png"
      ],
      "compliance_passed": true
    }
  ]
}
```
