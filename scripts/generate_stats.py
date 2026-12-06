"""Generate assets/stats.svg from real public GitHub API data for Rajakhare."""

from __future__ import annotations

import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "Rajakhare")
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "assets" / "stats.svg"

LANGUAGE_COLORS = {
    "Python": "#3572A5",
    "JavaScript": "#F1E05A",
    "TypeScript": "#3178C6",
    "HTML": "#E34C26",
    "CSS": "#563D7C",
    "Shell": "#89E051",
    "C++": "#F34B7D",
    "C": "#555555",
}


def github_get(url: str) -> dict | list:
    """Fetch JSON from GitHub REST API using optional GITHUB_TOKEN."""
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Rajakhare-Profile-Stats",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_metrics(username: str) -> dict:
    """Collect public repository, star, follower, and language breakdown metrics."""
    user = github_get(f"https://api.github.com/users/{username}")
    repos = github_get(
        f"https://api.github.com/users/{username}/repos?per_page=100&type=owner"
    )

    non_fork_repos = [r for r in repos if not r.get("fork")]
    total_stars = sum(r.get("stargazers_count", 0) for r in non_fork_repos)
    total_forks = sum(r.get("forks_count", 0) for r in non_fork_repos)

    lang_counts: dict[str, int] = {}
    for repo in non_fork_repos:
        lang = repo.get("language")
        if lang:
            lang_counts[lang] = lang_counts.get(lang, 0) + 1

    total_lang_repos = sum(lang_counts.values()) or 1
    top_langs = sorted(lang_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    top_langs_pct = [
        (name, round((count / total_lang_repos) * 100, 1))
        for name, count in top_langs
    ]

    return {
        "public_repos": user.get("public_repos", len(non_fork_repos)),
        "followers": user.get("followers", 0),
        "stars": total_stars,
        "forks": total_forks,
        "top_langs": top_langs_pct,
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    }


def render_svg(metrics: dict) -> str:
    """Render a dark-themed engineering overview SVG."""
    bar_width = 500
    x_offset = 640
    segments = []
    legend_items = []

    cursor_x = x_offset
    for idx, (lang, pct) in enumerate(metrics["top_langs"]):
        color = LANGUAGE_COLORS.get(lang, "#58A6FF")
        seg_w = max(4.0, (pct / 100.0) * bar_width)
        if idx == len(metrics["top_langs"]) - 1:
            seg_w = max(4.0, (x_offset + bar_width) - cursor_x)
        segments.append(
            f'<rect x="{cursor_x:.1f}" y="114" width="{seg_w:.1f}" height="10" fill="{color}"/>'
        )
        cursor_x += seg_w

        col = idx % 2
        row = idx // 2
        lx = 640 + col * 240
        ly = 152 + row * 26
        legend_items.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="4.5" fill="{color}"/>'
            f'<text x="{lx + 18}" y="{ly}" fill="#C9D1D9" font-family="\'Inter\', \'Segoe UI\', system-ui, sans-serif" font-size="13">{lang}</text>'
            f'<text x="{lx + 140}" y="{ly}" fill="#8B949E" font-family="\'JetBrains Mono\', monospace" font-size="12.5" text-anchor="end">{pct:.1f}%</text>'
        )

    segments_svg = "\n    ".join(segments)
    legend_svg = "\n  ".join(legend_items)

    return f"""<svg width="1200" height="236" viewBox="0 0 1200 236" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="GitHub Overview for {USERNAME}">
  <defs>
    <clipPath id="lang-bar-clip">
      <rect x="640" y="114" width="500" height="10" rx="5"/>
    </clipPath>
  </defs>

  <rect x="0.5" y="0.5" width="1199" height="235" rx="12" fill="#161B22" stroke="#30363D"/>

  <!-- Left panel: Repository metrics -->
  <text x="36" y="40" fill="#58A6FF" font-family="'Inter', 'Segoe UI', system-ui, sans-serif" font-size="11.5" font-weight="600" letter-spacing="1.6">GITHUB METRICS</text>
  <text x="36" y="68" fill="#F0F6FC" font-family="'Inter', 'Segoe UI', system-ui, sans-serif" font-size="18" font-weight="600">Public Activity Summary</text>

  <g transform="translate(36, 94)">
    <rect x="0" y="0" width="124" height="84" rx="8" fill="#0D1117" stroke="#30363D"/>
    <text x="16" y="36" fill="#F0F6FC" font-family="'JetBrains Mono', monospace" font-size="24" font-weight="700">{metrics["public_repos"]}</text>
    <text x="16" y="62" fill="#8B949E" font-family="'Inter', 'Segoe UI', system-ui, sans-serif" font-size="12">Repositories</text>

    <rect x="138" y="0" width="124" height="84" rx="8" fill="#0D1117" stroke="#30363D"/>
    <text x="154" y="36" fill="#F0F6FC" font-family="'JetBrains Mono', monospace" font-size="24" font-weight="700">{metrics["stars"]}</text>
    <text x="154" y="62" fill="#8B949E" font-family="'Inter', 'Segoe UI', system-ui, sans-serif" font-size="12">Total Stars</text>

    <rect x="276" y="0" width="124" height="84" rx="8" fill="#0D1117" stroke="#30363D"/>
    <text x="292" y="36" fill="#F0F6FC" font-family="'JetBrains Mono', monospace" font-size="24" font-weight="700">{metrics["forks"]}</text>
    <text x="292" y="62" fill="#8B949E" font-family="'Inter', 'Segoe UI', system-ui, sans-serif" font-size="12">Forks</text>

    <rect x="414" y="0" width="124" height="84" rx="8" fill="#0D1117" stroke="#30363D"/>
    <text x="430" y="36" fill="#F0F6FC" font-family="'JetBrains Mono', monospace" font-size="24" font-weight="700">{metrics["followers"]}</text>
    <text x="430" y="62" fill="#8B949E" font-family="'Inter', 'Segoe UI', system-ui, sans-serif" font-size="12">Followers</text>
  </g>

  <!-- Vertical divider -->
  <line x1="604" y1="28" x2="604" y2="208" stroke="#30363D"/>

  <!-- Right panel: Primary languages -->
  <text x="640" y="40" fill="#58A6FF" font-family="'Inter', 'Segoe UI', system-ui, sans-serif" font-size="11.5" font-weight="600" letter-spacing="1.6">LANGUAGE DISTRIBUTION</text>
  <text x="640" y="68" fill="#F0F6FC" font-family="'Inter', 'Segoe UI', system-ui, sans-serif" font-size="18" font-weight="600">Primary Languages Across Public Repos</text>

  <g clip-path="url(#lang-bar-clip)">
    {segments_svg}
  </g>

  {legend_svg}

  <text x="1164" y="214" fill="#8B949E" font-family="'Inter', 'Segoe UI', system-ui, sans-serif" font-size="11" text-anchor="end">Updated {metrics["updated"]}</text>
</svg>
"""


def main() -> None:
    metrics = fetch_metrics(USERNAME)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(render_svg(metrics), encoding="utf-8")
    print(f"Generated {OUTPUT_PATH} ({metrics})")


if __name__ == "__main__":
    main()
