<p align="center">
  <img src="artwork/cover.jpg" alt="Cover of the Anamnesis Edition: The World and the Individual, Gifford Lectures, by Josiah Royce" width="260">
</p>

<h1 align="center">The World and the Individual</h1>

<p align="center">
  <em>by Josiah Royce · Gifford Lectures delivered before the University of Aberdeen · First Series, The Four
  Historical Conceptions of Being (1900); Second Series, Nature, Man, and the Moral Order (1901) · The Macmillan
  Company, New York and London</em><br>
  An Anamnesis Edition for phones, e-readers and print
</p>

<p align="center">
  <a href="https://github.com/djstout/world-and-the-individual/releases/latest/download/The.World.and.the.Individual.epub"><b>Anamnesis Edition EPUB</b></a> ·
  <a href="https://github.com/djstout/world-and-the-individual/releases/latest/download/The.World.and.the.Individual.pdf"><b>Anamnesis Edition PDF</b></a> ·
  <a href="https://github.com/djstout/world-and-the-individual/releases/latest/download/The.World.and.the.Individual.mobi"><b>Kindle MOBI</b></a><br>
  Original book (PDF): <a href="https://archive.org/download/theworldandthein01roycuoft/theworldandthein01roycuoft.pdf">First Series</a> ·
  <a href="https://archive.org/download/theworldandthein02roycuoft/theworldandthein02roycuoft.pdf">Second Series</a> ·
  <a href="https://github.com/djstout/world-and-the-individual/releases">All releases</a>
</p>

---

*The World and the Individual* is Josiah Royce's Gifford Lectures at Aberdeen, the fullest statement of American
absolute idealism. The First Series asks what it means to be real, and weighs the three great answers before his own:
realism, for which the real is independent of all knowing; mysticism, for which it is the immediate, ineffable One;
and critical rationalism, for which it is valid possibility of experience. Royce's fourth conception makes being the
complete embodiment of an idea's purpose, an individual life, and a Supplementary Essay on the One, the Many and the
Infinite defends, with Dedekind's and Cantor's mathematics, a self that is an actually infinite system. The Second
Series turns that conception on nature, the human self, time and eternity, freedom, the moral order and evil, ending
in the union of God and man. This Anamnesis Edition rebuilds both series from scans as one book, so you can read it
comfortably on a phone or e-reader, or print it.

## Downloads

### The Anamnesis Edition

| File | Description |
|---|---|
| [**EPUB**](https://github.com/djstout/world-and-the-individual/releases/latest/download/The.World.and.the.Individual.epub) | For a phone, tablet or e-reader: Apple Books, KOReader, Kobo, Moon+ Reader, ReadEra, Thorium and others. This is the edition at its best: the notes pop up, and every page number in the Index is a link. |
| [**PDF**](https://github.com/djstout/world-and-the-individual/releases/latest/download/The.World.and.the.Individual.pdf) | For a computer, or for printing: 844 pages at 6 × 9 inches, with every link working. |
| [**MOBI**](https://github.com/djstout/world-and-the-individual/releases/latest/download/The.World.and.the.Individual.mobi) | For a Kindle: its web browser downloads this file straight to the Kindle (a Kindle's browser will not download an EPUB). It reads like the EPUB, with the same links and notes. |

### The original book

| File | Description |
|---|---|
| [**First Series (PDF)**](https://archive.org/download/theworldandthein01roycuoft/theworldandthein01roycuoft.pdf) | The 1900 first printing, as scanned ([Internet Archive](https://archive.org/details/theworldandthein01roycuoft)). |
| [**Second Series (PDF)**](https://archive.org/download/theworldandthein02roycuoft/theworldandthein02roycuoft.pdf) | The 1901 first printing, as scanned ([Internet Archive](https://archive.org/details/theworldandthein02roycuoft)). |

Use them to check anything in this edition.

## Why this edition

The book is in the public domain, but it is not on Project Gutenberg, Standard Ebooks or Faded Page. Wikisource has
begun it from the scans, but most of its pages there are raw, unproofread OCR, and much of the Second Series has no
text at all; otherwise there are only the scans of the two series with their raw OCR.

It is a long argument that leans on its apparatus: the Supplementary Essay's mathematics, with its functions, primes
and fractions, which OCR garbles; Royce's footnotes to the philosophers and mathematicians he answers; and one Index
to both series, printed at the end of the Second, which sends you back and forth between them.

## What the edition adds

- **Both series in one book**, each opening with its own title and preface, and one table of contents for the two,
  with the four sections of the Supplementary Essay each a link to its page.
- **Notes that pop up.** All 102 footnotes, linked both ways and numbered through each lecture (the book numbers them
  afresh on each page). Each gives the page it is printed on.
- **The Index, linked.** Read from the scan column by column; all 2,557 of its page numbers are links to their pages
  in the series they cite, I or II.
- **The mathematics, restored.** *f*(*n*) and *f*₁(*n*), *N*′ and *N*″, *a*ⁿ, 1 + ½ + ¼ and the table of the
  Supplementary Essay were set again from the scan.
- **The italics.** None of the readings keeps them. They were recovered by measuring the slant of every word on the
  scan and checked by eye.
- **The page numbers of both series.** Each original page is marked as the Index cites it, i.185 or ii.143, so "go to
  page" in your reader uses them.
- **A layout that adapts.** Your reader's font, size and day, sepia and dark modes are respected.

## How accurate is it?

No paid OCR was used. Each page was read six ways: the Internet Archive's OCR and Apple Vision of the scan followed,
and the same two of two further copies of each series printed from the same plates. Where they differ, the reading
most of them share was taken, and every place that did not settle it was checked on the scan.

- The corrections live in [`scripts/proofreading.py`](scripts/proofreading.py), each checked against the scan:
  misreadings all the readings shared, the Greek, and the book's few obvious misprints. The misprints are listed in
  [`proofreading/book-errors.md`](proofreading/book-errors.md) with the words as printed. Royce's spellings
  (*Hindoo*, *endeavor*) are kept.
- Paragraphs and notes were laid out from the position of every printed line, and every note's mark was tied to its
  note and checked on the scan.
- The Index was voted column by column from all six readings ([`scripts/index_vote.py`](scripts/index_vote.py),
  [`proofreading/index.md`](proofreading/index.md)), and every page number is checked to be a page of its series
  when the book is built.

A misreading that all the readings share can still slip through. Before you quote the book, check the scan: every
page is marked.

### Found a mistake?

[Open an issue](https://github.com/djstout/world-and-the-individual/issues) with the page number, what the edition
says, and what the scan says. Corrections confirmed against the scan go into the next release.

## Building it yourself

Everything is built from the readings of the scans in `proofreading/readings/` and `original/`, which are never
edited. All corrections live in the scripts and the lists in `proofreading/`, so every change to the text can be
traced.

You'll need Python 3 and Pillow. The PDF needs [WeasyPrint](https://weasyprint.org), and checking needs
[EPUBCheck](https://www.w3.org/publishing/epubcheck/). Remaking the readings of the scans needs macOS (for Apple
Vision) and the scans' page images (see `scripts/read_scan.py`).

```sh
python3 scripts/layout.py        # the text laid out from the settled readings and the line geometry
python3 scripts/notes.py         # the footnotes, tied to their marks
python3 scripts/find_italics.py  # the italics, from the slant of each word, and the quotation marks
python3 scripts/build_epub.py    # the EPUB, in a few seconds
python3 scripts/check_epub.py    # XML errors, broken links and leftovers
python3 scripts/build_pdf.py     # the PDF (brew install weasyprint)
epubcheck "build/The World and the Individual.epub"   # the official validator (brew install epubcheck)
```

### What's where

```
original/        the scans of the two series, their OCR (the Internet Archive's hOCR) and page numbers; further copies in witnesses/
artwork/         the cover
scripts/
  read_scan.py         the Apple Vision reading of every page
  read_witnesses.py    Apple Vision's reading of the further copies
  reconcile.py         the readings compared and settled, word by word (settled.py: the places decided by eye)
  review_sheets.py     crops of the scan for the places the vote leaves open
  proofreading.py      every correction, checked against the scan
  text.py              the settled text with those corrections, which the other scripts read
  layout.py            paragraphs, headings, verse and notes, from the position of each line
  notes.py             ties each footnote to its mark
  read_slant.py        measures how much every word on the scan leans
  find_italics.py      turns that into the italics (italics_mark.py records each check); also sets the
                       quotation marks (quotes.py) and French accents (french.py)
  index_draft.py       reads two-column pages column by column
  index_vote.py        votes the Index column by column, with its italics
  crops.py             crops of the scan's pages, to settle a reading by eye
  build_epub.py        turns all that into the EPUB
  build_pdf.py         typesets the EPUB as a PDF
  check_epub.py        checks a build and counts known problems
  make_release.py      builds, checks and publishes a GitHub release
proofreading/    the readings, the settled text, the Index as voted, the italics, the book's own
                 mistakes, and the note on the text
docs/            the plan
build/           the EPUB (the PDF is attached to releases instead)
```

## Copyright and sources

**This edition is in the public domain in the United States**, where works published in 1900 and 1901 have entered
it. Josiah Royce died in 1916, so it is also free wherever copyright lasts seventy years from the author's death.

The scans come from the Internet Archive, from copies in the University of Toronto's Robarts Library: the First Series
([theworldandthein01roycuoft](https://archive.org/details/theworldandthein01roycuoft)) and the Second Series
([theworldandthein02roycuoft](https://archive.org/details/theworldandthein02roycuoft)). The further copies read
alongside them are listed in [`docs/plan.md`](docs/plan.md).
