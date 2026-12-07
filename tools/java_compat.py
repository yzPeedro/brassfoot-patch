from __future__ import annotations

import io
from pathlib import Path
import zipfile


JAVAC_RELEASE = "7"
MAX_CLASS_MAJOR = 51
CLASS_MAGIC = b"\xca\xfe\xba\xbe"


def newer_classes(executable: bytes, max_major: int = MAX_CLASS_MAJOR) -> list[tuple[str, int]]:
    found = []
    with zipfile.ZipFile(io.BytesIO(executable)) as archive:
        for name in archive.namelist():
            if not name.endswith(".class"):
                continue
            header = archive.open(name).read(8)
            if len(header) < 8 or header[:4] != CLASS_MAGIC:
                continue
            major = int.from_bytes(header[6:8], "big")
            if major > max_major:
                found.append((name, major))
    return sorted(found)


def require_java7(executable: bytes, label: str) -> None:
    found = newer_classes(executable)
    if found:
        sample = ", ".join(f"{name} ({major})" for name, major in found[:5])
        raise ValueError(
            f"{label} has {len(found)} classes newer than Java 7 (classfile {MAX_CLASS_MAJOR}); "
            f"the game launcher accepts Java 1.7.0_71: {sample}"
        )


def require_java7_file(path: Path, label: str | None = None) -> None:
    require_java7(path.read_bytes(), label or str(path))
