"""Corrections to the reconciled text (proofreading/reconciled.md), each checked on the scan.

PROOFREADING: (PDF page, text as reconciled, text as printed). Each old text must occur exactly once on its page.

These are words every reading got wrong the same way, so the vote could not see them, and the book's obvious
misprints (listed in proofreading/book-errors.md and in the note on the text).
"""

PROOFREADING = [
    (1288, "my mind when |\nacted", "my mind when I\nacted"),
    (114, "cannot do it, Sir, because i", "cannot do it, Sir, because——”"),
    (1187, "SPps149c8:", "3 Pp. 149 ff."),                      # the page's third note, read as a library stamp
    (1187, "Ursprumg", "Ursprung"),
    (1167, "Aoywrpg tive v0, 52 b.", "Λογισμῷ τινι νόθῳ, 52 b."),
    # found by comparing with the 1927 printing, which reads these the same as the 1920 scan
    (48, "pp. 323 Hh,", "pp. 323 ff."),
    (67, "continuum atall.", "continuum at all."),
    (232, "minutely. Iam content", "minutely. I am content"),
    (248, "no categoria] reason", "no categorial reason"),
    (335, "pp-320 ff.", "pp. 320 ff."),
    (337, "7 + 5 andI + tI is 2.", "7 + 5 and 1 + 1 is 2."),
    # words the readings ran together, where the book sets them close
    (56, "Aperson might well becontent", "A person might well be content"),
    (65, "problemor difficulty", "problem or difficulty"),
    (76, "between a andc.", "between a and c."),
    (186, "is reallya sensation", "is really a sensation"),
    (1087, "Itis onlydead", "It is only dead"),
    (1350, "therea ‘might’", "there a ‘might’"),
    # words and lines every reading got wrong
    (1232, "the mindj from", "the mind from"),                    # a pencil mark after the word
    (1237, "iment-ae but itsise lesssthan “a >-work: of art", "ment. But it is less than a work of art"),
    (1277, "the true delieving with", "the true believing with"),
    (1313, "percipt, but esse", "percipi, but esse"),
    (1315, "Slsee: thiswalive, s “luseeuthis * torm “solid; “1-seesthis",
     "‘I see this alive,’ ‘I see this form solid,’ ‘I see this"),
    (1319, "(like lago’s)", "(like Iago’s)"),
    (1341, "(4utobio-", "(Autobio-"),
    (1066, "vol. xvili.,", "vol. xviii.,"),
    (1114, "ch. vil. pp. 192", "ch. vii. pp. 192"),
    (1144, "ch. ili. § 52", "ch. iii. § 52"),
    (1349, "N. S. xiil.,", "N. S. xiii.,"),
    # the Greek, which the readings made Latin letters of
    (206, "(uéyora yévn", "(μέγιστα γένη"),
    (206, "tov dvtwv). According", "τῶν ὄντων). According"),
    (263, "“Kore pev 7d add, 7d Se evar od 7d adrd.", "Ἔστι μὲν τὸ αὐτό, τὸ δὲ εἶναι οὐ τὸ αὐτό."),
    (350, "(dAXAoiwous)", "(ἀλλοίωσις)"),
    (1152, "particular 7éde 71, but perception is of such and such (rod", "particular τόδε τι, but perception is of such and such (τοῦ"),
    (1152, "TOLOvOE).", "τοιοῦδε)."),
    # the subscript figures of pp. 52–55 (a₁, A₁, c₂), which the readings took for commas or dropped
    (72, "point a,, and", "point a₁, and"),
    (72, "aA from a, A, which", "aA from a₁A, which"),
    (72, "But a, might", "But a₁ might"),
    (72, "points a and a,, both", "points a and a₂, both"),
    (73, "the point a, before b", "the point a₁ before b"),
    (73, "other instant A, which may", "other instant A₁ which may"),
    (73, "A from A, since", "A from A₁ since"),
    (73, "\nA, might be before", "\nA₁ might be before"),
    (73, "Space, 4 and a, might", "Space, a and a₂ might"),
    (73, "arrived at a, at", "arrived at a₂ at"),
    (74, "and aA,. This", "and aA₁. This"),
    (74, "A, is after B", "A₁ is after B"),
    (74, "not before A,. All we need is that A, if", "not before A₁. All we need is that A₁ if"),
    (74, "aA,, but it", "aA₁, but it"),
    (74, "points ¢,, c,, or ¢,.", "points c₁, c₂, or c₃."),
    (74, "falls at c,.", "falls at c₁."),
    (75, "and not ¢, or ¢,.", "and not c₂ or c₃."),
    (75, "instant A,, which may be", "instant A₁, which may be"),
    (75, "at A or A, there", "at A or A₁ there"),
    (75, "A and A, since", "A and A₁ since"),
    (75, "and aA,\n", "and aA₁\n"),
    # notes of one line, which the readings garbled
    (63, "aU. Vsp. 147-", "1 Ch. v. p. 147."),
    (157, "PY Ch, This Pe 932", "1 Ch. iii. p. 93."),
    # a paragraph's last line, of one word, which every reading dropped
    (1381, "to many persons so precious, a\n", "to many persons so precious, a belief. 1\n"),
    (1170, "sense of that\nword\n", "sense of that\nword. 1\n"),                  # its stop and note mark
    # the pronoun I, which every reading took for the figure 1
    (149, "1 may find myself", "I may find myself"),
    (1051, "which 1 discuss", "which I discuss"),
    (1128, "world. 1 must", "world. I must"),
    (1147, "chapter 1 said", "chapter I said"),
    (1307, "1 mean by", "I mean by"),
    (1308, "though 1 see", "though I see"),
    (1316, "note, 1 may refer", "note, I may refer"),
    (1055, "Bk. Tot: 258 1, ‘(p. 128, ed. 1727:", "Bk. II. pt. 2, § 1, p. 128, ed. 1727:"),
    (1144, "article, • Über Gefühlsempfindungen ‘(Ztft.", "article, ‘Über Gefühlsempfindungen’ (Ztft."),
    (1408, "experience. ‘They appeal", "experience. They appeal"),
    (40, "two objects 1 experience", "two objects I experience"),
    # the book's own misprints (proofreading/book-errors.md)
    (1436, "the part of, a mind", "the part of a mind"),        # a stray comma
    (1314, "an object is beautful is not", "an object is beautiful is not"),
]


# The corrections of the 1927 impression of Volume I ("Except for the correction of a few errors of the press or verbal
# slips, the present impression is unaltered"), found where the Vision and Archive readings of the 1927 scan
# (in.ernet.dli.2015.207494) both differ from the 1920 text, and each read on both scans. They are applied after
# PROOFREADING and listed in the note on the text. Two places where the 1927 printing has a new misprint are kept as
# in 1920: "identify Space with matter" (p. 61, 1927 "identity") and "a motion is continuous" (p. 292, 1927 "notion").
CORRECTIONS_1927 = [
    (42, "experience this cerebral excitement\n", "experience this cerebral excitement as such\n"),
    (42, "cerebral excitement as such I do not see", "cerebral excitement I do not see"),
    (74, "the two-point instants", "the two point-instants"),
    (80, "M. Langevin,", "Mr. Langevin,"),
    (81, "less easily is readily seen to be a\nwhole of which", "less easily are readily seen to be\nwholes of which"),
    (162, "combination from their intrinsic", "combination with their intrinsic"),
    (198, "ride in it and without", "ride in it, without"),
    (230, "a category not yet to be", "a category yet to be"),
    (264, "a relation between the universal,", "a relation of the universal,"),
    (291, "the configurations of a thing", "the configuration of a thing"),
    (317, "identical with them, is", "identical with it, is"),
    (342, "at all, but only the first", "at all, or only the first"),
    (363, "in its different way.", "in his different way."),
]
