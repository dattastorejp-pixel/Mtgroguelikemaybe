# Mana Run — MTG Roguelike Prototype

A small, self-contained browser prototype exploring a Slay the Spire-style card roguelike with Magic-inspired cards.

## Run it

Open `index.html` in a modern desktop or mobile browser. No build step or dependencies are required. The Scryfall catalogue browser is available from the home screen; import your generated `cards.json` file there.

## Current prototype

- Start either the original demo run or a **Real Card Run** built from imported Scryfall card data.
- Both modes start with a 40-card collection: 24 nonlands and 16 basic lands.
- Draw five cards at the start of each battle.
- Demo decks contain 24 placeholder spells; Real Card Run decks contain 12 supported real creatures, 12 supported real noncreature cards, and 16 matching basic lands.
- Play at most one land from your hand each turn; lands remain on the battlefield and can be tapped once per turn to produce their matching color of mana.
- Spell costs use colored mana symbols plus generic costs (for example, `{1}{R}`); tap lands to add mana to your pool, then play a spell when its cost can be paid. Unspent mana empties at the end of your turn.
- Draw two more cards at the start of later turns.
- Cards can deal damage, grant guard, or restore health.
- Playing a player card uses it for the current battle only. All cards return to the deck after victory.
- Each enemy receives a generated 40-card registered archive and a separate combat deck.
- Enemy cards played during combat are removed from its combat deck, but never from its registered archive.
- After every victory, steal exactly 5 random cards from the enemy's original archive: 2 lands and 3 nonlands. Cards played by the enemy remain eligible because theft samples from the original archive.
- Then choose exactly 2 lands and 3 nonlands from your own deck to remove. The five-for-five exchange keeps the deck size stable; cards played during the battle return before this selection. The shop follows the removal step.
- Victory gold is awarded by encounter tier: first/easy 8, second/normal 10, hard 15, every third/elite 20, and every fifth/boss 30 (boss reward takes priority). Gold carries between shops.
- Every victory is followed by a shop with five randomized card offers. Basic lands cost 2 gold; common spells 3; common creatures 4; uncommon 6; rare 10; epic 15; legendary 25.
- Shop purchases are unlimited by deck size or deck capacity; gold is the only purchase restriction. Purchased cards can take the deck above 40 (for example, 50/40).
- The shop rerolls its full stock for 2, 4, 6, 8… gold per reroll. Frozen offers remain in place through rerolls; freezing is free. Reroll cost resets at the next shop.
- A permanent run upgrade increases the displayed deck-capacity stat by 1 for cumulative costs of 1, 3, 6, 10, 15… gold. Capacity is a progression stat only and does not restrict purchases or increase the enemy-steal target.
- Victory theft is a fixed 2-land/3-nonland exchange and is not controlled by deck capacity. Shop purchases can still increase deck size; the next victory still exchanges exactly five cards.
- The next encounter uses a new enemy archetype.

## Run traits

- A run begins with a draft of three random passive traits; choose one before the first battle.
- After every five victories (5, 10, 15, 20, etc.), choose one additional trait from three new options before entering the shop.
- The initial pool contains 60 unique traits across Common, Rare, Epic, and Legendary rarities. Owned traits are excluded from later drafts.
- Trait rarity is weighted: Common 50%, Rare 30%, Epic 15%, Legendary 5%. If a rarity is exhausted, the draft falls back to another available trait.
- Traits remain active for the run and are shown in the battle sidebar.
- Landfall deals exactly 1 damage when a land is played from hand onto the battlefield. Tapping or untapping lands never triggers it. Leyline Touch's starting land does not count as a land play.
- Arcane Scavenger's bonus stolen cards can exceed deck capacity.

## Real Card Run — first playable pass

Choose **Begin a real card run** on the home screen after importing the Scryfall catalogue in the same browser. The game restores the saved catalogue from IndexedDB when possible.

- The game filters the imported records to cards with supported mana costs and effects. It selects a two-color identity and generates 24 real nonland cards plus 16 matching basic lands.
- Enemy archives use real cards from the same run colors. The enemy's original archive remains separate from its mutable combat deck, so cards played by the enemy can still be stolen after victory.
- The existing reward, shop, trait, gold, and deck-capacity systems are shared with Real Card Run. The shop can offer any supported playable card from the imported catalogue, regardless of your or the enemy's color identity, plus basic lands of all five colors. Off-color purchases may be difficult to cast until you acquire matching lands.
- Supported Oracle abilities currently include creature lifelink (heal based on damage dealt), simple creature enter-the-battlefield draw triggers, draw-card spells, random discard effects, and mill effects (removing cards from the battle draw pile). Random discard and mill are simplified duel translations; unsupported or complex abilities remain excluded rather than being guessed.
- Real card names, mana costs, Scryfall artwork, rarity, and original Oracle text are retained. Hover a card in your hand to read its original Oracle text.
- Creatures with numeric power/toughness (within the initial supported range) become one-shot combat cards: power deals damage and toughness grants Guard. They do not remain as battlefield permanents yet.
- Simple noncreature cards are mapped from numeric Oracle patterns: direct damage, life gain, damage prevention, and +N/+N buffs (mapped to Guard).
- Complex or unsupported cards are excluded from generated decks for now. Unsupported mana symbols (such as hybrid, phyrexian, X, or colorless costs), variable stats, triggered/activated abilities, and multi-mode effects are not executed. The collection browser still shows all imported cards for reference.
- This is a deliberately simplified combat translation, not a full Magic rules engine. Card effects are not inferred from arbitrary Oracle text; only the explicit patterns above are mapped.

The original placeholder-card mode remains available through **Begin a run**.

## Important implementation model

The enemy state deliberately keeps two separate collections:

- `enemyRegistered`: immutable source used for post-battle card theft.
- `enemyCombat`: mutable battle deck; played cards are removed from it.

The player's `playerDeck` is the persistent run collection. Drawing and playing cards only move/use battle copies; the original collection is preserved for the next battle. After victory, five random enemy cards (2 lands and 3 nonlands) are added, then the player selects five cards to remove (2 lands and 3 nonlands). Enemy lands work the same way for the simplified opponent AI.

## Play-test status

- Manual browser play-test reported by the project owner: **12/12 checks passed**.
- The original demo-mode checks covered the 40-card starting collection, drawing, colored mana payment, land limits and tapping, guard/block, enemy card consumption and intent, victory rewards, defeat handling, and responsive layout. The fixed 2-land/3-nonland victory exchange and removal-selection screen have been added but still need browser gameplay testing. Real Card Run has not yet been play-tested.
- This is a user-reported play-test result; no automated test suite or independent cross-browser verification has been run yet.

## Scryfall card catalogue importer

The first data-integration step is an offline importer. It downloads Scryfall's **Oracle Cards** bulk export, filters to ordinary paper card records with a supported single-face layout, and writes a normalized local JSON catalogue. It does not replace the current demo deck or make imported cards playable yet.

### Run the importer

```bash
python -m pip install -r requirements.txt
python tools/import_scryfall.py
```

The generated file is `data/cards.json`. It is intentionally excluded from Git because the complete catalogue is large; regenerate it locally when needed. The importer discovers the current download URL from Scryfall's bulk-data metadata instead of hard-coding a dated URL. It prefers the JSONL export when offered and supports the legacy JSON-array format with the streaming `ijson` dependency.

Each normalized record retains identifiers, name, mana cost/value, colors and color identity, type line, Oracle text, power/toughness, keywords, rarity, set/collector number, image URL, and Scryfall page URL. Real Card Run explicitly maps a small, documented subset of this data to simplified combat effects; all other Oracle text remains reference-only.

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

This is a gameplay prototype, not a complete MTG rules engine. The original placeholder mode remains available, and Real Card Run now uses a limited subset of imported Scryfall cards. The game does not reproduce full Oracle rules, the stack/priority, complex creature combat or permanent creature boards, a branching map, relics, or persistent run saves. Mana payment is a simplified colored-mana system rather than a complete rules-compliant engine.

## Planned next steps

1. Test Real Card Run with the imported catalogue on Android and desktop browsers.
2. Expand the explicit damage, healing, and Guard mappings while keeping unsupported Oracle abilities inert.
3. Add creature permanents, combat interactions, and tap/untap abilities.
4. Add a branching roguelike map, relics, and run persistence.

## Legal note

This is an unofficial fan-made prototype and is not affiliated with, endorsed, sponsored, or specifically approved by Wizards of the Coast. Magic: The Gathering is a trademark of Wizards of the Coast. Current placeholder cards are original demo content. Before using third-party card data or artwork in a distributed build, review the applicable data-source terms, intellectual-property rules, and attribution requirements.
