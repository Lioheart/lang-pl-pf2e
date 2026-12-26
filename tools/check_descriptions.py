"""Porównaj główne opisy z wcześniejszej kolejki tools/report.py --queue."""

import argparse
import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

if __package__:
    from .localize import LINK_LABEL, ROOT, TAG, TOKEN, command_key, problem, read, source_for_comparison, unchanged_prose
    from .errata import corrections
else:
    from localize import LINK_LABEL, ROOT, TAG, TOKEN, command_key, problem, read, source_for_comparison, unchanged_prose
    from errata import corrections


def plain(value):
    """Oddziel tekst od kodu oraz etykiet, które mogą mieć inną postać niż w EN."""
    return TAG.sub(" ", TOKEN.sub(" ", LINK_LABEL.sub("", value)))


def numbers(text):
    return Counter(re.findall(r"\d+", text))


def dice(text):
    """Rozpoznaj równoważne zapisy 2d6 i 2k6, zachowując liczbę i typ kości."""
    return Counter(re.findall(r"(?<!\w)(\d*)[dk](\d+)", text, re.I))


GLYPH = re.compile(r"""<span\b[^>]*\bclass=["'][^"']*\baction-glyph\b[^"']*["'][^>]*>(.*?)</span>""", re.S)


def modifiers(text):
    # DC-10 i ST zaklęć –10 wyrażają tę samą różnicę. Pomiń łączniki
    # w wyrazach złożonych oraz zakresy liczbowe w rodzaju 1–3.
    text = text.replace("−", "–").replace("-", "–")
    text = re.sub(r"\b(DC|AC|ST|KP)(?=[+–]\d)", r"\1 ", text)
    # W „No Quarter!” kapitana Fraeza przed premią brakuje spacji („gain a+1 status bonus”).
    text = re.sub(r"\ba(?=\+\d+ status bonus\b)", "a ", text)
    return Counter(re.findall(r"(?<!\w)([+–]\d+)", text))


def issues(source, translation):
    source = source_for_comparison(source)
    reason = problem(source, translation)
    if reason:
        yield reason
    if unchanged_prose(source, translation):
        yield "tekst bez zmian"
    if [m[0] for m in TAG.finditer(source)] != [m[0] for m in TAG.finditer(translation)]:
        yield "inne znaczniki HTML lub ich kolejność"
    if list(map(command_key, TOKEN.findall(source))) != list(map(command_key, TOKEN.findall(translation))):
        yield "inne polecenia Foundry lub ich kolejność"
    if GLYPH.findall(source) != GLYPH.findall(translation):
        yield "inne glify akcji"
    if re.search(r"<unk>|</s>|▁|¤\d+¤|\ue101", translation):
        yield "niezastąpiony znacznik roboczy"
    en, pl = plain(source), plain(translation)
    if numbers(en) != numbers(pl):
        yield "inne liczby w treści"
    if dice(en) != dice(pl):
        yield "inne kości w treści"
    if modifiers(en) != modifiers(pl):
        yield "inne modyfikatory"
    if re.search(r"\b(?:feet|foot|ft)\b", en, re.I) and re.search(
        r"\bmetr(?:y|ów|owym|owe|owy|owego|owa|ową|owej|owych|owymi|ze|ach|ami|u)?\b", pl, re.I
    ) and not re.search(r"\bmet(?:er|re)s?\b", en, re.I):
        yield "metry zamiast stóp"


def decode(value):
    return value[1:] if value.startswith(("'=", "'+", "'-", "'@")) else value


def spreadsheet_cell(value):
    # Zabezpiecz początkowe znaki interpretowane przez arkusze jako formuły.
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value


def review(path, root=ROOT, comparison=None):
    groups = defaultdict(dict)
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for record in csv.DictReader(stream, delimiter="\t"):
            folder, pack, key = (decode(record[col]) for col in ("Katalog", "Kompendium", "Klucz Babele"))
            if folder not in {"lang", "addons"} or not re.fullmatch(r"[\w.-]+", pack) or not key:
                raise ValueError(f"Niepoprawny wiersz kolejki {folder!r} {pack!r} {key!r}")
            if key in groups[folder, pack]:
                raise ValueError(f"Powtórzony klucz {pack} {key}")
            groups[folder, pack][key] = int(record["Znaki opisu EN z HTML"])
    errors = []
    for (folder, pack), entries in groups.items():
        # Starsze kolejki TSV obejmują również osobny moduł dodatków.
        base = root / "lang" if folder == "lang" else root.parent / "lang-pl-addons-pf2e/translation_addons"
        en, pl = [read(base / code / "compendium" / f"{pack}.json")["entries"] for code in ("en", "pl")]
        expected = corrections(pack, {"entries": en})
        for key, size in entries.items():
            counts[folder] += 1
            entry = en.get(key, {})
            field = "descriptionHazard" if "descriptionHazard" in entry else "description"
            original = entry.get(field)
            localized = pl.get(key, {}).get(field)
            if not isinstance(original, str) or not isinstance(localized, str):
                errors.append((folder, pack, key, "brak opisu"))
                continue
            if len(original) != size:
                errors.append((folder, pack, key, "inna długość źródła EN"))
            reference = expected.get(("entries", key, field), original)
            errors.extend((folder, pack, key, message) for message in issues(reference, localized))
            if comparison is not None:
                comparison.append((folder, pack, key, en[key]["name"], pl[key]["name"], original, localized))
    return counts, errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("queue", type=Path, help="Plik TSV zachowany przed tłumaczeniem")
    parser.add_argument("--comparison", type=Path, help="Po udanej kontroli zapisz pełne opisy EN i PL obok siebie w TSV")
    args = parser.parse_args()
    if args.comparison and (args.queue.resolve() == args.comparison.resolve() or args.comparison.suffix != ".tsv"):
        parser.error("Wybierz osobny plik .tsv na porównanie")
    comparison = [] if args.comparison else None
    totals, failures = review(args.queue, comparison=comparison)
    if args.comparison and not failures:
        args.comparison.parent.mkdir(parents=True, exist_ok=True)
        with args.comparison.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream, delimiter="\t")
            writer.writerow(("Katalog", "Kompendium", "Klucz Babele", "Nazwa EN", "Nazwa PL", "Opis EN", "Opis PL"))
            for record in comparison:
                writer.writerow(map(spreadsheet_cell, record))
    for row in failures:
        print(*row, sep="\t")
    print(f'Sprawdzone opisy systemu: {totals["lang"]}. Sprawdzone opisy dodatków: {totals["addons"]}. '
          f'Rozbieżności: {len(failures)}.')
    raise SystemExit(bool(failures))
