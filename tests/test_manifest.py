import re
import unittest

from tools.build import inventory
from tools.localize import ROOT, read, unchanged_prose


class ManifestTest(unittest.TestCase):
    def test_release_contains_runtime_only(self):
        names = {path.as_posix() for path in inventory(ROOT)}
        for path in ("module.json", "lang/en/item-mapping.json", "lang/pl/pl.json",
                     "scripts/item-payload-language-toggle.js", "styles/pf2e.css"):
            self.assertIn(path, names)
        for path in names:
            self.assertFalse(path.endswith((".py", ".env", ".zip")) or path.startswith(("packs/", ".")))
            if path.endswith(".js"):
                for src in re.findall(r'["\'](\.[./][^"\']+\.js)["\']', (ROOT / path).read_text()):
                    dest = (ROOT / path).parent / src
                    self.assertIn(dest.resolve().relative_to(ROOT).as_posix(), names)

    def test_stylesheet(self):
        manifest = read(ROOT / "module.json")
        css = (ROOT / manifest["styles"][0]).read_text()
        self.assertIn('font-family: "Girassol-Regular"', css)
        self.assertIn('--serif-condensed: "Girassol-Regular", "Modesto Condensed", serif', css)
        self.assertIn('--serif-condensed-old: "Modesto Condensed", serif', css)
        self.assertIn('--sans-serif: "Signika", Roboto, sans-serif', css)
        for url in re.findall(r"""url\(["']?(.*?)["']?\)""", css):
            self.assertTrue((ROOT / "styles" / url).is_file(), url)
        self.assertEqual((ROOT / "Girassol-Regular.ttf").read_bytes()[:4], b"\0\1\0\0")

    def test_module_languages(self):
        manifest = read(ROOT / "module.json")
        actual = [lang["path"] for lang in manifest["languages"]]
        expected = [file.relative_to(ROOT).as_posix() for file in (ROOT / "lang/pl/modules").glob("*.json")]
        self.assertEqual(actual[:4], ["lang/pl/pl.json", "lang/pl/action-pl.json",
                                      "lang/pl/re-pl.json", "lang/pl/kingmaker-pl.json"])
        self.assertCountEqual(actual[4:], expected)
        paths = {path.as_posix() for path in inventory(ROOT)}
        for prefix in ("", "action-", "re-", "kingmaker-"):
            for locale in ("en", "pl"):
                self.assertIn(f"lang/{locale}/{prefix}{locale}.json", paths)

    def test_prose_without_translated_link_labels(self):
        self.assertTrue(unchanged_prose("<p>Test @UUID[abc]{Example}</p>", "Test @UUID[abc]{Przykład}"))
        self.assertFalse(unchanged_prose("You can fly.", "Możesz latać."))
        self.assertFalse(unchanged_prose("@UUID[x]{Strike}", "@UUID[x]{Atak}"))

    def test_essential_descriptions(self):
        for pack in ("classes", "ancestries", "ancestryfeatures", "heritages", "backgrounds",
                     "actionspf2e", "conditionitems", "familiar-abilities"):
            with self.subTest(pack=pack):
                en, pl = [read(ROOT / "lang" / locale / "compendium" / f"pf2e.{pack}.json")["entries"]
                          for locale in ("en", "pl")]
                pending = [key for key, entry in en.items() if entry.get("description") and
                           unchanged_prose(entry["description"], pl[key]["description"])]
                self.assertEqual(pending, [])


if __name__ == "__main__":
    unittest.main()
