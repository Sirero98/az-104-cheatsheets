#!/usr/bin/env python3
"""Generate native Anki (.apkg) and TSV flashcard decks (EN & ES) from src/.

Zero external dependencies: builds standard Anki 2.1 SQLite collection.anki2
archives directly from all 'Signals -> answer' tables and 'Mistakes to avoid'
sections across the 18 AZ-104 cheatsheets.
"""

import glob
import hashlib
import html
import json
import os
import re
import sqlite3
import tempfile
import time
import zipfile
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_DIR / "src"
ANKI_DIR = REPO_DIR / "anki"

DECK_IDS = {
    "en": (189104202601, "AZ-104 · Microsoft Azure Administrator (EN)"),
    "es": (189104202602, "AZ-104 · Microsoft Azure Administrator (ES)"),
}
MODEL_ID = 189104202699


def stable_int_id(key: str) -> int:
    return int(hashlib.sha1(key.encode("utf-8")).hexdigest()[:12], 16)


def stable_guid(key: str) -> str:
    return hashlib.sha1(key.encode("utf-8")).hexdigest()[:10]


def strip_tags(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def extract_cards_for_lang(lang: str) -> list:
    cards = []
    for path_str in sorted(glob.glob(str(SRC_DIR / lang / "cheatsheet-*.html"))):
        p = Path(path_str)
        raw = p.read_text(encoding="utf-8")
        h1_m = re.search(r"<h1>(.*?)</h1>", raw, re.S)
        topic = strip_tags(h1_m.group(1)) if h1_m else p.stem
        short_topic = re.sub(r"^Cheatsheet\s+AZ-104\s*[—–-]\s*", "", topic).strip()
        tag_slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", p.stem)

        parts = re.split(r"<h2>(.*?)</h2>", raw, flags=re.S)
        for i in range(1, len(parts), 2):
            sec_title = strip_tags(parts[i])
            sec_body = parts[i + 1]

            # 1. Signals -> answer tables
            if any(k in sec_title.lower() for k in ("signals", "señales")):
                for tr in re.findall(r"<tr>(.*?)</tr>", sec_body, re.S):
                    tds = re.findall(r"<td>(.*?)</td>", tr, re.S)
                    if len(tds) >= 2:
                        q_sig = tds[0].strip()
                        ans = tds[1].strip()
                        if not strip_tags(q_sig) or not strip_tags(ans):
                            continue
                        prompt_lbl = (
                            "Which Azure resource, SKU, role or command answers these AZ-104 exam signals?"
                            if lang == "en"
                            else "¿Qué recurso, SKU, rol o comando de Azure responde a estas señales del AZ-104?"
                        )
                        front = (
                            f"<div class='topic'>{html.escape(short_topic)}</div>"
                            f"<div class='lbl'>{prompt_lbl}</div>"
                            f"<div class='q'>{q_sig}</div>"
                        )
                        back = f"<div class='ans'>{ans}</div>"
                        uid = f"{lang}:sig:{p.stem}:{strip_tags(q_sig)}"
                        cards.append((uid, front, back, f"az-104 {lang} signal {tag_slug}"))

            # 2. Mistakes to avoid lists
            elif any(k in sec_title.lower() for k in ("mistakes", "errores")):
                for li in re.findall(r"<li>(.*?)</li>", sec_body, re.S):
                    txt = li.strip()
                    plain = strip_tags(txt)
                    if not plain:
                        continue
                    if "→" in txt:
                        bad, fix = txt.split("→", 1)
                        q_lbl = (
                            "Why is this AZ-104 admin action/choice a trap, and what works instead?"
                            if lang == "en"
                            else "¿Por qué esta acción/opción es una trampa en el AZ-104 y qué funciona realmente?"
                        )
                        front = (
                            f"<div class='topic'>{html.escape(short_topic)}</div>"
                            f"<div class='lbl'>{q_lbl}</div>"
                            f"<div class='q'>❌ {bad.strip()}</div>"
                        )
                        back = f"<div class='ans'>✅ {fix.strip()}</div>"
                    else:
                        q_lbl = (
                            "Explain why this configuration is an AZ-104 mistake to avoid:"
                            if lang == "en"
                            else "Explica por qué esta configuración es un error a evitar en el AZ-104:"
                        )
                        front = (
                            f"<div class='topic'>{html.escape(short_topic)}</div>"
                            f"<div class='lbl'>{q_lbl}</div>"
                            f"<div class='q'>❌ {txt}</div>"
                        )
                        back = (
                            f"<div class='ans'>⚠️ {'Avoid in AZ-104' if lang == 'en' else 'Evitar en AZ-104'}: {txt}</div>"
                        )
                    uid = f"{lang}:trap:{p.stem}:{plain[:80]}"
                    cards.append((uid, front, back, f"az-104 {lang} trap {tag_slug}"))
    return cards


def write_apkg(lang: str, cards: list, out_apkg: Path):
    deck_id, deck_name = DECK_IDS[lang]
    now = int(time.time())

    card_css = """
.card { font-family: Verdana, Arial, sans-serif; font-size: 16px; color: #1a1a1a; background: #ffffff; padding: 18px; line-height: 1.45; }
.topic { font-size: 12px; font-weight: bold; color: #0b3d91; text-transform: uppercase; letter-spacing: 0.4px; margin-bottom: 8px; }
.lbl { font-size: 13px; color: #4b5563; margin-bottom: 10px; }
.q { font-size: 18px; background: #f2f4f7; border-left: 4px solid #2e75d6; padding: 12px 14px; border-radius: 4px; }
.ans { font-size: 19px; font-weight: bold; color: #0b2a5c; background: #eef3fb; border-left: 4px solid #0b3d91; padding: 12px 14px; border-radius: 4px; }
strong { color: #0b2a5c; }
code { font-family: Menlo, Monaco, monospace; font-size: 0.9em; background: rgba(11, 61, 145, 0.08); padding: 1px 5px; border-radius: 3px; }
"""

    models = {
        str(MODEL_ID): {
            "id": MODEL_ID,
            "name": "AZ-104 Cheatsheet Card",
            "type": 0,
            "mod": now,
            "usn": -1,
            "sortf": 0,
            "did": deck_id,
            "tmpls": [
                {
                    "name": "Card 1",
                    "ord": 0,
                    "qfmt": "{{Front}}",
                    "afmt": "{{FrontSide}}<hr id=answer>{{Back}}",
                    "bqfmt": "",
                    "bafmt": "",
                    "did": None,
                    "bfont": "",
                    "bsize": 0,
                }
            ],
            "flds": [
                {"name": "Front", "ord": 0, "sticky": False, "rtl": False, "font": "Verdana", "size": 16, "media": []},
                {"name": "Back", "ord": 1, "sticky": False, "rtl": False, "font": "Verdana", "size": 16, "media": []},
            ],
            "css": card_css,
            "latexPre": "",
            "latexPost": "",
            "latexsvg": False,
            "req": [[0, "any", [0]]],
            "tags": [],
            "vers": [],
        }
    }

    decks = {
        "1": {
            "id": 1,
            "mod": now,
            "name": "Default",
            "usn": -1,
            "lrnToday": [0, 0],
            "revToday": [0, 0],
            "newToday": [0, 0],
            "timeToday": [0, 0],
            "collapsed": False,
            "browserCollapsed": False,
            "desc": "",
            "dyn": 0,
            "conf": 1,
            "extendNew": 10,
            "extendRev": 50,
        },
        str(deck_id): {
            "id": deck_id,
            "mod": now,
            "name": deck_name,
            "usn": -1,
            "lrnToday": [0, 0],
            "revToday": [0, 0],
            "newToday": [0, 0],
            "timeToday": [0, 0],
            "collapsed": False,
            "browserCollapsed": False,
            "desc": "Generated from github.com/Sirero98/az-104-cheatsheets",
            "dyn": 0,
            "conf": 1,
            "extendNew": 20,
            "extendRev": 100,
        },
    }

    dconf = {
        "1": {
            "id": 1,
            "mod": 0,
            "name": "Default",
            "usn": 0,
            "maxTaken": 60,
            "autoplay": True,
            "timer": 0,
            "replayq": True,
            "new": {"bury": True, "delays": [1, 10], "initialFactor": 2500, "ints": [1, 4, 7], "order": 1, "perDay": 25},
            "rev": {"bury": True, "ease4": 1.3, "fuzz": 0.05, "ivlFct": 1, "maxIvl": 36500, "perDay": 200, "hardFactor": 1.2},
            "lapse": {"delays": [10], "leechAction": 0, "leechFails": 8, "minInt": 1, "mult": 0},
            "dyn": False,
        }
    }

    conf = {
        "nextPos": 1,
        "estTimes": True,
        "activeDecks": [deck_id],
        "sortType": "noteFld",
        "timeLim": 0,
        "sortBackwards": False,
        "addToCur": True,
        "curDeck": deck_id,
        "newBury": True,
        "newSpread": 0,
        "dueCounts": True,
        "curModel": str(MODEL_ID),
        "collapseTime": 1200,
    }

    with tempfile.TemporaryDirectory(prefix="az104_anki_") as tmp:
        db_path = os.path.join(tmp, "collection.anki2")
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        cur.executescript("""
CREATE TABLE col (
    id integer primary key, crt integer not null, mod integer not null,
    scm integer not null, ver integer not null, dty integer not null,
    usn integer not null, ls integer not null, conf text not null,
    models text not null, decks text not null, dconf text not null, tags text not null
);
CREATE TABLE notes (
    id integer primary key, guid text not null, mid integer not null,
    mod integer not null, usn integer not null, tags text not null,
    flds text not null, sfld integer not null, csum integer not null,
    flags integer not null, data text not null
);
CREATE TABLE cards (
    id integer primary key, nid integer not null, did integer not null,
    ord integer not null, mod integer not null, usn integer not null,
    type integer not null, queue integer not null, due integer not null,
    ivl integer not null, factor integer not null, reps integer not null,
    lapses integer not null, left integer not null, odue integer not null,
    odid integer not null, flags integer not null, data text not null
);
CREATE TABLE revlog (
    id integer primary key, cid integer not null, usn integer not null,
    ease integer not null, ivl integer not null, lastIvl integer not null,
    factor integer not null, time integer not null, type integer not null
);
CREATE TABLE graves (usn integer not null, oid integer not null, type integer not null);
""")
        cur.execute(
            "INSERT INTO col VALUES (1,?,?,?,?,0,-1,0,?,?,?,?,?)",
            (now, now * 1000, now * 1000, 11, json.dumps(conf), json.dumps(models), json.dumps(decks), json.dumps(dconf), "{}"),
        )

        seen_ids = set()
        for idx, (uid, front, back, tags) in enumerate(cards, 1):
            nid = stable_int_id("note:" + uid)
            cid = stable_int_id("card:" + uid)
            while nid in seen_ids:
                nid += 1
            seen_ids.add(nid)
            while cid in seen_ids:
                cid += 1
            seen_ids.add(cid)

            flds = f"{front}\x1f{back}"
            sfld = strip_tags(front)
            csum = int(hashlib.sha1(sfld.encode("utf-8")).hexdigest()[:8], 16)
            cur.execute(
                "INSERT INTO notes VALUES (?,?,?,?,?,?,?,?,?,0,'')",
                (nid, stable_guid(uid), MODEL_ID, now, -1, f" {tags} ", flds, sfld, csum),
            )
            cur.execute(
                "INSERT INTO cards VALUES (?,?,?,0,?, -1, 0,0,?, 0,0,0,0,0,0,0,0,'')",
                (cid, nid, deck_id, now, idx),
            )

        conn.commit()
        conn.close()

        with zipfile.ZipFile(out_apkg, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(db_path, "collection.anki2")
            zf.writestr("media", "{}")


def main():
    ANKI_DIR.mkdir(parents=True, exist_ok=True)
    for lang in ("en", "es"):
        cards = extract_cards_for_lang(lang)
        apkg_out = ANKI_DIR / f"AZ-104-Flashcards-{lang.upper()}.apkg"
        tsv_out = ANKI_DIR / f"AZ-104-Flashcards-{lang.upper()}.tsv"
        write_apkg(lang, cards, apkg_out)
        with open(tsv_out, "w", encoding="utf-8") as f:
            f.write("#separator:tab\n#html:true\n#tags column:3\n")
            for _, front, back, tags in cards:
                f.write(f"{front}\t{back}\t{tags}\n")
        print(f"[ANKI OK] {apkg_out.name} & {tsv_out.name}: {len(cards)} flashcards")


if __name__ == "__main__":
    main()
