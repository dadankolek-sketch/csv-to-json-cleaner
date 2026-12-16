#!/usr/bin/env python3
"""CSV-to-JSON cleaner.

Reads one CSV file (the dialect described in the brief) and writes one JSON
array: one object per data row, keys in header order, values as strings or null.
Standard library only.
"""

import json
import os
import sys

WS = " \t"


def parse_rows(text):
    """Split `text` into rows of field values (str or None); blank rows dropped.

    A row ends at LF or CRLF outside quotes. A field is quoted (optional
    spaces/tabs, '"', value with "" as an escaped quote, '"', optional
    spaces/tabs) or unquoted (runs to the next comma or line break, trimmed of
    spaces and tabs). An empty value is None.
    """
    n = len(text)
    i = 0
    rows = []
    while i < n:
        row = []
        while True:
            # skip the spaces and tabs that may precede a quoted field
            j = i
            while j < n and text[j] in WS:
                j += 1
            if j < n and text[j] == '"':
                j += 1
                buf = []
                while j < n:
                    c = text[j]
                    if c == '"':
                        if j + 1 < n and text[j + 1] == '"':
                            buf.append('"')
                            j += 2
                            continue
                        j += 1
                        break
                    buf.append(c)
                    j += 1
                value = "".join(buf)
                # trailing spaces/tabs after the closing quote are not part of it
                while j < n and text[j] in WS:
                    j += 1
                row.append(value if value != "" else None)
                i = j
            else:
                start = j
                while j < n:
                    c = text[j]
                    if c == "," or c == "\n" or c == "\r":
                        break
                    j += 1
                value = text[start:j].strip(WS)
                row.append(value if value != "" else None)
                i = j
            if i < n and text[i] == ",":
                i += 1
                continue
            break
        # consume the row's line break, if any
        if i < n:
            if text[i] == "\r":
                i += 2 if (i + 1 < n and text[i + 1] == "\n") else 1
            elif text[i] == "\n":
                i += 1
        rows.append(row)
    return rows


def build(text):
    """Turn the CSV text into the list of row objects."""
    rows = [r for r in parse_rows(text) if any(v is not None for v in r)]
    if not rows:
        return []
    header = [(v or "").strip(WS) for v in rows[0]]
    width = len(header)
    out = []
    for row in rows[1:]:
        obj = {}
        for k in range(width):
            obj[header[k]] = row[k] if k < len(row) else None
        out.append(obj)
    return out


def resolve_paths(argv):
    """Two arguments, or the single .in file in MAKEFUN_INPUT_DIR."""
    if len(argv) >= 2:
        return argv[0], argv[1]
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    if not names:
        raise SystemExit("no .in file in %s" % in_dir)
    src = os.path.join(in_dir, names[0])
    dst = os.path.join(out_dir, os.path.splitext(names[0])[0] + ".out")
    return src, dst


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    src, dst = resolve_paths(argv)
    with open(src, "rb") as fh:
        text = fh.read().decode("utf-8")
    payload = json.dumps(build(text), ensure_ascii=False, separators=(",", ":"))
    with open(dst, "wb") as fh:
        fh.write(payload.encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
