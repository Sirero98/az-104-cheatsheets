#!/usr/bin/env python3
"""Build individual AZ-104 cheatsheet PDFs and unified complete PDFs (EN & ES).

Features:
- Validates EN <-> ES structural parity (--verify-only for CI).
- Renders clean A4 PDFs from src/{en,es}/*.html using headless Chrome/Chromium.
- Adds running footers (topic, CC BY-NC 4.0 repo attribution, Page X of N).
- Generates a Cover + Interactive Clickable Table of Contents grouped by the
  5 official AZ-104 exam domains for the complete PDFs.
- Injects 2-level hierarchical PDF Bookmarks/Outlines and [^ TOC] back-links.
"""

import argparse
import glob
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_DIR / "src"

CHEATSHEET_ORDER = [
    ("00", "cheatsheet-00-", "strategy"),
    ("01", "cheatsheet-01-", "d1"),
    ("02", "cheatsheet-02-", "d1"),
    ("03", "cheatsheet-03-", "d1"),
    ("04", "cheatsheet-04-", "d2"),
    ("05", "cheatsheet-05-", "d2"),
    ("06", "cheatsheet-06-", "d2"),
    ("07", "cheatsheet-07-", "d3"),
    ("08", "cheatsheet-08-", "d3"),
    ("09", "cheatsheet-09-", "d3"),
    ("10", "cheatsheet-10-", "d3"),
    ("11", "cheatsheet-11-", "d3"),
    ("12", "cheatsheet-12-", "d4"),
    ("13", "cheatsheet-13-", "d4"),
    ("14", "cheatsheet-14-", "d4"),
    ("15", "cheatsheet-15-", "d5"),
    ("16", "cheatsheet-16-", "d5"),
    ("★", {"en": "cheatsheet-commands-cli-powershell", "es": "cheatsheet-comandos-cli-powershell"}, "d5"),
]

DOMAINS = {
    "en": [
        ("strategy", "00 · Exam Strategy, In-Exam Microsoft Learn & Admin Quick Reference"),
        ("d1", "Domain 1 · Manage Azure Identities and Governance (20–25 %)"),
        ("d2", "Domain 2 · Implement and Manage Storage (15–20 %)"),
        ("d3", "Domain 3 · Deploy and Manage Azure Compute Resources (20–25 %)"),
        ("d4", "Domain 4 · Implement and Manage Virtual Networking (15–20 %)"),
        ("d5", "Domain 5 · Monitor and Maintain Azure Resources + CLI / PowerShell (10–15 %)"),
    ],
    "es": [
        ("strategy", "00 · Estrategia de Examen, Microsoft Learn integrado y Referencia Rápida Admin"),
        ("d1", "Dominio 1 · Administrar Identidades y Gobernanza en Azure (20–25 %)"),
        ("d2", "Dominio 2 · Implementar y Administrar el Almacenamiento (15–20 %)"),
        ("d3", "Dominio 3 · Implementar y Administrar Recursos de Cómputo (20–25 %)"),
        ("d4", "Dominio 4 · Implementar y Administrar Redes Virtuales (15–20 %)"),
        ("d5", "Dominio 5 · Supervisar y Mantener Recursos de Azure + CLI / PowerShell (10–15 %)"),
    ],
}

COMPLETE_META = {
    "en": {
        "filename": "AZ-104-cheatsheets-complete-EN.pdf",
        "title": "AZ-104 Cheatsheets — Complete Study Guide (EN)",
        "h1": "AZ-104 · Microsoft Azure Administrator",
        "subtitle": "Complete Bilingual Administration Cheatsheets · Aligned with Microsoft Learn Study Guide",
        "badge": "18 Topic Cheatsheets · CLI & PowerShell · Exam Signals → Answers · Traps to Avoid",
        "toc_heading": "Interactive Table of Contents (Grouped by Official Exam Domain)",
        "tip": "Click any row below to jump directly to that cheatsheet, or click [^ TOC] at the top-right of any topic first page to return here.",
        "page_word": "Page",
        "pages_plural": "pages",
        "of_word": "of",
        "back_toc": "^ TOC",
        "toc_bookmark": "Table of Contents (By AZ-104 Domain)",
    },
    "es": {
        "filename": "AZ-104-cheatsheets-completo.pdf",
        "title": "AZ-104 Cheatsheets — Guía Completa de Estudio (ES)",
        "h1": "AZ-104 · Microsoft Azure Administrator",
        "subtitle": "Compendio Completo de Cheatsheets de Administración · Alineado con Microsoft Learn",
        "badge": "18 Cheatsheets Temáticas · CLI y PowerShell · Señales → Respuesta · Errores a Evitar",
        "toc_heading": "Índice Interactivo (Agrupado por Dominio Oficial del Examen)",
        "tip": "Haz clic en cualquier fila para saltar directamente al tema, o pulsa [^ Índice] arriba a la derecha al inicio de cada tema para volver aquí.",
        "page_word": "Pág.",
        "pages_plural": "págs.",
        "of_word": "de",
        "back_toc": "^ Índice",
        "toc_bookmark": "Índice General (Por Dominio AZ-104)",
    },
}


class StructureValidator(HTMLParser):
    VOID_TAGS = {"meta", "link", "col", "br", "hr", "img"}

    def __init__(self):
        super().__init__()
        self.stack = []
        self.h1_list = []
        self.h2_list = []
        self.table_count = 0
        self._capture = None
        self._buf = []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID_TAGS:
            self.stack.append(tag)
        if tag in ("h1", "h2"):
            self._capture = tag
            self._buf = []
        elif tag == "table":
            self.table_count += 1

    def handle_endtag(self, tag):
        if tag in self.VOID_TAGS:
            return
        if not self.stack or self.stack[-1] != tag:
            raise ValueError(f"Unbalanced closing tag </{tag}>; open stack={self.stack}")
        self.stack.pop()
        if tag == self._capture:
            text = re.sub(r"\s+", " ", "".join(self._buf)).strip()
            if tag == "h1":
                self.h1_list.append(text)
            elif tag == "h2":
                self.h2_list.append(text)
            self._capture = None

    def handle_data(self, data):
        if self._capture:
            self._buf.append(data)


def resolve_html_file(lang: str, prefix) -> Path:
    lang_prefix = prefix[lang] if isinstance(prefix, dict) else prefix
    pattern = str(SRC_DIR / lang / (lang_prefix + ("*.html" if not lang_prefix.endswith(".html") else "")))
    if not pattern.endswith(".html"):
        pattern += "*.html"
    matches = sorted(glob.glob(pattern))
    if len(matches) != 1:
        raise FileNotFoundError(f"Expected 1 HTML file for {lang}/{lang_prefix}, found: {matches}")
    return Path(matches[0])


def verify_sources(allow_missing_00: bool = False) -> dict:
    """Validate HTML tag balance and EN <-> ES structural parity."""
    parsed = {"en": [], "es": []}
    checked = 0
    for code, prefix, domain in CHEATSHEET_ORDER:
        if allow_missing_00 and code == "00":
            try:
                resolve_html_file("en", prefix)
            except FileNotFoundError:
                continue
        pair = {}
        for lang in ("en", "es"):
            p = resolve_html_file(lang, prefix)
            raw = p.read_text(encoding="utf-8")
            v = StructureValidator()
            v.feed(raw)
            if v.stack:
                raise ValueError(f"{p}: Unclosed HTML tags remaining: {v.stack}")
            if len(v.h1_list) != 1:
                raise ValueError(f"{p}: Expected exactly 1 <h1>, found {len(v.h1_list)}")
            pair[lang] = {
                "code": code,
                "domain": domain,
                "path": p,
                "stem": p.stem,
                "h1": v.h1_list[0],
                "h2s": v.h2_list,
                "tables": v.table_count,
            }
            parsed[lang].append(pair[lang])

        if len(pair["en"]["h2s"]) != len(pair["es"]["h2s"]):
            raise ValueError(
                f"Section count mismatch on {code}: EN has {len(pair['en']['h2s'])} <h2> vs ES {len(pair['es']['h2s'])}"
            )
        if pair["en"]["tables"] != pair["es"]["tables"]:
            raise ValueError(
                f"Table count mismatch on {code}: EN has {pair['en']['tables']} tables vs ES {pair['es']['tables']}"
            )
        checked += 1
    print(f"[VERIFY OK] All {checked} EN/ES cheatsheet pairs passed HTML & parity validation.")
    return parsed


def find_chrome() -> str:
    env_bin = os.environ.get("CHROME_BIN")
    if env_bin and os.path.exists(env_bin):
        return env_bin
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
    ]
    for c in candidates:
        if c and os.path.exists(c):
            return c
    raise RuntimeError("Could not locate Chrome/Chromium binary. Set CHROME_BIN.")


def chrome_render(chrome_bin: str, html_path: Path, pdf_out: Path, profile_dir: Path):
    cmd = [
        chrome_bin,
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--user-data-dir={profile_dir}",
        f"--print-to-pdf={pdf_out}",
        f"file://{html_path.resolve()}",
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def short_topic_label(h1_text: str) -> str:
    s = re.sub(r"^Cheatsheet\s+AZ-104\s*[—–-]\s*", "", h1_text).strip()
    return s[:38] + ("..." if len(s) > 38 else "")


def stamp_footer(page, left_text: str, right_text: str):
    import fitz

    w, h = page.rect.width, page.rect.height
    y_line = h - 24.0
    y_text = h - 15.0
    shape = page.new_shape()
    shape.draw_line(fitz.Point(36.75, y_line), fitz.Point(w - 36.75, y_line))
    shape.finish(color=(0.82, 0.85, 0.90), width=0.5)
    shape.commit()

    color = (0.40, 0.45, 0.53)
    center_text = "github.com/Sirero98/az-104-cheatsheets · CC BY-NC 4.0"
    page.insert_text(fitz.Point(36.75, y_text), left_text, fontsize=6.0, fontname="helv", color=color)
    cw = fitz.get_text_length(center_text, fontname="helv", fontsize=6.0)
    page.insert_text(fitz.Point((w - cw) / 2.0, y_text), center_text, fontsize=6.0, fontname="helv", color=color)
    rw = fitz.get_text_length(right_text, fontname="helv", fontsize=6.0)
    page.insert_text(fitz.Point(w - 36.75 - rw, y_text), right_text, fontsize=6.0, fontname="helv", color=color)


def extract_h2_positions(doc) -> list:
    """Return list of (page_index_0_based, h2_title, y0) inside a rendered PDF."""
    found = []
    for pno, page in enumerate(doc):
        for b in page.get_text("dict")["blocks"]:
            h2_lines = []
            h2_y0 = None
            for l in b.get("lines", []):
                spans = l.get("spans", [])
                if not spans:
                    continue
                max_sz = max(s["size"] for s in spans)
                if 9.2 <= max_sz <= 10.6 and l["bbox"][1] < page.rect.height - 42.0:
                    txt = "".join(s["text"] for s in spans).strip()
                    if len(txt) >= 3:
                        if h2_y0 is None:
                            h2_y0 = l["bbox"][1]
                        h2_lines.append(txt)
            if h2_lines:
                found.append((pno, " ".join(h2_lines), h2_y0))
    return found


def build_toc_html(lang: str, items_with_pages: list, total_pages: int) -> str:
    meta = COMPLETE_META[lang]
    by_domain = {}
    for it in items_with_pages:
        by_domain.setdefault(it["domain"], []).append(it)

    sections_html = []
    for dom_key, dom_title in DOMAINS[lang]:
        rows = []
        for it in by_domain.get(dom_key, []):
            clean_title = re.sub(r"^Cheatsheet\s+AZ-104\s*[—–-]\s*(?:\d+\s*·\s*)?", "", it["h1"]).strip()
            code_disp = "★" if it["code"].startswith("★") else it["code"]
            p_end = it["start_page"] + it["pages"] - 1
            p_label = f"{meta['page_word']} {it['start_page']}–{p_end}"
            marker = f"[[GOTO:{it['code']}]]"
            rows.append(
                f"<tr>"
                f"<td class='code'>{html.escape(code_disp)}</td>"
                f"<td class='topic'><strong>{html.escape(clean_title)}</strong><span class='marker'>{marker}</span></td>"
                f"<td class='pg'>{html.escape(p_label)}</td>"
                f"</tr>"
            )
        sections_html.append(
            f"<div class='dom-block'>"
            f"<h2>{html.escape(dom_title)}</h2>"
            f"<table><tbody>{''.join(rows)}</tbody></table>"
            f"</div>"
        )

    return f"""<!DOCTYPE html>
<html><head><meta charset='utf-8'>
<style>
@page {{ size: A4; margin: 11.5mm 13mm 13.5mm 13mm; }}
* {{ box-sizing: border-box; }}
body {{
  font-family: Verdana, Arial, sans-serif;
  color: #1a1a1a;
  margin: 0;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}}
.hero {{
  background: linear-gradient(135deg, #0b2a5c 0%, #0b3d91 65%, #1d5bbf 100%);
  color: #ffffff;
  padding: 11.5pt 14pt;
  border-radius: 5pt;
  margin-bottom: 6.5pt;
}}
.hero h1 {{
  margin: 0 0 2.5pt 0;
  font-size: 15.5pt;
  letter-spacing: 0.2pt;
}}
.hero .sub {{
  font-size: 7.8pt;
  color: #dce6f5;
  margin: 0 0 5.5pt 0;
}}
.hero .badge {{
  display: inline-block;
  background: rgba(255,255,255,0.16);
  border: 0.75pt solid rgba(255,255,255,0.32);
  color: #ffffff;
  font-size: 6.5pt;
  font-weight: bold;
  padding: 2pt 7pt;
  border-radius: 10pt;
}}
.toc-head {{
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin: 3.5pt 0 2pt 0;
}}
.toc-head span.t {{
  font-size: 8.3pt;
  font-weight: bold;
  color: #0b2a5c;
}}
.toc-head span.tot {{
  font-size: 6.7pt;
  color: #4b5563;
}}
.tip {{
  font-size: 6.3pt;
  color: #374151;
  background: #f2f4f7;
  border-left: 2.25pt solid #2e75d6;
  padding: 2.8pt 6pt;
  margin: 0 0 5.5pt 0;
}}
.dom-block {{
  margin-bottom: 4.5pt;
}}
h2 {{
  font-size: 7.6pt;
  font-weight: bold;
  color: #0b3d91;
  background: #dce6f5;
  border-left: 2.5pt solid #0b3d91;
  padding: 2.3pt 6pt;
  margin: 0;
}}
table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 6.5pt;
}}
td {{
  border: 0.6pt solid #c9d4e5;
  padding: 2pt 5pt;
  vertical-align: middle;
}}
tr:nth-child(even) td {{
  background: #f7f9fc;
}}
td.code {{
  width: 28pt;
  text-align: center;
  font-weight: bold;
  color: #0b3d91;
  background: #eef3fb;
}}
td.topic strong {{
  color: #0b2a5c;
  font-weight: bold;
}}
td.pg {{
  width: 68pt;
  text-align: right;
  font-weight: bold;
  color: #1d5bbf;
  white-space: nowrap;
}}
span.marker {{
  font-size: 1pt;
  color: transparent;
}}
</style></head>
<body>
  <div class='hero'>
    <h1>{html.escape(meta['h1'])}</h1>
    <div class='sub'>{html.escape(meta['subtitle'])}</div>
    <div class='badge'>{html.escape(meta['badge'])}</div>
  </div>
  <div class='toc-head'>
    <span class='t'>{html.escape(meta['toc_heading'])}</span>
    <span class='tot'>{total_pages} {html.escape(meta['pages_plural'])} · github.com/Sirero98/az-104-cheatsheets</span>
  </div>
  <div class='tip'>{html.escape(meta['tip'])}</div>
  {''.join(sections_html)}
</body></html>
"""


def build_all():
    import fitz

    parsed = verify_sources()
    chrome_bin = find_chrome()

    with tempfile.TemporaryDirectory(prefix="az104_build_") as tmp:
        tmp_path = Path(tmp)
        profile_dir = tmp_path / "chrome_profile"
        profile_dir.mkdir(parents=True, exist_ok=True)

        for lang in ("en", "es"):
            out_dir = REPO_DIR / lang
            out_dir.mkdir(parents=True, exist_ok=True)
            meta = COMPLETE_META[lang]

            raw_docs_info = []
            # 1. Render all 18 individual PDFs cleanly
            for info in parsed[lang]:
                raw_pdf = tmp_path / f"{lang}_{info['stem']}_raw.pdf"
                chrome_render(chrome_bin, info["path"], raw_pdf, profile_dir)

                # Save individual PDF with per-sheet page numbering + bookmarks
                ind_doc = fitz.open(raw_pdf)
                h2_pos = extract_h2_positions(ind_doc)
                ind_toc = [[1, info["h1"], 1]]
                for pno, h2_txt, _ in h2_pos:
                    ind_toc.append([2, h2_txt, pno + 1])
                ind_doc.set_toc(ind_toc)

                label = short_topic_label(info["h1"])
                for pno, page in enumerate(ind_doc):
                    stamp_footer(
                        page,
                        f"AZ-104 · {label}",
                        f"{meta['page_word']} {pno + 1} {meta['of_word']} {len(ind_doc)}",
                    )
                ind_out = out_dir / f"{info['stem']}.pdf"
                ind_doc.set_metadata({"title": info["h1"], "creator": "", "producer": ""})
                ind_doc.save(ind_out, garbage=4, deflate=True)
                n_pages = len(ind_doc)
                ind_doc.close()

                raw_docs_info.append({
                    **info,
                    "raw_pdf": raw_pdf,
                    "pages": n_pages,
                    "h2_pos": h2_pos,
                    "label": label,
                })
                print(f"  [PDF] {lang}/{info['stem']}.pdf ({n_pages}p)")

            # 2. Compute starting pages in merged PDF (Page 1 = Cover/TOC, Page 2+ = Cheatsheets)
            cur_page = 2
            for it in raw_docs_info:
                it["start_page"] = cur_page
                cur_page += it["pages"]
            total_pages = cur_page - 1

            # 3. Render Cover + TOC page
            toc_html_path = tmp_path / f"toc_{lang}.html"
            toc_pdf_path = tmp_path / f"toc_{lang}.pdf"
            toc_html_path.write_text(build_toc_html(lang, raw_docs_info, total_pages), encoding="utf-8")
            chrome_render(chrome_bin, toc_html_path, toc_pdf_path, profile_dir)

            toc_doc = fitz.open(toc_pdf_path)
            toc_pages = len(toc_doc)
            if toc_pages != 1:
                offset = toc_pages - 1
                for it in raw_docs_info:
                    it["start_page"] += offset
                total_pages += offset

            # 4. Assemble Complete Merged PDF
            merged = fitz.open()
            merged.insert_pdf(toc_doc)
            toc_doc.close()

            full_toc = [[1, meta["toc_bookmark"], 1]]
            code_to_target_page = {}

            for it in raw_docs_info:
                part = fitz.open(it["raw_pdf"])
                start_idx_0 = len(merged)
                code_to_target_page[it["code"]] = start_idx_0
                merged.insert_pdf(part)
                part.close()

                full_toc.append([1, short_topic_label(it["h1"]), start_idx_0 + 1])
                for pno_rel, h2_txt, _ in it["h2_pos"]:
                    full_toc.append([2, h2_txt, start_idx_0 + pno_rel + 1])

                # Add [^ TOC] / [^ Índice] clickable pill in top margin above <h1>
                first_page = merged[start_idx_0]
                w = first_page.rect.width
                vfont = "/System/Library/Fonts/Supplemental/Verdana.ttf"
                has_vfont = os.path.exists(vfont)
                back_label = meta["back_toc"]
                bw = fitz.get_text_length(back_label, fontname="helv", fontsize=6.2) + 11
                pill_rect = fitz.Rect(w - 36.75 - bw, 15.0, w - 36.75, 26.5)
                sh = first_page.new_shape()
                sh.draw_rect(pill_rect)
                sh.finish(color=(0.72, 0.77, 0.84), fill=(0.93, 0.95, 0.98), width=0.6)
                sh.commit()
                if has_vfont:
                    first_page.insert_text(
                        fitz.Point(pill_rect.x0 + 5, pill_rect.y1 - 3.3),
                        back_label,
                        fontsize=6.0,
                        fontname="F_VERD",
                        fontfile=vfont,
                        color=(0.043, 0.239, 0.569),
                    )
                else:
                    first_page.insert_text(
                        fitz.Point(pill_rect.x0 + 5, pill_rect.y1 - 3.3),
                        back_label,
                        fontsize=6.2,
                        fontname="helv",
                        color=(0.043, 0.239, 0.569),
                    )
                first_page.insert_link({
                    "kind": fitz.LINK_GOTO,
                    "from": pill_rect,
                    "page": 0,
                    "to": fitz.Point(0, 0),
                })

                # Stamp unified Page X of TOTAL footers on this cheatsheet's pages
                for rel_p in range(it["pages"]):
                    g_idx = start_idx_0 + rel_p
                    stamp_footer(
                        merged[g_idx],
                        f"AZ-104 · {it['label']}",
                        f"{meta['page_word']} {g_idx + 1} {meta['of_word']} {total_pages}",
                    )

            # 5. Add clickable row links on TOC page(s) using [[GOTO:code]] markers
            for tp_idx in range(toc_pages):
                tpage = merged[tp_idx]
                stamp_footer(
                    tpage,
                    meta["title"],
                    f"{meta['page_word']} {tp_idx + 1} {meta['of_word']} {total_pages}",
                )
                for code, target_p0 in code_to_target_page.items():
                    hits = tpage.search_for(f"[[GOTO:{code}]]")
                    for hr in hits[:1]:
                        row_rect = fitz.Rect(36.75, hr.y0 - 4.0, tpage.rect.width - 36.75, hr.y1 + 4.0)
                        tpage.insert_link({
                            "kind": fitz.LINK_GOTO,
                            "from": row_rect,
                            "page": target_p0,
                            "to": fitz.Point(0, 0),
                        })

            merged.set_toc(full_toc)
            comp_out = out_dir / meta["filename"]
            merged.set_metadata({"title": meta["title"], "creator": "", "producer": ""})
            merged.save(comp_out, garbage=4, deflate=True)
            print(f"=== [COMPLETE PDF] {lang}/{meta['filename']}: {len(merged)} pages, {len(full_toc)} bookmarks ===")
            merged.close()


def main():
    parser = argparse.ArgumentParser(description="Validate and build AZ-104 Cheatsheets.")
    parser.add_argument("--verify-only", action="store_true", help="Only validate HTML syntax and EN/ES parity.")
    parser.add_argument("--allow-missing-00", action="store_true", help="Allow cheatsheet-00 to be absent during bootstrap.")
    args = parser.parse_args()
    if args.verify_only:
        verify_sources(allow_missing_00=args.allow_missing_00)
    else:
        build_all()


if __name__ == "__main__":
    main()
