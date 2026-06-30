from __future__ import annotations

from dataclasses import dataclass, field, asdict
from enum import StrEnum
from typing import Any


class EvidenceKind(StrEnum):
    CEBIA_REPORT = "cebia_report"
    MERCEDES_DATA_CARD = "mercedes_data_card"
    SERVICE_HISTORY = "service_history"
    PHYSICAL_AUDIT = "physical_audit"
    SELLER_AD = "seller_ad"


class Confidence(StrEnum):
    CONFIRMED = "confirmed"
    OBSERVED = "observed"
    UNVERIFIED = "unverified"


@dataclass(frozen=True, slots=True)
class EvidenceRef:
    source_id: str
    kind: EvidenceKind
    label: str
    priority: int
    page: int | None = None
    note: str | None = None


@dataclass(slots=True)
class VehicleFact:
    key: str
    value: str
    label: str
    confidence: Confidence
    evidence: list[EvidenceRef] = field(default_factory=list)
    public: bool = True


@dataclass(slots=True)
class VehicleDocument:
    id: str
    title: str
    path: str
    doc_type: str
    language: str | None = None
    pages: int | None = None
    source_type: str = "pdf"
    notes: str | None = None


@dataclass(slots=True)
class VehicleSourceOfTruth:
    vin: str
    brand_name: str
    model_name: str
    model_variant: str
    production_date: str
    first_registration_date: str
    color_name: str
    color_code: str
    engine: str
    transmission: str
    drivetrain: str
    facts: list[VehicleFact] = field(default_factory=list)
    documents: list[VehicleDocument] = field(default_factory=list)
    unverified_claims: list[str] = field(default_factory=list)
    sales_section_title: str = "Why this van works"
    sales_section_blocks: list[str] = field(default_factory=list)
    hero_image: str = "/media/IMG_5040.jpeg"
    whatsapp_phone_e164: str = "358451777511"
    call_phone_e164: str = "995598553546"
    copy_phone_e164: str = "995598553546"
    call_phone_display: str = "+995 598 553 546"
    copy_phone_display: str = "+995 598 553 546"

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["facts"] = [asdict(item) for item in self.facts]
        payload["documents"] = [asdict(item) for item in self.documents]
        return payload

    @property
    def display_title(self) -> str:
        display_variant = self.model_variant
        if self.model_name == "V-Class" and display_variant.startswith("V"):
            display_variant = display_variant[1:]
        return (
            f"{self.brand_name} {self.model_name} {display_variant}, "
            f"{self.production_date[:7]}"
        )

    @property
    def masked_vin(self) -> str:
        return f"{self.vin[:3]}...{self.vin[-4:]}"


def default_vehicle_source() -> VehicleSourceOfTruth:
    cebia = EvidenceRef(
        source_id="cebia-car-history",
        kind=EvidenceKind.CEBIA_REPORT,
        label="Cebia Car History Report",
        priority=40,
        note="Supporting report until Mercedes-Benz data card is collected.",
    )

    return VehicleSourceOfTruth(
        vin="W1V44781113897712",
        brand_name="Mercedes-Benz",
        model_name="V-Class",
        model_variant="V220d 4MATIC",
        production_date="2021-09-03",
        first_registration_date="2021-09-23",
        color_name="Selenite Grey Metallic",
        color_code="7992",
        engine="2.0-litre OM654 diesel, 1950 cm3, 120 kW / 163 hp",
        transmission="9G-TRONIC automatic",
        drivetrain="4MATIC",
        sales_section_title="Why this van works",
        sales_section_blocks=[
            "More than a premium van, this {{brandName}} {{modelVariant}} is a business-ready transport asset built to earn in every season and market.",
            "Ideal for tour operators, professional guides, hotels and growing fleets, it is suited to airport transfers, Gudauri and other ski-resort routes, private tours, corporate delegations, executive meetings, event transport and VIP chauffeur service.",
            "Permanent all-wheel drive provides confidence on wet, snowy and mountain roads when fitted with proper seasonal tyres, while the {{transmission}}, spacious cabin, individual passenger seats, rear climate control and generous luggage capacity keep every journey comfortable and professional.",
            "Its {{colorName}} finish is a commercial advantage: distinctive enough to stand out among ordinary black or white vans, yet refined enough for high-class clients.",
            "For an owner focused on growth and premium bookings, this {{modelName}} combines visibility, versatility and real earning potential.",
        ],
        facts=[
            VehicleFact("wheelbase", "3200 mm", "Wheelbase", Confidence.CONFIRMED, [cebia]),
            VehicleFact("max_permitted_weight", "3100 kg", "Max permitted weight", Confidence.CONFIRMED, [cebia]),
            VehicleFact("steering_side", "Left-hand drive", "Steering", Confidence.CONFIRMED, [cebia]),
            VehicleFact("interior", "Black Santos fabric", "Interior", Confidence.CONFIRMED, [cebia]),
        ],
        documents=[
            VehicleDocument(
                id="cebia-car-history",
                title="Cebia Car History Report",
                path="backend/source/documents/Cebia_Car_History_W1V44781113897712.pdf",
                doc_type="vehicle-history",
                language="en",
                pages=8,
                notes="Primary report used for confirmed factory and history facts.",
            ),
        ],
        unverified_claims=[
            "Some comfort and infotainment features still need official Mercedes data-card verification.",
            "The original mobile.de ad text is missing and should not be treated as source truth.",
        ],
        whatsapp_phone_e164="358451777511",
        call_phone_e164="995598553546",
        copy_phone_e164="995598553546",
        call_phone_display="+995 598 553 546",
        copy_phone_display="+995 598 553 546",
    )
