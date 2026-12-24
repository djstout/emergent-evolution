"""Corrections to the reconciled text (proofreading/reconciled.md), each checked on the scan.

PROOFREADING: (PDF page, text as reconciled, text as printed). Each old text must occur exactly once on its page.

These are words every reading got wrong the same way, so the vote could not see them, and the book's obvious
misprints (listed in proofreading/book-errors.md and in the note on the text).
"""

PROOFREADING = [
    (290, "that of “exact science A", "that of “exact science.”"),
    (189, "is.”\n%\n", "is.”\n"),                                # a speck under the section heading
    (268, "(i) That just as positions", "(1) That just as positions"),
    (277, "moderate velocities the\n1-may for all practical", "moderate velocities the √(1 − *v*²/*c*²)\nmay for all practical"),
    (269, "x, y, 2, t,", "x, y, z, t,"),
    (192, "gives ru. Or", "gives rw. Or"),
    (35, "(cf. § XXXIII)", "(cf. § XXXIII.)"),
    (177, "\nL.M. B.", ""),
    (292, "(M.L. p. 1 80)", "(M.L. p. 180)"),
    (296, "ch. v. § hi.)", "ch. v. § III.)"),
    (103, "(7 + 1; 9-1; 4 x 2; 24 f 3;", "(7 + 1; 9 − 1; 4 × 2; 24 ÷ 3;"),
    (272, "y or 2,", "y or z,"),
    (272, "y ‘of the other", "y¹ of the other"),
    (272, "with ^ and x1.", "with x and x¹."),
    (272, "length x * into", "length x¹ into"),
    (273, "x ‘= x—vt.", "x¹ = x − vt."),
    (276, "the x-vt of", "the x − vt of"),
    (151, "by 4. 9 seconds", "by 4·9 seconds"),
    (280, "Relativity Subiect to", "Relativity Subject to"),   # misprint: book-errors.md
    # the Note on colour-vision (pp. 241–242): the Greek letters of its formulas, which the readings took for Latin
    (257, "a +, a—, and / 3-f, / 3—.", "α+, α−, and β+, β−."),
    (258, "which gives a-B-(in due proportion)", "which gives α−β− (in due proportion)"),
    (258, "the combination a + B +.", "the combination α+β+."),
    (258, "75 % a + with 25 % ß + we get a", "75% α+ with 25% β+ we get a"),
    (258, "25 % a + with 75 % / 3 + we", "25% α+ with 75% β+ we"),
    (258, "with, say, a + B-in", "with, say, α+β− in"),
    (258, "amount of a-process and of\nB-process", "amount of α-process and of\nβ-process"),
    (258, "correlation of a—with blue-green, and of\nB—with", "correlation of α− with blue-green, and of\nβ− with"),
]

CORRECTIONS_1927 = []       # (the scripts' shared name for a later printing's corrections: none in this book)
