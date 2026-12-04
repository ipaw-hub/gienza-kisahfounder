import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))

from check_script import check, count_words, parse_factcheck, parse_refs, parse_shorts  # noqa: E402

FC = """| # | Klaim | Sumber | Status |
|---|---|---|---|
| S1 | Honda lahir 1906 | Honda Global | terverifikasi |
| S2 | Ditolak kerja di Toyota | - | mitos |
"""


def words(n, word="kata"):
    return " ".join([word] * n)


def make_script(n_shorts, short_words, filler_words, short_opener="Soichiro"):
    parts = ["# Episode", "Pembuka [S1] " + words(filler_words - 1)]
    for i in range(1, n_shorts + 1):
        parts.append(f"[SHORT {i} | judul {i}]")
        parts.append(short_opener + " " + words(short_words - 1))
        parts.append(f"[/SHORT {i}]")
    return "\n".join(parts) + "\n"


def fails(findings):
    return [f for f in findings if f.level == "FAIL"]


def warns(findings):
    return [f for f in findings if f.level == "WARN"]


class CountWords(unittest.TestCase):
    def test_count_words_strips_markers(self):
        self.assertEqual(count_words("# Judul\nSaya [VISUAL: peta] lahir [S1] di Hamamatsu."), 4)

    def test_hyphenated_is_one_word(self):
        self.assertEqual(count_words("orang-orang datang"), 2)

    def test_html_comment_not_counted(self):
        self.assertEqual(count_words("<!-- catatan editor -->\nsatu dua"), 2)


class Parsing(unittest.TestCase):
    def test_unclosed_short_fails(self):
        _, errs = parse_shorts("[SHORT 1 | a]\nhalo")
        self.assertTrue(errs)

    def test_mismatched_close_fails(self):
        _, errs = parse_shorts("[SHORT 1 | a]\nhalo\n[/SHORT 2]")
        self.assertTrue(errs)

    def test_ref_inside_short_not_counted(self):
        s, _ = parse_shorts("[SHORT 1 | a]\nsatu dua [S1] tiga\n[/SHORT 1]")
        self.assertEqual(s[0].words, 3)
        self.assertEqual(s[0].title, "a")

    def test_parse_refs(self):
        self.assertEqual(parse_refs("a [S1] b [S12] [VISUAL: x]"), {1, 12})

    def test_parse_factcheck(self):
        self.assertEqual(parse_factcheck(FC), {1: "terverifikasi", 2: "mitos"})


class Check(unittest.TestCase):
    def test_valid_script_passes(self):
        self.assertEqual(fails(check(make_script(4, 80, 1200), FC)), [])

    def test_crlf_same_as_lf(self):
        s = make_script(4, 80, 1200)
        self.assertEqual(check(s, FC), check(s.replace("\n", "\r\n"), FC.replace("\n", "\r\n")))

    def test_too_short_total_fails(self):
        self.assertTrue(any("durasi" in f.message for f in fails(check(make_script(4, 80, 500), FC))))

    def test_too_long_total_fails(self):
        self.assertTrue(any("durasi" in f.message for f in fails(check(make_script(4, 80, 1600), FC))))

    def test_three_shorts_fails(self):
        self.assertTrue(any("Shorts" in f.message for f in fails(check(make_script(3, 80, 1200), FC))))

    def test_six_shorts_fails(self):
        self.assertTrue(any("Shorts" in f.message for f in fails(check(make_script(6, 80, 1000), FC))))

    def test_short_too_long_fails(self):
        self.assertTrue(any("SHORT 1" in f.message for f in fails(check(make_script(4, 130, 1100), FC))))

    def test_short_too_short_fails(self):
        self.assertTrue(any("SHORT 1" in f.message for f in fails(check(make_script(4, 50, 1300), FC))))

    def test_backref_warns(self):
        s = make_script(4, 80, 1200, short_opener="Nah,")
        self.assertTrue(any("nah" in f.message.lower() for f in warns(check(s, FC))))

    def test_backref_phrase_warns(self):
        s = make_script(4, 80, 1200, short_opener="Karena itu")
        self.assertTrue(any("karena itu" in f.message.lower() for f in warns(check(s, FC))))

    def test_backref_not_matched_inside_word(self):
        s = make_script(4, 80, 1200, short_opener="Jadilah")
        self.assertEqual(warns(check(s, FC)), [])

    def test_missing_ref_fails(self):
        s = make_script(4, 80, 1200) + "lalu [S9]\n"
        self.assertTrue(any("S9" in f.message for f in fails(check(s, FC))))

    def test_myth_ref_warns(self):
        s = make_script(4, 80, 1200) + "bukan [S2]\n"
        self.assertTrue(any("S2" in f.message for f in warns(check(s, FC))))

    def test_empty_factcheck_fails_all_refs(self):
        self.assertTrue(any("S1" in f.message for f in fails(check(make_script(4, 80, 1200), ""))))

    def test_metadata_table_and_fence_not_counted(self):
        meta = "| # | Hook | Skor |\n|---|---|---|\n| 1 | satu dua tiga | 61 |\n\n```\nTotal: 1541 kata\nLOLOS\n```\n"
        self.assertEqual(count_words(meta + "halo dunia"), 2)

    def test_annotated_myth_status_warns(self):
        fc = FC.replace("| mitos |", "| mitos (dibantah di SHORT 1) |")
        s = make_script(4, 80, 1200) + "bukan [S2]\n"
        self.assertTrue(any("S2" in f.message for f in warns(check(s, fc))))

    def test_annotated_status_parsed_to_keyword(self):
        fc = FC.replace("| terverifikasi |", "| terverifikasi (sumber pers) |")
        self.assertEqual(parse_factcheck(fc)[1], "terverifikasi")

    def test_unknown_status_fails(self):
        fc = FC.replace("| terverifikasi |", "| belum dicek |")
        self.assertTrue(any("S1" in f.message and "status" in f.message for f in fails(check(make_script(4, 80, 1200), fc))))

    def test_unclosed_short_reported_by_check(self):
        s = make_script(4, 80, 1200) + "[SHORT 5 | x]\nhalo\n"
        self.assertTrue(any("SHORT 5" in f.message for f in fails(check(s, FC))))


if __name__ == "__main__":
    unittest.main()
