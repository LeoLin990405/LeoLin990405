#!/usr/bin/env python3
"""Sync live GitHub contribution stats, animated SVGs, and README sections.

Stdlib-only script intended to run in GitHub Actions (with GITHUB_TOKEN) or locally.
Fails closed on incomplete Search API responses and skips writes when semantic
metrics have not changed (unless --force is specified).
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

API_BASE = "https://api.github.com"
USER_AGENT = "LeoLin990405-profile-updater"
RETRYABLE_STATUSES = {429, 500, 502, 503, 504}
FONT_STACK = (
    "PingFang SC, Hiragino Sans GB, Noto Sans SC, "
    "Microsoft YaHei, WenQuanYi Micro Hei, Segoe UI, sans-serif"
)

THEMES: dict[str, dict[str, str]] = {
    "light": {
        "bg": "#ffffff",
        "title": "#1f2328",
        "subtitle": "#656d76",
        "divider": "#e6e8eb",
        "label": "#1f2328",
        "track": "#eef0f4",
        "bar": "#6C63FF",
        "bar_top": "#F97316",
        "count": "#3d348b",
        "count_top": "#c2410c",
        "stars": "#656d76",
    },
    "dark": {
        "bg": "#0d1117",
        "title": "#e6edf3",
        "subtitle": "#8b949e",
        "divider": "#30363d",
        "label": "#e6edf3",
        "track": "#21262d",
        "bar": "#8B85FF",
        "bar_top": "#FB923C",
        "count": "#c4c0ff",
        "count_top": "#fdba74",
        "stars": "#8b949e",
    },
}


def resolve_token() -> str:
    """Resolve GitHub API token from environment without printing it."""
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    if not token:
        raise RuntimeError("Missing GITHUB_TOKEN or GH_TOKEN environment variable.")
    return token


def github_get(url: str, token: str, *, allow_404: bool = False) -> Any | None:
    """Perform an authenticated GitHub REST GET with retry on transient errors."""
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": USER_AGENT,
    }
    req = urllib.request.Request(url, headers=headers)
    for attempt in range(1, 4):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code == 404 and allow_404:
                return None
            retry_after = exc.headers.get("Retry-After") if exc.headers else None
            is_secondary_rl = exc.code == 403 and retry_after is not None
            if (exc.code in RETRYABLE_STATUSES or is_secondary_rl) and attempt < 3:
                delay = float(retry_after) if retry_after and retry_after.isdigit() else 2.0**attempt
                time.sleep(min(delay, 30.0))
                continue
            body = exc.read().decode("utf-8", errors="replace")[:300]
            raise RuntimeError(f"GitHub API error {exc.code} for {url}: {body}") from exc
        except urllib.error.URLError as exc:
            if attempt < 3:
                time.sleep(2.0**attempt)
                continue
            raise RuntimeError(f"Network error for {url}: {exc.reason}") from exc
    return None


def build_exclusion_terms(excluded_owners: list[str]) -> str:
    """Format GitHub Search qualifiers to exclude personal/employer/coursework owners."""
    return " ".join(f"-user:{owner}" for owner in excluded_owners)


def search_issues_paginated(query: str, token: str) -> tuple[int, list[dict[str, Any]]]:
    """Fetch all Search API items for a query, failing closed on incomplete results."""
    encoded = urllib.parse.quote(query, safe="")
    first_url = f"{API_BASE}/search/issues?q={encoded}&per_page=100&page=1"
    first_page = github_get(first_url, token)
    if not isinstance(first_page, dict) or first_page.get("incomplete_results"):
        raise RuntimeError(f"Search API returned incomplete_results for query: {query}")

    total_count = int(first_page["total_count"])
    items = list(first_page.get("items", []))
    if total_count > 1000:
        raise RuntimeError(f"Query exceeded 1000 Search API cap ({total_count}): {query}")

    total_pages = (total_count + 99) // 100
    for page in range(2, total_pages + 1):
        url = f"{API_BASE}/search/issues?q={encoded}&per_page=100&page={page}"
        data = github_get(url, token)
        if not isinstance(data, dict) or data.get("incomplete_results"):
            raise RuntimeError(f"Incomplete Search API results on page {page} for: {query}")
        items.extend(data.get("items", []))

    if len(items) != total_count:
        raise RuntimeError(
            f"PR count mismatch for '{query}': total_count={total_count}, fetched={len(items)}"
        )
    return total_count, items


def fetch_external_merged_prs(
    username: str, excluded_owners: list[str], token: str
) -> list[dict[str, Any]]:
    """Fetch all merged external PRs, slicing by year only if >1000 total."""
    base_query = f"author:{username} is:pr is:merged {build_exclusion_terms(excluded_owners)}"
    probe_url = f"{API_BASE}/search/issues?q={urllib.parse.quote(base_query, safe='')}&per_page=1"
    probe = github_get(probe_url, token)
    if not isinstance(probe, dict) or probe.get("incomplete_results"):
        raise RuntimeError("Search API returned incomplete_results on initial probe.")

    total_count = int(probe["total_count"])
    if total_count <= 1000:
        _, items = search_issues_paginated(base_query, token)
    else:
        items = []
        current_year = dt.datetime.now(dt.timezone.utc).year
        for year in range(2023, current_year + 1):
            yr_query = f"{base_query} merged:{year}-01-01..{year}-12-31"
            _, yr_items = search_issues_paginated(yr_query, token)
            items.extend(yr_items)

    excluded_lower = {o.lower() for o in excluded_owners}
    seen_urls: set[str] = set()
    deduped: list[dict[str, Any]] = []
    for item in items:
        html_url = item.get("html_url", "")
        if not html_url or html_url in seen_urls:
            continue
        repo_name = repo_from_api_url(item["repository_url"])
        owner = repo_name.split("/", 1)[0].lower()
        if owner in excluded_lower:
            continue
        seen_urls.add(html_url)
        deduped.append(item)

    if not deduped:
        raise RuntimeError("No merged external PRs returned; aborting fail-closed.")
    return deduped


def fetch_open_external_pr_count(username: str, excluded_owners: list[str], token: str) -> int:
    """Fetch current count of open external PRs."""
    query = f"author:{username} is:pr is:open {build_exclusion_terms(excluded_owners)}"
    url = f"{API_BASE}/search/issues?q={urllib.parse.quote(query, safe='')}&per_page=1"
    data = github_get(url, token)
    if not isinstance(data, dict) or data.get("incomplete_results"):
        raise RuntimeError("Search API returned incomplete_results for open PR count.")
    return int(data["total_count"])


def repo_from_api_url(repository_url: str) -> str:
    """Extract 'owner/repo' from a GitHub repository API URL."""
    parts = repository_url.rstrip("/").split("/")
    return f"{parts[-2]}/{parts[-1]}"


def fetch_repo_meta(full_name: str, token: str) -> dict[str, Any]:
    """Fetch live stargazers_count and description for a repository."""
    data = github_get(f"{API_BASE}/repos/{full_name}", token, allow_404=True)
    if not isinstance(data, dict):
        return {"stars": None, "description": ""}
    return {
        "stars": int(data.get("stargazers_count", 0)),
        "description": (data.get("description") or "").strip(),
    }


def fetch_latest_release_tag(full_name: str, token: str) -> str | None:
    """Fetch latest GitHub release tag, falling back to repository tags."""
    rel = github_get(f"{API_BASE}/repos/{full_name}/releases/latest", token, allow_404=True)
    if isinstance(rel, dict) and rel.get("tag_name"):
        return str(rel["tag_name"])
    tags = github_get(f"{API_BASE}/repos/{full_name}/tags?per_page=1", token, allow_404=True)
    if isinstance(tags, list) and tags and tags[0].get("name"):
        return str(tags[0]["name"])
    return None


def collect_stats(config: dict[str, Any], token: str) -> dict[str, Any]:
    """Collect live GitHub metrics into a normalized dictionary."""
    username = config["username"]
    excluded = config["excluded_owners"]
    curated_repos = config.get("repos", {})

    merged_items = fetch_external_merged_prs(username, excluded, token)
    open_count = fetch_open_external_pr_count(username, excluded, token)

    counts: dict[str, int] = {}
    for item in merged_items:
        repo = repo_from_api_url(item["repository_url"])
        counts[repo] = counts.get(repo, 0) + 1

    repo_entries: list[dict[str, Any]] = []
    for full_name, merged_count in counts.items():
        meta = fetch_repo_meta(full_name, token)
        curated = curated_repos.get(full_name, {})
        short_name = full_name.split("/", 1)[1]
        fallback_desc = meta["description"] or f"Open-source contributions to {full_name}"
        repo_entries.append(
            {
                "repo": full_name,
                "label": curated.get("label") or short_name,
                "merged_prs": merged_count,
                "stars": meta["stars"],
                "focus_en": curated.get("focus_en") or fallback_desc,
                "focus_zh": curated.get("focus_zh") or curated.get("focus_en") or fallback_desc,
                "highlights": curated.get("highlights") or "",
            }
        )

    repo_entries.sort(
        key=lambda r: (-r["merged_prs"], -(r["stars"] if r["stars"] is not None else -1), r["repo"].lower())
    )

    featured_projects: list[dict[str, Any]] = []
    memfw_release = fetch_latest_release_tag("LeoLin990405/memfw", token) or "v0.8.2"
    for proj in config.get("featured_projects", []):
        meta = fetch_repo_meta(proj["repo"], token)
        entry: dict[str, Any] = {
            "repo": proj["repo"],
            "name": proj["name"],
            "stars": meta["stars"],
            "desc_en": proj["desc_en"],
            "desc_zh": proj["desc_zh"],
        }
        if proj["repo"] == "LeoLin990405/memfw":
            entry["release"] = memfw_release
        featured_projects.append(entry)

    lancedb_entry = next((r for r in repo_entries if r["repo"] == "lancedb/lancedb"), None)
    now = dt.datetime.now(dt.timezone.utc)
    return {
        "schema_version": 1,
        "username": username,
        "updated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "updated_date": now.strftime("%Y-%m-%d"),
        "total_merged": sum(r["merged_prs"] for r in repo_entries),
        "total_open": open_count,
        "repo_count": len(repo_entries),
        "lancedb_merged": lancedb_entry["merged_prs"] if lancedb_entry else 0,
        "memfw_release": memfw_release,
        "featured_projects": featured_projects,
        "upstream_repos": repo_entries,
    }


def semantic_payload(stats: dict[str, Any]) -> dict[str, Any]:
    """Strip volatile timestamps so unchanged metrics do not cause daily commit churn."""
    return {k: v for k, v in stats.items() if k not in {"updated_at", "updated_date"}}


def format_stars(stars: int | None) -> str:
    """Format nullable star counts consistently."""
    return f"{stars:,}" if stars is not None else "—"


def render_upstream_svg(stats: dict[str, Any], *, theme: str, lang: str) -> str:
    """Generate an animated horizontal bar-chart SVG for upstream PR contributions."""
    c = THEMES[theme]
    repos = stats["upstream_repos"]
    total = stats["total_merged"]
    n_repos = len(repos)
    date_str = stats["updated_date"]
    max_prs = max(r["merged_prs"] for r in repos)

    width = 760
    height = 74 + n_repos * 32 + 18
    track_x = 260
    track_w = 350

    if lang == "zh":
        title_text = "已合并的上游 Pull Request"
        sub_text = f"{n_repos} 个外部仓库共 {total} 个 · 更新于 {date_str}"
        summary = ", ".join(f"{r['label']} {r['merged_prs']}" for r in repos)
        a11y = f"{title_text}。{sub_text}。{summary}。"
    else:
        title_text = "Merged upstream pull requests"
        sub_text = f"{total} across {n_repos} external repositories · updated {date_str}"
        summary = ", ".join(f"{r['label']} {r['merged_prs']}" for r in repos)
        a11y = f"{title_text}. {sub_text}. {summary}."

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img">',
        f"<title>{html.escape(a11y)}</title>",
        "<style>",
        "  @keyframes barGrow { from { transform: scaleX(0); } to { transform: scaleX(1); } }",
        "  .bar-fill {",
        "    transform-box: fill-box;",
        "    transform-origin: left center;",
        "    animation: barGrow 0.65s cubic-bezier(0.22, 1, 0.36, 1) backwards;",
        "  }",
        "  @media (prefers-reduced-motion: reduce) { .bar-fill { animation: none; } }",
        "</style>",
        f'<rect width="{width}" height="{height}" fill="{c["bg"]}"/>',
        f'<text x="20" y="34" fill="{c["title"]}" font-family="{FONT_STACK}" '
        f'font-size="18" font-weight="600">{html.escape(title_text)}</text>',
        f'<text x="20" y="56" fill="{c["subtitle"]}" font-family="{FONT_STACK}" '
        f'font-size="13">{html.escape(sub_text)}</text>',
        f'<line x1="20" y1="68" x2="{width - 20}" y2="68" stroke="{c["divider"]}" stroke-width="1"/>',
    ]

    for idx, repo in enumerate(repos):
        text_y = 94 + idx * 32
        bar_y = 83 + idx * 32
        bar_w = max(8.0, (repo["merged_prs"] / max_prs) * track_w)
        is_top = idx == 0
        bar_color = c["bar_top"] if is_top else c["bar"]
        count_color = c["count_top"] if is_top else c["count"]
        delay = min(idx * 0.04, 0.56)
        stars_text = f"{repo['stars']:,}★" if repo["stars"] is not None else "—"

        lines.extend(
            [
                f'<text x="248" y="{text_y}" fill="{c["label"]}" font-family="{FONT_STACK}" '
                f'font-size="13" text-anchor="end">{html.escape(repo["label"])}</text>',
                f'<rect x="{track_x}" y="{bar_y}" width="{track_w}" height="14" rx="4" fill="{c["track"]}"/>',
                f'<g transform="translate({track_x}, {bar_y})">'
                f'<rect class="bar-fill" style="animation-delay: {delay:.2f}s" '
                f'width="{bar_w:.2f}" height="14" rx="4" fill="{bar_color}"/></g>',
                f'<text x="656" y="{text_y}" fill="{count_color}" font-family="{FONT_STACK}" '
                f'font-size="13" font-weight="600" text-anchor="end">{repo["merged_prs"]}</text>',
                f'<text x="740" y="{text_y}" fill="{c["stars"]}" font-family="{FONT_STACK}" '
                f'font-size="12" text-anchor="end">{html.escape(stars_text)}</text>',
            ]
        )

    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def render_badges_block(stats: dict[str, Any], *, lang: str) -> str:
    """Render dynamic top profile badges."""
    total = stats["total_merged"]
    repos = stats["repo_count"]
    lancedb = stats["lancedb_merged"]
    memfw_tag = urllib.parse.quote(stats["memfw_release"], safe=".")

    if lang == "zh":
        pr_alt = f"在 {repos} 个外部开源仓库已合并 {total} 个上游 PR"
        ldb_alt = f"在 LanceDB 已合并 {lancedb} 个 PR"
        memfw_alt = f"memfw 最新发布 {stats['memfw_release']}"
    else:
        pr_alt = f"{total} merged upstream pull requests across {repos} external repos"
        ldb_alt = f"{lancedb} merged PRs in LanceDB"
        memfw_alt = f"memfw latest release {stats['memfw_release']}"

    return "\n".join(
        [
            f'<a href="docs/upstream-contributions.md">'
            f'<img src="https://img.shields.io/badge/upstream_PRs-{total}_merged-0EA5E9?style=flat-square&logo=github" '
            f'alt="{html.escape(pr_alt, quote=True)}"></a>',
            f'<a href="https://github.com/lancedb/lancedb/pulls?q=is%3Apr+author%3ALeoLin990405+is%3Amerged">'
            f'<img src="https://img.shields.io/badge/LanceDB-{lancedb}_merged_PRs-F97316?style=flat-square" '
            f'alt="{html.escape(ldb_alt, quote=True)}"></a>',
            f'<a href="https://github.com/LeoLin990405/memfw/releases/latest">'
            f'<img src="https://img.shields.io/badge/memfw-{memfw_tag}-6C63FF?style=flat-square" '
            f'alt="{html.escape(memfw_alt, quote=True)}"></a>',
        ]
    )


def render_projects_block(stats: dict[str, Any], *, lang: str) -> str:
    """Render featured projects Markdown table with live stars & memfw release tag."""
    header = "| 项目 | ⭐ | 是什么 |" if lang == "zh" else "| Project | ⭐ | What it is |"
    lines = [header, "|---|---:|---|"]
    for proj in stats["featured_projects"]:
        stars = format_stars(proj["stars"])
        tag = f" (`{proj['release']}`)" if proj.get("release") else ""
        desc = proj["desc_zh"] if lang == "zh" else proj["desc_en"]
        lines.append(
            f"| **[{proj['name']}](https://github.com/{proj['repo']})**{tag} | {stars} | {desc} |"
        )
    return "\n".join(lines)


def render_readme_upstream_block(stats: dict[str, Any], *, lang: str) -> str:
    """Render the Upstream contributions section body inside README / README.zh-CN."""
    total = stats["total_merged"]
    total_open = stats["total_open"]
    n_repos = stats["repo_count"]
    date_str = stats["updated_date"]
    repos = stats["upstream_repos"]
    summary_inline = ", ".join(f"{r['label']} {r['merged_prs']}" for r in repos[:5])

    if lang == "zh":
        intro = (
            f"合进**外部开源仓库**的 pull request（不含个人、雇主与课程仓库）。"
            f"由 GitHub Actions 每日自动同步：当前共 **{n_repos} 个外部仓库 {total} 个已合并 PR**，"
            f"另有 **{total_open} 个开放中 PR**（数据更新于 `{date_str}`）。"
        )
        dark_src = "./assets/upstream-prs-dark-zh.svg"
        light_src = "./assets/upstream-prs-light-zh.svg"
        alt = f"上游已合并 PR 实时柱状图（{n_repos} 个仓库共 {total} 个 · 更新于 {date_str}：{summary_inline} 等）"
        caption = f"*柱状图与下表均由 [`.github/workflows/update-profile-stats.yml`](.github/workflows/update-profile-stats.yml) 自动生成，原始快照见 [`data/profile-stats.json`](data/profile-stats.json)。*"
        table_head = "| 仓库 | 已合并贡献重点 | ⭐ | 已合并 PR |"
        total_row = f"| **合计（{n_repos} 个外部仓库）** | **自动同步于 `{date_str}`** | — | **{total}** |"
    else:
        intro = (
            f"Merged pull requests in **external open-source repositories** (excluding personal, "
            f"employer, and coursework repos). Auto-synced daily via GitHub Actions: "
            f"**{total} merged PRs** across **{n_repos} external repositories**, plus "
            f"**{total_open} open** (updated `{date_str}`)."
        )
        dark_src = "./assets/upstream-prs-dark.svg"
        light_src = "./assets/upstream-prs-light.svg"
        alt = f"Live upstream merged PRs chart ({total} across {n_repos} repos as of {date_str}: {summary_inline}, ...)"
        caption = f"*Chart and table below are auto-synced daily by [`.github/workflows/update-profile-stats.yml`](.github/workflows/update-profile-stats.yml); raw metrics in [`data/profile-stats.json`](data/profile-stats.json).*"
        table_head = "| Repository | Focus of merged contributions | ⭐ | Merged PRs |"
        total_row = f"| **Total ({n_repos} external repos)** | **Auto-synced `{date_str}`** | — | **{total}** |"

    rows = [table_head, "|---|---|---:|---:|"]
    for r in repos:
        focus = r["focus_zh"] if lang == "zh" else r["focus_en"]
        rows.append(
            f"| [{r['repo']}](https://github.com/{r['repo']}) | {focus} | {format_stars(r['stars'])} | **{r['merged_prs']}** |"
        )
    rows.append(total_row)

    return "\n".join(
        [
            intro,
            "",
            '<div align="center">',
            "",
            "<picture>",
            f'  <source media="(prefers-color-scheme: dark)" srcset="{dark_src}" />',
            f'  <source media="(prefers-color-scheme: light)" srcset="{light_src}" />',
            f'  <img width="760" alt="{html.escape(alt, quote=True)}" src="{light_src}" />',
            "</picture>",
            "",
            caption,
            "",
            "</div>",
            "",
            *rows,
        ]
    )


def render_docs_upstream_block(stats: dict[str, Any]) -> str:
    """Render the live summary, SVG embed, and highlights table for docs/upstream-contributions.md."""
    total = stats["total_merged"]
    total_open = stats["total_open"]
    n_repos = stats["repo_count"]
    date_str = stats["updated_date"]
    repos = stats["upstream_repos"]
    summary_inline = ", ".join(f"{r['label']} {r['merged_prs']}" for r in repos[:6])
    alt = f"Merged pull requests updated {date_str}: {summary_inline}, ... Total {total} across {n_repos} repositories."

    lines = [
        f"**Updated {date_str}:** **{total} merged** across the **{n_repos} external repositories** "
        f"below, **{total_open} currently open**. Star counts are fetched live from the GitHub API.",
        "",
        '<div align="center">',
        "",
        "<picture>",
        '  <source media="(prefers-color-scheme: dark)" srcset="../assets/upstream-prs-dark.svg" />',
        '  <source media="(prefers-color-scheme: light)" srcset="../assets/upstream-prs-light.svg" />',
        f'  <img width="760" alt="{html.escape(alt, quote=True)}" src="../assets/upstream-prs-light.svg" />',
        "</picture>",
        "",
        "</div>",
        "",
        "| Repository | ⭐ | Merged | Highlights |",
        "|---|---:|---:|---|",
    ]
    for r in repos:
        note = r["highlights"] or r["focus_en"]
        lines.append(
            f"| [{r['repo']}](https://github.com/{r['repo']}) | {format_stars(r['stars'])} | **{r['merged_prs']}** | {note} |"
        )
    return "\n".join(lines)


def replace_marker_block(text: str, name: str, replacement: str, filepath: Path) -> str:
    """Replace content between <!-- AUTO:{name}:START --> and <!-- AUTO:{name}:END -->."""
    start_tag = f"<!-- AUTO:{name}:START -->"
    end_tag = f"<!-- AUTO:{name}:END -->"
    pattern = re.compile(rf"{re.escape(start_tag)}.*?{re.escape(end_tag)}", re.DOTALL)
    if not pattern.search(text):
        raise RuntimeError(f"Missing marker pair {start_tag} ... {end_tag} in {filepath}")
    new_block = f"{start_tag}\n{replacement.rstrip()}\n{end_tag}"
    return pattern.sub(lambda _: new_block, text, count=1)


def write_lf(path: Path, content: str) -> None:
    """Write UTF-8 text with strict Unix LF line endings."""
    path.parent.mkdir(parents=True, exist_ok=True)
    normalized = content.replace("\r\n", "\n")
    if not normalized.endswith("\n"):
        normalized += "\n"
    path.write_bytes(normalized.encode("utf-8"))


def all_targets_exist(root: Path) -> bool:
    """Check whether all generated artifacts already exist on disk."""
    expected = [
        root / "data" / "profile-stats.json",
        root / "assets" / "upstream-prs-light.svg",
        root / "assets" / "upstream-prs-dark.svg",
        root / "assets" / "upstream-prs-light-zh.svg",
        root / "assets" / "upstream-prs-dark-zh.svg",
        root / "README.md",
        root / "README.zh-CN.md",
        root / "docs" / "upstream-contributions.md",
    ]
    return all(p.exists() for p in expected)


def main() -> int:
    parser = argparse.ArgumentParser(description="Update dynamic GitHub profile stats and SVGs.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root directory.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force rewriting stats JSON, SVGs, and Markdown even if semantic metrics are unchanged.",
    )
    args = parser.parse_args()

    root = args.root.resolve()
    config_path = root / "data" / "repo-focus.json"
    stats_path = root / "data" / "profile-stats.json"

    config = json.loads(config_path.read_text(encoding="utf-8"))
    token = resolve_token()
    stats = collect_stats(config, token)

    if not args.force and stats_path.exists() and all_targets_exist(root):
        previous = json.loads(stats_path.read_text(encoding="utf-8"))
        if semantic_payload(previous) == semantic_payload(stats):
            print("No metric changes detected; skipping write.")
            return 0

    write_lf(stats_path, json.dumps(stats, ensure_ascii=False, indent=2) + "\n")

    svg_specs = [
        ("assets/upstream-prs-light.svg", "light", "en"),
        ("assets/upstream-prs-dark.svg", "dark", "en"),
        ("assets/upstream-prs-light-zh.svg", "light", "zh"),
        ("assets/upstream-prs-dark-zh.svg", "dark", "zh"),
    ]
    for rel_path, theme, lang in svg_specs:
        write_lf(root / rel_path, render_upstream_svg(stats, theme=theme, lang=lang))

    for rel_md, lang in [("README.md", "en"), ("README.zh-CN.md", "zh")]:
        md_path = root / rel_md
        content = md_path.read_text(encoding="utf-8")
        content = replace_marker_block(content, "BADGES", render_badges_block(stats, lang=lang), md_path)
        content = replace_marker_block(content, "PROJECTS", render_projects_block(stats, lang=lang), md_path)
        content = replace_marker_block(
            content, "UPSTREAM", render_readme_upstream_block(stats, lang=lang), md_path
        )
        write_lf(md_path, content)

    docs_path = root / "docs" / "upstream-contributions.md"
    docs_content = docs_path.read_text(encoding="utf-8")
    docs_content = replace_marker_block(
        docs_content, "DOCS_UPSTREAM", render_docs_upstream_block(stats), docs_path
    )
    write_lf(docs_path, docs_content)

    print(
        f"Updated profile stats: {stats['total_merged']} merged PRs across "
        f"{stats['repo_count']} repos ({stats['total_open']} open), memfw {stats['memfw_release']}."
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
