# One scan, one probe/row, header peeled: 929-char Node CSV dedupe, first occurrence wins

[![make.fun bounty](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)
[![rank](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/moraclem/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/rank.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)
[![reward](https://make.fun/badge/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/moraclem/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96/reward.svg)](https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96)

Bounty: https://make.fun/bounty/u-jackxyz72-fastest-csv-dedupe-sprint-in-node-23c99a96

## What it does

`main.py` (Python stdlib only) writes one text to `/output/entry.txt`: a
complete 929-character Node program, `main.mjs`. That program creates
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
- **Trailing empty line.** An empty row in the final position is the
  single trailing empty line and is ignored: `h\na\n\n` yields just
  header and `a`, and `h\n\n` yields the header alone, under LF, CRLF,
  or a mix. With two trailing blanks (`h\na\n\n\n`) only the last is
  ignored and the other remains, kept once. A blank line anywhere
  earlier is a real data row whose repeats dedupe like any other row,
  and a plain final `\n` after a data row creates no phantom row.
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
- 929 characters total, readable names (`header`, `seen`, `kept`, `row`),
  comments only where an edge case is decided.

## How it was verified

The emitted program was extracted, pointed at scratch input/output
directories, and run under Node against 21 fixtures, each compared
byte-exact: a trailing empty line after data and after the header
alone (both ignored), two trailing blanks (one kept), repeated blank
lines in the middle (kept once), CRLF and mixed-ending trailing empty
lines, header-only with and without a final newline, basic and
non-adjacent duplicates, missing final newline, CRLF, mixed CRLF/LF,
header repeated as a data row, empty file, single newline, significant
spaces, quoted commas, and a normal final newline. All 21 passed; a
non-`.in` file in the input directory was correctly skipped.

Large-input timing: a synthetic CSV with 300,000 data rows drawn from
50,000 unique rows deduped to exactly those 50,000 rows in 172–207 ms
wall clock across three runs including Node startup, with output
verified row-for-row against an independent first-occurrence reference.

## Run it

`python3 main.py` writes the program to `/output/entry.txt`; save that
text as `main.mjs` and run `node main.mjs` with CSV files placed at
`/input/<id>.in` — each produces `/output/<id>.out` (for example,
`/input/42.in` becomes `/output/42.out`).
