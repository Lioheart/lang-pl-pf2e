"""Przenoszenie tłumaczeń i kontrola zgodności ze źródłami PF2e/Babele."""

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if __package__ in (None, ""):
    sys.path.insert(0, str(ROOT))
from pf2e import UI_FILES
from tools.errata import corrections, restore_automation, supplement, take_automation

# Argumenty wzbogaconego tekstu zawierają zagnieżdżone nawiasy (np. @Damage).
# Etykieta po zamknięciu nawiasu jest tłumaczalna, parametr {name} nie jest.
BRACKETS = r"[^\[\]]*"
for _ in range(4):
    BRACKETS = rf"[^\[\]]*(?:\[{BRACKETS}\][^\[\]]*)*"
TOKEN = re.compile(
    rf"@\w+\[{BRACKETS}\]|\[\[{BRACKETS}\]\]|"
    r"(?<!\])\{[\w][\w.|:-]*\}|@(?:actor|item|target|origin|self|mod|level)\b[\w.-]*"
)
TAG = re.compile(r"</?([A-Za-z][\w-]*)\b[^>]*>")
LINK_LABEL = re.compile(r"(?<=\])\{[^{}\n]+\}")
# Podpis rzutu zaczyna się po #. Fragmenty adresów @UUID i argumenty
# innych poleceń, nawet jeśli zawierają #, pozostają częścią kodu.
ROLL_LABEL = re.compile(
    r"\[\[/(?:r|roll|gmr|gmroll|br|blindroll|sr|selfroll|pr|publicroll)\s+"
    r"[^#\r\n]+#(?P<label>[^\[\]{}<>@#\r\n]+)\]\]"
)
ACTIVE = re.compile(r"<(?:script|iframe|object|embed)\b|\bon\w+\s*=|javascript\s*:", re.I)
ICU_FORMAT = re.compile(r"\{([\w.-]+),\s*(plural|select),")
ICU_BRANCH = re.compile(r"\s*(=?[\w.-]+)\s*\{")


def unique_pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"Zduplikowany klucz {key!r}")
        result[key] = value
    return result


def read(path, *, strict=True):
    try:
        return json.loads(path.read_bytes(), object_pairs_hook=unique_pairs if strict else None)
    except ValueError as exc:
        raise ValueError(f"{path}: {exc}") from exc


def read_reference(path):
    """Wczytaj oryginał do porównania z PL, uwzględniając tylko wskazane pola."""
    data = read(path)
    if path.parent.name == "compendium":
        supplement(path.stem, data)
        for field, text in corrections(path.stem, data).items():
            target = data
            for key in field[:-1]:
                target = target[key]
            target[field[-1]] = text
    return data


def read_translation(path):
    """Wczytaj polskie teksty i sprawdź odrębne pola mechaniki."""
    data = read(path)
    if path.parent.name == "compendium":
        take_automation(path.stem, data)
    return data


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=4) + "\n", encoding="utf-8")


def leaves(obj, path=()):
    if isinstance(obj, dict):
        for key, value in obj.items():
            yield from leaves(value, path + (key,))
    elif isinstance(obj, list):
        for i, value in enumerate(obj):
            yield from leaves(value, path + (str(i),))
    else:
        yield path, obj


def transform(obj, translate, path=()):
    if isinstance(obj, dict):
        return {k: transform(v, translate, path + (k,)) for k, v in obj.items()}
    if isinstance(obj, list):
        return [transform(v, translate, path + (str(i),)) for i, v in enumerate(obj)]
    return translate(path, obj) if isinstance(obj, str) else obj


def load_old(root, lang, rel):
    path = root / lang / (target_name(rel) if lang == "pl" else rel)
    if str(rel) in UI_FILES and not (root / "en" / rel).is_file():
        # Zgodność z wydaniem, które trzymało wszystkie napisy razem.
        path = root / lang / f"{lang}.json"
    if not path.is_file():
        return {}
    data = read(path, strict=False)
    if lang == "en" and rel.parent.name == "compendium":
        supplement(rel.stem, data)
    return data


def command_key(token):
    """Porównaj kod rzutu dosłownie, a w jego podpisie zachowaj liczby."""
    if "#" in token and (roll := ROLL_LABEL.fullmatch(token)):
        label = roll["label"]
        if label.strip():
            return token[:roll.start("label")], tuple(re.findall(r"\d+", label))
    return token


def icu_parts(value):
    """Rozróżnij treść wariantu ICU (other {Bridges}) i zwykły parametr {name}."""
    masked = list(value)
    syntax, stack = [], []
    start = 0
    for m in re.finditer(r"[{}#]", value):
        pos = m.start()
        if m[0] == "#":
            syntax.append("#")
        elif m[0] == "}":
            if not stack:
                raise ValueError("Nadmiarowy nawias ICU")
            syntax.append(stack.pop())
            start = m.end()
        elif stack and stack[-1] == "format":
            branch = ICU_BRANCH.fullmatch(value, start, pos + 1)
            if not branch:
                raise ValueError("Brak selektora wariantu ICU")
            syntax.append(branch[1])
            masked[pos] = " "
            stack.append("variant")
        elif fmt := ICU_FORMAT.match(value, pos):
            syntax.append(fmt.groups())
            stack.append("format")
            start = fmt.end()
        else:
            stack.append("parameter")
    if stack:
        raise ValueError("Niedomknięty nawias ICU")
    return "".join(masked), tuple(syntax)


def tokens(value):
    result = Counter()
    if ICU_FORMAT.search(value):
        value, syntax = icu_parts(value)
        result[("ICU", syntax)] += 1
    result.update(map(command_key, TOKEN.findall(value)))
    return result


def square_brackets(value):
    """Zachowaj też nawiasy poza poleceniami, np. [PU 10]."""
    return re.findall(r"[\[\]]", value)


def balanced(value):
    stack = []
    for match in TAG.finditer(value):
        tag = match[1].lower()
        if tag in {"br", "img", "hr", "input", "source", "wbr", "col"} or match[0].endswith("/>"):
            continue
        if match[0].startswith("</"):
            if not stack or stack.pop() != tag:
                return False
        else:
            stack.append(tag)
    return not stack


def source_for_comparison(text):
    """W History's Repetition (7-8) eksport 8.7.2 nie domyka pierwszego testu."""
    if text == ("<p>@Check[thievery|dc:28 (expert) to pick apart the pebbles, or "
                "@Check[warfare-lore|dc:24] (trained) to recognize and recreate the battle</p>"):
        return text.replace("dc:28 ", "dc:28] ")
    return text


def problem(en, pl):
    if not isinstance(pl, str) or (en.strip() and not pl.strip()):
        return "pusta wartość lub inny typ"
    en = source_for_comparison(en)
    if pl == en:
        return None
    try:
        if tokens(en) != tokens(pl):
            return "inne parametry lub odsyłacze"
    except ValueError as exc:
        return str(exc)
    if "#" in en and "[[" in en and square_brackets(en) != square_brackets(pl):
        return "inne nawiasy kwadratowe w tekście z rzutem"
    if ACTIVE.search(pl) and not ACTIVE.search(en):
        return "aktywny HTML"
    if "<" in pl and not balanced(pl) and balanced(en):
        return "niedomknięty HTML"
    return None


def normalize(value):
    return " ".join(value.replace("’", "'").replace("‑", "-").split())


def unchanged_prose(en, pl):
    """Wyłap też opis po angielsku, w którym przetłumaczono tylko podpisy łączy."""
    def prose(text):
        return normalize(TAG.sub(" ", TOKEN.sub(" ", LINK_LABEL.sub("", text))))

    original = prose(en)
    return bool(re.search(r"[a-zA-Z]{2}", original)) and original == prose(pl)


def matching_code(old, new):
    """Rozpoznaj ten sam odsyłacz po zmianie formatu UUID lub literówce."""
    if old == new:
        return True
    tag = new.partition("[")[0]
    if old.partition("[")[0] != tag:
        return False
    if tag != "@UUID":
        return True

    def compact(value):
        value = re.sub(r"\s+", "", value)
        return re.sub(r"\.(Item|Actor|JournalEntry|RollTable|Macro)\.", ".", value)

    a, b = compact(old), compact(new)
    if a == b:
        return True
    # Stare dane gubiły powtórzoną literę w 16-znakowym ID. Nie podmieniaj
    # pełnych, ale różnych identyfikatorów według pozycji w zdaniu.
    prefix, _, part = a.rpartition(".")
    expected_prefix, _, expected = b.rpartition(".")
    if prefix != expected_prefix or len(part) >= len(expected):
        return False
    return re.sub(r"(.)\1+", r"\1", part) == re.sub(r"(.)\1+", r"\1", expected)


def restore(en, pl):
    """Przywróć kod Foundry przy jednoznacznym dopasowaniu do oryginału."""
    if not isinstance(pl, str):
        return None
    en = source_for_comparison(en)
    pl = pl.replace("<p></em>", "<p><em>")
    if not problem(en, pl):
        return pl
    # Podmiana parametrów według pozycji mogłaby nadpisać treść wariantów.
    if ICU_FORMAT.search(en) or ICU_FORMAT.search(pl):
        return None
    old = TOKEN.findall(pl)
    new = TOKEN.findall(en)
    if old and len(old) == len(new) and all(matching_code(a, b) for a, b in zip(old, new)):
        # Nie przestawiaj już poprawnych linków po zmianie kolejności w przekładzie.
        if tokens(en) != tokens(pl) and all(a == b or a not in new for a, b in zip(old, new)):
            # Naprawa innego odsyłacza nie powinna cofać przekładu podpisu rzutu.
            replacements = iter(a if command_key(a) == command_key(b) else b
                                for a, b in zip(old, new))
            pl = TOKEN.sub(lambda _: next(replacements), pl)
    # Naprawiono m.in. skopiowane znaczniki zamykające zamiast otwierających.
    if not balanced(pl) and balanced(en):
        tags = TAG.findall(en)
        if tags and tags == TAG.findall(pl):
            replacements = iter(m[0] for m in TAG.finditer(en))
            pl = TAG.sub(lambda _: next(replacements), pl)
    return None if problem(en, pl) else pl


def canonical(path):
    # Tylko przy wyszukiwaniu starych tłumaczeń. W pliku zachowujemy PF2E.Kingmaker.
    if path[0].startswith(("PF2E.", "SF2E.")):
        return (*path[0].split("."), *path[1:])
    # Dawny ekstraktor nazywał elementy aktora np. „strike-melee->Jaws”.
    if len(path) >= 4 and path[0] == "entries":
        if path[2] == "items":
            return (*path[:3], path[3].rpartition("->")[-1], *path[4:])
        if path[2] == "skills" and len(path) == 5 and path[-1] == "label":
            return (*path[:4], "special", "0", "label")
    return path


def legacy_index(source, target, *, reviewed=False):
    """Każdy przekład musi być sparowany z ówczesnym angielskim źródłem."""
    targets = dict(leaves(target))
    pairs = defaultdict(list)
    for path, en in leaves(source):
        pl = targets.get(path)
        if path[0] == "mapping" or not isinstance(en, str) or not isinstance(pl, str):
            continue
        # Sprawdzone nazwy (np. Crescendo) i teksty interfejsu mogą brzmieć
        # identycznie w obu językach. Zachowuj je tylko przy zgodności klucza.
        keep = path[0] == "folders" or (reviewed and (path[0] != "entries" or field_group(path) == "name"))
        if pl.strip() and (keep or pl != en):
            pairs[canonical(path)].append((en, pl))
    return pairs


def field_group(path):
    if path[0] == "folders" or (path[0] == "entries" and len(path) == 2):
        return "folder"
    if path[0] == "entries":
        if path[-2] == "grantedItems":
            return "name"
        # Nie łącz indeksów list o różnym przeznaczeniu, np. etykiet
        # licznika i specjalizacji Wiedzy.
        return path[-2] if path[-1].isdigit() else path[-1]
    return "interface"


def sources(source):
    for name in UI_FILES:
        if (source / name).is_file():
            yield Path(name)
    for folder in ("compendium", "modules"):
        for path in sorted((source / folder).glob("*.json")):
            yield path.relative_to(source)


def target_name(rel):
    return Path(UI_FILES.get(str(rel), rel))


def migrate(source, target, old, log=None):
    """Pracuj na nowych kluczach. Awaryjnie pozostaw aktualny tekst EN."""
    if source.resolve() == target.resolve():
        raise ValueError("EN i PL muszą być w różnych katalogach")
    files = list(sources(source))
    if not files or not any((o / "pl").is_dir() and (o / "en").is_dir() for o in old):
        raise ValueError("Brak bieżących lub poprzednich źródeł EN/PL.")
    if target.exists() and any((target / target_name(p)).exists() for p in files):
        raise ValueError("Wynik już istnieje. Użyj nowego katalogu, aby zachować poprawki redakcyjne.")
    stats = Counter()
    # Kopia pełnego eksportu może znajdować się poza katalogiem projektu.
    reviewed = {root for root in old if root.resolve() == ROOT / "lang" or
                (root / "en/item-mapping.json").is_file()}
    # Pamięć ograniczona do jednoznacznych odpowiedników w tym samym rodzaju pola.
    memory = defaultdict(set)
    for root in old:
        for rel in sources(root / "en"):
            pairs = legacy_index(load_old(root, "en", rel), load_old(root, "pl", rel))
            for path, candidates in pairs.items():
                for en, pl in candidates:
                    if len(en) > 2 and path[0] != "label" and field_group(path) != "folder":
                        memory[field_group(path), normalize(en)].add(pl)
    for rel in files:
        current = read(source / rel)
        expected = {}
        if rel.parent.name == "compendium":
            supplement(rel.stem, current)
            expected = corrections(rel.stem, current)
        indices = []
        automation = {}
        for root in old:
            previous = load_old(root, "pl", rel)
            if not automation and previous and rel.parent.name == "compendium":
                automation = take_automation(rel.stem, previous, required=False)
            indices.append(legacy_index(load_old(root, "en", rel), previous, reviewed=root in reviewed))

        def translate(path, en):
            if path[0] == "mapping" or not en.strip():
                return en
            reason = "brak"
            for index in indices:
                pairs = index.get(canonical(path), ())
                accepted = {p for e, p in pairs if normalize(e) == normalize(en) or path == ("label",)}
                if len(accepted) == 1:
                    candidate = restore(expected.get(path, en), next(iter(accepted)))
                    if candidate is not None:
                        stats["klucz"] += 1
                        return candidate
                    reason = "format"
                elif pairs:
                    reason = "zmiana"
            options = memory.get((field_group(path), normalize(en)), ())
            if len(options) == 1:
                candidate = restore(expected.get(path, en), next(iter(options)))
                if candidate is not None:
                    stats["pamięć"] += 1
                    return candidate
            stats[reason] += 1
            if log:
                log.writerow([rel.stem, reason, "/".join(path), en])
            return en

        translated = transform(current, translate)
        write(target / target_name(rel), restore_automation(rel.stem, translated, automation))
    print(f"Pliki {len(files)}, pola {dict(stats)}")


def compare(en, pl, path=()):
    if type(en) is not type(pl):
        yield path, "różne typy"
    elif path == ("mapping",):
        if en != pl:
            yield path, "zmienione mapowanie"
    elif isinstance(en, dict):
        for key in en.keys() ^ pl.keys():
            yield path + (key,), "brak klucza po jednej stronie"
        for key in en.keys() & pl.keys():
            yield from compare(en[key], pl[key], path + (key,))
    elif isinstance(en, list):
        if len(en) != len(pl):
            yield path, "inna długość tablicy"
        for i, (a, b) in enumerate(zip(en, pl)):
            yield from compare(a, b, path + (str(i),))
    elif isinstance(en, str):
        if issue := problem(en, pl):
            yield path, issue
    elif en != pl:
        yield path, "zmieniona wartość techniczna"


def check(source, target, log=None):
    files = list(sources(source))
    errors = 0
    if not files:
        raise ValueError("Brak plików do sprawdzenia")
    if (source / "item-mapping.json").is_file() or source.resolve() == ROOT / "lang/en":
        missing = [name for name in UI_FILES if Path(name) not in files]
        if missing:
            raise ValueError(f"Brak słowników EN: {missing}")
    for en_name, pl_name in UI_FILES.items():
        if (source / en_name).is_file() != (target / pl_name).is_file():
            raise ValueError(f"Niekompletna para interfejsu: {en_name} i {pl_name}")
    extra = {p.relative_to(target) for p in (target / "compendium").glob("*.json")} - set(files)
    if extra:
        raise ValueError(f"Nieaktualne pliki PL: {sorted(map(str, extra))}")
    for rel in files:
        en = read_reference(source / rel)
        pl = read_translation(target / target_name(rel))
        for path, issue in compare(en, pl):
            print(rel, "/".join(path), issue)
            errors += 1
        if log:
            translated = dict(leaves(pl))
            for path, value in leaves(en):
                if path[0] == "mapping" or not isinstance(value, str):
                    continue
                result = translated.get(path)
                if value == result:
                    log.writerow([rel.stem, "EN=PL", "/".join(path), value])
                elif isinstance(result, str) and unchanged_prose(value, result):
                    log.writerow([rel.stem, "proza EN", "/".join(path), value])
    print(f"Sprawdzono {len(files)} par plików, błędy: {errors}")
    return int(bool(errors))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["migrate", "check"])
    parser.add_argument("--source", type=Path, default=ROOT / "lang/en")
    parser.add_argument("--target", type=Path, default=ROOT / "lang/pl")
    parser.add_argument("--old", action="append", type=Path, help="Katalog z en/ i pl/. Pierwszeństwo ma pierwszy.")
    parser.add_argument("--report", type=Path, help="Lista pól do przeglądu w formacie TSV")
    args = parser.parse_args()
    report = args.report.open("w", encoding="utf-8", newline="") if args.report else None
    log = csv.writer(report, delimiter="\t") if report else None
    try:
        if args.command == "check":
            return check(args.source, args.target, log)
        if not args.old:
            parser.error("Podaj co najmniej jeden katalog --old")
        migrate(args.source, args.target, args.old, log)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    finally:
        if report:
            report.close()


if __name__ == "__main__":
    raise SystemExit(main())
