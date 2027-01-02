from pathlib import Path
import tempfile
import unittest
import zipfile

from tools import patch_day_guard

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "tools" / "day-guard-src"


class DayGuardTests(unittest.TestCase):
    def test_refuses_executable_already_protected(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "jogo.exe"
            with zipfile.ZipFile(source, "w") as archive:
                archive.writestr("mega/DayGuard.class", b"x")
            with self.assertRaisesRegex(ValueError, "ja contem"):
                patch_day_guard.build(source, Path(temporary) / "novo.exe", "java", "javac")

    def test_refuses_to_overwrite(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "jogo.exe"
            source.write_bytes(b"x")
            with self.assertRaisesRegex(ValueError, "separada da origem"):
                patch_day_guard.build(source, source, "java", "javac")

    def test_log_keeps_personal_data_out(self):
        text = (SOURCES / "mega" / "DayGuard.java").read_text(encoding="utf-8")
        self.assertNotIn("user.name", text)
        self.assertNotIn("getNome", text)

    def test_sources_have_no_comments(self):
        for path in SOURCES.rglob("*.java"):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("//", text, path.name)
            self.assertNotIn("/*", text, path.name)


if __name__ == "__main__":
    unittest.main()
