# SKU 矩阵裂变与 `build-record` 增量缓存批产规范

跨境投流的核心竞争力不是“花 3 小时打磨 1 条艺术片”，而是**把 1 套已验证的母版，用最低的边际 API 成本裂变出 10–50 条赛马变体**。本文档规范如何把 Hypit 的 `<build-record>` 和 `<satisfy>` 机制工程化为标准的矩阵批产流水线。

---

## 1. 母版拆分架构（Master Decomposition）

为了实现局部重算、全局复用，任何电商母版项目都必须按以下目录组织：

```text
projects/<sku-id>/
├── sku-brief.json            # 商品唯一事实源（参数、卖点、价格、真实素材路径）
├── variant-matrix.json       # 变体裂变配置表（Hook / 人设 / CTA / 语言 / 预算上限）
├── kit/                      # 商品数字资产包（透明底图、实拍片段、品牌色板/字体、通用组件）
├── master/
│   ├── main.svml             # 母版主工程（严格分段：hook / body / cta）
│   ├── look.svs              # 品牌视觉与字幕样式配方
│   ├── safe-zones.svml       # 平台安全区 Frame 定义
│   └── master.svrun          # 母版全量构建 Run（记录产出的 master_build_id）
├── variants/
│   ├── <variant-id>.svml     # 仅替换变动段落的轻量变体 Source
│   └── <variant-id>.svrun    # 通过 <build-record> 复用母版 Body 的增量 Run
└── out/
    ├── manifest.json         # 批产结果总清单（供业务系统/中台消费）
    └── exports/              # 按标准化命名导出的成片 MP4 与验收快照
```

---

## 2. 三大高频裂变场景的增量复用范式

### 场景 A：换前 3 秒 Hook（最常用，省 65%–80% 生成成本）
- **变动部分**：`hook-performance.video`、`hook-media`、`hook-alignment`、前 3 秒大字标题。
- **锁定复用部分**：`body-media`、`body-domain`、`body-alignment`、`cta-media`、`cta-domain`、`cta-alignment`、全部产品 B-roll。
- **增量 `.svrun` 写法示例**：

```svrun
<?svml using="@hypit/markup/run@1"?>
<svrun version="1">
  <author source="./variants/hook-h2-contrast.svml"/>
  <target output="final.video"/>

  <!-- 锁定复用母版已生成的 Body 媒体、时间域与词级对齐 -->
  <build-record id="keep-body-media" build="bld_MASTER_ID" output="body-normalized.media"/>
  <build-record id="keep-body-domain" build="bld_MASTER_ID" output="body-normalized.domain"/>
  <build-record id="keep-body-align" build="bld_MASTER_ID" output="body-alignment.alignment"/>

  <!-- 锁定复用母版已生成的 CTA 段落 -->
  <build-record id="keep-cta-media" build="bld_MASTER_ID" output="cta-normalized.media"/>
  <build-record id="keep-cta-domain" build="bld_MASTER_ID" output="cta-normalized.domain"/>
  <build-record id="keep-cta-align" build="bld_MASTER_ID" output="cta-alignment.alignment"/>

  <satisfy output="body-normalized.media" candidate="keep-body-media"/>
  <satisfy output="body-normalized.domain" candidate="keep-body-domain"/>
  <satisfy output="body-alignment.alignment" candidate="keep-body-align"/>
  <satisfy output="cta-normalized.media" candidate="keep-cta-media"/>
  <satisfy output="cta-normalized.domain" candidate="keep-cta-domain"/>
  <satisfy output="cta-alignment.alignment" candidate="keep-cta-align"/>
</svrun>
```

### 场景 B：换结尾 CTA / 价格贴纸 / 促销活动（近乎零模型成本）
- **变动部分**：仅改动 `<typo:Flow>` 价格/折扣文字、贴纸颜色或平台引导语（如把 TikTok 小黄车文案改为 Meta *Shop Now*，或大促期间把 `20% OFF` 改为 `Black Friday 35% OFF`）。
- **锁定复用部分**：若口播不变，直接复用全片所有 `media`、`domain`、`alignment`；**零视频/语音模型调用**，仅重新走本地 HTML/Chromium 合成渲染。
- 若结尾 CTA 口播有微调，仅重算 `cta` 段，锁定 `hook` 和 `body`。

### 场景 C：多语种站点本地化（US → UK / ES / DE / SEA）
- **变动部分**：翻译后的 `<script>`（须做本地化改写与单位/货币换算，而非机翻）、对应语言的 TTS 配音与 WhisperX 词级对齐、字幕字体（如泰语/越南语/日文需切换支持对应字符集的字体包）。
- **锁定复用部分**：所有**无口型冲突的产品实拍 B-roll、空镜、抠图商品动效素材**全部通过 `<build-record>` 或 `<file>` 直接复用；仅对露脸口播镜头重新生成或切换为画外音+产品实拍。
- **时间轴自动重排优势**：由于 Hypit 字幕与卖点贴纸均绑定在 `@{product}` / `@{proof}` / `@{cta}` 语义锚点上，西班牙语/德语语速拉长时，**画面切换与贴纸弹出自动跟随新语种词级时间重排**，无需手动重拉秒数。

---

## 3. 批量预算门禁（Batch Budget Cap）

在批量提交 `hypit build` 前，必须执行成本预估并由 [preflight_check.py](../scripts/preflight_check.py) 强制校验：

1. **先 `hypit plan` 看真实剩余工作量**：确认 `build-record` 已正确命中，确认不会意外触发全量重算；
2. **分档估算公式**：
   - `full`（全量新生成）：`单条全量成本 × 数量`
   - `hook_only`（仅换前 3 秒 Hook，复用 Body+CTA）：约 `单条全量成本 × 0.25 ~ 0.35`
   - `overlay_only`（仅换字幕/价格贴纸/平台安全区）：约 `$0.00`（纯本地渲染）
   - `dub_only`（换配音+多语种对齐，复用实拍画面）：仅计 TTS + WhisperX 费用
3. **硬止损规则**：当 `total_estimated_cost > batch_budget_cap` 时，**脚本阻断执行**，向用户汇报超支明细，建议缩减变体数或降级为 `draft-cheap` 测品档。

---

## 4. 标准化广告投放命名规范

所有批产导出的成片与元数据统一采用机器可解析的命名格式，方便直接上传至 TikTok Ads Manager / Meta Ads Manager 或回流至素材分析系统（归因到具体 Hook / 语种 / 样式的 CTR 与 ROAS）：

```text
{SKU}_{Site}_{Platform}_{Lang}_{Format}_{HookID}_{OfferID}_{Profile}_{Ratio}.mp4
```

示例：
- `MGDK01_US_TKShop_en-US_PAS_H1_OFF30_draft_9x16.mp4`
- `MGDK01_US_TKShop_en-US_PAS_H2_OFF30_draft_9x16.mp4`
- `MGDK01_DE_Meta_de-DE_PAS_H1_OFF30_prod_9x16.mp4`

### 命名字段说明
- `SKU`：商品编码（字母数字短码，无空格）
- `Site`：`US` / `UK` / `DE` / `ES` / `MY` / `TH` / `VN` / `PH` / `ID` / `SG`
- `Platform`：`TKShop` / `Meta` / `Shorts`
- `Lang`：BCP-47 短码（`en-US` / `en-GB` / `es-MX` / `de-DE` / `th-TH` 等）
- `Format`：`PAS` / `BA` / `PiP` / `Unbox` / `HDTO`
- `HookID`：`H1` / `H2` / `H3` …
- `OfferID`：`OFF30` / `BFCM` / `STD` 等促销版本标签
- `Profile`：`draft`（草稿测品档）或 `prod`（精修放量档）
- `Ratio`：`9x16` / `4x5` / `1x1`
