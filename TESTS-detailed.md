# CEA-608 Conformance Suite - test cards (detailed stream)

By Devin Heitmueller. Licensed CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/).

## The detailed stream

This is the **detailed** stream: every card of the basic stream (same text, same order within its group) plus
24 cards in three extra series that the basic stream does not have. The basic cards test one feature each. The
detailed ones combine them, because the defects found in decoders after they passed the basic cards were in the
combinations:

* **E01-E12, edge columns.** The codes that fill or move the cursor (mid-row codes, transparent space, indents, Tab
  Offsets, BS, extended characters, background and foreground attribute codes) at columns 1, 2, 31 and 32, in pop-on,
  paint-on and roll-up style.
* **T01-T06, commands in each caption style.** A command (RCL, RDC, RU, EOC, EDM, ENM, DER, BS, CR, a gap painted on an
  empty row) sent while a pop-on, paint-on or roll-up caption is displayed, or while a caption is loaded and not yet shown.
* **L01-L06, loss of data and what is loaded.** The C.21 loss of data while a second caption is loaded, a roll-up or
  painted text is displayed, or a caption flashes, and a second loss before the display is enabled again.

A decoder that passes the basic stream can fail these cards; failing one does not mean it failed a basic card. Use the
basic stream for a conformance statement, and this one to look for the edge cases the basic cards do not reach. Each
detailed card also carries machine-checkable expectations (rows and text at stated times); `test_detailed.py` compares them
with the reference model. A row marked not specified is shown but not checked.

108 cards, 14:21.79 long. Two formats are built from the same cards: **720p59** (1280x720 progressive, 59.94 fps, 16:9) and **480i59** (720x480 anamorphic interlaced, 59.94 fields/s, 4:3), each as H.264 (default) or MPEG-2 at 3.5 Mbps CBR with AC-3 (128 kbps) in a 4 Mbps CBR MPEG-TS. Caption data: CEA-608 in ATSC A/53 `cc_data`; field 1 = CC1 (+CC2), field 2 = CC3 (+CC4). CC1 and CC3 carry identical tests; CC2 and CC4 show a continuous `Rendering on CCn` label (refreshed every 2 s) and are used by card H01. Two cards word their expectation differently per format and say so below.

Each card's name, expected result and spec reference with its level are burned into the video, over a graticule showing the FCC safe caption area and the 15 x 32 grid.

## How to read the "level" tags

Every card names the specification section it exercises and says **how binding** the expected
behavior is, using the source document's own wording:

| Tag | Source | Meaning |
|---|---|---|
| `REGULATORY` | CTA-608-E | Required by the FCC rules (47 CFR 15.119) as reproduced/clarified in 608-E. A conforming caption decoder shall do this. |
| `NORMATIVE` | CTA-608-E | Normative text of 608-E (including section 6.4 character sets and Annex C/D "shall" statements). |
| `PREFERRED` | CTA-608-E | 608-E states a preferred option; other reasonable choices are permitted "with no significant degradation of service" (C.1). |
| `OPTIONAL` | CTA-608-E | Optional decoder feature (extended characters, background/foreground attributes). If implemented it shall behave as described. A renderer that omits it is not non-conforming. |
| `RECOMMENDED` | CTA-608-E | Recommended practice addressed mainly to caption providers/encoders (Annex B); shown because the card checks the decoder against that practice. |
| `INFORMATIVE` | either | Context, not a requirement. |
| `10A-RECOMMENDATION` | CEA-CEB-10-A | CEA-CEB-10-A is a **bulletin**: its recommendations are best practice and are **not mandatory**. (It is written for EIA-708-B; only the sections on 608 carried in `cc_data` are used here.) |
| `UNSPECIFIED` | none | Neither document defines the result; the card records what a renderer does. |

Citations use **printed** page numbers (not PDF page numbers). A card with two levels
(e.g. `REGULATORY/PREFERRED`) reproduces the section's own heading.

## Specifications

* **CTA-608-E** (ANSI/CTA-608-E S-2019), *Line 21 Data Services*.
* **CEA-CEB-10-A** (Dec 2002), *EIA-708-B Implementation Guidance*.
* **ATSC A/65:2013** (descriptor syntax) and **CTA-708-E** are consulted for the program-table signalling and the 16:9 behavior of DTVCC.

## Geometry and stream start

### G00 - CEA-608 Conformance Suite

*Starts 00:00.00, lasts 5 s, channels: CC1, CC3*

**Purpose.** Stream identification and lead-in. No captions are sent so a renderer can lock to the video before the first test. Carries the stream version, author and license.

**Test.** Original test content; each card names its test, expected result and spec reference.

**Expected.** Captions begin shortly. CC1 and CC3 carry the same tests; CC2/CC4 are used in card H01.

### G01 - Which caption channel is being rendered

*Starts 00:05.00, lasts 7 s, channels: CC1, CC3*

**Purpose.** First caption of the stream. Each service sends its own name so whoever is looking at a capture knows which caption channel the renderer selected: CC1 reads 'Rendering on CC1', CC3 reads 'Rendering on CC3'. CC2 and CC4 carry no tests except card H01, so they instead show 'Rendering on CC2' / 'Rendering on CC4' for the whole stream, re-sent every 2 s in idle gaps so the label is present even after seeking. Three centered rows using PAC indent plus Tab Offset, the technique 608-E B.4 gives for centering.

**Test.** first caption: names the channel the renderer is displaying.

**Expected.** 'Rendering on CC1' (or CC3). CC2/CC4 show their own label continuously (refreshed every 2 s)

**References.**

* CTA-608-E B.4 p.62 - `RECOMMENDED`
* CTA-608-E C.7 p.73 - `REGULATORY/PREFERRED`
* CTA-608-E B.13 p.69 - `RECOMMENDED`

### G02 - Safe caption area and 32x15 grid

*Starts 00:12.00, lasts 6 s, channels: CC1, CC3*

**Purpose.** Verifies the renderer maps the 32-column x 15-row grid into the FCC safe caption area (80% x 80% of the 4:3 picture, Table 46). Corner markers make clipping, wrong margins and wrong row mapping obvious against the graticule.

**Test.** pop-on; markers at row 1/15, column 1/32.

**Expected.** A,B on row 1 and C,D on row 15 sit at the extreme left/right grid cells, inside the green FCC safe box

**References.**

* CTA-608-E C.22 p.77 - `REGULATORY`
* CTA-608-E C.13 p.75 - `REGULATORY/NORMATIVE`

*720p59 (16:9) differs:* **Expected.** A,B (row 1) and C,D (row 15) at the grid edges, rows within 10-90% of height; note whether columns map to the green, cyan or another box **Purpose.** The FCC safe caption area (C.22, Table 46) is defined only for a 4:3 picture: 80% of the picture height by 80% of a 4:3 width, 10% in from the top. Rows 1-15 therefore span 10%-90% of the picture height at any aspect ratio, which is checkable. How the 32 columns map horizontally onto a 16:9 picture is not specified in CTA-608-E; CEA-CEB-10-A 23.3 only remarks that up-converted NTSC captions may have a 4:3 aspect ratio within a 16:9 image. The green box (4:3 centered) and the cyan box (80% of the 16:9 frame) are shown as the two common interpretations; this card records which one the decoder uses. **References.** CTA-608-E C.22 p.77: vertical band defined; horizontal placement for 16:9 unspecified - `REGULATORY (vertical) / UNSPECIFIED`; CEA-CEB-10-A 23.3 p.38 - `INFORMATIVE`

### G03 - Two separated rows of different colors

*Starts 00:18.00, lasts 5 s, channels: CC1, CC3*

**Purpose.** Two rows with nine empty rows between them, each started by its own PAC with its own color. Each row is addressed by its PAC (C.5), so the rows must sit on their grid rows whatever the height of the text, and a renderer that merges the rows into one block of text, or gives the second row the color of the first, fails. Decoders that hand the rows to a text format see two separate rows (the empty rows are not text).

**Test.** pop-on; row 3 green, row 12 red, nothing between.

**Expected.** 'Row 3: green' is green on row 3 and 'Row 12: red' is red on row 12; each row keeps its own color and its own grid row

**References.**

* CTA-608-E C.5 p.72 - `REGULATORY`
* CTA-608-E F.1.1.5 Table 53 p.101 - `REGULATORY`
* CTA-608-E C.7 p.73 - `REGULATORY/PREFERRED`

## Character sets

### C01a - Basic characters 1/3

*Starts 00:23.00, lasts 5 s, channels: CC1, CC3*

**Purpose.** The 112-character basic set every decoder shall support. 608 replaces several ASCII positions (0x2A, 0x5C, 0x5E-0x60, 0x7B-0x7F) with accented letters and symbols; a renderer using plain ASCII/Latin-1 mapping fails here.

**Test.** standard set 0x20-0x3F; note a-acute at 0x2A etc..

**Expected.**  !"#$%&'()á+,-./0123456789:;<=>?

**References.**

* CTA-608-E 6.4.1 p.18 - `NORMATIVE`
* CTA-608-E Tables 49-50 p.96-98 - `REGULATORY`

### C01b - Basic characters 2/3

*Starts 00:28.00, lasts 5 s, channels: CC1, CC3*

**Purpose.** The 112-character basic set every decoder shall support. 608 replaces several ASCII positions (0x2A, 0x5C, 0x5E-0x60, 0x7B-0x7F) with accented letters and symbols; a renderer using plain ASCII/Latin-1 mapping fails here.

**Test.** standard set 0x40-0x5F; note a-acute at 0x2A etc..

**Expected.** @ABCDEFGHIJKLMNOPQRSTUVWXYZ[é]íó

**References.**

* CTA-608-E 6.4.1 p.18 - `NORMATIVE`
* CTA-608-E Tables 49-50 p.96-98 - `REGULATORY`

### C01c - Basic characters 3/3

*Starts 00:33.00, lasts 5 s, channels: CC1, CC3*

**Purpose.** The 112-character basic set every decoder shall support. 608 replaces several ASCII positions (0x2A, 0x5C, 0x5E-0x60, 0x7B-0x7F) with accented letters and symbols; a renderer using plain ASCII/Latin-1 mapping fails here.

**Test.** standard set 0x60-0x7F; note a-acute at 0x2A etc..

**Expected.** úabcdefghijklmnopqrstuvwxyzç÷Ññ■

**References.**

* CTA-608-E 6.4.1 p.18 - `NORMATIVE`
* CTA-608-E Tables 49-50 p.96-98 - `REGULATORY`

### C02 - Special characters

*Starts 00:38.00, lasts 5 s, channels: CC1, CC3*

**Purpose.** The 16 special characters sent as two-byte codes (registered, degree, half, inverted query, trademark, cent, pound, music note, accented a/e/i/o/u). The transparent space (0x39) takes a cell but has no visible glyph, so it is not in the row of characters; row 11 puts two of them inside a run of red background, where a decoder that treats the code as an ordinary space draws red there and one that ignores it closes the gap. They are not adjacent, so the pairs cannot be taken for a redundant copy.

**Test.** 0x11 0x30-0x3F (0x19 on channel 2).

**Expected.** ® ° ½ ¿ ™ ¢ £ ♪ à è â ê î ô û; row 11: red boxes behind A, B and C with a one column gap showing the video between them

**References.**

* CTA-608-E F.1.1.1 Table 49 p.96 - `REGULATORY`

### C03a - International characters - Spanish

*Starts 00:43.00, lasts 6 s, channels: CC1, CC3*

**Purpose.** Optional extended characters (Table 5). Each extended character carries an automatic backspace, so the stream sends a fallback character first (as a legacy decoder would display); an extended-capable renderer must replace it. Row 7 shows the table, row 10+ a real phrase. A renderer that does not implement the optional set will show the fallback letters instead.

**Test.** table 5: 0x12 0x20-0x27.

**Expected.** Á É Ó Ú Ü ü ‘ ¡

**References.**

* CTA-608-E 6.4.2 Table 5 p.20 - `OPTIONAL`
* CTA-608-E 6.4.2 p.18 - `OPTIONAL`

### C03b - Miscellaneous symbols

*Starts 00:49.00, lasts 6 s, channels: CC1, CC3*

**Purpose.** Optional extended characters (Table 6). Each extended character carries an automatic backspace, so the stream sends a fallback character first (as a legacy decoder would display); an extended-capable renderer must replace it. Row 7 shows the table, row 10+ a real phrase. A renderer that does not implement the optional set will show the fallback letters instead.

**Test.** table 6: 0x12 0x28-0x2F.

**Expected.** * ' — © ℠ • “ ”

**References.**

* CTA-608-E 6.4.2 Table 6 p.21 - `OPTIONAL`
* CTA-608-E 6.4.2 p.18 - `OPTIONAL`

### C03c - International characters - French

*Starts 00:55.00, lasts 6 s, channels: CC1, CC3*

**Purpose.** Optional extended characters (Table 7). Each extended character carries an automatic backspace, so the stream sends a fallback character first (as a legacy decoder would display); an extended-capable renderer must replace it. Row 7 shows the table, row 10+ a real phrase. A renderer that does not implement the optional set will show the fallback letters instead.

**Test.** table 7: 0x12 0x30-0x3F.

**Expected.** À Â Ç È Ê Ë ë Î Ï ï Ô Ù ù Û « »

**References.**

* CTA-608-E 6.4.2 Table 7 p.22 - `OPTIONAL`
* CTA-608-E 6.4.2 p.18 - `OPTIONAL`

### C03d - International characters - Portuguese

*Starts 01:01.00, lasts 6 s, channels: CC1, CC3*

**Purpose.** Optional extended characters (Table 8). Each extended character carries an automatic backspace, so the stream sends a fallback character first (as a legacy decoder would display); an extended-capable renderer must replace it. Row 7 shows the table, row 10+ a real phrase. A renderer that does not implement the optional set will show the fallback letters instead.

**Test.** table 8: 0x13 0x20-0x2F (incl. { } \ ^ _ | ~).

**Expected.** Ã ã Í Ì ì Ò ò Õ õ { } \ ^ _ | ~

**References.**

* CTA-608-E 6.4.2 Table 8 p.23 - `OPTIONAL`
* CTA-608-E 6.4.2 p.18 - `OPTIONAL`

### C03e - International characters - German

*Starts 01:07.00, lasts 6 s, channels: CC1, CC3*

**Purpose.** Optional extended characters (Table 9). Each extended character carries an automatic backspace, so the stream sends a fallback character first (as a legacy decoder would display); an extended-capable renderer must replace it. Row 7 shows the table, row 10+ a real phrase. A renderer that does not implement the optional set will show the fallback letters instead.

**Test.** table 9: 0x13 0x30-0x37.

**Expected.** Ä ä Ö ö ß ¥ ¤ │

**References.**

* CTA-608-E 6.4.2 Table 9 p.24 - `OPTIONAL`
* CTA-608-E 6.4.2 p.18 - `OPTIONAL`

### C03f - International characters - Danish

*Starts 01:13.00, lasts 6 s, channels: CC1, CC3*

**Purpose.** Optional extended characters (Table 10). Each extended character carries an automatic backspace, so the stream sends a fallback character first (as a legacy decoder would display); an extended-capable renderer must replace it. Row 7 shows the table, row 10+ a real phrase. A renderer that does not implement the optional set will show the fallback letters instead.

**Test.** table 10: 0x13 0x38-0x3F (incl. box corners).

**Expected.** Å å Ø ø ┌ ┐ └ ┘

**References.**

* CTA-608-E 6.4.2 Table 10 p.25 - `OPTIONAL`
* CTA-608-E 6.4.2 p.18 - `OPTIONAL`

### C04 - Extended character automatic backspace

*Starts 01:19.00, lasts 5 s, channels: CC1, CC3*

**Purpose.** Edge cases of the automatic backspace: an extended character must erase the character to its left (here the fallback 'A'), but when it is the first character on a row there is nothing to erase and the cursor must not move left of column 1.

**Test.** pop-on; fallback + extended, and extended as first character.

**Expected.** row 6 reads ABCÁ (not ABCAÁ); row 8 shows Á in column 1 and nothing is lost to the left

**References.**

* CTA-608-E 6.4.2 p.18 - `OPTIONAL`

## Addressing and attributes (PAC, mid-row, tab offsets)

### A01a - PAC rows 1-4

*Starts 01:24.00, lasts 4 s, channels: CC1, CC3*

**Purpose.** All 15 rows addressable by PAC. Split into captions of at most four rows because the FCC requires only four simultaneous rows (C.5); rows 5-11 are the 'mid-screen' PACs added by the 1991 FCC rules (B.2 p.61).

**Test.** preamble address codes select the row.

**Expected.** 'Row N' appears on row N (grid row N in the graticule); each row sits on its own grid row, not stacked under the one above it

**References.**

* CTA-608-E F.1.1.5 Table 53 p.101 - `REGULATORY`
* CTA-608-E C.5 p.72 - `REGULATORY`

### A01b - PAC rows 5-8

*Starts 01:28.00, lasts 4 s, channels: CC1, CC3*

**Purpose.** All 15 rows addressable by PAC. Split into captions of at most four rows because the FCC requires only four simultaneous rows (C.5); rows 5-11 are the 'mid-screen' PACs added by the 1991 FCC rules (B.2 p.61).

**Test.** preamble address codes select the row.

**Expected.** 'Row N' appears on row N (grid row N in the graticule); each row sits on its own grid row, not stacked under the one above it

**References.**

* CTA-608-E F.1.1.5 Table 53 p.101 - `REGULATORY`
* CTA-608-E C.5 p.72 - `REGULATORY`

### A01c - PAC rows 9-12

*Starts 01:32.00, lasts 4 s, channels: CC1, CC3*

**Purpose.** All 15 rows addressable by PAC. Split into captions of at most four rows because the FCC requires only four simultaneous rows (C.5); rows 5-11 are the 'mid-screen' PACs added by the 1991 FCC rules (B.2 p.61).

**Test.** preamble address codes select the row.

**Expected.** 'Row N' appears on row N (grid row N in the graticule); each row sits on its own grid row, not stacked under the one above it

**References.**

* CTA-608-E F.1.1.5 Table 53 p.101 - `REGULATORY`
* CTA-608-E C.5 p.72 - `REGULATORY`

### A01d - PAC rows 13-15

*Starts 01:36.00, lasts 4 s, channels: CC1, CC3*

**Purpose.** All 15 rows addressable by PAC. Split into captions of at most four rows because the FCC requires only four simultaneous rows (C.5); rows 5-11 are the 'mid-screen' PACs added by the 1991 FCC rules (B.2 p.61).

**Test.** preamble address codes select the row.

**Expected.** 'Row N' appears on row N (grid row N in the graticule); each row sits on its own grid row, not stacked under the one above it

**References.**

* CTA-608-E F.1.1.5 Table 53 p.101 - `REGULATORY`
* CTA-608-E C.5 p.72 - `REGULATORY`

### A02a - PAC colors 1/2

*Starts 01:40.00, lasts 4 s, channels: CC1, CC3*

**Purpose.** Foreground color, italics and underline selected by non-indenting PACs. A monochrome decoder may ignore color but must still honor spacing/underline (C.2).

**Test.** PAC color/italic/underline attributes.

**Expected.** White Green Blue Cyan

**References.**

* CTA-608-E F.1.1.5 Table 53 p.101 - `REGULATORY`
* CTA-608-E C.2 p.71 - `REGULATORY`

### A02b - PAC colors 2/2

*Starts 01:44.00, lasts 4 s, channels: CC1, CC3*

**Purpose.** Foreground color, italics and underline selected by non-indenting PACs. A monochrome decoder may ignore color but must still honor spacing/underline (C.2).

**Test.** PAC color/italic/underline attributes.

**Expected.** Red Yellow Magenta + White Italic

**References.**

* CTA-608-E F.1.1.5 Table 53 p.101 - `REGULATORY`
* CTA-608-E C.2 p.71 - `REGULATORY`

### A02c - PAC colors underlined 1/2

*Starts 01:48.00, lasts 4 s, channels: CC1, CC3*

**Purpose.** Foreground color, italics and underline selected by non-indenting PACs. A monochrome decoder may ignore color but must still honor spacing/underline (C.2).

**Test.** PAC color/italic/underline attributes.

**Expected.** White Green Blue Cyan (all underlined)

**References.**

* CTA-608-E F.1.1.5 Table 53 p.101 - `REGULATORY`
* CTA-608-E C.2 p.71 - `REGULATORY`

### A02d - PAC colors underlined 2/2

*Starts 01:52.00, lasts 4 s, channels: CC1, CC3*

**Purpose.** Foreground color, italics and underline selected by non-indenting PACs. A monochrome decoder may ignore color but must still honor spacing/underline (C.2).

**Test.** PAC color/italic/underline attributes.

**Expected.** Red Yellow Magenta + White Italic (all underlined)

**References.**

* CTA-608-E F.1.1.5 Table 53 p.101 - `REGULATORY`
* CTA-608-E C.2 p.71 - `REGULATORY`

### A03a - PAC indents 0-12

*Starts 01:56.00, lasts 4 s, channels: CC1, CC3*

**Purpose.** Indenting PACs (0, 4, ... 28 columns). An indenting PAC carries white, non-italic, and sets only underline. Indent 0 is sent as the indenting PAC (0x50/0x51) and not as the white color PAC that also lands in column 1.

**Test.** indenting PAC: column = indent + 1.

**Expected.** numbers step right by 4 columns

**References.**

* CTA-608-E F.1.1.5 Table 53 p.101 - `REGULATORY`
* CTA-608-E C.7 p.73 - `REGULATORY/PREFERRED`

### A03b - PAC indents 16-28

*Starts 02:00.00, lasts 4 s, channels: CC1, CC3*

**Purpose.** Indenting PACs (0, 4, ... 28 columns). An indenting PAC carries white, non-italic, and sets only underline. Indent 0 is sent as the indenting PAC (0x50/0x51) and not as the white color PAC that also lands in column 1.

**Test.** indenting PAC: column = indent + 1.

**Expected.** numbers step right by 4 columns

**References.**

* CTA-608-E F.1.1.5 Table 53 p.101 - `REGULATORY`
* CTA-608-E C.7 p.73 - `REGULATORY/PREFERRED`

### A03c - PAC indents 0-12 underlined

*Starts 02:04.00, lasts 4 s, channels: CC1, CC3*

**Purpose.** Indenting PACs (0, 4, ... 28 columns). An indenting PAC carries white, non-italic, and sets only underline. Indent 0 is sent as the indenting PAC (0x50/0x51) and not as the white color PAC that also lands in column 1.

**Test.** indenting PAC: column = indent + 1.

**Expected.** numbers step right by 4 columns, underlined

**References.**

* CTA-608-E F.1.1.5 Table 53 p.101 - `REGULATORY`
* CTA-608-E C.7 p.73 - `REGULATORY/PREFERRED`

### A03d - PAC indents 16-28 underlined

*Starts 02:08.00, lasts 4 s, channels: CC1, CC3*

**Purpose.** Indenting PACs (0, 4, ... 28 columns). An indenting PAC carries white, non-italic, and sets only underline. Indent 0 is sent as the indenting PAC (0x50/0x51) and not as the white color PAC that also lands in column 1.

**Test.** indenting PAC: column = indent + 1.

**Expected.** numbers step right by 4 columns, underlined

**References.**

* CTA-608-E F.1.1.5 Table 53 p.101 - `REGULATORY`
* CTA-608-E C.7 p.73 - `REGULATORY/PREFERRED`

### A04 - Tab offsets TO1-TO3

*Starts 02:12.00, lasts 5 s, channels: CC1, CC3*

**Purpose.** Tab offsets move the cursor 1-3 columns right without affecting the display (C.7); the rows start at PAC indent 0 plus TO0..TO2.

**Test.** 0x17 0x21-0x23 after an indenting PAC.

**Expected.** rows step right by one column each (columns 1, 2, 3); text is not erased

**References.**

* CTA-608-E B.4 p.62 - `RECOMMENDED`
* CTA-608-E C.7 p.73 - `REGULATORY/PREFERRED`

### A05a - Mid-row codes 1/4

*Starts 02:17.00, lasts 4 s, channels: CC1, CC3*

**Purpose.** Mid-row codes change color/italics/underline mid-line and occupy one (space) column. Sixteen codes over four cards.

**Test.** 0x11 0x20-0x2F inside a row.

**Expected.** the named word in that style; the rest of the row is white (mid-row white resets)

**References.**

* CTA-608-E F.1.1.3 Table 51 p.99 - `REGULATORY`

### A05b - Mid-row codes 2/4

*Starts 02:21.00, lasts 4 s, channels: CC1, CC3*

**Purpose.** Mid-row codes change color/italics/underline mid-line and occupy one (space) column. Sixteen codes over four cards.

**Test.** 0x11 0x20-0x2F inside a row.

**Expected.** the named word in that style; the rest of the row is white (mid-row white resets)

**References.**

* CTA-608-E F.1.1.3 Table 51 p.99 - `REGULATORY`

### A05c - Mid-row codes 3/4

*Starts 02:25.00, lasts 4 s, channels: CC1, CC3*

**Purpose.** Mid-row codes change color/italics/underline mid-line and occupy one (space) column. Sixteen codes over four cards.

**Test.** 0x11 0x20-0x2F inside a row.

**Expected.** the named word in that style; the rest of the row is white (mid-row white resets)

**References.**

* CTA-608-E F.1.1.3 Table 51 p.99 - `REGULATORY`

### A05d - Mid-row codes 4/4

*Starts 02:29.00, lasts 4 s, channels: CC1, CC3*

**Purpose.** Mid-row codes change color/italics/underline mid-line and occupy one (space) column. Sixteen codes over four cards.

**Test.** 0x11 0x20-0x2F inside a row.

**Expected.** the named word in that style; the rest of the row is white (mid-row white resets)

**References.**

* CTA-608-E F.1.1.3 Table 51 p.99 - `REGULATORY`

### A06 - Attribute inheritance

*Starts 02:33.00, lasts 6 s, channels: CC1, CC3*

**Purpose.** 608-E C.7: a character deposited next to an existing character assumes that character's attributes and the PAC's are ignored (row 6: green GREEN followed by an indent-4+TO2 white PAC at the next column). Conversely an indenting PAC with underline, then a Tab Offset, then text must underline (row 8).

**Test.** new character takes attributes of the character to its left.

**Expected.** row 6: GREENTEXT all green; row 8: UNDERLINED is underlined

**References.**

* CTA-608-E C.7 p.73 - `REGULATORY/PREFERRED`

### A10b - Flash on over occupied text

*Starts 02:39.00, lasts 6 s, channels: CC1, CC3*

**Purpose.** Flash On is a spacing attribute: it takes one cell, like a mid-row code, displayed as a space. Written over text that is already on the row it replaces the character in that cell, and the characters after it take the flash attribute as they overwrite the text there. A decoder that ignores the cell, or does not refresh the display when FON arrives over text, shows 'ABCDEF' or 'ABZDEF'. Whether and how fast the text flashes is optional (card A10).

**Test.** paint-on 'ABCDEF', PAC to column 3, FON, then Z.

**Expected.** row 6 reads 'AB ZEF': FON occupies column 3 as a (flashing) space over the C, and Z flashes in column 4 over the D

**References.**

* CTA-608-E F.1.1.4 Table 52 p.99 - `REGULATORY`
* CTA-608-E C.19 p.76 - `OPTIONAL`
* CTA-608-E C.7 p.73 - `REGULATORY/PREFERRED`

### A11 - Attribute inheritance next to an erased cell and a written space

*Starts 02:45.00, lasts 6 s, channels: CC1, CC3*

**Purpose.** 608-E C.7: a character deposited next to an existing character takes that character's attributes; the PAC's are ignored. Row 6 writes two green characters and backspaces over both, so the cell to the left of the next character is empty and the PAC's white applies. Row 8 writes a green character and a space (a character like any other), then re-addresses the row with a PAC and a Tab Offset: the space is the cell to the left, so the character takes its green. A decoder that treats a written space as empty, or keeps the colour of an erased cell, fails.

**Test.** paint-on; BS BS then a PAC and a Tab Offset; a written space then the same.

**Expected.** row 6: X is white (the cell to its left was erased); row 8: X is green (the cell to its left is a green space)

**References.**

* CTA-608-E C.7 p.73 - `REGULATORY/PREFERRED`
* CTA-608-E B.3 p.62 - `RECOMMENDED`

### A07 - Right margin, tab clamp, backspace edges

*Starts 02:51.00, lasts 8 s, channels: CC1, CC3*

**Purpose.** The cursor never passes column 32 (row 6: 32 letters then X, Y overwrite column 32, final Y). Tab offsets clamp at 32 (row 8: PAC indent 28 + TO1 + TO3 must stop at 32; Z is visible). A BS after a character in column 32 moves to column 31 and erases it (row 10: 'x' replaces column 31; column 32 may or may not be erased - both are legal). BS in column 1 is ignored (row 12: Q appears).

**Test.** 34 chars on a row; TO beyond col 32; BS at col 32 and col 1.

**Expected.** r6 ends in Y at col 32 | r8: lone Z at col 32 | r10: x at col 31 (col 32 either) | r12: Q at col 1

**References.**

* CTA-608-E C.13 p.75 - `REGULATORY/NORMATIVE`
* CTA-608-E B.12 p.69 - `RECOMMENDED`

### A08 - Default attributes after CR

*Starts 02:59.00, lasts 7 s, channels: CC1, CC3*

**Purpose.** When no attributes have been assigned the display shall be white, non-underlined, non-italic, non-flashing. A roll-up row started by CR with no PAC must not inherit the previous row's color.

**Test.** roll-up row created by CR with no PAC.

**Expected.** row 1 yellow underlined; row 2 (no PAC) is white, not underlined, not italic

**References.**

* CTA-608-E C.14 p.75 - `NORMATIVE`

### A09a - Background colors (opaque)

*Starts 03:06.00, lasts 5 s, channels: CC1, CC3*

**Purpose.** Optional extended attribute codes. Each code is preceded by a standard space and carries an automatic backspace so a standard decoder shows one space and an extended decoder shows one colored space. Unsupported background colors should default to black (6.2).

**Test.** background/foreground attribute codes (standard space + code with automatic BS).

**Expected.** colored box behind each row (white text); the last row ends in a magenta box

**References.**

* CTA-608-E 6.2 p.16 - `OPTIONAL`
* CTA-608-E Table 3 p.17 - `OPTIONAL`

### A09b - Background colors (semi-transparent)

*Starts 03:11.00, lasts 5 s, channels: CC1, CC3*

**Purpose.** Optional extended attribute codes. Each code is preceded by a standard space and carries an automatic backspace so a standard decoder shows one space and an extended decoder shows one colored space. Unsupported background colors should default to black (6.2).

**Test.** background/foreground attribute codes (standard space + code with automatic BS).

**Expected.** video shows through the box (renderer may fall back to opaque); each row ends in a second box: white (black text), cyan, yellow, magenta

**References.**

* CTA-608-E 6.2 p.16 - `OPTIONAL`
* CTA-608-E Table 3 p.17 - `OPTIONAL`

### A09c - Foreground black and transparent background

*Starts 03:16.00, lasts 5 s, channels: CC1, CC3*

**Purpose.** Optional extended attribute codes. Each code is preceded by a standard space and carries an automatic backspace so a standard decoder shows one space and an extended decoder shows one colored space. Unsupported background colors should default to black (6.2). The standard does not say whether the cell of the underline code (FAU) is underlined. A standard decoder ignores the code and the formatting has to be the same on all decoders, so this card expects the cell not to be underlined and the underline to start with the first letter after it (an underlined space between two words would look like an error). Record what your decoder does.

**Test.** background/foreground attribute codes (standard space + code with automatic BS).

**Expected.** black text on light boxes; the end of row 7 also underlined, from its first letter; third row without any box

**References.**

* CTA-608-E 6.2 p.16 - `OPTIONAL`
* CTA-608-E Table 3 p.17 - `OPTIONAL`
* CTA-608-E 6.2 p.16 - `UNSPECIFIED`

### A10 - Flash on (FON)

*Starts 03:21.00, lasts 5 s, channels: CC1, CC3*

**Purpose.** Flash On is a spacing attribute. 608-E does not define the flash rate, and for flashing underlined text either only the characters or characters+underline may flash (C.19, optional).

**Test.** 0x14 0x28 (0x1C 0x28 on ch 2).

**Expected.** the second half of row 6 flashes (rate unspecified)

**References.**

* CTA-608-E F.1.1.4 Table 52 p.99 - `REGULATORY`
* CTA-608-E C.19 p.76 - `OPTIONAL`

### A12 - Background kept across mid-row codes

*Starts 03:26.00, lasts 5 s, channels: CC1, CC3*

**Purpose.** A Background Attribute code sets the background color for the rest of the row, or until another Background Attribute code (6.2). A mid-row code is a spacing attribute: it changes the text color and the cell it occupies is shown as a space, but it does not change the background. The first row is white, yellow, cyan, white words in one blue box; the second has a red box with white, green and white text; the third has no background code, so it has the default background (a new row starts with the default).

**Test.** background attribute code, then mid-row codes on the same row.

**Expected.** one colored box under the whole row while the text color changes inside it; the next row has no box

**References.**

* CTA-608-E 6.2 p.16 - `OPTIONAL`
* CTA-608-E Table 3 p.17 - `OPTIONAL`
* CTA-608-E F.1.1.3 Table 51 p.99 - `REGULATORY`

## Pop-on style and memory control

### P01 - Pop-on: display, erase (EDM), display

*Starts 03:31.00, lasts 8 s, channels: CC1, CC3*

**Purpose.** The basic life cycle: load off-screen, flip with EOC (the first EOC lands exactly on the display frame, B.11.2), erase with EDM, load the next.

**Test.** RCL / EOC / EDM.

**Expected.** caption A for 3 s, blank for 2 s, caption B

**References.**

* CTA-608-E B.8.3 p.65 - `RECOMMENDED`
* CTA-608-E C.10 p.74 - `REGULATORY`
* CTA-608-E C.16 p.75 - `NORMATIVE`

### P02 - Pop-on: loading is invisible until EOC

*Starts 03:39.00, lasts 8 s, channels: CC1, CC3*

**Purpose.** RCL only selects pop-on; data goes to non-displayed memory and must not appear until EOC. Three captions swap on exact frames.

**Test.** RCL + text while another caption is displayed.

**Expected.** A, then B at +2.5 s, then C at +5 s; never partial text

**References.**

* CTA-608-E C.10 p.74 - `REGULATORY`
* CTA-608-E B.11.2 p.68 - `RECOMMENDED`

### P03 - ENM erases non-displayed memory

*Starts 03:47.00, lasts 8 s, channels: CC1, CC3*

**Purpose.** ENM must clear the loading buffer unconditionally. BAD text is loaded then erased by ENM; the later EOC must show only the correct text.

**Test.** 0x14 0x2E.

**Expected.** 'Visible' caption stays; BAD text never appears; then 'Correct' text

**References.**

* CTA-608-E C.16 p.75 - `NORMATIVE`
* CTA-608-E B.8.3 p.66 - `RECOMMENDED`

### P04 - EDM erases any style

*Starts 03:55.00, lasts 11 s, channels: CC1, CC3*

**Purpose.** EDM erases a displayed caption whatever style produced it; it stands alone with no preceding RCL/RDC (B.11.4).

**Test.** EDM after paint-on and after roll-up.

**Expected.** paint-on text vanishes at +3 s; roll-up text appears at +5 s and vanishes at +9 s

**References.**

* CTA-608-E C.16 p.75 - `NORMATIVE`
* CTA-608-E B.11.4 p.68 - `RECOMMENDED`

### P05 - More than four rows

*Starts 04:06.00, lasts 6 s, channels: CC1, CC3*

**Purpose.** The FCC requires four simultaneous rows; a fifth is assumed to be an error. Decoders should never discard data and should replace earlier rows with newer ones. The exact display is implementation-defined; this card documents what each renderer does.

**Test.** pop-on with five rows (error condition).

**Expected.** no crash or lost caption; as much text as possible, newer rows preferred over older (exact result varies)

**References.**

* CTA-608-E C.6 p.73 - `PREFERRED`
* CTA-608-E C.5 p.72 - `REGULATORY`

## Roll-up style

### R01 - Roll-up 3 rows, base row 15

*Starts 04:12.00, lasts 13 s, channels: CC1, CC3*

**Purpose.** Standard live-caption roll-up. Checks row depth, row discard order and (preferred) a smooth scroll lasting 0.20-0.433 s with characters visible during the scroll.

**Test.** RU3 + CR + PAC per row.

**Expected.** max 3 rows, scrolling up (0.20-0.433 s smooth scroll preferred) as lines arrive

**References.**

* CTA-608-E B.8.1 p.65 - `RECOMMENDED`
* CTA-608-E C.3 p.71-72 - `PREFERRED`

### R02 - Roll-up 4 rows, base row 15

*Starts 04:25.00, lasts 13 s, channels: CC1, CC3*

**Purpose.** Four rows is the FCC maximum simultaneous caption depth.

**Test.** RU4.

**Expected.** max 4 rows visible; the newest row is always on row 15 and the older rows are on rows 14, 13 and 12

**References.**

* CTA-608-E B.8.1 p.65 - `RECOMMENDED`
* CTA-608-E C.5 p.72 - `REGULATORY`

### R03 - Roll-up 2 rows, base row 15

*Starts 04:38.00, lasts 11 s, channels: CC1, CC3*

**Purpose.** Two-row roll-up.

**Test.** RU2.

**Expected.** max 2 rows visible

**References.**

* CTA-608-E B.8.1 p.65 - `RECOMMENDED`

### R04 - Roll-up with per-row indents

*Starts 04:49.00, lasts 13 s, channels: CC1, CC3*

**Purpose.** The indent of each rolled row comes from that row's PAC.

**Test.** PAC indent 0..16 on each new row.

**Expected.** each row indented 4 more columns than the previous

**References.**

* CTA-608-E B.8.1 p.65 - `RECOMMENDED`
* CTA-608-E C.7 p.73 - `REGULATORY/PREFERRED`

### R05 - Roll-up with per-row styles

*Starts 05:02.00, lasts 13 s, channels: CC1, CC3*

**Purpose.** Per-row attributes in roll-up come from each row's PAC.

**Test.** PAC color / italic / underline per row.

**Expected.** yellow underlined / white italics / magenta / white italics underlined

**References.**

* CTA-608-E B.8.1 p.65 - `RECOMMENDED`
* CTA-608-E F.1.1.5 Table 53 p.101 - `REGULATORY`

### R06 - Roll-up base row 5 (RU3)

*Starts 05:15.00, lasts 11 s, channels: CC1, CC3*

**Purpose.** Movable base row (a 1991 FCC addition; mid-screen base rows are not recognized by TeleCaption I/II).

**Test.** base row selected by PAC row 5.

**Expected.** text occupies rows 3-5 (upper part of the screen)

**References.**

* CTA-608-E B.5 p.63 - `RECOMMENDED`
* CTA-608-E F.1.1.5 Table 53 p.101 - `REGULATORY`

### R07 - PAC moves a displayed roll-up

*Starts 05:26.00, lasts 12 s, channels: CC1, CC3*

**Purpose.** Receiving a PAC for a different base row during roll-up moves the display immediately. (A PAC for the same base row only repositions the cursor.)

**Test.** PAC with a different base row during roll-up.

**Expected.** three rows at base 15, then the block jumps to base row 8 at +6 s and continues there

**References.**

* CTA-608-E C.7 p.73 - `REGULATORY`
* CTA-608-E B.8.1 p.65 - `RECOMMENDED`

### R07b - PAC moves a displayed roll-up by one row

*Starts 05:38.00, lasts 7 s, channels: CC1, CC3*

**Purpose.** A PAC for a different base row moves the displayed window at once. Moving by a single row makes the old and the new rows overlap, so a decoder that copies the rows one by one, or moves them in the wrong order, loses or duplicates a row. Card R07 moves the block by seven rows, where old and new rows do not overlap.

**Test.** RU3 at base row 10, PAC for row 9, then PAC for row 10.

**Expected.** three rows at base 10 (rows 8-10), then up one row to 7-9, then back to 8-10, each time as one block in order

**References.**

* CTA-608-E C.7 p.73 - `REGULATORY`
* CTA-608-E B.8.1 p.65 - `RECOMMENDED`

### R08 - Roll-up depth vs base-row conflict

*Starts 05:45.00, lasts 9 s, channels: CC1, CC3*

**Purpose.** A 3-row roll-up cannot fit above base row 2. The FCC lets decoders choose depth or base row; 608-E recommends depth so no text is lost. Documents the choice each renderer makes.

**Test.** RU3 then PAC for row 2 (error condition).

**Expected.** preferred: depth wins, all 3 rows kept (base moves to row 3); alternative: rows above row 1 lost

**References.**

* CTA-608-E C.4 p.72 - `PREFERRED`
* CTA-608-E B.5 p.63-64 - `RECOMMENDED`

### R09 - Default base row

*Starts 05:54.00, lasts 5 s, channels: CC1, CC3*

**Purpose.** With no PAC the roll-up base row defaults to row 15 and the cursor to column 1.

**Test.** RU3 then text with no PAC.

**Expected.** text appears on row 15 at column 1

**References.**

* CTA-608-E C.15 p.75 - `PREFERRED`

### R12a - Default base row after the only character was erased

*Starts 05:59.00, lasts 5 s, channels: CC1, CC3*

**Purpose.** C.15 gives row 15 as the base row of a roll-up unless a roll-up caption is displayed. A roll-up on base row 7 receives one character and a Backspace erases it, so nothing is displayed; a following roll-up command and text must start on row 15. A decoder that decides from the rows it has used, and not from what is on screen, goes on at row 7.

**Test.** RU3 on base row 7, one character, BS, RU2, text.

**Expected.** the text appears on row 15 (nothing is displayed any more, so the default base row applies), not on row 7

**References.**

* CTA-608-E C.15 p.75 - `PREFERRED`
* CTA-608-E B.3 p.62 - `RECOMMENDED`

### R12b - Roll-up resumed after Text Mode

*Starts 06:04.00, lasts 7 s, channels: CC1, CC3*

**Purpose.** Text Mode interrupts a displayed roll-up without erasing it (card D10). CTA-608-E does not say whether a roll-up command after it starts again on row 15 or goes on at the base row of the roll-up that is still displayed (C.15 says row 15 applies when no roll-up is displayed, and one is). The FCC rule does: when the reception of data is interrupted by the other data channel or Text Mode, the display resumes from the same cursor position if a roll-up command is received and no PAC moves the cursor. So the roll-up goes on at its base row (the old row moves up to row 7).

**Test.** RU3 on base row 8 with a character, RTD, text, RU3, CR, text.

**Expected.** the roll-up goes on at its base row: 'Resumed' is on row 8 and the old row on row 7

**References.**

* 47 CFR 15.119(f)(1)(ix) (2005) - `REGULATORY`

### R10 - Roll-up depth change RU3 to RU2

*Starts 06:11.00, lasts 13 s, channels: CC1, CC3*

**Purpose.** Reducing the depth mid-caption. CTA-608-E Annex C does not state the result. The FCC rule does: the window changes size at once, the display of the top row is turned off, and a row that is turned off is also erased from memory. A decoder that keeps all three rows after the final CR is wrong. The card cannot tell a decoder that trims at once from one that trims at the next CR, because the CR follows the depth change immediately.

**Test.** RU3 rows, then RU2 + CR.

**Expected.** final: two rows 'the caption has been' / 'displayed, like this.'

**References.**

* 47 CFR 15.119(f)(1)(iv) (2005) - `REGULATORY`

### R10b - Roll-up deeper than its base row allows

*Starts 06:24.00, lasts 8 s, channels: CC1, CC3*

**Purpose.** A roll-up of three rows cannot have its base row above row 3 (C.4). When RU3 arrives while a two-row roll-up with base row 2 is displayed, the preferred choice (card R08) is to keep the depth and move the base row down; the rows on screen go with it. A decoder that moves only the base row leaves X and Y where they were and shows a gap, or that drops the rows above row 1, loses one of them.

**Test.** RU2 on base row 2, then RU3.

**Expected.** rows X, Y on rows 1-2; at RU3 they move down to rows 2-3 (base row 3); CR and Z then give X, Y, Z on rows 1-3

**References.**

* CTA-608-E C.4 p.72 - `PREFERRED`
* CTA-608-E B.5 p.63-64 - `RECOMMENDED`

### R11 - Three CRs = two rolls

*Starts 06:32.00, lasts 7 s, channels: CC1, CC3*

**Purpose.** Redundant-pair handling: of three identical consecutive control pairs, the second is a redundant copy of the first, so three CRs yield two carriage returns.

**Test.** CR CR CR (three identical consecutive pairs) between two rows.

**Expected.** A is two rows above B (one blank row between)

**References.**

* CTA-608-E B.14 p.70 - `RECOMMENDED`
* CTA-608-E D.2 p.78 - `NORMATIVE/REGULATORY`

## Paint-on style and editing commands

### D01 - Paint-on: basic and mid-row

*Starts 06:39.00, lasts 11 s, channels: CC1, CC3*

**Purpose.** Paint-on writes directly to the display as bytes arrive (sent slowly here so the progression is visible).

**Test.** RDC, text painted as received.

**Expected.** characters appear progressively; 'paint-on' cyan, 'include' blue, 'mid-row' italic underlined

**References.**

* CTA-608-E B.7 p.64 - `RECOMMENDED`
* CTA-608-E B.8.2 p.65 - `RECOMMENDED`

### D02 - RDC leaves a roll-up in place

*Starts 06:50.00, lasts 9 s, channels: CC1, CC3*

**Purpose.** RDC selects paint-on and has no other effect: displayed roll-up captions are untouched and the four-row limit still applies.

**Test.** RDC while a roll-up is displayed.

**Expected.** roll-up rows stay; painted text appears on row 8 above them

**References.**

* CTA-608-E C.10 p.74 - `REGULATORY`
* CTA-608-E B.7 p.64 - `RECOMMENDED`

### D03 - RCL leaves a displayed roll-up alone

*Starts 06:59.00, lasts 11 s, channels: CC1, CC3*

**Purpose.** RCL has no effect on a displayed roll-up; the next data goes to non-displayed memory. The EOC flips memories and the roll-up moves to non-displayed memory.

**Test.** RCL + hidden load, then EOC.

**Expected.** roll-up stays; hidden text invisible until EOC at +6 s, when it replaces the roll-up

**References.**

* CTA-608-E C.10 p.74 - `REGULATORY`
* CTA-608-E C.11 p.74 - `REGULATORY`

### D04 - Backspace (BS)

*Starts 07:10.00, lasts 9 s, channels: CC1, CC3*

**Purpose.** BS erases the character to the left and moves the cursor back one column.

**Test.** BS 0x14 0x21 (a single BS; repeated-command handling is card D09).

**Expected.** final row: 'Backspace: Right' (a trailing '!' is typed, then erased by BS)

**References.**

* CTA-608-E B.12 p.69 - `RECOMMENDED`

### D05 - Delete to end of row (DER)

*Starts 07:19.00, lasts 9 s, channels: CC1, CC3*

**Purpose.** DER deletes from the cursor to the end of the row.

**Test.** DER at mid-row.

**Expected.** final row: 'DER keeps this part:' (REMOVE ME is erased at +5 s)

**References.**

* CTA-608-E B.3 p.62 - `RECOMMENDED`
* CTA-608-E C.14 p.75 - `NORMATIVE`

### D06 - DER at column 1 frees a row

*Starts 07:28.00, lasts 10 s, channels: CC1, CC3*

**Purpose.** DER at column 1 erases the row AND de-allocates its memory, the only way to send a fifth row without erasing the screen. 608-E states all decoders shall implement this.

**Test.** 4 rows painted, DER row A, paint a 5th row.

**Expected.** A is erased; B, C, D and E (five rows sent, four visible at a time) all remain

**References.**

* CTA-608-E C.5 p.72-73 - `REGULATORY`
* CTA-608-E B.3 p.62 - `RECOMMENDED`

### D10 - Text Mode data does not touch the caption

*Starts 07:38.00, lasts 6 s, channels: CC1, CC3*

**Purpose.** Resume Text Display starts Text Mode (7.4), whose characters, cursor, BS and DER belong to the text memory, not to the caption being displayed. A caption is displayed, then Text Mode text is sent and a PAC and a DER erase its row. The caption must be unchanged and the text must not appear on the caption display. A decoder that applies the DER (or writes the text) to the caption memory removes or alters the caption.

**Test.** pop-on caption, RTD, text, PAC, DER.

**Expected.** 'Caption stays on screen' on row 8 is displayed throughout and no text-mode row appears on the caption display

**References.**

* CTA-608-E 7.4 p.26-27 - `UNLABELED, 'shall'`
* CTA-608-E B.3 p.62 - `RECOMMENDED`

### D07 - Pop-on then paint-on

*Starts 07:44.00, lasts 9 s, channels: CC1, CC3*

**Purpose.** Paint-on adds to whatever is displayed.

**Test.** RDC does not erase a displayed pop-on.

**Expected.** row 13 pop-on text stays; row 14 painted below

**References.**

* CTA-608-E C.10 p.74 - `REGULATORY`

### D08 - Roll-up erases pop-on in both memories; EOC swaps roll-up

*Starts 07:53.00, lasts 16 s, channels: CC1, CC3*

**Purpose.** Roll-up commands must erase pop-on/paint-on data in EITHER memory. An EOC while roll-up is selected swaps the whole roll-up caption into non-displayed memory (screen goes blank, since B was erased) and a second EOC brings it back in the same row order.

**Test.** pop-on A shown + B hidden; RU2 at +4 s; EOC at +8 s; EOC again at +11 s.

**Expected.** 0-4s A | 4-8s roll-up only (A and hidden B erased) | 8-11s BLANK | 11s+ roll-up returns

**References.**

* CTA-608-E C.10 p.74 - `REGULATORY`
* CTA-608-E C.11 p.74 - `REGULATORY`

### D09 - Redundant control pairs vs repeated commands

*Starts 08:09.00, lasts 10 s, channels: CC1, CC3*

**Purpose.** A control code repeated in the very next frame is a redundant copy and must act once; the same code separated by a null frame is a new command. (10-A notes inserting a null can change interpretation of adjacent repeated codes.) Field 1 sends doubled pairs; field 2 sends single (B.14), so CC3 exercises the single-code path.

**Test.** BS BS (adjacent) vs BS, null, BS.

**Expected.** ABCDEF -> BS pair -> ABCDE -> G -> ABCDEG -> BS null BS -> ABCD -> H -> ABCDH

**References.**

* CTA-608-E D.2 p.78 - `NORMATIVE/REGULATORY`
* CEA-CEB-10-A 25.2.4 p.41 - `10A-RECOMMENDATION`

### D11 - RU after RCL keeps a displayed roll-up

*Starts 08:19.00, lasts 12 s, channels: CC1, CC3*

**Purpose.** RCL does not affect a displayed roll-up, so the displayed memory still holds a roll-up caption when the next RU arrives, and RU then erases only the non-displayed memory (where the pop-on text was loaded), as it does when the previous command was another RU. A decoder that goes by the last style selected treats the RU as a switch from pop-on and erases the roll-up rows on screen too. The final EOC swaps in the erased memory: if the hidden text shows up, RU did not erase it.

**Test.** roll-up shown, RCL + hidden load, RU2, CR, text, EOC.

**Expected.** rows 14-15 'Roll-up row 1/2' stay through RCL and RU2; at +6.5 s 'Row 3 after RU2' joins on row 15 and row 1 rolls off; EOC at +9 s blanks the screen (the hidden text was erased and never shows)

**References.**

* 47 CFR 15.119(f)(1)(x) (2005) - `REGULATORY`
* CTA-608-E C.10 p.74 - `REGULATORY`

## Signal, timing and channels

### S01 - Caption sync to video flash

*Starts 08:31.00, lasts 8 s, channels: CC1, CC3*

**Purpose.** Decoders shall act within one video frame of the code pair (C.12). Each white flash is exactly the picture carrying the first EOC. 10-A recommends total decode delay no more than two frames.

**Test.** first EOC lands on the flash picture; 6 flashes 1 s apart.

**Expected.** 'NOW n' appears on the flash picture or the next one (within one NTSC frame)

**References.**

* CTA-608-E C.12 p.74-75 - `REGULATORY`
* CTA-608-E B.11.2 p.68 - `RECOMMENDED`
* CEA-CEB-10-A 17.2.3 p.33 - `10A-RECOMMENDATION`

*720p59 (16:9) differs:* **Expected.** 'NOW n' (CC1) appears on the flash picture or the next one; CC3 one picture later (<= 2 pictures = 1 NTSC frame) **Purpose.** Decoders shall act within one video frame of the code pair (C.12); at 59.94 fps a line-21 frame is two pictures. Each white flash is exactly the picture carrying the first EOC of the CC1 pair (CC3's pair rides the next picture). 10-A recommends total decode delay no more than two frames (four pictures).

*480i59 (4:3) differs:* **Expected.** 'NOW n' appears on the flash picture or the next one (<= 1 frame); CC1 and CC3 are in the same picture **Purpose.** Decoders shall act within one video frame of the code pair (C.12). The picture is an interlaced frame carrying both field pairs, and each white flash is exactly the frame carrying the first EOC of CC1 and CC3. 10-A recommends total decode delay no more than two frames.

### S02 - Caption persists on valid nulls

*Starts 08:39.00, lasts 22 s, channels: CC1, CC3*

**Purpose.** Nulls are valid caption data and mean 'hold'. A decoder implementing automatic erasure must wait at least 16 s (608-E). 10-A notes this contrasts with loss of waveform, which erases (card S03).

**Test.** caption shown, then 20 s of valid null pairs.

**Expected.** caption must stay for at least 16 s (erase at +20 s by explicit EDM)

**References.**

* CTA-608-E C.9 p.74 - `PREFERRED`
* CTA-608-E D.4 p.78-79 - `INFORMATIVE`
* CEA-CEB-10-A 25.2.1 p.39-40 - `10A-RECOMMENDATION`
* CEA-CEB-10-A 31 p.51 - `10A-RECOMMENDATION (708 only)`

### S03 - Loss of data erases captions; recovery

*Starts 09:01.00, lasts 14 s, channels: CC1, CC3*

**Purpose.** 608-E C.21: after 45 consecutive frames without valid data a decoder shall disable display and erase memory; on resumption it enables after 12-18 valid frames and displays the data received while counting. 10-A clarifies cc_valid=0 means 'no waveform' (decoder erases) as distinct from nulls (hold).

**Test.** cc_valid=0 for 3 s (no waveform), then a new caption.

**Expected.** A shown 0-3 s; erased after 45 frames (about 1.5 s) of no data; B appears at +8 s; A never returns

**References.**

* CTA-608-E C.21 p.76-77 - `REGULATORY`
* CEA-CEB-10-A 25.2.1 p.39-40 - `10A-RECOMMENDATION`
* CEA-CEB-10-A 20.2.4 p.35 - `10A-RECOMMENDATION`

### S04 - Field 2 loss only

*Starts 09:15.00, lasts 12 s, channels: CC1, CC3*

**Purpose.** Each field is evaluated independently; field 1 must remain valid whenever field 2 carries data (D.7).

**Test.** cc_valid=0 on field 2 for 3 s; field 1 continues.

**Expected.** CC1 caption stays; CC3 caption erased after 45 frames (check CC3 if your renderer offers it)

**References.**

* CTA-608-E C.21 p.76-77 - `REGULATORY`
* CTA-608-E D.7 p.79 - `REGULATORY/INFORMATIVE`
* CEA-CEB-10-A 20.2.4 p.35 - `10A-RECOMMENDATION`

### S05 - Invalid (even) parity data

*Starts 09:27.00, lasts 12 s, channels: CC1, CC3*

**Purpose.** Data bytes failing odd parity count as 'no valid data' toward the 45-frame disable rule.

**Test.** 60 frames of zero-filled even-parity data on the waveform.

**Expected.** caption erased like a loss of valid data; later caption displays normally

**References.**

* CTA-608-E C.21 p.76-77 - `REGULATORY`
* CEA-CEB-10-A A.1.1 p.52 - `INFORMATIVE`

### S07 - Display enabled after 12-18 valid frames

*Starts 09:39.00, lasts 9 s, channels: CC1, CC3*

**Purpose.** 608-E C.21: after the display was disabled by a loss of data it is not enabled until n consecutive valid frames have been received, n between 12 and 18 (0.40 to 0.60 s); the data of those frames is kept and displayed immediately after the nth. Caption B (a pop-on of one word) is complete 9 frames after the data returns, before the display is enabled again, so it must not be shown at its EOC but once the display is enabled. A decoder that shows it at its EOC does not hold the display disabled.

**Test.** cc_valid=0 for 3 s, then a short caption loaded at once.

**Expected.** A shown 0-3 s and erased after 45 frames; B is loaded 0.3 s after the data returns but appears only 0.40-0.60 s after it (12 to 18 frames), not before

**References.**

* CTA-608-E C.21 p.76-77 - `REGULATORY`
* CEA-CEB-10-A 25.2.1 p.39-40 - `10A-RECOMMENDATION`
* CEA-CEB-10-A 20.2.4 p.35 - `10A-RECOMMENDATION`

### S08 - A valid pair resets the count of frames without data

*Starts 09:48.00, lasts 9 s, channels: CC1, CC3*

**Purpose.** 608-E C.21: the display is disabled after 45 consecutive frames in which no data are detected; a frame in which both bytes have odd parity resets the count. Two runs of 44 frames, each ended by one valid pair, never reach 45, so the caption must stay. A decoder that counts all the frames without data, or does not reset on a valid frame, erases it too early. The third run of 45 frames erases it as in card S03.

**Test.** 44 frames without data, one valid pair, 44 frames, one valid pair, 45 frames.

**Expected.** caption A stays through the two runs of 44 frames; it is erased 45 frames into the third run (about 1.5 s after it starts)

**References.**

* CTA-608-E C.21 p.76-77 - `REGULATORY`
* CEA-CEB-10-A 25.2.1 p.39-40 - `10A-RECOMMENDATION`
* CEA-CEB-10-A 20.2.4 p.35 - `10A-RECOMMENDATION`

### S06 - A zero pair in the middle of a row

*Starts 09:57.00, lasts 5 s, channels: CC1, CC3*

**Purpose.** A pair whose bytes fail the odd parity check (here 0x00 0x00 with even parity, as some muxers pad) is not valid data (C.21). A single one must not cost the row: the characters before and after it are one row of text. The standard counts such pairs only toward the 45 frames that disable the display (card S05) and does not say what happens to the channel selection, so this card records whether the text that follows is still taken for the same channel.

**Test.** paint-on 'Before', one zero-filled even-parity pair, 'After'.

**Expected.** row 8 reads 'BeforeAfter': the bad pair is not data and the text around it is kept

**References.**

* CTA-608-E C.21 p.76-77 - `REGULATORY`
* CEA-CEB-10-A A.1.1 p.52 - `INFORMATIVE`
* 608-E C.21 does not say which channel the data after an invalid pair belongs to - `UNSPECIFIED`

### H01 - Channel isolation CC1 / CC2 / CC3 / CC4

*Starts 10:02.00, lasts 11 s, channels: CC1-CC4*

**Purpose.** Four independent caption services. Field 2 uses 0x15/0x1D in miscellaneous control codes (B.11.6). CC2 and CC4 deliver their test line inside their regular 2-second label refresh. 10-A recommends decoders let the viewer select CC1-CC4 even without a caption_service_descriptor (build with --no-caption-descriptor for that variant).

**Test.** field 1 ch 1/2, field 2 ch 1/2 (field 2 uses 0x15/0x1D).

**Expected.** each service shows only its own line: CC1 row 4, CC2 row 6, CC3 row 9, CC4 row 11 (plus its 'Rendering on' label)

**References.**

* CTA-608-E B.11.6 p.69 - `REGULATORY`
* CTA-608-E C.18 p.76 - `INFORMATIVE`
* CEA-CEB-10-A 23.2.2 p.37 - `10A-RECOMMENDATION`

### H02 - A pair for another channel between two copies

*Starts 10:13.00, lasts 7 s, channels: CC1, CC3*

**Purpose.** A control code is sent twice in successive frames (D.2) and the second copy is redundant. Field 1 carries two channels (CC1 and CC2, or CC3 and CC4 on field 2), so a pair for the other channel can sit between the two EOCs of a caption: the two EOCs are then not in successive frames, and this card reads them as two commands (the standard is silent on this case). One caption is displayed and another is loaded off-screen; the EOC, an erase of the other channel and a second EOC then flip the memories twice, which leaves the caption that was displayed on screen. A decoder that forgets only on a pair of its own channel takes the second EOC for a copy and ends on the other caption.

**Test.** EOC, a pair for the other channel of the field, EOC.

**Expected.** the caption ends as 'Caption ONE: two flips'; 'Caption TWO: copy ignored' means the decoder took the second EOC for a copy

**References.**

* CTA-608-E D.2 p.78 - `NORMATIVE/REGULATORY`
* CTA-608-E B.14 p.70 - `RECOMMENDED`
* 608-E D.2 / B.14 do not say what a pair for another channel between two copies means - `UNSPECIFIED`

## Detailed: edge columns

### E01 - Left edge: first cells of a row

*Starts 10:20.00, lasts 8 s, channels: CC1, CC3*

**Purpose.** The first cells of a row. A mid-row code and a transparent space each occupy column 1 like a character, so the text that follows starts in column 2 (a decoder that does not count them puts it in column 1 or lets the next character overwrite them). Indent 0 is a PAC of its own (0x50), here followed by a Tab Offset. A BS that leaves column 2 for column 1 erases the character there and the next character takes its place. The same four rows run in pop-on (E01), paint-on (E05) and roll-up (E09) style, because the cursor and the row allocation are handled by different code in each.

**Test.** pop-on; rows 3, 5, 7, 9.

**Expected.** r3: red space, then red AB | r5: a gap, then AB | r7: AB at columns 2-3 | r9: B alone in column 1

**References.**

* CTA-608-E C.7 p.73 - `REGULATORY/PREFERRED`
* CTA-608-E B.12 p.69 - `RECOMMENDED`
* CTA-608-E F.1.1.3 p.99 - `REGULATORY`

### E02 - Tabs and indents up to column 32

*Starts 10:28.00, lasts 8 s, channels: CC1, CC3*

**Purpose.** PAC indents and Tab Offsets that end at or past column 32. Indent 4 + TO3 reaches column 8; indent 28 + TO3 reaches column 31, so two characters still fit; indent 28 + TO3 + TO1 asks for column 33, which the cursor never reaches, so the character goes in column 32. TO1 followed by TO3 (two different Tab Offsets in a row, not a repeated one) adds up to column 5. A decoder that wraps, drops the character or loses the second tab fails.

**Test.** pop-on; rows 3, 5, 7, 9.

**Expected.** r3: A in column 8 | r5: AB in columns 31-32 | r7: A in column 32 | r9: A in column 5

**References.**

* CTA-608-E C.13 p.75 - `REGULATORY/NORMATIVE`
* CTA-608-E B.4 p.62 - `RECOMMENDED`
* CTA-608-E C.7 p.73 - `REGULATORY/PREFERRED`

### E03 - Right edge: codes in columns 31 and 32

*Starts 10:36.00, lasts 8 s, channels: CC1, CC3*

**Purpose.** The last two cells of a row. A mid-row code in column 31 leaves one cell for the text. When the code lands in column 32 the cursor cannot move on, so the next character overwrites it (the attributes of that cell are not specified, only the character is checked). A transparent space in column 32 is a cell like any other. A special character in column 32 is replaced by the next character, because the cursor stays in column 32 (C.13). A decoder that counts column 33, wraps or loses the text before the margin fails.

**Test.** pop-on; rows 3, 5, 7, 9.

**Expected.** r3: red space (31), red X (32) | r5: X in column 32 | r7: a gap in column 32 | r9: Z in column 32, no (R)

**References.**

* CTA-608-E C.13 p.75 - `REGULATORY/NORMATIVE`
* CTA-608-E C.7 p.73 - `REGULATORY/PREFERRED`
* CTA-608-E F.1.1.3 p.99 - `REGULATORY`

### E04 - Right edge: extended characters

*Starts 10:44.00, lasts 8 s, channels: CC1, CC3*

**Purpose.** Extended characters, which a provider sends after a fallback character and which carry an automatic backspace (6.4.2), at the right margin. At column 30 or 31 the extended character replaces the fallback and the cursor ends one column further on, so a following character goes in column 31 or 32. A BS after an extended character in column 31 erases it. Row 3 puts the fallback in column 32, where the automatic backspace is ambiguous (the standard says a BS in column 32 moves to column 31, and reads either way for the pair), so that row is displayed but not checked.

**Test.** pop-on; rows 3, 5, 7, 9.

**Expected.** r3: Á in column 30 | r5: Á in 31, Z in 32 | r7: not checked (Á in column 31 or 32) | r9: Z in column 31

**References.**

* CTA-608-E 6.4.2 p.18 - `OPTIONAL`
* CTA-608-E C.13 p.75 - `REGULATORY/NORMATIVE`
* CTA-608-E B.12 p.69 - `RECOMMENDED`

### E05 - Left edge in paint-on

*Starts 10:52.00, lasts 8 s, channels: CC1, CC3*

**Purpose.** The first cells of a row. A mid-row code and a transparent space each occupy column 1 like a character, so the text that follows starts in column 2 (a decoder that does not count them puts it in column 1 or lets the next character overwrite them). Indent 0 is a PAC of its own (0x50), here followed by a Tab Offset. A BS that leaves column 2 for column 1 erases the character there and the next character takes its place. This is card E01 in paint-on style.

**Test.** paint-on; rows 3, 5, 7, 9.

**Expected.** r3: red space, then red AB | r5: a gap, then AB | r7: AB at columns 2-3 | r9: B alone in column 1

**References.**

* CTA-608-E C.7 p.73 - `REGULATORY/PREFERRED`
* CTA-608-E B.12 p.69 - `RECOMMENDED`
* CTA-608-E F.1.1.3 p.99 - `REGULATORY`

### E06 - Tabs and indents in paint-on

*Starts 11:00.00, lasts 8 s, channels: CC1, CC3*

**Purpose.** PAC indents and Tab Offsets that end at or past column 32. Indent 4 + TO3 reaches column 8; indent 28 + TO3 reaches column 31, so two characters still fit; indent 28 + TO3 + TO1 asks for column 33, which the cursor never reaches, so the character goes in column 32. TO1 followed by TO3 (two different Tab Offsets in a row, not a repeated one) adds up to column 5. A decoder that wraps, drops the character or loses the second tab fails. This is card E02 in paint-on style.

**Test.** paint-on; rows 3, 5, 7, 9.

**Expected.** r3: A in column 8 | r5: AB in columns 31-32 | r7: A in column 32 | r9: A in column 5

**References.**

* CTA-608-E C.13 p.75 - `REGULATORY/NORMATIVE`
* CTA-608-E B.4 p.62 - `RECOMMENDED`
* CTA-608-E C.7 p.73 - `REGULATORY/PREFERRED`

### E07 - Right edge in paint-on

*Starts 11:08.00, lasts 8 s, channels: CC1, CC3*

**Purpose.** The last two cells of a row. A mid-row code in column 31 leaves one cell for the text. When the code lands in column 32 the cursor cannot move on, so the next character overwrites it (the attributes of that cell are not specified, only the character is checked). A transparent space in column 32 is a cell like any other. A special character in column 32 is replaced by the next character, because the cursor stays in column 32 (C.13). A decoder that counts column 33, wraps or loses the text before the margin fails. This is card E03 in paint-on style.

**Test.** paint-on; rows 3, 5, 7, 9.

**Expected.** r3: red space (31), red X (32) | r5: X in column 32 | r7: a gap in column 32 | r9: Z in column 32, no (R)

**References.**

* CTA-608-E C.13 p.75 - `REGULATORY/NORMATIVE`
* CTA-608-E C.7 p.73 - `REGULATORY/PREFERRED`
* CTA-608-E F.1.1.3 p.99 - `REGULATORY`

### E08 - Extended characters at the right edge in paint-on

*Starts 11:16.00, lasts 8 s, channels: CC1, CC3*

**Purpose.** Extended characters, which a provider sends after a fallback character and which carry an automatic backspace (6.4.2), at the right margin. At column 30 or 31 the extended character replaces the fallback and the cursor ends one column further on, so a following character goes in column 31 or 32. A BS after an extended character in column 31 erases it. Row 3 puts the fallback in column 32, where the automatic backspace is ambiguous (the standard says a BS in column 32 moves to column 31, and reads either way for the pair), so that row is displayed but not checked. This is card E04 in paint-on style.

**Test.** paint-on; rows 3, 5, 7, 9.

**Expected.** r3: Á in column 30 | r5: Á in 31, Z in 32 | r7: not checked (Á in column 31 or 32) | r9: Z in column 31

**References.**

* CTA-608-E 6.4.2 p.18 - `OPTIONAL`
* CTA-608-E C.13 p.75 - `REGULATORY/NORMATIVE`
* CTA-608-E B.12 p.69 - `RECOMMENDED`

### E09 - Left edge in roll-up

*Starts 11:24.00, lasts 8 s, channels: CC1, CC3*

**Purpose.** The first cells of a row. A mid-row code and a transparent space each occupy column 1 like a character, so the text that follows starts in column 2 (a decoder that does not count them puts it in column 1 or lets the next character overwrite them). Indent 0 is a PAC of its own (0x50), here followed by a Tab Offset. A BS that leaves column 2 for column 1 erases the character there and the next character takes its place. This is card E01 in roll-up style.

**Test.** roll-up (RU4); rows 12, 13, 14, 15.

**Expected.** r12: red space, then red AB | r13: a gap, then AB | r14: AB at columns 2-3 | r15: B alone in column 1

**References.**

* CTA-608-E C.7 p.73 - `REGULATORY/PREFERRED`
* CTA-608-E B.12 p.69 - `RECOMMENDED`
* CTA-608-E F.1.1.3 p.99 - `REGULATORY`

### E10 - Right edge in roll-up

*Starts 11:32.00, lasts 8 s, channels: CC1, CC3*

**Purpose.** The last two cells of a row. A mid-row code in column 31 leaves one cell for the text. When the code lands in column 32 the cursor cannot move on, so the next character overwrites it (the attributes of that cell are not specified, only the character is checked). A transparent space in column 32 is a cell like any other. A special character in column 32 is replaced by the next character, because the cursor stays in column 32 (C.13). A decoder that counts column 33, wraps or loses the text before the margin fails. This is card E03 in roll-up style.

**Test.** roll-up (RU4); rows 12, 13, 14, 15.

**Expected.** r12: red space (31), red X (32) | r13: X in column 32 | r14: a gap in column 32 | r15: Z in column 32, no (R)

**References.**

* CTA-608-E C.13 p.75 - `REGULATORY/NORMATIVE`
* CTA-608-E C.7 p.73 - `REGULATORY/PREFERRED`
* CTA-608-E F.1.1.3 p.99 - `REGULATORY`

### E11 - Background and foreground codes at column 1

*Starts 11:40.00, lasts 8 s, channels: CC1, CC3*

**Purpose.** Background and foreground attribute codes at the start of a row. Each is preceded by a standard space, and the code backs up over it, so the code occupies column 1 (6.2). Two codes in a row occupy columns 1 and 2. A decoder that does not take the backspace puts the first character one column to the right.

**Test.** pop-on; rows 3, 5, 7, 9.

**Expected.** r3: red box from column 1 | r5: semi-transparent red | r7: black AB | r9: red, blue, then A on blue

**References.**

* CTA-608-E 6.2 p.16 - `OPTIONAL`
* CTA-608-E C.7 p.73 - `REGULATORY/PREFERRED`

### E12 - A row filled with mid-row codes

*Starts 11:48.00, lasts 8 s, channels: CC1, CC3*

**Purpose.** A row filled to column 32 with mid-row codes: sixteen codes and sixteen letters fill all 32 cells, each code being a cell. A 33rd character overwrites column 32 and keeps the attribute in force (green). Row 3 checks that a color mid-row code clears italics and underline that a previous code set (FCC 15.119(h)(1)).

**Test.** pop-on; rows 3, 5, 7.

**Expected.** r3: 16 red/green mid-row spaces with a-p | r5: same, green Z in column 32 | r7: italic underlined ABCD, white EFGH

**References.**

* CTA-608-E F.1.1.3 p.99 - `REGULATORY`
* CTA-608-E C.13 p.75 - `REGULATORY/NORMATIVE`
* 47 CFR 15.119(h)(1) (2005) - `REGULATORY`

## Detailed: commands in each caption style

### T01 - Commands while captions are shown: paint-on

*Starts 11:56.00, lasts 14.3 s, channels: CC1, CC3*

**Purpose.** Each transition sets up one caption style with known text, sends the commands named, and looks at the screen before and after. What a command does depends on the style that is displayed and on what is loaded (pop-on loads into a memory that is not displayed; paint-on and roll-up write to the displayed one; an EOC swaps the two; RU erases both). A decoder that applies a command to the wrong memory, or by the style that was selected last instead of by what is displayed, shows the wrong rows. The three transitions are independent: each starts with EDM, ENM and the style's own command. T01.1 (+0.3 s, RCL, load, EOC, EOC): RCL leaves the painted caption; the load is hidden; the first EOC shows it and the second brings the painted text back. T01.2 (+4.9 s, RU2): RU2 erases the painted rows at once. T01.3 (+9.5 s, ENM, EOC): ENM does not touch the displayed memory; the EOC after it shows the erased one.

**Test.** three transitions of 4.6 s each.

**Expected.** T01.1 (+0.3 s) RCL load hidden, EOC shows NEW, EOC restores paint | T01.2 (+4.9 s) RU2 erases the paint, NEW on row 15 | T01.3 (+9.5 s) ENM keeps the display, EOC blanks it

**References.**

* CTA-608-E C.10 p.74 - `REGULATORY`
* CTA-608-E C.5 p.72 - `REGULATORY`
* CTA-608-E B.8.3 p.65 - `RECOMMENDED`
* 47 CFR 15.119(f)(1)(x) (2005) - `REGULATORY`

### T02 - Commands while captions are shown: paint-on

*Starts 12:10.30, lasts 14.3 s, channels: CC1, CC3*

**Purpose.** Each transition sets up one caption style with known text, sends the commands named, and looks at the screen before and after. What a command does depends on the style that is displayed and on what is loaded (pop-on loads into a memory that is not displayed; paint-on and roll-up write to the displayed one; an EOC swaps the two; RU erases both). A decoder that applies a command to the wrong memory, or by the style that was selected last instead of by what is displayed, shows the wrong rows. The three transitions are independent: each starts with EDM, ENM and the style's own command. T02.1 (+0.3 s, PAC, DER at column 1): in paint-on, DER edits the displayed row. T02.2 (+4.9 s, PAC, TO3, BS): in paint-on, BS erases the displayed character. T02.3 (+9.5 s, CR, then text): a CR does nothing in paint-on: the next character follows the text.

**Test.** three transitions of 4.6 s each.

**Expected.** T02.1 (+0.3 s) DER row 8, row 9 stays | T02.2 (+4.9 s) BS: row 9 reads 'PAINT ' | T02.3 (+9.5 s) CR ignored: PAINT BX

**References.**

* CTA-608-E C.10 p.74 - `REGULATORY`
* CTA-608-E C.5 p.72 - `REGULATORY`
* CTA-608-E B.8.3 p.65 - `RECOMMENDED`
* 47 CFR 15.119(f)(1)(x) (2005) - `REGULATORY`

### T03 - Commands while captions are shown: paint-on, roll-up

*Starts 12:24.60, lasts 14.3 s, channels: CC1, CC3*

**Purpose.** Each transition sets up one caption style with known text, sends the commands named, and looks at the screen before and after. What a command does depends on the style that is displayed and on what is loaded (pop-on loads into a memory that is not displayed; paint-on and roll-up write to the displayed one; an EOC swaps the two; RU erases both). A decoder that applies a command to the wrong memory, or by the style that was selected last instead of by what is displayed, shows the wrong rows. The three transitions are independent: each starts with EDM, ENM and the style's own command. T03.1 (+0.3 s, PAC, transparent space on an empty row): a gap painted on an empty row changes nothing else. T03.2 (+4.9 s, RDC, gap on an empty row, RU3, CR, text): a transparent space on an empty paint-on row carries no text, so the RU after it keeps the displayed roll-up (the standard does not say whether a gap without text is a paint-on caption; this card reads it as not, UNSPECIFIED). T03.3 (+9.5 s, RCL, load, ENM, EOC): the roll-up stays while a caption is loaded and erased; the EOC then shows the (erased) loading memory.

**Test.** three transitions of 4.6 s each.

**Expected.** T03.1 (+0.3 s) gap on row 11, rest unchanged | T03.2 (+4.9 s) gap on row 11, RU3 keeps the roll-up (THREE joins) | T03.3 (+9.5 s) load, ENM, EOC: roll-up stays, then blank

**References.**

* CTA-608-E C.10 p.74 - `REGULATORY`
* CTA-608-E C.5 p.72 - `REGULATORY`
* CTA-608-E B.8.3 p.65 - `RECOMMENDED`
* 47 CFR 15.119(f)(1)(x) (2005) - `REGULATORY`

### T04 - Commands while captions are shown: pop-on with a loaded caption, roll-up

*Starts 12:38.90, lasts 14.3 s, channels: CC1, CC3*

**Purpose.** Each transition sets up one caption style with known text, sends the commands named, and looks at the screen before and after. What a command does depends on the style that is displayed and on what is loaded (pop-on loads into a memory that is not displayed; paint-on and roll-up write to the displayed one; an EOC swaps the two; RU erases both). A decoder that applies a command to the wrong memory, or by the style that was selected last instead of by what is displayed, shows the wrong rows. The three transitions are independent: each starts with EDM, ENM and the style's own command. T04.1 (+0.3 s, BS): in roll-up, BS erases the last character of the base row. T04.2 (+4.9 s, PAC (same base row), DER, text): a PAC for the same base row only moves the cursor; DER deletes from it and the next character follows. T04.3 (+9.5 s, PAC, DER on the loaded row, EOC): DER edits the loading memory, not the display; the EOC shows the erased row.

**Test.** three transitions of 4.6 s each.

**Expected.** T04.1 (+0.3 s) BS: ROLL TW | T04.2 (+4.9 s) DER from col 5: ROLL, then ROLLX | T04.3 (+9.5 s) DER on the loaded row, EOC blanks

**References.**

* CTA-608-E C.10 p.74 - `REGULATORY`
* CTA-608-E C.5 p.72 - `REGULATORY`
* CTA-608-E B.8.3 p.65 - `RECOMMENDED`
* 47 CFR 15.119(f)(1)(x) (2005) - `REGULATORY`

### T05 - Commands while captions are shown: pop-on with a loaded caption

*Starts 12:53.20, lasts 14.3 s, channels: CC1, CC3*

**Purpose.** Each transition sets up one caption style with known text, sends the commands named, and looks at the screen before and after. What a command does depends on the style that is displayed and on what is loaded (pop-on loads into a memory that is not displayed; paint-on and roll-up write to the displayed one; an EOC swaps the two; RU erases both). A decoder that applies a command to the wrong memory, or by the style that was selected last instead of by what is displayed, shows the wrong rows. The three transitions are independent: each starts with EDM, ENM and the style's own command. T05.1 (+0.3 s, BS in the loaded row, EOC): BS edits the loading memory, not the display. T05.2 (+4.9 s, EDM, EOC): EDM erases the display only: the loaded caption survives and shows at the EOC. T05.3 (+9.5 s, RDC, text, EOC): paint-on writes to the displayed memory, so the EOC takes the painted text away and shows the loaded caption.

**Test.** three transitions of 4.6 s each.

**Expected.** T05.1 (+0.3 s) BS on the loaded row, EOC shows NEX | T05.2 (+4.9 s) EDM blanks, EOC shows NEXT | T05.3 (+9.5 s) RDC adds NEW, EOC shows NEXT only

**References.**

* CTA-608-E C.10 p.74 - `REGULATORY`
* CTA-608-E C.5 p.72 - `REGULATORY`
* CTA-608-E B.8.3 p.65 - `RECOMMENDED`
* 47 CFR 15.119(f)(1)(x) (2005) - `REGULATORY`

### T06 - Commands while captions are shown: pop-on with a loaded caption

*Starts 13:07.50, lasts 14.3 s, channels: CC1, CC3*

**Purpose.** Each transition sets up one caption style with known text, sends the commands named, and looks at the screen before and after. What a command does depends on the style that is displayed and on what is loaded (pop-on loads into a memory that is not displayed; paint-on and roll-up write to the displayed one; an EOC swaps the two; RU erases both). A decoder that applies a command to the wrong memory, or by the style that was selected last instead of by what is displayed, shows the wrong rows. The three transitions are independent: each starts with EDM, ENM and the style's own command. T06.1 (+0.3 s, RU2, RCL, EOC): RU2 erases both memories: the loaded caption never shows. T06.2 (+4.9 s, EOC, EOC): EOC swaps and erases nothing: the second one brings the first caption back. T06.3 (+9.5 s, CR, text, EOC): a CR does nothing while a pop-on caption is loaded: the next character follows the text.

**Test.** three transitions of 4.6 s each.

**Expected.** T06.1 (+0.3 s) RU2 blanks, RCL+EOC blank | T06.2 (+4.9 s) EOC shows NEXT, EOC restores POP-ON | T06.3 (+9.5 s) CR ignored: NEXTX at the EOC

**References.**

* CTA-608-E C.10 p.74 - `REGULATORY`
* CTA-608-E C.5 p.72 - `REGULATORY`
* CTA-608-E B.8.3 p.65 - `RECOMMENDED`
* 47 CFR 15.119(f)(1)(x) (2005) - `REGULATORY`

## Detailed: loss of data and what is loaded

### L01 - Loss of data erases a caption that is loaded but not shown

*Starts 13:21.80, lasts 9.5 s, channels: CC1, CC3*

**Purpose.** C.21 erases the memory when the display is disabled, and both memories are meant: a caption that was loaded before the loss and flipped in after the recovery would show text that belongs to a time the decoder no longer has. The EOC at +5 s must show a blank screen. The caption after it must show alone.

**Test.** pop-on shown, second one loaded; 50 frames of cc_valid=0; EOC; new caption.

**Expected.** DISPLAYED to +3.5 s, then blank; the EOC at +5 s shows nothing (PENDING was erased too); AFTER at +7 s alone

**References.**

* CTA-608-E C.21 p.76-77 - `REGULATORY`
* CEA-CEB-10-A 25.2.1 p.39-40 - `10A-RECOMMENDATION`
* CEA-CEB-10-A 20.2.4 p.35 - `10A-RECOMMENDATION`

### L02 - Loss of data while a roll-up is displayed

*Starts 13:31.30, lasts 9.5 s, channels: CC1, CC3*

**Purpose.** After the loss the roll-up memory is erased. When the roll-up resumes and scrolls, the rows that scroll up are the new ones: a decoder that kept the old rows (it erased only the picture, or only the displayed copy) shows ROLL TWO on row 14 under the new text.

**Test.** RU3 with two rows; 50 frames of cc_valid=0; RU3, CR and text; a second CR and text.

**Expected.** ROLL ONE/TWO to +3.5 s, then blank; then NEW alone on row 15, then NEW and NEWER (ROLL TWO never returns)

**References.**

* CTA-608-E C.21 p.76-77 - `REGULATORY`
* CEA-CEB-10-A 25.2.1 p.39-40 - `10A-RECOMMENDATION`
* CEA-CEB-10-A 20.2.4 p.35 - `10A-RECOMMENDATION`

### L03 - Loss of data while text is painted on

*Starts 13:40.80, lasts 9 s, channels: CC1, CC3*

**Purpose.** The displayed memory is erased after the loss whatever style wrote it. The painted row must not come back when paint-on resumes on another row.

**Test.** paint-on row; 50 frames of cc_valid=0; RDC and a new row.

**Expected.** PAINT ONE to +3.5 s, then blank; after the recovery AFTER alone on row 10

**References.**

* CTA-608-E C.21 p.76-77 - `REGULATORY`
* CEA-CEB-10-A 25.2.1 p.39-40 - `10A-RECOMMENDATION`
* CEA-CEB-10-A 20.2.4 p.35 - `10A-RECOMMENDATION`

### L04 - Loss of data while a caption flashes

*Starts 13:49.80, lasts 11 s, channels: CC1, CC3*

**Purpose.** A flashing caption that is shown after a recovery has to flash like one that was never interrupted: from the moment it is displayed, at the same rate, for as long as it stays. The model checks only the attribute; the flash itself is to be looked at.

**Test.** flashing pop-on caption; 50 frames of cc_valid=0; a flashing caption again.

**Expected.** FLASHING flashes from +1 s; blank from +4.5 s; FLASH AGAIN flashes from +7 s like the first (rate unspecified)

**References.**

* CTA-608-E C.19 p.76 - `OPTIONAL`
* CTA-608-E F.1.1.4 Table 52 p.99 - `REGULATORY`
* CTA-608-E C.21 p.76-77 - `REGULATORY`

### L05 - A second loss before the display is enabled again

*Starts 14:00.80, lasts 8 s, channels: CC1, CC3*

**Purpose.** C.21 enables the display again after 12 to 18 consecutive valid frames. Eleven valid frames, ten without data and then valid data again make eleven plus the new ones in total, but only the new ones are consecutive: the screen has to stay blank for 12 frames after the second loss. A decoder that counts all valid frames, or does not restart the count when data stops, shows AB too early. The caption is sent in the first eleven frames and is kept, as C.21 says of the data received while counting.

**Test.** loss; 11 valid frames with a caption; 10 frames lost; valid again.

**Expected.** BEFORE erased at +3.5 s; blank until 12-18 frames after the second loss (about +4.7 s); AB shows by +5.4 s

**References.**

* CTA-608-E C.21 p.76-77 - `REGULATORY`
* CEA-CEB-10-A 25.2.1 p.39-40 - `10A-RECOMMENDATION`
* CEA-CEB-10-A 20.2.4 p.35 - `10A-RECOMMENDATION`

### L06 - A loss of 44 frames keeps what is loaded

*Starts 14:08.80, lasts 8 s, channels: CC1, CC3*

**Purpose.** Card S08 shows that the displayed caption survives two runs of 44 frames. The loaded caption must survive them too: neither run reaches 45, so no memory is erased and the EOC shows the loaded caption. A decoder that clears the loading memory on any gap in the data fails here and not in S08.

**Test.** pop-on shown, second caption loaded; 44 frames of cc_valid=0, one valid frame, 44 more, one valid frame; EOC.

**Expected.** DISPLAYED stays through the two runs; the EOC at +5.2 s shows PENDING (nothing was erased)

**References.**

* CTA-608-E C.21 p.76-77 - `REGULATORY`
* CEA-CEB-10-A 25.2.1 p.39-40 - `10A-RECOMMENDATION`
* CEA-CEB-10-A 20.2.4 p.35 - `10A-RECOMMENDATION`

## Signal, timing and channels

### Z99 - End of test

*Starts 14:16.80, lasts 5 s, channels: CC1, CC3*

**Purpose.** Marks the end of the stream and clears the screen.

**Test.** end of stream.

**Expected.** centered end message, then blank

