# 跨境电商高转化短视频模板（E-commerce Formats）

本文档面向 TikTok Shop、Meta Ads（FB/IG Reels）及 YouTube Shorts 投流与自然流带货，提供 5 套经过验证的转化结构。所有模板均按 **`Hook（0–3s）` → `Body（主体证明）` → `CTA（促单收口）`** 三段式拆解，以便在 SVML `<script>` 中做独立分段与 `<build-record>` 缓存复用。

---

## 1. 通用三段式 `<script>` 分段规范

为了支持后续“只换前 3 秒 Hook”或“只换结尾价格 CTA”的零浪费裂变，SVML 中统一使用以下语义分段命名：

```svml
<script id="ad-story">
  <hook>
    <HOST>Stop scrolling if your desk looks like @{pain}a rat's nest of cables.@{/pain}
  </hook>
  <body>
    <HOST>This @{product}3-in-1 magnetic dock@{/product} snaps your phone, watch, and earbuds in @{proof}one second@{/proof}—no more tangled cords.
  </body>
  <cta>
    <HOST>Tap the @{cta}orange cart below@{/cta} while the @{offer}30% off flash deal@{/offer} is still live.
  </cta>
</script>
```

> **开发约定**：
> - `<hook>`、`<body>`、`<cta>` 分别对应独立的音频/视频生成节点或实拍剪辑节点，不要混在一个大镜头里生成，否则换 Hook 时无法复用 Body。
> - 关键语义锚点统一使用 `@{pain}`、`@{product}`、`@{proof}`、`@{offer}`、`@{cta}`，便于通用贴纸/价格卡/卖点条组件直接绑定时间轴事件。

---

## 2. 五大高转化跨境带货模板

### 模板 1：PAS 痛点放大解决型（Problem – Agitate – Solve）
- **适用类目**：家居收纳、小家电、清洁工具、办公数码、宠物用品。
- **典型时长**：15–22 秒。
- **节奏拆解**：
  1. **Hook（0–3s）**：强视觉痛点反差（杂乱/漏水/耗时/丑陋）+ 否定式/提问式大字标题（如 *"Still scrubbing for 20 minutes?"*）。
  2. **Agitate + Product Reveal（3–8s）**：切换真实产品出场，用 1 个动作直观化解痛点（**必须使用真实产品素材或实拍图合成**）。
  3. **Proof & Details（8–15s）**：2–3 个核心卖点快切（材质、便携/省时细节、配件清单），每 2–3 秒换一次景别或贴纸。
  4. **CTA（15–20s）**：价格锚点/限时折扣卡 + 明确指向动作（TikTok Shop 指向左下角小黄车；独立站 Meta Ads 指向 *Shop Now*）。
- **变体裂变重点**：同一套 Body 搭配 3–5 种痛点人群 Hook（宝妈 / 租房党 / 上班族 / 强迫症）。

### 模板 2：Before / After 强反差实测型（合规版）
- **适用类目**：清洁去污、收纳整理、灯光氛围、车品、宠物除毛、厨房神器。
- **合规红线预警**：**严禁用于减肥/医美/皮肤病治疗等人体功效 Before/After 对比**（TikTok / Meta 极高概率直接拒审封户）；仅限物体、环境、效率与收纳类对比。
- **节奏拆解**：
  1. **Hook（0–3s）**：上下分屏或左右滑动蒙版对比，首帧直接亮出最脏/最乱 vs 最干净的视觉结果。
  2. **Body（3–14s）**：展示使用过程（1-2-3 步极简操作）+ 关键参数卡（尺寸、容量、续航等，严格对应目标站点单位）。
  3. **CTA（14–18s）**：复盘前后结果对比 + 引导下单。

### 模板 3：达人口播 + 真实商品画中画（UGC Talking-Head + Product PiP）
- **适用类目**：美妆个护（合规日常体验向）、服饰配饰、3C 配件、礼品/爆品测评。
- **为什么最适合 Hypit**：
  - AI 视频模型擅长生成自然情绪表达的达人 A-roll 口播；
  - 真实商品通过 `visual:Clip` 以画中画（PiP）、半屏分屏或全屏 B-roll 切入，**彻底规避 AI 生成商品 Logo/文字畸变**。
- **节奏拆解**：
  1. **Hook（0–3s）**：达人直视镜头抛出反常识/种草开场（*"I almost didn't buy this until I saw..."*），同时屏幕右上/中上弹出真实商品透明底图卡片。
  2. **Body（3–16s）**：达人声音持续作为主音轨，画面在「达人反应」与「真实商品特写/实拍视频」之间按 `@{product}` / `@{proof}` 语义锚点来回切换。
  3. **CTA（16–20s）**：回到达人手持/指向手势 + 底部安全区上方弹出价格/折扣条。

### 模板 4：开箱即用测评型（Unboxing & First-Impression）
- **适用类目**：客单价较高的 3C 数码、户外装备、露营灯、礼盒装产品、多配件套装。
- **节奏拆解**：
  1. **Hook（0–3s）**：拆箱/撕膜/咔哒卡扣的 ASMR 爽感画面 + 强价值感钩子（*"Everything you get for under \$39"*）。
  2. **Body（3–15s）**：清单式逐件亮相（主机 + 配件 + 材质近景），配合 Hypit 列表动效组件在单词锚点逐项打勾（Checklist Reveal）。
  3. **CTA（15–20s）**：全家福定格画面 + 质保/包邮/限时优惠背书。

### 模板 5：问题—实测—背书—促单（Hook-Demo-Trust-Offer，适合 Meta 信息流）
- **适用类目**：功能型高客单独立站产品（Shopify / Amazon 站外引流）。
- **节奏拆解**：
  1. **Hook（0–3s）**：精准叫出目标人群（*"Attention frequent flyers..."*）+ 视觉冲突画面。
  2. **Demo（3–12s）**：一镜或三切讲清核心机制（为什么它比普通款好）。
  3. **Trust（12–17s）**：真实买家评价卡片样式（仅可使用已核实的真实数据/用户提供的评价，**严禁伪造评价或虚假五星数量**）或工艺/检测事实展示。
  4. **Offer（17–22s）**：清晰价格对比 + 独立站行动号召（*Tap Shop Now*）。

---

## 3. 前 3 秒黄金 Hook 公式库（用于矩阵批产）

做 SKU 矩阵裂变时，默认从以下 5 类角度各生成 1 条 Hook，用于广告赛马测 CTR：

| Hook 类型 | 核心机制 | 英文示例模板（US/UK） |
| --- | --- | --- |
| **H1 痛点直击** | 指出观众每天忍受的麻烦 | *"Stop wasting 10 minutes every morning on [pain]..."* |
| **H2 反常识/反差** | 打破预期，制造好奇缺口 | *"I threw away my \$100 [old tool] after trying this..."* |
| **H3 精准叫人** | 过滤精准买家人群 | *"If you have [specific scenario], you need to see this."* |
| **H4 视觉结果前置** | 首帧先看最爽的结果 | *"Watch what happens to [mess/problem] in 5 seconds."* |
| **H5 价格/价值锚点** | 强性价比反差（需基于真实售价） | *"Why is nobody talking about this under-\$[price] [product]?"* |

---

## 4. 选型决策速查

- **只有产品白底图/实拍图，没有实拍视频** → 优先选 **模板 3（达人口播 + 实拍图动效画中画）** 或 **模板 1（PAS + `still-video` 局部推拉镜头）**。
- **有 5–10 秒产品实拍演示视频** → 优先选 **模板 1（PAS）**、**模板 2（Before/After）** 或 **模板 4（开箱）**，把实拍视频直接作为 `Body` 核心轨道。
- **多 SKU 快速测品阶段（预算紧）** → 优先用 **模板 3 的精简图文动效版**（纯 TTS 配音 + 真实图运镜 + 强节奏卡拉 OK 字幕），先测 CTR，跑出爆款再升级 AI 达人视频精修。
