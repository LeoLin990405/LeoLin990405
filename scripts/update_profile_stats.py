#!/usr/bin/env python3
"""Sync live GitHub contribution stats, 10 dynamic SVGs, and README sections.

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
MONO_STACK = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"

THEMES: dict[str, dict[str, str]] = {
    "light": {
        "bg": "#ffffff",
        "card_bg": "#f8fafc",
        "card_border": "#e2e8f0",
        "title": "#0f172a",
        "subtitle": "#475569",
        "muted": "#64748b",
        "divider": "#e2e8f0",
        "label": "#1e293b",
        "track": "#eef2f7",
        "bar_top": "#F97316",
        "bar_mid": "#6366F1",
        "bar": "#8B85FF",
        "count_top": "#c2410c",
        "count_mid": "#4338ca",
        "count": "#4f46e5",
        "vel_bar": "#0EA5E9",
        "vel_bar_peak": "#F97316",
        "chip_bg": "#ffffff",
    },
    "dark": {
        "bg": "#0d1117",
        "card_bg": "#161b22",
        "card_border": "#30363d",
        "title": "#f1f5f9",
        "subtitle": "#94a3b8",
        "muted": "#8b949e",
        "divider": "#21262d",
        "label": "#e2e8f0",
        "track": "#21262d",
        "bar_top": "#FB923C",
        "bar_mid": "#818CF8",
        "bar": "#7C75F5",
        "count_top": "#fdba74",
        "count_mid": "#c7d2fe",
        "count": "#a5b4fc",
        "vel_bar": "#38BDF8",
        "vel_bar_peak": "#FB923C",
        "chip_bg": "#0d1117",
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
        "schema_version": 2,
        "username": username,
        "updated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "updated_date": now.strftime("%Y-%m-%d"),
        "total_merged": sum(r["merged_prs"] for r in repo_entries),
        "total_open": open_count,
        "repo_count": len(repo_entries),
        "lancedb_merged": lancedb_entry["merged_prs"] if lancedb_entry else 0,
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
    return f"{stars:,}" if stars is not None else "—"


def render_banner_svg(stats: dict[str, Any], *, lang: str) -> str:
    """Render dynamic EN or ZH hero banner (1200x300) with live KPI pills & telemetry card."""
    total = stats["total_merged"]
    repos = stats["repo_count"]
    lancedb = stats["lancedb_merged"]
    memfw_rel = stats["memfw_release"]
    date_str = stats["updated_date"]

    if lang == "zh":
        aria = f"林中玥 Leo Lin — AI 与数据产品构建者（PM + DA）：直达生产源码 · {total} 个上游 PR 合并"
        avail = "开放全球 / 亚太远程合作 · UTC+8"
        avail_w = 274
        title_main = "林中玥"
        title_sub = "· Leo Lin"
        tagline = "AI 与数据产品构建者 — PM 边界感 · DA 数据严谨度 · 直达生产源码"
        subline = "人 > 机制 > 模型  ·  SDK 开发者体验与数据契约  ·  本地优先 MCP"
        pills = [
            (f"{total} 外部 PR 合并", "#38BDF8", "#0EA5E9", 168),
            (f"{lancedb} LanceDB PR", "#FB923C", "#F97316", 164),
            (f"memfw {memfw_rel}", "#A5B4FC", "#6366F1", 150),
            ("#1 安全挑战提名", "#34D399", "#10B981", 156),
        ]
        term_lines = [
            ("ORDER ", "人 > 机制 > 模型", "#94A3B8", "#F8FAFC"),
            ("01 MEM", f"memfw ({memfw_rel}) · MCP", "#34D399", "#E2E8F0"),
            ("02 VER", "FuguNano · 安全挑战 #1", "#A5B4FC", "#E2E8F0"),
            ("03 OSS", f"{total} 合并 / {repos} 外部仓库", "#FDBA74", "#E2E8F0"),
            ("04 LAB", "MLX · k3s · 杰理语音硬件", "#7DD3FC", "#E2E8F0"),
        ]
        footer_sync = f"synced {date_str} UTC · GitHub Actions"
    else:
        aria = f"Leo Lin — AI & Data Product Builder (PM + DA), shipping into production code · {total} upstream PRs"
        avail = "OPEN TO GLOBAL / APAC REMOTE · UTC+8"
        avail_w = 326
        title_main = "Leo Lin"
        title_sub = "· 林中玥"
        tagline = "AI & Data Product Builder — PM judgment, DA rigor, production code"
        subline = "human > mechanism > model  ·  DX & data contracts  ·  local-first MCP"
        pills = [
            (f"{total} External PRs", "#38BDF8", "#0EA5E9", 168),
            (f"{lancedb} LanceDB PRs", "#FB923C", "#F97316", 166),
            (f"memfw {memfw_rel}", "#A5B4FC", "#6366F1", 150),
            ("#1 Drawerrr Safety", "#34D399", "#10B981", 174),
        ]
        term_lines = [
            ("ORDER ", "human > mechanism > model", "#94A3B8", "#F8FAFC"),
            ("01 MEM", f"memfw ({memfw_rel}) · MCP", "#34D399", "#E2E8F0"),
            ("02 VER", "FuguNano · Safety #1", "#A5B4FC", "#E2E8F0"),
            ("03 OSS", f"{total} merged / {repos} repos", "#FDBA74", "#E2E8F0"),
            ("04 LAB", "MLX · k3s · JL-chip edge", "#7DD3FC", "#E2E8F0"),
        ]
        footer_sync = f"synced {date_str} UTC · GitHub Actions"

    pill_nodes = []
    px = 56
    for text, fg, accent, pw in pills:
        pill_nodes.append(
            f'<rect x="{px}" y="220" width="{pw}" height="34" rx="10" fill="#0F172A" stroke="#283548"/>'
            f'<rect x="{px + 1}" y="228" width="3" height="18" rx="1.5" fill="{accent}"/>'
            f'<text x="{px + 14}" y="242" fill="{fg}" font-family="{FONT_STACK}" '
            f'font-size="13" font-weight="600">{html.escape(text)}</text>'
        )
        px += pw + 12

    term_nodes = []
    ty = 118
    for tag, val, tc, vc in term_lines:
        term_nodes.append(
            f'<text x="18" y="{ty}" font-family="{MONO_STACK}" font-size="11.5" fill="{tc}">{html.escape(tag)}</text>'
            f'<text x="72" y="{ty}" font-family="{FONT_STACK}" font-size="12" font-weight="500" fill="{vc}">{html.escape(val)}</text>'
        )
        ty += 24

    return "\n".join(
        [
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg width="1200" height="300" viewBox="0 0 1200 300" fill="none" '
            f'xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{html.escape(aria, quote=True)}">',
            "  <defs>",
            '    <linearGradient id="bg" x1="0" y1="0" x2="1200" y2="300" gradientUnits="userSpaceOnUse">',
            '      <stop stop-color="#090E1A"/><stop offset="1" stop-color="#111A2E"/>',
            "    </linearGradient>",
            '    <linearGradient id="accent" x1="56" y1="0" x2="720" y2="0" gradientUnits="userSpaceOnUse">',
            '      <stop stop-color="#38BDF8"/><stop offset="0.55" stop-color="#818CF8"/><stop offset="1" stop-color="#FB923C"/>',
            "    </linearGradient>",
            '    <radialGradient id="g1" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(1060 30) rotate(130) scale(340)">',
            '      <stop stop-color="#6366F1" stop-opacity="0.34"/><stop offset="1" stop-color="#6366F1" stop-opacity="0"/>',
            "    </radialGradient>",
            '    <radialGradient id="g2" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(160 270) rotate(-35) scale(320)">',
            '      <stop stop-color="#0EA5E9" stop-opacity="0.22"/><stop offset="1" stop-color="#0EA5E9" stop-opacity="0"/>',
            "    </radialGradient>",
            "    <style>",
            "      @keyframes pulseDot { 0%, 100% { opacity: 1; } 50% { opacity: 0.35; } }",
            "      .pulse-dot { animation: pulseDot 2.4s ease-in-out infinite; }",
            "      @media (prefers-reduced-motion: reduce) { .pulse-dot { animation: none; } }",
            "    </style>",
            "  </defs>",
            '  <rect width="1200" height="300" rx="22" fill="url(#bg)"/>',
            '  <rect width="1200" height="300" rx="22" fill="url(#g1)"/>',
            '  <rect width="1200" height="300" rx="22" fill="url(#g2)"/>',
            '  <rect x="0.5" y="0.5" width="1199" height="299" rx="21.5" stroke="#1E293B"/>',
            '  <path d="M0 248 C 260 202, 480 286, 790 236 S 1060 198, 1200 228" stroke="url(#accent)" stroke-opacity="0.25" stroke-width="1.5"/>',
            f'  <rect x="56" y="34" width="{avail_w}" height="28" rx="14" fill="#0F1F1C" stroke="#14532D"/>',
            '  <circle class="pulse-dot" cx="74" cy="48" r="4" fill="#10B981"/>',
            f'  <text x="86" y="52.5" font-family="{MONO_STACK}" font-size="11.5" font-weight="600" fill="#6EE7B7">{html.escape(avail)}</text>',
            f'  <text x="56" y="114" font-family="{FONT_STACK}" font-size="52" font-weight="700" fill="#F8FAFC" letter-spacing="-1">{html.escape(title_main)}<tspan font-size="32" font-weight="500" fill="#94A3B8" dx="14">{html.escape(title_sub)}</tspan></text>',
            f'  <text x="56" y="156" font-family="{FONT_STACK}" font-size="18" font-weight="500" fill="#E2E8F0">{html.escape(tagline)}</text>',
            f'  <text x="56" y="186" font-family="{MONO_STACK}" font-size="13" fill="#94A3B8">{html.escape(subline)}</text>',
            "  " + "\n  ".join(pill_nodes),
            '  <g transform="translate(812 36)">',
            '    <rect x="0" y="0" width="332" height="228" rx="16" fill="#0B1120" stroke="#283548"/>',
            '    <circle cx="20" cy="20" r="4.5" fill="#F87171"/><circle cx="36" cy="20" r="4.5" fill="#FBBF24"/><circle cx="52" cy="20" r="4.5" fill="#34D399"/>',
            f'    <text x="314" y="24" text-anchor="end" font-family="{MONO_STACK}" font-size="10.5" fill="#64748B">telemetry://live</text>',
            '    <line x1="16" y1="36" x2="316" y2="36" stroke="#1E293B" stroke-width="1"/>',
            f'    <text x="18" y="60" font-family="{MONO_STACK}" font-size="11.5" fill="#64748B">$ control-order --live</text>',
            '    <line x1="18" y1="74" x2="314" y2="74" stroke="#1E293B" stroke-dasharray="3 3" stroke-width="1"/>',
            "    " + "\n    ".join(term_nodes),
            '    <line x1="16" y1="204" x2="316" y2="204" stroke="#1E293B" stroke-width="1"/>',
            f'    <text x="18" y="219" font-family="{MONO_STACK}" font-size="10.5" fill="#64748B">{html.escape(footer_sync)}</text>',
            "  </g>",
            "</svg>",
        ]
    ) + "\n"


def render_thesis_stack_svg(stats: dict[str, Any], *, theme: str, lang: str) -> str:
    """Render dynamic 4-layer architecture stack SVG (840x430) with live proof chips."""
    c = THEMES[theme]
    total = stats["total_merged"]
    lancedb = stats["lancedb_merged"]
    memfw_rel = stats["memfw_release"]
    date_str = stats["updated_date"]
    is_dark = theme == "dark"

    if lang == "zh":
        heading = "四层系统栈：从个人记忆到物理硬件"
        sub = f"控制顺序：人 > 机制 > 模型 · 同步于 {date_str}"
        layers = [
            ("01", "个人记忆与个人数据", "本地优先 · 逐字 Markdown + 哈希链 · 人批准才写入",
             "#10B981", "#059669" if not is_dark else "#34D399", f"memfw {memfw_rel}", "MCP · 14 CLIs"),
            ("02", "验证与控制平面", "模型只提议 · 确定性规则拦截不可逆动作 · 验证器闭环修复",
             "#6366F1", "#4F46E5" if not is_dark else "#818CF8", "安全挑战 #1", "FuguNano"),
            ("03", "数据引擎与上游开源", "Rust/Python 向量检索契约 · Agent CLI 协议 · k3s 集群调度",
             "#F97316", "#EA580C" if not is_dark else "#FB923C", f"LanceDB {lancedb} PR", f"外部合并 {total}"),
            ("04", "端侧推理与硬件实验室", "苹果 MLX / whisper.cpp 本地推理 · Tailscale 多机 lab · 语音硬件",
             "#0EA5E9", "#0284C7" if not is_dark else "#38BDF8", "MLX · whisper.cpp", "杰理语音耳夹"),
        ]
    else:
        heading = "4-Layer Stack: From Personal Memory to Edge Hardware"
        sub = f"Control order: human > mechanism > model · synced {date_str}"
        layers = [
            ("01", "Personal Memory & Data", "local-first · verbatim Markdown + hash-linked log · human write gate",
             "#10B981", "#059669" if not is_dark else "#34D399", f"memfw {memfw_rel}", "MCP · 14 CLIs"),
            ("02", "Verification & Control Plane", "model proposes · hard gate blocks irreversible writes · bounded repair",
             "#6366F1", "#4F46E5" if not is_dark else "#818CF8", "Safety #1", "FuguNano"),
            ("03", "Data & Upstream Open Source", "Rust/Python vector search · agent CLI adapters · k3s orchestration",
             "#F97316", "#EA580C" if not is_dark else "#FB923C", f"LanceDB {lancedb} PRs", f"{total} OSS PRs"),
            ("04", "On-Device Inference & Edge Lab", "Apple MLX / whisper.cpp · Tailscale multi-GPU + k3s · voice hardware",
             "#0EA5E9", "#0284C7" if not is_dark else "#38BDF8", "MLX · whisper.cpp", "JL-chip Voice"),
        ]

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="430" viewBox="0 0 840 430" role="img">',
        f"<title>{html.escape(heading)} — {html.escape(sub)}</title>",
        "<defs>",
        '  <linearGradient id="spineGrad" x1="0" y1="88" x2="0" y2="388" gradientUnits="userSpaceOnUse">',
        '    <stop offset="0%" stop-color="#10B981"/><stop offset="35%" stop-color="#6366F1"/>',
        '    <stop offset="70%" stop-color="#F97316"/><stop offset="100%" stop-color="#0EA5E9"/>',
        "  </linearGradient>",
        "</defs>",
        f'<rect width="840" height="430" rx="16" fill="{c["bg"]}" stroke="{c["card_border"]}"/>',
        f'<text x="28" y="34" fill="{c["title"]}" font-family="{FONT_STACK}" font-size="17" font-weight="700">{html.escape(heading)}</text>',
        f'<text x="28" y="56" fill="{c["subtitle"]}" font-family="{FONT_STACK}" font-size="12.5">{html.escape(sub)}</text>',
        f'<line x1="28" y1="68" x2="812" y2="68" stroke="{c["divider"]}" stroke-width="1"/>',
        '<line x1="48" y1="98" x2="48" y2="390" stroke="url(#spineGrad)" stroke-width="2.5" stroke-dasharray="5 4"/>',
    ]

    for idx, (num, title_t, desc_t, accent, fg_chip, chip1, chip2) in enumerate(layers):
        cy = 82 + idx * 86
        node_y = cy + 34
        lines.extend(
            [
                f'<circle cx="48" cy="{node_y}" r="14" fill="{c["bg"]}" stroke="{accent}" stroke-width="2"/>',
                f'<text x="48" y="{node_y + 4}" text-anchor="middle" fill="{fg_chip}" font-family="{MONO_STACK}" font-size="11" font-weight="700">{num}</text>',
                f'<rect x="78" y="{cy}" width="734" height="68" rx="12" fill="{c["card_bg"]}" stroke="{c["card_border"]}"/>',
                f'<rect x="79" y="{cy + 14}" width="4" height="40" rx="2" fill="{accent}"/>',
                f'<text x="98" y="{cy + 28}" fill="{c["title"]}" font-family="{FONT_STACK}" font-size="15.5" font-weight="700">{html.escape(title_t)}</text>',
                f'<text x="98" y="{cy + 50}" fill="{c["subtitle"]}" font-family="{FONT_STACK}" font-size="12.5">{html.escape(desc_t)}</text>',
                # Right proof chips
                f'<rect x="546" y="{cy + 20}" width="122" height="28" rx="8" fill="{c["chip_bg"]}" stroke="{c["card_border"]}"/>',
                f'<text x="607" y="{cy + 38}" text-anchor="middle" fill="{fg_chip}" font-family="{MONO_STACK}" font-size="11.5" font-weight="600">{html.escape(chip1)}</text>',
                f'<rect x="676" y="{cy + 20}" width="122" height="28" rx="8" fill="{c["chip_bg"]}" stroke="{c["card_border"]}"/>',
                f'<text x="737" y="{cy + 38}" text-anchor="middle" fill="{c["label"]}" font-family="{FONT_STACK}" font-size="11.5" font-weight="600">{html.escape(chip2)}</text>',
            ]
        )
        if idx < len(layers) - 1:
            arrow_y = cy + 72
            lines.append(
                f'<polyline points="442,{arrow_y} 446,{arrow_y + 5} 450,{arrow_y}" fill="none" stroke="{c["muted"]}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
            )

    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def render_upstream_svg(stats: dict[str, Any], *, theme: str, lang: str) -> str:
    """Generate a live Upstream OSS Dashboard SVG (KPI cards + bars + monthly velocity)."""
    c = THEMES[theme]
    repos = stats["upstream_repos"]
    total = stats["total_merged"]
    total_open = stats["total_open"]
    n_repos = stats["repo_count"]
    lancedb = stats["lancedb_merged"]
    date_str = stats["updated_date"]
    monthly = stats.get("monthly_merged", [])
    max_prs = max(r["merged_prs"] for r in repos)

    width = 840
    bar_row_h = 30
    bars_start_y = 178
    vel_top = bars_start_y + len(repos) * bar_row_h + 18
    has_vel = len(monthly) > 0
    height = (vel_top + 150) if has_vel else (bars_start_y + len(repos) * bar_row_h + 24)
    track_x = 246
    track_w = 358

    if lang == "zh":
        title_text = "外部开源贡献仪表盘"
        sub_text = f"不含个人 / 雇主 / 课程仓库 · GitHub Actions 自动同步于 {date_str}"
        kpis = [
            ("外部已合并 PR", str(total), c["bar_top"]),
            ("LanceDB 已合并", str(lancedb), c["bar_mid"]),
            ("外部仓库数", str(n_repos), c["vel_bar"]),
            ("当前开放中 PR", str(total_open), c["muted"]),
        ]
        vel_title = "月度合并节奏（近期活跃月份）"
        summary = ", ".join(f"{r['label']} {r['merged_prs']}" for r in repos)
        a11y = f"{title_text}：{n_repos} 个仓库共 {total} 个已合并 PR，{total_open} 个开放中（{date_str}）。{summary}。"
    else:
        title_text = "Upstream Open-Source Contribution Dashboard"
        sub_text = f"Excludes personal / employer / coursework repos · auto-synced {date_str} UTC"
        kpis = [
            ("Merged PRs", str(total), c["bar_top"]),
            ("LanceDB PRs", str(lancedb), c["bar_mid"]),
            ("External Repos", str(n_repos), c["vel_bar"]),
            ("Open PRs", str(total_open), c["muted"]),
        ]
        vel_title = "Monthly merge velocity (recent active months)"
        summary = ", ".join(f"{r['label']} {r['merged_prs']}" for r in repos)
        a11y = f"{title_text}: {total} merged across {n_repos} repos, {total_open} open as of {date_str}. {summary}."

    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img">',
        f"<title>{html.escape(a11y)}</title>",
        "<style>",
        "  @keyframes barGrow { from { transform: scaleX(0); } to { transform: scaleX(1); } }",
        "  @keyframes barRise { from { transform: scaleY(0); } to { transform: scaleY(1); } }",
        "  .bar-fill { transform-box: fill-box; transform-origin: left center; animation: barGrow 0.65s cubic-bezier(0.22, 1, 0.36, 1) backwards; }",
        "  .bar-rise { transform-box: fill-box; transform-origin: center bottom; animation: barRise 0.65s cubic-bezier(0.22, 1, 0.36, 1) backwards; }",
        "  @media (prefers-reduced-motion: reduce) { .bar-fill, .bar-rise { animation: none; } }",
        "</style>",
        f'<rect width="{width}" height="{height}" rx="16" fill="{c["bg"]}" stroke="{c["card_border"]}"/>',
        f'<text x="24" y="34" fill="{c["title"]}" font-family="{FONT_STACK}" font-size="18" font-weight="700">{html.escape(title_text)}</text>',
        f'<text x="24" y="56" fill="{c["subtitle"]}" font-family="{FONT_STACK}" font-size="12.5">{html.escape(sub_text)}</text>',
        f'<line x1="24" y1="68" x2="{width - 24}" y2="68" stroke="{c["divider"]}" stroke-width="1"/>',
    ]

    # 4 KPI tiles
    for k_idx, (k_label, k_val, k_accent) in enumerate(kpis):
        kx = 24 + k_idx * 202
        lines.extend(
            [
                f'<rect x="{kx}" y="80" width="186" height="66" rx="10" fill="{c["card_bg"]}" stroke="{c["card_border"]}"/>',
                f'<rect x="{kx + 12}" y="92" width="24" height="3" rx="1.5" fill="{k_accent}"/>',
                f'<text x="{kx + 12}" y="118" fill="{c["title"]}" font-family="{MONO_STACK}" font-size="22" font-weight="700">{html.escape(k_val)}</text>',
                f'<text x="{kx + 12}" y="136" fill="{c["muted"]}" font-family="{FONT_STACK}" font-size="11.5">{html.escape(k_label)}</text>',
            ]
        )

    # Repo bars
    for idx, repo in enumerate(repos):
        text_y = bars_start_y + idx * bar_row_h
        bar_y = text_y - 11
        bar_w = max(8.0, (repo["merged_prs"] / max_prs) * track_w)
        if idx == 0:
            bar_color, count_color = c["bar_top"], c["count_top"]
        elif idx in (1, 2):
            bar_color, count_color = c["bar_mid"], c["count_mid"]
        else:
            bar_color, count_color = c["bar"], c["count"]

        delay = min(idx * 0.035, 0.5)
        pct = f"{(repo['merged_prs'] / total) * 100:.1f}%"
        stars_text = f"{repo['stars']:,}★" if repo["stars"] is not None else "—"

        lines.extend(
            [
                f'<text x="234" y="{text_y}" fill="{c["label"]}" font-family="{FONT_STACK}" '
                f'font-size="13" text-anchor="end">{html.escape(repo["label"])}</text>',
                f'<rect x="{track_x}" y="{bar_y}" width="{track_w}" height="14" rx="4" fill="{c["track"]}"/>',
                f'<g transform="translate({track_x}, {bar_y})">'
                f'<rect class="bar-fill" style="animation-delay: {delay:.2f}s" '
                f'width="{bar_w:.2f}" height="14" rx="4" fill="{bar_color}"/></g>',
                f'<text x="646" y="{text_y}" fill="{count_color}" font-family="{MONO_STACK}" '
                f'font-size="13" font-weight="700" text-anchor="end">{repo["merged_prs"]}</text>',
                f'<text x="708" y="{text_y}" fill="{c["muted"]}" font-family="{MONO_STACK}" '
                f'font-size="11.5" text-anchor="end">{html.escape(pct)}</text>',
                f'<text x="814" y="{text_y}" fill="{c["muted"]}" font-family="{MONO_STACK}" '
                f'font-size="12" text-anchor="end">{html.escape(stars_text)}</text>',
            ]
        )

    # Monthly velocity panel
    if has_vel:
        max_m = max(m["count"] for m in monthly)
        lines.extend(
            [
                f'<line x1="24" y1="{vel_top}" x2="{width - 24}" y2="{vel_top}" stroke="{c["divider"]}" stroke-width="1"/>',
                f'<text x="24" y="{vel_top + 24}" fill="{c["title"]}" font-family="{FONT_STACK}" font-size="14" font-weight="600">{html.escape(vel_title)}</text>',
            ]
        )
        baseline_y = vel_top + 114
        max_bh = 62
        slot_w = (width - 64) / len(monthly)
        bar_w = min(46.0, slot_w * 0.56)
        lines.append(
            f'<line x1="28" y1="{baseline_y}" x2="{width - 28}" y2="{baseline_y}" stroke="{c["divider"]}" stroke-width="1"/>'
        )
        for m_idx, item in enumerate(monthly):
            cx = 32 + (m_idx + 0.5) * slot_w
            bx = cx - bar_w / 2
            bh = max(6.0, (item["count"] / max_m) * max_bh)
            by = baseline_y - bh
            is_peak = item["count"] == max_m
            fill_c = c["vel_bar_peak"] if is_peak else c["vel_bar"]
            delay = min(m_idx * 0.05, 0.4)
            lines.extend(
                [
                    f'<g transform="translate({bx:.2f}, {by:.2f})">'
                    f'<rect class="bar-rise" style="animation-delay: {delay:.2f}s" '
                    f'width="{bar_w:.2f}" height="{bh:.2f}" rx="5" fill="{fill_c}"/></g>',
                    f'<text x="{cx:.2f}" y="{by - 6:.2f}" text-anchor="middle" fill="{c["title"]}" '
                    f'font-family="{MONO_STACK}" font-size="11.5" font-weight="700">{item["count"]}</text>',
                    f'<text x="{cx:.2f}" y="{baseline_y + 18}" text-anchor="middle" fill="{c["muted"]}" '
                    f'font-family="{MONO_STACK}" font-size="11">{html.escape(item["month"])}</text>',
                ]
            )

    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def render_badges_block(stats: dict[str, Any], *, lang: str) -> str:
    """Render compact single-row live profile badges."""
    total = stats["total_merged"]
    repos = stats["repo_count"]
    lancedb = stats["lancedb_merged"]
    memfw_tag = urllib.parse.quote(stats["memfw_release"], safe=".")

    if lang == "zh":
        remote_href = "#-与我联系"
        pr_alt = f"在 {repos} 个外部开源仓库已合并 {total} 个上游 PR"
        ldb_alt = f"在 LanceDB 已合并 {lancedb} 个 PR"
        memfw_alt = f"memfw 最新发布 {stats['memfw_release']}"
    else:
        remote_href = "#-work-with-me"
        pr_alt = f"{total} merged upstream pull requests across {repos} external repos"
        ldb_alt = f"{lancedb} merged PRs in LanceDB"
        memfw_alt = f"memfw latest release {stats['memfw_release']}"

    return "\n".join(
        [
            f'<a href="{remote_href}"><img src="https://img.shields.io/badge/Open_to-Global_%2F_APAC_Remote_%C2%B7_UTC%2B8-10B981?style=flat-square" alt="Open to Global / APAC Remote · UTC+8"></a>',
            f'<a href="docs/upstream-contributions.md"><img src="https://img.shields.io/badge/Upstream_PRs-{total}_merged-0EA5E9?style=flat-square&logo=github" alt="{html.escape(pr_alt, quote=True)}"></a>',
            f'<a href="https://github.com/lancedb/lancedb/pulls?q=is%3Apr+author%3ALeoLin990405+is%3Amerged"><img src="https://img.shields.io/badge/LanceDB-{lancedb}_merged-F97316?style=flat-square" alt="{html.escape(ldb_alt, quote=True)}"></a>',
            f'<a href="https://github.com/LeoLin990405/memfw/releases/latest"><img src="https://img.shields.io/badge/memfw-{memfw_tag}-6366F1?style=flat-square" alt="{html.escape(memfw_alt, quote=True)}"></a>',
        ]
    )


def render_projects_block(stats: dict[str, Any], *, lang: str) -> str:
    """Render live-starred featured repository index table."""
    header = "| 仓库 | ⭐ | 说明 |" if lang == "zh" else "| Repository | ⭐ | What it is |"
    lines = [header, "|---|---:|---|"]
    for proj in stats["featured_projects"]:
        stars = format_stars(proj["stars"])
        tag = f" (`{proj['release']}`)" if proj.get("release") else ""
        desc = proj["desc_zh"] if lang == "zh" else proj["desc_en"]
        lines.append(
            f"| **[{proj['name']}](https://github.com/{proj['repo']})**{tag} | {stars} | {desc} |"
        )
    return "\n".join(lines)


def _format_repo_table(repos: list[dict[str, Any]], *, lang: str, total: int | None = None, date_str: str = "") -> list[str]:
    table_head = "| 仓库 | 已合并贡献重点 | ⭐ | 已合并 PR |" if lang == "zh" else "| Repository | Focus of merged contributions | ⭐ | Merged PRs |"
    rows = [table_head, "|---|---|---:|---:|"]
    for r in repos:
        focus = r["focus_zh"] if lang == "zh" else r["focus_en"]
        rows.append(
            f"| [{r['repo']}](https://github.com/{r['repo']}) | {focus} | {format_stars(r['stars'])} | **{r['merged_prs']}** |"
        )
    if total is not None:
        if lang == "zh":
            rows.append(f"| **合计（{len(repos)} 个外部仓库）** | **自动同步于 `{date_str}`** | — | **{total}** |")
        else:
            rows.append(f"| **Total ({len(repos)} external repos)** | **Auto-synced `{date_str}`** | — | **{total}** |")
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
            f"聚焦 **SDK 开发者体验（DX）、跨语言接口一致性与数据正确性边界**（`limit(0)`、schema 契约、静默丢列等）——用 DA 的口径严谨度与 PM 的用户视角直接进上游源码闭环问题。"
            f"由 GitHub Actions 每日自动同步：当前 **{n_repos} 个外部仓库共 {total} 个已合并 PR**，"
            f"另有 **{total_open} 个开放中 PR**（同步于 `{date_str} UTC`）。"
        )
        dark_src = "./assets/upstream-prs-dark-zh.svg"
        light_src = "./assets/upstream-prs-light-zh.svg"
        alt = f"外部开源贡献实时仪表盘（{n_repos} 个仓库共 {total} 个 · 更新于 {date_str}：{summary_inline} 等）"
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
            f"employer, and coursework repos) — focused on **SDK developer experience (DX), "
            f"cross-language API consistency, and data-correctness boundaries** (`limit(0)`, schema contracts, silent column drops), "
            f"closing product & data gaps straight inside upstream source. Auto-synced daily via GitHub Actions: "
            f"**{total} merged PRs** across **{n_repos} external repositories**, plus "
            f"**{total_open} open** (`{date_str} UTC`)."
        )
        dark_src = "./assets/upstream-prs-dark.svg"
        light_src = "./assets/upstream-prs-light.svg"
        alt = f"Live upstream OSS contribution dashboard ({total} merged across {n_repos} repos as of {date_str}: {summary_inline}, ...)"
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
        root / "docs" / "assets" / "banner.svg",
        root / "docs" / "assets" / "banner-zh.svg",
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
    parser = argparse.ArgumentParser(description="Update dynamic GitHub profile stats and 10 SVGs.")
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

    write_lf(root / "docs" / "assets" / "banner.svg", render_banner_svg(stats, lang="en"))
    write_lf(root / "docs" / "assets" / "banner-zh.svg", render_banner_svg(stats, lang="zh"))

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
        f"Updated profile stats & 10 SVGs: {stats['total_merged']} merged PRs across "
        f"{stats['repo_count']} repos ({stats['total_open']} open), memfw {stats['memfw_release']}."
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
