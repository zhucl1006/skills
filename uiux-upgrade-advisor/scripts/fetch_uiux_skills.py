#!/usr/bin/env python3
"""Fetch live GitHub star counts and discover open-source UI/UX agent skills via authenticated `gh` CLI."""

import argparse
import concurrent.futures
import datetime
import json
import shutil
import subprocess
import sys
import urllib.parse

BASELINE_REPOS = [
    ("anthropics/skills", "Official baseline (frontend-design, brand-guidelines, theme-factory)"),
    ("nextlevelbuilder/ui-ux-pro-max-skill", "Database-driven UI/UX design intelligence engine"),
    ("VoltAgent/awesome-design-md", "Brand DESIGN.md design system collection"),
    ("Leonxlnx/taste-skill", "Art direction + tunable taste dials + browser check"),
    ("pbakaus/impeccable", "Design vocabulary & critique/polish/audit commands"),
    ("Nutlope/hallmark", "Anti-AI-slop skill with theme engine & sloplint"),
    ("emilkowalski/skills", "Motion, gestures, mobile-native & learn-taste"),
    ("vercel-labs/agent-skills", "Vercel official skills (web-design-guidelines, react-view-transitions)"),
    ("heydamir/unslop", "9-pass redline reskin for vibecoded AI UI"),
    ("alchaincyf/huashu-design", "HTML-native multi-format design skill (92 styles)"),
    ("google-labs-code/stitch-skills", "Google Stitch MCP & DESIGN.md agent skills"),
    ("elayadesign/ai-design-skills", "Landing page design & design-to-motion"),
    ("jakubkrehel/skills", "Design engineering suite (UI, typography, motion, review)"),
    ("ibelick/ui-skills", "Design engineer toolkit (baseline-ui, a11y, extract-taste)"),
    ("kaankiziltug/logo-design-skill", "SVG logo design principles & reference library"),
    ("dickwu/apple-design-skill", "Cross-platform Apple HIG UI/UX reviewer"),
    ("Jakubantalik/transitions.dev", "66+ UI/CSS transitions with reduced-motion guards"),
    ("Dammyjay93/interface-design", "Craft-first SaaS/dashboard UI memory & enforcement"),
    ("benjitaylor/agentation", "Visual feedback & annotation tool for agents"),
    ("oil-oil/oil-ui", "Multi-direction side-by-side UI exploration & screenshot polish"),
    ("plugin87/ux-ui-agent-skills", "DTCG tokens, WCAG 2.2 AA-AAA & 52 build gates"),
]

DEFAULT_SEARCH_QUERIES = [
    "ui ux skill in:name,description,topics",
    "design skill claude OR agent in:name,description",
    "frontend design skill in:name,description",
    "SKILL.md ui OR design in:name,description",
]


def run_gh(args):
    return subprocess.run(["gh", *args], capture_output=True, text=True)


def check_gh_auth():
    if not shutil.which("gh"):
        print("ERROR: `gh` CLI not found. Install GitHub CLI or run `brew install gh`.", file=sys.stderr)
        sys.exit(1)
    p = run_gh(["auth", "status"])
    if p.returncode != 0:
        print("WARN: `gh` is not authenticated; API calls may hit rate limits. Run `gh auth login`.", file=sys.stderr)


def _fetch_one_repo(repo_and_note):
    repo, note = repo_and_note
    p = run_gh([
        "api", f"repos/{repo}",
        "--jq", "[.stargazers_count, .full_name, .pushed_at, (.description // \"\")] | @tsv",
    ])
    if p.returncode == 0 and p.stdout.strip():
        parts = p.stdout.strip().split("\t")
        return {
            "stars": int(parts[0]),
            "repo": parts[1],
            "updated": parts[2][:10],
            "description": parts[3] if len(parts) > 3 and parts[3] else note,
            "source": "baseline",
        }
    return None


def fetch_baseline():
    rows = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        for res in pool.map(_fetch_one_repo, BASELINE_REPOS):
            if res:
                rows.append(res)
    rows.sort(key=lambda x: x["stars"], reverse=True)
    return rows


def search_emerging(queries, existing_repos, min_stars, limit):
    seen = set(existing_repos)
    found = []
    for q in queries:
        encoded = urllib.parse.quote(q)
        p = run_gh([
            "api", f"search/repositories?q={encoded}&sort=stars&order=desc&per_page={limit}",
            "--jq", ".items[] | [.stargazers_count, .full_name, (.pushed_at // .updated_at // \"\"), (.description // \"\")] | @tsv",
        ])
        if p.returncode != 0 or not p.stdout.strip():
            continue
        for line in p.stdout.strip().splitlines():
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            stars = int(parts[0])
            name = parts[1]
            if name in seen or stars < min_stars:
                continue
            seen.add(name)
            found.append({
                "stars": stars,
                "repo": name,
                "updated": parts[2][:10],
                "description": (parts[3] if len(parts) > 3 else "").strip(),
                "source": f"search:{q}",
            })
    found.sort(key=lambda x: x["stars"], reverse=True)
    return found


def print_table(title, rows):
    print(f"\n### {title} ({len(rows)} repos)\n")
    print("| Stars | Updated | Repository | Description |")
    print("| ---: | :---: | :--- | :--- |")
    for r in rows:
        desc = r["description"].replace("|", "\\|")
        if len(desc) > 110:
            desc = desc[:107] + "..."
        print(f"| {r['stars']:,} | {r['updated']} | [{r['repo']}](https://github.com/{r['repo']}) | {desc} |")


def main():
    parser = argparse.ArgumentParser(description="Query live GitHub stars for open-source UI/UX agent skills.")
    parser.add_argument("--search", action="store_true", help="Also search GitHub for emerging UI/UX skill repos.")
    parser.add_argument("--no-baseline", action="store_true", help="Skip baseline repo lookup.")
    parser.add_argument("--query", action="append", help="Extra GitHub search query (can repeat).")
    parser.add_argument("--min-stars", type=int, default=500, help="Minimum stars for discovered search results (default: 500).")
    parser.add_argument("--limit", type=int, default=15, help="Max results per search query (default: 15).")
    parser.add_argument("--json", action="store_true", help="Output raw JSON.")
    args = parser.parse_args()

    check_gh_auth()
    today = datetime.date.today().isoformat()

    baseline = [] if args.no_baseline else fetch_baseline()
    emerging = []
    if args.search or args.query:
        queries = list(args.query) if args.query else list(DEFAULT_SEARCH_QUERIES)
        if args.search and args.query:
            queries = DEFAULT_SEARCH_QUERIES + args.query
        emerging = search_emerging(queries, {r["repo"] for r in baseline}, args.min_stars, args.limit)

    if args.json:
        print(json.dumps({"date": today, "baseline": baseline, "emerging": emerging}, ensure_ascii=False, indent=2))
        return

    print(f"Snapshot date: {today}")
    if baseline:
        print_table("Baseline UI/UX Skills", baseline)
    if emerging:
        print_table(f"Additional Discovered Repos (>= {args.min_stars} stars)", emerging[:20])


if __name__ == "__main__":
    main()
