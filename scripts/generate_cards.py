import datetime
import html
import json
import os
import pathlib
import textwrap
import urllib.request

USERNAME = os.environ.get("GITHUB_USERNAME", "Foxcy2611")
TOKEN = os.environ["GITHUB_TOKEN"]
OUT_DIR = pathlib.Path("assets")
OUT_DIR.mkdir(exist_ok=True)

FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

PROJECTS = [
    {
        "alias": "r1",
        "repo": "NCKH_2026_AIOT",
        "title": "NCKH_2026_AIOT",
        "file": "proj-nckh.svg",
        "fallback_desc": "Respiratory health monitoring AIoT with TinyML audio and QML dashboard.",
        "icon_bg": "#1f3a5f",
        "icon_path": '<path d="M9 17V9l7-2v8" stroke="#58a6ff" stroke-width="1.6" fill="none" stroke-linecap="round"/><circle cx="7" cy="17" r="2" fill="#58a6ff"/><circle cx="14" cy="15" r="2" fill="#58a6ff"/>',
        "tags": [("ESP32-S3", "#3a1e1c", "#ff7b72"), ("TFLite", "#3d2814", "#ffa657"), ("MQTT", "#2e1e38", "#d2a8ff"), ("QML", "#163322", "#56d364")],
    },
    {
        "alias": "r2",
        "repo": "VitalGuard_Multimodal_EdgeAI",
        "title": "VitalGuard EdgeAI",
        "file": "proj-vitalguard.svg",
        "fallback_desc": "Fall detection and vital-signs console with YOLOv8n-pose + LSTM on RV1106.",
        "icon_bg": "#3d2814",
        "icon_path": '<path d="M12 4l7 4v4c0 4.2-3 7.6-7 8.8C8 19.6 5 16.2 5 12V8l7-4z" stroke="#ffa657" stroke-width="1.6" fill="none" stroke-linejoin="round"/><path d="M8.5 12.5h2l1.2-2.8 1.6 5.2 1.2-2.4h1.5" stroke="#ffa657" stroke-width="1.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
        "tags": [("RV1106", "#1d2d44", "#79c0ff"), ("PyTorch", "#3a1e1c", "#ff7b72"), ("YOLO", "#1c2d4d", "#58a6ff"), ("QML", "#163322", "#56d364")],
    },
    {
        "alias": "r3",
        "repo": "zRTOS-CortexM3-BareMetal",
        "title": "zRTOS-CortexM3",
        "file": "proj-zrtos.svg",
        "fallback_desc": "Preemptive RTOS kernel built from scratch for STM32F103 (SVC/PendSV).",
        "icon_bg": "#2e1e38",
        "icon_path": '<rect x="7" y="7" width="10" height="10" rx="2" stroke="#d2a8ff" stroke-width="1.5" fill="none"/><path d="M10 4v3M14 4v3M10 17v3M14 17v3M4 10h3M4 14h3M17 10h3M17 14h3" stroke="#d2a8ff" stroke-width="1.5" stroke-linecap="round"/>',
        "tags": [("STM32", "#1d2d44", "#79c0ff"), ("C", "#1f2937", "#a5d6ff"), ("ARM M3", "#2e1e38", "#d2a8ff"), ("CMake", "#163322", "#56d364")],
    },
]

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
          }
        }
      }
    }
    r1: repository(name: "NCKH_2026_AIOT") { description stargazerCount forkCount }
    r2: repository(name: "VitalGuard_Multimodal_EdgeAI") { description stargazerCount forkCount }
    r3: repository(name: "zRTOS-CortexM3-BareMetal") { description stargazerCount forkCount }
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
    dt = datetime.date.fromisoformat(d_str)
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


def make_project_svg(cfg, repo_info):
    info = repo_info or {}
    desc = (info.get("description") or cfg["fallback_desc"]).strip()
    lines = textwrap.wrap(desc, width=42)[:3]
    stars = info.get("stargazerCount", 0)
    forks = info.get("forkCount", 0)

    desc_svg = "\n".join(
        f'  <text x="18" y="{67 + i * 16}" font-size="11" fill="#8b949e" font-family="{FONT}">{html.escape(line)}</text>'
        for i, line in enumerate(lines)
    )

    pills = []
    px = 18
    for label, bg, fg in cfg["tags"]:
        pw = max(36, int(len(label) * 6.5 + 14))
        pills.append(
            f'  <rect x="{px}" y="114" width="{pw}" height="20" rx="5" fill="{bg}"/>'
            f'<text x="{px + pw / 2:.1f}" y="128" font-size="10.5" font-weight="600" text-anchor="middle" fill="{fg}" font-family="{FONT}">{html.escape(label)}</text>'
        )
        px += pw + 6

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="320" height="176" viewBox="0 0 320 176">
  <rect x="0.5" y="0.5" width="319" height="175" rx="10" fill="#161b22" stroke="#30363d"/>
  <rect x="18" y="16" width="28" height="28" rx="7" fill="{cfg['icon_bg']}"/>
  <g transform="translate(20,18)">{cfg['icon_path']}</g>
  <text x="55" y="35" font-size="13.5" font-weight="600" fill="#f0f6fc" font-family="{FONT}">{html.escape(cfg['title'])}</text>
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
    (OUT_DIR / cfg["file"]).write_text(svg, encoding="utf-8")


def make_streak_svg(cal):
    all_days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    total = cal["totalContributions"]
    days, best_len, best_s, best_e, curr_len, curr_s, curr_e = calc_streaks(all_days)

    total_range = f"{fmt_date(days[0]['date'])} - Present" if days else ""
    curr_range = fmt_range(curr_s, curr_e) if curr_len else "No active streak"
    best_range = fmt_range(best_s, best_e) if best_len else "No streak yet"

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="440" height="170" viewBox="0 0 440 170">
  <rect x="0.5" y="0.5" width="439" height="169" rx="10" fill="#161b22" stroke="#30363d"/>
  <line x1="147" y1="26" x2="147" y2="144" stroke="#30363d"/>
  <line x1="293" y1="26" x2="293" y2="144" stroke="#30363d"/>

  <text x="73.5" y="75" font-size="28" font-weight="700" text-anchor="middle" fill="#f0f6fc" font-family="{FONT}">{total:,}</text>
  <text x="73.5" y="102" font-size="11.5" font-weight="600" text-anchor="middle" fill="#e6edf3" font-family="{FONT}">Total Contributions</text>
  <text x="73.5" y="121" font-size="9" text-anchor="middle" fill="#8b949e" font-family="{FONT}">{html.escape(total_range)}</text>

  <circle cx="220" cy="66" r="31" fill="none" stroke="#f97316" stroke-width="3.5"/>
  <circle cx="220" cy="35" r="9.5" fill="#161b22"/>
  <path d="M220 26.5c.8 2.6 4.2 4.3 4.2 8a4.2 4.2 0 1 1-8.4 0c0-1.9.9-3.6 2.1-4.8-.1 1.2.4 2.1 1.1 2.5-.3-2 .2-4 1-5.7z" fill="#f97316"/>
  <text x="220" y="75" font-size="26" font-weight="700" text-anchor="middle" fill="#f0f6fc" font-family="{FONT}">{curr_len}</text>
  <text x="220" y="118" font-size="11.5" font-weight="600" text-anchor="middle" fill="#fb923c" font-family="{FONT}">Current Streak</text>
  <text x="220" y="136" font-size="9" text-anchor="middle" fill="#8b949e" font-family="{FONT}">{html.escape(curr_range)}</text>

  <text x="366.5" y="75" font-size="28" font-weight="700" text-anchor="middle" fill="#f0f6fc" font-family="{FONT}">{best_len}</text>
  <text x="366.5" y="102" font-size="11.5" font-weight="600" text-anchor="middle" fill="#e6edf3" font-family="{FONT}">Longest Streak</text>
  <text x="366.5" y="121" font-size="9" text-anchor="middle" fill="#8b949e" font-family="{FONT}">{html.escape(best_range)}</text>
</svg>
"""
    (OUT_DIR / "streak.svg").write_text(svg, encoding="utf-8")


def main():
    user = fetch_github_data()
    cal = user["contributionsCollection"]["contributionCalendar"]
    for cfg in PROJECTS:
        make_project_svg(cfg, user.get(cfg["alias"]))
    make_streak_svg(cal)


if __name__ == "__main__":
    main()
