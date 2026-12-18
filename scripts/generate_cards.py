import datetime
import html
import json
import os
import pathlib
import re
import textwrap
import urllib.request
from collections import Counter

USERNAME = os.environ.get("GITHUB_USERNAME", "Foxcy2611")
TOKEN = os.environ["GITHUB_TOKEN"]
OUT_DIR = pathlib.Path("assets")
README_PATH = pathlib.Path("README.md")
OUT_DIR.mkdir(exist_ok=True)

FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

ICON_PRESETS = [
    ("#1f3a5f", '<path d="M9 17V9l7-2v8" stroke="#58a6ff" stroke-width="1.6" fill="none" stroke-linecap="round"/><circle cx="7" cy="17" r="2" fill="#58a6ff"/><circle cx="14" cy="15" r="2" fill="#58a6ff"/>'),
    ("#3d2814", '<path d="M12 4l7 4v4c0 4.2-3 7.6-7 8.8C8 19.6 5 16.2 5 12V8l7-4z" stroke="#ffa657" stroke-width="1.6" fill="none" stroke-linejoin="round"/><path d="M8.5 12.5h2l1.2-2.8 1.6 5.2 1.2-2.4h1.5" stroke="#ffa657" stroke-width="1.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'),
    ("#2e1e38", '<rect x="7" y="7" width="10" height="10" rx="2" stroke="#d2a8ff" stroke-width="1.5" fill="none"/><path d="M10 4v3M14 4v3M10 17v3M14 17v3M4 10h3M4 14h3M17 10h3M17 14h3" stroke="#d2a8ff" stroke-width="1.5" stroke-linecap="round"/>'),
    ("#163322", '<path d="M12 4L4 8l8 4 8-4-8-4z" stroke="#56d364" stroke-width="1.5" fill="none" stroke-linejoin="round"/><path d="M4 12l8 4 8-4M4 16l8 4 8-4" stroke="#56d364" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'),
]

TAG_META = {
    "stm32": ("STM32", "#1d2d44", "#79c0ff"),
    "esp32": ("ESP32", "#3a1e1c", "#ff7b72"),
    "esp32-s3": ("ESP32-S3", "#3a1e1c", "#ff7b72"),
    "rv1106": ("RV1106", "#1d2d44", "#79c0ff"),
    "luckfox": ("Luckfox", "#1d2d44", "#79c0ff"),
    "tflite": ("TFLite", "#3d2814", "#ffa657"),
    "tinyml": ("TinyML", "#3d2814", "#ffa657"),
    "tensorflow-lite": ("TFLite", "#3d2814", "#ffa657"),
    "pytorch": ("PyTorch", "#3a1e1c", "#ff7b72"),
    "yolo": ("YOLO", "#1c2d4d", "#58a6ff"),
    "yolov8": ("YOLOv8", "#1c2d4d", "#58a6ff"),
    "qml": ("QML", "#163322", "#56d364"),
    "qt": ("Qt", "#163322", "#56d364"),
    "qt6": ("Qt6", "#163322", "#56d364"),
    "mqtt": ("MQTT", "#2e1e38", "#d2a8ff"),
    "rtos": ("RTOS", "#2e1e38", "#d2a8ff"),
    "freertos": ("FreeRTOS", "#2e1e38", "#d2a8ff"),
    "cmake": ("CMake", "#163322", "#56d364"),
    "c": ("C", "#1f2937", "#a5d6ff"),
    "cpp": ("C++", "#1f2937", "#a5d6ff"),
    "python": ("Python", "#1d2d44", "#79c0ff"),
    "docker": ("Docker", "#1c2d4d", "#58a6ff"),
    "linux": ("Linux", "#3d2814", "#ffa657"),
    "embedded-linux": ("Linux", "#3d2814", "#ffa657"),
    "rknn": ("RKNN", "#2e1e38", "#d2a8ff"),
    "ota": ("OTA", "#3a1e1c", "#ff7b72"),
    "arm": ("ARM", "#2e1e38", "#d2a8ff"),
    "cortex-m3": ("ARM M3", "#2e1e38", "#d2a8ff"),
}

FALLBACK_PILL_COLORS = [
    ("#1d2d44", "#79c0ff"),
    ("#163322", "#56d364"),
    ("#2e1e38", "#d2a8ff"),
    ("#3d2814", "#ffa657"),
]

TECH_STACK_ROWS = [
    [
        # (label, source, slug_or_path, brand_hex, grad_top, grad_bottom)
        ("STM32", "simple", "stmicroelectronics", "03234B", "#1b58a6", "#0b356e"),
        ("ESP32", "simple", "espressif", "E7352C", "#e7352c", "#b5211a"),
        ("Luckfox RV1106", "devicon", "linux/linux-original.svg", "", "#3d4c61", "#243040"),
        ("C/C++", "devicon", "cplusplus/cplusplus-original.svg", "", "#2472bd", "#0e4d91"),
        ("Python", "devicon", "python/python-original.svg", "", "#3c7ab3", "#25527c"),
        ("QML", "devicon", "qt/qt-original.svg", "", "#3ec458", "#208c36"),
    ],
    [
        ("PyTorch", "devicon", "pytorch/pytorch-original.svg", "", "#ee4c2c", "#c23418"),
        ("YOLO", "simple", "yolo", "111F68", "#284ba1", "#162d6b"),
        ("TensorFlow Lite", "devicon", "tensorflow/tensorflow-original.svg", "", "#f9881b", "#cc5d00"),
        ("CMake", "devicon", "cmake/cmake-original.svg", "", "#2672b0", "#0d4a7d"),
        ("Git", "devicon", "git/git-original.svg", "", "#e8563a", "#bc361c"),
        ("Docker", "devicon", "docker/docker-original.svg", "", "#2496ed", "#166cb5"),
        ("MQTT", "simple", "mqtt", "660066", "#872c94", "#5a1666"),
    ],
]

LEVEL_COLORS = {
    "NONE": "#21262d",
    "FIRST_QUARTILE": "#0e4429",
    "SECOND_QUARTILE": "#006d32",
    "THIRD_QUARTILE": "#26a641",
    "FOURTH_QUARTILE": "#39d353",
}

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            contributionLevel
            weekday
          }
        }
      }
    }
    pinnedItems(first: 6, types: REPOSITORY) {
      nodes {
        ... on Repository {
          name
          url
          description
          stargazerCount
          forkCount
          primaryLanguage { name color }
          repositoryTopics(first: 4) {
            nodes { topic { name } }
          }
        }
      }
    }
    recentRepos: repositories(
      first: 10
      ownerAffiliations: OWNER
      isFork: false
      privacy: PUBLIC
      orderBy: { field: PUSHED_AT, direction: DESC }
    ) {
      nodes {
        name
        url
        description
        pushedAt
        defaultBranchRef {
          target {
            ... on Commit {
              messageHeadline
              committedDate
            }
          }
        }
      }
    }
  }
}
"""


def fetch_github_data():
    payload = json.dumps({"query": QUERY, "variables": {"login": USERNAME}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": f"{USERNAME}-Profile-Generator",
        },
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode())
    if "errors" in data:
        raise RuntimeError(data["errors"])
    return data["data"]["user"]


def fmt_date(d_str):
    if not d_str:
        return "No activity"
    dt = datetime.date.fromisoformat(d_str[:10])
    return f"{dt.strftime('%b')} {dt.day}, {dt.year}"


def fmt_range(start_str, end_str):
    if not start_str:
        return "No streak"
    if start_str == end_str:
        return fmt_date(start_str)
    return f"{fmt_date(start_str)} - {fmt_date(end_str)}"


def calc_streaks(days):
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    valid_days = [d for d in days if d["date"] <= today]

    best_len = cur_run = 0
    best_s = best_e = run_s = None
    for d in valid_days:
        if d["contributionCount"] > 0:
            if cur_run == 0:
                run_s = d["date"]
            cur_run += 1
            if cur_run >= best_len:
                best_len, best_s, best_e = cur_run, run_s, d["date"]
        else:
            cur_run = 0

    idx = len(valid_days) - 1
    if idx >= 0 and valid_days[idx]["contributionCount"] == 0:
        idx -= 1
    curr_len = 0
    curr_s = curr_e = None
    if idx >= 0 and valid_days[idx]["contributionCount"] > 0:
        curr_e = valid_days[idx]["date"]
        while idx >= 0 and valid_days[idx]["contributionCount"] > 0:
            curr_s = valid_days[idx]["date"]
            curr_len += 1
            idx -= 1
    return valid_days, best_len, best_s, best_e, curr_len, curr_s, curr_e


def resolve_tags(repo):
    topics = [n["topic"]["name"] for n in repo.get("repositoryTopics", {}).get("nodes", [])]
    if topics:
        return topics[:4]
    lang = repo.get("primaryLanguage")
    return [lang["name"]] if lang and lang.get("name") else []


def format_pill(raw_tag, idx):
    key = raw_tag.strip().lower()
    if key in TAG_META:
        label, bg, fg = TAG_META[key]
    else:
        label = raw_tag.replace("-", " ").title() if "-" in raw_tag else raw_tag
        bg, fg = FALLBACK_PILL_COLORS[idx % len(FALLBACK_PILL_COLORS)]
    if len(label) > 14:
        label = label[:13] + "…"
    return label, bg, fg


def make_pinned_svg(idx, repo):
    title = repo["name"]
    if len(title) > 22:
        title = title[:21] + "…"
    desc = (repo.get("description") or "Explore the repository on GitHub.").strip()
    lines = textwrap.wrap(desc, width=42)[:3]
    stars = repo.get("stargazerCount", 0)
    forks = repo.get("forkCount", 0)
    icon_bg, icon_path = ICON_PRESETS[idx % len(ICON_PRESETS)]

    desc_svg = "\n".join(
        f'  <text x="18" y="{67 + i * 16}" font-size="11" fill="#8b949e" font-family="{FONT}">{html.escape(line)}</text>'
        for i, line in enumerate(lines)
    )

    pills = []
    px = 18
    for ti, raw_tag in enumerate(resolve_tags(repo)):
        label, bg, fg = format_pill(raw_tag, ti)
        pw = max(34, int(len(label) * 6.5 + 14))
        if px + pw > 302:
            break
        pills.append(
            f'  <rect x="{px}" y="114" width="{pw}" height="20" rx="5" fill="{bg}"/>'
            f'<text x="{px + pw / 2:.1f}" y="128" font-size="10.5" font-weight="600" text-anchor="middle" fill="{fg}" font-family="{FONT}">{html.escape(label)}</text>'
        )
        px += pw + 6

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="320" height="176" viewBox="0 0 320 176">
  <rect x="0.5" y="0.5" width="319" height="175" rx="10" fill="#161b22" stroke="#30363d"/>
  <rect x="18" y="16" width="28" height="28" rx="7" fill="{icon_bg}"/>
  <g transform="translate(20,18)">{icon_path}</g>
  <text x="55" y="35" font-size="13" font-weight="600" fill="#f0f6fc" font-family="{FONT}">{html.escape(title)}</text>
  <path d="M291 24h7v7M298 24l-8 8M293 26h-5v9h9v-5" stroke="#8b949e" stroke-width="1.3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
{desc_svg}
{chr(10).join(pills)}
  <path d="M23 147l1.8 3.6 4 .6-2.9 2.8.7 4-3.6-1.9-3.6 1.9.7-4-2.9-2.8 4-.6z" fill="#8b949e"/>
  <text x="33" y="156" font-size="11" fill="#8b949e" font-family="{FONT}">{stars}</text>
  <g transform="translate(56,145)" stroke="#8b949e" stroke-width="1.3" fill="none">
    <circle cx="3" cy="2.5" r="1.7"/><circle cx="9" cy="2.5" r="1.7"/><circle cx="6" cy="11.5" r="1.7"/>
    <path d="M3 4.2v2.2c0 1.4 3 1.4 3 3.4M9 4.2v2.2c0 1.4-3 1.4-3 3.4"/>
  </g>
  <text x="71" y="156" font-size="11" fill="#8b949e" font-family="{FONT}">{forks}</text>
</svg>
"""
    (OUT_DIR / f"pinned-{idx}.svg").write_text(svg, encoding="utf-8")


def replace_between_markers(content, start_marker, end_marker, inner):
    if start_marker not in content or end_marker not in content:
        print(f"Skipped README section: {start_marker} not found.")
        return content
    pattern = re.escape(start_marker) + r".*?" + re.escape(end_marker)
    return re.sub(
        pattern,
        lambda _: f"{start_marker}\n\n{inner}\n\n{end_marker}",
        content,
        flags=re.DOTALL,
    )


def update_readme(pinned, recent_repos):
    if not README_PATH.exists():
        return
    content = README_PATH.read_text(encoding="utf-8")

    # 1. Featured Pinned
    rows = []
    for s in range(0, len(pinned), 3):
        chunk = pinned[s : s + 3]
        links = [
            f'  <a href="{html.escape(r["url"], quote=True)}"><img src="./assets/pinned-{s + j}.svg" width="32%" alt="{html.escape(r["name"], quote=True)}" /></a>'
            for j, r in enumerate(chunk)
        ]
        rows.append('<p align="center">\n' + "\n".join(links) + "\n</p>")
    pinned_md = "\n\n".join(rows) if rows else "_No pinned repositories yet._"
    content = replace_between_markers(
        content, "<!-- FEATURED_PINNED:START -->", "<!-- FEATURED_PINNED:END -->", pinned_md
    )

    # 2. Recent Activity (latest unique pushed repos, excluding profile repo)
    filtered = [r for r in recent_repos if r and r["name"].lower() != USERNAME.lower()][:5]
    if filtered:
        table_lines = ["| Repository & Latest Push | Updated |", "| :--- | ---: |"]
        for r in filtered:
            target = (r.get("defaultBranchRef") or {}).get("target") or {}
            msg = (target.get("messageHeadline") or r.get("description") or "Pushed updates").strip()
            msg = msg.replace("—", "-").replace("–", "-").replace("\n", " ").replace("|", "\\|")
            if len(msg) > 52:
                msg = msg[:49] + "..."
            date_raw = target.get("committedDate") or r.get("pushedAt") or ""
            table_lines.append(f"| 📄 [{r['name']}]({r['url']}) - {msg} | {fmt_date(date_raw)} |")
        recent_md = "\n".join(table_lines)
    else:
        recent_md = "_No recent pushes yet._"
    content = replace_between_markers(
        content, "<!-- RECENT_ACTIVITY:START -->", "<!-- RECENT_ACTIVITY:END -->", recent_md
    )

    README_PATH.write_text(content, encoding="utf-8")


def estimate_text_width(text, font_size=14):
    total = 0.0
    for ch in text:
        if ch in "ilIjft.,:;!|' ":
            total += 0.30
        elif ch in "mwMW":
            total += 0.78
        elif ch in "QGOD":
            total += 0.68
        elif ch.isupper() or ch.isdigit() or ch in "+/":
            total += 0.60
        else:
            total += 0.51
    return total * font_size

def namespace_svg(inner, prefix):
    # Prefix IDs to prevent gradient/clipPath collisions between icons
    ids = sorted(set(re.findall(r'\bid="([^"]+)"', inner)), key=len, reverse=True)
    for old_id in ids:
        new_id = f"{prefix}_{old_id}"
        esc = re.escape(old_id)
        inner = re.sub(rf'\bid="{esc}"', lambda _: f'id="{new_id}"', inner)
        inner = re.sub(rf'url\(\s*(["\']?)#{esc}\1\s*\)', lambda m: f"url({m.group(1)}#{new_id}{m.group(1)})", inner)
        inner = re.sub(rf'(xlink:)?href="(#{esc})"', lambda m: f'{m.group(1) or ""}href="#{new_id}"', inner)

    # Prefix CSS class selectors inside <style> blocks
    cls_names = set()

    def patch_style(sm):
        css = sm.group(2)

        def repl_cls(cm):
            name = cm.group(1)
            cls_names.add(name)
            return f".{prefix}_{name}"

        css = re.sub(r"(?<!\d)\.([A-Za-z_][\w-]*)", repl_cls, css)
        return sm.group(1) + css + sm.group(3)

    inner = re.sub(r"(<style[^>]*>)(.*?)(</style>)", patch_style, inner, flags=re.DOTALL | re.IGNORECASE)
    if cls_names:
        def patch_class_attr(am):
            tokens = [f"{prefix}_{t}" if t in cls_names else t for t in am.group(1).split()]
            return f'class="{" ".join(tokens)}"'

        inner = re.sub(r'\bclass="([^"]+)"', patch_class_attr, inner)
    return inner

def fetch_colored_icon(source, slug, brand_hex, x, y, size, prefix):
    if source == "devicon":
        urls = [
            f"https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/{slug}",
            f"https://raw.githubusercontent.com/devicons/devicon/master/icons/{slug}",
        ]
        default_vb = "0 0 128 128"
    else:
        urls = [
            f"https://cdn.simpleicons.org/{slug}/{brand_hex}",
            f"https://cdn.jsdelivr.net/npm/simple-icons@latest/icons/{slug}.svg",
        ]
        default_vb = "0 0 24 24"

    for url in urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": f"{USERNAME}-Profile-Generator"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                raw = resp.read().decode("utf-8")
            raw = re.sub(r"<\?xml[^>]*\?>", "", raw).strip()
            raw = re.sub(r"<!DOCTYPE[^>]*>", "", raw, flags=re.IGNORECASE).strip()
            raw = re.sub(r"<!--.*?-->", "", raw, flags=re.DOTALL)
            raw = re.sub(r"<title>.*?</title>", "", raw, flags=re.DOTALL | re.IGNORECASE)

            svg_m = re.search(r"<svg([^>]*)>(.*)</svg>", raw, flags=re.DOTALL | re.IGNORECASE)
            if not svg_m:
                continue
            attrs, inner = svg_m.group(1), svg_m.group(2).strip()

            vb_m = re.search(r'viewBox="([^"]+)"', attrs)
            if vb_m:
                vb = vb_m.group(1)
            else:
                wm = re.search(r'\bwidth="([\d.]+)', attrs)
                hm = re.search(r'\bheight="([\d.]+)', attrs)
                vb = f"0 0 {wm.group(1)} {hm.group(1)}" if (wm and hm) else default_vb

            inner = namespace_svg(inner, prefix)
            if source == "simple":
                hex_col = f"#{brand_hex}"
                inner = inner.replace('fill="currentColor"', f'fill="{hex_col}"')
                inner = f'<g fill="{hex_col}">{inner}</g>'

            return (
                f'  <svg x="{x:.2f}" y="{y:.2f}" width="{size}" height="{size}" '
                f'viewBox="{vb}" preserveAspectRatio="xMidYMid meet">{inner}</svg>'
            )
        except Exception as exc:
            print(f"Warning: icon {slug} failed from {url}: {exc}")
    return ""

def fetch_icon_group(slug, x, y, size=18):
    urls = [
        f"https://cdn.simpleicons.org/{slug}/white",
        f"https://cdn.jsdelivr.net/npm/simple-icons@latest/icons/{slug}.svg",
    ]
    for url in urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": f"{USERNAME}-Profile-Generator"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                raw = resp.read().decode("utf-8")
            vb_m = re.search(r'viewBox="([^"]+)"', raw)
            vb = [float(v) for v in (vb_m.group(1) if vb_m else "0 0 24 24").split()]
            inner_m = re.search(r"<svg[^>]*>(.*?)</svg>", raw, flags=re.DOTALL)
            if not inner_m:
                continue
            inner = re.sub(r"<title>.*?</title>", "", inner_m.group(1), flags=re.DOTALL).strip()
            inner = inner.replace('fill="currentColor"', 'fill="#ffffff"')
            if "fill=" not in inner:
                inner = inner.replace("<path ", '<path fill="#ffffff" ')
            sx = size / vb[2]
            sy = size / vb[3]
            tx = x - vb[0] * sx
            ty = y - vb[1] * sy
            return f'  <g transform="translate({tx:.2f},{ty:.2f}) scale({sx:.4f},{sy:.4f})" fill="#ffffff">{inner}</g>'
        except Exception as exc:
            print(f"Warning: icon {slug} failed from {url}: {exc}")
    return ""


def make_tech_stack_svg():
    pill_h, gap_x, gap_y = 42, 10, 11
    tile_sz, icon_sz, gap_icon = 28, 21, 9
    pad_l, pad_r = 8, 14
    font_size = 14

    rows_measured = []
    max_row_w = 0.0
    for row in TECH_STACK_ROWS:
        items = []
        row_w = 0.0
        for item in row:
            label = item[0]
            content_w = tile_sz + gap_icon + estimate_text_width(label, font_size)
            nat_w = pad_l + content_w + pad_r
            items.append((item, content_w, nat_w))
            row_w += nat_w
        row_w += gap_x * (len(row) - 1)
        max_row_w = max(max_row_w, row_w)
        rows_measured.append((items, row_w))

    defs = [
        '    <filter id="pill-shadow" x="-5%" y="-10%" width="110%" height="130%">'
        '<feDropShadow dx="0" dy="1.5" stdDeviation="1.5" flood-color="#000000" flood-opacity="0.35"/>'
        '</filter>'
    ]
    body = []

    for ri, (items, row_w) in enumerate(rows_measured):
        extra = (max_row_w - row_w) / len(items) if len(items) else 0.0
        px = 3.0
        py = 3.0 + ri * (pill_h + gap_y)
        for ci, (item, content_w, nat_w) in enumerate(items):
            label, source, slug, brand_hex, c_top, c_bot = item
            pw = nat_w + extra
            gid = f"tg-{ri}-{ci}"
            defs.append(
                f'    <linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
                f'<stop offset="0%" stop-color="{c_top}"/><stop offset="100%" stop-color="{c_bot}"/>'
                f'</linearGradient>'
            )

            # Center [icon tile + label] inside each pill so both sides stay balanced
            start_x = px + (pw - content_w) / 2
            tile_x = start_x
            tile_y = py + (pill_h - tile_sz) / 2
            icon_x = tile_x + (tile_sz - icon_sz) / 2
            icon_y = tile_y + (tile_sz - icon_sz) / 2
            text_x = tile_x + tile_sz + gap_icon

            body.append(
                f'  <rect x="{px:.2f}" y="{py:.2f}" width="{pw:.2f}" height="{pill_h}" rx="8" '
                f'fill="url(#{gid})" stroke="#ffffff" stroke-opacity="0.16" filter="url(#pill-shadow)"/>'
            )
            body.append(
                f'  <rect x="{tile_x:.2f}" y="{tile_y:.2f}" width="{tile_sz}" height="{tile_sz}" rx="6" '
                f'fill="#f8fafc" fill-opacity="0.96"/>'
            )
            icon_svg = fetch_colored_icon(source, slug, brand_hex, icon_x, icon_y, icon_sz, f"ic_{ri}_{ci}")
            if icon_svg:
                body.append(icon_svg)
            body.append(
                f'  <text x="{text_x:.2f}" y="{py + pill_h / 2 + 5.0:.2f}" font-size="{font_size}" font-weight="600" '
                f'fill="#ffffff" font-family="{FONT}">{html.escape(label)}</text>'
            )
            px += pw + gap_x

    total_w = int(max_row_w) + 6
    total_h = len(TECH_STACK_ROWS) * pill_h + (len(TECH_STACK_ROWS) - 1) * gap_y + 8
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{total_w}" height="{total_h}" viewBox="0 0 {total_w} {total_h}">\n'
        f'  <defs>\n' + "\n".join(defs) + "\n  </defs>\n"
        + "\n".join(body) + "\n</svg>\n"
    )
    (OUT_DIR / "tech-stack.svg").write_text(svg, encoding="utf-8")


def make_streak_svg(cal):
    all_days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    total = cal["totalContributions"]
    days, best_len, best_s, best_e, curr_len, curr_s, curr_e = calc_streaks(all_days)

    total_range = f"{fmt_date(days[0]['date'])} - Present" if days else ""
    curr_range = fmt_range(curr_s, curr_e) if curr_len else "No active streak"
    best_range = fmt_range(best_s, best_e) if best_len else "No streak yet"

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="390" height="190" viewBox="0 0 390 190">
  <rect x="0.5" y="0.5" width="389" height="189" rx="10" fill="#161b22" stroke="#30363d"/>
  <line x1="130" y1="30" x2="130" y2="160" stroke="#30363d"/>
  <line x1="260" y1="30" x2="260" y2="160" stroke="#30363d"/>

  <text x="65" y="84" font-size="28" font-weight="700" text-anchor="middle" fill="#f0f6fc" font-family="{FONT}">{total:,}</text>
  <text x="65" y="112" font-size="11.5" font-weight="600" text-anchor="middle" fill="#e6edf3" font-family="{FONT}">Total Contributions</text>
  <text x="65" y="131" font-size="8.8" text-anchor="middle" fill="#8b949e" font-family="{FONT}">{html.escape(total_range)}</text>

  <circle cx="195" cy="74" r="32" fill="none" stroke="#f97316" stroke-width="3.5"/>
  <circle cx="195" cy="42" r="9.5" fill="#161b22"/>
  <path d="M195 33.5c.8 2.6 4.2 4.3 4.2 8a4.2 4.2 0 1 1-8.4 0c0-1.9.9-3.6 2.1-4.8-.1 1.2.4 2.1 1.1 2.5-.3-2 .2-4 1-5.7z" fill="#f97316"/>
  <text x="195" y="83" font-size="26" font-weight="700" text-anchor="middle" fill="#f0f6fc" font-family="{FONT}">{curr_len}</text>
  <text x="195" y="128" font-size="11.5" font-weight="600" text-anchor="middle" fill="#fb923c" font-family="{FONT}">Current Streak</text>
  <text x="195" y="146" font-size="8.8" text-anchor="middle" fill="#8b949e" font-family="{FONT}">{html.escape(curr_range)}</text>

  <text x="325" y="84" font-size="28" font-weight="700" text-anchor="middle" fill="#f0f6fc" font-family="{FONT}">{best_len}</text>
  <text x="325" y="112" font-size="11.5" font-weight="600" text-anchor="middle" fill="#e6edf3" font-family="{FONT}">Longest Streak</text>
  <text x="325" y="131" font-size="8.8" text-anchor="middle" fill="#8b949e" font-family="{FONT}">{html.escape(best_range)}</text>
</svg>
"""
    (OUT_DIR / "streak.svg").write_text(svg, encoding="utf-8")


def detect_snake_grid(snake_inner, weeks_count):
    rects = []
    for tag in re.findall(r"<rect\b[^>]*>", snake_inner):
        xm = re.search(r'\bx="(-?\d+(?:\.\d+)?)"', tag)
        ym = re.search(r'\by="(-?\d+(?:\.\d+)?)"', tag)
        wm = re.search(r'\bwidth="(\d+(?:\.\d+)?)"', tag)
        hm = re.search(r'\bheight="(\d+(?:\.\d+)?)"', tag)
        if xm and ym and wm and hm:
            w, h = float(wm.group(1)), float(hm.group(1))
            if w >= 6 and h >= 6:
                rects.append((round(w, 1), round(h, 1), float(xm.group(1)), float(ym.group(1))))
    if not rects:
        return 0.0, 0.0, 16.0, 16.0, 12.0

    size_key, _ = Counter((w, h) for w, h, _, _ in rects).most_common(1)[0]
    same = [(x, y) for w, h, x, y in rects if (w, h) == size_key]
    y_counts = Counter(round(y, 1) for _, y in same)
    ys = sorted(y for y, c in y_counts.items() if c >= 20)
    if len(ys) == 7:
        y_set = set(ys)
        x_counts = Counter(round(x, 1) for x, y in same if round(y, 1) in y_set)
        xs = sorted(x for x, c in x_counts.items() if c >= 3)
        if len(xs) >= max(20, weeks_count - 2):
            pitch_x = xs[1] - xs[0]
            pitch_y = ys[1] - ys[0]
            return xs[0], ys[0], pitch_x, pitch_y, size_key[0]
    return 0.0, 0.0, 16.0, 16.0, 12.0


def build_static_heatmap_fallback(cal):
    weeks = cal["weeks"]
    x_start, y_start, size, pitch = 44, 62, 7.8, 9.8
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="590" height="190" viewBox="0 0 590 190">',
        '  <rect x="0.5" y="0.5" width="589" height="189" rx="10" fill="#161b22" stroke="#30363d"/>',
        f'  <text x="18" y="26" font-size="12" font-weight="600" fill="#e6edf3" font-family="{FONT}">Contributions in the last year</text>',
    ]
    for row, lbl in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        parts.append(f'  <text x="16" y="{y_start + row * pitch + 6.5:.1f}" font-size="8.5" fill="#8b949e" font-family="{FONT}">{lbl}</text>')
    last_m, last_lx = None, -100
    for wi, w in enumerate(weeks):
        days = w["contributionDays"]
        if not days:
            continue
        m = datetime.date.fromisoformat(days[0]["date"]).strftime("%b")
        lx = x_start + wi * pitch
        if m != last_m and lx - last_lx >= 26:
            parts.append(f'  <text x="{lx:.1f}" y="52" font-size="8.5" fill="#8b949e" font-family="{FONT}">{m}</text>')
            last_lx = lx
        last_m = m
        for d in days:
            cy = y_start + d["weekday"] * pitch
            fill = LEVEL_COLORS.get(d["contributionLevel"], "#21262d")
            parts.append(f'  <rect x="{lx:.1f}" y="{cy:.1f}" width="{size}" height="{size}" rx="1.6" fill="{fill}"/>')
    parts.append(f'  <text x="488" y="175" font-size="8.5" text-anchor="end" fill="#8b949e" font-family="{FONT}">Less</text>')
    for i, c in enumerate(LEVEL_COLORS.values()):
        parts.append(f'  <rect x="{494 + i * 9.8:.1f}" y="168" width="7.5" height="7.5" rx="1.6" fill="{c}"/>')
    parts.append(f'  <text x="548" y="175" font-size="8.5" fill="#8b949e" font-family="{FONT}">More</text>')
    parts.append("</svg>\n")
    return "\n".join(parts)


def make_snake_card_svg(cal):
    weeks = cal["weeks"]
    url = f"https://raw.githubusercontent.com/{USERNAME}/{USERNAME}/output/github-snake-dark.svg"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": f"{USERNAME}-Profile-Generator"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read().decode("utf-8")
    except Exception as exc:
        print(f"Warning: could not fetch snake SVG ({exc}), using static heatmap fallback.")
        (OUT_DIR / "snake-card.svg").write_text(build_static_heatmap_fallback(cal), encoding="utf-8")
        return

    raw = re.sub(r"<\?xml[^>]*\?>", "", raw).strip()
    m = re.search(r"<svg([^>]*)>(.*)</svg>", raw, flags=re.DOTALL)
    if not m:
        print("Warning: invalid snake SVG, using static heatmap fallback.")
        (OUT_DIR / "snake-card.svg").write_text(build_static_heatmap_fallback(cal), encoding="utf-8")
        return

    attrs, inner = m.group(1), m.group(2)
    # Make empty dark dots visible on #161b22 card background
    inner = re.sub(
        r"(<style[^>]*>)(.*?)(</style>)",
        lambda sm: sm.group(1) + re.sub(r"#161b22\b", "#21262d", sm.group(2), flags=re.IGNORECASE) + sm.group(3),
        inner,
        flags=re.DOTALL | re.IGNORECASE,
    )

    vb_m = re.search(r'viewBox="([^"]+)"', attrs)
    vx, vy, vw, vh = [float(v) for v in (vb_m.group(1) if vb_m else "-16 -32 880 192").split()]
    x0, y0, pitch_x, pitch_y, dot_size = detect_snake_grid(inner, len(weeks))

    # Layout inside 590x190 card matching streak.svg (390x190)
    avail_x, avail_w = 38.0, 536.0
    avail_y, avail_h = 49.0, 117.0
    scale = min(avail_w / vw, avail_h / vh)
    inner_w = vw * scale
    inner_h = vh * scale
    inner_x = avail_x + (avail_w - inner_w) / 2
    inner_y = avail_y + (avail_h - inner_h) / 2

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="590" height="190" viewBox="0 0 590 190">',
        '  <rect x="0.5" y="0.5" width="589" height="189" rx="10" fill="#161b22" stroke="#30363d"/>',
        f'  <text x="18" y="26" font-size="12" font-weight="600" fill="#e6edf3" font-family="{FONT}">Contributions in the last year</text>',
    ]

    # Weekday labels aligned with snake rows
    for row, lbl in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        cy = inner_y + (y0 + row * pitch_y + dot_size / 2 - vy) * scale + 3.0
        parts.append(f'  <text x="15" y="{cy:.1f}" font-size="8.5" fill="#8b949e" font-family="{FONT}">{lbl}</text>')

    # Month labels aligned with snake columns
    last_m, last_lx = None, -100.0
    for wi, w in enumerate(weeks):
        days = w["contributionDays"]
        if not days:
            continue
        m_lbl = datetime.date.fromisoformat(days[0]["date"]).strftime("%b")
        lx = inner_x + (x0 + wi * pitch_x - vx) * scale
        if m_lbl != last_m and lx >= inner_x - 2 and lx <= 562 and lx - last_lx >= 26:
            parts.append(f'  <text x="{lx:.1f}" y="47" font-size="8.5" fill="#8b949e" font-family="{FONT}">{m_lbl}</text>')
            last_lx = lx
        last_m = m_lbl

    # Nested animated snake SVG
    parts.append(
        f'  <svg x="{inner_x:.2f}" y="{inner_y:.2f}" width="{inner_w:.2f}" height="{inner_h:.2f}" '
        f'viewBox="{vx:g} {vy:g} {vw:g} {vh:g}" preserveAspectRatio="xMidYMid meet">'
    )
    parts.append(inner)
    parts.append("  </svg>")

    # Bottom-right legend matching github-dark palette
    parts.append(f'  <text x="488" y="176" font-size="8.5" text-anchor="end" fill="#8b949e" font-family="{FONT}">Less</text>')
    for i, c in enumerate(LEVEL_COLORS.values()):
        parts.append(f'  <rect x="{494 + i * 9.8:.1f}" y="169" width="7.5" height="7.5" rx="1.6" fill="{c}"/>')
    parts.append(f'  <text x="548" y="176" font-size="8.5" fill="#8b949e" font-family="{FONT}">More</text>')
    parts.append("</svg>\n")

    (OUT_DIR / "snake-card.svg").write_text("\n".join(parts), encoding="utf-8")


def main():
    user = fetch_github_data()
    cal = user["contributionsCollection"]["contributionCalendar"]
    pinned = [n for n in user.get("pinnedItems", {}).get("nodes", []) if n]
    recent_repos = user.get("recentRepos", {}).get("nodes", [])

    for old in list(OUT_DIR.glob("proj-*.svg")) + list(OUT_DIR.glob("pinned-*.svg")):
        old.unlink()

    for idx, repo in enumerate(pinned):
        make_pinned_svg(idx, repo)

    make_tech_stack_svg()
    make_streak_svg(cal)
    make_snake_card_svg(cal)
    update_readme(pinned, recent_repos)


if __name__ == "__main__":
    main()
