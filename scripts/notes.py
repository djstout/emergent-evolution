"""Number the notes and tie each to its reference mark in the text.

The book numbers its notes with superior figures, afresh on each page. The readings garble the small figures, often
into !, ?, *, °, ® or •, and set them off from the word as a separate token. So, in proofreading/text.md (from
scripts/layout.py):

  - the notes are numbered through the book (the EPUB's note numbers), and each figure read is checked against its
    place on its page; a note carried over from the page before ("[+] …") is joined to it;
  - on each page, the marks in the text are found in order: a symbol, or a figure equal to the number of a note on the
    page, standing after a word or a closing mark; there must be as many as the page has notes. MARKS (below), checked
    on the scan, gives the mark's exact text where this finds the wrong one or none.

Writes proofreading/text-notes.md: the text with each mark as [^n] and each note as "[^n]: text".
Reports problems in proofreading/notes-check.md.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT = ROOT / "proofreading" / "text.md"
OUT = ROOT / "proofreading" / "text-notes.md"
REPORT = ROOT / "proofreading" / "notes-check.md"

SYMBOL = r"[*°®•]"
PUNCT_SYMBOL = r"[!?]"     # a figure read as ! or ?: only after a stop or a closing mark
# Marks settled on the scan, where the search finds the wrong ones or none: PDF page -> [(text as read, text with ⟨⟩
# where the mark stands)], one for each note on the page, in order. The readings often take a superior figure for a
# closing quotation mark, or drop it.
MARKS = {
    1187: [("quality. t Similarly", "quality.⟨⟩ Similarly"), ("contents” 2:", "contents”⟨⟩:"),
           ("nothing more. “What", "nothing more.⟨⟩ What")],
    1130: [("E. B. Holt.’ According", "E. B. Holt.⟨⟩ According"), ("provoking specific 2 neural", "provoking specific⟨⟩ neural")],
    1265: [("properly qualities. ‘Strangely", "properly qualities.⟨⟩ Strangely")],
    40: [("distinct,’ you", "distinct,⟨⟩ you")],
    346: [("within it. ‘", "within it.⟨⟩")],
    1121: [("Bosanquet, ‘that", "Bosanquet,⟨⟩ that")],
    1343: [("W. James ‘describes as « a character", "W. James⟨⟩ describes as “a character")],
    1440: [("the soul. “1", "the soul.”⟨⟩")],
    23: [('hence.” “!', 'hence.”⟨⟩')],
    31: [('aware’;', 'aware⟨⟩;')],
    36: [('ere the object is physical.', 'ere the object is physical.⟨⟩')],
    42: [('ts, located in my body.', 'ts, located in my body.⟨⟩')],
    63: [('matter to a later page.!', 'matter to a later page.⟨⟩')],
    80: [('Mr. Langevin,', 'Mr. Langevin,⟨⟩')],
    98: [('upposed perfectly simple.', 'upposed perfectly simple.⟨⟩')],
    99: [('point-instants.', 'point-instants.⟨⟩')],
    114: [('attention.’ The', 'attention.⟨⟩ The')],
    120: [('later part of our inquiry.!', 'later part of our inquiry.⟨⟩')],
    125: [('e in a well-known passage.', 'e in a well-known passage.⟨⟩')],
    128: [('s in the cerebral cortex.', 's in the cerebral cortex.⟨⟩')],
    138: [('directed backwards.', 'directed backwards.⟨⟩')],
    139: [('life. “1', 'life.”⟨⟩')],
    143: [(' beginning of our scale. 1', ' beginning of our scale.⟨⟩'), ('uration is vastly smaller?', 'uration is vastly smaller?⟨⟩')],
    167: [('recently by Mr. Russell.', 'recently by Mr. Russell.⟨⟩'), ('sure to a growing bulk.', 'sure to a growing bulk.⟨⟩')],
    178: [(' laws to sensible material.', ' laws to sensible material.⟨⟩')],
    184: [('both physical and mental.', 'both physical and mental.⟨⟩')],
    190: [('operations. 1', 'operations.⟨⟩'), ('geometry.” *', 'geometry.”⟨⟩'), ('what relations are.', 'what relations are.⟨⟩')],
    191: [(' in an article in Scientia.', ' in an article in Scientia.⟨⟩')],
    193: [('form,', 'form,⟨⟩')],
    196: [('nal aspect; so is relation.', 'nal aspect; so is relation.⟨⟩')],
    197: [('propositions.', 'propositions.⟨⟩')],
    200: [('of Minkowski’s Space-Time,', 'of Minkowski’s Space-Time,⟨⟩')],
    211: [('is this, “', 'is this,⟨⟩'), ('less full? and', 'less full⟨⟩ and')],
    221: [('or the like.', 'or the like.⟨⟩'), ('recent writer? propo', 'recent writer⟨⟩ propo')],
    226: [(' has been pointed out', ' has been pointed out⟨⟩')],
    229: [('‘curvature’ ‘of Space', '‘curvature’⟨⟩ of Space')],
    240: [('element a varies.', 'element a varies.⟨⟩'), ('another context.?', 'another context.⟨⟩'), ('by Plato himself.', 'by Plato himself.⟨⟩')],
    242: [('eries but outside it. 1', 'eries but outside it.⟨⟩')],
    247: [('does not find. “', 'does not find.⟨⟩')],
    255: [('these two notions intermixed.', 'these two notions intermixed.⟨⟩')],
    256: [('existence.', 'existence.⟨⟩')],
    259: [(' from “saltatory” ones.', ' from “saltatory” ones.⟨⟩')],
    261: [(' distance between them.', ' distance between them.⟨⟩')],
    267: [('like James,’', 'like James,⟨⟩'), ('conceptual identity?', 'conceptual identity⟨⟩')],
    284: [('adequately...', 'adequately.⟨⟩')],
    285: [('the one quality!', 'the one quality.⟨⟩')],
    289: [('### A. Substance1', '### A. Substance⟨⟩'), ('Space-Time 2)', 'Space-Time⟨⟩)')],
    294: [('of things.', 'of things.⟨⟩')],
    307: [('earlier chapter ‘of', 'earlier chapter⟨⟩ of')],
    310: [('akin to spirit,', 'akin to spirit,⟨⟩')],
    313: [('bodies,” says Mr. Russell,', 'bodies,” says Mr. Russell,⟨⟩')],
    315: [('certain order.', 'certain order.⟨⟩')],
    316: [('geometrical ones. “', 'geometrical ones.⟨⟩')],
    317: [('nticipate a later chapter,', 'nticipate a later chapter,⟨⟩')],
    323: [('C. S. Myers ‘that', 'C. S. Myers⟨⟩ that')],
    328: [(' this constitutes measurement.', ' this constitutes measurement.⟨⟩'), ('r than one of the third.?', 'r than one of the third.⟨⟩')],
    336: [('1, itself It', '1, itself.⟨⟩ It'), ('a square. 2', 'a square.⟨⟩')],
    344: [('dyad.', 'dyad.⟨⟩')],
    365: [('ping of empirical universals.', 'ping of empirical universals.⟨⟩')],
    366: [('relative reality!', 'relative reality⟨⟩')],
    1026: [('s physiologically correct,', 's physiologically correct,⟨⟩')],
    1030: [('out ‘) that', 'out⟨⟩) that')],
    1039: [('flicker.’” 1', 'flicker.’⟨⟩'), ('unity of mind.” 2', 'unity of mind.”⟨⟩'), ('two eyes.', 'two eyes.⟨⟩')],
    1043: [('pretation of that word,', 'pretation of that word,⟨⟩')],
    1045: [('int, to resume it later.', 'int, to resume it later.⟨⟩')],
    1048: [('of an unconscious mind. ‘', 'of an unconscious mind.⟨⟩')],
    1050: [('age of Dr. Morton Prince,', 'age of Dr. Morton Prince,⟨⟩')],
    1052: [('revealed to us as such?!', 'revealed to us as such?⟨⟩')],
    1055: [('other party.)', 'other party.⟨⟩'), ('most respects alike. But', 'most respects alike.⟨⟩ But')],
    1058: [('of mind ‘to', 'of mind⟨⟩ to')],
    1063: [('problem.', 'problem.⟨⟩'), ('body as momentary mind,?', 'body as momentary mind,⟨⟩')],
    1064: [(' on which mind is found.', ' on which mind is found.⟨⟩')],
    1066: [('Lloyd Morgan,', 'Lloyd Morgan,⟨⟩'), ('examples.?', 'examples.⟨⟩')],
    1067: [('re breaks up into finites,', 're breaks up into finites,⟨⟩')],
    1069: [('recall, ‘is', 'recall,⟨⟩ is'), ('continuous” with', 'continuous⟨⟩ with')],
    1071: [('occur.”’', 'occur.”⟨⟩'), ('no vacuum.?', 'no vacuum.⟨⟩'), ('Space’ 3', 'Space’⟨⟩')],
    1074: [('rroundings of the system,’', 'rroundings of the system,⟨⟩'), ('of electrons??', 'of electrons?⟨⟩')],
    1076: [('media proceed.', 'media proceed.⟨⟩')],
    1078: [('elongs to a later stage, ‘', 'elongs to a later stage,⟨⟩')],
    1080: [('manifestations. ‘Or', 'manifestations.⟨⟩ Or'), ('so effectively.’', 'so effectively.⟨⟩')],
    1085: [('summary ‘)', 'summary⟨⟩)')],
    1086: [('mechanical. ‘', 'mechanical.⟨⟩')],
    1092: [('perfection ‘or', 'perfection⟨⟩ or')],
    1098: [('not all ‘of', 'not all⟨⟩ of')],
    1103: [('ere is, as before explained,', 'ere is, as before explained,⟨⟩')],
    1105: [('temporal world. ‘', 'temporal world.⟨⟩'), ('and error.?', 'and error.⟨⟩')],
    1109: [(' has already been discussed.', ' has already been discussed.⟨⟩')],
    1116: [('Mr. Stout,', 'Mr. Stout,⟨⟩'), ('lars or even of a sensation.?', 'lars or even of a sensation.⟨⟩')],
    1125: [('subsequent chapter. ‘', 'subsequent chapter.⟨⟩')],
    1129: [('already in the Introduction,', 'already in the Introduction,⟨⟩')],
    1132: [('ot that I see the colour.', 'ot that I see the colour.⟨⟩')],
    1134: [('suggests ‘that', 'suggests⟨⟩ that'), ('light?', 'light.⟨⟩')],
    1138: [('feeling’)', 'feeling⟨⟩)'), ('Mr. Ward 2', 'Mr. Ward⟨⟩')],
    1139: [('mpulsive conation itself,', 'mpulsive conation itself,⟨⟩')],
    1142: [(' have occasion to return.’', ' have occasion to return.⟨⟩'), ('now only refer. “', 'now only refer.⟨⟩'), ('element of cognition.', 'element of cognition.⟨⟩')],
    1144: [('of it. 1 Thus', 'of it.⟨⟩ Thus'), ('pleasure-localities? (which', 'pleasure-localities⟨⟩ (which')],
    1146: [('ter of non-mental things.', 'ter of non-mental things.⟨⟩')],
    1152: [('unaltered. ‘Psychologically', 'unaltered.⟨⟩ Psychologically'), ('of sensing.’', 'of sensing.⟨⟩')],
    1162: [('of imagination or reproduction.', 'of imagination or reproduction.⟨⟩')],
    1175: [('Introduction ‘we', 'Introduction⟨⟩ we')],
    1182: [('sensing.', 'sensing.⟨⟩')],
    1183: [(' and not with its quality.', ' and not with its quality.⟨⟩')],
    1184: [(' but only that of consciousness.', ' but only that of consciousness.⟨⟩')],
    1185: [('lly enables us to do. ‘', 'lly enables us to do.⟨⟩')],
    1188: [('of the subject. But', 'of the subject.⟨⟩ But')],
    1192: [('possible to state.', 'possible to state.⟨⟩')],
    1199: [('the last of these researches,', 'the last of these researches,⟨⟩')],
    1208: [('at different points,', 'at different points,⟨⟩')],
    1211: [('these matters,', 'these matters,⟨⟩')],
    1217: [('would be no such appearance. }', 'would be no such appearance.⟨⟩')],
    1218: [('displaced. ‘A baby', 'displaced.⟨⟩ A baby'), ('other.”', 'other.⟨⟩')],
    1237: [(' object and not a judgment.', ' object and not a judgment.⟨⟩')],
    1243: [('belief.', 'belief.⟨⟩')],
    1244: [('thus, Mr. Bradley thinks,', 'thus, Mr. Bradley thinks,⟨⟩'), ('ils are left to a note?', 'ils are left to a note?⟨⟩')],
    1246: [('in love.', 'in love.⟨⟩')],
    1254: [('reverse order!', 'reverse order⟨⟩')],
    1257: [('values ‘)', 'values⟨⟩)'), ('others false,’', 'others false,⟨⟩')],
    1261: [('ness and beauty. ‘', 'ness and beauty.⟨⟩')],
    1268: [('whole Reality.', 'whole Reality.⟨⟩'), ('or object judged.?', 'or object judged.⟨⟩')],
    1282: [('Mr. Stout ‘has', 'Mr. Stout⟨⟩ has')],
    1285: [(' in more intimate connection.', ' in more intimate connection.⟨⟩')],
    1292: [('ted in an earlier passage,', 'ted in an earlier passage,⟨⟩')],
    1293: [(' their difference follow.', ' their difference follow.⟨⟩')],
    1305: [('pletely virtuous,', 'pletely virtuous,⟨⟩')],
    1312: [('ciating mind itself?', 'ciating mind itself?⟨⟩')],
    1326: [('the ground of the smell.', 'the ground of the smell.⟨⟩')],
    1331: [('as been mentioned before', 'as been mentioned before⟨⟩')],
    1336: [('analysed before.', 'analysed before.⟨⟩')],
    1338: [('pointed out, ‘the', 'pointed out,⟨⟩ the'), ('outcome of it,’ confirm', 'outcome of it,⟨⟩ confirm')],
    1341: [('the « Society of the Free and Easy “1-a title', 'the “Society of the Free and Easy”⟨⟩—a title')],
    1362: [('worshipful.', 'worshipful.⟨⟩')],
    1363: [('ly limited use of analogy.', 'ly limited use of analogy.⟨⟩')],
    1364: [('“the hierarchy of ministration” 1', '“the hierarchy of ministration”⟨⟩'), ('its own material?', 'its own material?⟨⟩')],
    1370: [('a note?)', 'a note⟨⟩)'), ('infinite God; 2', 'infinite God;⟨⟩')],
    1372: [('the nation.)', 'the nation.⟨⟩')],
    1377: [('d, to slake God’s thirst. 2', 'd, to slake God’s thirst.⟨⟩')],
    1380: [('on is open to our powers.', 'on is open to our powers.⟨⟩')],
    1386: [('stitution and its deity.', 'stitution and its deity.⟨⟩')],
    1393: [('depression at its misfortunes. +', 'depression at its misfortunes.⟨⟩')],
    1394: [('peculiar flavour.', 'peculiar flavour.⟨⟩')],
    1400: [('hrough the social emotion,', 'hrough the social emotion,⟨⟩')],
    1408: [('with either of them.’', 'with either of them.⟨⟩')],
    1409: [(' the system is so indefinite. ‘', ' the system is so indefinite.⟨⟩')],
    1421: [('single item. “', 'single item.⟨⟩')],
    1423: [('condition of the atmosphere,', 'condition of the atmosphere,⟨⟩'), ('ve taken place in Messina.?', 've taken place in Messina.⟨⟩'), ('ment is first evoked.', 'ment is first evoked.⟨⟩')],
    1425: [('at allt. We', 'at all.⟨⟩ We'), ('are quoted,?', 'are quoted,⟨⟩')],
    1426: [('that admirable work. 1. According', 'that admirable work.⟨⟩ According'), ('call religion.” 2', 'call religion.”⟨⟩'), ('not to be moral,’’ *', 'not to be moral,”⟨⟩'), ('be religious.” 4', 'be religious.”⟨⟩'), ('to be hungry. s', 'to be hungry.⟨⟩')],
    1439: [(' is not undone by reformation.!', ' is not undone by reformation.⟨⟩')],
    1442: [('only accept.', 'only accept.⟨⟩')],
    1445: [('There is an old question', 'There is an old question⟨⟩')],
    1446: [(' to assuage God’s suffering.', ' to assuage God’s suffering.⟨⟩')],
}
# Quotation marks and the like, read on the scan, in the text with its marks: (as read, as printed); each once.
FIXES = [
    ("p. 181b.\u2028| See Burnet, Gk. Phil.\u2028Pt. i.", "p. 181b. See Burnet, Gk. Phil. Pt. i."),   # one paragraph
    ("A Reading of\u2028Earth.", "A Reading of Earth."),
    ("\u2028| The stanza I think of more particularly is:", "\u2028The stanza I think of more particularly is:"),   # prose
    ("the SouthEastern Union", "the South-Eastern Union"),
    ("vol. iii. p. 424) •", "vol. iii. p. 424)."),
    ("the working ‘of two laws", "the working of two laws"),
    ("the “substance”’ which", "the “substance” which"),
    ("or “like ‘—the", "or ‘like’—the"),
    ("“Vd go", "“I’d go"),
    ("is largely ‘derived", "is largely derived"),
    ("the two #’ s of", "the two b’s of"),
    ("subjects “(granted", "subjects” (granted"),
    ("is y ‘= 4ax", "is y² = 4ax"),
    ("] ‘) The relation", "]) The relation"),
    ("between • difference or interval’", "between ‘difference or interval’"),
    ("‘“And’ means combination and ‘but ‘disjunction", "‘And’ means combination and ‘but’ disjunction"),
    ("other persons ‘bodies.", "other persons’ bodies."),
    ("• Matter and Ether, ‘Adamson", "‘Matter and Ether,’ Adamson"),
    ("But’ mechanism’ or", "But ‘mechanism’ or"),
    ("quality /’ and", "quality l′ and"),
    ("to the level L’.", "to the level L′."),
    ("quality / ‘constitute", "quality l′ constitute"),
    ("] ‘“we must assume", "] “we must assume"),
    ("• The Status of Sense-Data ‘)", "‘The Status of Sense-Data’)"),
    ("• Basis of Realism’", "‘Basis of Realism’"),
    ("has * knowledge ‘of them", "has ‘knowledge’ of them"),
    ("what it’ contemplates’", "what it ‘contemplates’"),
    ("“behaviourism ‘which", "‘behaviourism’ which"),
    ("sense of • mine’", "sense of ‘mine’"),
    ("• The Coming Philosophy’", "‘The Coming Philosophy’"),
    ("« Foundations and Sketch-plan", "‘Foundations and Sketch-plan"),
    ("« integration “as Mr. Watt", "“integration” as Mr. Watt"),
    ("vol. vi. Are the intensity", "vol. vi. ‘Are the intensity"),
    ("quantitative?’ IT. § 1.)", "quantitative?’ II. § 1.)"),
    ("“‘Sensation in", "“Sensation in"),
    ("so-called “extensity’", "so-called ‘extensity’"),
    ("in turn’ enjoys ‘its", "in turn ‘enjoys’ its"),
    ("intensity. “The fact", "intensity. The fact"),
    ("both’ localised’", "both ‘localised’"),
    ("a “localised ‘sensation", "a ‘localised’ sensation"),
    ("T. P. Nunn:’ Are", "T. P. Nunn: ‘Are"),
    ("‘felt contour, ; for", "‘felt contour,’ for"),
    ("Scott,’ On the", "Scott, ‘On the"),
    ("the two women “(Life", "the two women” (Life"),
    ("“to be”’’ in", "“to be”’ in"),
    ("• Collective willing and truth ‘(Mind", "‘Collective willing and truth’ (Mind"),
    ("‘correctly? I am", "‘correctly.’ I am"),
    ("• Local Patriotism", "‘Local Patriotism"),
    ("the’ person’", "the ‘person’"),
    ("« Conational Psychology.’", "‘Conational Psychology.’"),
    ("• Collective willing and truth’ I", "‘Collective willing and truth’ I"),
    ("persons ‘property)", "persons’ property)"),
    ("• Notes on the theory of value, ‘describing", "‘Notes on the theory of value,’ describing"),
    ("lower “values’", "lower ‘values’"),
    ("happiness,” ‘< and said", "happiness,” “and said"),
    ("is:” free, as being", "is: “free, as being"),
    ("The phrase « free and", "The phrase “free and"),
    ("• Freedom ‘in", "‘Freedom’ in"),
    ("when ‘he protests", "when he protests"),
    ("sensa.’ ‘The spatio", "sensa.’ The spatio"),
    ("be “transformed’", "be ‘transformed’"),
    ("becoming”’ which", "becoming” which"),
    ("Mr. M ‘Dougall", "Mr. M‘Dougall"),
    ("God’s “knowing’ is", "God’s ‘knowing’ is"),
    ("his” knowledge’", "his ‘knowledge’"),
    ("or « consciousness as such”", "or “consciousness as such”"),
    ("etc.’’),", "etc.”),"),
    ("praise’’ are", "praise” are"),
    ("feeling of” blessedness", "feeling of “blessedness"),
    ("uneasiness.”’ Worship", "uneasiness.” Worship"),
    ("(iii. 305). ‘There is", "(iii. 305). There is"),
    ("heart”’ but", "heart” but"),
    ("character’ a feeling", "character a feeling"),
    ("« morality is the nature of things. “The history", "“morality is the nature of things.” The history"),
    ("deity. • We have", "deity. We have"),
    ("time.” Evil, O Glaucon, “says", "time. “Evil, O Glaucon,” says"),
    ("dialogue,” will not vanish", "dialogue, “will not vanish"),
    ("“If our ideals,”” says", "“If our ideals,” says"),
    ("‹ The elements of experience and their", "‘The elements of experience and their"),
    ("1911. Seealso", "1911. See also"),
    ("“Horw os Kexpwopdrirra: (De az. iii. 2).", "Ἔστιν ὡς κεχρωμάτισται (De an. iii. 2)."),
    ("| « You dedicate", "| “You dedicate"),
    ("pp » 504-5", "pp. 504-5"),
    ("nature of which 1 need not", "nature of which I need not"),
    ("boils at 212 ° F.", "boils at 212° F."),
]


# A note on a note: PDF page -> (text in the note before, with ⟨⟩ where the last note's mark stands).
NOTE_IN_NOTE = {1192: ("remembering emotions, 1 but", "remembering emotions,⟨⟩ but")}


def candidates(body, numbers):
    """(start, end) of each likely mark in a page's text, in order."""
    found = []
    for m in re.finditer(rf"(?<=[\w.,;:’”)\]])\s?(\d\s?{SYMBOL}|{SYMBOL}(?: ?{SYMBOL})?|(?<=[.,;:’”)]){PUNCT_SYMBOL}|\d{{1,2}})"
                         rf"(?=[\s.,;:’”)—]|$)", body):
        tok = m.group(1)
        if tok == "*" and not m.group(0).startswith(" "):
            continue        # the asterisk of an italic phrase
        if re.fullmatch(r"\d{1,2}", tok) and (m.start() == 0 or body[m.start() - 1] == "\n" or m.group(0)[0] == "\n"):
            continue        # the figure of a numbered paragraph
        if re.fullmatch(rf"\d\s?{SYMBOL}", tok) and int(tok[0] + "0") // 10 not in {n // 10 for n in numbers if n >= 10}:
            continue
        if re.fullmatch(r"\d{1,2}", tok):
            if int(tok) not in numbers:
                continue
            before = body[max(0, m.start() - 12):m.start()]
            # a figure in a reference (Part I, 52; Ch. II, 15) or a date is not a mark
            if re.search(r"(?:Part|Ch|Sect|Bk|Book|[IVX]+|\d)[.,]?\s?$", before):
                continue
        found.append((m.start(), m.end()))
    return found


def stray_quotes(body):
    """(start, end) of each closing quotation mark with no opening one before it on the page: the readings often take
    a superior figure for one ("justification.’ Difficult"). An apostrophe within or ending a word is not one."""
    out, open_ = [], {"’": 0, "”": 0}
    for m in re.finditer(r"[‘“’”]", body):
        c = m.group(0)
        if c in "‘“":
            if c == "‘" and m.start() and body[m.start() - 1].isalpha():
                continue
            open_["’" if c == "‘" else "”"] += 1
            continue
        if c == "’" and m.end() < len(body) and body[m.end()].isalpha():
            continue                                    # don’t, Bergson’s
        if c == "’" and re.search(r"(?:s|in)$", body[max(0, m.start() - 3):m.start()]) and \
                re.match(r" [a-z]", body[m.end():m.end() + 2]) and not open_["’"]:
            pass                                        # a plural possessive (the senses’ data) is also stray
        if open_[c]:
            open_[c] -= 1
            continue
        if m.start() and re.match(r"[\w.,;:)]", body[m.start() - 1]) and re.match(r"\s|$", body[m.end():m.end() + 1]):
            out.append((m.start(), m.end()))
    return out


def stray_openers(para):
    """An opening quotation mark just after a note's mark, which nothing in the paragraph closes, is the figure read
    twice."""
    for m in reversed(list(re.finditer(r"(?<=\]) ([‘“])(?=\w)", para))):
        a, b = ("‘", "’") if m.group(1) == "‘" else ("“", "”")
        rest = para[m.end():]
        if len(re.findall(rf"{b}(?!\w)", rest)) <= rest.count(a):
            para = para[:m.start()] + " " + para[m.end():]
    return para


def printed_style(s):
    """As the book sets them: ellipses spaced (". . .", after a sentence ". . . .")."""
    s = re.sub(r"(?<=\w)\.\.\.\.", ". . . .", s)
    s = re.sub(r"“\s?\.\.\.\s?", "“. . . ", s)
    s = re.sub(r"\s?\.\.\.(?=\S)(?![”’.])", " . . . ", s)
    s = re.sub(r"\s?\.\.\.", " . . .", s)
    return s


def main():
    lines = TEXT.read_text(encoding="utf-8").split("\n")
    # pass 1: number the notes
    seq, on_page, chapter, page = 0, 0, "Preface", None
    notes = {}        # line index -> (page, number, chapter, text)
    report = []
    last = None       # the line index of the last note, which a "[+]" line carries on
    for i, l in enumerate(lines):
        m = re.match(r"<!-- Page (\d+)", l)
        if m:
            page, on_page = int(m.group(1)), 0
        elif re.match(r"#{1,2} ", l):
            chapter = l.lstrip("# ")
        elif l.startswith("[+] "):
            if last is None:
                sys.exit(f"page {page}: a note carried on with no note before it")
            if notes[last][0] in NOTE_IN_NOTE:      # the note on a note is whole; the note it belongs to carries on
                last = sorted(notes)[-2]
            p0, n0, ch0, b0 = notes[last]
            notes[last] = (p0, n0, ch0, (b0[:-1] + l[4:]) if b0.endswith("-") else b0 + " " + l[4:])
            lines[i] = None
        elif re.match(r"\[[^\]]*\] ", l):
            seq += 1
            on_page += 1
            mark, body = re.match(r"\[([^\]]*)\] (.*)", l).groups()
            body = re.sub(rf"^(?:{SYMBOL}\s?)+", "", body)   # a mark read twice ("1 ° Cf.")
            if mark.isdigit() and int(mark) != on_page and not (page in NOTE_IN_NOTE and int(mark) == 1):
                report.append(f"| {page} | {chapter} | note {on_page} on the page | figure read as {mark} |")
            notes[i] = (page, seq, chapter, body)
            last = i
    # pass 2: the marks, page by page
    by_page = {}
    for i, (p, n, ch, _) in notes.items():
        by_page.setdefault(p, []).append(n)
    out, page, cur_chapter = [], None, "Preface"
    unmatched = 0
    page_lines = []

    def emit_page():
        nonlocal unmatched
        if page is None:
            return
        nums = by_page.get(page, [])
        inner = None
        if page in NOTE_IN_NOTE:
            inner, nums = nums[-1], nums[:-1]
            old, new = NOTE_IN_NOTE[page]
            k = next(k for k, l in enumerate(page_lines) if l.startswith(f"[^{nums[-1]}]: "))
            if page_lines[k].count(old) != 1:
                sys.exit(f"NOTE_IN_NOTE[{page}]: {old!r} not in note {nums[-1]}")
            page_lines[k] = page_lines[k].replace(old, new.replace("⟨⟩", f"[^{inner}]"))
        # a mark settled in MARKS may stand in a heading (Appendix X's title)
        body_idx = [j for j, l in enumerate(page_lines)
                    if l and not l.startswith(("<!--", "[^", "{")) and (page in MARKS or not l.startswith("#"))]
        joined = "\n".join(page_lines[j] for j in body_idx)
        if page in MARKS:
            fixes = MARKS[page]
            if len(fixes) != len(nums):
                sys.exit(f"MARKS[{page}]: {len(fixes)} marks for notes {nums}")
            for (old, new), n in zip(fixes, nums):
                if joined.count(old) != 1:
                    sys.exit(f"MARKS[{page}]: {old!r} occurs {joined.count(old)} times")
                joined = joined.replace(old, new.replace("⟨⟩", f"[^{n}]"))
            spans = []
        else:
            spans = candidates(joined, set(range(1, len(nums) + 1))) if nums else []   # figures as printed: per page
            if nums and len(spans) < len(nums):
                more = sorted(set(spans) | set(stray_quotes(joined)))
                if len(more) == len(nums):
                    spans = more
        if nums and page not in MARKS and len(spans) != len(nums):
            unmatched += 1
            report.append(f"| {page} | {cur_chapter} | notes {', '.join(map(str, nums))} | "
                          f"{len(spans)} marks found: {'; '.join(repr(joined[max(0, a - 15):b]) for a, b in spans)} |")
            spans = []
        for (a, b), n in sorted(zip(spans, nums), reverse=True):
            joined = joined[:a] + f"[^{n}]" + joined[b:]
        new = joined.split("\n") if body_idx else []
        for j, k in enumerate(body_idx):
            page_lines[k] = new[j]
        out.extend(page_lines)

    for i, l in enumerate(lines):
        if l is None:
            continue
        if l.startswith("<!-- Page"):
            emit_page()
            page = int(re.match(r"<!-- Page (\d+)", l).group(1))
            page_lines = [l]
            continue
        if re.match(r"#{1,2} ", l):
            cur_chapter = l.lstrip("# ")
        if i in notes:
            _, n, _, body = notes[i]
            l = f"[^{n}]: {body}"
        page_lines.append(l)
    emit_page()
    text = "\n".join(l for l in out if l is not None)
    for old, new in FIXES:
        if text.count(old) != 1:
            sys.exit(f"FIXES: {old!r} occurs {text.count(old)} times")
        text = text.replace(old, new)
    text = text.replace("Brit. Fourn.", "Brit. Journ.")          # the italic J read as F
    text = "\n".join(stray_openers(l) for l in text.split("\n"))
    OUT.write_text(printed_style(text), encoding="utf-8")
    REPORT.write_text("# Notes to check on the scan\n\n| PDF | chapter | notes | problem |\n|---|---|---|---|\n"
                      + "\n".join(report) + "\n", encoding="utf-8")
    print(f"{len(notes)} notes; {unmatched} pages with marks to settle; {len(report)} lines in {REPORT.name}")


if __name__ == "__main__":
    main()
