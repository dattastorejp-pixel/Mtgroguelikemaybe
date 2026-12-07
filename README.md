# Mana Run — MTG Roguelike Prototype

A small, self-contained browser prototype exploring a Slay the Spire-style card roguelike with Magic-inspired cards.

## Run it

Open `index.html` in a modern desktop or mobile browser. No build step or dependencies are required.

## Current prototype

- Start a run with a 40-card collection.
- Draw five cards at the start of each battle.
- Three mana per player turn; draw two more cards at the start of later turns.
- Cards can deal damage, grant guard, or restore health.
- A played player card is permanently removed from the run's available collection.
- Each enemy receives a generated 40-card registered archive and a separate combat deck.
- Enemy cards played during combat are removed from its combat deck, but never from its registered archive.
- After victory, random cards are copied from the original registered archive—including cards the enemy already played—until the player's collection reaches 40, or the archive runs out.
- The next encounter uses a new enemy archetype.

## Important implementation model

The enemy state deliberately keeps two separate collections:

- `enemyRegistered`: immutable source used for post-battle card theft.
- `enemyCombat`: mutable battle deck; played cards are removed from it.

The player's `playerDeck` tracks all cards still available for the run. Drawing moves cards between the draw pile and hand without consuming them; playing a card removes it from `playerDeck` permanently.

## Play-test status

- Manual browser play-test reported by the project owner: **12/12 checks passed**.
- Checks covered the 40-card starting collection, drawing, permanent player-card consumption, mana validation, guard/block, enemy card consumption and intent, victory rewards from the original enemy archive (including cards already played), the 40-card reward cap, defeat handling, and responsive layout.
- This is a user-reported play-test result; no automated test suite or independent cross-browser verification has been run yet.

## Scryfall card catalogue importer

The first data-integration step is an offline importer. It downloads Scryfall's **Oracle Cards** bulk export, filters to ordinary paper card records with a supported single-face layout, and writes a normalized local JSON catalogue. It does not replace the current demo deck or make imported cards playable yet.

### Run the importer

```bash
python -m pip install -r requirements.txt
python tools/import_scryfall.py
```

The generated file is `data/cards.json`. It is intentionally excluded from Git because the complete catalogue is large; regenerate it locally when needed. The importer discovers the current download URL from Scryfall's bulk-data metadata instead of hard-coding a dated URL. It prefers the JSONL export when offered and supports the legacy JSON-array format with the streaming `ijson` dependency.

Each normalized record retains identifiers, name, mana cost/value, colors and color identity, type line, Oracle text, power/toughness, keywords, rarity, set/collector number, image URL, and Scryfall page URL. Treat imported Oracle text as reference data only: the game must explicitly map supported patterns to its own effects before a card can enter a playable deck.

Scryfall asks applications to identify themselves with a User-Agent, respect API rate limits, and cache bulk data rather than repeatedly querying individual cards. This importer makes one metadata request and one bulk-file download per run. Review Scryfall's current API documentation and applicable Fan Content Policy before distributing the project or card imagery.

## Current limitations

This is a gameplay prototype, not a complete MTG rules engine. It uses original placeholder card names and simplified effects. It does not yet import Scryfall data, reproduce full Oracle text, implement the stack/priority, lands, complex creature combat, a map, shops, relics, or persistent save files.

## Planned next steps

1. Validate and improve the combat loop and deck accounting.
2. Add a Scryfall bulk-data importer and local card catalogue.
3. Map supported card characteristics to a safe, explicit effect system.
4. Add enemy archetype deck-building rules and encounter progression.
5. Add a branching roguelike map, rewards, relics, and run persistence.

## Legal note

This is an unofficial fan-made prototype and is not affiliated with, endorsed, sponsored, or specifically approved by Wizards of the Coast. Magic: The Gathering is a trademark of Wizards of the Coast. Current placeholder cards are original demo content. Before using third-party card data or artwork in a distributed build, review the applicable data-source terms, intellectual-property rules, and attribution requirements.
