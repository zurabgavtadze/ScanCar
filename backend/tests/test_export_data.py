from __future__ import annotations

from pathlib import Path
import json
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend" / "src"))

from scancar_backend.export_data import export_all


def test_export_all_writes_frontend_and_rag_artifacts(tmp_path: Path) -> None:
    paths = export_all(tmp_path)

    frontend_payload = json.loads((tmp_path / "frontend" / "data" / "vehicle.public.json").read_text())
    rag_payload = json.loads((tmp_path / "backend" / "data" / "rag" / "vehicle_facts.seed.json").read_text())

    assert len(paths) == 2
    assert frontend_payload["hero"]["h1"].startswith("Mercedes-Benz V-Class")
    assert rag_payload["claims"]
