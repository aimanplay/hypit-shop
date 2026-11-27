# 商品保真、平台合规红线与 UI 安全区规范

跨境电商短视频不同于娱乐内容，**货不对板、广告拒审、UI 遮挡字幕**会直接导致烧钱无转化甚至封户。本规范在进入 `hypit build` 之前作为强制门禁执行。

---

## 1. 真实商品防畸变规范（Product Fidelity Rules）

AI 生成模型（文生图 / 图生视频）在渲染小字包装、精确品牌 Logo、按键接口、比例尺寸时极易产生幻觉。执行以下分层策略：

### 允许 AI 生成的部分
- **人物与情绪表演**：达人口播（A-roll）、夸张反应、困惑/惊喜表情、生活方式背景人群。
- **痛点与环境空镜**：凌乱桌面、昏暗车库、暴雨户外、油腻灶台等氛围 B-roll（画面中不出现我方商品特写）。
- **概念隐喻画面**：用夸张视觉比喻痛点（如漏水计时器、缠成一团的线缆）。

### 强制使用真实素材的部分
- **商品主体特写 / 包装与 Logo 展示**：必须使用用户提供的实拍图、白底图、透明底抠图或实拍视频，通过 Hypit 的 `visual:Clip`、`media:still-video` 或前端动效组件（缩放/微摇/卡片弹出/光斑扫过）呈现在画面中。
- **尺寸、配件清单、接口细节**：必须严格基于用户提供的 `sku-brief.json` 事实参数，用 `typo:Flow` 或清单卡片组件渲染文字，**绝不交给图像模型直接画参数文字**。

### 折中场景（达人手持商品 / 使用场景融合）
- 若需要“达人手持商品”，必须：
  1. 先用带参考图能力的图像模型生成**关键静态首帧**，并与原商品图逐项核对：外观轮廓、颜色、Logo 方向、按键数量、尺寸比例是否一致；
  2. 静态图验收通过后，再以该图作为参考条件（reference-conditioned）生成轻幅度动作视频，避免大幅度旋转导致商品融化变形；
  3. 若生成图/视频仍出现包装文字乱码或变形，**立即回退为「达人口播 + 真实商品画中画/切镜」方案**，禁止带瑕疵交付。

---

## 2. 平台 UI 安全区硬约束（9:16 竖屏 1080 × 1920）

TikTok Shop、Instagram Reels、YouTube Shorts 在竖屏播放时会叠加顶部导航、右侧互动栏、底部文案与小黄车挂车卡。所有**字幕、痛点标签、卖点卡片、价格贴纸、CTA 按钮**必须严格放置在安全区内。

### 通用跨平台安全区坐标（推荐默认，兼容 TK Shop + Reels + Shorts）

基于 `1080 × 1920` 画布（使用百分比即可无损适配 `720 × 1280`）：

| 区域 | 边界百分比（相对 Canvas） | 1080×1920 像素参考 | 避让原因 |
| --- | --- | --- | --- |
| **顶部禁区** | `top: 0%` ~ `14%` | `0px` ~ `268px` | 顶部 Following/For You 标签、搜索图标、状态栏 |
| **右侧禁区** | `right: 84%` ~ `100%` | `907px` ~ `1080px` | 头像关注、点赞、评论、收藏、转发、音乐碟片 |
| **底部禁区（TikTok Shop 挂车）** | `bottom: 68%` ~ `100%` | `1305px` ~ `1920px` | **小黄车商品锚点卡**、标题文案、进度条、Shop Now 按钮 |
| **底部禁区（无挂车纯 Reels/Shorts）** | `bottom: 76%` ~ `100%` | `1460px` ~ `1920px` | 底部账号信息、文案、CTA 广告条 |
| **左侧留白** | `left: 0%` ~ `6%` | `0px` ~ `65px` | 防止曲面屏裁切与视觉贴边 |

### 推荐核心视觉分区（直接引用 [safe-zone-frames.svml](../templates/safe-zone-frames.svml)）

- **`safe-main`（全安全区，TK Shop 严格版）**：`left="6%" top="14%" right="84%" bottom="68%"`
- **`hook-banner`（顶部大字 Hook 标题区）**：`left="6%" top="15%" right="84%" bottom="28%"`
- **`product-stage`（中景核心产品/画中画展示区）**：`left="6%" top="29%" right="84%" bottom="54%"`
- **`caption-zone`（黄金口播字幕区，避开小黄车且不遮人脸）**：`left="6%" top="55%" right="84%" bottom="67%"`
- **`cta-card-zone`（结尾促单/价格卡区，位于小黄车正上方）**：`left="6%" top="52%" right="84%" bottom="67%"`

> **验收铁律**：渲染 Snapshot 检查帧时，如果任何文字、图标或商品主体落入底部 `68%` 以下（TK Shop）或右侧 `84%` 以右，**视为布局失败，必须调整 `Frame` 后重检**。

---

## 3. 跨境广告合规预检红线（Compliance Gate）

以下规则已在 [preflight_check.py](../scripts/preflight_check.py) 中实现自动化文本扫描，同时 Agent 在撰写脚本时必须主动规避：

### A. 严禁出现的绝对化与医疗功效宣称（TikTok / Meta 高危封户项）
- **医疗/治疗宣称**：`cure`、`heal`、`treat disease`、`prevent cancer`、`pain-free guaranteed`、`clinically proven`（除非用户提供完整权威检测报告并要求保留）、`FDA approved`（极易触发资质审核拦截，严禁私自编造）。
- **绝对化保证**：`100% effective`、`100% guaranteed`、`works for everyone`、`instant results`、`permanent fix`、`miracle`、`#1 best in the world`。
- **身体/减重敏感词**：`lose 10 lbs in a week`、`burn belly fat overnight`、`fix acne in 24 hours`、`anti-aging miracle`。

### B. 严禁虚构促销与紧迫感陷阱
- 严禁未经用户授权编造 `90% OFF`、`Only 2 left in stock`、`Ending in 5 minutes`、`Free forever` 等虚假稀缺或虚假折扣；所有价格、折扣、包邮/质保政策必须与 `sku-brief.json` 完全一致。
- 严禁未经核实编造销量与好评数据（如 `Over 1,000,000 sold`、`50,000 5-star reviews`）。

### C. 品牌知识产权与平台引流规范
- 严禁出现未经授权的第三方大牌名称或竞品商标（如 `Better than Dyson`、`Apple dupe`、`Nike killer`），对比时应使用中性泛指（如 `bulky traditional vacuums`、`ordinary cables`）。
- **TikTok Shop 站内视频**严禁引导去站外（如 `Link in bio to Amazon`、`Buy on Shopify`），必须使用站内合规引导（`Tap the orange cart below` / `Check the product link below`）。
- **Meta Ads 独立站视频**严禁在口播/画面中说 TikTok 专属词（如 `orange cart`、`TikTok made me buy it`），应使用 `Tap Shop Now below`。

### D. 站点本地化红线
- **US（美区）**：英文（美式拼写 `color / organize`）、美元 `$`、优先英制单位（`in / oz / lbs / °F`）、110V 美标插头场景。
- **UK（英区）**：英文（英式拼写 `colour / organise`）、英镑 `£`、英标三脚插头场景。
- **EU（德/法/西等）**：对应本地语言、欧元 `€`、公制单位（`cm / ml / g / °C`）、欧标插头。
- **SEA（东南亚：MY/TH/VN/PH/ID/SG）**：严格按目标站点语言与当地货币符号，人物与居家环境贴合东南亚风格。
