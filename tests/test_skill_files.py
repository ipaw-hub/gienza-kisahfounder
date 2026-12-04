import os
import re
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SKILL = os.path.join(ROOT, ".claude", "skills", "kisah-founder", "SKILL.md")
TEMPLATE = os.path.join(ROOT, "episodes", "_template")
TEMPLATE_FILES = ["factcheck.md", "hooks.md", "script.md", "shorts.md", "package.md", "seo.md"]


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


class SkillFiles(unittest.TestCase):
    def test_skill_frontmatter(self):
        text = read(SKILL)
        self.assertTrue(text.startswith("---\n"))
        front = text.split("---", 2)[1]
        self.assertIn("name: kisah-founder", front)
        self.assertIn("Kisah Founder", front)

    def test_referenced_paths_exist(self):
        refs = re.findall(r"`((?:series-bible|voice|tools/|episodes/_template)[^`\s]*)`", read(SKILL))
        self.assertTrue(refs)
        for ref in refs:
            self.assertTrue(os.path.exists(os.path.join(ROOT, ref)), ref)

    def test_template_files_exist(self):
        for name in TEMPLATE_FILES:
            self.assertTrue(os.path.isfile(os.path.join(TEMPLATE, name)), name)

    def test_template_script_has_markers(self):
        text = read(os.path.join(TEMPLATE, "script.md"))
        for marker in ["[SHORT 1 |", "[/SHORT 1]", "[VISUAL:", "[S1]"]:
            self.assertIn(marker, text)

    def test_template_script_has_no_hook_table(self):
        self.assertNotIn("Kandidat hook", read(os.path.join(TEMPLATE, "script.md")))

    def test_voice_uses_saya_kalian(self):
        self.assertIn("saya/kalian", read(os.path.join(ROOT, "voice.md")).lower())

    def test_bible_states_targets(self):
        text = read(os.path.join(ROOT, "series-bible.md"))
        for needle in ["10–13 menit", "30–50 detik", "terverifikasi", "diperdebatkan", "mitos"]:
            self.assertIn(needle, text)


if __name__ == "__main__":
    unittest.main()
