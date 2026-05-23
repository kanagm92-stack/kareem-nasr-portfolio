#!/usr/bin/env python3
"""
main_agent.py — Orchestrator Script for my_portfolio_project
=============================================================

Usage:
    python main_agent.py --help          Show help
    python main_agent.py --show-cv       Open CV in browser
    python main_agent.py --show-portfolio Open portfolio in browser
    python main_agent.py --update-data   Interactive update of data.json
    python main_agent.py --rebuild       Rebuild CV HTML from JSON data
"""

import json
import os
import sys
import webbrowser

# ── Paths ────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CV_DIR = os.path.join(BASE_DIR, "cv")
PORTFOLIO_DIR = os.path.join(BASE_DIR, "portfolio")
DATA_FILE = os.path.join(CV_DIR, "data.json")
CV_HTML = os.path.join(CV_DIR, "template.html")
PORTFOLIO_HTML = os.path.join(PORTFOLIO_DIR, "index.html")
IMAGES_DIR = os.path.join(PORTFOLIO_DIR, "images")


# ── Helpers ──────────────────────────────────────────────────────────────
def load_data() -> dict:
    """Load cv/data.json and return as dictionary."""
    if not os.path.exists(DATA_FILE):
        print(f"[!] Data file not found: {DATA_FILE}")
        sys.exit(1)
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data: dict) -> None:
    """Save dictionary back to cv/data.json with pretty formatting."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"[✓] Data saved to {DATA_FILE}")


def file_size_mb(path: str) -> float:
    """Return file size in megabytes."""
    return os.path.getsize(path) / (1024 * 1024)


# ── Commands ─────────────────────────────────────────────────────────────
def cmd_show_cv() -> None:
    """Open the CV HTML in the default browser."""
    if not os.path.exists(CV_HTML):
        print(f"[!] CV HTML not found: {CV_HTML}")
        print("    Run 'python main_agent.py --rebuild' to generate it.")
        return
    webbrowser.open(f"file://{os.path.abspath(CV_HTML)}")
    print(f"[✓] Opened CV in browser")


def cmd_show_portfolio() -> None:
    """Open the portfolio HTML in the default browser."""
    if not os.path.exists(PORTFOLIO_HTML):
        print(f"[!] Portfolio HTML not found: {PORTFOLIO_HTML}")
        return
    webbrowser.open(f"file://{os.path.abspath(PORTFOLIO_HTML)}")
    print(f"[✓] Opened portfolio in browser")


def cmd_update_data() -> None:
    """Interactive CLI update for data.json fields."""
    data = load_data()
    print("=== Update CV Data (data.json) ===\n")

    info = data["personal_info"]

    current = info["name"]
    new = input(f"Name [{current}]: ").strip()
    if new:
        info["name"] = new

    current = info["title"]
    new = input(f"Title [{current}]: ").strip()
    if new:
        info["title"] = new

    current = info["email"]
    new = input(f"Email [{current}]: ").strip()
    if new:
        info["email"] = new

    current = info["phone"]
    new = input(f"Phone [{current}]: ").strip()
    if new:
        info["phone"] = new

    current = info["location"]
    new = input(f"Location [{current}]: ").strip()
    if new:
        info["location"] = new

    save_data(data)
    print("\n[✓] Data updated. Run '--rebuild' to regenerate CV HTML.")


def cmd_rebuild() -> None:
    """Rebuild CV HTML from JSON data (two-column designer layout with animations)."""
    data = load_data()
    print("[*] Rebuilding CV HTML from data.json...")

    info = data["personal_info"]
    summary = data["professional_summary"]
    comps = data["core_competencies"]
    sw = data["technical_skills"]["design_software"]

    # Helper: competency percentage from proficiency label
    def pct(level: str) -> int:
        return {"Expert": 95, "Advanced": 80, "Intermediate": 65, "Beginner": 45}.get(level, 80)

    # ── Sidebar: Contact ──
    contact_lines = (
        f'          <div class="contact-item">\n'
        f'            <span class="icon">✉</span>\n'
        f'            <span><span class="label">Email</span><br>{info["email"]}</span>\n'
        f'          </div>\n'
        f'          <div class="contact-item">\n'
        f'            <span class="icon">📞</span>\n'
        f'            <span><span class="label">Phone</span><br>{info["phone"]}</span>\n'
        f'          </div>\n'
        f'          <div class="contact-item">\n'
        f'            <span class="icon">📍</span>\n'
        f'            <span><span class="label">Location</span><br>{info["location"]}</span>\n'
        f'          </div>\n'
        f'          <div class="contact-item">\n'
        f'            <span class="icon">🌍</span>\n'
        f'            <span><span class="label">Nationality</span><br>{info["nationality"]}</span>\n'
        f'          </div>\n'
        f'          <div class="contact-item">\n'
        f'            <span class="icon">💼</span>\n'
        f'            <span><span class="label">Portfolio</span><br><a href="{info["portfolio_url"]}" target="_blank" style="color:var(--charcoal);text-decoration:none;border-bottom:1px dashed var(--terracotta);">Visit Website →</a></span>\n'
        f'          </div>\n'
    )

    # ── Sidebar: Software skill bars ──
    skill_bars = ""
    for s in sw:
        pp = pct(s["proficiency"])
        skill_bars += (
            f'          <div class="skill-bar-group">\n'
            f'            <div class="skill-bar-label">\n'
            f'              <span class="name">{s["name"]}</span>\n'
            f'              <span class="pct">{pp}%</span>\n'
            f'            </div>\n'
            f'            <div class="skill-bar-track">\n'
            f'              <div class="skill-bar-fill" data-width="{pp}"></div>\n'
            f'            </div>\n'
            f'          </div>\n'
        )

    # ── Sidebar: Languages ──
    lang_html = "\n".join(
        f'          <div class="lang-item"><strong>{l["name"]}</strong> <span class="level">— {l["level"]}</span></div>'
        for l in data["languages"]
    )

    # ── Sidebar: Competency tags ──
    comp_tags = "\n".join(
        f'            <span class="comp-tag">{c}</span>' for c in comps
    )

    # ── Experience ──
    exp_blocks = []
    for exp in data["experience"]:
        bullets = "\n".join(
            f'            <li>{h}</li>' for h in exp["highlights"]
        )
        exp_blocks.append(
            f'        <div class="exp-item">\n'
            f'          <div class="exp-header">\n'
            f'            <div class="exp-title">{exp["title"]}</div>\n'
            f'            <div class="exp-company">{exp["company"]}</div>\n'
            f'            <div class="exp-meta">{exp["period"]} · {exp["location"]}</div>\n'
            f'          </div>\n'
            f'          <ul>\n{bullets}\n          </ul>\n'
            f'        </div>\n'
        )
    exp_html = "\n".join(exp_blocks)

    # ── Education ──
    edu = data["education"][0]
    edu_html = (
        f'        <div class="edu-item">\n'
        f'          <span class="edu-degree">{edu["degree"]}</span>\n'
        f'          <span class="edu-meta">{edu["period"]} · {edu["location"]}</span>\n'
        f'        </div>\n'
        f'        <div style="font-size:0.84rem;color:var(--warm-gray);margin-top:2px;">{edu["institution"]}</div>\n'
    )

    # ── Projects ──
    proj = data["projects"][0]
    proj_html = (
        f'        <div class="exp-item" style="border-left:none;padding-left:0;margin-bottom:0;">\n'
        f'          <div class="exp-header">\n'
        f'            <div class="exp-title">{proj["name"]}</div>\n'
        f'            <div class="exp-company">{proj["role"]}</div>\n'
        f'            <div class="exp-meta">{proj["period"]}</div>\n'
        f'          </div>\n'
        f'          <ul>\n            <li>{proj["description"]}</li>\n          </ul>\n'
        f'        </div>\n'
    )

    # ── Sidebar competencies: convert grid div items to tags ──
    # comps is a string of <div class="item">...</div> — extract text for tags
    # For rebuild, we use the full list from core_competencies directly

    # ── Build the two-column animated HTML ──
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{info["name"]} — {info["title"]} CV</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&display=swap" rel="stylesheet">
  <style>
    :root {{
      --cream: #faf7f2; --cream-dark: #f3ede6;
      --terracotta: #c97d60; --bronze: #b8860b;
      --charcoal: #3d3534; --warm-gray: #6b5e5a;
    }}
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: 'Inter', sans-serif; background: #e8e2da; color: var(--charcoal); line-height: 1.65; padding: 32px 16px; }}
    .container {{ max-width: 920px; margin: 0 auto; background: var(--cream); box-shadow: 0 4px 24px rgba(61,53,52,0.06); border-radius: 6px; overflow: hidden; display: flex; flex-wrap: wrap; }}
    .sidebar {{ width: 34%; background: var(--cream-dark); padding: 40px 28px; border-right: 1px solid rgba(201,125,96,0.15); }}
    .sidebar-inner {{ position: sticky; top: 20px; }}
    .profile-mono {{ width: 120px; height: 120px; border-radius: 50%; background: linear-gradient(135deg, var(--terracotta), var(--bronze)); display: flex; align-items: center; justify-content: center; font-size: 2.6rem; font-weight: 600; color: #fff; font-family: 'Cormorant Garamond', serif; margin: 0 auto 20px; box-shadow: 0 6px 20px rgba(201,125,96,0.25); animation: fadeSlideIn 0.8s ease forwards; }}
    @keyframes fadeSlideIn {{ 0% {{ opacity: 0; transform: translateX(-30px); }} 100% {{ opacity: 1; transform: translateX(0); }} }}
    .sb-section {{ margin-bottom: 28px; opacity: 0; transform: translateX(-24px); animation: fadeSlideIn 0.6s ease forwards; }}
    .sb-section:nth-child(2) {{ animation-delay: 0.1s; }}
    .sb-section:nth-child(3) {{ animation-delay: 0.2s; }}
    .sb-section:nth-child(4) {{ animation-delay: 0.3s; }}
    .sb-section:nth-child(5) {{ animation-delay: 0.4s; }}
    .sb-title {{ font-family: 'Cormorant Garamond', serif; font-size: 1rem; font-weight: 600; color: var(--terracotta); text-transform: uppercase; letter-spacing: 2px; margin-bottom: 12px; padding-bottom: 6px; position: relative; }}
    .sb-title::after {{ content: ''; position: absolute; bottom: 0; left: 0; width: 30px; height: 2px; background: var(--bronze); }}
    .contact-item {{ display: flex; gap: 10px; font-size: 0.82rem; color: var(--warm-gray); padding: 5px 0; align-items: flex-start; }}
    .contact-item .icon {{ width: 18px; text-align: center; flex-shrink: 0; color: var(--terracotta); font-size: 0.85rem; }}
    .contact-item .label {{ font-weight: 600; color: var(--charcoal); }}
    .skill-bar-group {{ margin-bottom: 6px; }}
    .skill-bar-label {{ display: flex; justify-content: space-between; font-size: 0.8rem; margin-bottom: 3px; }}
    .skill-bar-label .name {{ color: var(--charcoal); font-weight: 500; }}
    .skill-bar-label .pct {{ color: var(--warm-gray); font-size: 0.75rem; }}
    .skill-bar-track {{ width: 100%; height: 5px; background: rgba(201,125,96,0.12); border-radius: 3px; overflow: hidden; }}
    .skill-bar-fill {{ height: 100%; border-radius: 3px; background: linear-gradient(90deg, var(--terracotta), var(--bronze)); width: 0; transition: width 1.2s cubic-bezier(0.4, 0, 0.2, 1); }}
    .comp-tags {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    .comp-tag {{ padding: 4px 12px; background: rgba(201,125,96,0.08); border: 1px solid rgba(201,125,96,0.25); border-radius: 20px; font-size: 0.72rem; color: var(--charcoal); font-weight: 500; opacity: 0; transform: scale(0.85); animation: tagPop 0.4s ease forwards; }}
    .comp-tag:nth-child(1) {{ animation-delay: 0.1s; }}
    .comp-tag:nth-child(2) {{ animation-delay: 0.15s; }}
    .comp-tag:nth-child(3) {{ animation-delay: 0.2s; }}
    .comp-tag:nth-child(4) {{ animation-delay: 0.25s; }}
    .comp-tag:nth-child(5) {{ animation-delay: 0.3s; }}
    .comp-tag:nth-child(6) {{ animation-delay: 0.35s; }}
    .comp-tag:nth-child(7) {{ animation-delay: 0.4s; }}
    .comp-tag:nth-child(8) {{ animation-delay: 0.45s; }}
    @keyframes tagPop {{ 0% {{ opacity: 0; transform: scale(0.85); }} 100% {{ opacity: 1; transform: scale(1); }} }}
    .lang-item {{ font-size: 0.85rem; padding: 4px 0; color: var(--charcoal); }}
    .lang-item strong {{ color: var(--terracotta); font-weight: 600; }}
    .lang-item .level {{ color: var(--warm-gray); font-size: 0.8rem; }}
    .main {{ width: 66%; padding: 40px 40px 36px; }}
    .cv-header {{ margin-bottom: 28px; opacity: 0; animation: fadeSlideIn 0.7s ease forwards; }}
    .cv-header h1 {{ font-family: 'Cormorant Garamond', serif; font-size: 2.6rem; font-weight: 700; color: var(--charcoal); letter-spacing: -0.5px; margin-bottom: 2px; }}
    .cv-header .title {{ font-size: 1rem; font-weight: 500; color: var(--terracotta); margin-bottom: 10px; }}
    .header-line {{ position: relative; height: 3px; margin-top: 4px; overflow: hidden; }}
    .header-line::before {{ content: ''; position: absolute; left: 0; top: 0; height: 100%; width: 100%; background: linear-gradient(90deg, var(--terracotta), var(--bronze), transparent); animation: lineDraw 1s ease forwards; transform-origin: left; }}
    @keyframes lineDraw {{ 0% {{ transform: scaleX(0); }} 100% {{ transform: scaleX(1); }} }}
    .cv-section {{ margin-bottom: 26px; opacity: 0; transform: translateY(20px); transition: opacity 0.6s ease, transform 0.6s ease; }}
    .cv-section.visible {{ opacity: 1; transform: translateY(0); }}
    .cv-section-title {{ font-family: 'Cormorant Garamond', serif; font-size: 1.1rem; font-weight: 600; color: var(--charcoal); text-transform: uppercase; letter-spacing: 2.5px; margin-bottom: 14px; padding-bottom: 8px; position: relative; overflow: hidden; }}
    .cv-section-title::after {{ content: ''; position: absolute; bottom: 0; left: 0; width: 0; height: 2px; background: var(--terracotta); transition: width 0.7s ease; }}
    .cv-section.visible .cv-section-title::after {{ width: 50px; }}
    .summary-text {{ font-size: 0.88rem; color: var(--warm-gray); line-height: 1.8; }}
    .exp-item {{ position: relative; padding-left: 20px; padding-bottom: 22px; margin-bottom: 20px; border-left: 2px solid rgba(201,125,96,0.2); transition: border-color 0.6s ease; }}
    .exp-item:last-child {{ padding-bottom: 0; margin-bottom: 0; }}
    .exp-item.visible {{ border-left-color: var(--terracotta); }}
    .exp-item::before {{ content: ''; position: absolute; left: -5px; top: 4px; width: 8px; height: 8px; border-radius: 50%; background: var(--cream); border: 2px solid var(--terracotta); transition: background 0.4s ease, transform 0.4s ease; }}
    .exp-item.visible::before {{ background: var(--terracotta); transform: scale(1.15); }}
    .exp-header {{ margin-bottom: 6px; }}
    .exp-header .exp-title {{ font-weight: 600; font-size: 0.95rem; color: var(--charcoal); }}
    .exp-header .exp-company {{ font-weight: 500; color: var(--terracotta); font-size: 0.88rem; }}
    .exp-header .exp-meta {{ font-size: 0.75rem; color: var(--warm-gray); margin-top: 2px; }}
    .exp-item ul {{ list-style: none; padding: 0; }}
    .exp-item ul li {{ font-size: 0.84rem; color: var(--warm-gray); padding: 2px 0 2px 16px; position: relative; line-height: 1.6; }}
    .exp-item ul li::before {{ content: "—"; position: absolute; left: 0; color: var(--bronze); opacity: 0.5; }}
    .edu-item {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; padding: 4px 0; }}
    .edu-item .edu-degree {{ font-weight: 600; font-size: 0.9rem; color: var(--charcoal); }}
    .edu-item .edu-meta {{ font-size: 0.78rem; color: var(--warm-gray); }}
    .footer-note {{ text-align: center; padding: 14px; font-size: 0.75rem; color: var(--warm-gray); border-top: 1px solid rgba(201,125,96,0.12); margin-top: 8px; width: 100%; }}
    @media print {{
      body {{ background: #fff; padding: 0; font-size: 10pt; }}
      .container {{ box-shadow: none; border-radius: 0; }}
      .sidebar {{ border-right: 1px solid #ddd; }}
      .profile-mono {{ animation: none !important; }}
      .sb-section {{ animation: none !important; opacity: 1 !important; transform: none !important; }}
      .comp-tag {{ animation: none !important; opacity: 1 !important; transform: none !important; }}
      .cv-section {{ opacity: 1 !important; transform: none !important; }}
      .exp-item {{ border-left-color: #ccc !important; }}
      .exp-item::before {{ background: #ccc !important; }}
      .header-line::before {{ animation: none !important; }}
      .cv-section-title::after {{ width: 50px !important; }}
    }}
    @media (max-width: 700px) {{
      .sidebar {{ width: 100%; border-right: none; border-bottom: 1px solid rgba(201,125,96,0.15); }}
      .main {{ width: 100%; }}
      .cv-header h1 {{ font-size: 2rem; }}
    }}
  </style>
</head>
<body>
  <div class="container">
    <div class="sidebar">
      <div class="sidebar-inner">
        <div class="profile-mono">KN</div>
        <div class="sb-section">
          <div class="sb-title">Contact</div>
{contact_lines}
        </div>
        <div class="sb-section">
          <div class="sb-title">Software Skills</div>
{skill_bars}
        </div>
        <div class="sb-section">
          <div class="sb-title">Languages</div>
{lang_html}
        </div>
        <div class="sb-section">
          <div class="sb-title">Competencies</div>
          <div class="comp-tags">
{comp_tags}
          </div>
        </div>
      </div>
    </div>
    <div class="main">
      <div class="cv-header">
        <h1>{info["name"]}</h1>
        <div class="title">{info["title"]}</div>
        <div class="header-line"></div>
      </div>
      <div class="cv-section">
        <div class="cv-section-title">Professional Summary</div>
        <p class="summary-text">{summary}</p>
      </div>
      <div class="cv-section">
        <div class="cv-section-title">Experience</div>
{exp_html}
      </div>
      <div class="cv-section">
        <div class="cv-section-title">Education</div>
{edu_html}
      </div>
      <div class="cv-section">
        <div class="cv-section-title">Entrepreneurial Project</div>
{proj_html}
      </div>
      <div class="footer-note">Online Portfolio & LinkedIn available upon request</div>
    </div>
  </div>
  <script>
    const obs = new IntersectionObserver((entries) => {{
      entries.forEach(entry => {{
        if (entry.isIntersecting) {{
          entry.target.classList.add('visible');
          entry.target.querySelectorAll('.skill-bar-fill').forEach(b => {{
            const w = b.getAttribute('data-width');
            if (w) b.style.width = w + '%';
          }});
        }}
      }});
    }}, {{ threshold: 0.15, rootMargin: '0px 0px -30px 0px' }});
    document.querySelectorAll('.cv-section, .exp-item').forEach(el => obs.observe(el));
    const sbObs = new IntersectionObserver((entries) => {{
      entries.forEach(entry => {{
        if (entry.isIntersecting) {{
          entry.target.querySelectorAll('.skill-bar-fill').forEach(b => {{
            const w = b.getAttribute('data-width');
            if (w) b.style.width = w + '%';
          }});
        }}
      }});
    }}, {{ threshold: 0.3 }});
    document.querySelectorAll('.sb-section').forEach(el => sbObs.observe(el));
  </script>
</body>
</html>
"""

    with open(CV_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[✓] CV HTML rebuilt: {CV_HTML} ({file_size_mb(CV_HTML):.2f} MB)")
    if os.path.exists(PORTFOLIO_HTML):
        print(f"[✓] Portfolio HTML found: {PORTFOLIO_HTML} ({file_size_mb(PORTFOLIO_HTML):.2f} MB)")
    print("[✓] Rebuild complete.")


def cmd_help() -> None:
    """Print help message."""
    print(__doc__)


def main() -> None:
    """Main entry point — parse arguments and dispatch."""
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        cmd_help()
        return

    command = sys.argv[1]
    commands = {
        "--show-cv": cmd_show_cv,
        "--show-portfolio": cmd_show_portfolio,
        "--update-data": cmd_update_data,
        "--rebuild": cmd_rebuild,
        "--help": cmd_help,
    }

    if command in commands:
        commands[command]()
    else:
        print(f"[!] Unknown command: {command}")
        print("    Use 'python main_agent.py --help' for available commands.")


if __name__ == "__main__":
    main()