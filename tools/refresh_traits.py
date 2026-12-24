"""Troca as características genéricas dos .ban por estimativas variadas, preservando os demais dados."""
from __future__ import annotations

import argparse
from collections import Counter
import json
import shutil
import tempfile
from pathlib import Path

from tools.compile_live_rosters import load_catalog
from tools.player_traits import LEGACY_DEFAULTS, compatible, derive_traits
from tools.world.compile_game import java_tools, run

PATCH_TID = 600_000_000


def new_traits(player: dict, junior: bool) -> tuple[tuple[int, int], str] | None:
    position, current = player["e"], (player["g"], player["h"])
    if not compatible(position, current):
        return derive_traits(position, player["name"]), "incompativel"
    generated = player["tid"] >= PATCH_TID and (junior or player["hash"] == 0)
    if generated and current == LEGACY_DEFAULTS[position]:
        return derive_traits(position, player["name"]), "generica"
    return None


def without_traits(team: dict) -> dict:
    return {k: [{f: v for f, v in p.items() if f not in ("g", "h")} for p in value or []]
            if k in ("players", "secondaryPlayers") else value for k, value in team.items()}


def refresh(teams: Path, output: Path, jdk: Path) -> dict:
    if output.exists():
        raise SystemExit(f"saida ja existe: {output}")
    counts: Counter = Counter()
    with tempfile.TemporaryDirectory(prefix="brasfoot-caracteristicas-") as temporary:
        work = Path(temporary)
        classes, _ = java_tools(work, jdk)
        java = [str(jdk / "java"), "-cp", classes, "app.Main"]
        run([*java, "export-directory", str(teams), str(work / "before")])
        before = load_catalog(work / "before")
        lines, expected = [], {}
        for file, team in sorted(before.items()):
            for field in ("players", "secondaryPlayers"):
                for index, player in enumerate(team[field] or []):
                    change = new_traits(player, field == "secondaryPlayers")
                    if change is None:
                        continue
                    traits, reason = change
                    counts[reason] += 1
                    counts[field] += 1
                    if traits != (player["g"], player["h"]):
                        lines.append("\t".join(map(str, (Path(file).name, field, index, *traits))))
                        expected[file, field, index] = traits
        (work / "changes.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
        shutil.copytree(teams, output)
        changed = work / "changed"
        run([*java, "set-traits", str(teams), str(work / "changes.tsv"), str(changed)])
        for path in changed.glob("*.ban"):
            shutil.copy2(path, output / path.name)
        run([*java, "export-directory", str(output), str(work / "after")])
        after = load_catalog(work / "after")
    if set(after) != set(before):
        raise SystemExit("a lista de clubes mudou")
    for file, team in before.items():
        if without_traits(team) != without_traits(after[file]):
            raise SystemExit(f"{file}: mudou algo alem das caracteristicas")
        for field in ("players", "secondaryPlayers"):
            for index, player in enumerate(team[field] or []):
                now = after[file][field][index]
                if (now["g"], now["h"]) != expected.get((file, field, index), (player["g"], player["h"])):
                    raise SystemExit(f"{file}: caracteristica inesperada em {player['name']}")
    return {"output": str(output), "teams": len(before), "changedTeams": len({k[0] for k in expected}),
            "changedPlayers": len(expected), "counts": dict(counts)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--teams", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--jdk", type=Path, required=True, help="pasta bin do JDK 17")
    args = parser.parse_args()
    print(json.dumps(refresh(args.teams, args.output, args.jdk), ensure_ascii=False))


if __name__ == "__main__":
    main()
