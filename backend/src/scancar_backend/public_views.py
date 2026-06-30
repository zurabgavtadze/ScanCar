from __future__ import annotations

from dataclasses import asdict
import re
from typing import Any

from .models import Confidence, VehicleSourceOfTruth


def resolve_template(text: str, vehicle: VehicleSourceOfTruth) -> str:
    values = {
        "brandName": vehicle.brand_name,
        "modelName": vehicle.model_name,
        "modelVariant": vehicle.model_variant,
        "colorName": vehicle.color_name,
        "colorCode": vehicle.color_code,
        "drivetrain": vehicle.drivetrain,
        "transmission": vehicle.transmission,
    }
    return re.sub(r"\{\{(\w+)\}\}", lambda match: str(values.get(match.group(1), "")), text)


def build_public_vehicle_payload(vehicle: VehicleSourceOfTruth) -> dict[str, Any]:
    public_facts = [
        {
            "key": fact.key,
            "label": fact.label,
            "value": fact.value,
            "confidence": fact.confidence.value,
            "evidence": [
                {
                    "sourceId": evidence.source_id,
                    "label": evidence.label,
                    "kind": evidence.kind.value,
                    "priority": evidence.priority,
                    "page": evidence.page,
                }
                for evidence in fact.evidence
            ],
        }
        for fact in vehicle.facts
        if fact.public and fact.confidence in {Confidence.CONFIRMED, Confidence.OBSERVED}
    ]

    hero_chips = [
        {"label": "Variant", "value": vehicle.model_variant},
        {"label": "Color", "value": f"{vehicle.color_name} ({vehicle.color_code})"},
        {"label": "Drivetrain", "value": vehicle.drivetrain},
        {"label": "Transmission", "value": vehicle.transmission},
    ]

    return {
        "schemaVersion": "2026-06-30.v1",
        "vehicle": {
            "vinMasked": vehicle.masked_vin,
            "brandName": vehicle.brand_name,
            "modelName": vehicle.model_name,
            "modelVariant": vehicle.model_variant,
            "productionDate": vehicle.production_date,
            "firstRegistrationDate": vehicle.first_registration_date,
            "colorName": vehicle.color_name,
            "colorCode": vehicle.color_code,
            "engine": vehicle.engine,
            "transmission": vehicle.transmission,
            "drivetrain": vehicle.drivetrain,
        },
        "hero": {
            "h1": vehicle.display_title,
            "subtitle": "Used van imported from Europe",
            "image": vehicle.hero_image,
            "chips": hero_chips,
        },
        "salesCopy": {
            "title": vehicle.sales_section_title,
            "blocks": vehicle.sales_section_blocks,
            "renderedBlocks": [resolve_template(block, vehicle) for block in vehicle.sales_section_blocks],
        },
        "contact": {
            "whatsappPhoneE164": vehicle.whatsapp_phone_e164,
            "callPhoneE164": vehicle.call_phone_e164,
            "copyPhoneE164": vehicle.copy_phone_e164,
            "phoneDisplay": vehicle.call_phone_display,
            "callPhoneDisplay": vehicle.call_phone_display,
            "copyPhoneDisplay": vehicle.copy_phone_display,
            "whatsappMessage": (
                f"Hello, I am interested in the {vehicle.brand_name} "
                f"{vehicle.model_name} {vehicle.model_variant}. "
                f"VIN reference: {vehicle.masked_vin}."
            ),
        },
        "documents": [
            {
                "id": document.id,
                "title": document.title,
                "type": document.doc_type,
                "language": document.language,
                "pages": document.pages,
                "notes": document.notes,
            }
            for document in vehicle.documents
        ],
        "facts": public_facts,
        "sourcePolicy": {
            "master": "Python domain schema",
            "publicRule": "Only confirmed or observed facts are displayed publicly.",
            "ragRule": "PDF chunks and facts remain evidence with citations, not uncontrolled UI copy.",
        },
    }


def build_rag_seed_payload(vehicle: VehicleSourceOfTruth) -> dict[str, Any]:
    claims = []
    for fact in vehicle.facts:
        claims.append(
            {
                "claimId": fact.key,
                "text": f"{fact.label}: {fact.value}",
                "confidence": fact.confidence.value,
                "public": fact.public,
                "evidence": [
                    {
                        "sourceId": evidence.source_id,
                        "kind": evidence.kind.value,
                        "label": evidence.label,
                        "priority": evidence.priority,
                        "page": evidence.page,
                        "note": evidence.note,
                    }
                    for evidence in fact.evidence
                ],
            }
        )

    return {
        "schemaVersion": "2026-06-30.rag-seed.v1",
        "vehicleId": vehicle.vin,
        "title": vehicle.display_title,
        "claims": claims,
        "unverifiedClaims": vehicle.unverified_claims,
        "salesCopy": {
            "title": vehicle.sales_section_title,
            "blocks": vehicle.sales_section_blocks,
            "renderedBlocks": [resolve_template(block, vehicle) for block in vehicle.sales_section_blocks],
        },
        "documents": [asdict(document) for document in vehicle.documents],
    }
