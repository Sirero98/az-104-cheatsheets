#!/usr/bin/env python3
"""Build a self-contained bilingual searchable web app in docs/index.html for GitHub Pages."""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as bld

REPO_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = REPO_DIR / "docs"


def extract_body(html_text: str) -> str:
    m = re.search(r"<body[^>]*>(.*?)</body>", html_text, re.S)
    body = m.group(1).strip() if m else html_text
    body = re.sub(r"(<table\b.*?</table>)", r"<div class='tbl-wrap'>\1</div>", body, flags=re.S)
    return body


def main():
    parsed = bld.verify_sources()
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    (DOCS_DIR / ".nojekyll").write_text("", encoding="utf-8")

    payload = {"en": [], "es": [], "domains": bld.DOMAINS}
    for lang in ("en", "es"):
        for info in parsed[lang]:
            raw = info["path"].read_text(encoding="utf-8")
            payload[lang].append({
                "code": info["code"],
                "domain": info["domain"],
                "stem": info["stem"],
                "title": bld.short_topic_label(info["h1"]),
                "pdf": f"https://github.com/Sirero98/az-104-cheatsheets/raw/main/{lang}/{info['stem']}.pdf",
                "html": extract_body(raw),
            })

    data_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AZ-104 Cheatsheets · Microsoft Azure Administrator (EN / ES)</title>
<style>
:root {{
  --bg: #f6f8fb; --panel: #ffffff; --text: #1a1a1a; --muted: #5b6577;
  --brand: #0b3d91; --brand-dark: #0b2a5c; --accent: #2e75d6;
  --th-bg: #dce6f5; --even-bg: #f5f8fc; --border: #cbd5e1; --pre-bg: #f2f4f7; --code-bg: #eef3fb;
}}
[data-theme="dark"] {{
  --bg: #0f172a; --panel: #1e293b; --text: #e2e8f0; --muted: #94a3b8;
  --brand: #60a5fa; --brand-dark: #93c5fd; --accent: #3b82f6;
  --th-bg: #1e3a5f; --even-bg: #172133; --border: #334155; --pre-bg: #0b1220; --code-bg: #172554;
}}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Verdana, sans-serif; background: var(--bg); color: var(--text); }}
header {{
  position: sticky; top: 0; z-index: 20; background: var(--panel); border-bottom: 1px solid var(--border);
  padding: 10px 18px; display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between;
}}
.brand {{ font-weight: 700; color: var(--brand); font-size: 16px; display: flex; align-items: center; gap: 8px; }}
.controls {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
input[type="search"] {{
  padding: 7px 12px; border: 1px solid var(--border); border-radius: 6px; min-width: 240px;
  background: var(--bg); color: var(--text); font-size: 13px;
}}
button, a.btn {{
  padding: 6px 11px; border: 1px solid var(--border); border-radius: 6px; background: var(--panel);
  color: var(--text); font-size: 12.5px; font-weight: 600; cursor: pointer; text-decoration: none;
}}
button.active {{ background: var(--accent); color: #fff; border-color: var(--accent); }}
.layout {{ display: grid; grid-template-columns: 295px 1fr; min-height: calc(100vh - 56px); }}
aside {{
  background: var(--panel); border-right: 1px solid var(--border); padding: 12px;
  overflow-y: auto; max-height: calc(100vh - 56px); position: sticky; top: 56px;
}}
.dom-hdr {{ font-size: 11px; font-weight: 700; text-transform: uppercase; color: var(--muted); margin: 12px 4px 5px; }}
.nav-item {{
  display: block; width: 100%; text-align: left; padding: 7px 9px; margin-bottom: 3px;
  border-radius: 6px; border: none; background: transparent; color: var(--text); font-size: 12.5px; font-weight: 500;
}}
.nav-item:hover {{ background: var(--even-bg); }}
.nav-item.active {{ background: var(--th-bg); color: var(--brand-dark); font-weight: 700; }}
main {{ padding: 22px 28px 60px; max-width: 1120px; width: 100%; margin: 0 auto; }}
.sheet-card {{ background: var(--panel); border: 1px solid var(--border); border-radius: 10px; padding: 22px 26px; margin-bottom: 22px; }}
.sheet-card h1 {{ font-size: 20px; color: var(--brand); border-bottom: 2px solid var(--brand); padding-bottom: 7px; margin: 0 0 14px; }}
.sheet-card h2 {{ font-size: 15px; color: var(--brand); border-left: 3.5px solid var(--accent); padding-left: 9px; margin: 18px 0 9px; }}
.sheet-card strong, .sheet-card b {{ color: var(--brand-dark); }}
.sheet-card p, .sheet-card li {{ font-size: 13.5px; line-height: 1.5; }}
.sheet-card code {{ font-family: Menlo, Monaco, monospace; font-size: 0.92em; background: var(--code-bg); padding: 1px 5px; border-radius: 4px; }}
.sheet-card pre code {{ background: transparent; padding: 0; font-size: 1em; }}
.tbl-wrap {{ overflow-x: auto; margin: 10px 0; }}
.sheet-card table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; min-width: 540px; }}
.sheet-card th {{ background: var(--th-bg); color: var(--brand-dark); text-align: left; padding: 7px 9px; border: 1px solid var(--border); }}
.sheet-card td {{ padding: 6px 9px; border: 1px solid var(--border); vertical-align: top; }}
.sheet-card tbody tr:nth-child(even) td {{ background: var(--even-bg); }}
.sheet-card pre {{ background: var(--pre-bg); border: 1px solid var(--border); border-radius: 6px; padding: 11px 13px; font-size: 12px; line-height: 1.45; overflow-x: auto; font-family: Menlo, Monaco, monospace; }}
mark {{ background: #fde047; color: #111827; padding: 0 2px; border-radius: 2px; }}
@media (max-width: 860px) {{
  .layout {{ grid-template-columns: 1fr; }}
  aside {{ position: static; max-height: none; border-right: none; border-bottom: 1px solid var(--border); }}
  main {{ padding: 14px; }}
  .sheet-card {{ padding: 15px; }}
}}
</style>
</head>
<body>
<header>
  <div class="brand">🛠️ AZ-104 Cheatsheets</div>
  <div class="controls">
    <input id="q" type="search" placeholder="Search all 18 cheatsheets (Ctrl+K)..." aria-label="Search">
    <button id="btn-en" class="active" onclick="setLang('en')">🇬🇧 EN</button>
    <button id="btn-es" onclick="setLang('es')">🇪🇸 ES</button>
    <button onclick="toggleTheme()">🌓 Theme</button>
    <a id="dl-all" class="btn" href="https://github.com/Sirero98/az-104-cheatsheets/raw/main/en/AZ-104-cheatsheets-complete-EN.pdf" target="_blank">⬇ PDF</a>
    <a id="dl-anki" class="btn" href="https://github.com/Sirero98/az-104-cheatsheets/raw/main/anki/AZ-104-Flashcards-EN.apkg" target="_blank">🗂 Anki</a>
  </div>
</header>
<div class="layout">
  <aside id="sidebar"></aside>
  <main id="content"></main>
</div>
<script>
const DATA = {data_json};
let lang = 'en';
let currentIdx = 0;

function setLang(l) {{
  lang = l;
  document.getElementById('btn-en').classList.toggle('active', l === 'en');
  document.getElementById('btn-es').classList.toggle('active', l === 'es');
  document.getElementById('dl-all').href = l === 'en'
    ? 'https://github.com/Sirero98/az-104-cheatsheets/raw/main/en/AZ-104-cheatsheets-complete-EN.pdf'
    : 'https://github.com/Sirero98/az-104-cheatsheets/raw/main/es/AZ-104-cheatsheets-completo.pdf';
  document.getElementById('dl-anki').href = `https://github.com/Sirero98/az-104-cheatsheets/raw/main/anki/AZ-104-Flashcards-${{l.toUpperCase()}}.apkg`;
  document.getElementById('q').placeholder = l === 'en' ? 'Search all 18 cheatsheets (Ctrl+K)...' : 'Buscar en las 18 cheatsheets (Ctrl+K)...';
  render();
}}

function toggleTheme() {{
  const cur = document.documentElement.getAttribute('data-theme');
  document.documentElement.setAttribute('data-theme', cur === 'dark' ? 'light' : 'dark');
}}

function selectSheet(idx) {{
  currentIdx = idx;
  document.getElementById('q').value = '';
  render();
  window.scrollTo({{ top: 0, behavior: 'smooth' }});
}}

function highlightHTML(htmlStr, query) {{
  if (!query) return htmlStr;
  const esc = query.replace(/[.*+?^${{}}()|[\\]\\\\]/g, '\\\\$&');
  const re = new RegExp(`(>[^<]*?)(${{esc}})`, 'gi');
  return htmlStr.replace(re, '$1<mark>$2</mark>');
}}

function render() {{
  const items = DATA[lang];
  const q = document.getElementById('q').value.trim();
  const sb = document.getElementById('sidebar');
  let sbHtml = '';
  for (const [dKey, dTitle] of DATA.domains[lang]) {{
    sbHtml += `<div class="dom-hdr">${{dTitle.split('·')[0].trim()}} · ${{dTitle.split('·')[1]?.split('(')[0]?.trim() || ''}}</div>`;
    items.forEach((it, idx) => {{
      if (it.domain !== dKey) return;
      const active = !q && idx === currentIdx ? 'active' : '';
      sbHtml += `<button class="nav-item ${{active}}" onclick="selectSheet(${{idx}})">${{it.title}}</button>`;
    }});
  }}
  sb.innerHTML = sbHtml;

  const main = document.getElementById('content');
  if (!q) {{
    const it = items[currentIdx] || items[0];
    main.innerHTML = `<div class="sheet-card">${{it.html}}</div>`;
  }} else {{
    const ql = q.toLowerCase();
    const matches = items.filter(it => it.html.toLowerCase().includes(ql));
    if (!matches.length) {{
      main.innerHTML = `<div class="sheet-card"><p>${{lang === 'en' ? 'No matches found.' : 'Sin resultados.'}}</p></div>`;
    }} else {{
      main.innerHTML = matches.map(it => `<div class="sheet-card">${{highlightHTML(it.html, q)}}</div>`).join('');
    }}
  }}
}}

document.getElementById('q').addEventListener('input', render);
window.addEventListener('keydown', e => {{
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {{
    e.preventDefault();
    document.getElementById('q').focus();
  }}
}});
render();
</script>
</body>
</html>
"""
    (DOCS_DIR / "index.html").write_text(page, encoding="utf-8")
    print(f"[WEB OK] docs/index.html generated ({len(page) // 1024} KB)")


if __name__ == "__main__":
    main()
