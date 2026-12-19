"""Kontrola czterech słowników używanych przez Foundry."""

import unittest

from tools.interface import check_manifest, check_text, verify
from tools.localize import ROOT, UI_FILES, leaves, read


class InterfaceTests(unittest.TestCase):
    def test_all_pairs_have_the_original_keys_in_order(self):
        verify()
        for source, target in UI_FILES.items():
            en, pl = read(ROOT / "lang/en" / source), read(ROOT / "lang/pl" / target)
            with self.subTest(target=target):
                self.assertEqual([key for key, _ in leaves(en)], [key for key, _ in leaves(pl)])
        self.assertEqual(read(ROOT / "lang/pl/pl.json")["PF2E"]["Background"], "Przeszłość")
        self.assertIn("Favored", read(ROOT / "lang/pl/re-pl.json")["PF2E"]["Background"])
        self.assertIn("PF2E.Kingmaker", read(ROOT / "lang/pl/kingmaker-pl.json"))
        self.assertIn("Actions", read(ROOT / "lang/pl/action-pl.json")["PF2E"])

    def test_manifest_requires_system_files_without_addon(self):
        module = read(ROOT / "module.json")
        module["languages"][3]["module"] = "pf2e-kingmaker"
        with self.assertRaisesRegex(ValueError, "module.json"):
            check_manifest(module)

    def test_outdated_source(self):
        originals = {name: (ROOT / "lang/en" / name).read_bytes() for name in UI_FILES}
        originals["action-en.json"] = b"{}"
        with self.assertRaisesRegex(ValueError, "action-en.json"):
            verify(originals=originals)

    def test_game_values(self):
        check_text(("Name",), "{grade} {base}", "{base} ({grade})")
        check_text(("Roll",), "2d6 damage, -1 penalty", "2k6 obrażeń, kara –1")
        for source, translation in [
            ("-2 AC", "+2 KP"),
            ("2d6 damage", "2 razy 6 obrażeń"),
            ("15 feet", "5 stóp"),
            ('<span class="action-glyph">R</span>', '<span class="action-glyph">F</span>'),
            ("@UUID[a]{Frightened 2}", "@UUID[a]{Przestraszony 1}"),
            ("@UUID[a]{A} @UUID[b]", "@UUID[a] @UUID[b]{B}"),
            ("@UUID[a] @UUID[b]", "@UUID[b] @UUID[a]"),
            ("<p>Text</p>", "<p>Tekst"),
        ]:
            with self.subTest(source=source), self.assertRaises(ValueError):
                check_text(("Test",), source, translation)

    def test_retrieve_hands(self):
        path = ("PF2E", "Actions", "Interact", "Retrieve2H", "Title")
        check_text(path, "Retrieve (1H)", "Wyjmij broń (2R)")
        check_text(path, "Retrieve (2H)", "Wyjmij broń (2R)")
        with self.assertRaisesRegex(ValueError, "liczby"):
            check_text(path, "Retrieve (1H)", "Wyjmij broń (1R)")
