# Hypit Shop｜跨境电商短视频矩阵与合规批产 Skill

面向 **TikTok Shop / Meta Ads / Reels / YouTube Shorts** 跨境电商卖家与素材自动化团队的视频转化策划与批量生产 Skill（基于 Hypit SVML / SVS / SVRun 引擎二创）。

将爆款带货结构、真实商品素材与变量化脚本编译为**可过审、高转化、低边际成本、可批量复用**的投流短视频工程。

---

## 核心特性

1. **商品保真第一（Zero Product Hallucination）**：情绪场景与痛点环境可由 AI 生成，真实商品主体、包装文字、Logo、接口细节与使用实拍强制锁定为真实图片/实拍轨道合成，杜绝 AI 畸变重画。
2. **合规与安全区前置门禁（Pre-flight Before Spending）**：内置自动化预检脚本 [scripts/preflight_check.py](scripts/preflight_check.py)，在消耗任何付费生成额度前，先校验 TikTok/Meta/Shorts 广告违禁词、医疗功效红线、站点度量衡/币种本地化、商品资产完整性与批量预算上限（`batch_budget_cap`）。
3. **局部缓存复用与低成本裂变（Reuse Body, Mutate Hook/CTA）**：按 `Hook（0–3s）→ Body（3–18s）→ CTA（结尾 3–5s）` 拆分结构，通过 `.svrun` 的 `<build-record>` + `<satisfy>` 锁定未变动的 Body 媒体与时间对齐，仅重算变更的 Hook / 配音 / 字幕 / 价格贴纸。
4. **测品与放量分级路由**：内置 `draft-cheap`（测品草稿档）与 `prod-hd`（放量精修档）双 Profile 成本路由，并支持接入 n8n / 飞书 / 自研素材中台的 Headless 无头批产契约。
5. **多站点本地化**：严格区分美区（US 英文 / 英制单位 / `$`）、英区（UK / `£`）、欧盟/东南亚/日区等对应币种与度量衡习惯。

---

## 双模式工作流

- **模式 A：单品精修 / 爆款带货复刻（Interactive Mode）**
  适用于新品首个母版打磨、拆解竞品爆款并替换为自有 SKU，支持 PAS、Before/After、开箱测评、达人口播 + 实拍画中画、问题-实验-背书-CTA 等高转化结构。
- **模式 B：SKU 矩阵批产 / 无头流水线（Matrix & Headless Mode）**
  适用于多 Hook / 多人设 / 多 CTA / 多语种赛马测品批量裂变，读取结构化 `sku-brief.json` 与 `variant-matrix.json`，经预检门禁后自动增量生成并输出标准化 `manifest.json` 交付清单。

---

## 安装与使用

### 方式 1：安装到支持标准 `SKILL.md` 的 AI Agent 工具（推荐）

适用于 **Antigravity / Claude Code / Cursor / Trae / OpenClaw** 等工具：

```bash
# 克隆到项目的 .agents/skills/ 目录（或你的全局 skills 目录）
git clone https://github.com/aimanplay/hypit-shop.git .agents/skills/hypit-shop
```

安装完成后，在对话中直接触发，例如：
- “用 `hypit-shop` 帮我为这款美区便携高速风扇策划一条 PAS 结构的 TikTok 带货视频，并生成带安全区的 SVML 工程。”
- “用 `hypit-shop` 基于这个母版裂变 6 条不同 3 秒 Hook 和 CTA 的美区测品变体，预算上限 5 美元。”

### 方式 2：直接运行合规与预算预检脚本

```bash
python3 scripts/preflight_check.py --sku templates/sku-brief.json --matrix templates/variant-matrix.json
```

> **说明**：如果仅需生成转化脚本、变体矩阵规划、SVML 工程代码与合规预检报告，**无需安装 Hypit CLI 或消耗任何模型额度**；如需执行实际视频构建与渲染，需准备 Node.js `22.15+`、安装 `@hypit/hypit` 并配置对应模型服务凭据（`hypit auth` 或自有中转网关）。

---

## 目录结构

```text
hypit-shop/
├── SKILL.md                                          # Skill 核心指令、原则与双模式工作流
├── README.md                                         # 项目简介与使用说明
├── references/
│   ├── ecom-formats.md                               # 跨境高转化脚本结构（PAS / Before-After / 开箱 / 画中画等）与 3 秒 Hook 公式
│   ├── product-fidelity-and-compliance.md            # 商品防畸变合成规范、广告违禁词红线与 UI 安全区坐标
│   ├── batch-matrix-workflow.md                      # SKU 矩阵裂变、<build-record> 局部缓存复用与投放命名规范
│   └── profiles-and-headless.md                      # draft-cheap / prod-hd 分级路由、Product Asset Kit 与无头契约
├── templates/
│   ├── sku-brief.json                                # 结构化商品资料输入模板
│   ├── variant-matrix.json                           # 批量裂变矩阵配置模板
│   └── safe-zone-frames.svml                         # TikTok / Reels / Shorts 9:16 安全区 SVML Frame 模板
└── scripts/
    └── preflight_check.py                            # 付费生成前的自动化合规、本地化与预算门禁脚本
```
