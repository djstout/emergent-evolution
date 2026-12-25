<p align="center">
  <img src="artwork/cover.jpg" alt="Cover of the Anamnesis Edition: Emergent Evolution, by C. Lloyd Morgan, 1923" width="260">
</p>

<h1 align="center">Emergent Evolution</h1>

<p align="center">
  <em>The Gifford Lectures delivered in the University of St. Andrews in the year 1922, by C. Lloyd Morgan ·
  Williams and Norgate, London, 1923</em><br>
  An Anamnesis Edition for phones, e-readers and print
</p>

<p align="center">
  <a href="https://github.com/djstout/emergent-evolution/releases/latest/download/Emergent.Evolution.epub"><b>Anamnesis Edition EPUB</b></a> ·
  <a href="https://github.com/djstout/emergent-evolution/releases/latest/download/Emergent.Evolution.pdf"><b>Anamnesis Edition PDF</b></a> ·
  <a href="https://github.com/djstout/emergent-evolution/releases/latest/download/Emergent.Evolution.mobi"><b>Kindle MOBI</b></a><br>
  <a href="https://archive.org/download/emergentevolutio00morg_1/emergentevolutio00morg_1.pdf">Original book (PDF)</a> ·
  <a href="https://github.com/djstout/emergent-evolution/releases">All releases</a>
</p>

---

*Emergent Evolution* is the book that gave the idea of emergence its name and its first full statement. C. Lloyd
Morgan, the comparative psychologist of "Morgan's canon," argues in his Gifford Lectures that evolution brings forth
genuinely new levels of being: life out of matter, mind out of life, reflective thought out of mind. Each new level
is a new kind of relatedness among the events below it, which no knowledge of those events could have predicted.
Taking up the work of Samuel Alexander, he works the idea through relatedness, reference, memory, images, vision,
relativity and causation, and ends with God as the directive Activity of the whole. This Anamnesis Edition rebuilds the
first edition from a scan, so you can read it comfortably on a phone or e-reader, or print it.

## Downloads

### The Anamnesis Edition

| File | Description |
|---|---|
| [**EPUB**](https://github.com/djstout/emergent-evolution/releases/latest/download/Emergent.Evolution.epub) | For a phone, tablet or e-reader: Apple Books, KOReader, Kobo, Moon+ Reader, ReadEra, Thorium and others. This is the edition at its best: every reference and every page number in the index is a link. |
| [**PDF**](https://github.com/djstout/emergent-evolution/releases/latest/download/Emergent.Evolution.pdf) | For a computer, or for printing: 255 pages at 6 × 9 inches, with every link working. |
| [**MOBI**](https://github.com/djstout/emergent-evolution/releases/latest/download/Emergent.Evolution.mobi) | For a Kindle: its web browser downloads this file straight to the Kindle (a Kindle's browser will not download an EPUB). It reads like the EPUB, with the same links and notes. |

### The original book

| File | Description |
|---|---|
| [**PDF**](https://archive.org/download/emergentevolutio00morg_1/emergentevolutio00morg_1.pdf) | The book as scanned, page by page. Use it to check anything in this edition. |

It comes from the [Internet Archive's copy](https://archive.org/details/emergentevolutio00morg_1), from Princeton
Theological Seminary.

## Why this edition

The book is in the public domain, but it is not on Project Gutenberg. There are only scans with their raw OCR, and an
unchecked transcription on the web.

That OCR is hard to read. Morgan cites everything by reference letters (S.T.D., M.M., P.P.R.), refers back and
forward to his fifty numbered sections, uses Greek letters and formulas in the lectures on colour and relativity, and
sets his argument out in numbered points. All of that comes out of an OCR garbled or lost.

## What the edition adds

- **References that link.** Morgan's reference letters, 75 of them, link to their lines in his list of Works Quoted.
  His 32 references to his own sections (cf. § XLVII.) link to those sections, and so does the summary of sections at
  the head of each lecture.
- **The figures.** All four diagrams are taken from the scan and cleaned. Each has a description for screen readers.
- **The Greek, the formulas and the table** of colour-signs, set by hand from the scan.
- **The index, linked.** All 421 of its page numbers are links to their pages.
- **The italics.** None of the readings keeps them. They were recovered by measuring the slant of every word on the
  scan and checked by eye.
- **The 1923 page numbers.** Each original page is marked, so "go to page" in your reader uses the printed numbers,
  and the index matches them.
- **A layout that adapts.** Your reader's font, size and day, sepia and dark modes are respected.

## How accurate is it?

No paid OCR was used. The text was read from the scan by free readings: the Internet Archive's OCR of this copy and
of two other scanned copies printed from the same plates, and Apple Vision's reading of all three. Where they differ,
the reading most of them share was taken, and every place where that did not settle it was checked on the scan.

- The corrections live in [`scripts/proofreading.py`](scripts/proofreading.py), each checked against the scan:
  misreadings all the readings shared (Greek read as Latin letters, formulas, quotation marks) and the book's obvious
  misprints. Those are listed in [`proofreading/book-errors.md`](proofreading/book-errors.md) with the words as
  printed.
- Paragraphs, headings, numbered points, verse and the table were laid out from the position of every printed line.
- The index was read from the scan entry by entry, and every page number checked against the text.

A misreading that all the readings share can still slip through. Before you quote the book, check the scan: every
page is marked.

### Found a mistake?

[Open an issue](https://github.com/djstout/emergent-evolution/issues) with the page number, what the edition says,
and what the scan says. Corrections confirmed against the scan go into the next release.

## Building it yourself

Everything is built from the readings of the scan in `proofreading/readings/` and `original/`, which are never
edited. All corrections live in the scripts and the lists in `proofreading/`, so every change to the text can be
traced.

You'll need Python 3 and Pillow. The PDF needs [WeasyPrint](https://weasyprint.org), and checking needs
[EPUBCheck](https://www.w3.org/publishing/epubcheck/). Remaking the readings of the scan needs macOS (for Apple
Vision), OpenJPEG, and the page images and OCR of the three copies from the Internet Archive (see `scripts/read_scan.py`,
`scripts/read_witnesses.py` and `docs/plan.md`). Their readings and the settled text are already in `proofreading/`, so
the steps from `layout.py` on need none of them.

```sh
python3 scripts/reconcile.py     # the readings compared and settled
python3 scripts/layout.py        # the text laid out from the settled readings and the line geometry
python3 scripts/notes.py         # (the book has no footnotes: an empty step kept for the pipeline)
python3 scripts/find_italics.py  # the italics, from the slant of each word
python3 scripts/build_epub.py    # the EPUB, in a few seconds
python3 scripts/check_epub.py    # XML errors, broken links and leftovers
python3 scripts/build_pdf.py     # the PDF (brew install weasyprint)
epubcheck "build/Emergent Evolution.epub"   # the official validator (brew install epubcheck)
```

### What's where

```
original/        the scan, its OCR (the Internet Archive's hOCR) and its page numbers
artwork/         the cover, and the figures cut from the scan (scripts/figures.py)
scripts/
  read_scan.py         the Apple Vision reading of every page
  read_witnesses.py    Apple Vision's reading of the two other copies
  reconcile.py         the readings compared and settled, word by word (settled.py: the places decided by eye)
  proofreading.py      every correction, checked against the scan
  text.py              the settled text with those corrections, which the other scripts read
  layout.py            paragraphs, headings, points, verse, the table and the figures, from the position of each line
  read_slant.py        measures how much every word on the scan leans
  find_italics.py      turns that into the italics (italics_mark.py records each check)
  index_draft.py       the index in column order (index_check.py checks it against the text)
  figures.py           cuts the figures from the scan
  build_epub.py        turns all that into the EPUB
  build_pdf.py         typesets the EPUB as a PDF
  check_epub.py        checks a build and counts known problems
  make_release.py      builds, checks and publishes a GitHub release
  tools/               the Apple Vision helpers the scripts compile
proofreading/    the readings, the settled text, the Works Quoted, the index, the italics, the book's own mistakes,
                 and the note on the text
docs/            the plan
build/           the EPUB (the PDF is attached to releases instead)
```

## Copyright and sources

**This edition is in the public domain in the United States**, where works published in 1923 entered it in 2019.
C. Lloyd Morgan died in 1936, so it is also in the public domain wherever copyright lasts seventy years from the
author's death.

The scan comes from the [Internet Archive](https://archive.org/details/emergentevolutio00morg_1).
