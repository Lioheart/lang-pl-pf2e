"""Przygotuj w nowym katalogu EN, przeniesione PL i listę pól do przeglądu."""

import argparse
import csv
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

if __package__:
    from .localize import ROOT, check, migrate, read
else:
    from localize import ROOT, check, migrate, read


def run(script, *args):
    subprocess.run([sys.executable, ROOT / script, *args], check=True)


def prepare(work, args):
    export = work / "lang"
    if args.release:
        manifest = args.release / "system.json"
        run("pf2e.py", "--archive", args.release / "json-assets.zip", "--manifest", manifest,
            "--output", export / "en")
    else:
        tag = ["--tag", args.tag] if args.tag else []
        run("pf2e.py", *tag, "--save-release", work / "release", "--output", export / "en")
        manifest, = (work / "release").glob("pf2e-*/system.json")
    version = read(manifest)
    # Osobne słowniki interfejsu dodatków nie wchodzą w skład json-assets.zip.
    shutil.copytree(ROOT / "lang/en/modules", export / "en/modules")
    sections = [("lang", "translation")]
    if not args.system_only:
        versions = ["--pf2e-version", version["version"], "--foundry-version", version["compatibility"]["verified"]]
        if args.archives:
            source = ["--archives", args.archives]
        else:
            run("pf2e_addons.py", "--audit", *versions)
            source = []
        run("pf2e_addons.py", *versions, *source, "--target", work / "addons")
        sections.append(("addons", "translation_addons"))
    for name, project in sections:
        directory = work / name
        old = [ROOT / name]
        if args.transifex:
            tx = args.transifex / project
            if not all((tx / lang).is_dir() for lang in ("en", "pl")):
                raise ValueError(f"Brak pary en/pl w {tx}")
            old.append(tx)
        if name == "addons":
            old.append(ROOT / "lang")
        with (work / f"{name}-migracja.tsv").open("w", encoding="utf-8", newline="") as stream:
            migrate(directory / "en", directory / "pl", old, csv.writer(stream, delimiter="\t"))
        if name == "lang":
            for path in (ROOT / "lang/pl/modules").glob("*.json"):
                if not (export / "en/modules" / path.name).exists():
                    shutil.copyfile(path, export / "pl/modules" / path.name)
        with (work / f"{name}-przeglad.tsv").open("w", encoding="utf-8", newline="") as stream:
            if check(directory / "en", directory / "pl", csv.writer(stream, delimiter="\t")):
                raise ValueError(f"Błędy kontroli w {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="Nowy katalog na wynik")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--release", type=Path, help="Katalog z system.json oraz json-assets.zip")
    mode.add_argument("--tag", help="Wymuś wydanie, np. pf2e-8.7.2")
    addons = parser.add_mutually_exclusive_group()
    addons.add_argument("--archives", type=Path, help="Katalog lokalnych archiwów dodatków")
    addons.add_argument("--system-only", action="store_true", help="Pomiń kompendia dodatków")
    parser.add_argument("--transifex", type=Path, help="Katalog eksportu tools/download_translate.py")
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists():
        parser.error(f"{output} już istnieje. Podaj nową ścieżkę.")
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=output.parent) as temp:
            stage = Path(temp, "aktualizacja")
            prepare(stage, args)
            stage.rename(output)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Przerwano aktualizację. {exc}\n")
    print(f"Gotowe do przeglądu w {output}")


if __name__ == "__main__":
    main()
