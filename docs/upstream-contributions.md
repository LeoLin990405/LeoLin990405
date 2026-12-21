# Upstream contributions — full table

Merged pull requests in external open-source repositories, excluding personal (`LeoLin990405`),
employer (`BicaMindLabs`, `OmniFlow-Flickfic`), and coursework (`DACSS`, `0xdenny218`) repositories.
This page is auto-synced daily alongside [`../README.md`](../README.md) by
[`../scripts/update_profile_stats.py`](../scripts/update_profile_stats.py), preserving curated
per-PR highlights from [`../data/repo-focus.json`](../data/repo-focus.json).

<!-- AUTO:DOCS_UPSTREAM:START -->
**Updated 2026-12-21:** **261 merged** across the **15 external repositories** below, **35 currently open**. Star counts are fetched live from the GitHub API.

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../assets/upstream-prs-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="../assets/upstream-prs-light.svg" />
  <img width="840" alt="Merged pull requests updated 2026-12-21: lancedb 145, CodexBar 43, OpenCLI 35, claude_codex_bridge 9, Codewhale 5, oracle 4, ... Total 261 across 15 repositories." src="../assets/upstream-prs-light.svg" />
</picture>

</div>

| Repository | ⭐ | Merged | Highlights |
|---|---:|---:|---|
| [lancedb/lancedb](https://github.com/lancedb/lancedb) | 12,116 | **145** | Rust/Python hybrid-search `_distance` synthesis, IVF_RQ bounds, `merge_insert` schema & `BlobFile` contracts |
| [steipete/CodexBar](https://github.com/steipete/CodexBar) | 23,855 | **43** | LongCat provider ([#1697](https://github.com/steipete/CodexBar/pull/1697)) · empty Personal usage responses retry and keep the last good card ([#3128](https://github.com/steipete/CodexBar/pull/3128)) · live rollouts no longer starve cost updates ([#3314](https://github.com/steipete/CodexBar/pull/3314)) |
| [jackwener/OpenCLI](https://github.com/jackwener/OpenCLI) | 33,672 | **35** | Kimi web adapter, 21 commands ([#1804](https://github.com/jackwener/OpenCLI/pull/1804)) · Xiaohongshu risk-control cooldown retry ([#2207](https://github.com/jackwener/OpenCLI/pull/2207)) · X profile recovery ([#2193](https://github.com/jackwener/OpenCLI/pull/2193)) |
| [SeemSeam/claude_codex_bridge](https://github.com/SeemSeam/claude_codex_bridge) | 3,653 | **9** | Qwen Code CLI provider ([#124](https://github.com/SeemSeam/claude_codex_bridge/pull/124)) · GitHub Copilot CLI provider ([#122](https://github.com/SeemSeam/claude_codex_bridge/pull/122)) |
| [codewhale-hq/Codewhale](https://github.com/codewhale-hq/Codewhale) | 41,300 | **5** | session persists before stall recovery ([#3285](https://github.com/codewhale-hq/Codewhale/pull/3285)) · `@` completion file walk has a wall-clock budget ([#4367](https://github.com/codewhale-hq/Codewhale/pull/4367)) |
| [steipete/oracle](https://github.com/steipete/oracle) | 4,083 | **4** | completion proof for short captures ([#293](https://github.com/steipete/oracle/pull/293)) · hidden-window prompt submission ([#302](https://github.com/steipete/oracle/pull/302)) |
| [blueberrycongee/wuu](https://github.com/blueberrycongee/wuu) | 63 | **4** | background-command ownership ([#195](https://github.com/blueberrycongee/wuu/pull/195)) · stable tool prefix ([#194](https://github.com/blueberrycongee/wuu/pull/194)) |
| [lance-format/lance](https://github.com/lance-format/lance) | 7,467 | **3** | Storage format & contract edge-case fixes |
| [AGIHunt/blurt](https://github.com/AGIHunt/blurt) | 566 | **3** | The keyboard for the agent era: dictation, copy text from screen, translation, snaps and screen recordings for Claude Code, Codex and your other agents. Free and open source, for Mac, Windows and Linux. Agent 时代的输入法。 |
| [stablyai/orca](https://github.com/stablyai/orca) | 200,128 | **2** | Agent IDE fix |
| [BigPizzaV3/CodexPlusPlus](https://github.com/BigPizzaV3/CodexPlusPlus) | 33,854 | **2** | versioned base URL kept ([#1363](https://github.com/BigPizzaV3/CodexPlusPlus/pull/1363)) · graceful inject fallback ([#1360](https://github.com/BigPizzaV3/CodexPlusPlus/pull/1360)) |
| [steipete/RepoBar](https://github.com/steipete/RepoBar) | 2,239 | **2** | compact badges round to nearest ([#81](https://github.com/steipete/RepoBar/pull/81)) · opt-in release notifications ([#82](https://github.com/steipete/RepoBar/pull/82)) |
| [zilliztech/milvus-backup](https://github.com/zilliztech/milvus-backup) | 249 | **2** | Backup CLI fix |
| [hoangsonww/Claude-Code-Agent-Monitor](https://github.com/hoangsonww/Claude-Code-Agent-Monitor) | 1,264 | **1** | non-negative subagent durations ([#171](https://github.com/hoangsonww/Claude-Code-Agent-Monitor/pull/171)) |
| [dingyaxuan118/recon-agent](https://github.com/dingyaxuan118/recon-agent) | 0 | **1** | Recon agent fix |
<!-- AUTO:DOCS_UPSTREAM:END -->

## How to read the counts

- Merged counts cover every non-excluded external repository discovered via GitHub Search API
  (`author:LeoLin990405 is:pr is:merged ...`).
- The star column is the upstream repository's live GitHub star count at the time of the last sync.
- Only merged pull requests are itemized in the table; the open-PR total is tracked in the summary
  line above and in [`../data/profile-stats.json`](../data/profile-stats.json).
- The `assets/upstream-prs-*.svg` charts in the repository root are dynamically regenerated from the
  exact same live snapshot as the table.
