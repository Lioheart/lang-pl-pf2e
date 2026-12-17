"""Eksport tylko do odczytu z Transifex, na podstawie skryptu download_translate.py."""

import argparse
import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from dotenv import dotenv_values
from transifex.api import transifex_api as tfx

PROJECT = "o:foundry_pl:p:pf2e-pl"
UI = {"en.json", "action-en.json", "kingmaker-en.json", "re-en.json"}


def target_path(root, name, lang):
    if not re.fullmatch(r"[\w.-]+\.json", name, flags=re.ASCII):
        raise ValueError(f"Nieobsługiwana nazwa zasobu {name!r}")
    if name in UI:
        return root / "translation" / lang / (name.removesuffix("en.json") + lang + ".json")
    group = "translation" if name.startswith("pf2e.") else "translation_addons"
    return root / group / lang / "compendium" / name


def download(job):
    resource, language, path = job
    for attempt in range(3):
        try:
            if language is None:
                url = tfx.ResourceStringsAsyncDownload.download(resource=resource, interval=1)
            else:
                url = tfx.ResourceTranslationsAsyncDownload.download(
                    resource=resource, language=language, interval=1
                )
            if not url.startswith("https://"):
                raise ValueError("Oczekiwano HTTPS")
            response = requests.get(url, timeout=90)
            response.raise_for_status()
            if not isinstance(json.loads(response.content), dict):
                raise ValueError("Oczekiwano obiektu JSON")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(response.content)
            return True
        except Exception as error:
            # Nie wypisuj odpowiedzi API ani podpisanego adresu zasobu.
            if attempt == 2:
                print(f"Błąd pobierania {path} ({type(error).__name__})")
                return False
            time.sleep(3 * (attempt + 1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--env", type=Path, default=Path(".env"))
    parser.add_argument("--output", type=Path, required=True, help="Oddzielny katalog eksportu")
    parser.add_argument("--resume", action="store_true", help="Pomiń już zapisane zasoby tego eksportu")
    args = parser.parse_args()
    token = os.environ.get("TRANSIFEX_TOKEN") or dotenv_values(args.env).get("TRANSIFEX_TOKEN")
    if not token:
        parser.error("Brakuje TRANSIFEX_TOKEN w środowisku lub pliku .env")
    if args.output.exists() and any(args.output.iterdir()) and not args.resume:
        parser.error("Katalog eksportu musi być pusty. W celu wznowienia użyj --resume.")
    tfx.setup(auth=token)
    try:
        resources = list(tfx.Resource.filter(project=PROJECT).all())
        polish = tfx.Language.get(code="pl")
    except Exception as error:
        raise SystemExit(f"Brak dostępu do projektu {PROJECT} ({type(error).__name__})") from None
    jobs = []
    paths = set()
    for resource in resources:
        name = resource.attributes.get("name") or resource.slug
        for code, language in (("en", None), ("pl", polish)):
            path = target_path(args.output, name, code)
            if path in paths:
                parser.error(f"Powtórzona ścieżka {path}")
            paths.add(path)
            if not (args.resume and path.is_file()):
                jobs.append((resource, language, path))
    print(f"Zasoby projektu {len(resources)}, do pobrania {len(jobs)} plików", flush=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        count = sum(pool.map(download, jobs))
    print(f"Pobrano {count} z {len(jobs)} plików")
    return int(count != len(jobs) or not resources)


if __name__ == "__main__":
    raise SystemExit(main())
