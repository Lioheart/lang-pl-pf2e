"""Przygotuj w nowym katalogu EN, przeniesione PL i listę pól do przeglądu."""

import argparse
import csv
import subprocess
import sys
import tempfile
from pathlib import Path

if __package__:
    from .localize import ROOT, check, migrate
else:
    from localize import ROOT, check, migrate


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
    old = [ROOT / "lang"]
    if args.transifex:
        tx = args.transifex / "translation"
        if not all((tx / lang).is_dir() for lang in ("en", "pl")):
            raise ValueError(f"Brak pary en/pl w {tx}")
        old.append(tx)
    with (work / "lang-migracja.tsv").open("w", encoding="utf-8", newline="") as stream:
        migrate(export / "en", export / "pl", old, csv.writer(stream, delimiter="\t"))
    with (work / "lang-przeglad.tsv").open("w", encoding="utf-8", newline="") as stream:
        if check(export / "en", export / "pl", csv.writer(stream, delimiter="\t")):
            raise ValueError("Błędy kontroli w lang")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="Nowy katalog na wynik")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--release", type=Path, help="Katalog z system.json oraz json-assets.zip")
    mode.add_argument("--tag", help="Wymuś wydanie, np. pf2e-8.7.2")
    parser.add_argument("--system-only", action="store_true", help=argparse.SUPPRESS)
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
