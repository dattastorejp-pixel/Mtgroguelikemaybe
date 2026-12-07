#!/usr/bin/env python3
"""Download and normalize Scryfall Oracle Cards bulk data for Mana Run.

Usage:
  python tools/import_scryfall.py
  python tools/import_scryfall.py --output data/cards.json

The importer reads the bulk URL from Scryfall's /bulk-data metadata endpoint.
It prefers the JSONL export when present and supports the legacy JSON-array
export. No API key is required. The full source dump is never committed.
"""
from __future__ import annotations

import argparse
import gzip
import json
import sys
import urllib.request
from pathlib import Path
from typing import Iterable, Iterator, Any

API_URL = "https://api.scryfall.com/bulk-data"
USER_AGENT = "ManaRunPrototype/0.2 (Scryfall bulk importer)"
ALLOWED_LAYOUTS = {"normal"}
EXCLUDED_TYPES = {"token", "emblem", "scheme", "plane", "phenomenon", "vanguard", "conspiracy"}
ALLOWED_CARD_TYPES = {"Creature", "Instant", "Sorcery", "Enchantment", "Artifact", "Battle", "Planeswalker", "Land"}

def request(url: str) -> bytes:
    req = urllib.request.Request(url, headers={
        "User-Agent": USER_AGENT,
        "Accept": "application/json;q=0.9,*/*;q=0.8",
    })
    with urllib.request.urlopen(req, timeout=120) as response:
        return response.read()

def iter_json_array(stream: Any) -> Iterator[dict]:
    try:
        import ijson  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "This Scryfall export is a legacy JSON array. Install requirements.txt "
            "(pip install -r requirements.txt) to stream it safely."
        ) from exc
    yield from ijson.items(stream, "item")

def open_bulk(raw: bytes) -> Any:
    import io
    if raw[:2] == b"\x1f\x8b":
        return gzip.GzipFile(fileobj=io.BytesIO(raw))
    return io.BytesIO(raw)

def iter_cards(raw: bytes) -> Iterator[dict]:
    import io
    stream = open_bulk(raw)
    # Newer JSONL exports contain one card object per line; legacy exports
    # contain a single JSON array. Detect the payload, not the URL suffix.
    first = stream.read(1)
    while first in (b" ", b"\n", b"\r", b"\t"):
        first = stream.read(1)
    stream.seek(0)
    if first == b"{":
        for line in stream:
            line = line.strip()
            if line:
                yield json.loads(line)
    elif first == b"[":
        yield from iter_json_array(stream)
    else:
        raise ValueError("Unrecognized Scryfall bulk payload format")

def is_catalogue_card(card: dict) -> bool:
    if card.get("layout") not in ALLOWED_LAYOUTS:
        return False
    if "paper" not in card.get("games", []):
        return False
    if card.get("promo", False) and not card.get("name"):
        return False
    type_line = card.get("type_line", "")
    parts = type_line.split(" — ", 1)
    card_types = set(parts[0].split())
    if card_types & EXCLUDED_TYPES:
        return False
    return bool(card_types & ALLOWED_CARD_TYPES)

def normalize(card: dict) -> dict:
    images = card.get("image_uris") or {}
    return {
        "id": card.get("id"),
        "oracle_id": card.get("oracle_id"),
        "name": card.get("name"),
        "mana_cost": card.get("mana_cost", ""),
        "cmc": card.get("cmc", 0),
        "colors": card.get("colors", []),
        "color_identity": card.get("color_identity", []),
        "type_line": card.get("type_line", ""),
        "oracle_text": card.get("oracle_text", ""),
        "power": card.get("power"),
        "toughness": card.get("toughness"),
        "keywords": card.get("keywords", []),
        "rarity": card.get("rarity"),
        "set": card.get("set"),
        "collector_number": card.get("collector_number"),
        "image": images.get("normal") or images.get("large") or images.get("small"),
        "scryfall_uri": card.get("scryfall_uri"),
    }

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="data/cards.json", help="Output catalogue path")
    args = parser.parse_args()

    print("Discovering Scryfall Oracle Cards bulk export...")
    metadata = json.loads(request(API_URL))
    entries = metadata.get("data", [])
    bulk = next((item for item in entries if item.get("type") == "oracle_cards"), None)
    if not bulk:
        raise RuntimeError("Scryfall did not return an oracle_cards bulk export")

    url = bulk.get("jsonl_download_uri") or bulk.get("download_uri")
    if not url:
        raise RuntimeError("Oracle Cards export has no supported download URL")
    print(f"Downloading {bulk.get('name', 'Oracle Cards')} ({bulk.get('updated_at', 'unknown date')})...")
    raw = request(url)

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with output.open("w", encoding="utf-8") as handle:
        handle.write("[\n")
        for card in iter_cards(raw):
            if not is_catalogue_card(card):
                continue
            if count:
                handle.write(",\n")
            json.dump(normalize(card), handle, ensure_ascii=False, separators=(",", ":"))
            count += 1
        handle.write("\n]\n")

    print(f"Imported {count:,} paper cards into {output}")
    print("Note: imported card data is a catalogue, not proof that a card is implemented by the game engine.")
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Import failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
