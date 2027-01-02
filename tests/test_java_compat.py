import io
from pathlib import Path
import unittest
import zipfile

from tools.java_compat import newer_classes, require_java7

ROOT = Path(__file__).resolve().parents[1]


def class_bytes(major):
    return b"\xca\xfe\xba\xbe" + (0).to_bytes(2, "big") + major.to_bytes(2, "big") + b"\x00" * 8


def jar(entries):
    buffer = io.BytesIO()
    buffer.write(b"MZ launcher header")
    with zipfile.ZipFile(buffer, "a") as archive:
        for name, body in entries.items():
            archive.writestr(name, body)
    return buffer.getvalue()


class JavaCompatTests(unittest.TestCase):
    def test_java7_classes_pass(self):
        body = jar({"best/F.class": class_bytes(51), "mega/LiveMatchPanel.class": class_bytes(50), "a.txt": b"x"})
        self.assertEqual(newer_classes(body), [])
        require_java7(body, "exe")

    def test_java8_class_is_refused(self):
        body = jar({"best/F.class": class_bytes(51), "best/CompBrasil2026.class": class_bytes(52)})
        self.assertEqual(newer_classes(body), [("best/CompBrasil2026.class", 52)])
        with self.assertRaisesRegex(ValueError, "CompBrasil2026"):
            require_java7(body, "exe")

    def test_builders_compile_for_java7(self):
        for name in ("patch_competitions_2026.py", "patch_continental_cups_2026.py", "patch_world_cup_2026.py",
                     "patch_day_guard.py"):
            text = (ROOT / "tools" / name).read_text(encoding="utf-8")
            self.assertNotIn('"--release", "8"', text, name)
            self.assertIn('"--release", JAVAC_RELEASE', text, name)


if __name__ == "__main__":
    unittest.main()
