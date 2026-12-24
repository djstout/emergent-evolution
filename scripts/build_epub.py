#!/usr/bin/env python3
"""Build the Anamnesis Edition EPUB of *Emergent Evolution* (C. Lloyd Morgan; the Gifford Lectures delivered in the
University of St. Andrews in 1922; Williams and Norgate, London, 1923).

    python3 scripts/build_epub.py      # writes build/Emergent Evolution.epub

Sources, all made from free readings of the scan and settled on the scan itself:
  proofreading/text-final.md     the text, page by page (scripts/layout.py, notes.py, find_italics.py); its markup is
                                 described in scripts/layout.py
  proofreading/works-quoted.md   the list of Works Quoted, with their reference letters, row by row
  proofreading/index.md          the index, line by line
  proofreading/about.html        the note on the text
  artwork/figure-N.jpg           the four figures, cut from the scan (scripts/figures.py)

Page numbers: the `<!-- Page N -->` markers are pages of the scan PDF. The printed page is N - 16 from the first
lecture (scan 17, p. 1) to the end of the index (scan 329, p. 313); the half-title to the Works Quoted (scans 5-16)
are pp. i-xii.

What the edition adds: the reference letters of the text (S.T.D., M.M., T.R. ...) link to the list of Works Quoted;
the book's cross-references to its numbered sections (cf. § XLVII.) link to those sections; each lecture's summary
of its sections links to them; the index's page numbers link to their pages.
"""
import html
import re
import sys
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figures  # noqa: E402
import layout  # noqa: E402
import text as page_text  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TEXT = ROOT / "proofreading" / "text-final.md"
WORKS = ROOT / "proofreading" / "works-quoted.md"
INDEX_MD = ROOT / "proofreading" / "index.md"
ABOUT = ROOT / "proofreading" / "about.html"
COVER = ROOT / "artwork" / "cover.jpg"
CSS = Path(__file__).resolve().parent / "book.css"
TITLE = "Emergent Evolution"
OUT = ROOT / "build" / f"{TITLE}.epub"
BOOK_ID = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "reader-edition/emergent-evolution/1923"))

# The Anamnesis Edition: its number (raise it for each release) and who prepared it
EDITION, EDITION_YEAR, EDITOR = "1.0", "2026", "Daniel Stout II"
REPO = "https://github.com/djstout/emergent-evolution"
SCAN = "https://archive.org/details/emergentevolutio00morg_1"

ROMAN = ["", "i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii"]
LAST = 329                              # the last page of the index
FIGURES = ROOT / "artwork"


def page_label(pdf):
    if 5 <= pdf <= 16:
        return ROMAN[pdf - 4]
    if 17 <= pdf <= LAST:
        return str(pdf - 16)
    return None


def roman_value(r):
    v = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    return sum(-v[a] if i + 1 < len(r) and v[a] < v[r[i + 1]] else v[a] for i, a in enumerate(r))


# ---------------------------------------------------------------------------------------------------------------
# The figures
# ---------------------------------------------------------------------------------------------------------------

COLUMN = 2000          # the text's width on the scan, in pixels: a figure is set at its printed share of it
FIGURE_ALT = {
    "1": "Fig. 1: a triangle, its apex D and its base S T, with a vertical arrow from N, the middle of the base, up "
         "to D; a dotted line from c to n crosses it; beside the sides, Mind near the top, Life and Matter lower down",
    "2": "Fig. 2: an oval within which an arrow runs from a to b and another back from b to a; beside it a box with "
         "x and y, from which dotted arrows point to a and to b",
    "3": "Fig. 3: two arches, one inside the other: the large arch from R to W, the small one from r to w",
    "4": "Fig. 4: a truncated pyramid with corners f and h at the top and d and j at the base, g on the top edge, "
         "e and i on the sides and R outside; dotted lines cross from each top corner to the opposite base corner, "
         "marked β− and α− near the top and α+ and β+ lower down",
}


def figure_width(img):
    """An image's width as a share of the text's, as printed."""
    kind, boxes, turns, _ = figures.FIGURES[img]
    w = sum(b[2] - b[0] for _, b in boxes)
    return min(100, round(100 * w / COLUMN))


# ---------------------------------------------------------------------------------------------------------------
# Typesetting
# ---------------------------------------------------------------------------------------------------------------

PB_OPEN, PB_CLOSE = "\x03", "\x04"
NBSP = "\u00a0"
SECTION_FILE = {}      # a section's number (roman) -> the file and id of its heading
WORK_ID = {}           # reference letters -> the id of their row in the Works Quoted


def pb(label):
    return (f'<span class="pb" id="p{label}" epub:type="pagebreak" role="doc-pagebreak" '
            f'aria-label="Page {label}" title="Page {label}"></span>')


def small_caps(s):
    """Words the book sets in capitals as small capitals; not numerals (XLVII) or the reference letters."""
    def sc(m):
        w = m.group(0)
        if re.fullmatch(r"[IVXLC]+", w):
            return w
        return f'<span class="sc">{w[0] + w[1:].lower()}</span>'
    return re.sub(r"(?<![\w&;.])[A-Z][A-Z’]*[A-Z](?![\w’.])", sc, s)


# A reference to the Works Quoted: its letters, then a page, a volume, a chapter or the bracket's end
REFERENCE_AFTER = r"(?=,? (?:pp?\.|Vol\.|ch\.|Bk\.|Int\.|Part|§|[IVX]+\.|[ivx]+\.)|\)|,)"


def link_works(s):
    if not WORK_ID:
        return s
    letters = "|".join(re.escape(a) for a in sorted(WORK_ID, key=len, reverse=True) if a not in ("M.", "Eth."))

    def link(m):
        return f'<a class="wq-link" href="works-quoted.xhtml#{WORK_ID[m.group(1)]}">{m.group(1)}</a>'
    s = re.sub(r"(?<![\w.])(" + letters + r")" + REFERENCE_AFTER, link, s)
    s = re.sub(r"(?<=\()(M\.)(?= p\.)", link, s)                                      # Stout's Manual: (M. p. 210)
    return s


def link_sections(s):
    """The book's references to its own sections: (cf. § XLVII.), (§§ XXIII.-XXV.). Not those to sections of the
    works it quotes (E.H.U. Bk. II. ch. xxv. §§ 1 and 7; S.L. Bk. III. ch. v. § III.)."""
    def link(m):
        before = re.sub(r"<[^>]*>", "", s[max(0, m.start() - 60):m.start()])[-16:]
        if re.search(r"ch\. [a-z]+\. $|Part [a-z]+\. $|Int\. $|[A-Z]\.[A-Z]\.[A-Z]?\.? $", before):
            return m.group(0)
        out = m.group(1)
        for r in re.split(r"(\.-)", m.group(2)):
            if r == ".-":
                out += r
            elif r in SECTION_FILE:
                f, hid = SECTION_FILE[r]
                out += f'<a class="sec-link" href="{f}#{hid}">{r}</a>'
            else:
                out += r
        return out
    return re.sub(r"(§§? )([IVXL]+(?:\.-[IVXL]+)?)(?=\.)", link, s)


def typeset(s, links=True):
    """Escape, then italics (*...*), capitals, the links, page markers."""
    if s.count("*") % 2:
        sys.exit(f"unbalanced italics: {s[:120]!r}")
    s = html.escape(s, quote=False)
    s = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", s)
    s = small_caps(s)
    if links:
        s = link_sections(link_works(s))
    s = s.replace(". . .", f".{NBSP}.{NBSP}.")
    s = re.sub(r"[ \t]{2,}", " ", s).strip()
    s = re.sub(PB_OPEN + r"([^" + PB_CLOSE + r"]+)" + PB_CLOSE, lambda m: pb(m.group(1)), s)
    return s


def plain(s):
    """A heading for the contents and the tab: no marks or asterisks."""
    return re.sub(PB_OPEN + "[^" + PB_CLOSE + "]*" + PB_CLOSE, "", s).replace("*", "")


# ---------------------------------------------------------------------------------------------------------------
# The text: sections and their blocks
# ---------------------------------------------------------------------------------------------------------------

class Section:
    def __init__(self, kind, first, title, file, kicker=None):
        self.kind, self.first, self.title, self.file, self.kicker = kind, first, title, file, kicker
        self.marks = ""
        self.blocks = []          # [kind, ...]
        self.heads = []           # (numeral, title, id) of its numbered sections


def load_pages():
    t = TEXT.read_text(encoding="utf-8")
    return {int(n): [x for x in b.split("\n") if x.strip()]
            for n, b in re.findall(r"<!-- Page (\d+) -->\n(.*?)(?=<!-- Page |\Z)", t, re.S)}


def sections_from_text(pages, words, skip_before=17):
    """The Preface (pp. v-viii), then the lectures and the Appendix. Pages ix-xii (the Contents, its blank and the
    Works Quoted) are made apart, so their markers are not placed here."""
    secs = []
    sec = None
    pending = []                  # page labels not yet placed

    def mark():
        nonlocal pending
        s = "".join(f"{PB_OPEN}{l}{PB_CLOSE}" for l in pending)
        pending = []
        return s

    def new(s):
        nonlocal sec
        sec = s
        sec.marks = mark()
        secs.append(sec)

    def last_text_block(kinds):
        for b in reversed(sec.blocks):
            if b[0] in kinds:
                return b
            if b[0] != "figure":
                return None
        return None

    for pdf in sorted(pages):
        label = page_label(pdf)
        pending.append(label)
        for line in pages[pdf]:
            if line == "# Preface":
                new(Section("front", pdf, "Preface", "preface.xhtml"))
                continue
            m = re.match(r"## Lecture ([IVX]+): (.+)", line)
            if m:
                new(Section("lecture", pdf, m.group(2), f"lecture{roman_value(m.group(1)):02d}.xhtml",
                            f"Lecture {m.group(1)}"))
                continue
            m = re.match(r"## Appendix: (.+)", line)
            if m:
                new(Section("appendix", pdf, m.group(1), "appendix.xhtml", "Appendix"))
                continue
            m = re.match(r"\{summary\} (.+)", line)
            if m:
                sec.blocks.append(["summary", mark() + m.group(1).replace("*", "")])
                continue
            m = re.match(r"### § ([IVXL]+)\. (.+)", line)
            if m:
                hid = f"s{roman_value(m.group(1))}"
                title = m.group(2).replace("*", "")
                SECTION_FILE[m.group(1)] = (sec.file, hid)
                sec.heads.append((m.group(1), title, hid))
                sec.blocks.append(["section", mark(), m.group(1), title, hid])
                continue
            m = re.match(r"#### (.+)", line)
            if m:
                sec.blocks.append(["h3", mark() + m.group(1).replace("*", "")])
                continue
            m = re.match(r"\{figure (\d+)\}", line)
            if m:
                sec.blocks.append(["figure", mark(), m.group(1)])
                continue
            m = re.match(r"\{formula\} (.+)", line)
            if m:
                sec.blocks.append(["formula", mark() + m.group(1)])
                continue
            m = re.match(r"\{(th|tr)\} (.*)", line)
            if m:
                cells = [c.strip() for c in m.group(2).split("|")]
                cells[0] = mark() + cells[0]
                if sec.blocks and sec.blocks[-1][0] == "table":
                    sec.blocks[-1][1].append((m.group(1), cells))
                else:
                    sec.blocks.append(["table", [(m.group(1), cells)]])
                continue
            m = re.match(r"\{signature\} (.+)", line)
            if m:
                if sec.blocks and sec.blocks[-1][0] == "signature":
                    sec.blocks[-1][1].append(mark() + m.group(1))
                else:
                    sec.blocks.append(["signature", [mark() + m.group(1)]])
                continue
            m = re.match(r"\{item\} (.+)", line)
            if m:
                sec.blocks.append(["item", mark() + m.group(1)])
                continue
            if line.startswith("| "):
                if sec.blocks and sec.blocks[-1][0] == "poem":
                    sec.blocks[-1][1].append(mark() + line[2:])
                else:
                    sec.blocks.append(["poem", [mark() + line[2:]]])
                continue
            small = line.startswith("> ")
            if small:
                line = line[2:]
            if line.startswith("+ "):
                prev = last_text_block(("small",) if small else ("p", "item"))
                if prev is None:
                    sys.exit(f"page {pdf}: a line carries on, but nothing is open: {line[:60]!r}")
                rest = line[2:]
                joined = layout.join_lines(prev[1], rest, words)
                cut = len(joined) - len(rest)
                if joined.endswith(rest) and prev[1].endswith("-") and cut == len(prev[1]) - 1:
                    cut += re.match(r"[^\s]*", rest).end()          # after the word the page broke
                prev[1] = joined[:cut] + mark() + joined[cut:]
                continue
            if re.match(r"[{#\[]", line):
                sys.exit(f"page {pdf}: markup not understood: {line[:60]!r}")
            sec.blocks.append(["small" if small else "p", mark() + line])
    if pending:
        sys.exit(f"page markers with nowhere to go: {pending}")
    return secs


# ---------------------------------------------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------------------------------------------

def page_doc(title, body):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head>
  <meta charset="UTF-8"/>
  <title>{html.escape(title)}</title>
  <link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body>
{body}
</body>
</html>
"""


def header(h, kicker=None, marks=""):
    out = '<div class="chapter-header">'
    if kicker:
        out += f'<p class="chapter-kicker">{marks}{kicker}</p>'
    out += f'<h1 class="chapter-title">{"" if kicker else marks}{h}</h1>'
    return out + '<p class="chapter-fleuron" aria-hidden="true">❦</p></div>'


def summary_html(sec, text):
    """The lecture's summary of its sections, as printed, each linked to its section."""
    parts = re.split(r"(?:^|(?<=[.?”] ))([IVXL]+)\. ", text)
    marks, out = parts[0], []
    for k in range(1, len(parts), 2):
        num, words = parts[k], parts[k + 1].strip()
        if num not in SECTION_FILE:
            sys.exit(f"summary of {sec.kicker}: no § {num}")
        f, hid = SECTION_FILE[num]
        out.append(f'{num}. <a href="{f}#{hid}">{typeset(words, links=False)}</a>')
    return f'<p class="chapter-summary">{typeset(marks)}{" ".join(out)}</p>'


def figure_html(marks, fid):
    with Image.open(FIGURES / f"figure-{fid}.jpg") as im:
        w, h = im.size
    return (f'<div class="figure">{typeset(marks)}<p class="figure-img"><img src="images/figure-{fid}.jpg" '
            f'width="{w}" height="{h}" style="width: {figure_width(fid)}%" '
            f'alt="{html.escape(FIGURE_ALT[fid])}"/></p></div>')


def table_html(rows):
    head = [cells for kind, cells in rows if kind == "th"]
    body = [cells for kind, cells in rows if kind == "tr"]
    out = '<div class="table-wrap"><table class="book-table">'
    if head:
        out += "<thead>" + "".join("<tr>" + "".join(f"<th>{typeset(c)}</th>" for c in r) + "</tr>"
                                   for r in head) + "</thead>"
    out += "<tbody>" + "".join("<tr>" + "".join(f"<td>{typeset(c)}</td>" for c in r) + "</tr>"
                               for r in body) + "</tbody>"
    return out + "</table></div>"


def body_html(sec):
    out = []
    after = "heading"
    for b in sec.blocks:
        kind = b[0]
        if kind == "summary":
            out.append(summary_html(sec, b[1]))
        elif kind == "section":
            out.append(f'<h2 class="section-heading" id="{b[4]}">{typeset(b[1])}§ {b[2]}. '
                       f'<i>{typeset(b[3], links=False)}</i></h2>')
        elif kind == "h3":
            out.append(f'<h3 class="subheading">{typeset(b[1])}</h3>')
        elif kind == "p":
            bare = re.sub(PB_OPEN + "[^" + PB_CLOSE + "]*" + PB_CLOSE, "", b[1])
            if after == "heading":
                cls = ' class="first"'
            elif after == "display" and re.match(r"[a-z]", bare):
                cls = ' class="cont"'
            else:
                cls = ""
            out.append(f"<p{cls}>{typeset(b[1])}</p>")
        elif kind == "item":
            out.append(f'<p class="list-item">{typeset(b[1])}</p>')
        elif kind == "small":
            out.append(f'<p class="small-print">{typeset(b[1])}</p>')
        elif kind == "figure":
            out.append(figure_html(b[1], b[2]))
        elif kind == "formula":
            out.append(f'<p class="formula">{typeset(b[1])}</p>')
        elif kind == "table":
            out.append(table_html(b[1]))
        elif kind == "poem":
            out.append('<div class="poem">' + "".join(f'<p class="line">{typeset(l)}</p>' for l in b[1]) + "</div>")
        elif kind == "signature":
            out.append('<div class="signature">' + "".join(f"<p>{typeset(l)}</p>" for l in b[1]) + "</div>")
        if kind in ("summary", "section", "h3"):
            after = "heading"
        elif kind in ("formula", "table", "poem", "figure"):
            after = "display"
        else:
            after = "text"
    return out


def doc_title(sec):
    return f"{sec.kicker}: {plain(sec.title)}" if sec.kicker else plain(sec.title)


def section_doc(sec):
    head = header(typeset(sec.title, links=False), sec.kicker, typeset(sec.marks))
    return page_doc(doc_title(sec), head + "\n".join(body_html(sec)))


def works_doc():
    """The Works Quoted, with their reference letters: an id for each, so the text's letters link here."""
    rows = []
    marks = pb("xi")
    for line in WORKS.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("%"):
            continue
        author, work, letters = [c.strip() for c in line.split("|")]
        wid = "wq-" + re.sub(r"[^A-Za-z]", "", letters)
        WORK_ID[letters] = wid
        if author.startswith("James"):
            marks += pb("xii")
        rows.append(f'<tr id="{wid}"><td class="wq-author">{marks}{typeset(author, links=False)}</td>'
                    f'<td class="wq-work">{typeset(work, links=False)}</td>'
                    f'<td class="wq-letters">{html.escape(letters)}</td></tr>')
        marks = ""
    body = ('<div class="table-wrap"><table class="book-table works-quoted"><tbody>' + "\n".join(rows) +
            "</tbody></table></div>")
    return page_doc("Works Quoted", header("Works Quoted, with Reference Letters") + body)


def index_doc(page_file):
    """The index as printed, each page number linked to its page."""
    linked = 0

    def link(m):
        nonlocal linked
        n = m.group(1)
        if n not in page_file:
            sys.exit(f"index: page {n} is not in the book")
        linked += 1
        return f'<a class="idx-link" href="{page_file[n]}#p{n}">{n}</a>'

    rows, letters, letter = [], [], None
    marks = ""
    src = re.sub(r"<!--(?! Page \d+ -->).*?-->", "", INDEX_MD.read_text(encoding="utf-8"), flags=re.S)
    for line in src.splitlines():
        m = re.match(r"<!-- Page (\d+) -->", line)
        if m:
            marks += pb(page_label(int(m.group(1))))
            continue
        if not line.strip():
            continue
        sub = line.startswith("- ")
        if sub:
            line = line[2:]
        else:
            c = re.sub(r"^[‘“*]+", "", line)[0].upper()
            if c != letter:
                letter = c
                letters.append(c)
                rows.append(f'<h2 class="idx-letter" id="idx-{c}">{c}</h2>')
        body = typeset(line, links=False)
        body = re.sub(r"(?<=\d)-(?=\d)", "–", body)                       # ranges: 249–252
        body = re.sub(r"(?<![\w.;&#–])(\d{1,3})(?![\w-])", link, body)
        body = re.sub(r"(?<=, )v\.$", f'<a class="idx-link" href="{page_file["v"]}#pv">v</a>.', body)
        rows.append(f'<p class="idx-entry{" idx-sub" if sub else ""}">{marks}{body}</p>')
        marks = ""
    out = [header("Index"),
           '<p class="readers-note first">The book’s index. Tap a page number to go to that page.</p>',
           '<p class="az-bar">' + " ".join(f'<a href="#idx-{c}">{c}</a>' for c in letters) + "</p>", *rows]
    return page_doc("Index", "\n".join(out)), linked


def title_page():
    return page_doc(TITLE, f"""<div class="title-page" epub:type="titlepage">
  <p class="edition-tag">{pb("i")}{pb("ii")}{pb("iii")}1923 · Anamnesis Edition</p>
  <h1 class="book-title">Emergent Evolution</h1>
  <p class="book-subtitle">The Gifford Lectures</p>
  <p class="colophon-small">Delivered in the University of St. Andrews in the Year 1922</p>
  <hr class="ornament-rule"/>
  <p class="book-by">By</p>
  <p class="book-author">C. Lloyd Morgan, <span class="sc">F.R.S.</span></p>
  <p class="colophon-small">London · Williams and Norgate · 1923</p>
  <p class="colophon-small">{pb("iv")}Anamnesis Edition {EDITION} · Prepared by {EDITOR}</p>
</div>""")


CONTENTS = [("I", 1), ("II", 35), ("III", 64), ("IV", 90), ("V", 117), ("VI", 143), ("VII", 173), ("VIII", 210),
            ("IX", 243), ("X", 274)]


def contents_page(secs):
    """The Contents as printed, each lecture linked (its sections are in the navigation and its summary)."""
    lectures = [s for s in secs if s.kind == "lecture"]
    if [s.kicker for s in lectures] != [f"Lecture {n}" for n, _ in CONTENTS] or \
            [page_label(s.first) for s in lectures] != [str(p) for _, p in CONTENTS]:
        sys.exit("the lectures are not the Contents")
    rows = ['<ul class="toc-list">',
            '<li><a href="preface.xhtml">Preface</a> <span class="toc-pg">v</span></li>',
            f'<li>{pb("x")}<a href="works-quoted.xhtml">Works Quoted, with Reference Letters</a> '
            '<span class="toc-pg">xi</span></li>']
    for s, (n, pg) in zip(lectures, CONTENTS):
        rows.append(f'<li><a href="{s.file}">{n}. {html.escape(s.title)}</a> <span class="toc-pg">{pg}</span></li>')
    app = next(s for s in secs if s.kind == "appendix")
    rows.append(f'<li><a href="{app.file}">Appendix: {html.escape(app.title)}</a> '
                f'<span class="toc-pg">{page_label(app.first)}</span></li>')
    rows.append('<li><a href="index.xhtml">Index</a> <span class="toc-pg">309</span></li>')
    rows.append('<li><a href="about.xhtml">About This Edition</a></li></ul>')
    return page_doc("Contents", header("Contents", marks=pb("ix")) + "\n".join(rows))


def nav_doc(secs, page_targets):
    toc = ['<li><a href="title.xhtml">Title Page</a></li>', '<li><a href="preface.xhtml">Preface</a></li>',
           '<li><a href="contents.xhtml">Contents</a></li>',
           '<li><a href="works-quoted.xhtml">Works Quoted</a></li>']
    for s in secs:
        if s.kind == "front":
            continue
        name = html.escape(doc_title(s))
        if s.heads:
            toc.append(f'<li><a href="{s.file}">{name}</a><ol>' + "".join(
                f'<li><a href="{s.file}#{hid}">§ {num}. {html.escape(t)}</a></li>' for num, t, hid in s.heads)
                + "</ol></li>")
        else:
            toc.append(f'<li><a href="{s.file}">{name}</a></li>')
    toc.append('<li><a href="index.xhtml">Index</a></li>')
    toc.append('<li><a href="about.xhtml">About This Edition</a></li>')
    plist = "\n".join(f'<li><a href="{f}#p{l}">{l}</a></li>' for l, f in page_targets)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head><meta charset="UTF-8"/><title>Contents</title><link rel="stylesheet" type="text/css" href="style.css"/></head>
<body>
<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>
{chr(10).join(toc)}
</ol></nav>
<nav epub:type="page-list" id="page-list" hidden="hidden"><h1>Pages</h1><ol>
{plist}
</ol></nav>
<nav epub:type="landmarks" id="landmarks" hidden="hidden"><h1>Landmarks</h1><ol>
<li><a epub:type="titlepage" href="title.xhtml">Title Page</a></li>
<li><a epub:type="toc" href="contents.xhtml">Contents</a></li>
<li><a epub:type="bodymatter" href="lecture01.xhtml">Lecture I</a></li>
<li><a epub:type="index" href="index.xhtml">Index</a></li>
</ol></nav>
</body>
</html>
"""


def edition_credit():
    return (f'<h2 class="section-heading">This Edition</h2>'
            f'<p class="first">Anamnesis Edition {EDITION}, {EDITION_YEAR}. Prepared by {EDITOR}.</p>'
            f'<p>The latest version, the scan it was made from and the scripts that build it are at '
            f'<a href="{REPO}">{REPO.removeprefix("https://")}</a>, where you can also report a mistake.</p>')


def about_page():
    body = ABOUT.read_text(encoding="utf-8") if ABOUT.exists() else ""
    return page_doc("About This Edition", header("About This Edition") + body + edition_credit())


def opf(files, images):
    modified = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    items = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
             '<item id="css" href="style.css" media-type="text/css"/>']
    for f in files:
        items.append(f'<item id="x-{Path(f).stem}" href="{f}" media-type="application/xhtml+xml"/>')
    for img in images:
        props = ' properties="cover-image"' if img == "cover.jpg" else ""
        items.append(f'<item id="img-{Path(img).stem}" href="images/{img}" media-type="image/jpeg"{props}/>')
    spine = "\n".join(f'<itemref idref="x-{Path(f).stem}"/>' for f in files)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="en">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="bookid">{BOOK_ID}</dc:identifier>
<dc:title>{TITLE}</dc:title>
<dc:creator id="author">C. Lloyd Morgan</dc:creator>
<dc:contributor id="editor">{EDITOR}</dc:contributor>
<meta refines="#editor" property="role" scheme="marc:relators">edt</meta>
<dc:language>en</dc:language>
<dc:date>1923</dc:date>
<dc:publisher>Anamnesis Edition</dc:publisher>
<dc:description>C. Lloyd Morgan's Gifford Lectures of 1922, the classic statement of emergent evolution: that life, mind and reflective thought arise as genuinely new levels of relatedness, which no knowledge of the levels beneath them could foretell. The first edition (Williams and Norgate, London, 1923), rebuilt from a scan, keeping its page numbers, figures and index, with its section references and reference letters linked.</dc:description>
<dc:source>{SCAN}</dc:source>
<meta property="dcterms:modified">{modified}</meta>
<meta property="schema:accessMode">textual</meta>
<meta property="schema:accessMode">visual</meta>
<meta property="schema:accessModeSufficient">textual</meta>
<meta property="schema:accessibilityFeature">structuralNavigation</meta>
<meta property="schema:accessibilityFeature">printPageNumbers</meta>
<meta property="schema:accessibilityFeature">alternativeText</meta>
<meta property="schema:accessibilityFeature">tableOfContents</meta>
<meta property="schema:accessibilityHazard">none</meta>
<meta property="schema:accessibilitySummary">Headings, the printed page numbers, linked cross-references, and a text description of each figure.</meta>
<meta property="pageBreakSource">Emergent Evolution, Williams and Norgate, London, 1923</meta>
</metadata>
<manifest>
{chr(10).join(items)}
</manifest>
<spine>
{spine}
</spine>
</package>
"""


def main():
    raw = page_text.load()
    words = layout.unbroken_words(raw)
    works = works_doc()                 # first: the text's letters link to it
    secs = sections_from_text(load_pages(), words)

    docs = {}
    with Image.open(COVER) as im:
        cw, ch = im.size
    docs["cover.xhtml"] = page_doc("Cover", f'<div class="cover"><img src="images/cover.jpg" alt="Cover" '
                                   f'width="{cw}" height="{ch}"/></div>')
    docs["title.xhtml"] = title_page()
    for s in secs:                      # the Preface comes before the Contents, as printed
        if s.kind == "front":
            docs[s.file] = section_doc(s)
    docs["contents.xhtml"] = contents_page(secs)
    docs["works-quoted.xhtml"] = works
    for s in secs:
        if s.kind != "front":
            docs[s.file] = section_doc(s)
    page_file = {}
    for f, x in docs.items():
        for l in re.findall(r'<span class="pb" id="p([^"]+)"', x):
            page_file[l] = f
    docs["index.xhtml"], nlinks = index_doc(page_file)
    docs["about.xhtml"] = about_page()

    page_targets = []
    for f, x in docs.items():
        page_targets += [(l, f) for l in re.findall(r'<span class="pb" id="p([^"]+)"', x)]
    order = {l: i for i, l in enumerate([*ROMAN[1:], *map(str, range(1, LAST - 15))])}
    page_targets.sort(key=lambda t: order[t[0]])
    labels = [l for l, _ in page_targets]
    if len(set(labels)) != len(labels):
        sys.exit(f"page markers in the book twice: {sorted({l for l in labels if labels.count(l) > 1}, key=order.get)}")
    lost = [page_label(p) for p in range(5, LAST + 1) if page_label(p) not in set(labels)]
    if lost:
        sys.exit(f"pages with no marker: {lost}")
    alltext = "".join(docs.values())
    nwq, nsec = alltext.count('class="wq-link"'), alltext.count('class="sec-link"')

    files = list(docs)
    images = ["cover.jpg"] + [f"figure-{i}.jpg" for i in FIGURE_ALT]
    OUT.parent.mkdir(exist_ok=True)
    tmp = OUT.with_suffix(".tmp.epub")
    with zipfile.ZipFile(tmp, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="OEBPS/package.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>
""", compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/package.opf", opf(files, images), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/nav.xhtml", nav_doc(secs, page_targets), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/style.css", CSS.read_text(encoding="utf-8"), compress_type=zipfile.ZIP_DEFLATED)
        for f, d in docs.items():
            z.writestr(f"OEBPS/{f}", d, compress_type=zipfile.ZIP_DEFLATED)
        for img in images:
            src = COVER if img == "cover.jpg" else FIGURES / img
            z.write(src, f"OEBPS/images/{img}", compress_type=zipfile.ZIP_STORED)
    tmp.replace(OUT)
    print(f"Built {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1e6:.1f} MB): {len(secs)} sections, "
          f"{len(page_targets)} page markers, {nlinks} index links, {nwq} links to the Works Quoted, "
          f"{nsec} section links")


if __name__ == "__main__":
    main()
