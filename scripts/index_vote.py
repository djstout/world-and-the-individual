#!/usr/bin/env python3
"""The Index (Second Series, PDF 1479-1506, pp. 453-480), voted column by column.

    python3 scripts/index_vote.py      # writes proofreading/index-voted.md (each printed line; "¶ " where an entry
                                       begins) and proofreading/index-open.md

The Index is set in two columns, and the readings run them together in different ways: the Archive's hOCR now and
then runs a line of the left column on into the right, and Vision reads each column's lines in fragments. So every
reading of an Index page (the scan's hOCR and Vision, and each other copy's hOCR and Vision) is first put into the
same order: its words or fragments are placed by their boxes, the running head is dropped, the page is split at the
gutter, and each column is read top to bottom, the left column first. Then reconcile.page() votes on them as it does
on the text, with scripts/settled.py's decisions (the keys are these column-ordered readings).

On the first page (1479) the title and the bracketed note above the columns run across the page: they are set by
hand in proofreading/index.md, and only the columns below them are voted.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import index_draft  # noqa: E402
import reconcile as R  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FIRST_ENTRY = {1479: "ABSOLUTE"}
# The heading and note above the columns of the first page, as printed
HEADING = ["# Index to the First and Second Series",
           "[The First Series, on the Four Conceptions of Being, is referred to in this index as I, the Second Series "
           "as II. The terms for the more fundamental conceptions are printed in SMALL CAPITALS. The names of authors "
           "cited appear in italics.]"]
# Lines the vote gets wrong, read on the scan: (PDF page, as voted, as printed; None drops the line)
FIXES = [
    (1479, "this unity is the unity", "this unity is the unity of conscious-"),
    (1480, "vironment, “30, 31; this activity as", "vironment,” 30, 31; this activity as"),  # the opening quote is not printed
    (1480, "” free “and as” constrained, “36-", "“free” and as “constrained,” 36-"),
    (1493, "from » cases to n + 1, 1, 579.", "from *n* cases to *n* + 1, I, 579."),
    (1504, "of Being, 1, 5ă; on Plato’s Ideas, 227.", "of Being, I, 55; on Plato’s Ideas, 227."),
    (1501, "general—The mystical doc-", "SELF, in general.—The mystical doc-"),   # a stray mark split the line
    (1501, "SELF, in", None),
    (1505, "Veddnta, I, 78. [See MYSTICISM and", "Vedânta, I, 78. [See MYSTICISM and"),
]
# Entries whose first line the indent does not show (the scan's tilt or a short line hides it): their first words
STARTS = ["Consciousness, Unity of", "Conservatism, social", "Ethics [see also", "Future, see TIME",
          "Generality of Ideas", "GOD, the conception", "Peirce, Charles S.", "SELF, in general", "Vedânta, I, 78"]     # the first word below the full-width heading of a page, where there is one


def hocr_words_of(path, leaf):
    page = R.ORIG.joinpath(path).read_text(encoding="utf-8") if isinstance(path, str) else path.read_text(encoding="utf-8")
    page = page.split('<div class="ocr_page"')[1:][leaf]
    W = int(re.search(r"bbox \d+ \d+ (\d+) (\d+)", page).group(1))
    H = int(re.search(r"bbox \d+ \d+ \d+ (\d+)", page).group(1))
    out = []
    for m in re.finditer(r'class="ocrx_word"[^>]*title="bbox (\d+) (\d+) (\d+) (\d+)[^"]*"[^>]*>([^<]*)<', page):
        w = __import__("html").unescape(m.group(5)).strip()
        if w:
            x0, y0, x1, y1 = (int(v) for v in m.groups()[:4])
            out.append(((x0 / W, y0 / H, x1 / W, y1 / H), w))
    return out


def vision_words_of(path):
    return [(b, t) for b, t in R.vision_rows_of(path) if t.strip()]


def column_order(words, pdf):
    """Boxes in fractions of the page -> the lines of the left column, then of the right, without the running head
    (and without a heading that runs across the page)."""
    if not words:
        return []
    top = min(b[1] for b, _ in words)
    head = [t for t in words if t[0][1] < top + 0.012]
    if all(re.fullmatch(r"[\dIlO]{1,3}|INDEX|IND[EF]X|[.,•]", w) for _, w in head for w in w.split()):
        words = [t for t in words if t not in head]
    if pdf in FIRST_ENTRY:
        at = [b[1] for b, w in words if w.startswith(FIRST_ENTRY[pdf])]
        if at:
            words = [t for t in words if t[0][1] >= min(at) - 0.004]
    scaled = [((int(b[0] * 10000), int(b[1] * 10000), int(b[2] * 10000), int(b[3] * 10000)), w) for b, w in words]
    g = index_draft.gutter(scaled)
    left = [t for t in scaled if (t[0][0] + t[0][2]) / 2 < g]
    right = [t for t in scaled if (t[0][0] + t[0][2]) / 2 >= g]
    return index_draft.column_lines(left) + index_draft.column_lines(right)


def entry_starts(pdf):
    """The scan's Vision lines of an Index page, in column order, each with whether it begins an entry: the Index
    sets each entry's first line out to the left of the rest (a hanging indent of about an em). The scan is slightly
    tilted, so each line is compared with the lines near it, not with the whole column."""
    rows = [(b, t) for b, t in vision_words_of(R.VISION / f"{pdf:04d}.tsv")]
    kept = {t for t in column_order(rows, pdf)}
    out = []
    g = 0.5
    for side in (0, 1):
        col = [(b, t) for b, t in rows if ((b[0] + b[2]) / 2 < g) == (side == 0)]
        lines = []
        for b, t in sorted(col, key=lambda r: ((r[0][1] + r[0][3]) / 2, r[0][0])):
            mid = (b[1] + b[3]) / 2
            if lines and abs(mid - lines[-1][0]) < 0.006:
                lines[-1][1].append((b, t))
            else:
                lines.append([mid, [(b, t)]])
        texts = [" ".join(t for _, t in sorted(ws, key=lambda r: r[0][0])) for _, ws in lines]
        xs = [min(b[0] for b, _ in ws) for _, ws in lines]
        for i, (t, x) in enumerate(zip(texts, xs)):
            near = sorted(xs[max(0, i - 6):i] + xs[i + 1:i + 7])
            out.append((t, bool(near) and x < near[len(near) // 2] - 0.010, t in kept))
    return [(t, start) for t, start, k in out if k]


def mark_entries(pdf, voted):
    """The voted lines of a page, each marked "¶ " where it begins an entry (matched to the scan's Vision lines)."""
    import difflib
    vis = entry_starts(pdf)
    norm = lambda t: re.sub(r"[^a-z0-9]", "", t.lower())
    sm = difflib.SequenceMatcher(None, [norm(t) for t, _ in vis], [norm(t) for t in voted], autojunk=False)
    starts = set()
    for op, a1, a2, b1, b2 in sm.get_opcodes():
        if op in ("equal", "replace") and a2 - a1 == b2 - b1:
            starts |= {b for a, b in zip(range(a1, a2), range(b1, b2)) if vis[a][1]}
        elif op == "replace":                 # lines matched by their first words
            for b in range(b1, b2):
                for a in range(a1, a2):
                    if norm(vis[a][0])[:12] == norm(voted[b])[:12] and vis[a][1]:
                        starts.add(b)
    return [("¶ " if i in starts else "") + t for i, t in enumerate(voted)]


SLANT = ROOT / "proofreading" / "readings" / "slant"
HIGH, LOW = 1.05, 1.0          # as find_italics.py: italic at HIGH, or at LOW beside an italic word


def slant_lines(pdf):
    """The page's words as read_slant.py scored them, in the column order of column_order(): [[(word, score)]]."""
    page = R.HOCR[R.volume(pdf)].read_text(encoding="utf-8").split('<div class="ocr_page"')[1:][pdf - R.volume(pdf) - R.LEAF_SHIFT[R.volume(pdf)]]
    W, H = (int(v) for v in re.search(r"bbox \d+ \d+ (\d+) (\d+)", page).groups())
    rows = []
    for l in (SLANT / f"{pdf:04d}.tsv").read_text(encoding="utf-8").splitlines():
        sc, x0, y0, x1, y1, w = l.split("\t")
        rows.append(((int(x0) / W, int(y0) / H, int(x1) / W, int(y1) / H), w, float(sc) if sc != "-" else 0.0))   # (- : too small to score)
    top = min(b[1] for b, _, _ in rows)
    rows = [r for r in rows if not (r[0][1] < top + 0.012 and re.fullmatch(r"[\dIlO]{1,3}|INDEX|[.,•]", r[1]))]
    g = 0.5
    out = []
    for side in (0, 1):
        col = sorted((r for r in rows if ((r[0][0] + r[0][2]) / 2 < g) == (side == 0)),
                     key=lambda r: ((r[0][1] + r[0][3]) / 2, r[0][0]))
        lines = []
        for b, w, sc in col:
            mid = (b[1] + b[3]) / 2
            if lines and abs(mid - lines[-1][0]) < 0.5 * (b[3] - b[1]):
                lines[-1][1].append((b[0], w, sc))
            else:
                lines.append([mid, [(b[0], w, sc)]])
        out += [[(w, sc) for _, w, sc in sorted(ws)] for _, ws in lines]
    return out


def mark_italics(pdf, lines):
    """The page's voted lines with the words the scan sets in italic between asterisks (runs of them as one phrase).
    Each voted word takes the slant score of the scan's word it lines up with; words in capitals (small capitals lean
    a little) are italic only as initials beside an italic word."""
    import difflib
    key = lambda w: re.sub(r"[^\w]", "", w).lower()
    sl = [t for line in slant_lines(pdf) for t in line]
    flat = []
    for i, l in enumerate(lines):
        body = l[2:] if l.startswith("¶ ") else l
        flat += [(i, w) for w in body.split(" ") if w]
    sm = difflib.SequenceMatcher(None, [key(w) for _, w in flat], [key(w) for w, _ in sl], autojunk=False)
    score = [None] * len(flat)
    for op, a1, a2, b1, b2 in sm.get_opcodes():
        if op == "equal" or op == "replace" and a2 - a1 == b2 - b1:
            for a, b in zip(range(a1, a2), range(b1, b2)):
                score[a] = sl[b][1]
    caps = lambda w: re.fullmatch(r"\W*[A-ZÀ-Ý][A-ZÀ-Ý.’'-]+\W*", w) is not None
    initial = lambda w: re.fullmatch(r"[A-Z]\.,?", w) is not None
    ital = [s is not None and s >= HIGH and not caps(w) and not initial(w) for (_, w), s in zip(flat, score)]
    for _ in range(2):
        for k, ((_, w), s) in enumerate(zip(flat, score)):
            near = (k and ital[k - 1]) or (k + 1 < len(ital) and ital[k + 1])
            if not ital[k] and near and (s is not None and s >= LOW and not caps(w) or initial(w)):
                ital[k] = True
    out = [[] for _ in lines]
    for (i, w), it in zip(flat, ital):
        out[i].append(ITALIC + w if it and re.search(r"[A-Za-zÀ-ž]", w) else w)
    return [("¶ " if l.startswith("¶ ") else "") + " ".join(ws) for l, ws in zip(lines, out)]


ITALIC = "⁎"
# Italics the slant gets wrong, checked on the scan: (as set, as printed)
ITALIC_FIXES = [
    ("De *Contemptu Mundi*", "*De Contemptu Mundi*"),
    ("*Theory of*.—On the", "Theory of.—On the"),        # small capitals (BEING, THEORY OF.)
]     # in index-voted.md, before each word the scan sets in italic


def with_italics(entry, flagged):
    """An entry joined from plain lines, with the italic words of its lines (flagged: [(word, italic)]) set between
    asterisks: the words are lined up by their letters (a word the join made whole from two is italic if either
    part was), and each run of italic words in a phrase is one pair of asterisks, its punctuation outside."""
    import difflib
    key = lambda w: re.sub(r"[^\w]", "", w).lower()
    toks = entry.split(" ")
    sm = difflib.SequenceMatcher(None, [key(t) for t in toks], [key(w) for w, _ in flagged], autojunk=False)
    ital = [False] * len(toks)
    for op, a1, a2, b1, b2 in sm.get_opcodes():
        if op == "equal" or op == "replace" and a2 - a1 == b2 - b1:
            for a, b in zip(range(a1, a2), range(b1, b2)):
                ital[a] = flagged[b][1]
        elif op == "replace" and a2 - a1 == 1:
            ital[a1] = any(f for _, f in flagged[b1:b2])
    out, k = [], 0
    while k < len(toks):
        if not ital[k] or not re.search(r"[A-Za-zÀ-ž]", toks[k]):
            out.append(toks[k])
            k += 1
            continue
        run = [toks[k]]
        while k + 1 < len(toks) and ital[k + 1] and re.search(r"[A-Za-zÀ-ž]", toks[k + 1]) \
                and not re.search(r"[,;:)\]]$|—|<!--", run[-1]) and not toks[k + 1].startswith("<!--"):
            k += 1
            run.append(toks[k])
        m = re.fullmatch(r"([(\[“‘]*)(.*?)((?:[,;:)\]”’]|\.(?!\w))*)", " ".join(run))
        lead, core, tail = m.groups()
        if re.fullmatch(r"(?:[a-z]{1,4}\.|(?:.* )?[A-Z]\.?(?: [A-Z]\.)*)", core + tail[:1]) and tail.startswith("."):
            core, tail = core + ".", tail[1:]                 # an abbreviation or initials keep their point: id., F. H.
        if "—" in core:                                        # italics stop at a dash: "Plotinus.]—Relation"
            d = re.match(r"(.*?)([.,;:\]]*—.*)", core)
            core, tail = d.group(1), d.group(2) + tail
        out.append(f"{lead}*{core}*{tail}" if core else " ".join(run))
        k += 1
    return " ".join(out)


def write_entries(voted):
    """proofreading/index.md: the heading, then an entry to a line (its printed lines joined as layout joins the text's,
    so a word broken at a line end is made whole unless the book prints it with a hyphen), the scan's italics set
    between asterisks. A page that begins with a new entry has its marker on a line of its own; one that begins within
    an entry has it inline, where the page turns."""
    import layout
    import text
    words = layout.unbroken_words(text.load())
    out, cur, flagged, page = list(HEADING) + [""], None, [], None

    def finish():
        if cur is not None:
            # the dash between the parts of an entry, which some readings give as a hyphen: "I, 36.-The Absolute"
            out.append(with_italics(re.sub(r"([.,;:\]])\s?-\s?(?=[A-Z‘“(]|<!--)", r"\1—", cur), flagged))

    for line in voted[len(HEADING) + 1:]:
        m = re.match(r"<!-- Page (\d+) -->", line)
        if m:
            page = m.group(0)
            continue
        if not line.strip():
            continue
        new = line.startswith("¶ ")
        body = line[2:] if new else line
        marks = [(w.lstrip(ITALIC), w.startswith(ITALIC)) for w in body.split(" ") if w]
        plain = body.replace(ITALIC, "")
        if new:
            finish()
            if page:
                out.append(page)
                page = None
            cur, flagged = plain, marks
        else:
            if page:
                cur += " " + page
                page = None
            cur = layout.join_lines(cur, plain, words) if not cur.endswith("-->") else join_after_marker(cur, plain, words)
            flagged += marks
    finish()
    # the First Series' numeral read as a figure: "Algebra, 1, 10" (the Index cites no page 1)
    out = [re.sub(r"(?<=[A-Za-z.”’)\]*], )1(?=, \d)", "I", l) for l in out]
    out = [re.sub(r"\*\*([^*]+)\*\*", r"*\1*", l) for l in out]          # (italics set by hand in FIXES)
    for old, new in ITALIC_FIXES:
        hits = sum(l.count(old) for l in out)
        if hits != 1:
            sys.exit(f"ITALIC_FIXES: {old!r} found {hits} times")
        out = [l.replace(old, new) for l in out]
    (ROOT / "proofreading" / "index.md").write_text("\n".join(out) + "\n", encoding="utf-8")


def join_after_marker(cur, line, words):
    """Join across an inline page marker: the marker moves after the joined word, so a broken word stays whole."""
    import layout
    head, marker = cur.rsplit(" <!--", 1)
    marker = "<!--" + marker
    joined = layout.join_lines(head, line, words)
    if not joined.startswith(head):                 # the broken word's hyphen dropped
        head = head[:-1]
    m = re.match(r"(\S*)(.*)", joined[len(head):], re.S)
    return head + m.group(1) + " " + marker + m.group(2)


def main():
    base, base_body = R.base_pages(), R.base_pages("body")      # two cache entries: page() reads both
    wits, wits_body = R.witnesses(), R.witnesses("body")
    vision = {}
    for pdf in sorted(R.INDEX):
        vol = R.volume(pdf)
        leaf = pdf - vol - R.LEAF_SHIFT[vol]
        base[pdf] = base_body[pdf] = [(l, (0, 0, 0, 0), 0.0) for l in column_order(hocr_words_of(R.HOCR[vol], leaf), pdf)]
        vision[pdf] = column_order(vision_words_of(R.VISION / f"{pdf:04d}.tsv"), pdf)
        bw = [w for l, _, _ in base[pdf] for w in R.TOKEN.findall(l) if len(w) > 3]
        for (name, leaves, off, wvol), (_, mleaves, _, _) in zip(wits, wits_body):
            if wvol != vol:
                continue
            wl = R.leaf_for(leaves, off, R.printed_page(pdf), bw)
            if wl is None:
                continue
            copy = name.split("/")[0]
            if name.endswith("/vision"):
                lines = column_order(vision_words_of(ROOT / "proofreading" / "readings" / f"vision-{copy}" / f"{wl:04d}.tsv"), pdf)
            else:
                lines = column_order(hocr_words_of(R.WIT / f"{copy} hOCR.html", wl), pdf)
            leaves[wl] = lines
            mleaves[wl] = lines
    orig = R.vision_lines
    R.vision_lines = lambda pdf, part="body": vision[pdf] if pdf in vision else orig(pdf, part)
    R.strip_furniture = lambda lines, printed, pdf=None: list(lines)      # the running head is gone already

    report, out = [], HEADING + [""]
    for pdf in sorted(R.INDEX):
        out.append(f"<!-- Page {pdf} -->\n")
        lines = [R.join(toks) for toks, _ in R.page(pdf, report)]
        for page, old, new in FIXES:
            if page == pdf:
                if lines.count(old) != 1:
                    sys.exit(f"page {pdf}: {old!r} is not on the page once")
                lines[lines.index(old)] = new
        lines = [l for l in lines if l is not None]
        lines = mark_entries(pdf, lines)
        lines = ["¶ " + l if not l.startswith("¶") and any(l.startswith(st) for st in STARTS) else l for l in lines]
        lines = mark_italics(pdf, lines)
        out += lines
        out.append("")
    (ROOT / "proofreading" / "index-voted.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    write_entries(out)
    rows = ["# Index passages the vote leaves open", "",
            "| PDF:line | base | Vision | votes |", "|---|---|---|---|"]
    for pdf, bk, vis, votes, line in report:
        sh = lambda k: (k or "").replace(R.NL, "⏎")
        rows.append(f"| {pdf}:{line} | `{sh(bk)}` | `{sh(vis)}` | " +
                    ", ".join(f"`{sh(k)}` {n}" for k, n in votes) + " |")
    (ROOT / "proofreading" / "index-open.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"{len(R.INDEX)} pages; {len(report)} open passages")


if __name__ == "__main__":
    main()
