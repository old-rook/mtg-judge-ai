from datetime import UTC
from io import BytesIO

import pytest

from app.rules.source import (
    InvalidRulesPublicationError,
    RulesSourceAdapter,
    UnapprovedRulesSourceError,
    is_approved_rules_uri,
    sha256_bytes,
    validate_rules_publication,
)

OFFICIAL_URI = "https://media.wizards.com/2025/downloads/MagicCompRules%2020251003.txt"
OFFICIAL_HTML = f'<html><a href="{OFFICIAL_URI}">Comprehensive Rules</a></html>'
VALID_RULES = (
    b"Magic: The Gathering Comprehensive Rules\nEffective October 3, 2025\n\n1. Game Concepts\n"
)


class FakeResponse(BytesIO):
    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, *args: object) -> None:
        self.close()


def fake_opener(_request: object, timeout: float = 10) -> FakeResponse:
    assert timeout == 10
    return FakeResponse(OFFICIAL_HTML.encode())


def test_approved_source_and_mirror_rejection() -> None:
    assert is_approved_rules_uri(OFFICIAL_URI)
    assert not is_approved_rules_uri("https://example.com/MagicCompRules20251003.txt")
    assert not is_approved_rules_uri(
        "https://media.wizards.com.evil.example/MagicCompRules20251003.txt"
    )


def test_unapproved_download_is_rejected() -> None:
    adapter = RulesSourceAdapter(opener=fake_opener)
    with pytest.raises(UnapprovedRulesSourceError):
        adapter.download_publication("https://example.com/rules.txt")


def test_unchanged_publication_is_not_downloaded() -> None:
    publication_calls: list[object] = []

    def opener(request: object, timeout: float = 10) -> FakeResponse:
        publication_calls.append(request)
        return FakeResponse(OFFICIAL_HTML.encode())

    adapter = RulesSourceAdapter(opener=opener)
    result = adapter.refresh(active_version="2025-10-03")

    assert not result.downloaded
    assert result.publication is None
    assert result.reason == "already-current"
    assert len(publication_calls) == 1


def test_new_publication_is_downloaded_and_provenance_recorded() -> None:
    def opener(request: object, timeout: float = 10) -> FakeResponse:
        full_url = request.full_url
        if full_url.endswith("/en/rules"):
            return FakeResponse(OFFICIAL_HTML.encode())
        return FakeResponse(VALID_RULES)

    adapter = RulesSourceAdapter(opener=opener)
    result = adapter.refresh(active_version="2025-09-26")

    assert result.downloaded
    assert result.active_version == "2025-10-03"
    assert result.publication is not None
    assert result.publication.source_uri == OFFICIAL_URI
    assert result.publication.sha256 == sha256_bytes(VALID_RULES)
    assert result.publication.retrieved_at.tzinfo is UTC


def test_invalid_publication_is_rejected() -> None:
    with pytest.raises(InvalidRulesPublicationError):
        validate_rules_publication(OFFICIAL_URI, b"not the comprehensive rules")
