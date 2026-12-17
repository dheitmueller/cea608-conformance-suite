#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Devin Heitmueller <devin.heitmueller@gmail.com>
"""Check the reference decoder model (reference.py) against the expectations of the detailed cards.

Every card of the detailed stream (testplan_detailed.py) lists what the caption rows must hold at stated times,
written from the standard and not taken from the model: {row: [(column, text[, attributes])]}.  Rows that are not
listed must be empty; a row marked None is displayed but not checked (the standard does not say).  This builds the
schedule of the detailed stream, replays the pairs of field 1 (CC1) and field 2 (CC3) through the model and compares.
A difference is a defect of the model or of the card: read the standard and settle which.

    python test_detailed.py [-v] [CARD ...]

Attributes are the cell fields of the model: fg (color letter), ul, it, bg (color letter), al (o, s or t) and fl.
"""
import sys

import build
import reference
import testplan
from cea608 import sec2f

ATTR = {"fg": 1, "ul": 2, "it": 3, "bg": 4, "al": 5, "fl": 6}


def state_at(states, frame):
    cur = states[0][1]
    for f, snap in states:
        if f > frame:
            break
        cur = snap
    return cur


def compare(snap, rows):
    """Differences between a snapshot of the displayed memory and the expected rows (empty list = equal)."""
    diffs = []
    for r in range(1, reference.ROWS + 1):
        if r in rows and rows[r] is None:
            continue
        cells = snap[r - 1]
        want = [None] * reference.COLS
        for run in rows.get(r, []):
            col, text = run[0], run[1]
            attrs = run[2] if len(run) > 2 else {}
            for i, ch in enumerate(text):
                want[col - 1 + i] = (ch, attrs)
        for c in range(reference.COLS):
            w, g = want[c], cells[c]
            if w is None and g is None:
                continue
            if w is None:
                diffs.append(f"row {r} col {c + 1}: expected empty, got {g[0]!r}")
            elif g is None:
                diffs.append(f"row {r} col {c + 1}: expected {w[0]!r}, got empty")
            elif g[0] != w[0]:
                diffs.append(f"row {r} col {c + 1}: expected {w[0]!r}, got {g[0]!r}")
            else:
                for k, v in w[1].items():
                    if g[ATTR[k]] != v:
                        diffs.append(f"row {r} col {c + 1} ({w[0]!r}): {k} expected {v!r}, got {g[ATTR[k]]!r}")
    return diffs


def run(only=(), verbose=False):
    testplan.set_stream("detailed")
    testplan.apply_format("720p59")
    build.VERSION[0] = "test"
    f1, f2, starts, total, _ = build.schedule()
    fields = [reference.FieldDecoder(f1.pairs), reference.FieldDecoder(f2.pairs)]
    for fd in fields:
        fd.run()
    failed = checked = 0
    for seg, t0 in zip(testplan.SEGMENTS, starts):
        if not seg.checks or (only and seg.id not in only):
            continue
        for name, fd in (("CC1", fields[0]), ("CC3", fields[1])):
            for dt, rows in seg.checks:
                frame = sec2f(t0 + dt)
                diffs = compare(state_at(fd.states[1], frame), rows)
                checked += 1
                if diffs:
                    failed += 1
                    print(f"FAIL {seg.id} {name} at +{dt:.2f} s")
                    for d in diffs[:6]:
                        print("     ", d)
                elif verbose:
                    print(f"ok   {seg.id} {name} at +{dt:.2f} s")
    print(f"{checked} checks, {failed} failed")
    return failed


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    sys.exit(1 if run(args, "-v" in sys.argv) else 0)
