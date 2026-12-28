# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Devin Heitmueller <devin.heitmueller@gmail.com>
"""The cards of the detailed stream: the edge cases and interactions that the basic cards do not combine.

The basic cards test one feature each (a mid-row code, a style switch, a loss of data). The defects that decoders still had
after passing them were in the combinations: a code at the first or last column of a row, a command arriving in a style
other than the one it was written for, a loss of data while something is loaded but not displayed. These cards combine them.
They are in the detailed stream only (`build.py --detailed`); the basic stream does not change.

Three series:
  E01-E12  edge columns: the codes that move or fill the cursor, at columns 1, 2, 31 and 32, in pop-on, paint-on and roll-up
  T01-T06  transitions: a command sent while each caption style is displayed (and while a caption is loaded but not shown)
  L01-L06  loss of data (C.21) while a caption is displayed, loaded, rolling, painting or flashing

Every card carries `checks`: what each caption row must hold at stated times, written from the standard (not from the
reference model). `test_detailed.py` replays the stream through the model of reference.py and compares; a difference is a
bug in the model or in the card, and is settled by reading the standard.
"""
from cea608 import R
from testplan import (seg, group, E, A, REG, NORM, PREF, OPT, REC, INFO, UNSPEC, _DETAILED)

_DETAILED[0] = True
FCC = "47 CFR 15.119(f)(1)(x) (2005)"


def rt(c, row, text, **kw):
    return c.row_tokens(R(row, text, **kw))


# ================================================================ EDGE COLUMNS
group("Detailed: edge columns")

L30 = "abcdefghijklmnopqrstuvwxyz0123"          # 30 characters
L31 = L30 + "4"
L29 = L30[:29]
ALT = "".join(("{r}" if i % 2 == 0 else "{g}") + chr(97 + i) for i in range(16))       # 16 x (mid-row code + letter) = 32 cells


def alt_runs(last=None):
    runs = []
    for i in range(16):
        fg = "r" if i % 2 == 0 else "g"
        runs.append((2 * i + 1, " ", {"fg": fg}))
        runs.append((2 * i + 2, chr(97 + i) if not (last and i == 15) else last, {"fg": fg}))
    return runs


# A case is (text, first column, R() options, the runs the row must hold afterwards; None = not specified, not checked).
# The same cases run in pop-on, paint-on and roll-up style.
LEFT = [
    ("{r}AB", 1, dict(indent0=True), [(1, " ", {"fg": "r"}), (2, "AB", {"fg": "r"})]),
    ("{s:39}AB", 1, {}, [(1, " "), (2, "AB")]),
    ("AB", 2, dict(indent0=True), [(2, "AB")]),
    ("A{BS}B", 1, {}, [(1, "B")]),
]
TABS = [
    ("A", 8, {}, [(8, "A")]),
    ("AB", 31, {}, [(31, "AB")]),
    ("{TO3}{TO1}A", 29, {}, [(32, "A")]),
    ("{TO1}{TO3}A", 1, {}, [(5, "A")]),
]
RIGHT = [
    (L30 + "{r}X", 1, {}, [(1, L30), (31, " ", {"fg": "r"}), (32, "X", {"fg": "r"})]),
    (L31 + "{r}X", 1, dict(overflow=True), [(1, L31), (32, "X")]),
    (L31 + "{s:39}", 1, {}, [(1, L31), (32, " ")]),
    (L31 + "{s:30}Z", 1, dict(overflow=True), [(1, L31), (32, "Z")]),
]
EXTENDED = [
    (L29 + "Á", 1, {}, [(1, L29), (30, "Á")]),
    (L30 + "ÁZ", 1, {}, [(1, L30), (31, "Á"), (32, "Z")]),
    (L31 + "Á", 1, dict(overflow=True), None),
    (L30 + "Á{BS}Z", 1, dict(overflow=True), [(1, L30), (31, "Z")]),
]
ATTRS = [
    ("{bg:r}AB", 1, {}, [(1, " ", {"bg": "r"}), (2, "AB", {"bg": "r"})]),
    ("{bg:rs}AB", 1, {}, [(1, " ", {"bg": "r", "al": "s"}), (2, "AB", {"bg": "r", "al": "s"})]),
    ("{FA}AB", 1, {}, [(1, " "), (2, "AB", {"fg": "k"})]),
    ("{bg:r}{bg:b}A", 1, {}, [(1, " ", {"bg": "r"}), (2, " ", {"bg": "b"}), (3, "A", {"bg": "b"})]),
]
FILL = [
    (ALT, 1, {}, alt_runs()),
    (ALT + "Z", 1, dict(overflow=True), alt_runs(last="Z")),
    ("{iu}ABCD{w}EFGH", 1, {},
     [(1, " ", {"it": True, "ul": True}), (2, "ABCD", {"it": True, "ul": True}),
      (6, " ", {"fg": "w", "it": False, "ul": False}), (7, "EFGH", {"fg": "w", "it": False, "ul": False})]),
]

POP_ROWS = [3, 5, 7, 9]
ROLL_ROWS = [12, 13, 14, 15]
EDGE_DUR = 8.0
EDGE_SHOW = 4.3         # the caption is complete this long after the start of the card (four full rows are 114 frames)
EDGE_CHECK = 5.4


def edge_expect(cases, rows):
    return {r: runs for r, (_t, _c, _k, runs) in zip(rows, cases)}


def edge_card(cases, style):
    """Return (card function, checks) for the four cases in the given style: pop, paint or roll."""
    rows = ROLL_ROWS if style == "roll" else POP_ROWS
    checks = [(EDGE_CHECK, edge_expect(cases, rows))]

    def fn(c, t0):
        if style == "pop":
            c.at(t0)
            c.put(c.EDM())
            c.popon(t0 + EDGE_SHOW, [R(r, t, col=col, **kw) for r, (t, col, kw, _x) in zip(rows, cases)])
        elif style == "paint":
            c.at(t0)
            c.put(c.EDM() + c.ENM() + c.RDC())
            for r, (t, col, kw, _x) in zip(rows, cases):
                c.put(c.row_tokens(R(r, t, col=col, **kw)))
        else:
            c.at(t0)
            c.put(c.EDM() + c.ENM() + c.RU(4))
            for (t, col, kw, _x) in cases:
                c.put(c.CR() + c.row_tokens(R(15, t, col=col, **kw)))
    return fn, checks


def edge_seg(id, title, cases, style, expect, purpose, refs, detail=None):
    sty = {"pop": "pop-on", "paint": "paint-on", "roll": "roll-up (RU4)"}[style]
    rows = ROLL_ROWS if style == "roll" else POP_ROWS
    fn, checks = edge_card(cases, style)
    seg(id, title, detail or f"{sty}; rows {', '.join(map(str, rows[:len(cases)]))}", expect.format(*rows), EDGE_DUR, refs,
        purpose, checks=checks)(fn)


LEFT_EXPECT = "r{0}: red space, then red AB | r{1}: a gap, then AB | r{2}: AB at columns 2-3 | r{3}: B alone in column 1"
LEFT_PURPOSE = ("The first cells of a row. A mid-row code and a transparent space each occupy column 1 like a character, so the "
                "text that follows starts in column 2 (a decoder that does not count them puts it in column 1 or lets the "
                "next character overwrite them). Indent 0 is a PAC of its own (0x50), here followed by a Tab Offset. A BS "
                "that leaves column 2 for column 1 erases the character there and the next character takes its place. "
                "The same four rows run in pop-on (E01), paint-on (E05) and roll-up (E09) style, because the cursor and the "
                "row allocation are handled by different code in each.")
LEFT_PURPOSE_SHORT = LEFT_PURPOSE.split(" The same four")[0]
LEFT_REFS = [E("C.7", 73, REG + "/" + PREF), E("B.12", 69, REC), E("F.1.1.3", 99, REG)]

TABS_EXPECT = "r{0}: A in column 8 | r{1}: AB in columns 31-32 | r{2}: A in column 32 | r{3}: A in column 5"
TABS_PURPOSE = ("PAC indents and Tab Offsets that end at or past column 32. Indent 4 + TO3 reaches column 8; indent 28 + TO3 "
                "reaches column 31, so two characters still fit; indent 28 + TO3 + TO1 asks for column 33, which the "
                "cursor never reaches, so the character goes in column 32. TO1 followed by TO3 (two different Tab Offsets "
                "in a row, not a repeated one) adds up to column 5. A decoder that wraps, drops the character or loses "
                "the second tab fails.")
TABS_REFS = [E("C.13", 75, REG + "/" + NORM), E("B.4", 62, REC), E("C.7", 73, REG + "/" + PREF)]

RIGHT_EXPECT = "r{0}: red space (31), red X (32) | r{1}: X in column 32 | r{2}: a gap in column 32 | r{3}: Z in column 32, no (R)"
RIGHT_PURPOSE = ("The last two cells of a row. A mid-row code in column 31 leaves one cell for the text. When the code lands in "
                 "column 32 the cursor cannot move on, so the next character overwrites it (the attributes of that cell are "
                 "not specified, only the character is checked). A transparent space in column 32 is a cell like any other. "
                 "A special character in column 32 is replaced by the next character, because the cursor stays in "
                 "column 32 (C.13). A decoder that counts column 33, wraps or loses the text before the margin fails.")
RIGHT_REFS = [E("C.13", 75, REG + "/" + NORM), E("C.7", 73, REG + "/" + PREF), E("F.1.1.3", 99, REG)]

EXT_EXPECT = "r{0}: Á in column 30 | r{1}: Á in 31, Z in 32 | r{2}: not checked (Á in column 31 or 32) | r{3}: Z in column 31"
EXT_PURPOSE = ("Extended characters, which a provider sends after a fallback character and which carry an automatic backspace "
               "(6.4.2), at the right margin. At column 30 or 31 the extended character replaces the fallback and the cursor "
               "ends one column further on, so a following character goes in column 31 or 32. A BS after an extended "
               "character in column 31 erases it. Row 3 puts the fallback in column 32, where the automatic backspace is "
               "ambiguous (the standard says a BS in column 32 moves to column 31, and reads either way for the pair), so "
               "that row is displayed but not checked.")
EXT_REFS = [E("6.4.2", 18, OPT), E("C.13", 75, REG + "/" + NORM), E("B.12", 69, REC)]

ATTR_EXPECT = "r{0}: red box from column 1 | r{1}: semi-transparent red | r{2}: black AB | r{3}: red, blue, then A on blue"
ATTR_PURPOSE = ("Background and foreground attribute codes at the start of a row. Each is preceded by a standard space, and "
                "the code backs up over it, so the code occupies column 1 (6.2). Two codes in a row occupy columns 1 and 2. "
                "A decoder that does not take the backspace puts the first character one column to the right.")
ATTR_REFS = [E("6.2", 16, OPT), E("C.7", 73, REG + "/" + PREF)]

FILL_EXPECT = "r{0}: 16 red/green mid-row spaces with a-p | r{1}: same, green Z in column 32 | r{2}: italic underlined ABCD, white EFGH"
FILL_PURPOSE = ("A row filled to column 32 with mid-row codes: sixteen codes and sixteen letters fill all 32 cells, each code "
                "being a cell. A 33rd character overwrites column 32 and keeps the attribute in force (green). Row 3 checks "
                "that a color mid-row code clears italics and underline that a previous code set (FCC 15.119(h)(1)).")
FILL_REFS = [E("F.1.1.3", 99, REG), E("C.13", 75, REG + "/" + NORM), ("47 CFR 15.119(h)(1) (2005)", REG)]


# the four-row cases run in each style; E-cards: 1-4 pop-on, 5-8 paint-on, 9-10 roll-up, 11-12 pop-on
edge_seg("E01", "Left edge: first cells of a row", LEFT, "pop", LEFT_EXPECT, LEFT_PURPOSE, LEFT_REFS)
edge_seg("E02", "Tabs and indents up to column 32", TABS, "pop", TABS_EXPECT, TABS_PURPOSE, TABS_REFS)
edge_seg("E03", "Right edge: codes in columns 31 and 32", RIGHT, "pop", RIGHT_EXPECT, RIGHT_PURPOSE, RIGHT_REFS)
edge_seg("E04", "Right edge: extended characters", EXTENDED, "pop", EXT_EXPECT, EXT_PURPOSE, EXT_REFS)
edge_seg("E05", "Left edge in paint-on", LEFT, "paint", LEFT_EXPECT, LEFT_PURPOSE_SHORT +
         " This is card E01 in paint-on style.", LEFT_REFS)
edge_seg("E06", "Tabs and indents in paint-on", TABS, "paint", TABS_EXPECT, TABS_PURPOSE + " This is card E02 in paint-on style.", TABS_REFS)
edge_seg("E07", "Right edge in paint-on", RIGHT, "paint", RIGHT_EXPECT, RIGHT_PURPOSE + " This is card E03 in paint-on style.", RIGHT_REFS)
edge_seg("E08", "Extended characters at the right edge in paint-on", EXTENDED, "paint", EXT_EXPECT,
         EXT_PURPOSE + " This is card E04 in paint-on style.", EXT_REFS)
edge_seg("E09", "Left edge in roll-up", LEFT, "roll", LEFT_EXPECT,
         LEFT_PURPOSE_SHORT + " This is card E01 in roll-up style.", LEFT_REFS)
edge_seg("E10", "Right edge in roll-up", RIGHT, "roll", RIGHT_EXPECT,
         RIGHT_PURPOSE + " This is card E03 in roll-up style.", RIGHT_REFS)
edge_seg("E11", "Background and foreground codes at column 1", ATTRS, "pop", ATTR_EXPECT, ATTR_PURPOSE, ATTR_REFS)
edge_seg("E12", "A row filled with mid-row codes", FILL, "pop", FILL_EXPECT, FILL_PURPOSE, FILL_REFS)


# ================================================================ TRANSITIONS
group("Detailed: commands in each caption style")

CELL = 4.6                # seconds for one transition (a setup, up to two commands, and the time to look at the result)
POP = {5: [(1, "POP-ON A")], 7: [(1, "POP-ON B")]}
ROLL = {14: [(1, "ROLL ONE")], 15: [(1, "ROLL TWO")]}
PAINT = {8: [(1, "PAINT A")], 9: [(1, "PAINT B")]}
NONE = {}


def setup_pop(c, s):
    c.at(s)
    c.put(c.EDM() + c.ENM())
    c.popon(s + 0.9, [R(5, "POP-ON A"), R(7, "POP-ON B")])


def setup_roll(c, s):
    c.at(s)
    c.put(c.EDM() + c.ENM() + c.RU(3) + c.CR() + c.pac(15) + c.tokens("ROLL ONE"))
    c.at(s + 0.7)
    c.put(c.CR() + c.pac(15) + c.tokens("ROLL TWO"))


def setup_paint(c, s):
    c.at(s)
    c.put(c.EDM() + c.ENM() + c.RDC() + c.pac(8) + c.tokens("PAINT A") + c.pac(9) + c.tokens("PAINT B"))


def setup_pend(c, s):
    setup_pop(c, s)
    c.at(s + 1.1)
    c.put(c.RCL() + c.pac(10) + c.tokens("NEXT"))


SETUP = {"pop": setup_pop, "roll": setup_roll, "paint": setup_paint, "pend": setup_pend}
SHOWN = {"pop": POP, "roll": ROLL, "paint": PAINT, "pend": POP}
STATE_NAME = {"pop": "a displayed pop-on caption", "roll": "a displayed roll-up (RU3)", "paint": "a displayed paint-on caption",
              "pend": "a displayed pop-on caption with another one loaded (not shown)"}

# Each transition: (name, state, [(seconds after the setup, tokens of the command(s))], [(seconds, expected rows)], what it tests)
CELLS = {
    "P1": ("RCL, load, EOC, EOC", "paint",
           [(1.5, lambda c: c.RCL() + rt(c, 11, "NEW")), (2.6, lambda c: c.EOC()), (3.4, lambda c: c.EOC())],
           [(1.3, PAINT), (2.4, PAINT), (3.2, {11: [(1, "NEW")]}), (4.2, PAINT)],
           "RCL leaves the painted caption; the load is hidden; the first EOC shows it and the second brings the painted text back"),
    "P2": ("RU2", "paint",
           [(1.5, lambda c: c.RU(2) + rt(c, 15, "NEW"))],
           [(1.3, PAINT), (2.4, {15: [(1, "NEW")]})],
           "RU2 erases the painted rows at once"),
    "P3": ("ENM, EOC", "paint",
           [(1.5, lambda c: c.ENM()), (2.6, lambda c: c.EOC())],
           [(1.3, PAINT), (2.4, PAINT), (3.6, NONE)],
           "ENM does not touch the displayed memory; the EOC after it shows the erased one"),
    "P4": ("PAC, DER at column 1", "paint",
           [(1.5, lambda c: c.pac(8) + c.DER())],
           [(1.3, PAINT), (2.4, {9: [(1, "PAINT B")]})],
           "in paint-on, DER edits the displayed row"),
    "P5": ("PAC, TO3, BS", "paint",
           [(1.5, lambda c: c.pac(9, 4) + c.tab(3) + c.BS())],
           [(1.3, PAINT), (2.4, {8: [(1, "PAINT A")], 9: [(1, "PAINT ")]})],
           "in paint-on, BS erases the displayed character"),
    "P6": ("CR, then text", "paint",
           [(1.5, lambda c: c.CR()), (2.4, lambda c: c.tokens("X"))],
           [(1.3, PAINT), (2.1, PAINT), (3.2, {8: [(1, "PAINT A")], 9: [(1, "PAINT BX")]})],
           "a CR does nothing in paint-on: the next character follows the text"),
    "P7": ("PAC, transparent space on an empty row", "paint",
           [(1.5, lambda c: c.pac(11) + c.tokens("{s:39}"))],
           [(1.3, PAINT), (2.4, {8: [(1, "PAINT A")], 9: [(1, "PAINT B")], 11: [(1, " ")]})],
           "a gap painted on an empty row changes nothing else"),
    "R1": ("RDC, gap on an empty row, RU3, CR, text", "roll",
           [(1.5, lambda c: c.RDC() + c.pac(11) + c.tokens("{s:39}")), (2.6, lambda c: c.RU(3)),
            (3.0, lambda c: c.CR() + rt(c, 15, "THREE"))],
           [(1.3, ROLL), (2.3, {11: None, 14: ROLL[14], 15: ROLL[15]}), (2.9, {11: None, 14: ROLL[14], 15: ROLL[15]}),
            (3.9, {11: None, 13: [(1, "ROLL ONE")], 14: [(1, "ROLL TWO")], 15: [(1, "THREE")]})],
           ("a transparent space on an empty paint-on row carries no text, so the RU after it keeps the displayed roll-up (the "
            "standard does not say whether a gap without text is a paint-on caption; this card reads it as not, UNSPECIFIED)")),
    "R2": ("RCL, load, ENM, EOC", "roll",
           [(1.5, lambda c: c.RCL() + rt(c, 10, "NEXT")), (2.2, lambda c: c.ENM()), (3.0, lambda c: c.EOC())],
           [(1.3, ROLL), (2.1, ROLL), (2.9, ROLL), (3.8, NONE)],
           "the roll-up stays while a caption is loaded and erased; the EOC then shows the (erased) loading memory"),
    "R3": ("BS", "roll",
           [(1.5, lambda c: c.BS())],
           [(1.3, ROLL), (2.4, {14: [(1, "ROLL ONE")], 15: [(1, "ROLL TW")]})],
           "in roll-up, BS erases the last character of the base row"),
    "R4": ("PAC (same base row), DER, text", "roll",
           [(1.5, lambda c: c.pac(15, 4) + c.DER()), (2.6, lambda c: c.tokens("X"))],
           [(1.3, ROLL), (2.4, {14: [(1, "ROLL ONE")], 15: [(1, "ROLL")]}), (3.4, {14: [(1, "ROLL ONE")], 15: [(1, "ROLLX")]})],
           "a PAC for the same base row only moves the cursor; DER deletes from it and the next character follows"),
    "N1": ("PAC, DER on the loaded row, EOC", "pend",
           [(1.5, lambda c: c.pac(10) + c.DER()), (2.6, lambda c: c.EOC())],
           [(1.3, POP), (2.4, POP), (3.5, NONE)],
           "DER edits the loading memory, not the display; the EOC shows the erased row"),
    "N2": ("BS in the loaded row, EOC", "pend",
           [(1.5, lambda c: c.BS()), (2.6, lambda c: c.EOC())],
           [(2.4, POP), (3.5, {10: [(1, "NEX")]})],
           "BS edits the loading memory, not the display"),
    "N3": ("EDM, EOC", "pend",
           [(1.5, lambda c: c.EDM()), (2.6, lambda c: c.EOC())],
           [(2.4, NONE), (3.5, {10: [(1, "NEXT")]})],
           "EDM erases the display only: the loaded caption survives and shows at the EOC"),
    "N4": ("RDC, text, EOC", "pend",
           [(1.5, lambda c: c.RDC() + rt(c, 11, "NEW")), (2.6, lambda c: c.EOC())],
           [(2.4, {5: POP[5], 7: POP[7], 11: [(1, "NEW")]}), (3.5, {10: [(1, "NEXT")]})],
           "paint-on writes to the displayed memory, so the EOC takes the painted text away and shows the loaded caption"),
    "N5": ("RU2, RCL, EOC", "pend",
           [(1.5, lambda c: c.RU(2)), (2.6, lambda c: c.RCL() + c.EOC())],
           [(2.4, NONE), (3.5, NONE)],
           "RU2 erases both memories: the loaded caption never shows"),
    "N6": ("EOC, EOC", "pend",
           [(1.5, lambda c: c.EOC()), (2.7, lambda c: c.EOC())],
           [(2.4, {10: [(1, "NEXT")]}), (3.6, POP)],
           "EOC swaps and erases nothing: the second one brings the first caption back"),
    "N7": ("CR, text, EOC", "pend",
           [(1.5, lambda c: c.CR() + c.tokens("X")), (2.6, lambda c: c.EOC())],
           [(2.4, POP), (3.5, {10: [(1, "NEXTX")]})],
           "a CR does nothing while a pop-on caption is loaded: the next character follows the text"),
}
BRIEF = {
    "P1": "RCL load hidden, EOC shows NEW, EOC restores paint", "P2": "RU2 erases the paint, NEW on row 15",
    "P3": "ENM keeps the display, EOC blanks it", "P4": "DER row 8, row 9 stays", "P5": "BS: row 9 reads 'PAINT '",
    "P6": "CR ignored: PAINT BX", "P7": "gap on row 11, rest unchanged",
    "R1": "gap on row 11, RU3 keeps the roll-up (THREE joins)", "R2": "load, ENM, EOC: roll-up stays, then blank",
    "R3": "BS: ROLL TW", "R4": "DER from col 5: ROLL, then ROLLX",
    "N1": "DER on the loaded row, EOC blanks", "N2": "BS on the loaded row, EOC shows NEX", "N3": "EDM blanks, EOC shows NEXT",
    "N4": "RDC adds NEW, EOC shows NEXT only", "N5": "RU2 blanks, RCL+EOC blank", "N6": "EOC shows NEXT, EOC restores POP-ON",
    "N7": "CR ignored: NEXTX at the EOC",
}
CARDS_T = [
    ("T01", ["P1", "P2", "P3"]), ("T02", ["P4", "P5", "P6"]), ("T03", ["P7", "R1", "R2"]),
    ("T04", ["R3", "R4", "N1"]), ("T05", ["N2", "N3", "N4"]), ("T06", ["N5", "N6", "N7"]),
]
T_REFS = [E("C.10", 74, REG), E("C.5", 72, REG), E("B.8.3", 65, REC), (FCC, REG)]


def transition_card(card, ids):
    checks, parts = [], []
    for k, cid in enumerate(ids):
        label = f"{card}.{k + 1}"
        name, state, steps, chk, what = CELLS[cid]
        s = 0.3 + k * CELL
        checks += [(s + dt, rows) for dt, rows in chk]
        parts.append((f"{label} (+{s:.1f} s) {BRIEF[cid]}", f"{label} (+{s:.1f} s, {name}): {what}"))

    def fn(c, t0):
        for k, cid in enumerate(ids):
            _n, state, steps, _chk, _w = CELLS[cid]
            s = t0 + 0.3 + k * CELL
            SETUP[state](c, s)
            for dt, build in steps:
                c.at(s + dt)
                c.put(build(c))
    return fn, checks, parts


for _id, _ids in CARDS_T:
    _fn, _checks, _parts = transition_card(_id, _ids)
    _states = sorted({CELLS[i][1] for i in _ids})
    _title = {"paint": "paint-on", "roll": "roll-up", "pend": "pop-on with a loaded caption", "pop": "pop-on"}
    seg(_id, "Commands while captions are shown: " + ", ".join(_title[x] for x in _states),
        f"three transitions of {CELL} s each",
        " | ".join(b for b, _l in _parts), 0.3 + CELL * len(_ids) + 0.2, T_REFS,
        "Each transition sets up one caption style with known text, sends the commands named, and looks at the screen "
        "before and after. What a command does depends on the style that is displayed and on what is loaded (pop-on loads "
        "into a memory that is not displayed; paint-on and roll-up write to the displayed one; an EOC swaps the two; RU "
        "erases both). A decoder that applies a command to the wrong memory, or by the style that was selected last "
        "instead of by what is displayed, shows the wrong rows. The three transitions are independent: each starts with "
        "EDM, ENM and the style's own command. " + " ".join(l + "." for _b, l in _parts),
        checks=_checks)(_fn)


# ================================================================ LOSS OF DATA
group("Detailed: loss of data and what is loaded")
LOSS_REFS = [E("C.21", "76-77", REG), A("25.2.1", "39-40"), A("20.2.4", 35)]


@seg("L01", "Loss of data erases a caption that is loaded but not shown",
     "pop-on shown, second one loaded; 50 frames of cc_valid=0; EOC; new caption",
     "DISPLAYED to +3.5 s, then blank; the EOC at +5 s shows nothing (PENDING was erased too); AFTER at +7 s alone",
     9.5, LOSS_REFS,
     "C.21 erases the memory when the display is disabled, and both memories are meant: a caption that was loaded before the "
     "loss and flipped in after the recovery would show text that belongs to a time the decoder no longer has. The EOC "
     "at +5 s must show a blank screen. The caption after it must show alone.",
     checks=[(1.3, {5: [(1, "DISPLAYED")]}), (2.9, {5: [(1, "DISPLAYED")]}), (4.5, NONE), (6.0, NONE),
             (8.3, {11: [(1, "AFTER")]})])
def l01(c, t0):
    c.at(t0)
    c.put(c.EDM() + c.ENM())
    c.popon(t0 + 1.0, [R(5, "DISPLAYED")])
    c.at(t0 + 1.5)
    c.put(c.RCL() + rt(c, 8, "PENDING"))
    c.at(t0 + 2.0)
    c.field.gap(50)
    c.at(t0 + 5.0)
    c.put(c.EOC())
    c.popon(t0 + 7.0, [R(11, "AFTER")])


@seg("L02", "Loss of data while a roll-up is displayed",
     "RU3 with two rows; 50 frames of cc_valid=0; RU3, CR and text; a second CR and text",
     "ROLL ONE/TWO to +3.5 s, then blank; then NEW alone on row 15, then NEW and NEWER (ROLL TWO never returns)",
     9.5, LOSS_REFS,
     "After the loss the roll-up memory is erased. When the roll-up resumes and scrolls, the rows that scroll up are the "
     "new ones: a decoder that kept the old rows (it erased only the picture, or only the displayed copy) shows ROLL TWO on "
     "row 14 under the new text.",
     checks=[(1.7, ROLL), (4.5, NONE), (5.9, {15: [(1, "NEW")]}), (8.4, {14: [(1, "NEW")], 15: [(1, "NEWER")]})])
def l02(c, t0):
    c.at(t0)
    c.put(c.EDM() + c.ENM() + c.RU(3) + c.CR() + c.pac(15) + c.tokens("ROLL ONE"))
    c.at(t0 + 0.9)
    c.put(c.CR() + c.pac(15) + c.tokens("ROLL TWO"))
    c.at(t0 + 2.0)
    c.field.gap(50)
    c.at(t0 + 5.0)
    c.put(c.RU(3) + c.CR() + rt(c, 15, "NEW"))
    c.at(t0 + 6.8)
    c.put(c.CR() + rt(c, 15, "NEWER"))


@seg("L03", "Loss of data while text is painted on",
     "paint-on row; 50 frames of cc_valid=0; RDC and a new row",
     "PAINT ONE to +3.5 s, then blank; after the recovery AFTER alone on row 10",
     9.0, LOSS_REFS,
     "The displayed memory is erased after the loss whatever style wrote it. The painted row must not come back when "
     "paint-on resumes on another row.",
     checks=[(1.7, {8: [(1, "PAINT ONE")]}), (4.5, NONE), (6.3, {10: [(1, "AFTER")]})])
def l03(c, t0):
    c.at(t0)
    c.put(c.EDM() + c.ENM() + c.RDC() + rt(c, 8, "PAINT ONE"))
    c.at(t0 + 2.0)
    c.field.gap(50)
    c.at(t0 + 5.0)
    c.put(c.RDC() + rt(c, 10, "AFTER"))


@seg("L04", "Loss of data while a caption flashes",
     "flashing pop-on caption; 50 frames of cc_valid=0; a flashing caption again",
     "FLASHING flashes from +1 s; blank from +4.5 s; FLASH AGAIN flashes from +7 s like the first (rate unspecified)",
     11.0, [E("C.19", 76, OPT), E("F.1.1.4 Table 52", 99, REG)] + LOSS_REFS[:1],
     "A flashing caption that is shown after a recovery has to flash like one that was never interrupted: from the moment "
     "it is displayed, at the same rate, for as long as it stays. The model checks only the attribute; the flash itself is "
     "to be looked at.",
     checks=[(1.7, {6: [(1, " ", {"fl": True}), (2, "FLASHING", {"fl": True})]}), (4.8, NONE),
             (8.5, {8: [(1, " ", {"fl": True}), (2, "FLASH AGAIN", {"fl": True})]})])
def l04(c, t0):
    c.at(t0)
    c.put(c.EDM() + c.ENM())
    c.popon(t0 + 1.0, [R(6, "{FON}FLASHING")])
    c.at(t0 + 3.0)
    c.field.gap(50)
    c.at(t0 + 5.5)
    c.popon(t0 + 7.0, [R(8, "{FON}FLASH AGAIN")])


@seg("L05", "A second loss before the display is enabled again",
     "loss; 11 valid frames with a caption; 10 frames lost; valid again",
     "BEFORE erased at +3.5 s; blank until 12-18 frames after the second loss (about +4.7 s); AB shows by +5.4 s",
     8.0, LOSS_REFS,
     "C.21 enables the display again after 12 to 18 consecutive valid frames. Eleven valid frames, ten without data and "
     "then valid data again make eleven plus the new ones in total, but only the new ones are consecutive: the screen has "
     "to stay blank for 12 frames after the second loss. A decoder that counts all valid frames, or does not restart the "
     "count when data stops, shows AB too early. The caption is sent in the first eleven frames and is kept, as C.21 says "
     "of the data received while counting.",
     checks=[(1.7, {5: [(1, "BEFORE")]}), (4.6, NONE), (5.5, {8: [(1, "AB")]})])
def l05(c, t0):
    c.at(t0)
    c.put(c.EDM() + c.ENM())
    c.popon(t0 + 1.0, [R(5, "BEFORE")])
    c.at(t0 + 2.0)
    c.field.gap(50)
    first = c.field.cursor
    c.put(c.RCL() + rt(c, 8, "AB") + c.EOC())
    c.field.pad_to(first + 11, c.name)
    c.field.gap(10)
    c.at(t0 + 7.0)


@seg("L06", "A loss of 44 frames keeps what is loaded",
     "pop-on shown, second caption loaded; 44 frames of cc_valid=0, one valid frame, 44 more, one valid frame; EOC",
     "DISPLAYED stays through the two runs; the EOC at +5.2 s shows PENDING (nothing was erased)",
     8.0, LOSS_REFS,
     "Card S08 shows that the displayed caption survives two runs of 44 frames. The loaded caption must survive them "
     "too: neither run reaches 45, so no memory is erased and the EOC shows the loaded caption. A decoder that clears the "
     "loading memory on any gap in the data fails here and not in S08.",
     checks=[(1.7, {5: [(1, "DISPLAYED")]}), (4.9, {5: [(1, "DISPLAYED")]}), (6.2, {8: [(1, "PENDING")]})])
def l06(c, t0):
    c.at(t0)
    c.put(c.EDM() + c.ENM())
    c.popon(t0 + 1.0, [R(5, "DISPLAYED")])
    c.at(t0 + 1.5)
    c.put(c.RCL() + rt(c, 8, "PENDING"))
    c.at(t0 + 2.0)
    c.field.gap(44)
    c.field.pad_to(c.field.cursor + 1, c.name)
    c.field.gap(44)
    c.field.pad_to(c.field.cursor + 1, c.name)
    c.at(t0 + 5.2)
    c.put(c.EOC())


_DETAILED[0] = False
