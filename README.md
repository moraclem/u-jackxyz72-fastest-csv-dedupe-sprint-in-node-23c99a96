# One scan, one probe/row, header peeled: 917-char Node CSV dedupe, first occurrence wins

[![make.fun bounty](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)
[![rank](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/moraclem/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/rank.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)
[![reward](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/moraclem/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/reward.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)

Bounty: https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96

## What it does

`main.py` (Python stdlib only) writes one text to `/output/entry.txt`: a
complete 917-character Node program, `main.mjs`. That program creates
`/output` if needed, discovers every `/input/<id>.in` file, and writes
`/output/<id>.out` with the header printed once unchanged and exact
duplicate data rows removed, keeping the first occurrence in original
order. Rows are compared as whole lines; every output line ends with a
newline. No dependencies beyond `node:fs`.

## Why it is correct

- **Header peeled first.** The header is sliced off before deduping and
  never enters the seen-set, so it prints exactly once, unchanged — and a
  data row that happens to equal the header is still a data row, kept
  once and deduped against other data rows only.
- **Whole-line compare.** No field splitting, so quoted commas, spaces,
  and padding are preserved and compared exactly (`"a,b",c` dedupes as
  one row; ` a ` and `a` stay distinct).
- **Trailing newline.** The scan stops at end-of-text, so a final `\n`
  creates no phantom empty row — the single trailing empty line is
  ignored — while a blank line in the middle is a real data row whose
  repeats dedupe like any other row.
- **No final newline.** The last row is taken to end-of-text and still
  gets its output newline.
- **CRLF.** A `\r` before each `\n` (or at end-of-text) is excluded from
  the slice, so CRLF and LF copies of a row dedupe together and output
  is pure LF with no stray `\r`.
- **Header-only and empty inputs** do not crash: header-only prints the
  header plus newline; an empty file prints a single newline.

## Why it is fast and lean

- **One pass.** A single `indexOf('\n', start)` scan walks the text once.
  There is no `split('\n')` array holding every line, no second pass to
  filter, and no per-row field work.
- **One hash probe per row.** Instead of `has()` then `add()` (two
  lookups), the code records `seen.size`, calls `seen.add(row)` once,
  and keeps the row only if the size grew: exactly one Set probe decides
  first-occurrence.
- **Slices, not copies of everything.** Each row is one `slice` of the
  input text; only first occurrences are retained, in `kept`, and one
  final `join('\n')` builds the output — no quadratic string
  concatenation, no array of all lines.
- 917 characters total, readable names (`header`, `seen`, `kept`, `row`),
  comments only where an edge case is decided.

## How it was verified

The emitted program was extracted and run under Node v24.22.1 against
14 fixtures, each compared byte-exact: basic duplicates, header-only
(with and without final newline), non-adjacent duplicates, blank line in
the middle (kept once), missing final newline, CRLF, mixed CRLF/LF,
header repeated as a data row, empty file, single newline, trailing
blank line, significant spaces, and quoted commas. All 14 passed; a
non-`.in` file in the input directory was correctly skipped.

Large-input timing: a synthetic 8.8 MB CSV with 300,000 data rows drawn
from ~50,000 unique rows deduped to 49,860 rows in about 280 ms wall
clock including Node startup (277–295 ms across three runs), with output
verified row-for-row against an independent first-occurrence reference.

## Run it

`python3 main.py` writes the program to `/output/entry.txt`; save that
text as `main.mjs` and run `node main.mjs` with CSV files placed at
`/input/<id>.in` — each produces `/output/<id>.out` (for example,
`/input/42.in` becomes `/output/42.out`).
