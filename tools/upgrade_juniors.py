"""Atualiza só a classe dos juniores (best/CompJuniores) num executável que já tem o motor das competições."""
from __future__ import annotations

import argparse
import json
import tempfile
import zipfile
from pathlib import Path

from tools.java_compat import JAVAC_RELEASE
from tools.patch_competitions_2026 import SOURCE, run, sha
from tools.patch_continental_cups_2026 import write_executable

CLASS = "best/CompJuniores.class"


def upgrade(source: Path, destination: Path, javac: str) -> dict:
    with zipfile.ZipFile(source) as archive:
        if CLASS not in archive.namelist():
            raise SystemExit("executavel sem o motor dos juniores")
    with tempfile.TemporaryDirectory(prefix="brasfoot-juniores-") as temporary:
        run([javac, "--release", JAVAC_RELEASE, "-encoding", "UTF-8", "-cp", source, "-d", temporary,
             SOURCE / "best" / "CompJuniores.java"])
        produced = [p.relative_to(temporary).as_posix() for p in Path(temporary).rglob("*.class")]
        if produced != [CLASS]:
            raise SystemExit(f"classes inesperadas: {produced}")
        write_executable(source, destination, {CLASS: (Path(temporary) / CLASS).read_bytes()})
    with zipfile.ZipFile(source) as old, zipfile.ZipFile(destination) as new:
        if new.testzip() is not None or old.namelist() != new.namelist():
            raise SystemExit("arquivo do executavel inconsistente")
        changed = [n for n in old.namelist() if old.read(n) != new.read(n)]
    if changed != [CLASS]:
        raise SystemExit(f"entradas alteradas: {changed}")
    return {"output": str(destination), "sourceSha256": sha(source.read_bytes()),
            "sha256": sha(destination.read_bytes()), "changed": changed}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--javac", default="javac")
    args = parser.parse_args()
    print(json.dumps(upgrade(args.source, args.output, args.javac), ensure_ascii=False))


if __name__ == "__main__":
    main()
