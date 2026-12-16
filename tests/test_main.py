"""Tests for main.py — the CSV-to-JSON cleaner.

Run from the repository root:
    python3 -m unittest discover -s tests -v
"""

import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import main as cleaner  # noqa: E402

MAIN = str(ROOT / "main.py")


def run_bytes(data: bytes):
    """Feed raw input bytes through main.py end to end; return the parsed JSON."""
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "case.in")
        dst = os.path.join(tmp, "case.out")
        with open(src, "wb") as fh:
            fh.write(data)
        rc = cleaner.main([src, dst])
        assert rc == 0, rc
        with open(dst, "rb") as fh:
            raw = fh.read()
    return json.loads(raw.decode("utf-8")), raw


def run_text(text: str):
    return run_bytes(text.encode("utf-8"))[0]


class TestValues(unittest.TestCase):
    """One case per clause of the spec."""

    def check(self, text, expected):
        got = run_text(text)
        self.assertEqual(got, expected)
        # key order must match the header order too
        self.assertEqual([list(o) for o in got], [list(o) for o in expected])

    def test_brief_example(self):
        self.check(
            "name, age, city\n"
            "Ada, 36, London\n"
            'Grace,, "New York, NY"\n',
            [
                {"name": "Ada", "age": "36", "city": "London"},
                {"name": "Grace", "age": None, "city": "New York, NY"},
            ],
        )

    def test_quoted_value_of_spaces_is_kept(self):
        self.check('a,b\n"  ",x\n', [{"a": "  ", "b": "x"}])

    def test_quoted_empty_is_null(self):
        self.check('a,b\n"",x\n', [{"a": None, "b": "x"}])

    def test_unquoted_spaces_are_null(self):
        self.check("a,b\n   ,x\n", [{"a": None, "b": "x"}])

    def test_unquoted_tab_only_is_null(self):
        self.check("a,b\n\t\t,x\n", [{"a": None, "b": "x"}])

    def test_blank_rows_before_header(self):
        self.check("\n  \n,,\n\t\n a , b \n1,2\n", [{"a": "1", "b": "2"}])

    def test_trimmed_header(self):
        self.check("  Name  ,\tAge\t\n1,2\n", [{"Name": "1", "Age": "2"}])

    def test_quoted_header_keeps_inner_comma(self):
        self.check('"City, Region" , note\nLondon,plain\n',
                   [{"City, Region": "London", "note": "plain"}])

    def test_extra_fields_ignored(self):
        self.check("a,b\n1,2,3,4\n", [{"a": "1", "b": "2"}])

    def test_short_row_gets_null(self):
        self.check("a,b,c\n1,2\n", [{"a": "1", "b": "2", "c": None}])

    def test_crlf_inside_quotes_kept(self):
        self.check('a,b\r\n"x\r\ny",z\r\n', [{"a": "x\r\ny", "b": "z"}])

    def test_lf_inside_quotes_kept(self):
        self.check('a,b\n"x\ny",z\n', [{"a": "x\ny", "b": "z"}])

    def test_doubled_quote_say_hi(self):
        self.check('a\n"say ""hi"""\n', [{"a": 'say "hi"'}])

    def test_doubled_quote_alone(self):
        self.check('a\n""""\n', [{"a": '"'}])

    def test_doubled_quote_twice(self):
        self.check('a\n""""""\n', [{"a": '""'}])

    def test_no_trailing_line_break(self):
        self.check("a,b\n1,2", [{"a": "1", "b": "2"}])
        self.check('a,b\n1,"x"', [{"a": "1", "b": "x"}])

    def test_no_data_rows(self):
        self.check("a,b\n", [])
        self.check("a,b", [])
        self.check("", [])
        self.check("\n\n \n", [])

    def test_values_never_converted(self):
        self.check(
            "a,b,c,d,e,f\n007,-0,true,null,1e5,NaN\n",
            [{"a": "007", "b": "-0", "c": "true", "d": "null",
              "e": "1e5", "f": "NaN"}],
        )

    def test_thousands_and_json_looking_strings(self):
        self.check(
            'a,b\n"1,000","{""a"": 1}"\n',
            [{"a": "1,000", "b": '{"a": 1}'}],
        )

    def test_non_ascii_header_and_emoji_value(self):
        self.check("nama,𝑥\nStraße,😀\n", [{"nama": "Straße", "𝑥": "😀"}])

    def test_backslash_and_unicode_escape_text(self):
        self.check(
            "a,b\nback\\slash,\\u0041\n",
            [{"a": "back\\slash", "b": "\\u0041"}],
        )

    def test_mixed_lf_and_crlf_row_ends(self):
        self.check("a,b\r\n1,2\n3,4\r\n", [{"a": "1", "b": "2"},
                                          {"a": "3", "b": "4"}])

    def test_row_of_only_commas_is_blank(self):
        self.check("a,b,c\n,,\n", [])
        self.check("a,b,c\n,,\n1,2,3\n", [{"a": "1", "b": "2", "c": "3"}])

    def test_row_of_commas_and_quoted_empties_is_blank(self):
        self.check('a,b\n"",  ,\n', [])

    def test_spaces_outside_quotes_are_dropped(self):
        self.check('a\n  "x"  \n', [{"a": "x"}])
        self.check('a\n"x "\n', [{"a": "x "}])
        self.check('a\n" x"\n', [{"a": " x"}])

    def test_inner_spaces_kept_in_unquoted(self):
        self.check("a\n  x  y  \n", [{"a": "x  y"}])

    def test_blank_rows_after_header_skipped(self):
        self.check("a,b\n\n1,2\n \n3,4\n", [{"a": "1", "b": "2"},
                                            {"a": "3", "b": "4"}])

    def test_quoted_field_with_comma_and_newline(self):
        self.check('a,b\n"x,\ny",z\n', [{"a": "x,\ny", "b": "z"}])


class TestOutput(unittest.TestCase):
    def test_compact_utf8_raw_bytes(self):
        _, raw = run_bytes("nama\nStraße 😀\n".encode("utf-8"))
        self.assertEqual(
            raw,
            '[{"nama":"Straße 😀"}]'.encode("utf-8"),
        )
        self.assertNotIn(b"\\u", raw)

    def test_empty_answer_bytes(self):
        _, raw = run_bytes(b"a,b\n")
        self.assertEqual(raw, b"[]")

    def test_astral_plane_not_escaped(self):
        _, raw = run_bytes("k\n𝑥\n".encode("utf-8"))
        self.assertEqual(raw.decode("utf-8"), '[{"k":"𝑥"}]')


class TestInvocation(unittest.TestCase):
    def test_two_arguments(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "in.csv")
            dst = os.path.join(tmp, "out.json")
            with open(src, "wb") as fh:
                fh.write(b"a\n1\n")
            r = subprocess.run([sys.executable, MAIN, src, dst],
                               capture_output=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(dst, "rb") as fh:
                self.assertEqual(fh.read(), b'[{"a":"1"}]')

    def test_directory_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            ind = os.path.join(tmp, "input")
            outd = os.path.join(tmp, "output")
            os.makedirs(ind)
            os.makedirs(outd)
            with open(os.path.join(ind, "only.in"), "wb") as fh:
                fh.write(b"a,b\n1,2\n")
            env = dict(os.environ, MAKEFUN_INPUT_DIR=ind,
                       MAKEFUN_OUTPUT_DIR=outd)
            r = subprocess.run([sys.executable, MAIN], capture_output=True,
                               env=env, cwd=tmp)
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(os.path.join(outd, "only.out"), "rb") as fh:
                self.assertEqual(fh.read(), b'[{"a":"1","b":"2"}]')

    def test_deterministic(self):
        text = 'a,b\r\n"x\r\ny",007\n\n,,\n"say ""hi""",😀\n'
        first = run_bytes(text.encode("utf-8"))[1]
        second = run_bytes(text.encode("utf-8"))[1]
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
