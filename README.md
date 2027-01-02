<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/banner-light.svg" />
  <img src="docs/assets/banner-light.svg" alt="Zhongyue Lin (Leo Lin): Upstream-first AI and data builder" width="100%" />
</picture>

<br/>

[**简体中文**](README.zh-CN.md) · **English** &nbsp;|&nbsp;
[**Portfolio**](https://leolin990405.github.io/blog/portfolio) ·
[**Blog**](https://leolin990405.github.io/blog/) ·
[**LinkedIn**](https://www.linkedin.com/in/zhongyue-leo-lin) ·
[**Email**](mailto:zhongyuelin990405@gmail.com) ·
[**Upstream PRs**](docs/upstream-contributions.md)

<!-- AUTO:BADGES:START -->
<a href="docs/upstream-contributions.md"><img src="https://img.shields.io/badge/Upstream_PRs-364_merged-C83E2B?style=flat-square&logo=github" alt="364 merged upstream pull requests across 17 external repos"></a>
<a href="https://github.com/lancedb/lancedb/pulls?q=is%3Apr+author%3ALeoLin990405+is%3Amerged"><img src="https://img.shields.io/badge/LanceDB-199_merged-111317?style=flat-square" alt="199 merged PRs in LanceDB"></a>
<a href="https://github.com/steipete/CodexBar/pulls?q=is%3Apr+author%3ALeoLin990405+is%3Amerged"><img src="https://img.shields.io/badge/CodexBar-83_merged-1D4ED8?style=flat-square" alt="83 merged PRs in CodexBar"></a>
<a href="https://github.com/LeoLin990405/memfw/releases/latest"><img src="https://img.shields.io/badge/memfw-v0.8.7-4B5563?style=flat-square" alt="memfw latest release v0.8.7"></a>
<!-- AUTO:BADGES:END -->

</div>

> **"Open source is the closest thing we have to communism."**
> 我认为开源项目是最接近共产主义的东西。
>
> I would rather improve strong open-source infrastructure upstream than reinvent wheels or chase maintainer vanity. When real usage exposes a gap, I ship the fix straight to upstream so everyone gets the upgrade.

## Upstream Open-Source Track Record

<!-- AUTO:UPSTREAM:START -->
Merged pull requests in **external open-source repositories** (excluding personal, employer, and coursework repos): focused on **SDK developer experience (DX), cross-language API consistency, and data-correctness boundaries** (`limit(0)`, schema contracts, silent column drops), closing product & data gaps straight inside upstream source. Auto-synced daily via GitHub Actions: **364 merged PRs** across **17 external repositories**, plus **34 open** (`2027-01-02 UTC`).

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/upstream-prs-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/upstream-prs-light.svg" />
  <img width="840" alt="Live upstream OSS contribution ledger (364 merged across 17 repos as of 2027-01-02: lancedb 199, CodexBar 83, OpenCLI 35, claude_codex_bridge 9, blurt 8, ...)" src="./assets/upstream-prs-light.svg" />
</picture>

*Dashboard and tables below are auto-synced daily by [`.github/workflows/update-profile-stats.yml`](.github/workflows/update-profile-stats.yml); raw snapshot in [`data/profile-stats.json`](data/profile-stats.json), per-PR highlights in [`docs/upstream-contributions.md`](docs/upstream-contributions.md).*

</div>

### Core Repositories (Top 6)

| Repository | Focus of merged contributions | Stars | Merged PRs |
|---|---|---:|---:|
| [lancedb/lancedb](https://github.com/lancedb/lancedb) | Rust/Python/Node.js SDK contracts, Arrow schema & temporal types, hybrid search, embeddings & CLI SQL classification | 12,181 | **199** |
| [steipete/CodexBar](https://github.com/steipete/CodexBar) | Multi-provider usage/plan parsing (Doubao, MiniMax, DeepSeek, WorkBuddy, LongCat), quota classification & credential isolation | 24,016 | **83** |
| [jackwener/OpenCLI](https://github.com/jackwener/OpenCLI) | Platform adapters, OOPIF browser automation, parser recovery & adapter configuration controls | 34,026 | **35** |
| [SeemSeam/claude_codex_bridge](https://github.com/SeemSeam/claude_codex_bridge) | Multi-backend bridging & encoding fixes | 3,670 | **9** |
| [AGIHunt/blurt](https://github.com/AGIHunt/blurt) | FunAsrOnnx recognizer reuse, mixed CJK/ASCII overlay wrapping & ModelScope HTTP Range resume | 579 | **8** |
| [codewhale-hq/Codewhale](https://github.com/codewhale-hq/Codewhale) | Tooling & CLI integration fixes | 41,319 | **5** |

<details>
<summary>View all 17 external repositories (364 merged PRs)</summary>

| Repository | Focus of merged contributions | Stars | Merged PRs |
|---|---|---:|---:|
| [lancedb/lancedb](https://github.com/lancedb/lancedb) | Rust/Python/Node.js SDK contracts, Arrow schema & temporal types, hybrid search, embeddings & CLI SQL classification | 12,181 | **199** |
| [steipete/CodexBar](https://github.com/steipete/CodexBar) | Multi-provider usage/plan parsing (Doubao, MiniMax, DeepSeek, WorkBuddy, LongCat), quota classification & credential isolation | 24,016 | **83** |
| [jackwener/OpenCLI](https://github.com/jackwener/OpenCLI) | Platform adapters, OOPIF browser automation, parser recovery & adapter configuration controls | 34,026 | **35** |
| [SeemSeam/claude_codex_bridge](https://github.com/SeemSeam/claude_codex_bridge) | Multi-backend bridging & encoding fixes | 3,670 | **9** |
| [AGIHunt/blurt](https://github.com/AGIHunt/blurt) | FunAsrOnnx recognizer reuse, mixed CJK/ASCII overlay wrapping & ModelScope HTTP Range resume | 579 | **8** |
| [codewhale-hq/Codewhale](https://github.com/codewhale-hq/Codewhale) | Tooling & CLI integration fixes | 41,319 | **5** |
| [stablyai/orca](https://github.com/stablyai/orca) | Tab-bar spinner stripping, status-bar popover bounds, plugin API docs & Homebrew CLI updates | 230,439 | **4** |
| [steipete/oracle](https://github.com/steipete/oracle) | Agent CLI stability & integration fixes | 4,094 | **4** |
| [blueberrycongee/wuu](https://github.com/blueberrycongee/wuu) | Workflow fixes & adapters | 64 | **4** |
| [lance-format/lance](https://github.com/lance-format/lance) | Index freshness snapshot eviction, bounded retention & row-id fragment move tracing | 7,506 | **3** |
| [BigPizzaV3/CodexPlusPlus](https://github.com/BigPizzaV3/CodexPlusPlus) | Provider & CLI fixes | 34,048 | **2** |
| [steipete/RepoBar](https://github.com/steipete/RepoBar) | Repo menu-bar utility fixes | 2,242 | **2** |
| [zilliztech/milvus-backup](https://github.com/zilliztech/milvus-backup) | Backup CLI fix | 249 | **2** |
| [omacom/omarchy](https://github.com/omacom/omarchy) | Beautiful, Modern & Opinionated Linux | 49,328 | **1** |
| [hoangsonww/Claude-Code-Agent-Monitor](https://github.com/hoangsonww/Claude-Code-Agent-Monitor) | Agent monitoring fix | 1,301 | **1** |
| [oceanbase/seekdb-bindings](https://github.com/oceanbase/seekdb-bindings) | Multi-language client bindings for seekdb (Python, Node.js), powered by libseekdb | 7 | **1** |
| [dingyaxuan118/recon-agent](https://github.com/dingyaxuan118/recon-agent) | Recon agent fix | 0 | **1** |
| **Total (17 external repos)** | **Auto-synced `2027-01-02`** | - | **364** |

</details>
<!-- AUTO:UPSTREAM:END -->

## Operating Principles

I build **local-first personal memory**, **verification control planes**, and **data/DX contracts** directly in production code (PM + DA background). Every system follows the same control order: **Human > Mechanism > Model**.

<table width="100%">
<tr>
<td width="50%" valign="top">

**Human-Approved Writes**
Models may propose changes, summarize, or extract candidates; committing durable state stays a deliberate human step behind an explicit approval gate with undo.

</td>
<td width="50%" valign="top">

**Deterministic Forgetting**
Retention and eviction are governed by inspectable rules (`fifo`, `lru`, `decay`, `salience`, `consolidate_then_forget`), not black-box model calls. Every evicted row records why.

</td>
</tr>
<tr>
<td width="50%" valign="top">

**Capped Model Inference**
What a model guesses never enters a live turn disguised as the user's own voice; inferred beliefs stay hard-capped (`0.65`) below verified memory thresholds (`0.70` / `0.95`).

</td>
<td width="50%" valign="top">

**Negative Results Stay in the Ledger**
Benchmarks are dated and rerunnable. Null LoCoMo deltas, latency bottlenecks, and non-wins on simple tasks stay published verbatim alongside breakthroughs.

</td>
</tr>
</table>

## Selected Systems & Benchmarks

<table width="100%">
<tr>
<td width="50%" valign="top">

### [memfw](https://github.com/LeoLin990405/memfw) · Traceable Memory & MCP
`Apache-2.0` · Local-first long-term memory & **MCP server** for AI agents.

- Verbatim Markdown + hash-linked JSONL logs behind a unified **6-path human-approval write gate** with undo.
- Aggregates redacted transcripts from **14 agent CLIs** into handoff packs with FTS5 / BM25 / Qdrant / QMD hybrid recall.
- **Eval transparency:** LoCoMo (`2026-10-19`: 10 convs, 5,882 turns, 1,986 Qs, 1,000 paired bootstrap) & 656-memory MLX import latency bottlenecks reported verbatim with null findings intact.

</td>
<td width="50%" valign="top">

### ticket-conductor-safety · [Certificate](https://lnkd.in/gQfBFdxE)
Nominated **#1 ("Best in safeguarding delegated actions")** in Drawerrr's *"Prevent irreversible autonomous actions"* AI Safety Challenge.

- Delegated coding/ops agents prepare multi-step actions, inspect state, and stage diffs autonomously.
- Any irreversible side effect (external writes, destructive mutations, live dispatches) hits a **hard programmatic block** awaiting signed human release.

</td>
</tr>
<tr>
<td width="50%" valign="top">

### [FuguNano](https://github.com/BicaMindLabs/FuguNano) · Verifier Control Plane
`Apache-2.0` · Training-free, verifier-aware multi-model coding orchestrator.

- Routes planning, dispatch, review, and bounded repair loops explicitly by verifier feedback.
- **Controlled eval (4 real tasks / 11 arms):** passed a complex multi-file task on **first attempt in `911s`** vs `1,924s` repaired single-model baseline, while transparently reporting null/negative deltas on simple tasks.

</td>
<td width="50%" valign="top">

### [agos](https://github.com/LeoLin990405/agos) · [civagent](https://github.com/LeoLin990405/civagent) · [sayless](https://github.com/LeoLin990405/sayless)
Honesty-first workbench, constitutional governance & private voice tools.

- **`agos`**: Every dashboard figure traces directly to an on-disk ledger (`uncollected` when probes are absent).
- **`civagent`**: Compiles 57 historical governance systems into agent checks (`VETO` / `IMPEACH` / `EDICT`).
- **`sayless`**: Local dictation pipeline (`whisper.cpp` -> deterministic dictionary -> LLM polish -> paste).

</td>
</tr>
</table>

### Supporting Repositories (Live Stars)

<!-- AUTO:PROJECTS:START -->
| Repository | Stars | What it is |
|---|---:|---|
| **[memfw](https://github.com/LeoLin990405/memfw)** (`v0.8.7`) | 3 | Local-first AI agent long-term memory & MCP server: verbatim Markdown, hash-linked JSONL log, 6-path human write gate with undo, hybrid recall across 14 agent CLIs. |
| **[FuguNano](https://github.com/BicaMindLabs/FuguNano)** | 28 | Training-free verifier-aware multi-model control plane: plan, dispatch, review, bounded repair, and explicit null-result reporting. |
| **[agos](https://github.com/LeoLin990405/agos)** | 0 | Honesty-first console and memory workbench. Every figure comes from a ledger on disk; humans keep decisions, models propose. |
| **[civagent](https://github.com/LeoLin990405/civagent)** | 41 | Multi-agent orchestration & governance experiment: 57 historical governance systems compiled into constitutional patterns (`VETO` / `IMPEACH` / `EDICT`). |
<!-- AUTO:PROJECTS:END -->

## Architecture & Career Arc

From raw receipt reconciliation, to structured analytics & Text-to-SQL, to voice memory & hardware, to upstream open-source data and agent infrastructure:

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/thesis-stack-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/thesis-stack-light.svg" />
  <img width="840" alt="4-Layer Operating Stack: L1 Upstream OSS Commons, L2 Verification and Multi-Agent Control, L3 Local-First Memory, L4 On-Device Inference and Edge Fleet" src="./assets/thesis-stack-light.svg" />
</picture>

</div>

| Period | Stage | Organization | Impact & Artifacts |
|---|---|---|---|
| `2026.10-Present` | Memory, MCP & OSS | **Upstream OSS & memfw** | Upstream Rust/Python/Node.js/Swift fixes (`lancedb`, `CodexBar`, `OpenCLI`, `orca`, `lance`, `blurt`) + `memfw` local-first MCP memory |
| `2026.05-2026.11` | Memory & Device | **BicaMind** (Shenzhen) | End-to-cloud OpenTars voice agent memory (`0.95` explicit vs `0.65` inferred cap; onboarding `10 -> 5` Qs) + JL-chip AI voice ear-clip hardware (`5` prototype rounds, `9` suppliers) |
| `2025.03-2026.03` | Structure & Judgment | **Xiaotie Tech** (Shenzhen) | Unified fragmented store telemetry into Apache Doris; `300k records/week` Python pipelines; dual-layer Text-to-SQL pilot |
| `2024.01-2025.02` | Collection | **China Resources Land** (Shanghai) | Turned daily reconciliation & paper receipts into a rerunnable pipeline (`45 min -> 2-3 min`; recovered ~RMB `700k-800k` via anomaly alerts) |

## Edge Lab, Stack & Tooling

<table>
<tr>
<td width="50%" valign="top">

### Home Lab & Edge Hardware
- **On-Device Inference:** Apple MLX, GGUF, `whisper.cpp`
- **Tailscale Fleet:** Multi-GPU Linux workstations, Mac MLX nodes, **k3s** across 3 Lenovo Tiny hosts, NAS
- **Dev Boards:** RK3566, RK3399, RK3568, Raspberry Pi Pico 2 W (ARM & RISC-V), ESP32

</td>
<td width="50%" valign="top">

### Technical Stack
- **Systems & Infra:** Python, Rust (upstream contributions), Go, TypeScript, Shell, SQL / Doris / LanceDB
- **Client & Data:** Swift / SwiftUI, JavaScript, R
- **Agent Ecosystems:** MCP, Claude Code, Codex, OpenAI API, Qdrant, SQLite FTS5, Obsidian

</td>
</tr>
</table>

<details>
<summary>Open-Source Skills & Utilities (7 repositories)</summary>

- **[grimoire-skill](https://github.com/LeoLin990405/grimoire-skill):** parse a PDF once, forge typed Obsidian reading notes and a reusable skill pack.
- **[oral-interview-transcription-skill](https://github.com/LeoLin990405/oral-interview-transcription-skill):** oral-history recordings -> faithful edited transcripts with an adversarial fidelity gate.
- **[r-analytics-skill](https://github.com/LeoLin990405/r-analytics-skill):** 93 package-level R skills for Claude Code.
- **[skill-librarian](https://github.com/LeoLin990405/skill-librarian):** lint and index large local `SKILL.md` libraries.
- **[paper-reading-workflow-zh](https://github.com/LeoLin990405/paper-reading-workflow-zh):** evidence-grounded paper-reading workflow (PDF -> MinerU -> Obsidian).
- **[cn-cc](https://github.com/LeoLin990405/cn-cc)** · **[mmteam-cc](https://github.com/LeoLin990405/mmteam-cc):** route Claude Code work to Chinese model backends; multi-model agent teams with fan-out consensus.
- **[ScreenBar](https://github.com/LeoLin990405/ScreenBar):** SwiftUI menu-bar app turning Macs on your tailnet into second screens.

</details>

<details>
<summary>Writing, Recognition & Coursework</summary>

- **Awards:** **#1** Drawerrr AI Safety Challenge (`ticket-conductor-safety`, [certificate](https://lnkd.in/gQfBFdxE)) · **3rd Place Globally** at Lancaster Univ. **HackaCon 2026** FACTOR dialogue synthesis hackathon (`2026-09`)
- **Portfolio & Blog:** [leolin990405.github.io/blog/portfolio](https://leolin990405.github.io/blog/portfolio) · [Essays on agent memory, verification & infra](https://leolin990405.github.io/blog/)
- **Coursework:** [udacity-masters-ai-projects](https://github.com/LeoLin990405/udacity-masters-ai-projects)

</details>

## GitHub Activity

Contribution snake updates daily onto the `output` branch; the `ghfind` card below renders live from the public `LeoLin990405` account.

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/LeoLin990405/LeoLin990405/output/github-snake-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/LeoLin990405/LeoLin990405/output/github-snake.svg" />
  <img width="100%" alt="GitHub contribution graph snake animation" src="https://raw.githubusercontent.com/LeoLin990405/LeoLin990405/output/github-snake.svg" />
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

## Contact

Always happy to chat about upstream open source, agent memory, verification, developer experience, or interesting collaborations.

- **Portfolio & Writing:** [leolin990405.github.io/blog/portfolio](https://leolin990405.github.io/blog/portfolio) · [Blog](https://leolin990405.github.io/blog/)
- **Direct:** [Email (`zhongyuelin990405@gmail.com`)](mailto:zhongyuelin990405@gmail.com) · [LinkedIn (`zhongyue-leo-lin`)](https://www.linkedin.com/in/zhongyue-leo-lin) · [GitHub (`@LeoLin990405`)](https://github.com/LeoLin990405)

<details>
<summary>Repository layout & Reuse notice</summary>

| Path | Contents |
|---|---|
| `README.md`, `README.zh-CN.md` | English and Chinese profile pages (auto-synced sections inside `AUTO:*` markers) |
| `data/` | Curated repo metadata (`repo-focus.json`) and auto-generated live metrics (`profile-stats.json`) |
| `scripts/update_profile_stats.py` | Stdlib-only Python script syncing GitHub API data, 14 dynamic SVGs, and Markdown |
| `docs/` | Adaptive light/dark hero banners (`docs/assets/banner*.svg`) and upstream-contributions deep dive |
| `assets/` | Auto-generated stack schematics and upstream-PR ledgers (light/dark, EN/ZH) |
| `.github/workflows/update-profile-stats.yml` | Daily live metrics, dynamic SVG, and README sync workflow |
| `.github/workflows/snake.yml` | Daily contribution snake, pushed to the `output` branch |
| `.github/workflows/claude-review.yml` | Claude Code Review on pull requests and on `@claude` comments |

> [!WARNING]
> No license file is included in this repository. Nothing here is licensed for reuse; treat the text
> and the graphics as all rights reserved, and ask before copying them elsewhere.

The workflow files reference third-party actions and credentials that belong to their own
projects: `grll/claude-code-action` and `Platane/snk` with `crazy-max/ghaction-github-pages`. Their
licences govern those actions.

</details>

If one of these projects or PRs helped you, a star is always appreciated.
