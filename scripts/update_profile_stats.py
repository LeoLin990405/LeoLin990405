#!/usr/bin/env python3
"""Sync live GitHub contribution stats, 14 dynamic SVGs, and README sections.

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
    "Microsoft YaHei, WenQuanYi Micro Hei, ui-sans-serif, -apple-system, Segoe UI, sans-serif"
)
SERIF_STACK = "Georgia, 'Songti SC', 'Noto Serif SC', 'Source Han Serif SC', serif"
MONO_STACK = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"

THEMES: dict[str, dict[str, str]] = {
    "light": {
        "bg": "#FBFBF9",
        "surface": "#F3F4F6",
        "border": "#D6DAE1",
        "ink": "#111317",
        "ink_sec": "#4B5563",
        "ink_muted": "#6B7280",
        "accent": "#C83E2B",
        "accent_alt": "#1D4ED8",
        "track": "#E5E7EB",
        "bar_neutral": "#64748B",
    },
    "dark": {
        "bg": "#0D1117",
        "surface": "#161B22",
        "border": "#30363D",
        "ink": "#F3F4F6",
        "ink_sec": "#9CA3AF",
        "ink_muted": "#7D8590",
        "accent": "#E85D4A",
        "accent_alt": "#60A5FA",
        "track": "#21262D",
        "bar_neutral": "#6E7681",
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


def repo_from_api_url(repository_url: str) -> str:
    """Extract 'owner/repo' from a GitHub repository API URL."""
    parts = repository_url.rstrip("/").split("/")
    return f"{parts[-2]}/{parts[-1]}"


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


def aggregate_monthly_merged(merged_items: list[dict[str, Any]], limit: int = 8) -> list[dict[str, Any]]:
    """Aggregate merged PR counts by YYYY-MM using merged_at/closed_at timestamps."""
    buckets: dict[str, int] = {}
    for item in merged_items:
        ts = (item.get("pull_request") or {}).get("merged_at") or item.get("closed_at") or ""
        if len(ts) >= 7 and ts[4] == "-":
            month = ts[:7]
            buckets[month] = buckets.get(month, 0) + 1
    ordered = sorted(buckets.items(), key=lambda kv: kv[0])
    recent = ordered[-limit:]
    return [{"month": m, "count": c} for m, c in recent]


def _repo_count(repo_entries: list[dict[str, Any]], full_name: str) -> int:
    entry = next((r for r in repo_entries if r["repo"] == full_name), None)
    return int(entry["merged_prs"]) if entry else 0


def collect_stats(config: dict[str, Any], token: str) -> dict[str, Any]:
    """Collect live GitHub metrics into a normalized dictionary."""
    username = config["username"]
    excluded = config["excluded_owners"]
    curated_repos = config.get("repos", {})

    merged_items = fetch_external_merged_prs(username, excluded, token)
    open_count = fetch_open_external_pr_count(username, excluded, token)
    monthly_merged = aggregate_monthly_merged(merged_items, limit=8)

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
    memfw_release = fetch_latest_release_tag("LeoLin990405/memfw", token) or "v0.8.7"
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

    now = dt.datetime.now(dt.timezone.utc)
    return {
        "schema_version": 3,
        "username": username,
        "updated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "updated_date": now.strftime("%Y-%m-%d"),
        "total_merged": sum(r["merged_prs"] for r in repo_entries),
        "total_open": open_count,
        "repo_count": len(repo_entries),
        "lancedb_merged": _repo_count(repo_entries, "lancedb/lancedb"),
        "codexbar_merged": _repo_count(repo_entries, "steipete/CodexBar"),
        "opencli_merged": _repo_count(repo_entries, "jackwener/OpenCLI"),
        "orca_merged": _repo_count(repo_entries, "stablyai/orca"),
        "memfw_release": memfw_release,
        "monthly_merged": monthly_merged,
        "featured_projects": featured_projects,
        "upstream_repos": repo_entries,
    }


def semantic_payload(stats: dict[str, Any]) -> dict[str, Any]:
    """Strip volatile timestamps so unchanged metrics do not cause daily commit churn."""
    return {k: v for k, v in stats.items() if k not in {"updated_at", "updated_date"}}


def format_stars(stars: int | None) -> str:
    """Format nullable star counts consistently."""
    return f"{stars:,}" if stars is not None else "-"


def _truncate_label(label: str, max_chars: int = 19) -> str:
    """Truncate long repo labels cleanly so table bars never collide."""
    if len(label) <= max_chars:
        return label
    return label[: max_chars - 3] + "..."


def _estimate_chip_width(text: str, char_px: float = 6.4, pad_px: float = 14.0) -> int:
    """Estimate conservative monospace/sans width for SVG chip pills."""
    width = 0.0
    for ch in text:
        width += 11.4 if ord(ch) > 127 else char_px
    return int(round(width + pad_px))


def render_banner_svg(stats: dict[str, Any], *, theme: str, lang: str) -> str:
    """Render Swiss Archival Engineering Ledger hero banner (1200x300)."""
    c = THEMES[theme]
    total = stats["total_merged"]
    repos = stats["repo_count"]
    total_open = stats["total_open"]
    lancedb = stats["lancedb_merged"]
    codexbar = stats.get("codexbar_merged", 0)
    opencli = stats.get("opencli_merged", 0)
    memfw_rel = stats["memfw_release"]
    date_str = stats["updated_date"]

    if lang == "zh":
        aria = f"林中玥 Leo Lin: 上游优先 AI 与数据构建者, {total} 个外部 PR 已合并"
        name_main = "林中玥"
        name_sub = "/ Leo Lin"
        quote_svg = (
            f'<text x="66" y="146" fill="{c["ink"]}" font-family="{SERIF_STACK}" '
            f'font-size="25" font-weight="600">「我认为开源项目是最接近共产主义的东西。」</text>'
        )
        subline = "上游优先的 AI 与数据构建者：发现真实痛点，直接把修复送进开源主干。"
        specs = "人 > 机制 > 模型   |   Rust / Python / TypeScript / Swift   |   UTC+8"
        ledger_title = "上游贡献账本"
        kpi_total_label = "外部 PR 已合并"
        footer_ledger = f"{repos} 个外部仓库  /  {total_open} 个开放中  /  memfw {memfw_rel}"
    else:
        aria = f"Zhongyue Lin (Leo Lin): Upstream-first AI and data builder, {total} external PRs merged"
        name_main = "Zhongyue Lin"
        name_sub = "/ Leo Lin"
        quote_svg = (
            f'<text x="66" y="131" fill="{c["ink"]}" font-family="{SERIF_STACK}" '
            f'font-size="23" font-style="italic">"Open source is the closest thing</text>'
            f'<text x="66" y="160" fill="{c["ink"]}" font-family="{SERIF_STACK}" '
            f'font-size="23" font-style="italic">we have to communism."</text>'
        )
        subline = "Upstream-first AI & data builder: shipping real fixes straight into production OSS."
        specs = "Human > Mechanism > Model   |   Rust / Python / TypeScript / Swift   |   UTC+8"
        ledger_title = "Upstream Ledger"
        kpi_total_label = "External PRs Merged"
        footer_ledger = f"{repos} external repos  /  {total_open} open  /  memfw {memfw_rel}"

    clip_id = f"banner-clip-{theme}-{lang}"
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 300" width="1200" height="300" role="img" aria-label="{html.escape(aria, quote=True)}">',
            "  <defs>",
            f'    <clipPath id="{clip_id}"><rect x="0" y="0" width="1200" height="300" rx="8"/></clipPath>',
            "  </defs>",
            f'  <g clip-path="url(#{clip_id})">',
            f'    <rect x="0" y="0" width="1200" height="300" fill="{c["bg"]}"/>',
            f'    <rect x="0" y="0" width="1200" height="3" fill="{c["accent"]}"/>',
            # Subtle vertical grid column marker separating editorial zone and ledger
            f'    <line x1="736" y1="28" x2="736" y2="272" stroke="{c["border"]}" stroke-width="1" stroke-dasharray="2 4"/>',
            # Left editorial zone
            # Note: keep font-family attribute valid XML for every SVG parser
            f'    <text x="48" y="62" fill="{c["ink"]}" font-family="{html.escape(FONT_STACK, quote=True)}" font-size="30" font-weight="700">{html.escape(name_main)}'
            f'<tspan dx="12" fill="{c["ink_muted"]}" font-size="18" font-weight="400">{html.escape(name_sub)}</tspan></text>',
            f'    <line x1="48" y1="82" x2="714" y2="82" stroke="{c["border"]}" stroke-width="1"/>',
            # Manifesto quote with vermilion rule
            f'    <rect x="48" y="106" width="3" height="62" fill="{c["accent"]}"/>',
            f"    {quote_svg}",
            # Positioning subline
            f'    <text x="48" y="206" fill="{c["ink_sec"]}" font-family="{FONT_STACK}" font-size="14">{html.escape(subline)}</text>',
            # Bottom editorial footer specs
            f'    <line x1="48" y1="230" x2="714" y2="230" stroke="{c["border"]}" stroke-width="1"/>',
            f'    <text x="48" y="256" fill="{c["ink_muted"]}" font-family="{MONO_STACK}" font-size="11.5">{html.escape(specs)}</text>',
            # Right live engineering ledger card
            f'    <rect x="758" y="28" width="402" height="244" rx="6" fill="{c["surface"]}" stroke="{c["border"]}" stroke-width="1"/>',
            f'    <text x="778" y="55" fill="{c["ink"]}" font-family="{FONT_STACK}" font-size="12" font-weight="700">{html.escape(ledger_title)}</text>',
            f'    <text x="1140" y="55" text-anchor="end" fill="{c["ink_muted"]}" font-family="{MONO_STACK}" font-size="11">{html.escape(date_str)} UTC</text>',
            f'    <line x1="758" y1="70" x2="1160" y2="70" stroke="{c["border"]}" stroke-width="1"/>',
            # 2x2 KPI crosshairs
            f'    <line x1="959" y1="70" x2="959" y2="226" stroke="{c["border"]}" stroke-width="1"/>',
            f'    <line x1="758" y1="148" x2="1160" y2="148" stroke="{c["border"]}" stroke-width="1"/>',
            # Top-left: External PRs Merged
            f'    <text x="778" y="114" fill="{c["accent"]}" font-family="{MONO_STACK}" font-size="30" font-weight="700">{total}</text>',
            f'    <text x="778" y="135" fill="{c["ink_sec"]}" font-family="{FONT_STACK}" font-size="11.5">{html.escape(kpi_total_label)}</text>',
            # Top-right: lancedb/lancedb
            f'    <text x="979" y="114" fill="{c["ink"]}" font-family="{MONO_STACK}" font-size="30" font-weight="700">{lancedb}</text>',
            f'    <text x="979" y="135" fill="{c["ink_sec"]}" font-family="{MONO_STACK}" font-size="11.5">lancedb/lancedb</text>',
            # Bottom-left: steipete/CodexBar
            f'    <text x="778" y="192" fill="{c["accent_alt"]}" font-family="{MONO_STACK}" font-size="30" font-weight="700">{codexbar}</text>',
            f'    <text x="778" y="213" fill="{c["ink_sec"]}" font-family="{MONO_STACK}" font-size="11.5">steipete/CodexBar</text>',
            # Bottom-right: jackwener/OpenCLI
            f'    <text x="979" y="192" fill="{c["ink"]}" font-family="{MONO_STACK}" font-size="30" font-weight="700">{opencli}</text>',
            f'    <text x="979" y="213" fill="{c["ink_sec"]}" font-family="{MONO_STACK}" font-size="11.5">jackwener/OpenCLI</text>',
            # Ledger footer
            f'    <line x1="758" y1="226" x2="1160" y2="226" stroke="{c["border"]}" stroke-width="1"/>',
            f'    <text x="778" y="252" fill="{c["ink_muted"]}" font-family="{MONO_STACK}" font-size="11">{html.escape(footer_ledger)}</text>',
            "  </g>",
            f'  <rect x="0.5" y="0.5" width="1199" height="299" rx="8" fill="none" stroke="{c["border"]}" stroke-width="1"/>',
            "</svg>",
        ]
    ) + "\n"


def render_upstream_svg(stats: dict[str, Any], *, theme: str, lang: str) -> str:
    """Render Swiss tabular upstream OSS contribution dashboard (840x430)."""
    c = THEMES[theme]
    width, height = 840, 430
    total = stats["total_merged"]
    total_open = stats["total_open"]
    n_repos = stats["repo_count"]
    lancedb = stats["lancedb_merged"]
    codexbar = stats.get("codexbar_merged", 0)
    date_str = stats["updated_date"]
    repos = stats["upstream_repos"]
    monthly = list(stats.get("monthly_merged", []))[-6:]

    if lang == "zh":
        aria = f"外部开源贡献账本：{n_repos} 个仓库共 {total} 个已合并 PR（LanceDB {lancedb}, CodexBar {codexbar}）"
        title = "外部开源贡献账本"
        synced = f"同步于 {date_str} UTC"
        kpis = [
            (str(total), "外部已合并 PR", c["accent"]),
            (str(lancedb), "LanceDB 已合并", c["ink"]),
            (str(codexbar), "CodexBar 已合并", c["accent_alt"]),
            (str(total_open), f"进行中（{n_repos} 仓库）", c["ink"]),
        ]
        dist_title = "按仓库分布"
        dist_sub = "合并数"
        vel_title = "月度合并速度"
        other_fmt = "其余 {n} 个仓库"
        footer_left = "数据来源：GitHub Search API（排除个人、雇主与课程仓库），每日自动同步。"
    else:
        aria = f"Upstream open-source ledger: {total} merged PRs across {n_repos} repos (LanceDB {lancedb}, CodexBar {codexbar})"
        title = "Upstream Open-Source Ledger"
        synced = f"Synced {date_str} UTC"
        kpis = [
            (str(total), "External PRs Merged", c["accent"]),
            (str(lancedb), "LanceDB Merged", c["ink"]),
            (str(codexbar), "CodexBar Merged", c["accent_alt"]),
            (str(total_open), f"Open ({n_repos} Repos)", c["ink"]),
        ]
        dist_title = "Distribution by Repository"
        dist_sub = "Merged PRs"
        vel_title = "Monthly Merge Velocity"
        other_fmt = "Other ({n} repos)"
        footer_left = "Source: GitHub Search API (personal, employer & coursework repos excluded). Auto-synced daily."

    clip_id = f"upstream-clip-{theme}-{lang}"
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{html.escape(aria, quote=True)}">',
        "  <defs>",
        f'    <clipPath id="{clip_id}"><rect x="0" y="0" width="{width}" height="{height}" rx="8"/></clipPath>',
        "  </defs>",
        f'  <g clip-path="url(#{clip_id})">',
        f'    <rect x="0" y="0" width="{width}" height="{height}" fill="{c["bg"]}"/>',
        f'    <rect x="0" y="0" width="{width}" height="2" fill="{c["accent"]}"/>',
        # Header
        f'    <text x="28" y="38" fill="{c["ink"]}" font-family="{FONT_STACK}" font-size="18" font-weight="700">{html.escape(title)}</text>',
        f'    <text x="812" y="37" text-anchor="end" fill="{c["ink_muted"]}" font-family="{MONO_STACK}" font-size="11.5">{html.escape(synced)}</text>',
        f'    <line x1="0" y1="54" x2="{width}" y2="54" stroke="{c["border"]}" stroke-width="1"/>',
        # 4-column KPI strip
        f'    <line x1="224" y1="54" x2="224" y2="128" stroke="{c["border"]}" stroke-width="1"/>',
        f'    <line x1="420" y1="54" x2="420" y2="128" stroke="{c["border"]}" stroke-width="1"/>',
        f'    <line x1="616" y1="54" x2="616" y2="128" stroke="{c["border"]}" stroke-width="1"/>',
    ]

    kpi_xs = [28, 244, 440, 636]
    for (val, lbl, col), kx in zip(kpis, kpi_xs):
        lines.extend(
            [
                f'    <text x="{kx}" y="94" fill="{col}" font-family="{MONO_STACK}" font-size="28" font-weight="700">{html.escape(val)}</text>',
                f'    <text x="{kx}" y="114" fill="{c["ink_sec"]}" font-family="{FONT_STACK}" font-size="11.5">{html.escape(lbl)}</text>',
            ]
        )

    lines.extend(
        [
            f'    <line x1="0" y1="128" x2="{width}" y2="128" stroke="{c["border"]}" stroke-width="1"/>',
            # Split divider
            f'    <line x1="496" y1="128" x2="496" y2="392" stroke="{c["border"]}" stroke-width="1"/>',
            # Left panel header
            f'    <text x="28" y="156" fill="{c["ink"]}" font-family="{FONT_STACK}" font-size="12.5" font-weight="700">{html.escape(dist_title)}</text>',
            f'    <text x="474" y="156" text-anchor="end" fill="{c["ink_muted"]}" font-family="{MONO_STACK}" font-size="11">{html.escape(dist_sub)}</text>',
        ]
    )

    # Left panel: top 7 repos + aggregated remainder
    display_rows: list[tuple[str, int, str]] = []
    top_slice = repos[:7]
    for idx, r in enumerate(top_slice):
        if idx == 0:
            bar_color = c["accent"]
        elif idx in (1, 2):
            bar_color = c["accent_alt"]
        else:
            bar_color = c["bar_neutral"]
        display_rows.append((_truncate_label(r["label"], 18), int(r["merged_prs"]), bar_color))

    if len(repos) > 7:
        rest_count = sum(int(r["merged_prs"]) for r in repos[7:])
        rest_n = len(repos) - 7
        display_rows.append((other_fmt.format(n=rest_n), rest_count, c["bar_neutral"]))

    max_row_val = max((val for _, val, _ in display_rows), default=1)
    y0 = 178
    pitch = 26
    track_x = 174
    track_w = 248
    for idx, (label, val, fill_c) in enumerate(display_rows):
        ry = y0 + idx * pitch
        bw = max(4.0, (val / max_row_val) * track_w) if val > 0 else 0.0
        val_color = c["accent"] if idx == 0 else c["ink"]
        lines.extend(
            [
                f'    <text x="28" y="{ry + 11}" fill="{c["ink"]}" font-family="{MONO_STACK}" font-size="11.5">{html.escape(label)}</text>',
                f'    <rect x="{track_x}" y="{ry}" width="{track_w}" height="13" rx="2" fill="{c["track"]}"/>',
                f'    <rect x="{track_x}" y="{ry}" width="{bw:.2f}" height="13" rx="2" fill="{fill_c}"/>',
                f'    <text x="474" y="{ry + 11}" text-anchor="end" fill="{val_color}" font-family="{MONO_STACK}" font-size="11.5" font-weight="700">{val}</text>',
            ]
        )

    # Right panel: Monthly Merge Velocity (last 6 months)
    lines.append(
        f'    <text x="520" y="156" fill="{c["ink"]}" font-family="{FONT_STACK}" font-size="12.5" font-weight="700">{html.escape(vel_title)}</text>'
    )
    if monthly:
        peak_item = max(monthly, key=lambda m: m["count"])
        peak_val = max(1, int(peak_item["count"]))
        peak_note = (
            f"峰值：{peak_item['month'][2:]} ({peak_val})"
            if lang == "zh"
            else f"Peak: {peak_item['month'][2:]} ({peak_val})"
        )
        lines.append(
            f'    <text x="812" y="156" text-anchor="end" fill="{c["accent"]}" font-family="{MONO_STACK}" font-size="11" font-weight="600">{html.escape(peak_note)}</text>'
        )

        # Horizontal faint guide rules
        baseline_y = 346
        max_bh = 138
        for frac in (0.5, 1.0):
            gy = baseline_y - frac * max_bh
            lines.append(
                f'    <line x1="520" y1="{gy:.1f}" x2="812" y2="{gy:.1f}" stroke="{c["border"]}" stroke-width="1" stroke-dasharray="2 4"/>'
            )
        lines.append(
            f'    <line x1="520" y1="{baseline_y}" x2="812" y2="{baseline_y}" stroke="{c["ink_muted"]}" stroke-width="1"/>'
        )

        plot_w = 292.0
        slot_w = plot_w / len(monthly)
        bar_w = min(34.0, slot_w * 0.62)
        for m_idx, item in enumerate(monthly):
            cnt = int(item["count"])
            cx = 520.0 + (m_idx + 0.5) * slot_w
            bx = cx - bar_w / 2.0
            bh = max(4.0, (cnt / peak_val) * max_bh) if cnt > 0 else 0.0
            by = baseline_y - bh
            if cnt == peak_val:
                m_color = c["accent"]
                t_color = c["accent"]
            elif cnt >= peak_val * 0.2:
                m_color = c["accent_alt"]
                t_color = c["ink"]
            else:
                m_color = c["bar_neutral"]
                t_color = c["ink_sec"]
            short_month = item["month"][2:] if len(item["month"]) == 7 else item["month"]
            lines.extend(
                [
                    f'    <rect x="{bx:.2f}" y="{by:.2f}" width="{bar_w:.2f}" height="{bh:.2f}" rx="2" fill="{m_color}"/>',
                    f'    <text x="{cx:.2f}" y="{by - 7:.2f}" text-anchor="middle" fill="{t_color}" font-family="{MONO_STACK}" font-size="11" font-weight="700">{cnt}</text>',
                    f'    <text x="{cx:.2f}" y="{baseline_y + 18}" text-anchor="middle" fill="{c["ink_muted"]}" font-family="{MONO_STACK}" font-size="10.5">{html.escape(short_month)}</text>',
                ]
            )

    # Footer
    lines.extend(
        [
            f'    <line x1="0" y1="392" x2="{width}" y2="392" stroke="{c["border"]}" stroke-width="1"/>',
            f'    <text x="28" y="414" fill="{c["ink_muted"]}" font-family="{FONT_STACK}" font-size="10.5">{html.escape(footer_left)}</text>',
            f'    <text x="812" y="414" text-anchor="end" fill="{c["ink_muted"]}" font-family="{MONO_STACK}" font-size="10.5">data/profile-stats.json</text>',
            "  </g>",
            f'  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="8" fill="none" stroke="{c["border"]}" stroke-width="1"/>',
            "</svg>",
        ]
    )
    return "\n".join(lines) + "\n"


def render_thesis_stack_svg(stats: dict[str, Any], *, theme: str, lang: str) -> str:
    """Render 4-layer Swiss architectural schematic (840x356)."""
    c = THEMES[theme]
    width, height = 840, 356
    lancedb = stats["lancedb_merged"]
    codexbar = stats.get("codexbar_merged", 0)
    opencli = stats.get("opencli_merged", 0)
    orca = stats.get("orca_merged", 0)
    memfw_rel = stats["memfw_release"]
    date_str = stats["updated_date"]

    if lang == "zh":
        aria = "四层系统栈：L1 外部开源基础设施、L2 验证与多 Agent 控制平面、L3 本地优先记忆、L4 端侧推理与硬件机群"
        title = "系统栈与工程重心"
        badge = "2026 架构总览"
        footer_left = "控制不变量：人 > 机制 > 模型"
        footer_right = f"实时数字同步于 {date_str}"
        layers = [
            (
                "L1",
                c["accent"],
                "外部开源基础设施",
                "直达上游主干修复 SDK 契约、配额分类与存储边界",
                [f"lancedb ({lancedb})", f"CodexBar ({codexbar})", f"OpenCLI ({opencli})", f"orca ({orca})"],
            ),
            (
                "L2",
                c["accent_alt"],
                "验证与多 Agent 控制平面",
                "不可逆操作硬拦截、校验器驱动派发与有界修复循环",
                ["safety #1", "FuguNano", "verifier gate"],
            ),
            (
                "L3",
                c["ink"],
                "本地优先个人记忆",
                "逐字日志、6 路径人工审批写入门控、跨 CLI 交接",
                [f"memfw {memfw_rel}", "MCP server", "14 CLIs"],
            ),
            (
                "L4",
                c["ink_muted"],
                "端侧推理与硬件机群",
                "Apple MLX、Tailscale k3s 集群与语音硬件联合交付",
                ["Apple MLX", "whisper.cpp", "k3s / NAS"],
            ),
        ]
    else:
        aria = "4-layer operating stack: L1 Upstream OSS Commons, L2 Verification and Multi-Agent Control, L3 Local-First Memory, L4 On-Device Inference and Edge Fleet"
        title = "Operating Stack & Focus Areas"
        badge = "2026 Architecture"
        footer_left = "Control Invariant: Human > Mechanism > Model"
        footer_right = f"Live counts synced {date_str}"
        layers = [
            (
                "L1",
                c["accent"],
                "Upstream Open-Source Commons",
                "SDK contracts, quota logic & storage bounds",
                [f"lancedb ({lancedb})", f"CodexBar ({codexbar})", f"OpenCLI ({opencli})", f"orca ({orca})"],
            ),
            (
                "L2",
                c["accent_alt"],
                "Verification & Multi-Agent Control",
                "Hard gates on irreversible actions, verifier-routed repair loops",
                ["safety #1", "FuguNano", "verifier gate"],
            ),
            (
                "L3",
                c["ink"],
                "Local-First Personal Memory",
                "Verbatim logs, 6-path human write gate, cross-CLI handoff packs",
                [f"memfw {memfw_rel}", "MCP server", "14 CLIs"],
            ),
            (
                "L4",
                c["ink_muted"],
                "On-Device Inference & Edge Fleet",
                "Apple MLX, Tailscale k3s cluster & JL-chip voice hardware",
                ["Apple MLX", "whisper.cpp", "k3s / NAS"],
            ),
        ]

    clip_id = f"stack-clip-{theme}-{lang}"
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{html.escape(aria, quote=True)}">',
        "  <defs>",
        f'    <clipPath id="{clip_id}"><rect x="0" y="0" width="{width}" height="{height}" rx="8"/></clipPath>',
        "  </defs>",
        f'  <g clip-path="url(#{clip_id})">',
        f'    <rect x="0" y="0" width="{width}" height="{height}" fill="{c["bg"]}"/>',
        f'    <rect x="0" y="0" width="{width}" height="2" fill="{c["accent"]}"/>',
        f'    <text x="28" y="37" fill="{c["ink"]}" font-family="{FONT_STACK}" font-size="17" font-weight="700">{html.escape(title)}</text>',
        f'    <text x="812" y="36" text-anchor="end" fill="{c["ink_muted"]}" font-family="{MONO_STACK}" font-size="11">{html.escape(badge)}</text>',
        f'    <line x1="0" y1="52" x2="{width}" y2="52" stroke="{c["border"]}" stroke-width="1"/>',
    ]

    row_y_start = 66
    row_h = 50
    row_gap = 12
    for idx, (tag, stripe, l_title, l_sub, chips) in enumerate(layers):
        ry = row_y_start + idx * (row_h + row_gap)
        lines.extend(
            [
                f'    <rect x="28" y="{ry}" width="784" height="{row_h}" rx="3" fill="{c["surface"]}" stroke="{c["border"]}" stroke-width="1"/>',
                f'    <rect x="28" y="{ry}" width="3.5" height="{row_h}" fill="{stripe}"/>',
                f'    <text x="56" y="{ry + 30}" text-anchor="middle" fill="{stripe}" font-family="{MONO_STACK}" font-size="12" font-weight="700">{html.escape(tag)}</text>',
                f'    <line x1="82" y1="{ry + 8}" x2="82" y2="{ry + row_h - 8}" stroke="{c["border"]}" stroke-width="1"/>',
                f'    <text x="98" y="{ry + 22}" fill="{c["ink"]}" font-family="{FONT_STACK}" font-size="12.5" font-weight="700">{html.escape(l_title)}</text>',
                f'    <text x="98" y="{ry + 39}" fill="{c["ink_sec"]}" font-family="{FONT_STACK}" font-size="10.8">{html.escape(l_sub)}</text>',
            ]
        )

        # Render chips right-aligned inside x=436..798
        cursor_x = 798
        chip_y = ry + 13
        for chip in reversed(chips):
            cw = _estimate_chip_width(chip)
            cx = cursor_x - cw
            lines.extend(
                [
                    f'    <rect x="{cx}" y="{chip_y}" width="{cw}" height="24" rx="2" fill="{c["bg"]}" stroke="{c["border"]}" stroke-width="1"/>',
                    f'    <text x="{cx + cw / 2.0:.1f}" y="{chip_y + 15.5}" text-anchor="middle" fill="{c["ink"]}" font-family="{MONO_STACK}" font-size="10.5">{html.escape(chip)}</text>',
                ]
            )
            cursor_x = cx - 6

    lines.extend(
        [
            f'    <line x1="0" y1="318" x2="{width}" y2="318" stroke="{c["border"]}" stroke-width="1"/>',
            f'    <text x="28" y="340" fill="{c["ink_sec"]}" font-family="{MONO_STACK}" font-size="11.5" font-weight="600">{html.escape(footer_left)}</text>',
            f'    <text x="812" y="340" text-anchor="end" fill="{c["ink_muted"]}" font-family="{MONO_STACK}" font-size="10.5">{html.escape(footer_right)}</text>',
            "  </g>",
            f'  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="8" fill="none" stroke="{c["border"]}" stroke-width="1"/>',
            "</svg>",
        ]
    )
    return "\n".join(lines) + "\n"


def render_badges_block(stats: dict[str, Any], *, lang: str) -> str:
    """Render compact single-row live open-source badges aligned to the archival palette."""
    total = stats["total_merged"]
    repos = stats["repo_count"]
    lancedb = stats["lancedb_merged"]
    codexbar = stats.get("codexbar_merged", 0)
    memfw_tag = urllib.parse.quote(stats["memfw_release"], safe=".")

    if lang == "zh":
        pr_alt = f"在 {repos} 个外部开源仓库已合并 {total} 个上游 PR"
        ldb_alt = f"在 LanceDB 已合并 {lancedb} 个 PR"
        cb_alt = f"在 CodexBar 已合并 {codexbar} 个 PR"
        memfw_alt = f"memfw 最新发布 {stats['memfw_release']}"
    else:
        pr_alt = f"{total} merged upstream pull requests across {repos} external repos"
        ldb_alt = f"{lancedb} merged PRs in LanceDB"
        cb_alt = f"{codexbar} merged PRs in CodexBar"
        memfw_alt = f"memfw latest release {stats['memfw_release']}"

    return "\n".join(
        [
            f'<a href="docs/upstream-contributions.md"><img src="https://img.shields.io/badge/Upstream_PRs-{total}_merged-C83E2B?style=flat-square&logo=github" alt="{html.escape(pr_alt, quote=True)}"></a>',
            f'<a href="https://github.com/lancedb/lancedb/pulls?q=is%3Apr+author%3ALeoLin990405+is%3Amerged"><img src="https://img.shields.io/badge/LanceDB-{lancedb}_merged-111317?style=flat-square" alt="{html.escape(ldb_alt, quote=True)}"></a>',
            f'<a href="https://github.com/steipete/CodexBar/pulls?q=is%3Apr+author%3ALeoLin990405+is%3Amerged"><img src="https://img.shields.io/badge/CodexBar-{codexbar}_merged-1D4ED8?style=flat-square" alt="{html.escape(cb_alt, quote=True)}"></a>',
            f'<a href="https://github.com/LeoLin990405/memfw/releases/latest"><img src="https://img.shields.io/badge/memfw-{memfw_tag}-4B5563?style=flat-square" alt="{html.escape(memfw_alt, quote=True)}"></a>',
        ]
    )


def render_projects_block(stats: dict[str, Any], *, lang: str) -> str:
    """Render live-starred featured repository index table."""
    header = "| 仓库 | Stars | 说明 |" if lang == "zh" else "| Repository | Stars | What it is |"
    lines = [header, "|---|---:|---|"]
    for proj in stats["featured_projects"]:
        stars = format_stars(proj["stars"])
        tag = f" (`{proj['release']}`)" if proj.get("release") else ""
        desc = proj["desc_zh"] if lang == "zh" else proj["desc_en"]
        lines.append(
            f"| **[{proj['name']}](https://github.com/{proj['repo']})**{tag} | {stars} | {desc} |"
        )
    return "\n".join(lines)


def _format_repo_table(
    repos: list[dict[str, Any]], *, lang: str, total: int | None = None, date_str: str = ""
) -> list[str]:
    table_head = (
        "| 仓库 | 已合并贡献重点 | Stars | 已合并 PR |"
        if lang == "zh"
        else "| Repository | Focus of merged contributions | Stars | Merged PRs |"
    )
    rows = [table_head, "|---|---|---:|---:|"]
    for r in repos:
        focus = r["focus_zh"] if lang == "zh" else r["focus_en"]
        rows.append(
            f"| [{r['repo']}](https://github.com/{r['repo']}) | {focus} | {format_stars(r['stars'])} | **{r['merged_prs']}** |"
        )
    if total is not None:
        if lang == "zh":
            rows.append(f"| **合计（{len(repos)} 个外部仓库）** | **自动同步于 `{date_str}`** | - | **{total}** |")
        else:
            rows.append(f"| **Total ({len(repos)} external repos)** | **Auto-synced `{date_str}`** | - | **{total}** |")
    return rows


def render_readme_upstream_block(stats: dict[str, Any], *, lang: str) -> str:
    """Render Upstream OSS Dashboard SVG + Top 6 table + collapsible full repo list."""
    total = stats["total_merged"]
    total_open = stats["total_open"]
    n_repos = stats["repo_count"]
    date_str = stats["updated_date"]
    repos = stats["upstream_repos"]
    summary_inline = ", ".join(f"{r['label']} {r['merged_prs']}" for r in repos[:5])

    if lang == "zh":
        intro = (
            f"合进**外部开源仓库**的 pull request（排除个人、雇主与课程仓库）。"
            f"聚焦 **SDK 开发者体验（DX）、跨语言接口一致性与数据正确性边界**（`limit(0)`、schema 契约、静默丢列等），"
            f"用 DA 的口径严谨度与 PM 的用户视角直接进上游源码闭环问题。"
            f"由 GitHub Actions 每日自动同步：当前 **{n_repos} 个外部仓库共 {total} 个已合并 PR**，"
            f"另有 **{total_open} 个开放中 PR**（同步于 `{date_str} UTC`）。"
        )
        dark_src = "./assets/upstream-prs-dark-zh.svg"
        light_src = "./assets/upstream-prs-light-zh.svg"
        alt = f"外部开源贡献实时仪表盘（{n_repos} 个仓库共 {total} 个，更新于 {date_str}：{summary_inline} 等）"
        caption = (
            "*图表与下表由 [`.github/workflows/update-profile-stats.yml`](.github/workflows/update-profile-stats.yml) "
            "每日同源生成；原始数据见 [`data/profile-stats.json`](data/profile-stats.json)，"
            "逐 PR 高亮见 [`docs/upstream-contributions.md`](docs/upstream-contributions.md)。*"
        )
        top_title = "### 核心贡献仓库（Top 6）"
        details_summary = f"展开查看全部 {n_repos} 个外部仓库明细（共 {total} 个已合并 PR）"
    else:
        intro = (
            f"Merged pull requests in **external open-source repositories** (excluding personal, "
            f"employer, and coursework repos): focused on **SDK developer experience (DX), "
            f"cross-language API consistency, and data-correctness boundaries** (`limit(0)`, schema contracts, silent column drops), "
            f"closing product & data gaps straight inside upstream source. Auto-synced daily via GitHub Actions: "
            f"**{total} merged PRs** across **{n_repos} external repositories**, plus "
            f"**{total_open} open** (`{date_str} UTC`)."
        )
        dark_src = "./assets/upstream-prs-dark.svg"
        light_src = "./assets/upstream-prs-light.svg"
        alt = f"Live upstream OSS contribution ledger ({total} merged across {n_repos} repos as of {date_str}: {summary_inline}, ...)"
        caption = (
            "*Dashboard and tables below are auto-synced daily by [`.github/workflows/update-profile-stats.yml`](.github/workflows/update-profile-stats.yml); "
            "raw snapshot in [`data/profile-stats.json`](data/profile-stats.json), per-PR highlights in [`docs/upstream-contributions.md`](docs/upstream-contributions.md).*"
        )
        top_title = "### Core Repositories (Top 6)"
        details_summary = f"View all {n_repos} external repositories ({total} merged PRs)"

    top_rows = _format_repo_table(repos[:6], lang=lang)
    parts = [
        intro,
        "",
        '<div align="center">',
        "",
        "<picture>",
        f'  <source media="(prefers-color-scheme: dark)" srcset="{dark_src}" />',
        f'  <source media="(prefers-color-scheme: light)" srcset="{light_src}" />',
        f'  <img width="840" alt="{html.escape(alt, quote=True)}" src="{light_src}" />',
        "</picture>",
        "",
        caption,
        "",
        "</div>",
        "",
        top_title,
        "",
        *top_rows,
    ]

    if len(repos) > 6:
        full_rows = _format_repo_table(repos, lang=lang, total=total, date_str=date_str)
        parts.extend(
            [
                "",
                "<details>",
                f"<summary>{html.escape(details_summary)}</summary>",
                "",
                *full_rows,
                "",
                "</details>",
            ]
        )

    return "\n".join(parts)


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
        f'  <img width="840" alt="{html.escape(alt, quote=True)}" src="../assets/upstream-prs-light.svg" />',
        "</picture>",
        "",
        "</div>",
        "",
        "| Repository | Stars | Merged | Highlights |",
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
        root / "docs" / "assets" / "banner.svg",
        root / "docs" / "assets" / "banner-zh.svg",
        root / "docs" / "assets" / "banner-light.svg",
        root / "docs" / "assets" / "banner-dark.svg",
        root / "docs" / "assets" / "banner-light-zh.svg",
        root / "docs" / "assets" / "banner-dark-zh.svg",
        root / "assets" / "thesis-stack-light.svg",
        root / "assets" / "thesis-stack-dark.svg",
        root / "assets" / "thesis-stack-light-zh.svg",
        root / "assets" / "thesis-stack-dark-zh.svg",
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
    parser = argparse.ArgumentParser(description="Update dynamic GitHub profile stats and 14 SVGs.")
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

    banner_dark_en = render_banner_svg(stats, theme="dark", lang="en")
    banner_light_en = render_banner_svg(stats, theme="light", lang="en")
    banner_dark_zh = render_banner_svg(stats, theme="dark", lang="zh")
    banner_light_zh = render_banner_svg(stats, theme="light", lang="zh")

    write_lf(root / "docs" / "assets" / "banner-dark.svg", banner_dark_en)
    write_lf(root / "docs" / "assets" / "banner-light.svg", banner_light_en)
    write_lf(root / "docs" / "assets" / "banner-dark-zh.svg", banner_dark_zh)
    write_lf(root / "docs" / "assets" / "banner-light-zh.svg", banner_light_zh)
    # Legacy compat paths
    write_lf(root / "docs" / "assets" / "banner.svg", banner_dark_en)
    write_lf(root / "docs" / "assets" / "banner-zh.svg", banner_dark_zh)

    for rel_path, theme, lang in [
        ("assets/thesis-stack-light.svg", "light", "en"),
        ("assets/thesis-stack-dark.svg", "dark", "en"),
        ("assets/thesis-stack-light-zh.svg", "light", "zh"),
        ("assets/thesis-stack-dark-zh.svg", "dark", "zh"),
    ]:
        write_lf(root / rel_path, render_thesis_stack_svg(stats, theme=theme, lang=lang))

    for rel_path, theme, lang in [
        ("assets/upstream-prs-light.svg", "light", "en"),
        ("assets/upstream-prs-dark.svg", "dark", "en"),
        ("assets/upstream-prs-light-zh.svg", "light", "zh"),
        ("assets/upstream-prs-dark-zh.svg", "dark", "zh"),
    ]:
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
        f"Updated profile stats & 14 SVGs: {stats['total_merged']} merged PRs across "
        f"{stats['repo_count']} repos ({stats['total_open']} open), "
        f"LanceDB {stats['lancedb_merged']}, CodexBar {stats['codexbar_merged']}, "
        f"memfw {stats['memfw_release']}."
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
