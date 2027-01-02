<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark-zh.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/banner-light-zh.svg" />
  <img src="docs/assets/banner-light-zh.svg" alt="林中玥 Leo Lin：上游优先的 AI 与数据构建者" width="100%" />
</picture>

<br/>

**简体中文** · [**English**](README.md) &nbsp;|&nbsp;
[**作品集**](https://leolin990405.github.io/blog/portfolio) ·
[**博客**](https://leolin990405.github.io/blog/) ·
[**LinkedIn**](https://www.linkedin.com/in/zhongyue-leo-lin) ·
[**邮箱**](mailto:zhongyuelin990405@gmail.com) ·
[**上游贡献详情**](docs/upstream-contributions.md)

<!-- AUTO:BADGES:START -->
<a href="docs/upstream-contributions.md"><img src="https://img.shields.io/badge/Upstream_PRs-364_merged-C83E2B?style=flat-square&logo=github" alt="在 17 个外部开源仓库已合并 364 个上游 PR"></a>
<a href="https://github.com/lancedb/lancedb/pulls?q=is%3Apr+author%3ALeoLin990405+is%3Amerged"><img src="https://img.shields.io/badge/LanceDB-199_merged-111317?style=flat-square" alt="在 LanceDB 已合并 199 个 PR"></a>
<a href="https://github.com/steipete/CodexBar/pulls?q=is%3Apr+author%3ALeoLin990405+is%3Amerged"><img src="https://img.shields.io/badge/CodexBar-83_merged-1D4ED8?style=flat-square" alt="在 CodexBar 已合并 83 个 PR"></a>
<a href="https://github.com/LeoLin990405/memfw/releases/latest"><img src="https://img.shields.io/badge/memfw-v0.8.7-4B5563?style=flat-square" alt="memfw 最新发布 v0.8.7"></a>
<!-- AUTO:BADGES:END -->

</div>

> **「我认为开源项目是最接近共产主义的东西。」**
> *"Open source is the closest thing we have to communism."*
>
> 与其重复造轮子或自己背维护债，我更愿意在使用中发现真实痛点后，直接把修复送进优秀开源项目的上游，让所有人一起受益。

## 外部开源贡献记录

<!-- AUTO:UPSTREAM:START -->
合进**外部开源仓库**的 pull request（排除个人、雇主与课程仓库）。聚焦 **SDK 开发者体验（DX）、跨语言接口一致性与数据正确性边界**（`limit(0)`、schema 契约、静默丢列等），用 DA 的口径严谨度与 PM 的用户视角直接进上游源码闭环问题。由 GitHub Actions 每日自动同步：当前 **17 个外部仓库共 364 个已合并 PR**，另有 **34 个开放中 PR**（同步于 `2027-01-02 UTC`）。

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/upstream-prs-dark-zh.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/upstream-prs-light-zh.svg" />
  <img width="840" alt="外部开源贡献实时仪表盘（17 个仓库共 364 个，更新于 2027-01-02：lancedb 199, CodexBar 83, OpenCLI 35, claude_codex_bridge 9, blurt 8 等）" src="./assets/upstream-prs-light-zh.svg" />
</picture>

*图表与下表由 [`.github/workflows/update-profile-stats.yml`](.github/workflows/update-profile-stats.yml) 每日同源生成；原始数据见 [`data/profile-stats.json`](data/profile-stats.json)，逐 PR 高亮见 [`docs/upstream-contributions.md`](docs/upstream-contributions.md)。*

</div>

### 核心贡献仓库（Top 6）

| 仓库 | 已合并贡献重点 | Stars | 已合并 PR |
|---|---|---:|---:|
| [lancedb/lancedb](https://github.com/lancedb/lancedb) | Rust/Python/Node.js SDK 契约、Arrow Schema 与时间类型、混合检索、Embeddings 与 CLI SQL 分类 | 12,181 | **199** |
| [steipete/CodexBar](https://github.com/steipete/CodexBar) | 多模型用量与套餐解析（Doubao、MiniMax、DeepSeek、WorkBuddy、LongCat）、配额状态分类与凭据作用域隔离 | 24,016 | **83** |
| [jackwener/OpenCLI](https://github.com/jackwener/OpenCLI) | 平台适配器、OOPIF 浏览器自动化、解析器修复与适配器配置控制 | 34,026 | **35** |
| [SeemSeam/claude_codex_bridge](https://github.com/SeemSeam/claude_codex_bridge) | 多后端桥接与编码修复 | 3,670 | **9** |
| [AGIHunt/blurt](https://github.com/AGIHunt/blurt) | FunAsrOnnx 识别器复用、中英混排悬浮层换行与 ModelScope HTTP Range 断点续传 | 579 | **8** |
| [codewhale-hq/Codewhale](https://github.com/codewhale-hq/Codewhale) | 工具链与 CLI 集成修复 | 41,319 | **5** |

<details>
<summary>展开查看全部 17 个外部仓库明细（共 364 个已合并 PR）</summary>

| 仓库 | 已合并贡献重点 | Stars | 已合并 PR |
|---|---|---:|---:|
| [lancedb/lancedb](https://github.com/lancedb/lancedb) | Rust/Python/Node.js SDK 契约、Arrow Schema 与时间类型、混合检索、Embeddings 与 CLI SQL 分类 | 12,181 | **199** |
| [steipete/CodexBar](https://github.com/steipete/CodexBar) | 多模型用量与套餐解析（Doubao、MiniMax、DeepSeek、WorkBuddy、LongCat）、配额状态分类与凭据作用域隔离 | 24,016 | **83** |
| [jackwener/OpenCLI](https://github.com/jackwener/OpenCLI) | 平台适配器、OOPIF 浏览器自动化、解析器修复与适配器配置控制 | 34,026 | **35** |
| [SeemSeam/claude_codex_bridge](https://github.com/SeemSeam/claude_codex_bridge) | 多后端桥接与编码修复 | 3,670 | **9** |
| [AGIHunt/blurt](https://github.com/AGIHunt/blurt) | FunAsrOnnx 识别器复用、中英混排悬浮层换行与 ModelScope HTTP Range 断点续传 | 579 | **8** |
| [codewhale-hq/Codewhale](https://github.com/codewhale-hq/Codewhale) | 工具链与 CLI 集成修复 | 41,319 | **5** |
| [stablyai/orca](https://github.com/stablyai/orca) | 标签栏状态图标清理、状态栏弹窗边界、插件 API 文档与 Homebrew CLI 更新 | 230,439 | **4** |
| [steipete/oracle](https://github.com/steipete/oracle) | Agent CLI 稳定性与集成修复 | 4,094 | **4** |
| [blueberrycongee/wuu](https://github.com/blueberrycongee/wuu) | 工作流修复与适配器 | 64 | **4** |
| [lance-format/lance](https://github.com/lance-format/lance) | 索引新鲜度快照驱逐性能、有界内存留存与 row-id 分片迁移追踪 | 7,506 | **3** |
| [BigPizzaV3/CodexPlusPlus](https://github.com/BigPizzaV3/CodexPlusPlus) | Provider 与 CLI 修复 | 34,048 | **2** |
| [steipete/RepoBar](https://github.com/steipete/RepoBar) | 仓库菜单栏工具修复 | 2,242 | **2** |
| [zilliztech/milvus-backup](https://github.com/zilliztech/milvus-backup) | 备份 CLI 修复 | 249 | **2** |
| [omacom/omarchy](https://github.com/omacom/omarchy) | Beautiful, Modern & Opinionated Linux | 49,328 | **1** |
| [hoangsonww/Claude-Code-Agent-Monitor](https://github.com/hoangsonww/Claude-Code-Agent-Monitor) | Agent 监控修复 | 1,301 | **1** |
| [oceanbase/seekdb-bindings](https://github.com/oceanbase/seekdb-bindings) | Multi-language client bindings for seekdb (Python, Node.js), powered by libseekdb | 7 | **1** |
| [dingyaxuan118/recon-agent](https://github.com/dingyaxuan118/recon-agent) | Recon Agent 修复 | 0 | **1** |
| **合计（17 个外部仓库）** | **自动同步于 `2027-01-02`** | - | **364** |

</details>
<!-- AUTO:UPSTREAM:END -->

## 工程准则

AI 与数据产品构建者（PM + DA 背景），直达生产源码，专注**本地优先个人记忆**、**验证器控制平面**与**数据/DX 契约边界**。所有系统遵循同一个控制顺序：**人 > 机制 > 模型**。

<table width="100%">
<tr>
<td width="50%" valign="top">

**写入由人落地**
模型可以提出修改建议、摘要或抽取候选事实，但真正写入持久层始终是经过人工确认的一步，置于带撤销的门控之后。

</td>
<td width="50%" valign="top">

**遗忘是确定性机制**
留存与淘汰由可审计的纯规则驱动（`fifo`、`lru`、`decay`、`salience`、`consolidate_then_forget`），不靠黑盒模型判断；每条淘汰都有理由码。

</td>
</tr>
<tr>
<td width="50%" valign="top">

**推断不冒充本人原话**
模型猜出来的结论设有置信上限（`0.65`），严格低于显式记忆常驻门槛（`0.70` / `0.95`），避免把猜测伪装成用户的亲口陈述。

</td>
<td width="50%" valign="top">

**负结果照实入账**
评测带日期且可复跑。LoCoMo 零显著差异、本地导入耗时瓶颈、简单任务无增益等负结果与亮点结果一同公开保留。

</td>
</tr>
</table>

## 自研系统与基准评测

<table width="100%">
<tr>
<td width="50%" valign="top">

### [memfw](https://github.com/LeoLin990405/memfw) · 可追溯记忆与 MCP
`Apache-2.0` · 面向 AI Agent 的本地优先长期记忆框架与 **MCP server**。

- 逐字 Markdown + 哈希链 JSONL 日志，统一置于带撤销的 **6 路径人工审批写入门控**之后。
- 聚合来自 **14 个 Agent/CLI** 的脱敏会话交接包，支持 FTS5 / BM25 / Qdrant / QMD 混合召回。
- **评测透明度：** LoCoMo 全量运行（`2026-10-19`：10 段对话、5,882 轮、1,986 题、1,000 次配对 bootstrap）与 656 条记忆本地 MLX 导入瓶颈均照实保留原始负结果。

</td>
<td width="50%" valign="top">

### ticket-conductor-safety · [获奖证书](https://lnkd.in/gQfBFdxE)
在 Drawerrr *“Prevent irreversible autonomous actions”* AI Safety Challenge 获提名 **#1（“Best in safeguarding delegated actions”）**。

- 被委托的编程/运维 Agent 可自主拉取上下文、检查状态并准备变更方案。
- 凡涉及不可逆副作用（外部写入、破坏性变更、线上执行）均触发**程序级硬拦截**，必须人工签字后才放行。

</td>
</tr>
<tr>
<td width="50%" valign="top">

### [FuguNano](https://github.com/BicaMindLabs/FuguNano) · 验证器控制平面
`Apache-2.0` · 免训练、验证器感知的多模型编码控制平面。

- 基于校验器信号显式路由规划、分派、审查与有界修复循环。
- **受控实验（4 个真实任务 / 11 个对照臂）：** 在复杂多文件任务上以 **`911s` 首次尝试通过**（对比单模型修复基线 `1,924s`），同时照实报告简单任务上的零收益或负差异。

</td>
<td width="50%" valign="top">

### [agos](https://github.com/LeoLin990405/agos) · [civagent](https://github.com/LeoLin990405/civagent) · [sayless](https://github.com/LeoLin990405/sayless)
诚实优先控制台、宪政多智能体实验与本机语音工具。

- **`agos`**：界面上的每个数字都必须可追溯到磁盘账本（无探针即显示「未采集」）。
- **`civagent`**：将 57 套历史治理制度编译为 Agent 制衡原语（`VETO` / `IMPEACH` / `EDICT`）。
- **`sayless`**：本地听写流水线（本机 `whisper.cpp` -> 确定性词典替换 -> LLM 润色 -> 粘贴）。

</td>
</tr>
</table>

### 配套自研仓库（实时 Stars）

<!-- AUTO:PROJECTS:START -->
| 仓库 | Stars | 说明 |
|---|---:|---|
| **[memfw](https://github.com/LeoLin990405/memfw)** (`v0.8.7`) | 3 | 本地优先 AI Agent 长期记忆框架与 MCP server：逐字 Markdown、哈希链 JSONL 日志、带撤销的 6 路径人工写入门控、跨 14 个 Agent CLI 的混合召回。 |
| **[FuguNano](https://github.com/BicaMindLabs/FuguNano)** | 28 | 免训练、验证器感知的多模型控制平面：规划、分派、审查、有界修复，并照实报告零结果。 |
| **[agos](https://github.com/LeoLin990405/agos)** | 0 | 诚实优先的控制台与记忆工作台。屏幕上的每个数字都来自磁盘账本；人保留决定权，模型只提议。 |
| **[civagent](https://github.com/LeoLin990405/civagent)** | 41 | 多智能体编排与治理实验：把 57 套历史治理制度编译成宪政引擎模式（`VETO` / `IMPEACH` / `EDICT`）。 |
<!-- AUTO:PROJECTS:END -->

## 系统栈与履历主线

从原始财务对账、门店结构化数仓与 Text-to-SQL，到语音 Agent 记忆与端侧硬件，再到上游开源数据与 Agent 基础设施：

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/thesis-stack-dark-zh.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/thesis-stack-light-zh.svg" />
  <img width="840" alt="四层系统栈：L1 外部开源基础设施、L2 验证与多 Agent 控制平面、L3 本地优先个人记忆、L4 端侧推理与硬件机群" src="./assets/thesis-stack-light-zh.svg" />
</picture>

</div>

| 时间 | 阶段 | 机构 | 核心交付与可量化产出 |
|---|---|---|---|
| `2026.10-至今` | 记忆、MCP 与开源 | **外部开源生态与 memfw** | 深入 Rust/Python/Node.js/Swift 上游主干修复（`lancedb`、`CodexBar`、`OpenCLI`、`orca`、`lance`、`blurt`）+ `memfw` 本地优先 MCP 记忆框架 |
| `2026.05-2026.11` | 记忆层与硬件 | **BicaMind**（深圳） | 端云协同 OpenTars 语音 Agent 长期记忆（显式召回 `0.95` vs 推断上限 `0.65`，冷启动 `10 -> 5` 问）+ 杰理芯片 AI 语音耳夹联合交付（`5` 轮打样、`9` 家供应商） |
| `2025.03-2026.03` | 结构化与判断 | **小铁科技**（深圳） | 分散门店数据接入 Apache Doris；Python 采集每周 `300k` 条记录；双层 Text-to-SQL 试点 |
| `2024.01-2025.02` | 采集与对账 | **华润万象生活**（上海） | 将每日对账与纸质小票改造成可重跑流水线（`45 min -> 2-3 min`，经异常告警追回约 RMB `700k-800k`） |

## 硬件实验室与技术栈

<table>
<tr>
<td width="50%" valign="top">

### 家庭实验室与端侧硬件
- **端侧模型推理：** Apple MLX、GGUF、`whisper.cpp`
- **Tailscale 机群：** 多 GPU Linux 工作站、Mac MLX 推理节点、3 台联想 Tiny 上的 **k3s**、NAS
- **嵌入式开发板：** RK3566、RK3399、RK3568、Raspberry Pi Pico 2 W（ARM & RISC-V）、ESP32

</td>
<td width="50%" valign="top">

### 技术栈
- **系统与基建：** Python、Rust（上游开源修复）、Go、TypeScript、Shell、SQL / Doris / LanceDB
- **客户端与分析：** Swift / SwiftUI、JavaScript、R
- **Agent 生态：** MCP、Claude Code、Codex、OpenAI API、Qdrant、SQLite FTS5、Obsidian

</td>
</tr>
</table>

<details>
<summary>开源技能包与个人工具（7 个仓库）</summary>

- **[grimoire-skill](https://github.com/LeoLin990405/grimoire-skill)：** 一次解析 PDF，生成落进 Obsidian 的类型化阅读笔记与可复用技能包。
- **[oral-interview-transcription-skill](https://github.com/LeoLin990405/oral-interview-transcription-skill)：** 口述史录音 -> 忠实整理稿，带对抗式忠实度质量门。
- **[r-analytics-skill](https://github.com/LeoLin990405/r-analytics-skill)：** 面向 Claude Code 的 93 个 R 包级技能。
- **[skill-librarian](https://github.com/LeoLin990405/skill-librarian)：** 给大型本地 `SKILL.md` 技能库做体检与索引。
- **[paper-reading-workflow-zh](https://github.com/LeoLin990405/paper-reading-workflow-zh)：** 证据落地的中文论文精读流程（PDF -> MinerU -> Obsidian）。
- **[cn-cc](https://github.com/LeoLin990405/cn-cc)** · **[mmteam-cc](https://github.com/LeoLin990405/mmteam-cc)：** 把 Claude Code 任务路由到国产模型后端；多模型 Agent 团队与扇出共识。
- **[ScreenBar](https://github.com/LeoLin990405/ScreenBar)：** SwiftUI 菜单栏应用，把 tailnet 里的 Mac 变成第二块屏幕。

</details>

<details>
<summary>获奖记录、文章与课程项目</summary>

- **荣誉奖项：** Drawerrr AI Safety Challenge **#1** 提名（`ticket-conductor-safety`，[获奖证书](https://lnkd.in/gQfBFdxE)） · Lancaster Univ. **HackaCon 2026** FACTOR 对话合成黑客松**全球第 3 名**（`2026-09`）
- **作品集与博客：** [leolin990405.github.io/blog/portfolio](https://leolin990405.github.io/blog/portfolio) · [关于 Agent 记忆、验证与基础设施的随笔](https://leolin990405.github.io/blog/)
- **课程作业：** [udacity-masters-ai-projects](https://github.com/LeoLin990405/udacity-masters-ai-projects)

</details>

## GitHub 活跃度

贡献贪吃蛇每日自动更新至 `output` 分支；下方 `ghfind` 卡片根据公开的 `LeoLin990405` 账号实时渲染。

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/LeoLin990405/LeoLin990405/output/github-snake-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/LeoLin990405/LeoLin990405/output/github-snake.svg" />
  <img width="100%" alt="GitHub 贡献图贪吃蛇动画" src="https://raw.githubusercontent.com/LeoLin990405/LeoLin990405/output/github-snake.svg" />
</picture>

<br/>

<a href="https://ghfind.com/u/leolin990405?ref=badge">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://ghfind.com/api/card/mini/leolin990405?lang=en&theme=dark" />
    <source media="(prefers-color-scheme: light)" srcset="https://ghfind.com/api/card/mini/leolin990405?lang=en&theme=light" />
    <img width="420" alt="GitHub Roast score card (ghfind)" src="https://ghfind.com/api/card/mini/leolin990405?lang=en&theme=light" />
  </picture>
</a>

</div>

## 联系

欢迎就上游开源协作、Agent 记忆、验证机制、开发者体验或有趣的项目交流合作。

- **作品集与博客：** [leolin990405.github.io/blog/portfolio](https://leolin990405.github.io/blog/portfolio) · [博客](https://leolin990405.github.io/blog/)
- **直接联系：** [邮箱（`zhongyuelin990405@gmail.com`）](mailto:zhongyuelin990405@gmail.com) · [LinkedIn（`zhongyue-leo-lin`）](https://www.linkedin.com/in/zhongyue-leo-lin) · [GitHub（`@LeoLin990405`）](https://github.com/LeoLin990405)

<details>
<summary>仓库结构与复用说明</summary>

| 路径 | 内容 |
|---|---|
| `README.md`、`README.zh-CN.md` | 英文与中文主页（`AUTO:*` 标记区由脚本自动同步） |
| `data/` | 仓库摘要配置（`repo-focus.json`）与实时数据快照（`profile-stats.json`） |
| `scripts/update_profile_stats.py` | 零依赖 Python 脚本：拉取 GitHub API 数据并渲染 14 张动态 SVG 与 Markdown |
| `docs/` | 明暗自适应主横幅（`docs/assets/banner*.svg`）与上游贡献详解 |
| `assets/` | 自动生成的四层架构图与上游 PR 账本（明暗 x 中英） |
| `.github/workflows/update-profile-stats.yml` | 每日自动同步实时 PR、Star、14 张动态 SVG 与 README 的 workflow |
| `.github/workflows/snake.yml` | 每日贡献蛇，产物推到 `output` 分支 |
| `.github/workflows/claude-review.yml` | 在 PR 与 `@claude` 评论上跑 Claude Code Review |

> [!WARNING]
> 本仓库不包含许可证文件。此处内容未授予任何复用许可：文字与图形按「保留所有权利」对待，转载或复用前请先询问。

workflow 文件引用的第三方 action 与凭据归属各自项目：`grll/claude-code-action`，以及 `Platane/snk` 与 `crazy-max/ghaction-github-pages`。它们的行为受各自许可证约束。

</details>

如果哪个项目或 PR 帮到了你，欢迎点个 star。
