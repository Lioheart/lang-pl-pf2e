#!/usr/bin/env python3
"""Pobieranie wydania PF2e i eksport angielskich źródeł dla Foundry i Babele.

    python3 pf2e.py
    python3 pf2e.py --tag pf2e-8.7.2 --output /tmp/en
    python3 pf2e.py --archive json-assets.zip --manifest system.json

Wymaga Pythona 3.10+ bez dodatkowych bibliotek. Import nie wykonuje żądań
sieciowych. Z build_pack i funkcji pobierania korzysta też pf2e_addons.py.
"""

import argparse
import hashlib
import json
import re
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen

RELEASES = "https://api.github.com/repos/foundryvtt/pf2e/releases"
STABLE_TAG = re.compile(r"pf2e-\d+\.\d+\.\d+")
DEFAULT_OUTPUT = Path(__file__).resolve().parent / "lang" / "en"
# Kolejność jak w system.json. Nazwy plików są też używane przy migracji i kontroli.
UI_FILES = {
    "en.json": "pl.json",
    "action-en.json": "action-pl.json",
    "re-en.json": "re-pl.json",
    "kingmaker-en.json": "kingmaker-pl.json",
}


def _request(url: str):
    return urlopen(Request(url, headers={"User-Agent": "lang-pl-pf2e"}), timeout=90)


def get_release(tag: str | None = None) -> dict:
    """Znajdź ostatnie opublikowane stabilne PF2e z zasobami JSON.

    Repozytorium publikuje także sf2e oraz pf2e-anachronism. Ani /latest,
    ani wersja zapisana w gałęzi deweloperskiej nie wskazuje pewnie PF2e.
    """
    if tag is not None and not STABLE_TAG.fullmatch(tag):
        raise ValueError(f"Oczekiwano tagu pf2e-X.Y.Z, podano {tag!r}")
    page = 1
    while True:
        url = f"{RELEASES}/tags/{tag}" if tag else f"{RELEASES}?per_page=100&page={page}"
        with _request(url) as response:
            data = json.load(response)
            has_next = 'rel="next"' in response.headers.get("Link", "")
        for release in ([data] if tag else data):
            name = release["tag_name"]
            if not STABLE_TAG.fullmatch(name) or (tag and name != tag):
                continue
            if release["draft"] or release["prerelease"]:
                continue
            if any(a["name"] == "json-assets.zip" for a in release["assets"]):
                return release
        if tag or not has_next:
            raise ValueError(f"Brak stabilnego wydania {tag or 'PF2e'} z json-assets.zip")
        page += 1


def _download(release: dict, name: str) -> bytes:
    asset = next((a for a in release["assets"] if a["name"] == name), None)
    if not asset:
        raise ValueError(f"{release['tag_name']}: brak pliku {name}")
    with _request(asset["browser_download_url"]) as response:
        contents = response.read()
    if asset.get("size") is not None and len(contents) != asset["size"]:
        raise ValueError(f"{name}: niepełny plik")
    digest = asset.get("digest")
    if digest and digest != "sha256:" + hashlib.sha256(contents).hexdigest():
        raise ValueError(f"{name}: błędna suma kontrolna")
    return contents


def get_manifest(release: dict, save_to: Path | None = None) -> dict:
    raw = _download(release, "system.json")
    manifest = json.loads(raw)
    if manifest["id"] != "pf2e" or f"pf2e-{manifest['version']}" != release["tag_name"]:
        raise ValueError("Manifest nie odpowiada wybranemu wydaniu PF2e")
    if save_to:
        save_to.write_bytes(raw)
    return manifest


def language_sources(archive: zipfile.ZipFile, manifest: dict) -> dict[str, bytes]:
    """Zachowaj każdy oryginał z wydania, łącznie z kluczami zawierającymi kropki."""
    paths = [entry["path"] for entry in manifest["languages"] if entry["lang"] == "en"]
    if manifest["id"] != "pf2e" or paths != [f"lang/{name}" for name in UI_FILES]:
        raise ValueError(f"Nieoczekiwany zestaw lub kolejność słowników PF2e: {paths}")
    result = {}
    for name, path in zip(UI_FILES, paths):
        raw = archive.read(path)
        if not isinstance(json.loads(raw), dict):
            raise ValueError(f"{path}: oczekiwano słownika")
        result[name] = raw
    return result


# PF2e 8.7.2 używa tych wartości w getActionGlyph, SpellPF2e.isMelee i .range.
# Przetłumaczenie ich w samych danych zaklęcia psuje koszty akcji i celowanie.
ACTION_CODES = {
    "0", "1", "2", "3", "free", "reaction", "1 or 2", "1 to 3", "2 or 3",
    "2 rounds", "2 to 2 rounds",
}
RANGE_CODE = re.compile(r"(?:touch$|[\d,]+[ -]+(?:feet|ft)\b)", re.IGNORECASE)
REFERENCE = re.compile(
    r"(?:PF2E|SF2E)\.[\w.\-]+|\{(?:item|actor|rule)\|[^{}]+\}|"
    r"(?:<p>)?@Localize\[[^]]+\](?:</p>)?"
)


def _get(data: dict, path: str):
    for key in path.split("."):
        if not isinstance(data, dict):
            return None
        data = data.get(key)
    return data


def _text(value) -> bool:
    return isinstance(value, str) and bool(value.strip()) and not REFERENCE.fullmatch(value.strip())


def _fields(data: dict, paths: dict) -> dict:
    entry = {}
    for key, path in paths.items():
        value = _get(data, path)
        if not _text(value):
            continue
        if key == "time" and value.lower().strip() in ACTION_CODES:
            continue
        if key == "range" and (RANGE_CODE.match(value.strip()) or value.strip().isnumeric()):
            continue
        entry[key] = value
    return entry


def _documents(documents: list[dict], *, table_results: bool = False):
    """Babele rozpoznaje nazwy, zakresy tabel i _id. Nie nadpisuj homonimów."""
    names = []
    for doc in documents:
        if table_results:
            bounds = doc.get("range") or []
            name = f"{bounds[0]}-{bounds[1]}" if len(bounds) == 2 else None
        else:
            name = doc.get("name")
        names.append(name)
    counts = Counter(names)
    ids = {doc.get("_id") for doc in documents}
    used = set()
    for doc, name in zip(documents, names):
        key = name if name and counts[name] == 1 and name not in ids else doc.get("_id")
        if not key or key in used:
            raise ValueError(f"Dokument bez jednoznacznego klucza Babele: {name!r}, _id={doc.get('_id')!r}")
        used.add(key)
        yield key, doc


def _labels(collection) -> dict:
    """Zachowaj indeksy elementów, także gdy część etykiet pochodzi z i18n."""
    if isinstance(collection, list):
        pairs = enumerate(collection)
    elif isinstance(collection, dict):
        pairs = collection.items()
    else:
        return {}
    return {
        str(key): {"label": value["label"]}
        for key, value in pairs if isinstance(value, dict) and _text(value.get("label"))
    }


def _rules(rules: list[dict]) -> dict:
    result = {}
    for index, rule in enumerate(rules):
        entry = _fields(rule, {k: k for k in ("label", "text", "title", "prompt", "relabel")})
        for key in ("choices", "suboptions"):
            if isinstance(rule.get(key), list) and (values := _labels(rule[key])):
                entry[key] = values
        if label := _fields(rule.get("allowedDrops"), {"label": "label"}):
            entry["allowedDrops"] = label
        if strikes := _labels(_get(rule, "overrides.strikes")):
            entry["overrides"] = {"strikes": strikes}
        if entry:
            result[str(index)] = entry
    return result


SPELL_FIELDS = {
    "areadetails": "area.details",
    "cost": "cost.value",
    "duration": "duration.value",
    "range": "range.value",
    "requirements": "requirements",
    "target": "target.value",
    "time": "time.value",
    "primarycheck": "ritual.primary.check",
    "secondarycheck": "ritual.secondary.checks",
}
LEVEL_FIELDS = {"description": "description.value", **SPELL_FIELDS}
VARIANT_FIELDS = {"name": "name", **{k: f"system.{p}" for k, p in LEVEL_FIELDS.items()}}
ITEM_FIELDS = {
    "name": "name",
    "description": "system.description.value",
    "gmNote": "system.description.gm",
    "trainedCustom": "system.trainedSkills.custom",
    "selfEffect": "system.selfEffect.name",
    "ancestryName": "system.ancestry.name",
    "otherAttack": "system.attacks.other.name",
}
ACTOR_FIELDS = {
    "name": "name",
    "tokenName": "prototypeToken.name",
    "appearance": "system.details.biography.appearance",
    "backstory": "system.details.biography.backstory",
    "campaignNotes": "system.details.biography.campaignNotes",
    "gender": "system.details.gender.value",
    "publicNotes": "system.details.publicNotes",
    "privateNotes": "system.details.privateNotes",
    "blurb": "system.details.blurb",
    "acDetails": "system.attributes.ac.details",
    "hpDetails": "system.attributes.hp.details",
    "allSavesBonus": "system.attributes.allSaves.value",
    "fortitudeDetails": "system.saves.fortitude.saveDetail",
    "reflexDetails": "system.saves.reflex.saveDetail",
    "willDetails": "system.saves.will.saveDetail",
    "speedsDetails": "system.attributes.speed.details",
    "sensesDetails": "system.perception.details",
    "languagesDetails": "system.details.languages.details",
    "disable": "system.details.disable",
    "reset": "system.details.reset",
    "routine": "system.details.routine",
    "stealth": "system.attributes.stealth.details",
    "crew": "system.details.crew",
    "passengers": "system.details.passengers",
    "pilotingCheck": "system.details.pilotingCheck",
    "speed": "system.details.speed",
    "meleeName": "system.weapons.melee.name",
    "rangedName": "system.weapons.ranged.name",
}
# Zagnieżdżone tablice wymagają konwertera. Proste mapowanie ścieżki
# w Babele 2.9 odrzuca obiekty i listy, nawet gdy typ jest zgodny.
TEXT_COLLECTIONS = {
    "rules": "system.rules",
    "badges": "system.badge.labels",
    "trainedLore": "system.trainedSkills.lore",
    "prerequisites": "system.prerequisites.value",
    "skillVariants": "system.variants",
}


def _structured(path: str, fields: dict) -> dict:
    return {
        "path": path, "converter": "structured", "cardinality": "many",
        "container": "keyed", "mapping": fields,
    }


ITEM_MAPPING = {
    **ITEM_FIELDS,
    **{key: "system." + path for key, path in SPELL_FIELDS.items()},
    **{key: {"path": path, "converter": "pf2eText"} for key, path in TEXT_COLLECTIONS.items()},
    "grantedItems": {
        "path": "system.items", "converter": "structured", "cardinality": "many",
        "container": "keyed", "valuePath": "name",
    },
    "heightening": _structured("system.heightening.levels", LEVEL_FIELDS),
    "spellVariants": _structured("system.overlays", VARIANT_FIELDS),
}
ACTOR_MAPPING = {
    **ACTOR_FIELDS,
    "descriptionHazard": "system.details.description",
    "description": "system.details.description",
    "skills": {"path": "system.skills", "converter": "pf2eText"},
}


def _item(doc: dict) -> dict:
    entry = _fields(doc, ITEM_FIELDS)
    system = doc.get("system") or {}
    if doc.get("type") == "spell":
        entry.update(_fields(system, SPELL_FIELDS))
        for key, path, mapping in (
            ("heightening", "heightening.levels", LEVEL_FIELDS),
            ("spellVariants", "overlays", VARIANT_FIELDS),
        ):
            for index, data in (_get(system, path) or {}).items():
                if fields := _fields(data, mapping):
                    entry.setdefault(key, {})[index] = fields
    for key, path in TEXT_COLLECTIONS.items():
        if not (raw := _get(doc, path)):
            continue
        if key == "rules":
            value = _rules(raw)
        elif key == "skillVariants":
            value = _labels(raw)
        elif isinstance(raw, list):
            # Nie eksportuj identyfikatorów ani innych właściwości warunków.
            values = [_fields(v, {"value": "value"}) if isinstance(v, dict)
                      else v if _text(v) else None for v in raw]
            value = values if all(values) else {str(i): v for i, v in enumerate(values) if v}
        else:
            value = raw if _text(raw) else None
        if value:
            entry[key] = value
    # Karty pochodzenia, przeszłości i klasy wyświetlają zapisaną kopię nazwy.
    # Klucze są lokalne dla karty. Poziom, UUID i ikona należą do PF2e.
    if doc.get("type") in {"ancestry", "background", "class"}:
        names = {key: item["name"] for key, item in (system.get("items") or {}).items()
                 if _text(item.get("name"))}
        if names:
            entry["grantedItems"] = names
    return entry


def _actor(doc: dict, sources: dict) -> dict:
    entry = _fields(doc, ACTOR_FIELDS)
    if description := _get(doc, "system.details.description"):
        if _text(description):
            key = "descriptionHazard" if doc.get("type") == "hazard" else "description"
            entry[key] = description
    for skill, data in (_get(doc, "system.skills") or {}).items():
        fields = _fields(data, {"note": "note"})
        if special := _labels(_get(data, "special")):
            fields["special"] = special
        if fields:
            entry.setdefault("skills", {})[skill] = fields
    for key, item in _documents(doc.get("items") or []):
        fields = _item(item)
        uuid = _get(item, "flags.core.sourceId") or _get(item, "_stats.compendiumSource")
        if source := sources.get(uuid):
            # Babele document zaczyna od kompendium źródłowego. Eksportuj
            # tylko lokalne modyfikacje, bez tysięcy kopii tych samych czarów.
            fields = {k: v for k, v in fields.items() if source.get(k) != v}
            if fields and item.get("name"):
                fields = {"name": item["name"], **fields}
        if fields:
            entry.setdefault("items", {})[key] = fields
    return entry


def _journal(doc: dict) -> dict:
    entry = _fields(doc, {"name": "name", "description": "content"})
    if categories := _folders(doc.get("categories") or []):
        entry["categories"] = categories
    for key, page in _documents(doc.get("pages") or []):
        if fields := _fields(page, {"name": "name", "text": "text.content", "caption": "image.caption"}):
            entry.setdefault("pages", {})[key] = fields
    return entry


def _table(doc: dict) -> dict:
    entry = _fields(doc, {"name": "name", "description": "description"})
    for key, result in _documents(doc.get("results") or [], table_results=True):
        if fields := _fields(result, {"name": "name", "description": "description"}):
            entry.setdefault("results", {})[key] = fields
    return entry


def _folders(folders: list[dict]) -> dict:
    names = {}
    for folder in folders:
        if name := folder.get("name"):
            names[name] = name
        names.update(_folders(folder.get("folders") or []))
    return dict(sorted(names.items()))


def _pack_type(documents: list[dict]) -> str:
    sample = documents[0] if documents else {}
    for field, kind in (("items", "Actor"), ("pages", "JournalEntry"),
                        ("results", "RollTable"), ("command", "Macro")):
        if field in sample:
            return kind
    return "Item"


def _mapping(kind: str, entries: dict) -> dict:
    if kind not in {"Actor", "Item"}:
        # JournalEntry (pages) i RollTable (results) mają domyślne mapowania
        # Babele. W Macro nigdy nie eksportujemy kodu do tłumaczenia.
        return {}
    fields = {k for entry in entries.values() for k in entry}
    mapping = ACTOR_MAPPING if kind == "Actor" else ITEM_MAPPING
    result = {k: v for k, v in mapping.items() if k in fields}
    if "items" in fields:
        item_fields = {k for entry in entries.values()
                       for item in entry.get("items", {}).values() for k in item}
        result["items"] = {
            "path": "items", "converter": "document", "documentType": "Item",
            "cardinality": "many",
            "mapping": {k: v for k, v in ITEM_MAPPING.items() if k in item_fields},
        }
    return result


def build_pack(documents: list[dict], label: str, *, folders: list[dict] | None = None,
               document_type: str | None = None, sources: dict | None = None) -> dict:
    """Utwórz katalog Babele dla dokumentów z osadzonymi items, pages lub results."""
    kind = document_type or _pack_type(documents)
    entries = {}
    for key, doc in _documents(documents):
        if kind == "Actor":
            entry = _actor(doc, sources or {})
        elif kind == "Item":
            entry = _item(doc)
        elif kind == "JournalEntry":
            entry = _journal(doc)
        elif kind == "RollTable":
            entry = _table(doc)
        else:
            entry = _fields(doc, {"name": "name"})
        entries[key] = entry
    catalog = {"label": label}
    if mapping := _mapping(kind, entries):
        catalog["mapping"] = mapping
    if names := _folders(folders or []):
        catalog["folders"] = names
    catalog["entries"] = dict(sorted(entries.items()))
    return catalog


def _write(path: Path, data: dict, indent: int = 4) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=indent) + "\n", encoding="utf-8")


def _export_packs(archive: zipfile.ZipFile, manifest: dict, directory: Path) -> int:
    sources = {}
    count = 0
    filenames = set(archive.namelist())
    if not manifest["packs"]:
        raise ValueError("Manifest PF2e nie zawiera kompendiów")
    # Najpierw zbierz dane źródłowe dla osadzonych przedmiotów aktorów.
    for pack in sorted(manifest["packs"], key=lambda p: p["type"] != "Item"):
        name = pack["name"]
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", name):
            raise ValueError(f"Niepoprawny identyfikator kompendium: {name!r}")
        path = directory / f"pf2e.{name}.json"
        if path.exists():
            raise ValueError(f"Powtórzony identyfikator kompendium: {name}")
        documents = json.loads(archive.read(pack["path"] + ".json"))
        for document in documents:
            stats = document.get("_stats") or {}
            if (stats.get("systemId", "pf2e") != "pf2e" or
                    stats.get("systemVersion", manifest["version"]) != manifest["version"]):
                raise ValueError(f"{name}: archiwum i manifest dotyczą różnych wersji systemu")
        folder_path = pack["path"] + "_folders.json"
        folders = json.loads(archive.read(folder_path)) if folder_path in filenames else []
        catalog = build_pack(documents, pack["label"], folders=folders,
                             document_type=pack["type"], sources=sources)
        if pack["type"] == "Item":
            for key, document in _documents(documents):
                if uuid := _get(document, "_stats.compendiumSource"):
                    sources[uuid] = catalog["entries"][key]
        _write(path, catalog)
        count += len(catalog["entries"])
    if folders := _folders(manifest.get("packFolders", [])):
        _write(directory / "pf2e._packs-folders.json", {"entries": folders}, indent=2)
    return count


def export(archive_path: Path, manifest: dict, output: Path) -> int:
    """Przetwórz archiwum bez wypakowywania plików pod obcymi ścieżkami.

    Zbuduj cały wynik przed podmianą plików EN. Nie kasuj innych danych
    użytkownika w katalogu docelowym, w tym tłumaczeń i manifestu modułu.
    """
    if manifest["id"] != "pf2e":
        raise ValueError("Oczekiwano manifestu PF2e")
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output) as temp:
        staging = Path(temp)
        compendium = staging / "compendium"
        compendium.mkdir()
        with zipfile.ZipFile(archive_path) as archive:
            for name, raw in language_sources(archive, manifest).items():
                (staging / name).write_bytes(raw)
            # Przełącznik języka potrzebuje pełnej mapy także dla przedmiotów
            # bez UUID, których nie da się powiązać z jednym kompendium.
            _write(staging / "item-mapping.json", ITEM_MAPPING, indent=2)
            count = _export_packs(archive, manifest, compendium)
        target = output / "compendium"
        target.mkdir(exist_ok=True)
        for previous in sorted(target.glob("pf2e.*.json")):
            if not (compendium / previous.name).exists():
                print(f"Brak w aktualnym wydaniu, sprawdź ręcznie: {previous}", file=sys.stderr)
        for path in sorted(staging.rglob("*.json")):
            path.replace(output / path.relative_to(staging))
    return count


def main() -> None:
    parser = argparse.ArgumentParser(description="Eksport źródeł angielskich PF2e i Babele")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="katalog EN, domyślnie lang/en")
    parser.add_argument("--tag", help="konkretne wydanie, np. pf2e-8.7.2")
    parser.add_argument("--archive", type=Path, help="lokalny json-assets.zip bez pobierania")
    parser.add_argument("--manifest", type=Path, help="lokalny system.json z tego samego wydania")
    parser.add_argument("--save-release", type=Path, help="zachowaj pobrane źródła w KATALOG/pf2e-X.Y.Z")
    args = parser.parse_args()
    if bool(args.archive) != bool(args.manifest):
        parser.error("--archive i --manifest należy podać razem")
    if args.archive and (args.tag or args.save_release):
        parser.error("tryb offline wyklucza --tag i --save-release")

    try:
        if args.archive:
            manifest = json.loads(args.manifest.read_bytes())
            count = export(args.archive, manifest, args.output)
        else:
            release = get_release(args.tag)
            print(f"Pobieram {release['tag_name']}", flush=True)
            with tempfile.TemporaryDirectory() as temp:
                directory = args.save_release / release["tag_name"] if args.save_release else Path(temp)
                directory.mkdir(parents=True, exist_ok=True)
                manifest = get_manifest(release, directory / "system.json" if args.save_release else None)
                archive = directory / "json-assets.zip"
                archive.write_bytes(_download(release, "json-assets.zip"))
                count = export(archive, manifest, args.output)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        parser.exit(1, f"Błąd eksportu PF2e: {exc}\n")
    print(f"PF2e {manifest['version']}: {len(manifest['packs'])} kompendiów, "
          f"{count} dokumentów → {args.output}")


if __name__ == "__main__":
    main()
