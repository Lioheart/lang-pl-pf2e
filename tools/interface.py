"""Sprawdź osobno każdy słownik PF2e, jego przekład i wpis w module.json."""

import argparse
from pathlib import Path
from zipfile import ZipFile

if __package__:
    from .check_descriptions import GLYPH, dice, modifiers, numbers, plain
    from .localize import (LINK_LABEL, ROOT, TOKEN, UI_FILES, balanced, command_key, compare, leaves,
                           read, source_for_comparison, square_brackets)
else:
    from check_descriptions import GLYPH, dice, modifiers, numbers, plain
    from localize import (LINK_LABEL, ROOT, TOKEN, UI_FILES, balanced, command_key, compare, leaves,
                          read, source_for_comparison, square_brackets)

from pf2e import language_sources


def check_text(path, source, translation):
    """Sprawdź dane gry także poza kodem rzutów i wewnątrz podpisów."""
    def commands(value):
        for token in TOKEN.finditer(value):
            # Zmienne, np. {grade} i {base}, mogą zmienić kolejność w zdaniu.
            if not token[0].startswith("{"):
                label = LINK_LABEL.match(value, token.end())
                yield command_key(token[0]), numbers(label[0]) if label else None

    key = ".".join(path)
    source = source_for_comparison(source)
    if not balanced(translation):
        raise ValueError(f"{key} – niedomknięty HTML")
    if square_brackets(source) != square_brackets(translation):
        raise ValueError(f"{key} – zmienione nawiasy kwadratowe")
    if list(commands(source)) != list(commands(translation)):
        raise ValueError(f"{key} – zmieniona kolejność poleceń, podpisy lub ich wartości")
    if GLYPH.findall(source) != GLYPH.findall(translation):
        raise ValueError(f"{key} – zmienione glify akcji")
    en, pl = plain(source), plain(translation)
    if dice(en) != dice(pl) or modifiers(en) != modifiers(pl):
        raise ValueError(f"{key} – zmienione kości lub modyfikatory")
    # W PF2e 8.7.2 oba warianty mają w EN oznaczenie jednej ręki.
    if key == "PF2E.Actions.Interact.Retrieve2H.Title" and source == "Retrieve (1H)":
        en = "Retrieve (2H)"
    if numbers(en) != numbers(pl):
        raise ValueError(f"{key} – inne liczby w treści")


def check_manifest(module):
    paths = [entry["path"] for entry in module["languages"] if entry["lang"] == "pl"
             and entry.get("system") == "pf2e" and not entry.get("module")]
    if paths != [f"lang/pl/{name}" for name in UI_FILES.values()]:
        raise ValueError(f"Niepoprawne słowniki systemowe lub ich kolejność w module.json: {paths}")


def verify(root=ROOT, originals=None):
    """Czytaj pliki bezpośrednio z repozytorium. Nie łącz powtarzających się kluczy."""
    check_manifest(read(root / "module.json"))
    counts = {}
    for en_name, pl_name in UI_FILES.items():
        src = root / "lang/en" / en_name
        if originals is not None and src.read_bytes() != originals[en_name]:
            raise ValueError(f"{en_name} różni się od oryginału z wydania PF2e")
        en, pl = read(src), read(root / "lang/pl" / pl_name)
        errors = list(compare(en, pl))
        if errors:
            raise ValueError(f"{pl_name} – niezgodność z {en_name}: {errors[:5]}")
        values = dict(leaves(pl))
        for key, text in leaves(en):
            check_text(key, text, values[key])
        counts[en_name] = len(values)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", type=Path, help="katalog z system.json i json-assets.zip")
    args = parser.parse_args()
    originals = None
    if args.release:
        manifest = read(args.release / "system.json")
        with ZipFile(args.release / "json-assets.zip") as archive:
            originals = language_sources(archive, manifest)
    counts = verify(originals=originals)
    for name, count in counts.items():
        print(f"{name} → {UI_FILES[name]} – {count} wpisów")
    print(f"Sprawdzono {sum(counts.values())} wpisów w {len(counts)} parach.")


if __name__ == "__main__":
    main()
