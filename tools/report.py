"""Aktualizacja indeksu EN → PL i opcjonalnej kolejki opisów do przeglądu."""

import argparse
import csv
import json
from collections import Counter

if __package__:
    from .localize import ROOT, UI_FILES, leaves, read, unchanged_prose
else:
    from localize import ROOT, UI_FILES, leaves, read, unchanged_prose

# Wspólna lista dla indeksu nazw i kontroli powtórzeń.
REVIEWED_BESTIARIES = (
    "abomination-vaults-bestiary",
    "age-of-ashes-bestiary",
    "agents-of-edgewatch-bestiary",
    "bastion-of-blasphemies-bestiary",
    "battlecry-bestiary",
    "blog-bestiary",
    "blood-lords-bestiary",
    "book-of-the-dead-bestiary",
    "claws-of-the-tyrant-bestiary",
    "crown-of-the-kobold-king-bestiary",
    "curtain-call-bestiary",
    "dawn-of-the-frogs",
    "extinction-curse-bestiary",
    "fall-of-plaguestone-bestiary",
    "feybound-bestiary",
    "fists-of-the-ruby-phoenix-bestiary",
    "gatewalkers-bestiary",
    "hellbreakers-bestiary",
    "hells-destiny-bestiary",
    "howl-of-the-wild-bestiary",
    "kingmaker-bestiary",
    "lost-omens-bestiary",
    "malevolence-bestiary",
    "menace-under-otari-bestiary",
    "myth-speaker-bestiary",
    "night-of-the-gray-death-bestiary",
    "npc-gallery",
    "one-shot-bestiary",
    "outlaws-of-alkenstar-bestiary",
    "pathfinder-bestiary-2",
    "pathfinder-bestiary-3",
    "pathfinder-bestiary",
    "pathfinder-dark-archive",
    "pathfinder-monster-core-2",
    "pathfinder-monster-core",
    "pathfinder-npc-core",
    "pfs-introductions-bestiary",
    "pfs-season-1-bestiary",
    "pfs-season-2-bestiary",
    "pfs-season-3-bestiary",
    "pfs-season-4-bestiary",
    "pfs-season-5-bestiary",
    "pfs-season-6-bestiary",
    "pfs-season-7-bestiary",
    "prey-for-death-bestiary",
    "quest-for-the-frozen-flame-bestiary",
    "rage-of-elements-bestiary",
    "revenge-of-the-runelords-bestiary",
    "rusthenge-bestiary",
    "season-of-ghosts-bestiary",
    "seven-dooms-for-sandpoint-bestiary",
    "shades-of-blood-bestiary",
    "shadows-at-sundown-bestiary",
    "sky-kings-tomb-bestiary",
    "spore-war-bestiary",
    "stolen-fate-bestiary",
    "strength-of-thousands-bestiary",
    "the-dead-gods-hand-bestiary",
    "the-enmity-cycle-bestiary",
    "the-slithering-bestiary",
    "triumph-of-the-tusk-bestiary",
    "troubles-in-grayce-bestiary",
    "troubles-in-otari-bestiary",
    "vaultlines-bestiary",
    "war-of-immortals-bestiary",
    "wardens-of-wildwood-bestiary",
)

# Osobne działy zachowują różne znaczenia tego samego angielskiego hasła.
GLOSSARY_PACKS = (
    "conditionitems", "classes", "ancestries", "heritages", "backgrounds",
    "ancestryfeatures", "classfeatures", "actionspf2e", "action-macros", "familiar-abilities",
    "feats-srd", "spells-srd", "equipment-srd",
    "feat-effects", "spell-effects", "equipment-effects", "bestiary-ability-glossary-srd",
    "bestiary-effects", "deities", "boons-and-curses",
    "bestiary-family-ability-glossary", *REVIEWED_BESTIARIES, "adventure-specific-actions",
    "pathfinder-society-boons", "campaign-effects", "vehicles", "hazards", "kingmaker-features",
    "other-effects", "paizo-pregens", "pf2e-macros", "rollable-tables",
)


def stats(en, pl, queue=None):
    counts = Counter()
    polish = dict(leaves(pl))
    for key, value in leaves(en):
        if key[0] == "mapping" or not isinstance(value, str) or not value.strip():
            continue
        counts["all"] += 1
        counts["same"] += value == polish[key]
        if len(key) == 3 and key[0] == "entries" and key[-1] in ("name", "description", "descriptionHazard"):
            field = "description" if key[-1] == "descriptionHazard" else key[-1]
            counts[field] += 1
            counts[field + "_same"] += value == polish[key]
            if field == "description" and unchanged_prose(value, polish[key]):
                counts["prose"] += 1
                if queue is not None:
                    queue.append(key[1])
    return counts


def collect_packs(root, review):
    paths = sorted((root / "en/compendium").glob("*.json"))
    unknown = REVIEWED.difference((path.name for path in paths), UI_FILES.values())
    if unknown:
        raise ValueError(f"Brak plików po redakcji w aktualnym wydaniu: {sorted(unknown)}")
    groups = {}
    for path in paths:
        en = read(path)
        pl = read(root / "pl/compendium" / path.name)
        if path.name.endswith("._packs-folders.json"):
            continue
        if review is not None:
            pending = []
            stats(en, pl, pending)
            for key in pending:
                entry = en["entries"][key]
                localized = pl["entries"][key]
                field = "descriptionHazard" if "descriptionHazard" in entry else "description"
                review.append((root.name, path.stem, key, entry["name"], localized["name"],
                               len(entry[field]), "tak" if entry[field] == localized[field] else "nie"))
        pack = path.stem.removeprefix("pf2e.")
        if pack in GLOSSARY_PACKS:
            pairs = {}
            for key, entry in en["entries"].items():
                name = entry["name"]
                localized = pl["entries"][key]["name"]
                if name in pairs and pairs[name] != localized:
                    raise ValueError(f"{path.name} – różne przekłady hasła {name!r}")
                pairs[name] = localized
            groups[pack] = (pl.get("label", path.stem), pairs)
    return groups


# Wpisy potwierdzone po porównaniu całego pliku z EN. Sama różnica tekstów
# ani pusta kolejka automatyczna nie oznacza zakończenia redakcji.
REVIEWED = {
    "pl.json", "action-pl.json", "kingmaker-pl.json", "re-pl.json",
    "pf2e._packs-folders.json", "pf2e.action-macros.json", "pf2e.actionspf2e.json",
    "pf2e.adventure-specific-actions.json", "pf2e.ancestries.json",
    "pf2e.ancestryfeatures.json", "pf2e.backgrounds.json", "pf2e.boons-and-curses.json",
    "pf2e.campaign-effects.json", "pf2e.classes.json", "pf2e.classfeatures.json",
    "pf2e.conditionitems.json", "pf2e.criticaldeck.json", "pf2e.deities.json",
    "pf2e.equipment-effects.json", "pf2e.equipment-srd.json",
    "pf2e.familiar-abilities.json", "pf2e.feat-effects.json", "pf2e.feats-srd.json",
    "pf2e.hazards.json", "pf2e.heritages.json", "pf2e.iconics.json", "pf2e.journals.json",
    "pf2e.kingmaker-features.json", "pf2e.other-effects.json", "pf2e.paizo-pregens.json",
    "pf2e.pathfinder-society-boons.json", "pf2e.pf2e-macros.json", "pf2e.rollable-tables.json",
    "pf2e.spell-effects.json", "pf2e.spells-srd.json", "pf2e.vehicles.json",
    "pf2e.bestiary-ability-glossary-srd.json", "pf2e.bestiary-effects.json",
    "pf2e.bestiary-family-ability-glossary.json",
    *(f"pf2e.{pack}.json" for pack in REVIEWED_BESTIARIES),
}


def render(review=None):
    glossary = {}
    for source, target in UI_FILES.items():
        en, pl = read(ROOT / "lang/en" / source), read(ROOT / "lang/pl" / target)
        for key, title in [("Skill", "Umiejętności"), ("SpecificLore", "Dziedziny wiedzy")]:
            if key in en.get("PF2E", {}):
                glossary[title] = {value: pl["PF2E"][key][k] for k, value in en["PF2E"][key].items()}
    # Część dziedzin Wiedzy występuje tylko w przeszłościach postaci.
    lore = glossary["Dziedziny wiedzy"]
    backgrounds = "compendium/pf2e.backgrounds.json"
    en = read(ROOT / "lang/en" / backgrounds)["entries"]
    pl = read(ROOT / "lang/pl" / backgrounds)["entries"]
    for key, entry in en.items():
        for name, translated in zip(entry.get("trainedLore", []), pl[key].get("trainedLore", []), strict=True):
            if lore.setdefault(name, translated) != translated:
                raise ValueError(f"{backgrounds} – różne przekłady dziedziny Wiedzy {name!r} we wpisie {key!r}")
    groups = collect_packs(ROOT / "lang", review)
    for group in GLOSSARY_PACKS:
        label, pairs = groups[group]
        glossary[label] = dict(sorted(pairs.items(), key=lambda pair: pair[0].casefold()))
    print(f"Glosariusz zawiera {sum(map(len, glossary.values()))} haseł w {len(glossary)} działach.")
    return {"glossary.json": json.dumps(glossary, indent=2, ensure_ascii=False) + "\n"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Sprawdź aktualność glossary.json bez zapisywania")
    mode.add_argument("--queue", action="store_true", help="Zapisz również listę opisów z niezmienioną prozą w dist/")
    args = parser.parse_args()
    review = [] if args.queue else None
    for name, content in render(review).items():
        path = ROOT / name
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != content:
                parser.error(f"{name} wymaga aktualizacji. Uruchom python3 tools/report.py.")
        else:
            path.write_text(content, encoding="utf-8")
    if review is not None:
        path = ROOT / "dist/opisy-do-przegladu.tsv"
        path.parent.mkdir(exist_ok=True)
        with path.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream, delimiter="\t")
            writer.writerow(["Katalog", "Kompendium", "Klucz Babele", "Nazwa EN", "Nazwa PL",
                             "Znaki opisu EN z HTML", "Identyczne pole EN i PL"])
            for row in review:
                # Nazwy dokumentów mogą zaczynać się od znaku formuły arkusza.
                writer.writerow("'" + cell if isinstance(cell, str) and cell.lstrip().startswith(("=", "+", "-", "@"))
                                else cell for cell in row)
        print(f"Lista do przeglądu – {len(review)} opisów w {path}")


if __name__ == "__main__":
    main()
