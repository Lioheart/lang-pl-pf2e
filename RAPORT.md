# Stan polskiego tłumaczenia

Foundry 14.371 · PF2e 8.7.2 · [Postęp tłumaczenia](POSTEP.md)

Interfejs systemu zawiera **12406** pól tekstowych. W **11807** polska wartość różni się od angielskiej. W **599** jest identyczna.

| Źródło | Tłumaczenie | Wpisy | EN = PL |
|---|---|---:|---:|
| [`en.json`](lang/en/en.json) | [`pl.json`](lang/pl/pl.json) | 5908 | 372 |
| [`action-en.json`](lang/en/action-en.json) | [`action-pl.json`](lang/pl/action-pl.json) | 685 | 0 |
| [`re-en.json`](lang/en/re-en.json) | [`re-pl.json`](lang/pl/re-pl.json) | 5526 | 223 |
| [`kingmaker-en.json`](lang/en/kingmaker-en.json) | [`kingmaker-pl.json`](lang/pl/kingmaker-pl.json) | 287 | 4 |

Licznik przed ukośnikiem oznacza teksty identyczne z EN. Mianownik obejmuje wszystkie niepuste teksty danego typu. Równość może oznaczać brak przekładu, nazwę własną, wspólny termin, liczbę lub kod. Różnica nie przesądza o jakości ani kompletności przekładu.

Kolumna **Opisy do przeglądu** obejmuje opisy, których tekst poza znacznikami, makrami i podpisami łączy jest taki sam w obu językach. Uwzględnia m.in. angielskie zdania z polskimi nazwami w odsyłaczach. Ta liczba częściowo pokrywa się z kolumną „Opisy EN = PL”.

Pusta kolejka oznacza, że nie znaleziono opisów z niezmienioną prozą. Test nie wykrywa wszystkich pojedynczych zwrotów angielskich, błędów znaczeniowych ani usterek stylistycznych. Szczegóły metody przekładu i ograniczenia opisuje [README](README.md).

Nazwy i opisy obejmują tylko dokumenty główne. Ostatnia kolumna uwzględnia również elementy osadzone, notatki, reguły, strony dzienników, wyniki tabel i nazwy folderów. Pomija mapowania Babele oraz osobny plik folderów systemu. Wiersz z 0 / 0 oznacza brak takiego pola, np. aktorzy mają notatki zamiast głównego opisu.

W [instrukcji](README.md) podano polecenia generujące szczegółowe listy TSV. Tłumaczenia dodatków znajdują się w [osobnym repozytorium](https://github.com/Lioheart/lang-pl-addons-pf2e).

## System (100 kompendiów)

| Plik | Dokumenty | Nazwy EN = PL | Opisy EN = PL | Opisy do przeglądu | Wszystkie pola EN = PL |
|---|---:|---:|---:|---:|---:|
| **Razem** | 30413 | 6771 / 30413 | 19 / 21926 | 0 | 58587 / 199230 |
| [`pf2e.abomination-vaults-bestiary`](lang/pl/compendium/pf2e.abomination-vaults-bestiary.json) | 112 | 41 / 112 | 0 / 0 | 0 | 387 / 2576 |
| [`pf2e.action-macros`](lang/pl/compendium/pf2e.action-macros.json) | 71 | 0 / 71 | 0 / 0 | 0 | 0 / 72 |
| [`pf2e.actionspf2e`](lang/pl/compendium/pf2e.actionspf2e.json) | 592 | 0 / 592 | 0 / 592 | 0 | 35 / 1416 |
| [`pf2e.adventure-specific-actions`](lang/pl/compendium/pf2e.adventure-specific-actions.json) | 208 | 0 / 208 | 0 / 208 | 0 | 0 / 426 |
| [`pf2e.age-of-ashes-bestiary`](lang/pl/compendium/pf2e.age-of-ashes-bestiary.json) | 130 | 127 / 130 | 0 / 0 | 0 | 1424 / 2935 |
| [`pf2e.agents-of-edgewatch-bestiary`](lang/pl/compendium/pf2e.agents-of-edgewatch-bestiary.json) | 184 | 181 / 184 | 0 / 0 | 0 | 1863 / 3808 |
| [`pf2e.ancestries`](lang/pl/compendium/pf2e.ancestries.json) | 54 | 33 / 54 | 0 / 54 | 0 | 33 / 109 |
| [`pf2e.ancestryfeatures`](lang/pl/compendium/pf2e.ancestryfeatures.json) | 56 | 0 / 56 | 0 / 56 | 0 | 22 / 154 |
| [`pf2e.backgrounds`](lang/pl/compendium/pf2e.backgrounds.json) | 547 | 2 / 547 | 0 / 547 | 0 | 19 / 1581 |
| [`pf2e.bastion-of-blasphemies-bestiary`](lang/pl/compendium/pf2e.bastion-of-blasphemies-bestiary.json) | 90 | 90 / 90 | 0 / 0 | 0 | 691 / 1312 |
| [`pf2e.battlecry-bestiary`](lang/pl/compendium/pf2e.battlecry-bestiary.json) | 55 | 0 / 55 | 0 / 0 | 0 | 37 / 909 |
| [`pf2e.bestiary-ability-glossary-srd`](lang/pl/compendium/pf2e.bestiary-ability-glossary-srd.json) | 55 | 1 / 55 | 3 / 11 | 0 | 4 / 67 |
| [`pf2e.bestiary-effects`](lang/pl/compendium/pf2e.bestiary-effects.json) | 720 | 0 / 720 | 0 / 713 | 0 | 26 / 1485 |
| [`pf2e.bestiary-family-ability-glossary`](lang/pl/compendium/pf2e.bestiary-family-ability-glossary.json) | 487 | 0 / 487 | 0 / 487 | 0 | 15 / 1060 |
| [`pf2e.blog-bestiary`](lang/pl/compendium/pf2e.blog-bestiary.json) | 31 | 19 / 31 | 0 / 0 | 0 | 60 / 551 |
| [`pf2e.blood-lords-bestiary`](lang/pl/compendium/pf2e.blood-lords-bestiary.json) | 191 | 181 / 191 | 0 / 0 | 0 | 1785 / 3837 |
| [`pf2e.book-of-the-dead-bestiary`](lang/pl/compendium/pf2e.book-of-the-dead-bestiary.json) | 104 | 87 / 104 | 0 / 0 | 0 | 880 / 1836 |
| [`pf2e.boons-and-curses`](lang/pl/compendium/pf2e.boons-and-curses.json) | 247 | 0 / 247 | 0 / 247 | 0 | 0 / 495 |
| [`pf2e.campaign-effects`](lang/pl/compendium/pf2e.campaign-effects.json) | 76 | 0 / 76 | 0 / 76 | 0 | 6 / 180 |
| [`pf2e.classes`](lang/pl/compendium/pf2e.classes.json) | 29 | 3 / 29 | 0 / 29 | 0 | 3 / 63 |
| [`pf2e.classfeatures`](lang/pl/compendium/pf2e.classfeatures.json) | 882 | 9 / 882 | 1 / 882 | 0 | 35 / 1804 |
| [`pf2e.claws-of-the-tyrant-bestiary`](lang/pl/compendium/pf2e.claws-of-the-tyrant-bestiary.json) | 42 | 40 / 42 | 0 / 0 | 0 | 306 / 587 |
| [`pf2e.conditionitems`](lang/pl/compendium/pf2e.conditionitems.json) | 43 | 0 / 43 | 0 / 42 | 0 | 0 / 86 |
| [`pf2e.criticaldeck`](lang/pl/compendium/pf2e.criticaldeck.json) | 106 | 0 / 106 | 0 / 0 | 0 | 0 / 319 |
| [`pf2e.crown-of-the-kobold-king-bestiary`](lang/pl/compendium/pf2e.crown-of-the-kobold-king-bestiary.json) | 42 | 39 / 42 | 0 / 0 | 0 | 277 / 546 |
| [`pf2e.curtain-call-bestiary`](lang/pl/compendium/pf2e.curtain-call-bestiary.json) | 74 | 72 / 74 | 0 / 0 | 0 | 697 / 1399 |
| [`pf2e.dawn-of-the-frogs`](lang/pl/compendium/pf2e.dawn-of-the-frogs.json) | 18 | 17 / 18 | 0 / 0 | 0 | 74 / 187 |
| [`pf2e.deities`](lang/pl/compendium/pf2e.deities.json) | 483 | 387 / 483 | 0 / 483 | 0 | 387 / 1002 |
| [`pf2e.equipment-effects`](lang/pl/compendium/pf2e.equipment-effects.json) | 773 | 0 / 773 | 0 / 773 | 0 | 14 / 1590 |
| [`pf2e.equipment-srd`](lang/pl/compendium/pf2e.equipment-srd.json) | 6005 | 68 / 6005 | 15 / 5806 | 0 | 173 / 12061 |
| [`pf2e.extinction-curse-bestiary`](lang/pl/compendium/pf2e.extinction-curse-bestiary.json) | 162 | 160 / 162 | 0 / 0 | 0 | 1600 / 3433 |
| [`pf2e.fall-of-plaguestone-bestiary`](lang/pl/compendium/pf2e.fall-of-plaguestone-bestiary.json) | 24 | 21 / 24 | 0 / 0 | 0 | 116 / 240 |
| [`pf2e.familiar-abilities`](lang/pl/compendium/pf2e.familiar-abilities.json) | 117 | 0 / 117 | 0 / 117 | 0 | 0 / 238 |
| [`pf2e.feat-effects`](lang/pl/compendium/pf2e.feat-effects.json) | 878 | 0 / 878 | 0 / 876 | 0 | 28 / 1878 |
| [`pf2e.feats-srd`](lang/pl/compendium/pf2e.feats-srd.json) | 6486 | 10 / 6486 | 0 / 6486 | 0 | 200 / 18494 |
| [`pf2e.feybound-bestiary`](lang/pl/compendium/pf2e.feybound-bestiary.json) | 87 | 74 / 87 | 0 / 0 | 0 | 769 / 1538 |
| [`pf2e.fists-of-the-ruby-phoenix-bestiary`](lang/pl/compendium/pf2e.fists-of-the-ruby-phoenix-bestiary.json) | 138 | 135 / 138 | 0 / 0 | 0 | 1700 / 3378 |
| [`pf2e.gatewalkers-bestiary`](lang/pl/compendium/pf2e.gatewalkers-bestiary.json) | 89 | 86 / 89 | 0 / 0 | 0 | 612 / 1116 |
| [`pf2e.hazards`](lang/pl/compendium/pf2e.hazards.json) | 53 | 0 / 53 | 0 / 0 | 0 | 1 / 414 |
| [`pf2e.hellbreakers-bestiary`](lang/pl/compendium/pf2e.hellbreakers-bestiary.json) | 78 | 76 / 78 | 0 / 0 | 0 | 556 / 1100 |
| [`pf2e.hells-destiny-bestiary`](lang/pl/compendium/pf2e.hells-destiny-bestiary.json) | 111 | 110 / 111 | 0 / 0 | 0 | 894 / 1892 |
| [`pf2e.heritages`](lang/pl/compendium/pf2e.heritages.json) | 357 | 17 / 357 | 0 / 357 | 0 | 244 / 1120 |
| [`pf2e.howl-of-the-wild-bestiary`](lang/pl/compendium/pf2e.howl-of-the-wild-bestiary.json) | 76 | 15 / 76 | 0 / 0 | 0 | 636 / 1101 |
| [`pf2e.iconics`](lang/pl/compendium/pf2e.iconics.json) | 90 | 6 / 90 | 0 / 0 | 0 | 285 / 2070 |
| [`pf2e.journals`](lang/pl/compendium/pf2e.journals.json) | 7 | 0 / 7 | 0 / 0 | 0 | 101 / 1082 |
| [`pf2e.kingmaker-bestiary`](lang/pl/compendium/pf2e.kingmaker-bestiary.json) | 254 | 73 / 254 | 0 / 22 | 0 | 1021 / 5815 |
| [`pf2e.kingmaker-features`](lang/pl/compendium/pf2e.kingmaker-features.json) | 132 | 0 / 132 | 0 / 132 | 0 | 0 / 294 |
| [`pf2e.lost-omens-bestiary`](lang/pl/compendium/pf2e.lost-omens-bestiary.json) | 410 | 380 / 410 | 0 / 0 | 0 | 5345 / 10327 |
| [`pf2e.malevolence-bestiary`](lang/pl/compendium/pf2e.malevolence-bestiary.json) | 20 | 19 / 20 | 0 / 0 | 0 | 170 / 275 |
| [`pf2e.menace-under-otari-bestiary`](lang/pl/compendium/pf2e.menace-under-otari-bestiary.json) | 92 | 16 / 92 | 0 / 0 | 0 | 183 / 909 |
| [`pf2e.myth-speaker-bestiary`](lang/pl/compendium/pf2e.myth-speaker-bestiary.json) | 82 | 78 / 82 | 0 / 0 | 0 | 572 / 1072 |
| [`pf2e.night-of-the-gray-death-bestiary`](lang/pl/compendium/pf2e.night-of-the-gray-death-bestiary.json) | 17 | 16 / 17 | 0 / 0 | 0 | 239 / 480 |
| [`pf2e.npc-gallery`](lang/pl/compendium/pf2e.npc-gallery.json) | 6 | 0 / 6 | 0 / 0 | 0 | 26 / 141 |
| [`pf2e.one-shot-bestiary`](lang/pl/compendium/pf2e.one-shot-bestiary.json) | 36 | 28 / 36 | 0 / 0 | 0 | 205 / 554 |
| [`pf2e.other-effects`](lang/pl/compendium/pf2e.other-effects.json) | 53 | 0 / 53 | 0 / 53 | 0 | 0 / 108 |
| [`pf2e.outlaws-of-alkenstar-bestiary`](lang/pl/compendium/pf2e.outlaws-of-alkenstar-bestiary.json) | 98 | 96 / 98 | 0 / 0 | 0 | 779 / 1545 |
| [`pf2e.paizo-pregens`](lang/pl/compendium/pf2e.paizo-pregens.json) | 61 | 46 / 61 | 0 / 0 | 0 | 420 / 2626 |
| [`pf2e.pathfinder-bestiary-2`](lang/pl/compendium/pf2e.pathfinder-bestiary-2.json) | 151 | 81 / 151 | 0 / 0 | 0 | 1177 / 2914 |
| [`pf2e.pathfinder-bestiary-3`](lang/pl/compendium/pf2e.pathfinder-bestiary-3.json) | 157 | 126 / 157 | 0 / 0 | 0 | 1423 / 2835 |
| [`pf2e.pathfinder-bestiary`](lang/pl/compendium/pf2e.pathfinder-bestiary.json) | 165 | 93 / 165 | 0 / 0 | 0 | 1636 / 4698 |
| [`pf2e.pathfinder-dark-archive`](lang/pl/compendium/pf2e.pathfinder-dark-archive.json) | 31 | 29 / 31 | 0 / 0 | 0 | 208 / 305 |
| [`pf2e.pathfinder-monster-core-2`](lang/pl/compendium/pf2e.pathfinder-monster-core-2.json) | 446 | 340 / 446 | 0 / 0 | 0 | 3476 / 7392 |
| [`pf2e.pathfinder-monster-core`](lang/pl/compendium/pf2e.pathfinder-monster-core.json) | 492 | 103 / 492 | 0 / 0 | 0 | 369 / 7755 |
| [`pf2e.pathfinder-npc-core`](lang/pl/compendium/pf2e.pathfinder-npc-core.json) | 271 | 36 / 271 | 0 / 0 | 0 | 444 / 4236 |
| [`pf2e.pathfinder-society-boons`](lang/pl/compendium/pf2e.pathfinder-society-boons.json) | 157 | 0 / 157 | 0 / 157 | 0 | 43 / 364 |
| [`pf2e.pf2e-macros`](lang/pl/compendium/pf2e.pf2e-macros.json) | 10 | 0 / 10 | 0 / 0 | 0 | 0 / 11 |
| [`pf2e.pfs-introductions-bestiary`](lang/pl/compendium/pf2e.pfs-introductions-bestiary.json) | 13 | 12 / 13 | 0 / 0 | 0 | 65 / 128 |
| [`pf2e.pfs-season-1-bestiary`](lang/pl/compendium/pf2e.pfs-season-1-bestiary.json) | 331 | 314 / 331 | 0 / 0 | 0 | 1985 / 4349 |
| [`pf2e.pfs-season-2-bestiary`](lang/pl/compendium/pf2e.pfs-season-2-bestiary.json) | 254 | 247 / 254 | 0 / 0 | 0 | 1689 / 3462 |
| [`pf2e.pfs-season-3-bestiary`](lang/pl/compendium/pf2e.pfs-season-3-bestiary.json) | 277 | 273 / 277 | 0 / 0 | 0 | 1716 / 3834 |
| [`pf2e.pfs-season-4-bestiary`](lang/pl/compendium/pf2e.pfs-season-4-bestiary.json) | 220 | 212 / 220 | 0 / 0 | 0 | 1577 / 3604 |
| [`pf2e.pfs-season-5-bestiary`](lang/pl/compendium/pf2e.pfs-season-5-bestiary.json) | 231 | 227 / 231 | 0 / 0 | 0 | 1489 / 3081 |
| [`pf2e.pfs-season-6-bestiary`](lang/pl/compendium/pf2e.pfs-season-6-bestiary.json) | 339 | 336 / 339 | 0 / 0 | 0 | 2071 / 4024 |
| [`pf2e.pfs-season-7-bestiary`](lang/pl/compendium/pf2e.pfs-season-7-bestiary.json) | 90 | 85 / 90 | 0 / 0 | 0 | 567 / 1110 |
| [`pf2e.prey-for-death-bestiary`](lang/pl/compendium/pf2e.prey-for-death-bestiary.json) | 40 | 37 / 40 | 0 / 0 | 0 | 416 / 822 |
| [`pf2e.quest-for-the-frozen-flame-bestiary`](lang/pl/compendium/pf2e.quest-for-the-frozen-flame-bestiary.json) | 85 | 81 / 85 | 0 / 0 | 0 | 640 / 1309 |
| [`pf2e.rage-of-elements-bestiary`](lang/pl/compendium/pf2e.rage-of-elements-bestiary.json) | 81 | 78 / 81 | 0 / 0 | 0 | 857 / 1491 |
| [`pf2e.revenge-of-the-runelords-bestiary`](lang/pl/compendium/pf2e.revenge-of-the-runelords-bestiary.json) | 100 | 98 / 100 | 0 / 0 | 0 | 981 / 1808 |
| [`pf2e.rollable-tables`](lang/pl/compendium/pf2e.rollable-tables.json) | 69 | 0 / 69 | 0 / 63 | 0 | 33 / 1598 |
| [`pf2e.rusthenge-bestiary`](lang/pl/compendium/pf2e.rusthenge-bestiary.json) | 25 | 10 / 25 | 0 / 0 | 0 | 56 / 398 |
| [`pf2e.season-of-ghosts-bestiary`](lang/pl/compendium/pf2e.season-of-ghosts-bestiary.json) | 96 | 67 / 96 | 0 / 0 | 0 | 504 / 1338 |
| [`pf2e.seven-dooms-for-sandpoint-bestiary`](lang/pl/compendium/pf2e.seven-dooms-for-sandpoint-bestiary.json) | 69 | 68 / 69 | 0 / 0 | 0 | 468 / 1180 |
| [`pf2e.shades-of-blood-bestiary`](lang/pl/compendium/pf2e.shades-of-blood-bestiary.json) | 97 | 95 / 97 | 0 / 0 | 0 | 642 / 1541 |
| [`pf2e.shadows-at-sundown-bestiary`](lang/pl/compendium/pf2e.shadows-at-sundown-bestiary.json) | 18 | 18 / 18 | 0 / 0 | 0 | 191 / 434 |
| [`pf2e.sky-kings-tomb-bestiary`](lang/pl/compendium/pf2e.sky-kings-tomb-bestiary.json) | 106 | 102 / 106 | 0 / 0 | 0 | 785 / 1744 |
| [`pf2e.spell-effects`](lang/pl/compendium/pf2e.spell-effects.json) | 553 | 0 / 553 | 0 / 553 | 0 | 6 / 1166 |
| [`pf2e.spells-srd`](lang/pl/compendium/pf2e.spells-srd.json) | 2036 | 6 / 2036 | 0 / 2033 | 0 | 25 / 7597 |
| [`pf2e.spore-war-bestiary`](lang/pl/compendium/pf2e.spore-war-bestiary.json) | 78 | 76 / 78 | 0 / 0 | 0 | 698 / 1441 |
| [`pf2e.stolen-fate-bestiary`](lang/pl/compendium/pf2e.stolen-fate-bestiary.json) | 97 | 79 / 97 | 0 / 0 | 0 | 1260 / 2727 |
| [`pf2e.strength-of-thousands-bestiary`](lang/pl/compendium/pf2e.strength-of-thousands-bestiary.json) | 159 | 158 / 159 | 0 / 0 | 0 | 1748 / 3517 |
| [`pf2e.the-dead-gods-hand-bestiary`](lang/pl/compendium/pf2e.the-dead-gods-hand-bestiary.json) | 40 | 37 / 40 | 0 / 1 | 0 | 271 / 508 |
| [`pf2e.the-enmity-cycle-bestiary`](lang/pl/compendium/pf2e.the-enmity-cycle-bestiary.json) | 17 | 17 / 17 | 0 / 0 | 0 | 129 / 265 |
| [`pf2e.the-slithering-bestiary`](lang/pl/compendium/pf2e.the-slithering-bestiary.json) | 13 | 12 / 13 | 0 / 0 | 0 | 128 / 309 |
| [`pf2e.triumph-of-the-tusk-bestiary`](lang/pl/compendium/pf2e.triumph-of-the-tusk-bestiary.json) | 89 | 87 / 89 | 0 / 0 | 0 | 609 / 1166 |
| [`pf2e.troubles-in-grayce-bestiary`](lang/pl/compendium/pf2e.troubles-in-grayce-bestiary.json) | 53 | 52 / 53 | 0 / 0 | 0 | 319 / 538 |
| [`pf2e.troubles-in-otari-bestiary`](lang/pl/compendium/pf2e.troubles-in-otari-bestiary.json) | 18 | 4 / 18 | 0 / 0 | 0 | 24 / 229 |
| [`pf2e.vaultlines-bestiary`](lang/pl/compendium/pf2e.vaultlines-bestiary.json) | 112 | 109 / 112 | 0 / 1 | 0 | 900 / 1629 |
| [`pf2e.vehicles`](lang/pl/compendium/pf2e.vehicles.json) | 100 | 6 / 100 | 0 / 69 | 0 | 147 / 935 |
| [`pf2e.war-of-immortals-bestiary`](lang/pl/compendium/pf2e.war-of-immortals-bestiary.json) | 16 | 15 / 16 | 0 / 0 | 0 | 189 / 368 |
| [`pf2e.wardens-of-wildwood-bestiary`](lang/pl/compendium/pf2e.wardens-of-wildwood-bestiary.json) | 90 | 86 / 90 | 0 / 0 | 0 | 671 / 1377 |
