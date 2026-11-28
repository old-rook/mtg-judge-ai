# Comprehensive Rules source and refresh decision

## Approved source

The only approved content source is a plain-text Comprehensive Rules publication
hosted by Wizards of the Coast at `media.wizards.com`. Discovery starts only at
the official rules page at `https://magic.wizards.com/en/rules`.

The source adapter rejects any other discovery host, download host, or mirror.
HTTPS is mandatory, and a publication must match the
`MagicCompRules<YYYYMMDD>.txt` filename convention under a
`/<four-digit-year>/downloads/` path. No unapproved mirror may be used as a
fallback.

## Version and provenance contract

The adapter derives the canonical rules version as `YYYY-MM-DD` from the
eight-digit date in the official filename. Every downloaded publication records:

- `source_uri`: exact approved URL used;
- `rules_version`: canonical publication date;
- `retrieved_at`: UTC retrieval timestamp;
- `sha256`: SHA-256 checksum of the downloaded bytes;
- `content`: downloaded document bytes while validation is in progress.

Persisted ingestion records must retain the URI, version, retrieval timestamp,
and checksum before a rules version can become active.

## Refresh behavior

Refresh discovery checks the official rules page and extracts only approved
`media.wizards.com` text publication links. The highest date among those links is
compared with the locally active verified version. An unchanged version is not
downloaded again.

A newer publication is downloaded once, validated for required structural
markers, and checksummed. The discovered and downloaded versions must match.
Parsing and ingestion only belong to P2; P0-08 does not activate or ingest rules
content. Activation is conditional on successful P2 parsing, validation,
embedding, and database checks.

If discovery, download, parsing, validation, or activation fails, the previous
active verified version remains in use. The adapter never silently substitutes
an old, mirror, or partial document.

## Scryfall usage constraints

Scryfall is used only for card identity, card details, and card-specific
rulings. It is not an authority for the Comprehensive Rules. Card evidence must
remain separate from rules evidence and must include a resolved Scryfall
identity and retrieval metadata.

The planned P1 integration will use `https://api.scryfall.com` over HTTPS,
apply a bounded timeout and retry policy, cache only normalized fields with a
configurable TTL, and identify rate limits and provider failures explicitly.
Raw Scryfall payloads must not be passed wholesale to a model. Production use
must follow Scryfall's documented API guidance and identify the application
with an appropriate contact or User-Agent header when required.
