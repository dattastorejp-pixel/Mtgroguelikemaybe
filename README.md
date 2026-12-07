# Mana Run — MTG Roguelike Prototype

A small, self-contained browser prototype exploring a Slay the Spire-style card roguelike with Magic-inspired cards.

## Run it

Open `index.html` in a modern desktop or mobile browser. No build step or dependencies are required. The Scryfall catalogue browser is available from the home screen; import your generated `cards.json` file there.

## Current prototype

- Start a run with a 40-card collection.
- Draw five cards at the start of each battle.
- Each generated 40-card deck contains 24 spells and 16 basic lands.
- Play at most one land from your hand each turn; lands remain on the battlefield and can be tapped once per turn to produce their matching color of mana.
- Spell costs use colored mana symbols plus generic costs (for example, `{1}{R}`); tap lands to add mana to your pool, then play a spell when its cost can be paid. Unspent mana empties at the end of your turn.
- Draw two more cards at the start of later turns.
- Cards can deal damage, grant guard, or restore health.
- A played player card is permanently removed from the run's available collection.
- Each enemy receives a generated 40-card registered archive and a separate combat deck.
- Enemy cards played during combat are removed from its combat deck, but never from its registered archive.
- After victory, reward theft fills the player's land count toward 16 first. Remaining slots are filled by a random sample of the enemy's nonland creatures and spells, preserving the archive's creature-to-spell mix as a natural random ratio. If a category is exhausted, remaining archive cards can fill the gap. Rewards stop at 40 cards or when the archive runs out; cards already played by the enemy remain eligible.
- Victory gold is awarded by encounter tier: first/easy 8, second/normal 10, hard 15, every third/elite 20, and every fifth/boss 30 (boss reward takes priority). Gold carries between shops.
- Every victory is followed by a shop with five randomized card offers. Basic lands cost 2 gold; common spells 3; common creatures 4; uncommon 6; rare 10; epic 15; legendary 25.
- Shop purchases are unlimited by deck size or deck capacity; gold is the only purchase restriction. Purchased cards can take the deck above 40 (for example, 50/40).
- The shop rerolls its full stock for 2, 4, 6, 8… gold per reroll. Frozen offers remain in place through rerolls; freezing is free. Reroll cost resets at the next shop.
- A permanent run upgrade increases the displayed deck-capacity stat by 1 for cumulative costs of 1, 3, 6, 10, 15… gold. Capacity is a progression stat only and does not restrict purchases or increase the enemy-steal target.
- The enemy-steal reward remains capped at 40 cards: if the player's deck is 40 or more, no cards are stolen; if below 40, only enough are stolen to reach 40, prioritizing lands toward 16 first.
- The next encounter uses a new enemy archetype.

## Run traits

- A run begins with a draft of three random passive traits; choose one before the first battle.
- After every five victories (5, 10, 15, 20, etc.), choose one additional trait from three new options before entering the shop.
- The initial pool contains 60 unique traits across Common, Rare, Epic, and Legendary rarities. Owned traits are excluded from later drafts.
- Trait rarity is weighted: Common 50%, Rare 30%, Epic 15%, Legendary 5%. If a rarity is exhausted, the draft falls back to another available trait.
- Traits remain active for the run and are shown in the battle sidebar.
- Landfall deals exactly 1 damage when a land is played from hand onto the battlefield. Tapping or untapping lands never triggers it. Leyline Touch's starting land does not count as a land play.
- Arcane Scavenger's bonus stolen cards can exceed deck capacity.

## Important implementation model

The enemy state deliberately keeps two separate collections:

- `enemyRegistered`: immutable source used for post-battle card theft.
- `enemyCombat`: mutable battle deck; played cards are removed from it.

The player's `playerDeck` tracks all cards still available for the run. Drawing moves cards between the draw pile and hand without consuming them. Playing a spell removes it from `playerDeck` permanently; playing a land also removes it from `playerDeck`, but the land remains on the battlefield as a reusable mana source. Enemy lands work the same way for the simplified opponent AI.

## Play-test status

- Manual browser play-test reported by the project owner: **12/12 checks passed**.
- Checks covered the 40-card starting collection, drawing, permanent player-card consumption, colored mana payment, land limits and tapping, guard/block, enemy card consumption and intent, victory rewards from the original enemy archive (including cards already played), the 40-card reward cap, defeat handling, and responsive layout.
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

## Scryfall catalogue browser

The home screen now includes a **Card collection** browser. Choose the generated `data/cards.json` file to browse the imported catalogue by card name, Oracle text, color identity, and card type. Results are paginated and card images load only for visible results. The browser attempts to save the imported catalogue in IndexedDB so it can be restored on later visits in the same browser.

The project owner successfully ran the importer in Termux and reported **31,882 paper cards** written to a 22 MB `data/cards.json` file on 2026-12-07. This confirms the importer works in that Termux environment; the browser feature still needs hands-on testing on the target Android browser.

### Importing from Termux on Android

After the importer completes, make the file visible to Android's file picker:

```bash
termux-setup-storage
cp ~/Mtgroguelikemaybe/data/cards.json ~/storage/shared/Download/mana-run-cards.json
```

Grant Termux storage permission when Android prompts. To serve the game locally from Termux, run `cd ~/Mtgroguelikemaybe && python -m http.server 8000`, then visit `http://127.0.0.1:8000` in your Android browser while the server is running. Choose **Card collection**, and select `mana-run-cards.json` from Downloads. The catalogue stays local to that browser profile; the large JSON file is not committed to Git.

## Current limitations

This is a gameplay prototype, not a complete MTG rules engine. It uses original placeholder playable cards and simplified effects. Scryfall data is available in a separate reference catalogue but is not yet used to build playable decks. The game does not reproduce full Oracle rules, implement the stack/priority, mana abilities beyond basic lands, complex creature combat, a map, shops, relics, or persistent run saves. The current mana implementation is a simplified colored-mana system rather than a complete rules-compliant mana engine.

## Planned next steps

1. Validate and improve the combat loop and deck accounting.
2. Validate the Scryfall card catalogue browser on Android and desktop browsers.
3. Add creature permanents, tap/untap abilities, and a deliberately limited set of safe, explicit playable effects (starting with Garth One-Eye).
4. Add enemy archetype deck-building rules and encounter progression.
5. Add a branching roguelike map, rewards, relics, and run persistence.

## Legal note

This is an unofficial fan-made prototype and is not affiliated with, endorsed, sponsored, or specifically approved by Wizards of the Coast. Magic: The Gathering is a trademark of Wizards of the Coast. Current placeholder cards are original demo content. Before using third-party card data or artwork in a distributed build, review the applicable data-source terms, intellectual-property rules, and attribution requirements.
