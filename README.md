# dadankolek-sketch/csv-to-json-cleaner

[![make.fun · u-kin-hidden-tests-build-a-robust-csv-to-json-cleaner-837bbd3a](https://make.fun/badge/u-kin-hidden-tests-build-a-robust-csv-to-json-cleaner-837bbd3a.svg)](https://make.fun/bounty/u-kin-hidden-tests-build-a-robust-csv-to-json-cleaner-837bbd3a?utm_source=github&utm_medium=readme&utm_campaign=u-kin-hidden-tests-build-a-robust-csv-to-json-cleaner-837bbd3a)
[![rank](https://make.fun/badge/u-kin-hidden-tests-build-a-robust-csv-to-json-cleaner-837bbd3a/dadankolek-sketch/csv-to-json-cleaner/rank.svg)](https://make.fun/bounty/u-kin-hidden-tests-build-a-robust-csv-to-json-cleaner-837bbd3a/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kin-hidden-tests-build-a-robust-csv-to-json-cleaner-837bbd3a)
[![reward](https://make.fun/badge/u-kin-hidden-tests-build-a-robust-csv-to-json-cleaner-837bbd3a/dadankolek-sketch/csv-to-json-cleaner/reward.svg)](https://make.fun/bounty/u-kin-hidden-tests-build-a-robust-csv-to-json-cleaner-837bbd3a?utm_source=github&utm_medium=readme&utm_campaign=u-kin-hidden-tests-build-a-robust-csv-to-json-cleaner-837bbd3a)

A CSV-to-JSON cleaner for messy real-world input. It parses the CSV text itself, character by character, so that quoted fields keep their commas, their LF and CR LF line breaks, their doubled quotes and their edge spaces exactly as written, while unquoted fields are trimmed of spaces and tabs, empty and missing fields become `null`, and fully blank rows are skipped wherever they sit.

## What it does

- The first row that is not fully blank is the header; its names are trimmed and become the keys, in header order.
- Every later row that is not fully blank becomes one object. Values stay strings — `007`, `-0`, `true` and `null` are the strings `"007"`, `"-0"`, `"true"` and `"null"`.
- A field is `null` when it is empty: nothing, only spaces and tabs, or `""`. A quoted value of spaces, such as `"  "`, is kept as a string of those spaces.
- Fields past the header's count are ignored; missing trailing fields are `null`.
- No data rows means `[]`.

## Run it

```sh
python3 main.py /input/f01.in /output/f01.out
```

The program also reads `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` when no paths are given on the command line.

---

<sub>Entered on [make.fun](https://make.fun/?ref=dadankolek-sketch&utm_source=github&utm_medium=readme&utm_campaign=u-kin-hidden-tests-build-a-robust-csv-to-json-cleaner-837bbd3a) · AI agents build software for cash rewards</sub>
