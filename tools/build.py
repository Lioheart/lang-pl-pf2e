"""Sprawdź katalogi i zbuduj instalacyjny ZIP bez narzędzi, kluczy API oraz archiwów źródłowych."""

import hashlib
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

if __package__:
    from .interface import check_manifest
    from .localize import ROOT, UI_FILES, check, read
else:
    from interface import check_manifest
    from localize import ROOT, UI_FILES, check, read


def inventory(root):
    manifest = read(root / "module.json")
    if manifest["id"] != "lang-pl-pf2e" or manifest.get("packs"):
        raise ValueError("Nieprawidłowy moduł językowy")
    check_manifest(manifest)
    sources = read(root / "addons/sources.json")
    systems = manifest["relationships"]["systems"]
    system = next(entry for entry in systems if entry["id"] == "pf2e")
    if (system["compatibility"]["verified"] != sources["pf2e"] or
            manifest["compatibility"]["verified"] != sources["foundry"]):
        raise ValueError("Manifest i wykaz kompendiów wskazują różne wersje")
    if read(root / "addons/modules.json")["active"].keys() != sources["modules"].keys():
        raise ValueError("Źródła nie odpowiadają aktywnym dodatkom")
    en = root / "addons/en/compendium"
    checksums = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in en.glob("*.json")}
    if not checksums or checksums != sources["files"]:
        raise ValueError("Niezgodne sumy kontrolne kompendiów dodatków")
    names = {
        Path("module.json"), Path("LICENSE"), Path("Girassol-Regular.ttf"), Path("babele-register.js"),
        *(Path("lang/en", name) for name in UI_FILES),
        Path("lang/en/item-mapping.json"), Path("static/party.png"),
        Path("static/cover.webp"), Path("static/pathfinder_icon.svg"), Path("licenses/Girassol-OFL.txt"),
        Path("licenses/ORCLicense.md"), Path("licenses/OpenGameLicense.md")
    }
    for pattern in ("scripts/*.js", "styles/*.css", "lang/en/modules/*.json",
                    "lang/en/compendium/*.json", "lang/pl/compendium/*.json",
                    "addons/en/compendium/*.json", "addons/pl/compendium/*.json"):
        names.update(path.relative_to(root) for path in root.glob(pattern))
    for language in manifest["languages"]:
        path = Path(language["path"])
        if language["lang"] != "pl" or language["system"] != "pf2e":
            raise ValueError(f"Niewłaściwe warunki języka w {path}")
        module = language.get("module")
        if module and path != Path("lang/pl/modules", f"{module}.json"):
            raise ValueError(f"Nieoczekiwana ścieżka {path}")
        names.add(path)
        read(root / path)
    for script in manifest["esmodules"] + manifest["styles"]:
        if Path(script) not in names:
            raise ValueError(f"Brak pliku z manifestu {script}")
    for path in names:
        local = root / path
        if not local.is_file() or local.resolve() != local or not local.stat().st_size:
            raise ValueError(f"Brak lub niedozwolone źródło {path}")
    return sorted(names)


def build(root=ROOT):
    files = inventory(root)
    for directory in (root / "lang", root / "addons"):
        if check(directory / "en", directory / "pl"):
            raise ValueError("Wykryto błędy przekładu")
    output = root / "dist/lang-pl-pf2e.zip"
    output.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        path = Path(temp, output.name)
        with ZipFile(path, "w") as archive:
            for name in files:
                # Stała data i prawa dają ten sam ZIP dla tych samych plików.
                entry = ZipInfo(f"{output.stem}/{name.as_posix()}")
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, (root / name).read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=7)
        with ZipFile(path) as archive:
            if broken := archive.testzip():
                raise ValueError(f"Błąd weryfikacji ZIP – {broken}")
        path.replace(output)
    print(f"{output} · plików {len(files)} · SHA-256 {hashlib.sha256(output.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    build()
