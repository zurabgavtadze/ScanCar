from __future__ import annotations

from .models import default_vehicle_source


def get_vehicle_source_of_truth():
    return default_vehicle_source()
