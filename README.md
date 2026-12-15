<div align="center">

<img src="docs/assets/banner.svg" alt="Leo Lin banner: personal memory and personal data for AI agents" width="100%">

# Leo Lin · 林中玥

**Personal memory and personal data for AI agents, plus the verification and infra layers they run on.**

Local-first memory & MCP · human-approved writes before model proposals · verifier-aware orchestration · on-device inference & k3s home lab

[![Remote](https://img.shields.io/badge/Open_to-Global_%2F_APAC_Remote_%C2%B7_UTC%2B8-10B981?style=flat-square)](#)

[**简体中文**](README.zh-CN.md) · **English**

<a href="https://github.com/LeoLin990405"><img src="https://img.shields.io/badge/GitHub-LeoLin990405-181717?style=flat-square&logo=github&logoColor=white" alt="GitHub"></a>
<a href="https://leolin990405.github.io/blog/portfolio"><img src="https://img.shields.io/badge/Portfolio-leolin990405.github.io-0D9488?style=flat-square" alt="Portfolio"></a>
<a href="https://leolin990405.github.io/blog/"><img src="https://img.shields.io/badge/Blog-leolin990405.github.io-6C63FF?style=flat-square" alt="Blog"></a>
<a href="https://www.linkedin.com/in/zhongyue-leo-lin"><img src="https://img.shields.io/badge/LinkedIn-Zhongyue_Leo_Lin-0A66C2?style=flat-square&logo=linkedin&logoColor=white" alt="LinkedIn"></a>
<!-- AUTO:BADGES:START -->
<a href="docs/upstream-contributions.md"><img src="https://img.shields.io/badge/upstream_PRs-189_merged-0EA5E9?style=flat-square&logo=github" alt="189 merged upstream pull requests across 14 external repos"></a>
<a href="https://github.com/lancedb/lancedb/pulls?q=is%3Apr+author%3ALeoLin990405+is%3Amerged"><img src="https://img.shields.io/badge/LanceDB-84_merged_PRs-F97316?style=flat-square" alt="84 merged PRs in LanceDB"></a>
<a href="https://github.com/LeoLin990405/memfw/releases/latest"><img src="https://img.shields.io/badge/memfw-v0.8.2-6C63FF?style=flat-square" alt="memfw latest release v0.8.2"></a>
<!-- AUTO:BADGES:END -->

</div>

> [!NOTE]
> **Current state.** This repository is the profile README: the banner in
> [`docs/assets/`](docs/assets), the stack and auto-generated upstream graphics in [`assets/`](assets),
> live metrics & update scripts under [`data/`](data) and [`scripts/`](scripts), three workflow
> files under [`.github/workflows/`](.github/workflows), and this document. The projects described
> below live in their own repositories; work that is not public is described without a link.

## ✨ About

One line of work: personal memory and personal data for agents, the perception and judgment on top
of it, the agent infrastructure underneath, and the hardware it reaches. The control order is
**human > mechanism > model**.

- **A write is applied by a person.** A model may propose a change; applying it stays a human step.
- **Forgetting is a mechanism, not a model call.** Fixed rules choose what is evicted, and each row
  carries the reason it was chosen.
- **An inference is not the user's voice.** What a model guessed is capped below the bar that would
  let it reach a live turn as the user's own statement.
- **Negative results stay in the record.** Measurements are dated and rerunnable; a result that did
  not clear its bar is reported as such.

## 🧭 The line

Collection, then structuring and judgment, then the memory layer, then the device. The dates are
the periods each stage covered.

```mermaid
flowchart LR
    A["China Resources Land<br/>Collection<br/>2024.01–2025.02"] --> B["Xiaotie Tech<br/>Structure & Judgment<br/>2025.03–2026.03"]
    B --> C["BicaMind<br/>Memory & Device<br/>2026.05–2026.11"]
    C --> D["memfw<br/>Traceable Memory & MCP<br/>2026.10–Present"]
```

| Stage | Where | What |
|---|---|---|
| Collection | China Resources Land (Shanghai) | Daily reconciliation and paper receipts enter a pipeline a person can rerun (`45 min -> 2-3 min`, recovered ~RMB 700k–800k via anomaly alerts) |
| Structure & judgment | Xiaotie Tech (Shenzhen) | Scattered store data into Apache Doris; 300k records/week Python scraping; dual-layer Text-to-SQL pilot |
| Memory & device | BicaMind (Shenzhen) | End-to-cloud OpenTars voice agent & traceable structured memory (onboarding 10 → 5 questions) + JL-chip AI voice hardware |
| Memory & MCP | memfw (`v0.8.2`, Apache-2.0) | Verbatim Markdown + hash-linked logs behind a unified 6-path human-approval gate with undo, hybrid recall, and an MCP server |

Personal memory and data, then perception and judgment, then agent infra, then hardware.

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/thesis-stack-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/thesis-stack-light.svg" />
  <img width="720" alt="Stack, top to bottom: 01 Personal memory and data, local-first, a person approves the write. 02 Perception and judgment, the model proposes, a person releases. 03 Agent infra: console, k3s, model farm. 04 Hardware: on-device models, lab, boards." src="./assets/thesis-stack-light.svg" />
</picture>

</div>

## 🧠 Current work

- **[memfw](https://github.com/LeoLin990405/memfw) (`v0.8.2`, Apache-2.0).** Local-first long-term memory framework & **MCP server** for AI agents. Preserves verbatim records in Markdown + hash-linked JSONL event logs behind a unified 6-path human-approval write gate with undo; aggregates redacted transcripts from 14 agents/CLIs into handoff packs with FTS5 / BM25 / Qdrant / QMD hybrid recall.
- **memfw — retention & eval transparency.** Five deterministic forgetting strategies (`fifo`, `lru`, `decay`, `salience`, `consolidate_then_forget`) with explicit reason codes and protected human anchors. Local LoCoMo run (`2026-10-19`: 10 conversations, 5,882 turns, 1,986 questions, 1,000 paired bootstrap samples) and 656-memory MLX import latency bottlenecks remain reported verbatim with negative/null findings intact.
- **ticket-conductor-safety** ([certificate](https://lnkd.in/gQfBFdxE)). Nominated **#1 ("Best in safeguarding delegated actions")** in Drawerrr's *"Prevent irreversible autonomous actions"* AI Safety Challenge—delegated agents prepare work autonomously while irreversible writes remain hard-blocked pending human sign-off.
- **[FuguNano](https://github.com/BicaMindLabs/FuguNano) (Apache-2.0).** Training-free, verifier-aware multi-model coding control plane. Across 4 real tasks / 11 controlled arms, passed a complex task on first attempt in `911s` vs `1,924s` repaired single-model baseline (while reporting null/negative deltas on simple tasks).
- **BicaMind (`2026.05–2026.11`).** Long-term memory for an on-device/cloud voice agent (`0.95` explicit memory recall vs `0.65` inference cap) and JL-chip AI voice ear-clip hardware co-delivery (`5` prototype rounds, `9` suppliers).
- **[sayless](https://github.com/LeoLin990405/sayless).** Local-first dictation: record → `whisper.cpp` on device → deterministic dictionary → LLM polish → focused app paste.

## 🖥️ Hardware & AI infra

- **On-device models.** MLX, GGUF, and `whisper.cpp`.
- **Home lab, on Tailscale.** Multi-GPU machines, Mac MLX for local inference, k3s on three Lenovo Tiny machines, an Apple Silicon node and a NAS.
- **Dev boards.** RK3566, RK3399, RK3568, Raspberry Pi Pico 2 W (ARM and RISC-V), ESP32.

## 🗂️ Projects

<!-- AUTO:PROJECTS:START -->
| Project | ⭐ | What it is |
|---|---:|---|
| **[memfw](https://github.com/LeoLin990405/memfw)** (`v0.8.2`) | 1 | Local-first AI agent long-term memory & MCP server: verbatim Markdown, hash-linked JSONL log, 6-path human write gate with undo, hybrid recall across 14 agent CLIs. |
| **[FuguNano](https://github.com/BicaMindLabs/FuguNano)** | 28 | Training-free verifier-aware multi-model control plane: plan, dispatch, review, bounded repair, and explicit null-result reporting. |
| **[agos](https://github.com/LeoLin990405/agos)** | 0 | Honesty-first console and memory workbench. Every figure comes from a ledger on disk; humans keep decisions, models propose. |
| **[civagent](https://github.com/LeoLin990405/civagent)** | 41 | Multi-agent orchestration & governance experiment: 57 historical governance systems compiled into constitutional patterns (`VETO` / `IMPEACH` / `EDICT`). |
<!-- AUTO:PROJECTS:END -->

## 🧰 Tools

- **[grimoire-skill](https://github.com/LeoLin990405/grimoire-skill)** — parse a PDF once, forge typed Obsidian reading notes and a reusable skill pack.
- **[oral-interview-transcription-skill](https://github.com/LeoLin990405/oral-interview-transcription-skill)** — oral-history recordings → faithful edited transcripts with an adversarial fidelity gate.
- **[r-analytics-skill](https://github.com/LeoLin990405/r-analytics-skill)** — 93 package-level R skills for Claude Code.
- **[skill-librarian](https://github.com/LeoLin990405/skill-librarian)** — lint and index large local `SKILL.md` libraries.
- **[paper-reading-workflow-zh](https://github.com/LeoLin990405/paper-reading-workflow-zh)** — evidence-grounded paper-reading workflow (PDF → MinerU → Obsidian).
- **[cn-cc](https://github.com/LeoLin990405/cn-cc)** · **[mmteam-cc](https://github.com/LeoLin990405/mmteam-cc)** — route Claude Code work to Chinese model backends; multi-model agent teams with fan-out consensus.
- **[ScreenBar](https://github.com/LeoLin990405/ScreenBar)** — SwiftUI menu-bar app turning Macs on your tailnet into second screens.

## ⬆️ Upstream contributions

<!-- AUTO:UPSTREAM:START -->
Merged pull requests in **external open-source repositories** (excluding personal, employer, and coursework repos). Auto-synced daily via GitHub Actions: **189 merged PRs** across **14 external repositories**, plus **25 open** (updated `2026-12-15`).

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/upstream-prs-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/upstream-prs-light.svg" />
  <img width="760" alt="Live upstream merged PRs chart (189 across 14 repos as of 2026-12-15: lancedb 84, CodexBar 43, OpenCLI 29, claude_codex_bridge 9, Codewhale 5, ...)" src="./assets/upstream-prs-light.svg" />
</picture>

*Chart and table below are auto-synced daily by [`.github/workflows/update-profile-stats.yml`](.github/workflows/update-profile-stats.yml); raw metrics in [`data/profile-stats.json`](data/profile-stats.json).*

</div>

| Repository | Focus of merged contributions | ⭐ | Merged PRs |
|---|---|---:|---:|
| [lancedb/lancedb](https://github.com/lancedb/lancedb) | Rust/Python hybrid-search `_distance` synthesis, IVF_RQ bounds, `merge_insert` schema & `BlobFile` contracts | 12,087 | **84** |
| [steipete/CodexBar](https://github.com/steipete/CodexBar) | Usage/plan parsing, zero-quota vs unavailable classification, scoped cookie/header cache isolation | 23,752 | **43** |
| [jackwener/OpenCLI](https://github.com/jackwener/OpenCLI) | Platform adapters, parser field fixes, session & cooldown robustness | 33,484 | **29** |
| [SeemSeam/claude_codex_bridge](https://github.com/SeemSeam/claude_codex_bridge) | Multi-backend bridging & encoding fixes | 3,653 | **9** |
| [codewhale-hq/Codewhale](https://github.com/codewhale-hq/Codewhale) | Tooling & CLI integration fixes | 41,262 | **5** |
| [steipete/oracle](https://github.com/steipete/oracle) | Agent CLI stability & integration fixes | 4,083 | **4** |
| [blueberrycongee/wuu](https://github.com/blueberrycongee/wuu) | Workflow fixes & adapters | 65 | **4** |
| [lance-format/lance](https://github.com/lance-format/lance) | Storage format & contract edge-case fixes | 7,457 | **3** |
| [BigPizzaV3/CodexPlusPlus](https://github.com/BigPizzaV3/CodexPlusPlus) | Provider & CLI fixes | 33,707 | **2** |
| [steipete/RepoBar](https://github.com/steipete/RepoBar) | Repo menu-bar utility fixes | 2,239 | **2** |
| [stablyai/orca](https://github.com/stablyai/orca) | Agent IDE fix | 185,118 | **1** |
| [hoangsonww/Claude-Code-Agent-Monitor](https://github.com/hoangsonww/Claude-Code-Agent-Monitor) | Agent monitoring fix | 1,258 | **1** |
| [zilliztech/milvus-backup](https://github.com/zilliztech/milvus-backup) | Backup CLI fix | 249 | **1** |
| [dingyaxuan118/recon-agent](https://github.com/dingyaxuan118/recon-agent) | Recon agent fix | 0 | **1** |
| **Total (14 external repos)** | **Auto-synced `2026-12-15`** | — | **189** |
<!-- AUTO:UPSTREAM:END -->

Per-PR highlights and counting rules: [`docs/upstream-contributions.md`](docs/upstream-contributions.md).

## 🧱 Stack

<div align="center">

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Go](https://img.shields.io/badge/Go-00ADD8?style=for-the-badge&logo=go&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![Swift](https://img.shields.io/badge/Swift-F05138?style=for-the-badge&logo=swift&logoColor=white)
![Shell](https://img.shields.io/badge/Shell-4EAA25?style=for-the-badge&logo=gnubash&logoColor=white)
![R](https://img.shields.io/badge/R-276DC3?style=for-the-badge&logo=r&logoColor=white)

![Claude](https://img.shields.io/badge/Claude-191919?style=for-the-badge&logo=anthropic&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI_API-412991?style=for-the-badge&logo=openai&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-6C63FF?style=for-the-badge&logoColor=white)
![Obsidian](https://img.shields.io/badge/Obsidian-7C3AED?style=for-the-badge&logo=obsidian&logoColor=white)

</div>

## ✍️ Writing

| Where | What |
|---|---|
| [portfolio](https://leolin990405.github.io/blog/portfolio) | Project & systems showcase |
| [blog](https://leolin990405.github.io/blog/) | Essays on agent memory, verification & infra |
| [udacity-masters-ai-projects](https://github.com/LeoLin990405/udacity-masters-ai-projects) | Applied ML coursework |

## 📊 GitHub stats

Contribution snake updates daily onto the `output` branch; external cards below are rendered live from the public `LeoLin990405` account.

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/LeoLin990405/LeoLin990405/output/github-snake-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/LeoLin990405/LeoLin990405/output/github-snake.svg" />
  <img width="100%" alt="GitHub contribution graph snake animation" src="https://raw.githubusercontent.com/LeoLin990405/LeoLin990405/output/github-snake.svg" />
</picture>

<a href="https://ghfind.com/u/leolin990405?ref=badge">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://ghfind.com/api/card/mini/leolin990405?lang=en&theme=dark" />
    <source media="(prefers-color-scheme: light)" srcset="https://ghfind.com/api/card/mini/leolin990405?lang=en&theme=light" />
    <img width="420" alt="GitHub Roast score card · ghfind" src="https://ghfind.com/api/card/mini/leolin990405?lang=en&theme=dark" />
  </picture>
</a>

<img width="49%" src="https://github-readme-stats.vercel.app/api?username=LeoLin990405&show_icons=true&theme=tokyonight&hide_border=true&count_private=true&include_all_commits=true&bg_color=0d1117&ring_color=6C63FF&icon_color=6C63FF" />
<img width="49%" src="https://github-readme-stats.vercel.app/api/top-langs/?username=LeoLin990405&layout=compact&theme=tokyonight&hide_border=true&langs_count=8&bg_color=0d1117" />

</div>

## 🗓️ Recently

- **2026-12** — Released [`memfw v0.8.2`](https://github.com/LeoLin990405/memfw/releases/tag/v0.8.2); automated live upstream PR & star tracking (led by [`lancedb/lancedb`](https://github.com/lancedb/lancedb/pulls?q=is%3Apr+author%3ALeoLin990405+is%3Amerged)); nominated **#1** in Drawerrr AI Safety Challenge (`ticket-conductor-safety`).
- **2026-10** — [sayless](https://github.com/LeoLin990405/sayless) is public; memfw's full LoCoMo run is recorded above, negative result included.
- **2026-09** — **3rd Place Globally** at Lancaster Univ. **HackaCon 2026** FACTOR dialogue synthesis hackathon; [agos](https://github.com/LeoLin990405/agos) opened ([#1](https://github.com/LeoLin990405/agos/pull/1), [#2](https://github.com/LeoLin990405/agos/pull/2)).

## 📁 Repository layout

| Path | Contents |
|---|---|
| `README.md`, `README.zh-CN.md` | English and Chinese profile pages (auto-synced sections inside `AUTO:*` markers) |
| `data/` | Curated repo metadata (`repo-focus.json`) and auto-generated live metrics (`profile-stats.json`) |
| `scripts/update_profile_stats.py` | Zero-dependency Python script syncing GitHub API data, animated SVGs, and Markdown |
| `docs/` | The 1200×280 banner and the upstream-contributions deep dive |
| `assets/` | Stack graphics and auto-generated animated upstream-PR charts (light/dark, EN/ZH) |
| `.github/workflows/update-profile-stats.yml` | Daily live metrics, animated SVG, and README sync workflow |
| `.github/workflows/snake.yml` | Daily contribution snake, pushed to the `output` branch |
| `.github/workflows/claude-review.yml` | Claude Code Review on pull requests and on `@claude` comments |

## 📄 License & reuse

> [!WARNING]
> No license file is included in this repository. Nothing here is licensed for reuse; treat the text
> and the graphics as all rights reserved, and ask before copying them elsewhere.

The workflow files reference third-party actions and credentials that belong to their own
projects: `grll/claude-code-action` and `Platane/snk` with `crazy-max/ghaction-github-pages`. Their
licences govern those actions.

## 🤝 Contact

- **Location & Availability:** UTC+8 (Shenzhen) — Open to **Global / APAC Async Remote** (AI Platform / Data & FinOps / DevRel / Forward Deployed AI)
- **GitHub:** [@LeoLin990405](https://github.com/LeoLin990405)
- **Portfolio & Blog:** [leolin990405.github.io/blog/portfolio](https://leolin990405.github.io/blog/portfolio) · [Blog](https://leolin990405.github.io/blog/)
- **LinkedIn:** [Zhongyue (Leo) Lin](https://www.linkedin.com/in/zhongyue-leo-lin)
- **Email:** [zhongyuelin990405@gmail.com](mailto:zhongyuelin990405@gmail.com)

If one of the projects is useful to you, a star is always appreciated.
