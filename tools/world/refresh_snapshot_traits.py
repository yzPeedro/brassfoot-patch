"""Leva para o retrato do Super Update as características trocadas por tools.refresh_traits.

Só aceita diferença nas características; qualquer outra mudança é recusada.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from tools.export_patch_clubs import row_players
from tools.world.world_snapshot import SNAPSHOT, manifest_targets, read


def facts(players: list[dict]) -> list[dict]:
    return [{k: v for k, v in p.items() if k != "traits"} for p in players]


def refresh(snapshot: Path, report: Path, manifest: Path) -> dict:
    data = read(snapshot)
    rows = {r["teamFile"]: r for r in read(report)["clubs"]}
    targets = manifest_targets(manifest)
    changed, other = 0, []
    for file, stored in data["clubs"].items():
        if not (stored["replaced"] or stored["new"]) or targets.get(file) == stored["sha256"]:
            continue
        players = row_players(rows[file])
        if facts(players) != facts(stored["players"]):
            other.append(file)
            continue
        stored.update(players=players, sha256=targets[file])
        changed += 1
    snapshot.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf8")
    return {"updated": changed, "leftForSourceReplacement": other}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, default=SNAPSHOT)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(refresh(args.snapshot, args.report, args.manifest), ensure_ascii=False))


if __name__ == "__main__":
    main()
