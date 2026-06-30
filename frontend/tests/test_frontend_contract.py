from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_frontend_fetches_backend_vehicle_payload() -> None:
    script = (ROOT / "frontend" / "assets" / "app.js").read_text()

    assert "/api/vehicle" in script
    assert 'location.port === "8787"' in script
    assert "whatsappPhoneE164" in script
    assert "callPhoneE164" in script
    assert "#hero-title" in script
    assert "wa.me" in script


def test_print_view_is_separate_and_lightweight() -> None:
    html = (ROOT / "frontend" / "print.html").read_text()
    styles = (ROOT / "frontend" / "assets" / "print.css").read_text()

    assert "/assets/print.css" in html
    assert "/assets/app.js" not in html
    assert 'id="print-story-title"' in html
    assert 'id="print-story"' in html
    assert "#print-story > * + *" in styles
    assert "window.print()" in html


def test_frontend_uses_fluid_responsive_sizing_tokens() -> None:
    styles = (ROOT / "frontend" / "assets" / "styles.css").read_text()
    html = (ROOT / "frontend" / "index.html").read_text()

    assert "--page-x: clamp(" in styles
    assert "--type-body: 1rem;" in styles
    assert "--type-h1: clamp(" in styles
    assert "--type-h6: clamp(1.125rem" in styles
    assert "p {\n  font-size: var(--type-body);" in styles
    assert ".hero__status" in styles
    assert ".hero__subtitle" in styles
    assert "oklch(55% 0.26 25 / 0.96)" in styles
    assert "border-radius: 0.24rem;" in styles
    assert "margin: 0;" in styles
    assert "--hero-stage: clamp(" in styles
    assert "--hero-min: min(86dvh" in styles
    assert "repeat(auto-fit, minmax" in styles
    assert "@media (min-width: 58rem)" in styles
    assert '<div class="hero__copy">' in html
    assert '<section class="quick-specs"' in html
    assert '<section class="vehicle-story"' in html
    assert 'id="vehicle-story"' in html
    assert 'id="vehicle-specs"' in html
    assert 'id="vehicle-story-title"' in html
    app_script = (ROOT / "frontend" / "assets" / "app.js").read_text()
    assert "#vehicle-specs" in app_script
    assert "renderSalesCopy" in app_script
    assert "resolveTemplate" in app_script
    assert "margin-top: clamp(1.1rem, 2.3vw, 1.55rem);" in styles
    assert "line-height: 1.82;" in styles
    assert styles.count("@media") <= 3


def test_contact_form_stays_compact_in_hero() -> None:
    styles = (ROOT / "frontend" / "assets" / "styles.css").read_text()
    html = (ROOT / "frontend" / "index.html").read_text()

    assert "--form-max: 21.5rem;" in styles
    assert 'rows="2"' in html
    assert "padding: clamp(0.56rem, 1.8vw, 0.82rem);" in styles
    assert "min-height: clamp(1.95rem, 4dvh, 2.2rem);" in styles
    assert "grid-template-columns: repeat(auto-fit, minmax(min(100%, 9rem), 1fr));" in styles
    assert "Continue in WhatsApp." in html


def test_language_badges_are_present_in_hero() -> None:
    html = (ROOT / "frontend" / "index.html").read_text()
    styles = (ROOT / "frontend" / "assets" / "styles.css").read_text()
    script = (ROOT / "frontend" / "assets" / "app.js").read_text()

    assert 'class="hero__languages"' in html
    assert "For sale" in html
    assert '<h2 class="hero__subtitle" id="hero-subtitle">Used van imported from Europe</h2>' in html
    assert html.index("For sale") < html.index("Used van imported from Europe") < html.index('id="hero-title"')
    assert "flag-icons@7.2.1" in html
    assert "renderLanguageBadges" in script
    assert "KA" in script
    assert "AM" in script
    assert "AZ" in script
    assert "EN" in script
    assert "UA" in script
    assert "KK" in script
    assert "FA" in script
    assert "AR" in script
    assert script.index('code: "KA"') < script.index('code: "AM"') < script.index('code: "AZ"') < script.index('code: "EN"') < script.index('code: "UA"') < script.index('code: "KK"') < script.index('code: "FA"') < script.index('code: "AR"') < script.index('code: "RU"')
    assert ".hero__languages" in styles
    assert "flex-wrap: nowrap" in styles
