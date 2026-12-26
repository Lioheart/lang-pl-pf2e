"""Aktualizacja glosariusza i liczb w raporcie językowym. Nie zmienia katalogów EN ani PL."""

import argparse
import csv
import json
from collections import Counter

if __package__:
    from .localize import ROOT, UI_FILES, leaves, read, unchanged_prose
else:
    from localize import ROOT, UI_FILES, leaves, read, unchanged_prose

# Jedna lista dla indeksu nazw, wykazu postępu i kontroli powtórzeń.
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


def documents(root, glossary, review):
    for path in sorted((root / "en/compendium").glob("*.json")):
        en = read(path)
        pl = read(root / "pl/compendium" / path.name)
        if path.name.endswith("._packs-folders.json"):
            continue
        pending = []
        count = stats(en, pl, pending)
        if review is not None:
            for key in pending:
                entry = en["entries"][key]
                localized = pl["entries"][key]
                field = "descriptionHazard" if "descriptionHazard" in entry else "description"
                review.append((root.name, path.stem, key, entry["name"], localized["name"],
                               len(entry[field]), "tak" if entry[field] == localized[field] else "nie"))
        count["docs"] = len(en["entries"])
        # W eksporcie PF2e publicNotes jest polem BN. Obejmuje także zbiory
        # takie jak Monster Core, które nie mają „bestiary” w nazwie.
        count["npc_pack"] = "publicNotes" in en.get("mapping", {})
        label = pl.get("label", path.stem)
        if root.name == "lang" and path.stem.removeprefix("pf2e.") in GLOSSARY_PACKS:
            pairs = {}
            for key, entry in en["entries"].items():
                name = entry["name"]
                localized = pl["entries"][key]["name"]
                if name in pairs and pairs[name] != localized:
                    raise ValueError(f"{path.name} – różne przekłady hasła {name!r}")
                pairs[name] = localized
            glossary[path.stem.removeprefix("pf2e.")] = (label, pairs)
        yield path.stem, label, count


def summary(c):
    return (f'{c["docs"]} | {c["name_same"]} / {c["name"]} | '
            f'{c["description_same"]} / {c["description"]} | {c["prose"]} | {c["same"]} / {c["all"]}')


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

# Porównano wszystkie pola z EN, ale korekta językowa objęła część opisów.
# Po zakończeniu redakcji przenieś plik do REVIEWED.
PARTIAL_REVIEW: set[str] = set()


def progress(entries, version):
    bestiaries = [stem + ".json" for stem, _, counts in entries if counts["npc_pack"]]
    packs = [stem + ".json" for stem, _, counts in entries if not counts["npc_pack"]]
    # Słowniki i efekty bestiariuszy zostaw tuż przed samymi bestiariuszami.
    packs.sort(key=lambda name: name.startswith("pf2e.bestiary-"))
    packs.extend(bestiaries)
    folders = ["pf2e._packs-folders.json"]
    unknown = (REVIEWED | PARTIAL_REVIEW).difference(packs, folders, UI_FILES.values())
    if unknown:
        raise ValueError(f"Brak plików po redakcji w aktualnym wydaniu: {sorted(unknown)}")
    total = len(UI_FILES) + len(folders) + len(packs)
    if len(REVIEWED) == total:
        summary_text = f"Wszystkie pliki (**{total} z {total}**) przeszły redakcję z oryginałem."
    else:
        summary_text = (
            f"Zaznaczone pliki (**{len(REVIEWED)} z {total}**) przeszły pełną redakcję z oryginałem. "
            "Pozostałe zawierają już polskie teksty i czekają na zakończenie redakcji."
        )
    lines = [f"# Postęp tłumaczenia PF2e {version}", "",
             f"{summary_text} [Raport językowy](RAPORT.md) podaje liczbę wpisów w każdym pliku.", ""]
    for title, files, directory in [
        ("Interfejs", list(UI_FILES.values()), "lang/pl"),
        ("Foldery kompendiów", folders, "lang/pl/compendium"),
        ("Kompendia systemu", packs, "lang/pl/compendium"),
    ]:
        partial = len(PARTIAL_REVIEW.intersection(files))
        note = f", {partial} po częściowej korekcie" if partial else ""
        lines.extend([f"## {title} ({len(REVIEWED.intersection(files))} z {len(files)}{note})", ""])
        for name in files:
            if bestiaries and name == bestiaries[0]:
                done = len(REVIEWED.intersection(bestiaries))
                lines.extend(["", f"### Bestiariusze i zbiory BN ({done} z {len(bestiaries)})", ""])
                if done < len(bestiaries):
                    lines.extend(["W plikach czekających na redakcję ujednolicono już część "
                                  "powtarzających się nazw i opisów.", ""])
            mark = "x" if name in REVIEWED else " "
            status = " — przetłumaczono, sprawdzono technicznie cały plik i zredagowano część opisów" if name in PARTIAL_REVIEW else ""
            lines.append(f"- [{mark}] [`{name}`]({directory}/{name}){status}")
        lines.append("")
    return "\n".join(lines)


def render(review=None):
    manifest = read(ROOT / "module.json")
    version = next(s["compatibility"]["verified"] for s in manifest["relationships"]["systems"] if s["id"] == "pf2e")
    groups = {}
    glossary = {}
    interface = {}
    for source, target in UI_FILES.items():
        en, pl = read(ROOT / "lang/en" / source), read(ROOT / "lang/pl" / target)
        interface[source] = stats(en, pl)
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
    ui = sum(interface.values(), Counter())
    report = [
        "# Stan polskiego tłumaczenia", "",
        f'Foundry {manifest["compatibility"]["verified"]} · PF2e {version} · [Postęp tłumaczenia](POSTEP.md)', "",
        f'Interfejs systemu zawiera **{ui["all"]}** pól tekstowych. '
        f'W **{ui["all"] - ui["same"]}** polska wartość różni się od angielskiej. '
        f'W **{ui["same"]}** jest identyczna.', "",
        "| Źródło | Tłumaczenie | Wpisy | EN = PL |",
        "|---|---|---:|---:|",
        *(f"| [`{name}`](lang/en/{name}) | [`{UI_FILES[name]}`](lang/pl/{UI_FILES[name]}) "
          f"| {counts['all']} | {counts['same']} |" for name, counts in interface.items()), "",
        "Licznik przed ukośnikiem oznacza teksty identyczne z EN. Mianownik obejmuje wszystkie niepuste teksty danego typu. "
        "Równość może oznaczać brak przekładu, nazwę własną, wspólny termin, liczbę lub kod. "
        "Różnica nie przesądza o jakości ani kompletności przekładu.", "",
        "Kolumna **Opisy do przeglądu** obejmuje opisy, których tekst poza znacznikami, makrami i podpisami łączy "
        "jest taki sam w obu językach. Uwzględnia m.in. angielskie zdania z polskimi nazwami w odsyłaczach. "
        "Ta liczba częściowo pokrywa się z kolumną „Opisy EN = PL”.", "",
        "Pusta kolejka oznacza, że nie znaleziono opisów z niezmienioną prozą. "
        "Test nie wykrywa wszystkich pojedynczych zwrotów angielskich, błędów znaczeniowych ani usterek stylistycznych. "
        "Szczegóły metody przekładu i ograniczenia opisuje [README](README.md).", "",
        "Nazwy i opisy obejmują tylko dokumenty główne. Raport zlicza opisy z pól `description` i `descriptionHazard`, "
        "również dla zagrożeń w bestiariuszach. Ostatnia kolumna uwzględnia również elementy osadzone, "
        "notatki, reguły, strony dzienników, wyniki tabel i nazwy folderów. "
        "Pomija mapowania Babele oraz osobny plik folderów systemu. "
        "Wartość 0 / 0 oznacza brak takiego pola, np. bohaterowie niezależni mają notatki zamiast głównego opisu.", "",
        "W [instrukcji](README.md) podano polecenia generujące szczegółowe listy TSV. "
        "Tłumaczenia dodatków znajdują się w [osobnym repozytorium](https://github.com/Lioheart/lang-pl-addons-pf2e).", "",
    ]
    entries = list(documents(ROOT / "lang", groups, review))
    total = sum((counts for _, _, counts in entries), Counter())
    report.extend([
        f"## System ({len(entries)} kompendiów)", "",
        "| Plik | Dokumenty | Nazwy EN = PL | Opisy EN = PL | Opisy do przeglądu | Wszystkie pola EN = PL |",
        "|---|---:|---:|---:|---:|---:|",
        f"| **Razem** | {summary(total)} |"
    ])
    for stem, label, count in entries:
        report.append(f"| [`{stem}`](lang/pl/compendium/{stem}.json) | {summary(count)} |")
    report.append("")
    for group in GLOSSARY_PACKS:
        label, pairs = groups[group]
        glossary[label] = dict(sorted(pairs.items(), key=lambda pair: pair[0].casefold()))
    print(f"Glosariusz zawiera {sum(map(len, glossary.values()))} haseł w {len(glossary)} działach.")
    return {"glossary.json": json.dumps(glossary, indent=2, ensure_ascii=False) + "\n",
            "RAPORT.md": "\n".join(report),
            "POSTEP.md": progress(entries, version)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Sprawdź bez zapisywania")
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
