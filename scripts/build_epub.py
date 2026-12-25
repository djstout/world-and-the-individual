#!/usr/bin/env python3
"""Build the Anamnesis Edition EPUB of *The World and the Individual* (Josiah Royce, Gifford Lectures delivered before
the University of Aberdeen; First Series, The Four Historical Conceptions of Being, 1900; Second Series, Nature, Man,
and the Moral Order, 1901; The Macmillan Company, New York and London).

    python3 scripts/build_epub.py      # writes build/The World and the Individual.epub

Sources, all made from free readings of the scans and settled on the scans themselves (docs/plan.md):
  proofreading/text-final.md      the text of both series, page by page (scripts/layout.py, notes.py, find_italics.py);
                                  its markup is described in scripts/layout.py
  proofreading/index.md           the Index to both series, an entry to a line (scripts/index_vote.py)
  proofreading/about.html         the note on the text

Page numbers: the `<!-- Page N -->` markers are pages of the scan PDFs, the Second Series' with 1000 added. A page is
labelled with its series, as the Index cites them: i.185, ii.143; the preliminary pages i.vii, ii.ix. The First
Series' printed page is N - 20 (its "Lecture I" leaf, PDF 21, is p. 1) and its roman page N - 4; the Second Series' is
N - 1026 and N - 1004 (its "Lecture I" leaf, PDF 1025, has no number and is counted ii.xxi). The scan of the First
Series has no half-title: its first page is the title page, i.iii.

Each series has its own title page, preface and contents; this edition opens each series with its title, keeps both
prefaces, and makes one Contents of the two. The Index, printed at the end of the Second Series, covers both and is
kept there, with its pages linked.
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
import layout  # noqa: E402
import text as page_text  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TEXT = ROOT / "proofreading" / "text-final.md"
INDEX_MD = ROOT / "proofreading" / "index.md"
ABOUT = ROOT / "proofreading" / "about.html"
COVER = ROOT / "artwork" / "cover.jpg"
CSS = Path(__file__).resolve().parent / "book.css"
TITLE = "The World and the Individual"
OUT = ROOT / "build" / f"{TITLE}.epub"
BOOK_ID = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "reader-edition/world-and-the-individual/1900"))

# The Anamnesis Edition: its number (raise it for each release) and who prepared it
EDITION, EDITION_YEAR, EDITOR = "1.0", "2026", "Daniel Stout II"
REPO = "https://github.com/djstout/world-and-the-individual"
SCANS = ["https://archive.org/details/theworldandthein01roycuoft", "https://archive.org/details/theworldandthein02roycuoft"]

ROMAN = ["", "i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii", "xiii", "xiv", "xv", "xvi",
         "xvii", "xviii", "xix", "xx", "xxi", "xxii", "xxiii", "xxiv"]
VOL1 = range(7, 609)          # i.iii (the title page) to i.588, the end of the Supplementary Essay
VOL2 = range(1005, 1507)      # ii.i (the half-title) to ii.480, the last page of the Index
TITLE_PAGES = {"I": range(7, 9), "II": range(1005, 1009)}     # (half-title,) title page, verso
INDEX_PAGES = range(1479, 1507)
SERIES = {"I": "The Four Historical Conceptions of Being", "II": "Nature, Man, and the Moral Order"}
ORDINAL = {"I": "First", "II": "Second"}

# The lectures, as the Contents of each series gives them: (series, number, the page its text begins on)
LECTURES = [("I", n, "i." + p) for n, p in zip(
    ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"],
    ["3", "47", "91", "141", "185", "225", "265", "345", "385", "431"])] + \
    [("II", n, "ii." + p) for n, p in zip(
        ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"],
        ["1", "45", "111", "155", "207", "245", "281", "335", "379", "415"])]

# Pages the Index cites that the book does not have, left as printed and unlinked: "SELF … recurrent processes
# considered in relation to selfhood, 494-591" (the Supplementary Essay ends on p. 588)
UNLINKED = {"i.591"}

# Entries that cite pages before naming a series, as printed: they are First Series pages (Lecture I on philosophy,
# Lecture II on essence and existence)
FIRST_SERIES_UNNAMED = ("Essence, as contrasted with Existence", "Philosophy, difficulties of")

# A note's text where it is set otherwise than the reading gives it
NOTE_TEXT = {}


def page_label(pdf):
    if pdf in VOL1:
        return "i." + (ROMAN[pdf - 4] if pdf < 21 else str(pdf - 20))
    if pdf in VOL2:
        return "ii." + (ROMAN[pdf - 1004] if pdf < 1027 else str(pdf - 1026))
    return None


def page_order(label):
    vol, p = label.split(".")
    return (len(vol), 0 if p in ROMAN else 1, ROMAN.index(p) if p in ROMAN else int(p))


def lecture_slug(number, volume):
    """s1-lec01 … s2-lec10: a lecture's file by its series and number."""
    return f"s{1 if volume == 'I' else 2}-lec{roman_value(number):02d}"


def roman_value(r):
    v = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    return sum(-v[a] if i + 1 < len(r) and v[a] < v[r[i + 1]] else v[a] for i, a in enumerate(r))


# ---------------------------------------------------------------------------------------------------------------
# Typesetting
# ---------------------------------------------------------------------------------------------------------------

PB_OPEN, PB_CLOSE = "\x03", "\x04"
NOTE_LINE = layout.NOTE_LINE


def pb(label):
    return (f'<span class="pb" id="p{label}" epub:type="pagebreak" role="doc-pagebreak" '
            f'aria-label="Page {label}" title="Page {label}"></span>')


def small_caps(s):
    """Words the book sets in capitals as small capitals; a numeral (XI, LXX) stays as it is."""
    def sc(m):
        w = m.group(0)
        if re.fullmatch(r"[IVXLC]+", w):
            return w
        return f'<span class="sc">{w[0] + w[1:].lower()}</span>'
    return re.sub(r"(?<![\w&;])[A-ZÄÖÜ][A-ZÄÖÜ’]*[A-ZÄÖÜ](?![\w’])", sc, s)


def typeset(s, refs=None):
    """Escape, then italics (*...*), capitals, page markers and note references ([^n])."""
    if s.count("*") % 2:
        sys.exit(f"unbalanced italics: {s[:120]!r}")
    s = html.escape(s, quote=False)
    s = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", s)
    s = small_caps(s)
    s = re.sub(r"[ \t]{2,}", " ", s).strip()
    s = re.sub(PB_OPEN + r"([^" + PB_CLOSE + r"]+)" + PB_CLOSE, lambda m: pb(m.group(1)), s)
    s = re.sub(r"\[\^(\d+)\]", (lambda m: refs(int(m.group(1)))) if refs else (lambda m: ""), s)
    return s


def unmarked(s):
    """A heading without its page markers and note references, its italics kept."""
    return re.sub(r"\[\^\d+\]|" + PB_OPEN + "[^" + PB_CLOSE + "]*" + PB_CLOSE, "", s)


def plain(s):
    """A heading for the contents and the tab: no marks, notes or asterisks."""
    return unmarked(s).replace("*", "")


# ---------------------------------------------------------------------------------------------------------------
# The text: sections and their blocks
# ---------------------------------------------------------------------------------------------------------------

class Section:
    def __init__(self, kind, first, number=None, title="", file="", volume="I"):
        self.kind, self.first, self.number, self.title, self.file, self.volume = kind, first, number, title, file, volume
        self.marks = ""
        self.subtitles = []
        self.word = ""
        self.blocks = []          # [kind, text] or [kind, [lines]]


USED = []
ALL_NOTES = {}    # n: (text, page label); each section takes those it refers to


def load_pages():
    """The text's pages, and an empty page for each the text has none for (a blank, a lecture's half-title, the
    contents), so that its marker goes with what follows. The title pages and the Index carry their own."""
    t = TEXT.read_text(encoding="utf-8")
    pages = {int(n): [x for x in b.split("\n") if x.strip()]
             for n, b in re.findall(r"<!-- Page (\d+) -->\n(.*?)(?=<!-- Page |\Z)", t, re.S)}
    skip = {p for r in TITLE_PAGES.values() for p in r} | set(INDEX_PAGES)
    for p in [*VOL1, *VOL2]:
        if p not in skip:
            pages.setdefault(p, [])
    return pages


def side_heading(t):
    """A lecture's side heading, which the book sets in italic but for its Greek: the italics of the reading (which
    are uneven) taken off, and every run of words outside parentheses set in italic."""
    t = t.replace("*", "")
    parts = re.split(r"(\([^)]*\))", t)
    return "".join(p if p.startswith("(") or not p.strip() else
                   re.sub(r"^(\s*)(.*?)(\s*)$", lambda m: f"{m.group(1)}*{m.group(2)}*{m.group(3)}", p) for p in parts)


def sections_from_text(pages, words):
    secs = []
    sec = None
    pending = []                  # page labels not yet placed
    volume = "I"
    prefaces = 0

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

    pending = [page_label(p) for p in TITLE_PAGES["I"]]
    new(Section("series", TITLE_PAGES["I"][0], "I", "First Series", "series1.xhtml", "I"))
    for pdf in sorted(pages):
        if pdf == TITLE_PAGES["II"][-1] + 1:       # the Second Series: its title pages
            volume = "II"
            pending = [page_label(p) for p in TITLE_PAGES["II"]] + pending
            new(Section("series", TITLE_PAGES["II"][0], "II", "Second Series", "series2.xhtml", "II"))
        pending.append(page_label(pdf))
        for line in pages[pdf]:
            if line == "# Dedication":
                new(Section("front", pdf, title="Dedication", file="dedication.xhtml"))
                continue
            if line == "# Preface":
                prefaces += 1
                new(Section("preface", pdf, title="Preface", file=f"preface{prefaces}.xhtml", volume=volume))
                continue
            if re.match(r"# (First|Second) Series: ", line):    # the series' own heading, set on its title page
                continue
            m = re.match(r"## Lecture ([IVX]+): (.+)", line)
            if m:
                new(Section("lecture", pdf, m.group(1), m.group(2), lecture_slug(m.group(1), volume) + ".xhtml",
                            volume))
                sec.word = "Lecture"
                continue
            m = re.match(r"## Supplementary Essay: (.+)", line)
            if m:
                new(Section("essay", pdf, None, m.group(1), "essay.xhtml", volume))
                sec.word = "Supplementary Essay"
                continue
            m = re.match(r"### (.+)", line)
            if m:
                kind = "section" if sec.kind == "essay" else "numeral"
                if kind == "numeral" and not re.fullmatch(r"[IVX]+", m.group(1)):
                    sys.exit(f"page {pdf}: a lecture's section is not a numeral: {line!r}")
                sec.blocks.append([kind, mark() + m.group(1)])
                continue
            m = re.match(r"#### (.+)", line)
            if m:
                sec.blocks.append(["subsection", mark() + m.group(1)])
                continue
            m = re.match(r"\[\^(\d+)\]: (.+)", line)
            if m:
                n = int(m.group(1))
                if n in ALL_NOTES:
                    sys.exit(f"note {n} twice")
                ALL_NOTES[n] = (m.group(2), page_label(pdf))
                continue
            m = re.match(r"\{epigraph\} (.+)", line)
            if m:
                kind = "dedication" if sec.title == "Dedication" else "epigraph"
                if sec.blocks and sec.blocks[-1][0] == kind:
                    sec.blocks[-1][1].append(mark() + m.group(1))
                else:
                    sec.blocks.append([kind, [mark() + m.group(1)]])
                continue
            m = re.match(r"\{signature\} (.+)", line)
            if m:
                if sec.blocks and sec.blocks[-1][0] == "signature":
                    sec.blocks[-1][1].append(mark() + m.group(1))
                else:
                    sec.blocks.append(["signature", [mark() + m.group(1)]])
                continue
            m = re.match(r"\{row\} (.+)", line)
            if m:
                cells = [mark() + c.strip() if k == 0 else c.strip() for k, c in enumerate(m.group(1).split(" | "))]
                if sec.blocks and sec.blocks[-1][0] == "table":
                    sec.blocks[-1][1].append(cells)
                else:
                    sec.blocks.append(["table", [cells]])
                continue
            m = re.match(r"\{formula\} (.+)", line)
            if m:
                sec.blocks.append(["formula", mark() + m.group(1)])
                continue
            if line.startswith(("| ", "> | ")):
                verse = line.removeprefix("> ")[2:]
                if sec.blocks and sec.blocks[-1][0] == "poem":
                    sec.blocks[-1][1].append(mark() + verse)
                else:
                    sec.blocks.append(["poem", [mark() + verse]])
                continue
            if line.startswith("+ "):
                prev = next((b for b in reversed(sec.blocks) if b[0] == "p"), None)
                if prev is None or sec.blocks[-1] is not prev:
                    sys.exit(f"page {pdf}: a line carries on, but nothing is open: {line[:60]!r}")
                rest = line[2:]
                joined = layout.join_lines(prev[1], rest, words)
                cut = len(joined) - len(rest)
                if joined.endswith(rest) and prev[1].endswith("-") and cut == len(prev[1]) - 1:
                    cut += re.match(r"[^\s]*", rest).end()          # after the word the page broke
                prev[1] = joined[:cut] + mark() + joined[cut:]
                continue
            if re.match(r"[{#\[>]", line):
                sys.exit(f"page {pdf}: markup not understood: {line[:60]!r}")
            sec.blocks.append(["p", mark() + line])
    if pending:
        sys.exit(f"page markers with nowhere to go: {pending}")
    return secs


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


def header(h, kicker=None, marks="", subtitles=()):
    out = '<div class="chapter-header">'
    if kicker:
        out += f'<p class="chapter-kicker">{marks}{kicker}</p>'
    out += f'<h1 class="chapter-title">{"" if kicker else marks}{h}</h1>'
    for s in subtitles:
        out += f'<p class="chapter-subtitle">{s}</p>'
    return out + '<p class="chapter-fleuron" aria-hidden="true">❦</p></div>'


class Notes:
    """A section's notes. The book numbers them afresh on each page; this edition numbers them through each chapter,
    and gives the page of each."""

    def __init__(self):
        self.notes, self.used = ALL_NOTES, []

    def ref(self, n):
        if n not in self.notes:
            sys.exit(f"reference {n} but no such note")
        if n in self.used:
            sys.exit(f"note {n} referred to twice")
        self.used.append(n)
        k = len(self.used)
        return (f'<a class="fn-ref" id="fnref-{k}" href="#fn-{k}" epub:type="noteref" role="doc-noteref">'
                f'<sup>{k}</sup></a>')

    def body(self, t):
        """A note's text; its verse, after a line separator and a bar, a line to a line."""
        for old, new in NOTE_TEXT.items():
            t = t.replace(old, new)
        parts = t.split(NOTE_LINE)
        out = []
        for k, p in enumerate(parts):
            if p.startswith("| "):
                out.append(f'<span class="note-line">{typeset(p[2:], self.ref)}</span>')
            elif k:
                out.append(f'<span class="note-prose">{typeset(p, self.ref)}</span>')
            else:
                out.append(typeset(p, self.ref))
        return "".join(out)

    def html(self):
        if self.used != sorted(self.used):
            sys.exit(f"notes out of order: {self.used}")
        if not self.used:
            return ""
        out = self._html()
        if self.used != sorted(self.used):
            sys.exit(f"notes out of order: {self.used}")
        return out

    def _html(self):
        rows = []
        k = 0
        while k < len(self.used):           # a note's own note joins the list as it is set
            n = self.used[k]
            k += 1
            t, label = self.notes[n]
            where = f"p. {label}"
            back = f'<a class="fn-back" href="#fnref-{k}" title="Back to the text">{k}</a> '
            rows.append(f'<aside class="footnote" epub:type="footnote" role="doc-footnote" id="fn-{k}"><p>'
                        f'{back}{self.body(t)} <span class="fn-page">({where})</span></p></aside>')
        return ('<section class="footnotes" epub:type="footnotes" role="doc-endnotes">'
                '<h2 class="footnotes-heading">Notes</h2>' + "\n".join(rows) + "</section>")


def subsection(t):
    """A subheading of the Supplementary Essay, which the book sets in italic after its numeral."""
    m = re.match(r"((?:" + PB_OPEN + "[^" + PB_CLOSE + "]*" + PB_CLOSE + r")*)([IVX]+\. )(.+)", t)
    if not m:
        sys.exit(f"subheading without its numeral: {t!r}")
    return typeset(m.group(1) + m.group(2)) + " <i>" + typeset(m.group(3)) + "</i>"


def body_html(sec, notes):
    out = []
    opening = True
    for b in sec.blocks:
        kind = b[0]
        if kind == "section":
            out.append(f'<h2 class="section-heading">{typeset(b[1], notes.ref)}</h2>')
        elif kind == "numeral":
            out.append(f'<h2 class="section-numeral">{typeset(b[1], notes.ref)}</h2>')
        elif kind == "subsection":
            out.append(f'<h3 class="subsection-heading">{subsection(b[1])}</h3>')
        elif kind == "p":
            t = typeset(b[1], notes.ref)
            out.append(f'<p class="first">{t}</p>' if opening else f"<p>{t}</p>")
        elif kind == "poem":
            out.append('<div class="poem">' + "".join(f'<p class="line">{typeset(l, notes.ref)}</p>' for l in b[1])
                       + "</div>")
        elif kind == "table":
            out.append('<div class="table-wrap"><table class="book-table number-table"><tbody>'
                       + "".join("<tr>" + "".join(f"<td>{typeset(c)}</td>" for c in r) + "</tr>" for r in b[1])
                       + "</tbody></table></div>")
        elif kind == "formula":
            out.append(f'<p class="display">{typeset(b[1], notes.ref)}</p>')
        elif kind == "signature":
            out.append('<div class="signature">' + "".join(f"<p>{typeset(l)}</p>" for l in b[1]) + "</div>")
        elif kind == "dedication":
            out.append('<div class="dedication-page">' + "".join(f'<p class="centre">{typeset(l)}</p>' for l in b[1])
                       + "</div>")
        elif kind == "epigraph":
            out.append('<div class="epigraph">' + "".join(f"<p>{typeset(l)}</p>" for l in b[1]) + "</div>")
        opening = kind in ("section", "numeral", "subsection", "epigraph", "dedication")
    return out


def doc_title(sec):
    if sec.kind == "lecture":
        return f"{ORDINAL[sec.volume]} Series, Lecture {sec.number}: {plain(sec.title)}"
    if sec.kind == "essay":
        return f"Supplementary Essay: {plain(sec.title)}"
    if sec.kind == "series":
        return f"{sec.title}: {SERIES[sec.volume]}"
    if sec.kind == "preface":
        return f"Preface to the {ORDINAL[sec.volume]} Series"
    return sec.title


def section_doc(sec, secs):
    notes = Notes()
    if sec.kind == "series":
        year = "1900" if sec.volume == "I" else "1901"
        head = header(sec.title, TITLE, typeset(sec.marks),
                      [SERIES[sec.volume], "Gifford Lectures Delivered before the University of Aberdeen", year])
        head = head.replace('<div class="chapter-header">', '<div class="chapter-header volume-header">')
        return page_doc(doc_title(sec), head)
    kicker = (f"Lecture {sec.number}" if sec.kind == "lecture" else
              "Supplementary Essay" if sec.kind == "essay" else None)
    head = header(typeset(sec.title, notes.ref), kicker, typeset(sec.marks), [typeset(s) for s in sec.subtitles])
    body = body_html(sec, notes)
    foot = notes.html()
    USED.extend(notes.used)
    return page_doc(doc_title(sec), head + "\n".join(body) + foot)


def index_doc(page_file):
    """The Index as printed, each page number linked to its page in the series the entry names (I or II, which holds
    until the entry names the other)."""
    linked = 0
    src = INDEX_MD.read_text(encoding="utf-8").splitlines()
    note = src[1].strip()
    rows, letters = [], []
    marks = ""
    unplaced = []
    for line in src[2:]:
        m = re.fullmatch(r"<!-- Page (\d+) -->", line)
        if m:
            marks += PB_OPEN + page_label(int(m.group(1))) + PB_CLOSE
            continue
        if not line.strip():
            continue
        line = re.sub(r" ?<!-- Page (\d+) --> ?", lambda m: " " + PB_OPEN + page_label(int(m.group(1))) + PB_CLOSE,
                      line)
        line = re.sub(r"(?<=\d)-(?=\d)", "–", line)
        body = typeset(marks + line)
        marks = ""
        vol = "i" if line.startswith(FIRST_SERIES_UNNAMED) else None

        def link(m):
            nonlocal vol, linked
            if m.group("vol"):
                vol = m.group("vol").lower()
                return m.group(0)
            page = m.group("page") or m.group("roman")
            if vol is None:
                unplaced.append(line[:60])
                return m.group(0)
            label = f"{vol}.{page}"
            if label in UNLINKED:
                return m.group(0)
            if label not in page_file:
                sys.exit(f"index: {label} is not in the book ({line[:60]!r})")
            linked += 1
            return f'<a class="idx-link" href="{page_file[label]}#p{label}">{page}</a>'

        pattern = re.compile(r"(?<![\w.])(?P<vol>II|I)(?=,)|(?<!\+ )(?<![\w.])(?P<page>\d{1,3})(?![\w])"
                             r"|(?<=I, )(?P<roman>[xvi]+)(?![\w])")
        body = "".join(part if part.startswith("<") else pattern.sub(link, part)
                       for part in re.split(r"(<[^>]+>)", body))
        first = re.sub(r"<[^>]+>|[^A-Za-z]", "", body)[:1].upper()
        anchor = ""
        if first and first not in letters:
            letters.append(first)
            anchor = f' id="idx-{first}"'
        rows.append(f'<p class="idx-entry"{anchor}>{body}</p>')
    if unplaced:
        sys.exit("index: page numbers before any series is named:\n  " + "\n  ".join(unplaced))
    out = [header("Index"),
           f'<p class="readers-note first">The Index printed at the end of the Second Series, which covers both: I is '
           'the First Series, II the Second. Tap a page number to go to that page.</p>',
           f'<p class="first">{typeset(note)}</p>',
           '<p class="az-bar">' + " ".join(f'<a href="#idx-{c}">{c}</a>' for c in letters) + "</p>", *rows]
    return page_doc("Index", "\n".join(out)), linked


def title_page():
    return page_doc(TITLE, f"""<div class="title-page" epub:type="titlepage">
  <p class="edition-tag">1900–1901 · Anamnesis Edition</p>
  <h1 class="book-title">The World and the Individual</h1>
  <p class="book-subtitle">Gifford Lectures Delivered before the University of Aberdeen</p>
  <p class="colophon-small">First Series: <i>The Four Historical Conceptions of Being</i><br/>
  Second Series: <i>Nature, Man, and the Moral Order</i></p>
  <hr class="ornament-rule"/>
  <p class="book-by">By</p>
  <p class="book-author">Josiah Royce</p>
  <p class="colophon-small"><i>Ph.D., LL.D. (Aberdeen) · Professor of the History of Philosophy in Harvard
  University</i></p>
  <p class="colophon-small">New York · The Macmillan Company · London · Macmillan &amp; Co., Ltd. · 1900–1901</p>
  <p class="colophon-small">Anamnesis Edition {EDITION} · Prepared by {EDITOR}</p>
</div>""")


def headings_of(sec):
    """The Supplementary Essay's sections, in order, each with the page it stands on."""
    out = []
    page = page_label(sec.first)
    for b in sec.blocks:
        t = b[1] if isinstance(b[1], str) else " ".join(c if isinstance(c, str) else " ".join(c) for c in b[1])
        for m in re.finditer(r"\x03([^\x04]+)\x04", t):
            page = m.group(1)
        if b[0] == "section":
            out.append((unmarked(b[1]), page))
    return out


def contents_page(secs, page_file):
    """The Contents of both series, as each prints its own: the prefaces, the lectures and, in the First Series, the
    Supplementary Essay with its four sections, each linked to its page; then the Index."""
    def at(label):
        return f'{page_file[label]}#p{label}'

    def line(s, name, sub=""):
        start = page_label(s.first) if s.kind != "lecture" else next(l for v, n, l in LECTURES
                                                                     if (v, n) == (s.volume, s.number))
        pg = f' <span class="toc-pg">p. {start}</span>'
        return (f'<li><a href="{s.file}">{name}</a>{pg}' + (f'<br/><span class="toc-sub">{sub}</span>' if sub else "")
                + "</li>")

    rows = ['<ul class="toc-list">']
    rows += [line(s, html.escape(s.title)) for s in secs if s.kind == "front"]
    rows.append("</ul>")
    for vol in ("I", "II"):
        series = next(s for s in secs if s.kind == "series" and s.volume == vol)
        rows.append(f'<h2 class="toc-group"><a href="{series.file}">{ORDINAL[vol]} Series: {SERIES[vol]}</a></h2>'
                    '<ul class="toc-list">')
        for s in secs:
            if s.volume != vol or s.kind in ("front", "series"):
                continue
            if s.kind == "preface":
                rows.append(line(s, "Preface"))
            elif s.kind == "lecture":
                rows.append(line(s, f"Lecture {s.number}: {typeset(unmarked(s.title))}"))
            elif s.kind == "essay":
                sub = "<br/>".join(f'<a href="{at(p)}">{typeset(h)}</a> <span class="toc-pg">p. {p}</span>'
                                   for h, p in headings_of(s))
                rows.append(line(s, f"Supplementary Essay: {typeset(unmarked(s.title))}", sub))
        if vol == "II":
            rows.append(f'<li><a href="index.xhtml">Index</a> <span class="toc-pg">p. '
                        f'{page_label(INDEX_PAGES[0])}</span></li>')
        rows.append("</ul>")
    rows.append('<h2 class="toc-group">Anamnesis Edition</h2><ul class="toc-list">'
                '<li><a href="about.xhtml">About This Edition</a></li></ul>')
    return page_doc("Contents", header("Contents") + "\n".join(rows))


def nav_doc(secs, page_targets):
    toc = ['<li><a href="title.xhtml">Title Page</a></li>', '<li><a href="contents.xhtml">Contents</a></li>']
    for vol in ("I", "II"):
        items = []
        for s in secs:
            if s.volume == vol and s.kind != "series":
                name = (f"Lecture {s.number}: {plain(s.title)}" if s.kind == "lecture" else
                        f"Supplementary Essay: {plain(s.title)}" if s.kind == "essay" else s.title)
                items.append(f'<li><a href="{s.file}">{html.escape(name)}</a></li>')
        if vol == "II":
            items.append('<li><a href="index.xhtml">Index</a></li>')
        first = next(s.file for s in secs if s.volume == vol and s.kind == "series")
        toc.append(f'<li><a href="{first}">{ORDINAL[vol]} Series: {html.escape(SERIES[vol])}</a>'
                   f'<ol>{"".join(items)}</ol></li>')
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
<li><a epub:type="bodymatter" href="s1-lec01.xhtml">First Series, Lecture I</a></li>
<li><a epub:type="index" href="index.xhtml">Index</a></li>
</ol></nav>
</body>
</html>
"""


def edition_credit():
    return (f'<h2 class="section-heading">This Edition</h2>'
            f'<p class="first">Anamnesis Edition {EDITION}, {EDITION_YEAR}. Prepared by {EDITOR}.</p>'
            f'<p>The latest version, the scans it was made from and the scripts that build it are at '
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
<dc:creator id="author">Josiah Royce</dc:creator>
<dc:contributor id="editor">{EDITOR}</dc:contributor>
<meta refines="#editor" property="role" scheme="marc:relators">edt</meta>
<dc:language>en</dc:language>
<dc:date>1900</dc:date>
<dc:publisher>Anamnesis Edition</dc:publisher>
<dc:description>Josiah Royce's Gifford Lectures at Aberdeen, the fullest statement of American absolute idealism. The First Series, The Four Historical Conceptions of Being (1900), weighs realism, mysticism and critical rationalism and sets out Royce's own conception of being as the fulfilment of purpose, with the Supplementary Essay on the One, the Many and the Infinite; the Second Series, Nature, Man, and the Moral Order (1901), applies it to nature, the self, time, freedom, evil and the union of God and man. Both series of the first edition (The Macmillan Company, New York and London) in one book. Rebuilt from scans, keeping the page numbers of both series, both prefaces and the Index to both, with the footnotes and the Index's pages linked.</dc:description>
<dc:source>{SCANS[0]}</dc:source>
<dc:source>{SCANS[1]}</dc:source>
<meta property="dcterms:modified">{modified}</meta>
<meta property="schema:accessMode">textual</meta>
<meta property="schema:accessModeSufficient">textual</meta>
<meta property="schema:accessibilityFeature">structuralNavigation</meta>
<meta property="schema:accessibilityFeature">printPageNumbers</meta>
<meta property="schema:accessibilityHazard">none</meta>
<meta property="schema:accessibilitySummary">Headings, linked notes, and the printed page numbers of both series.</meta>
<meta property="pageBreakSource">The World and the Individual, The Macmillan Company, New York, 1900–1901, 2 vols.</meta>
</metadata>
<manifest>
{chr(10).join(items)}
</manifest>
<spine>
{spine}
</spine>
</package>
"""


def check_structure(secs):
    bad = []
    got = [(s.volume, s.number, page_label(s.first)) for s in secs if s.kind == "lecture"]
    if got != LECTURES:
        bad.append(f"lectures {got}")
    essay = [page_label(s.first) for s in secs if s.kind == "essay"]
    if essay != ["i.473"]:
        bad.append(f"the Supplementary Essay at {essay}")
    if [s.volume for s in secs if s.kind == "preface"] != ["I", "II"]:
        bad.append("not the two prefaces")
    if bad:
        sys.exit("the text is not the book's structure:\n  " + "\n  ".join(bad))


def with_dimensions(doc):
    """Give every image its width and height, which KOReader needs to lay out a page before the image loads."""
    def add(m):
        tag = m.group(0)
        src = re.search(r'src="images/([^"]+)"', tag)
        if " width=" in tag or not src:
            return tag
        name = src.group(1)
        with Image.open(COVER) as im:
            w, h = im.size
        return tag.replace("<img ", f'<img width="{w}" height="{h}" ', 1)
    return re.sub(r"<img [^>]*>", add, doc)


def main():
    raw = page_text.load()
    words = layout.unbroken_words(raw)
    secs = sections_from_text(load_pages(), words)
    check_structure(secs)

    docs = {}
    if COVER.exists():
        with Image.open(COVER) as im:
            cw, ch = im.size
        docs["cover.xhtml"] = page_doc("Cover", f'<div class="cover"><img src="images/cover.jpg" alt="Cover" '
                                       f'width="{cw}" height="{ch}"/></div>')
    docs["title.xhtml"] = title_page()
    docs["contents.xhtml"] = ""                      # in its place; written once the pages are known
    for s in secs:
        docs[s.file] = section_doc(s, secs)
    docs["index.xhtml"] = ""
    nnotes = len(USED)
    if sorted(USED) != sorted(ALL_NOTES):
        sys.exit(f"notes without a reference: {sorted(set(ALL_NOTES) - set(USED))}")
    page_file = {}
    for f, x in docs.items():
        for l in re.findall(r'<span class="pb" id="p([^"]+)"', x):
            page_file[l] = f
    for p in INDEX_PAGES:
        page_file[page_label(p)] = "index.xhtml"
    docs["index.xhtml"], nlinks = index_doc(page_file)
    docs["contents.xhtml"] = contents_page(secs, page_file)
    docs["about.xhtml"] = about_page()

    page_targets = []
    for f, x in docs.items():
        page_targets += [(l, f) for l in re.findall(r'<span class="pb" id="p([^"]+)"', x)]
    page_targets.sort(key=lambda t: page_order(t[0]))
    labels = [l for l, _ in page_targets]
    if len(set(labels)) != len(labels):
        sys.exit(f"page markers in the book twice: {sorted({l for l in labels if labels.count(l) > 1})}")
    expected = [page_label(p) for p in [*VOL1, *VOL2]]
    lost = [l for l in expected if l not in set(labels)]
    if lost:
        sys.exit(f"pages with no marker: {lost}")
    extra = [l for l in labels if l not in set(expected)]
    if extra:
        sys.exit(f"page markers for no page: {extra}")

    files = list(docs)
    images = ["cover.jpg"] if COVER.exists() else []
    OUT.parent.mkdir(exist_ok=True)
    tmp = OUT.with_suffix(".tmp.epub")
    docs = {f: with_dimensions(d) for f, d in docs.items()}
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
            z.write(COVER, f"OEBPS/images/{img}", compress_type=zipfile.ZIP_STORED)
    tmp.replace(OUT)
    print(f"Built {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1e6:.1f} MB): {len(secs)} sections, "
          f"{nnotes} notes, {len(page_targets)} page markers, {nlinks} index links")


if __name__ == "__main__":
    main()
