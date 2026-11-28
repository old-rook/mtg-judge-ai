from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from html import unescape
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen

RULES_DISCOVERY_URI = "https://magic.wizards.com/en/rules"
OFFICIAL_RULES_HOST = "media.wizards.com"
DISCOVERY_HOST = "magic.wizards.com"

APPROVED_DOWNLOAD_NAME = re.compile(r"(?:^|/)MagicCompRules(?:%20|[-_\s])(\d{8})\.txt$", re.I)
VERSION_TEXT = re.compile(r"\b(?:[A-Z][a-z]+)\s+\d{1,2},\s+(20\d{2})\b")


class UnapprovedRulesSourceError(ValueError):
    """Raised when a rules publication is not from an approved Wizards source."""


class InvalidRulesPublicationError(ValueError):
    """Raised when an official-looking publication fails structural validation."""


@dataclass(frozen=True)
class RulesPublication:
    source_uri: str
    rules_version: str
    retrieved_at: datetime
    sha256: str
    content: bytes


@dataclass(frozen=True)
class RulesRefreshResult:
    active_version: str | None
    publication: RulesPublication | None
    downloaded: bool
    reason: str


def is_approved_rules_uri(uri: str) -> bool:
    """Return whether a URI is an approved official publication or discovery page."""
    parts = urlsplit(uri)
    if parts.scheme != "https" or parts.username or parts.password:
        return False
    host = parts.hostname or ""
    if host == DISCOVERY_HOST:
        return parts.path.rstrip("/") in {"", "/en/rules"}
    if host != OFFICIAL_RULES_HOST:
        return False
    path = unquote(parts.path)
    return bool(
        re.search(
            r"/\d{4}/downloads/(?:MagicCompRules(?:[-_\s]|%20)\d{8}|MagicCompRules\d{8})\.txt$",
            path,
            re.I,
        )
    )


def unquote(value: str) -> str:
    import urllib.parse

    return urllib.parse.unquote(value)


def extract_rules_version(source_uri: str, content: bytes | None = None) -> str:
    uri_decoded = unquote(urlsplit(source_uri).path)
    match = re.search(r"MagicCompRules(?:[-_\s]|%20)?(\d{8})(?:\.txt)?$", uri_decoded, re.I)
    if match:
        compact = match.group(1)
        return f"{compact[:4]}-{compact[4:6]}-{compact[6:]}"
    if content:
        header = content[:4096].decode("utf-8", errors="replace")
        match = re.search(r"Effective\s+([A-Z][a-z]+)\s+\d{1,2},\s+(20\d{2})", header, re.I)
        if match:
            return match.group(1)
    raise InvalidRulesPublicationError(
        "The rules publication does not contain a recognizable version"
    )


def validate_rules_publication(source_uri: str, content: bytes) -> str:
    if not is_approved_rules_uri(source_uri):
        raise UnapprovedRulesSourceError("Rules source is not an approved Wizards publication")
    if not content:
        raise InvalidRulesPublicationError("Rules publication is empty")

    text = content.decode("utf-8", errors="strict")
    required_markers = (
        "Magic: The Gathering",
        "Comprehensive Rules",
        re.compile(r"^\d+\. [^\r\n]+", re.MULTILINE),
    )
    if not all(
        marker.search(text) if isinstance(marker, re.Pattern) else marker in text
        for marker in required_markers
    ):
        raise InvalidRulesPublicationError(
            "Rules publication does not contain the expected Comprehensive Rules structure"
        )
    return extract_rules_version(source_uri, content)


def sha256_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


class RulesSourceAdapter:
    """Discover, validate, compare, and download official Wizards rules."""

    def __init__(
        self,
        discovery_uri: str = RULES_DISCOVERY_URI,
        timeout_seconds: float = 10,
        opener=None,
    ) -> None:
        if not is_approved_rules_uri(discovery_uri):
            raise UnapprovedRulesSourceError("Rules discovery source is not approved")
        self.discovery_uri = discovery_uri
        self.timeout_seconds = timeout_seconds
        self.opener = opener or urlopen

    def discover_publication_uri(self) -> str:
        request = Request(
            self.discovery_uri,
            headers={"Accept": "text/html", "User-Agent": "MTG-Judge-AI rules refresh"},
        )
        with self.opener(request, timeout=self.timeout_seconds) as response:
            html = response.read().decode("utf-8", errors="replace")

        candidates: list[tuple[str, str]] = []
        for raw_uri in re.findall(r'href=["\']([^"\']+)["\']', html, re.I):
            uri = urljoin(self.discovery_uri, unescape(raw_uri))
            if is_approved_rules_uri(uri):
                match = re.search(r"(\d{8})(?:\.txt)?$", unquote(urlsplit(uri).path), re.I)
                if match:
                    candidates.append((match.group(1), uri))
        if not candidates:
            raise InvalidRulesPublicationError(
                "No approved MagicCompRules text publication was found"
            )
        _, uri = max(candidates, key=lambda candidate: candidate[0])
        return uri

    def download_publication(self, source_uri: str) -> RulesPublication:
        if not is_approved_rules_uri(source_uri):
            raise UnapprovedRulesSourceError("Rules source is not an approved Wizards publication")
        request = Request(
            source_uri,
            headers={"Accept": "text/plain", "User-Agent": "MTG-Judge-AI rules refresh"},
        )
        with self.opener(request, timeout=self.timeout_seconds) as response:
            content = response.read()
        version = validate_rules_publication(source_uri, content)
        return RulesPublication(
            source_uri=source_uri,
            rules_version=version,
            retrieved_at=datetime.now(UTC),
            sha256=sha256_bytes(content),
            content=content,
        )

    def refresh(self, active_version: str | None) -> RulesRefreshResult:
        publication_uri = self.discover_publication_uri()
        candidate_version = extract_rules_version(publication_uri)
        if active_version == candidate_version:
            return RulesRefreshResult(
                active_version=active_version,
                publication=None,
                downloaded=False,
                reason="already-current",
            )

        publication = self.download_publication(publication_uri)
        if publication.rules_version != candidate_version:
            raise InvalidRulesPublicationError(
                "Discovered and downloaded rule versions do not match"
            )
        return RulesRefreshResult(
            active_version=publication.rules_version,
            publication=publication,
            downloaded=True,
            reason="new-publication",
        )
