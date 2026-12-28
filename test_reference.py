#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Devin Heitmueller <devin.heitmueller@gmail.com>
"""Self-check of the reference decoder model (reference.py).

For the static pop-on cards the generator's own row objects say what must be on screen (row, column, text,
color, underline, italics).  This replays the stream's caption pairs through the reference model and compares.
Roll-up, paint-on, erase and signal-loss cards are not covered here; their expectations are in TESTS.md and
are checked by reading the slides.   python test_reference.py
"""
import re
import sys

import build
import cea608
import reference
import testplan
from cea608 import Chan, Field, sec2f

STATIC = {"G01", "G02", "G03", "C01a", "C01b", "C01c", "C02", "C03a", "C03b", "C03c", "C03d", "C03e", "C03f", "C04",
          "A01a", "A01b", "A01c", "A01d", "A02a", "A02b", "A02c", "A02d", "A03a", "A03b", "A03c", "A03d",
          "A04", "A05a", "A05b", "A05c", "A05d", "A06", "A09a", "A09b", "A09c", "A10", "A12"}
# P05 (five rows) is left out: 608-E leaves the result implementation-defined; the model keeps the newest four.
MIDROW = {b: (b[0], b.endswith("u")) for b in "w wu g gu b bu c cu r ru y yu m mu".split()}


def intended():
    """{card_id: {channel: rows of its pop-on}} recorded while the plan is scheduled."""
    rec, cur = {}, [None]
    orig = Chan.popon

    def popon(self, show_at, rows, enm=True):
        rec.setdefault(cur[0], {})[self.name] = rows
        return orig(self, show_at, rows, enm)
    Chan.popon = popon
    f1, f2 = Field(0), Field(1)
    chans = {"CC1": Chan("CC1", f1, 1, True), "CC2": Chan("CC2", f1, 2, True),
             "CC3": Chan("CC3", f2, 1, False), "CC4": Chan("CC4", f2, 2, False)}
    t = 0.0
    for s in testplan.SEGMENTS:
        cur[0] = s.id
        for n in s.chans:
            s.fn(chans[f"CC{n}"], t)
        t += s.dur
    Chan.popon = orig
    return rec


def cells(rows, name):
    """{(row, col): (char, fg, ul, italic)} from generator rows; None if cursor-movement markup is used."""
    out = {}
    for r in rows:
        if re.search(r"\{(BS|TO\d)\}", r.text):
            return None
        col, fg, ul, it = r.col, (r.color or "w"), bool(r.ul), bool(r.italic)
        prev = out.get((r.row, col - 1))
        if prev and col > 1:                                   # C.7: a PAC next to a character inherits
            fg, ul, it = prev[1:]
        for part in re.split(r"(\{[^{}]+\})", r.text.replace("{c}", "{c}")):
            if not part:
                continue
            if part[0] == "{" and len(part) > 1:
                b = part[1:-1]
                m = re.match(r"[xX]([0-9A-F]{2}):([0-9A-F]{2})", b)
                if m:
                    t = cea608.EXT12 if int(m.group(1), 16) == 0x12 else cea608.EXT13
                    out[(r.row, col)] = (t[int(m.group(2), 16) - 0x20], fg, ul, it)
                elif b in MIDROW:
                    fg, ul = MIDROW[b]
                    it = False
                elif b in ("i", "iu"):
                    fg, ul, it = "w", b.endswith("u"), True
                elif b in ("FA", "FAU"):
                    fg, ul = "k", b == "FAU"
                elif b.startswith("s:"):                     # raw special character
                    ch = cea608.SPECIAL[int(b[2:], 16) - 0x30]
                    if ch != "\xa0":                              # 0x39, the transparent space, draws nothing
                        out[(r.row, col)] = (ch, fg, ul, it)
                elif b.startswith(("bg:", "BT", "FON")):
                    pass
                else:
                    raise SystemExit(f"{name}: unmodelled markup {{{b}}}")
                col += 1
            else:
                for ch in part:
                    if ch != " ":
                        out[(r.row, col)] = (ch, fg, ul, it)
                    col += 1
    return out


def midrow_after_pac():
    """A mid-row code sets explicit attributes: with a PAC and a Tab Offset before it and a character to its left
    (how an SCC writer re-addresses a row) the run it starts must keep its colour (608-E C.7 and Table 51).
    Returns the number of differences."""
    f = Field(0)
    c = Chan("CC1", f, 1, True)
    c.popon(1.5, [testplan.R(5, "The"), testplan.R(5, "{b}Blue", col=4), testplan.R(7, "ab"), testplan.R(7, "{wu}under", col=3)])
    fd = reference.FieldDecoder(f.pairs)
    fd.run()
    snap = fd.states[1][-1][1]
    bad = 0
    for row, col, ch, fg, ul in [(5, 5, "B", "b", False), (5, 8, "e", "b", False), (7, 4, "u", "w", True), (7, 8, "r", "w", True)]:
        x = snap[row - 1][col - 1]
        if not x or (x[0], x[1], x[2]) != (ch, fg, ul):
            bad += 1
            print(f"mid-row after PAC: row {row} col {col}: model {x[:3] if x else None}, intended {(ch, fg, ul)}")
    print(f"mid-row code after a PAC: {bad} differ")
    return bad


# Dynamic cards (roll-up, paint-on, editing, signal): the text on screen, written from the specification text and not from
# the model, at an offset in seconds from the start of the card: (card, offset, {row: text}).  Both CC1 and CC3 are checked.
# A row is the text of its used cells with the blank cells between as spaces.
DYNAMIC = [
    # H02: EOC, EDM of the other channel, EOC: two commands, two flips (D.2: copies are in successive frames)
    ("H02", 4.5, {8: "Caption ONE: two flips"}),
    # R12a: nothing is displayed any more after the BS: the default base row 15 (C.15)
    ("R12a", 2.5, {15: "Text on row 15"}),
    # R12b: the roll-up resumes on its base row (not specified): the old row moves up with the CR
    ("R12b", 2.8, {8: "Before text mode"}),
    ("R12b", 5.0, {7: "Before text mode", 8: "Resumed"}),
    # R10b: RU3 over a displayed RU2 on base row 2 moves the rows down with the base row (C.4, preferred)
    ("R10b", 1.8, {1: "Row X", 2: "Row Y"}),
    ("R10b", 3.8, {2: "Row X", 3: "Row Y"}),
    ("R10b", 6.5, {1: "Row X", 2: "Row Y", 3: "Row Z"}),
    # R07b: the block moves up by one row and back (C.7), old and new rows overlap
    ("R07b", 3.2, {8: "Row one", 9: "Row two", 10: "Row three"}),
    ("R07b", 4.5, {7: "Row one", 8: "Row two", 9: "Row three"}),
    ("R07b", 6.5, {8: "Row one", 9: "Row two", 10: "Row three"}),
    # D10: Text Mode data and its DER belong to the text memory (7.4): the caption is unchanged
    ("D10", 2.6, {8: "Caption stays on screen"}),
    ("D10", 3.5, {8: "Caption stays on screen"}),
    # A10b: FON takes one cell over the C, Z takes the cell of the D (F.1.1.4 Table 52: a spacing attribute)
    ("A10b", 2.5, {6: "AB ZEF"}),
    # S08: two runs of 44 frames without data, each ended by a valid pair, never reach 45 (C.21); the third run of 45 does
    ("S08", 4.9, {13: "A: 44 + 44 frames, still here"}),
    ("S08", 7.5, {}),
    # S07: B is complete 9 frames after the data returns (+6.3 s) and shows once the display is enabled again, 12-18
    # frames after it (C.21); the model enables after 15 frames (+6.5 s)
    ("S07", 6.4, {}),
    ("S07", 6.8, {13: "B ok"}),
    # S06: one even-parity pair is not data, the text around it is kept (C.21)
    ("S06", 3.0, {8: "BeforeAfter"}),
]


# Cells of dynamic cards: (card, offset, row, column, (character, colour)).
CELLS = [
    # A11: X next to an erased cell is white (the PAC's), X next to a written green space is green (C.7)
    ("A11", 2.5, 6, 3, ("X", "w")),
    ("A11", 2.5, 8, 3, ("X", "g")),
]


def background_across_midrow():
    """6.2: a Background Attribute code lasts until the end of the row, so mid-row codes (spacing attributes) change the
    color of the text and the cells they occupy but not the background (card A12); the next row starts with the default
    background.  Returns the number of differences."""
    f = Field(0)
    c = Chan("CC1", f, 1, True)
    c.popon(1.5, [testplan.R(5, "{bg:b}X{y}Y{w}Z"), testplan.R(7, "{y}Q")])
    fd = reference.FieldDecoder(f.pairs)
    fd.run()
    snap = fd.states[1][-1][1]
    bad = 0
    # row 5: [bg cell] X [y cell] Y [w cell] Z, all on blue; row 7: [y cell] Q on the default (black) background
    for row, col, ch, fg, bg in [(5, 1, " ", "w", "b"), (5, 2, "X", "w", "b"), (5, 3, " ", "y", "b"), (5, 4, "Y", "y", "b"),
                                 (5, 5, " ", "w", "b"), (5, 6, "Z", "w", "b"), (7, 1, " ", "y", "k"), (7, 2, "Q", "y", "k")]:
        x = snap[row - 1][col - 1]
        if not x or (x[0], x[1], x[4]) != (ch, fg, bg):
            bad += 1
            print(f"background across mid-row codes: row {row} col {col}: model {(x[0], x[1], x[4]) if x else None}, "
                  f"intended {(ch, fg, bg)}")
    print(f"background across mid-row codes: {bad} differ")
    return bad


def attribute_cell():
    """6.2: the cell of a Foreground Black Underline code keeps the underline of the text before it and the underline of the
    code starts with the next character (card A09c).  Returns the number of differences."""
    f = Field(0)
    c = Chan("CC1", f, 1, True)
    c.popon(1.5, [testplan.R(5, "ab{bg:r}{FAU}cd")])
    fd = reference.FieldDecoder(f.pairs)
    fd.run()
    snap = fd.states[1][-1][1]
    bad = 0
    # row 5: a b [bg cell] [FAU cell] c d
    for col, ch, fg, ul, bg in [(3, " ", "w", False, "r"), (4, " ", "k", False, "r"), (5, "c", "k", True, "r"),
                                (6, "d", "k", True, "r")]:
        x = snap[4][col - 1]
        if not x or (x[0], x[1], x[2], x[4]) != (ch, fg, ul, bg):
            bad += 1
            print(f"attribute cell: col {col}: model {(x[0], x[1], x[2], x[4]) if x else None}, intended {(ch, fg, ul, bg)}")
    print(f"foreground attribute code cell: {bad} differ")
    return bad


def backspace_column_1():
    """CTA-608-E C.13 and B.12: a Backspace received with the cursor in column 1 is ignored, so it does not erase the
    character in column 1 (found by a random-stream comparison of a decoder against this model).  Returns the number of
    differences."""
    f = Field(0)
    c = Chan("CC1", f, 1, True)
    c.popon(1.5, [testplan.R(5, "cfW"), testplan.R(5, "{BS}"), testplan.R(7, "{BS}ab")])
    fd = reference.FieldDecoder(f.pairs)
    fd.run()
    snap = fd.states[1][-1][1]
    bad = 0
    # row 5: the PAC goes back to column 1 and the BS does nothing; row 7: the BS comes before any character
    for row, want in [(5, "cfW"), (7, "ab")]:
        got = "".join(x[0] if x else " " for x in snap[row - 1]).rstrip()
        if got != want:
            bad += 1
            print(f"BS in column 1: row {row}: model {got!r}, intended {want!r}")
    print(f"BS in column 1: {bad} differ")
    return bad


def attribute_runs():
    """CTA-608-E C.7 (printed p.73): when a character overwrites a PAC or a mid-row code and characters already sit to its
    right, they take its attributes, up to the next mid-row code (found by a random-stream comparison of a decoder with this
    model).  A character that overwrites a cell inside a run changes only that cell.  Returns the number of differences."""
    f = Field(0)
    c = Chan("CC1", f, 1, True)
    c.popon(1.5, [testplan.R(3, "Rf", col=9), testplan.R(3, "eqhel8kDe", color="g"),     # a PAC overwritten
                  testplan.R(5, "a{y}bc"), testplan.R(5, "{TO1}X"),                                   # a mid-row code overwritten
                  testplan.R(7, "ab{y}cd"), testplan.R(7, "Z", color="g"),                            # the run ends at the next code
                  testplan.R(9, "abcd"), testplan.R(9, "{TO1}{TO1}Y", color="g")])                    # inside a run: one cell
    fd = reference.FieldDecoder(f.pairs)
    fd.run()
    snap = fd.states[1][-1][1]
    bad = 0
    want = {3: [(c_, "g") for c_ in "eqhel8kDef"],
            5: [("a", "w"), ("X", "w"), ("b", "w"), ("c", "w")],
            7: [("Z", "g"), ("b", "g"), (" ", "y"), ("c", "y"), ("d", "y")],
            9: [("a", "w"), ("b", "w"), ("Y", "w"), ("d", "w")]}
    for row, cells_ in want.items():
        got = [(x[0], x[1]) if x else None for x in snap[row - 1][:len(cells_)]]
        if got != cells_:
            bad += 1
            print(f"attribute runs: row {row}: model {got}, intended {cells_}")
    print(f"attribute runs: {bad} differ")
    return bad


def attribute_turns_off():
    """6.2: the Foreground Attribute codes (FA, FAU) turn italics and flash off, as the standard mid-row codes do, and set
    underline from their low bit.  As for the underline, the cell of the code keeps the attributes of the text before it
    and the change starts with the next character (card A09c).  Returns the number of differences."""
    bad = 0
    # row 5: [first cell] a b [bg cell] [FA/FAU cell] c d; each case is (text, (italic, flash) of the code's cell, same of 'c')
    for text, cell, after in [("{i}ab{bg:r}{FAU}cd", (True, False), (False, False)),
                              ("{FON}ab{bg:r}{FA}cd", (False, True), (False, False))]:
        f = Field(0)
        c = Chan("CC1", f, 1, True)
        c.popon(1.5, [testplan.R(5, text)])
        fd = reference.FieldDecoder(f.pairs)
        fd.run()
        row = fd.states[1][-1][1][4]
        got = [(row[4][3], row[4][6]), (row[5][3], row[5][6])]       # italic and flash of the code's cell, then of 'c'
        if got != [cell, after] or row[5][0] != "c":
            bad += 1
            print(f"FA/FAU: {text!r}: model (italic, flash) {got}, intended {[cell, after]}")
    print(f"FA/FAU turn italics and flash off: {bad} differ")
    return bad


def italics_keeps_color():
    """FCC 47 CFR 15.119(h)(1): the italics mid-row code must follow the color assignment, so it keeps the color; a color
    code turns italics off.  Returns the number of differences."""
    bad = 0
    # row 5: [yellow cell] [italics cell] a [green cell] b: (color, italic) of a and of b
    f = Field(0)
    c = Chan("CC1", f, 1, True)
    c.popon(1.5, [testplan.R(5, "{y}{i}a{g}b")])
    fd = reference.FieldDecoder(f.pairs)
    fd.run()
    row = fd.states[1][-1][1][4]
    got = [(row[2][1], row[2][3]), (row[4][1], row[4][3])]
    want = [("y", True), ("g", False)]
    if got != want or row[2][0] != "a" or row[4][0] != "b":
        bad += 1
        print(f"italics: model (color, italic) {got}, intended {want}")
    print(f"italics mid-row code keeps the color: {bad} differ")
    return bad


def rollup_survives_rcl():
    """FCC 47 CFR 15.119(f)(1)(x): RCL does not affect a displayed roll-up, so RU after RCL keeps the roll-up rows and
    erases only the non-displayed memory (card D11).  Returns the number of differences."""
    bad = 0
    f = Field(0)
    c = Chan("CC1", f, 1, True)
    seg = next(x for x in testplan.SEGMENTS if x.id == "D11")
    seg.fn(c, 1.0)
    fd = reference.FieldDecoder(f.pairs)
    fd.run()
    texts = [row_texts(snap) for _, snap in fd.states[1]]
    want = {14: "Roll-up row 2", 15: "Row 3 after RU2"}      # just before the EOC; old row 1 has rolled off
    shown = [t for t in texts if t][-1]
    if shown != want or texts[-1] != {}:
        bad += 1
        print(f"D11: model shows {shown} before the EOC and {texts[-1]} after; intended {want} and blank")
    print(f"RU after RCL keeps the roll-up: {bad} differ")
    return bad


def rollup_survives_gap():
    """A transparent space written on an empty cell paints no text, so the RU after RDC and such a gap keeps the displayed
    roll-up (card T03.2); the same gap written over a character erases it and is painted text.  Returns the number of
    differences."""
    bad = 0
    for over, want in ((False, "ROLL"), (True, None)):
        f = Field(0)
        c = Chan("CC1", f, 1, True)
        c.at(0.5)
        c.put(c.EDM() + c.RU(2) + c.CR() + c.pac(15) + c.tokens("ROLL"))
        c.at(1.5)
        # the gap goes on row 15 itself when it must overwrite a character (RDC does not move the displayed rows)
        c.put(c.RDC() + (c.pac(15) + c.tokens("{s:39}") if over else c.pac(11) + c.tokens("{s:39}")))
        c.at(2.5)
        c.put(c.RU(2))
        fd = reference.FieldDecoder(f.pairs)
        fd.run()
        got = row_texts(fd.states[1][-1][1]).get(15)
        if over:
            got = None if got == "ROLL" else got                # painted text: the RU erases the whole displayed memory
            if row_texts(fd.states[1][-1][1]).get(15) == "ROLL":
                bad += 1
                print("gap over a character: model kept the roll-up, intended the RU to erase it")
        elif got != want:
            bad += 1
            print(f"gap on an empty row: model shows {got!r} on row 15 after the RU, intended {want!r}")
    print(f"A gap on an empty cell is not paint-on text: {bad} differ")
    return bad


def row_texts(snap):
    out = {}
    for r, row in enumerate(snap):
        cells = [c for c in row if c]
        if cells:
            first = next(i for i, c in enumerate(row) if c)
            last = max(i for i, c in enumerate(row) if c)
            out[r + 1] = "".join(c[0] if c else " " for c in row[first:last + 1])
    return out


def dynamic_checks(fields, starts):
    ids = [s.id for s in testplan.SEGMENTS]
    bad = checked = 0
    for cid, offset, want in DYNAMIC:
        i = ids.index(cid)
        frame = sec2f(starts[i] + offset)
        for name, (fi, ch) in {"CC1": (0, 1), "CC3": (1, 1)}.items():
            snap = [s for f, s in fields[fi].states[ch] if f <= frame][-1]
            got = row_texts(snap)
            checked += 1
            if got != want:
                bad += 1
                print(f"{cid} {name} at +{offset} s: model {got} expected {want}")
    for cid, offset, row, col, want in CELLS:
        i = ids.index(cid)
        frame = sec2f(starts[i] + offset)
        for name, (fi, ch) in {"CC1": (0, 1), "CC3": (1, 1)}.items():
            snap = [s for f, s in fields[fi].states[ch] if f <= frame][-1]
            cell = snap[row - 1][col - 1]
            got = (cell[0], cell[1]) if cell else None
            checked += 1
            if got != want:
                bad += 1
                print(f"{cid} {name} at +{offset} s row {row} col {col}: model {got} expected {want}")
    print(f"{checked} dynamic card/channel states checked, {bad} differ")
    return bad


def main():
    testplan.apply_format("720p59")
    want = intended()
    f1, f2, starts, total, _ = build.schedule()
    fields = [reference.FieldDecoder(f1.pairs), reference.FieldDecoder(f2.pairs)]
    for f in fields:
        f.run()
    ids = [s.id for s in testplan.SEGMENTS]
    bad = checked = 0
    for cid in sorted(STATIC, key=ids.index):
        i = ids.index(cid)
        t_end = sec2f(starts[i] + testplan.SEGMENTS[i].dur) - 1
        for name, (fi, ch) in {"CC1": (0, 1), "CC3": (1, 1)}.items():
            w = cells(want[cid][name], cid)
            if w is None:
                continue
            snap = [s for f, s in fields[fi].states[ch] if f <= t_end][-1]
            got = {(r + 1, c + 1): (x[0], x[1], x[2], x[3]) for r, row in enumerate(snap)
                   for c, x in enumerate(row) if x and x[0] != " "}
            checked += 1
            if got != w:
                bad += 1
                for k in sorted(set(got) | set(w)):
                    if got.get(k) != w.get(k):
                        print(f"{cid} {name} row {k[0]} col {k[1]}: model {got.get(k)} intended {w.get(k)}")
    print(f"{checked} card/channel layouts checked, {bad} differ")
    bad += dynamic_checks(fields, starts)
    bad += midrow_after_pac()
    bad += background_across_midrow()
    bad += attribute_cell()
    bad += backspace_column_1()
    bad += attribute_runs()
    bad += attribute_turns_off()
    bad += italics_keeps_color()
    bad += rollup_survives_rcl()
    bad += rollup_survives_gap()
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
