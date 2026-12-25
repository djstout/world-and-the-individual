"""Corrections to the reconciled text (proofreading/reconciled.md), each checked on the scan.

PROOFREADING: (PDF page, text as reconciled, text as printed). Each old text must occur exactly once on its page,
and a correction must keep the page's count of lines: the lines' geometry, the headings (layout.STRUCTURE) and the
hand-set lines are found by their place on the page. A line to drop becomes empty; a signature or date set at the right
of a line stays on it (layout.split_signatures sets it on a line of its own).

These are words every reading got wrong the same way, so the vote could not see them, and the book's obvious
misprints (listed in proofreading/book-errors.md and in the note on the text).
"""

PROOFREADING = [
    # the book's misprints
    (345, "fuller develope-", "fuller develop-"),          # "develope-ment": development, as everywhere else
    (469, "istic of every region", "teristic of every region"),   # "charac-istic" in every copy: characteristic
    (1294, "not comdemn-", "not condemn-"),
    (73, "indentify to be", "identify to be"),
    (118, "avrb / xe0’ avrov povoeidts del & v,", "αὑτὸ μεθ’ αὑτοῦ μονοειδὲς ἀεὶ ὄν,"),   # printed ἀυτοῦ μονοειδές
    (253, "its valididy,", "its validity,"),
    (416, "the unversality of", "the universality of"),
    (435, "between terrestial and", "between terrestrial and"),
    (454, "popular pyschology", "popular psychology"),
    (593, "fuller knowedge", "fuller knowledge"),
    (600, "and beecause one", "and because one"),
    (1424, "elements, apears in", "elements, appears in"),
    (1445, "procesess,—no one", "processes,—no one"),
    # misreadings every reading shared
    (318, "1 + ^ + ^,", "1 + ½ + ¼,"),
    (544, "f (f (p))", "f(f(p))"),
    (562, "alone, F ^ and F,", "alone, F₁, and F,"),
    (562, "F2. Then the problem, How are Fl and F2 related?", "F₂. Then the problem, How are F₁ and F₂ related?"),
    (599, "p. 15, § § 4, 59,", "p. 15, §§ 4, 59,"),
    (1132, "then m ‘, and so on.", "then m², and so on."),
    (318, '1 + 1, 1 + 1 + ^, l + £-| ~ | + £,', "1 + ½, 1 + ½ + ¼, 1 + ½ + ¼ + ⅛,"),
    (118, "avrb / ca0 ‘", "αὐτὸ καθ’"),
    (575, "AetVcrat ovi > Swa / xei ewxi TO a-rrcipov.", "λείπεται οὖν δυνάμει εἶναι τὸ ἄπειρον."),
    (1327, "with lago the", "with Iago the"),
    (530, "is called’ infinite ‘when", "is called ‘infinite’ when"),
    (556, "bare conjunction, » is", "bare conjunction,” is"),
    (535, "a “, where n is any one", "aⁿ, where n is any one"),        # the power aⁿ
    (536, "the form a “, where n", "the form aⁿ, where n"),
    (550, "züige der Geometrie", "züge der Geometrie"),
]


CORRECTIONS_1927 = []      # (none: the first printing is followed throughout)


# Dates in italic the readings garbled (9th as "2th" or "gtA", 10th as "loth"), each read on the scan: on its page,
# every occurrence of the old text becomes the new
DATES_ON_PAGE = []
