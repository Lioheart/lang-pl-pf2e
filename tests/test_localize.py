"""Regresje zauważone przy migracji z GitLaba i Transifex."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from tools.errata import EDITS, RULE_CHANGES, VALUE_CHANGES, corrections, restore_automation, take_automation
from tools.localize import ROOT, check, compare, migrate, problem, read, read_reference, restore, write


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

    def test_module_icu_branches_survive_migration(self):
        rel = Path("modules/pf2e-kingmaker-tools.json")
        en = ("{where, select, chat {{mode, select, gain {Gaining} other {Losing}}} other {Gain}} "
              "{count, plural, =1 {Bridge} other {# Bridges}} {name}")
        pl = ("{where, select, chat {{mode, select, gain {Zyskano} other {Utracono}}} other {Zyskaj}} "
              "{count, plural, =1 {most} other {# mostów}} {name}")
        write(self.old / "en" / rel, {"bridges": en})
        write(self.old / "pl" / rel, {"bridges": pl})
        write(self.en / rel, {"bridges": en})
        self.migrate()
        self.assertEqual(read(self.pl / rel), {"bridges": pl})
        self.assertIsNone(problem(en, pl))
        for before, after in (("chat", "czat"), ("count", "ile"), ("=1", "=2"), ("#", ""),
                              ("{name}", "{imię}"), ("{most}", "{most"), ("other {Zyskaj}", "")):
            bad = pl.replace(before, after)
            with self.subTest(before=before):
                self.assertIsNotNone(problem(en, bad))
                self.assertIsNone(restore(en, bad))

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

    def test_embedded_names_keep_ids_and_reviewed_spelling(self):
        write(self.old / "en/item-mapping.json", {"name": "name"})

        def actor(ammo, ability, aria, other):
            return {"entries": {"Actor": {"items": {
                "id1": {"name": ammo}, "id2": {"name": ability}, "Crescendo": {"name": aria}
            }}, "Other": {"name": other}}}
        source = actor("Punchout Bolts", "Punchout Bolts", "Crescendo", "Crescendo")
        # Różne przekłady tej samej nazwy muszą pozostać przypisane do swoich ID.
        local = actor("Amunicja", "Zdolność", "Crescendo", "Narastanie Dźwięku")
        write(self.old / "en" / self.pack, source)
        write(self.old / "pl" / self.pack, local)
        write(self.en / self.pack, source)
        self.migrate()
        self.assertEqual(read(self.pl / self.pack), local)

    def test_granted_items_use_name_memory_and_keep_reviewed_spelling(self):
        write(self.old / "en/item-mapping.json", {"name": "name"})
        write(self.old / "en" / self.pack, {"entries": {
            "Anadi": {"grantedItems": {"dzt52": "Fangs", "unchanged": "Patron"}},
            "Other": {"name": "Patron"},
        }})
        write(self.old / "pl" / self.pack, {"entries": {
            "Anadi": {"grantedItems": {"dzt52": "Kły", "unchanged": "Patron"}},
            "Other": {"name": "Opiekun"},
        }})
        write(self.en / self.pack, {"entries": {
            "Anadi": {"grantedItems": {"newId": "Fangs", "unchanged": "Patron"}},
        }})
        self.migrate()
        names = read(self.pl / self.pack)["entries"]["Anadi"]["grantedItems"]
        self.assertEqual(names, {"newId": "Kły", "unchanged": "Patron"})

    def test_reviewed_bestiary_names(self):
        def items(pack, actor):
            return read(ROOT / f"lang/pl/compendium/pf2e.{pack}.json")["entries"][actor]["items"]

        aria = items("lost-omens-bestiary", "Animate Aria")["Crescendo"]
        self.assertEqual(aria["name"], "Crescendo")
        self.assertIn("Po użyciu Crescendo", aria["description"])
        toy = items("pathfinder-npc-core", "Toymaker")
        for key in ("dJXy2jjHfC0Osz58", "eaPWck0YMQv41NGj"):
            self.assertEqual(toy[key]["name"], "Odpychające Bełty")
        lore = items("revenge-of-the-runelords-bestiary", "Vogorond")
        for key in ("cwFzqYPKJx7z6LDG", "ER3tku6eQlkKjldp"):
            self.assertEqual(lore[key]["name"], "Wiedza Vogoronda")
        self.assertIn("umiejętnością Wiedza Vogoronda", lore["cwFzqYPKJx7z6LDG"]["description"])

    def test_automation_round_trip_only_for_approved_fields(self):
        for pack in (*RULE_CHANGES, *VALUE_CHANGES):
            with self.subTest(pack=pack):
                path = ROOT / f"lang/pl/compendium/{pack}.json"
                texts = read(path)
                changes = take_automation(pack, texts)
                reference = read_reference(ROOT / f"lang/en/compendium/{pack}.json")
                self.assertFalse(list(compare(reference, texts)))
                self.assertEqual(restore_automation(pack, texts, changes), read(path))
        tables = read(ROOT / "lang/pl/compendium/pf2e.rollable-tables.json")
        tables["entries"]["Hero Point Deck"]["formula"] = {"from": "1d1", "to": "1d2"}
        take_automation("pf2e.rollable-tables", tables)
        self.assertIn("formula", tables["entries"]["Hero Point Deck"])

    def test_invalid_automation_does_not_bypass_catalog_check(self):
        pack = "pf2e.spell-effects"
        for change in ({"from": {}, "to": None}, {"from": {"key": "Strike"}, "to": {"value": 1}}):
            catalog = read(ROOT / f"lang/pl/compendium/{pack}.json")
            catalog["entries"]["Spell Effect: Snake Fangs"]["rules"]["changes"] = [change]
            with self.assertRaisesRegex(ValueError, "Snake Fangs"):
                take_automation(pack, catalog)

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

    def test_blindpepper_tube(self):
        source, translated = [
            read(ROOT / "lang" / locale / "compendium/pf2e.equipment-srd.json")["entries"]
            for locale in ("en", "pl")
        ]
        raw, pl = [items["Blindpepper Tube"]["description"] for items in (source, translated)]
        reference = read_reference(ROOT / "lang/en/compendium/pf2e.equipment-srd.json")
        en = reference["entries"]["Blindpepper Tube"]["description"]
        self.assertIn("inflicts:ddazzled]", raw)
        self.assertTrue(problem(raw, pl))
        self.assertIn("inflicts:dazzled]", pl)
        self.assertEqual(restore(en, pl), pl)
        old = pl.replace("inflicts:dazzled]", "inflicts:ddazzled]")
        self.assertTrue(problem(en, old))
        self.assertEqual(restore(en, old), pl)
        self.assertTrue(problem(en, pl.replace("dc:15", "dc:16")))
        self.assertTrue(problem("@Check[reflex|options:inflicts:blinded,inflicts:ddazzled]",
                                "@Check[reflex|options:inflicts:blinded,inflicts:dazzled]"))

    def test_errata_are_scoped_and_current(self):
        for pack, changes in EDITS.items():
            path = ROOT / "lang/en/compendium" / f"{pack}.json"
            with self.subTest(pack=pack):
                source = read(path)
                self.assertEqual(set(corrections(pack, source)), {("entries", *key) for key in changes})
                self.assertFalse(corrections(pack, read_reference(path)))
                self.assertFalse(corrections("other.pack", source))

    def test_mongoose_link_survives_migration_only_in_its_own_effect(self):
        pack = Path("compendium/pf2e-animal-companions.AC-effects.json")
        key = "Effect: Mongoose Support Benefit"
        mole = "@UUID[Compendium.pf2e-animal-companions.AC-Support.Item.vvuB2kEzRYSs4IpH]"
        mongoose = "@UUID[Compendium.pf2e-animal-companions.AC-Support.Item.D8uiA6qJN2NfxDjx]"
        original = {"entries": {
            key: {"description": mole, "other": mole},
            "Effect: Mole Support Benefit": {"description": mole},
        }}
        translated = {"entries": {
            key: {"description": mongoose, "other": mole},
            "Effect: Mole Support Benefit": {"description": mole},
        }}
        write(self.old / "en" / pack, original)
        write(self.old / "pl" / pack, translated)
        write(self.en / pack, original)
        self.migrate()
        self.assertEqual(read(self.pl / pack), translated)
        self.assertEqual(read_reference(self.en / pack), translated)
        self.assertEqual(read(self.en / pack), original)
        self.assertFalse(corrections("other.pack", original))
        self.assertFalse(corrections(pack.stem, translated))
        self.assertTrue(problem(mole, mongoose))

    def test_piloting_check_survives_migration_without_changing_the_export(self):
        pack = Path("compendium/pf2e.vehicles.json")
        entries = read(ROOT / "lang/en" / pack)["entries"]
        local = read(ROOT / "lang/pl" / pack)["entries"]
        original = {"entries": {"Medical Wagon": entries["Medical Wagon"]}}
        translated = {"entries": {"Medical Wagon": local["Medical Wagon"]}}
        write(self.old / "en" / pack, original)
        write(self.old / "pl" / pack, translated)
        write(self.en / pack, original)
        self.migrate()
        self.assertNotIn("pilotingCheck", read(self.en / pack)["entries"]["Medical Wagon"])
        self.assertEqual(read(self.pl / pack), translated)
        original["entries"]["Medical Wagon"]["pilotingCheck"] = "Driving Lore (DC 25)"
        write(self.en / pack, original)
        self.assertEqual(read_reference(self.en / pack), original)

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
