from __future__ import annotations

import json
from pathlib import Path

from .public_views import build_public_vehicle_payload, build_rag_seed_payload
from .vehicle_data import get_vehicle_source_of_truth


ROOT = Path(__file__).resolve().parents[3]


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def export_all(root: Path = ROOT) -> list[Path]:
    vehicle = get_vehicle_source_of_truth()
    outputs = {
        root / "frontend" / "data" / "vehicle.public.json": build_public_vehicle_payload(vehicle),
        root / "backend" / "data" / "rag" / "vehicle_facts.seed.json": build_rag_seed_payload(vehicle),
    }
    for path, payload in outputs.items():
        write_json(path, payload)
    return list(outputs)


def main() -> None:
    for path in export_all():
        print(path)


if __name__ == "__main__":
    main()
