"""Protege o avanco do dia: registra a falha de um evento do calendario e deixa a carreira seguir."""
from __future__ import annotations

import argparse
import json
import tempfile
import zipfile
from pathlib import Path

from tools.java_compat import JAVAC_RELEASE
from tools.patch_competitions_2026 import EXPORTS, run, sha
from tools.patch_continental_cups_2026 import write_executable

SOURCE = Path(__file__).resolve().parent / "day-guard-src"
TARGETS = ("best/f.class", "f/f.class")


def build(source: Path, destination: Path, java: str, javac: str) -> dict:
    source = source.resolve(strict=True)
    destination = destination.resolve()
    if destination.exists() or destination == source:
        raise ValueError("a saida precisa ser nova e separada da origem")
    with zipfile.ZipFile(source) as archive:
        if "mega/DayGuard.class" in archive.namelist():
            raise ValueError("executavel ja contem a protecao do avanco do dia")
        originals = {name: archive.read(name) for name in TARGETS}
    with tempfile.TemporaryDirectory(prefix="brasfoot-avanco-") as temporary:
        work = Path(temporary)
        classes = work / "classes"
        transformer = work / "transformer"
        classes.mkdir()
        transformer.mkdir()
        run([javac, "--release", JAVAC_RELEASE, "-encoding", "UTF-8", "-cp", source, "-d", classes,
             *sorted((SOURCE / "mega").glob("*.java"))])
        run([javac, *EXPORTS, "-d", transformer, SOURCE / "DayGuardTransformer.java"])
        replacements = {}
        for index, name in enumerate(TARGETS):
            before = work / f"{index}.in"
            after = work / f"{index}.out"
            before.write_bytes(originals[name])
            run([java, *EXPORTS, "-cp", transformer, "DayGuardTransformer", before, after, source])
            replacements[name] = after.read_bytes()
        for path in sorted((classes / "mega").glob("*.class")):
            replacements[f"mega/{path.name}"] = path.read_bytes()
        changed = {name: sha(body) for name, body in replacements.items()}
        write_executable(source, destination, replacements)
    with zipfile.ZipFile(destination) as archive:
        if archive.testzip() is not None:
            raise ValueError("arquivo do executavel corrompido")
    return {"output": str(destination), "sha256": sha(destination.read_bytes()),
            "sourceSha256": sha(source.read_bytes()), "changedClasses": changed}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-exe", type=Path, required=True)
    parser.add_argument("--output-exe", type=Path, required=True)
    parser.add_argument("--java", default="java")
    parser.add_argument("--javac", default="javac")
    args = parser.parse_args()
    try:
        print(json.dumps(build(args.source_exe, args.output_exe, args.java, args.javac), ensure_ascii=False))
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile) as error:
        parser.exit(1, "RECUSADO (origem intacta): " + str(error) + "\n")


if __name__ == "__main__":
    main()
