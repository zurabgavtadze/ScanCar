from __future__ import annotations

from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend" / "src"))

from scancar_backend.models import Confidence
from scancar_backend.public_views import build_public_vehicle_payload, build_rag_seed_payload
from scancar_backend.vehicle_data import get_vehicle_source_of_truth


def test_hero_h1_is_derived_from_canonical_vehicle_data() -> None:
    vehicle = get_vehicle_source_of_truth()
    payload = build_public_vehicle_payload(vehicle)

    assert payload["hero"]["h1"] == "Mercedes-Benz V-Class 220d 4MATIC, 2021-09"
    assert vehicle.brand_name in payload["hero"]["h1"]
    assert "220d 4MATIC" in payload["hero"]["h1"]
    assert payload["hero"]["subtitle"] == "Used van imported from Europe"
    assert payload["salesCopy"]["title"] == "Why this van works"
    assert len(payload["salesCopy"]["blocks"]) == 5
    assert len(payload["salesCopy"]["renderedBlocks"]) == 5
    assert "{{brandName}}" in payload["salesCopy"]["blocks"][0]
    assert "{{colorName}}" in payload["salesCopy"]["blocks"][3]
    assert "Mercedes-Benz V220d 4MATIC" in payload["salesCopy"]["renderedBlocks"][0]


def test_public_payload_masks_vin_and_keeps_unverified_claims_private() -> None:
    vehicle = get_vehicle_source_of_truth()
    payload = build_public_vehicle_payload(vehicle)
    serialized = str(payload)

    assert vehicle.vin not in serialized
    assert payload["vehicle"]["vinMasked"] == "W1V...7712"
    for claim in vehicle.unverified_claims:
        assert claim not in serialized


def test_public_facts_are_confirmed_or_observed_only() -> None:
    payload = build_public_vehicle_payload(get_vehicle_source_of_truth())
    allowed = {Confidence.CONFIRMED.value, Confidence.OBSERVED.value}

    assert payload["facts"]
    assert {fact["confidence"] for fact in payload["facts"]} <= allowed


def test_rag_seed_contains_claim_evidence_metadata() -> None:
    payload = build_rag_seed_payload(get_vehicle_source_of_truth())

    assert payload["vehicleId"] == "W1V44781113897712"
    assert payload["claims"]
    assert payload["claims"][0]["evidence"][0]["sourceId"] == "cebia-car-history"
    assert payload["unverifiedClaims"]
    assert payload["salesCopy"]["title"] == "Why this van works"
    assert "{{modelName}}" in payload["salesCopy"]["blocks"][-1]
    assert "V-Class combines visibility" in payload["salesCopy"]["renderedBlocks"][-1]


def test_contact_numbers_are_split_by_channel() -> None:
    payload = build_public_vehicle_payload(get_vehicle_source_of_truth())

    assert payload["contact"]["whatsappPhoneE164"] == "358451777511"
    assert payload["contact"]["callPhoneE164"] == "995598553546"
    assert payload["contact"]["copyPhoneE164"] == "995598553546"
