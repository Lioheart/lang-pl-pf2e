"""Regresje zauważone przy migracji z GitLaba i Transifex."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from tools.localize import check, compare, migrate, problem, read, restore, write


class LocalizationTest(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.old = self.root / "old"
        self.en = self.root / "new/en"
        self.pl = self.root / "new/pl"
        self.pack = Path("compendium/pf2e.test.json")

    def migrate(self, *others):
        with contextlib.redirect_stdout(io.StringIO()):
            migrate(self.en, self.pl, [self.old, *others])

    def test_exact_key_memory_and_changed_source(self):
        write(self.old / "en" / self.pack, {"entries": {
            "A": {"name": "Spell", "description": "1 round"},
            "B": {"name": "Heal", "description": "3 rounds"},
            "C": {"name": "Heal", "description": "3 rounds"}}})
        write(self.old / "pl" / self.pack, {"entries": {
            "A": {"name": "Zaklęcie", "description": "1 runda"},
            "B": {"name": "Leczenie", "description": "3 rundy"},
            "C": {"name": "Wylecz", "description": "3 rundy"}}})
        write(self.en / self.pack, {"mapping": {"description": "system.description.value"},
                                   "entries": {"A": {"name": "Spell", "description": "5 rounds"},
                                               "B": {"name": "Heal"},
                                               "D": {"name": "Heal", "description": "3 rounds"},
                                               "E": {"name": "Spell", "count": 3}}})
        self.migrate()
        result = read(self.pl / self.pack)
        self.assertEqual(result["entries"]["A"], {"name": "Zaklęcie", "description": "5 rounds"})
        self.assertEqual(result["entries"]["B"]["name"], "Leczenie")
        self.assertEqual(result["entries"]["D"], {"name": "Heal", "description": "3 rundy"})
        self.assertEqual(result["entries"]["E"], {"name": "Zaklęcie", "count": 3})
        self.assertFalse(list(compare(read(self.en / self.pack), result)))
        with self.assertRaises(ValueError):
            self.migrate()

    def test_old_module_and_language_files(self):
        write(self.old / "en/action-en.json", {"PF2E.Actions": {"Jump": "Jump"}})
        write(self.old / "pl/action-pl.json", {"PF2E.Actions": {"Jump": "Skok"}})
        write(self.old / "en/en.json", {"PF2E": {"Background": "Background"}})
        write(self.old / "pl/pl.json", {"PF2E": {"Background": "Przeszłość"}})
        write(self.en / "en.json", {"PF2E": {"Background": "Background"}})
        write(self.en / "action-en.json", {"PF2E": {"Actions": {"Jump": "Jump"}}})
        for name, key in [("re", "PF2E"), ("kingmaker", "PF2E.Kingmaker")]:
            content = {key: {"Background": {"Favored": "Favored"}}}
            write(self.old / f"en/{name}-en.json", content)
            write(self.en / f"{name}-en.json", content)
            write(self.old / f"pl/{name}-pl.json", {key: {"Background": {"Favored": name}}})
        write(self.en / "item-mapping.json", {"name": "name"})
        write(self.old / "en/modules/demo.json", {"X": "Test"})
        write(self.old / "pl/modules/demo.json", {"X": "Próba"})
        write(self.en / "modules/demo.json", {"X": "Test"})
        self.migrate()
        self.assertEqual(read(self.pl / "pl.json"), {"PF2E": {"Background": "Przeszłość"}})
        self.assertEqual(read(self.pl / "action-pl.json")["PF2E"]["Actions"]["Jump"], "Skok")
        self.assertEqual(read(self.pl / "re-pl.json")["PF2E"]["Background"]["Favored"], "re")
        self.assertEqual(read(self.pl / "kingmaker-pl.json")["PF2E.Kingmaker"]["Background"]["Favored"], "kingmaker")
        self.assertEqual(read(self.pl / "modules/demo.json")["X"], "Próba")
        self.assertFalse((self.pl / "item-mapping.json").exists())
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check(self.en, self.pl), 0)
        write(self.pl / self.pack, {})
        with self.assertRaises(ValueError):
            check(self.en, self.pl)

    def test_from_combined_language_to_original_files(self):
        write(self.old / "en/en.json", {"PF2E": {"Kingmaker": {"Army": "Army"}, "Actions": {"Jump": "Jump"}}})
        write(self.old / "pl/pl.json", {"PF2E": {"Kingmaker": {"Army": "Armia"}, "Actions": {"Jump": "Skok"}}})
        write(self.en / "kingmaker-en.json", {"PF2E.Kingmaker": {"Army": "Army"}})
        write(self.en / "action-en.json", {"PF2E": {"Actions": {"Jump": "Jump"}}})
        self.migrate()
        self.assertEqual(read(self.pl / "kingmaker-pl.json"), {"PF2E.Kingmaker": {"Army": "Armia"}})
        self.assertEqual(read(self.pl / "action-pl.json"), {"PF2E": {"Actions": {"Jump": "Skok"}}})
        self.assertFalse((self.pl / "pl.json").exists())

    def test_newest_matching_translation_wins(self):
        second = self.root / "older"
        for root, word in [(self.old, "Atut"), (second, "Talent")]:
            write(root / "en/en.json", {"X": "Feat"})
            write(root / "pl/pl.json", {"X": word})
        write(self.en / "en.json", {"X": "Feat"})
        self.migrate(second)
        self.assertEqual(read(self.pl / "pl.json")["X"], "Atut")

    def test_folder_names_are_local_to_pack(self):
        write(self.old / "en" / self.pack, {"folders": {"Demon": "Demon"}})
        write(self.old / "pl" / self.pack, {"folders": {"Demon": "Wiedza o Demonach"}})
        addon = Path("compendium/demo.pack.json")
        new = {"folders": {"Demon": "Demon"}, "entries": {"A": {"name": "Demon"}}}
        write(self.en / addon, new)
        self.migrate()
        self.assertEqual(read(self.pl / addon), new)

    def test_existing_folder_takes_priority_even_when_identical(self):
        tx = self.root / "transifex"
        same = {"folders": {"Demon": "Demon"}}
        write(self.en / self.pack, same)
        write(self.old / "en" / self.pack, same)
        write(self.old / "pl" / self.pack, same)
        write(tx / "en" / self.pack, same)
        write(tx / "pl" / self.pack, {"folders": {"Demon": "Wiedza o Demonach"}})
        self.migrate(tx)
        self.assertEqual(read(self.pl / self.pack), same)

    def test_legacy_actor(self):
        for lang, name, label in [("en", "Jaws", "In water"), ("pl", "Szczęki", "W wodzie")]:
            write(self.old / lang / self.pack, {"entries": {"Fish": {
                "items": {"strike-melee->Jaws": {"name": name}},
                "skills": {"athletics": {"label": label}}}}})
        write(self.en / self.pack, {"entries": {"Fish": {
            "items": {"Jaws": {"name": "Jaws"}},
            "skills": {"athletics": {"special": [{"label": "In water"}]}}}}})
        self.migrate()
        fish = read(self.pl / self.pack)["entries"]["Fish"]
        self.assertEqual(fish["items"]["Jaws"]["name"], "Szczęki")
        self.assertEqual(fish["skills"]["athletics"]["special"][0]["label"], "W wodzie")

    def test_foundry_parameters_and_markup(self):
        self.assertIsNone(problem("{actor} and {target}", "{target} oraz {actor}"))
        self.assertTrue(problem("{actor} and {target}", "{actor} oraz {actor}"))
        self.assertTrue(problem("Hello", '<img src="a" onerror="x()">'))
        self.assertTrue(problem("<p>Test</p>", "<p>Próba"))
        self.assertTrue(problem("@Damage[2d6[fire]]", "@Damage[2d6[ogień]]"))
        self.assertTrue(problem("[[/r 3d6]]", "[[/r 2d6]]"))
        self.assertIsNone(problem("[[/act grapple]]", "[[/act grapple]]{Chwytanie}"))
        self.assertTrue(problem("Text", " "))

    def test_uuid_restoration_and_order(self):
        a = "@UUID[Compendium.pf2e.actionspf2e.Item.wt6jdjjje16Nx34f]"
        b = "@UUID[Compendium.pf2e.actionspf2e.Item.2u915NdUyQan6uKF]"
        self.assertEqual(restore(a, a.replace(".Item.", ".")), a)
        self.assertEqual(restore(a, a.replace("jjj", "jj")), a)
        self.assertEqual(restore(b, b.replace("2u", "2 u")), b)
        self.assertEqual(restore(a + b, b + a), b + a)
        self.assertIsNone(restore(a, b))

    def test_roll_label_during_link_restoration(self):
        link = "@UUID[Compendium.pf2e.actionspf2e.Item.wt6jdjjje16Nx34f]"
        source = "[[/r 1d20+17 #Counteract Check]] " + link
        translated = "[[/r 1d20+17 #Test przeciwdziałania]] " + link
        self.assertIsNone(problem(source, translated))
        self.assertEqual(restore(source, translated.replace(".Item.", ".")), translated)
        self.assertTrue(problem("@UUID[JournalEntry.id#rules]", "@UUID[JournalEntry.id#zasady]"))
        self.assertTrue(problem("[[/act grapple #Test]]", "[[/act grapple #Próba]]"))

    def test_duplicate_keys_and_invalid_structure(self):
        path = self.root / "bad.json"
        path.write_text('{"X": "a", "X": "b"}', encoding="utf-8")
        with self.assertRaises(ValueError):
            read(path)
        for a, b in [({"mapping": {"url": "a"}}, {"mapping": {"url": "b"}}),
                     ({"i": [0]}, {"i": []}), ({"i": "x"}, {}), ({"i": 1}, {"i": True})]:
            self.assertTrue(list(compare(a, b)))


if __name__ == "__main__":
    unittest.main()
