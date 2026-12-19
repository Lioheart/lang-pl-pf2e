import unittest
from tools.check_descriptions import decode, issues, spreadsheet_cell
from tools.interface import check_text
from tools.localize import ROOT, leaves, read


class DescriptionTests(unittest.TestCase):
    def test_adventure_actions(self):
        source, translated = [
            read(ROOT / "lang" / locale / "compendium/pf2e.adventure-specific-actions.json")
            for locale in ("en", "pl")
        ]
        self.assertEqual(source["mapping"], translated["mapping"])
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        for key, entry in source["entries"].items():
            with self.subTest(action=key):
                pl = translated["entries"][key]
                for field, value in entry.items():
                    check_text((key, field), value, pl[field])
                    self.assertNotEqual(value, pl[field], field)
                    if field in {"description", "gmNote"}:
                        self.assertEqual(list(issues(value, pl[field])), [], field)

    def test_foundry_data_and_localized_dice(self):
        en = "<p>Deal 2d6 damage to @UUID[x]{the target}. Gain +1.</p>"
        pl = "<p>Zadaj 2k6 obrażeń @UUID[x]{celowi}. Zyskujesz +1.</p>"
        self.assertEqual(list(issues(en, pl)), [])
        self.assertIn("inne modyfikatory", list(issues(en, pl.replace("+1", "–1"))))
        self.assertIn("inne liczby w treści", list(issues(en, pl.replace("2k6", "2k8"))))

    def test_technical_order(self):
        en = "<p>@UUID[x]{Target} hits @UUID[y]{Ally}.</p>"
        pl = "<p>@UUID[y]{Sojusznik} trafia w @UUID[x]{cel}.</p>"
        self.assertTrue(any("kolejność" in reason for reason in issues(en, pl)))
        self.assertIn("tekst bez zmian", list(issues(en, en.replace("Target", "Cel"))))

    def test_action_glyph_and_dice_with_identical_numbers(self):
        en = '<p>Activate <span class="action-glyph">r</span> for 2d6 damage.</p>'
        pl = '<p>Aktywacja <span class="action-glyph">r</span> zadaje 2k6 obrażeń.</p>'
        self.assertEqual(list(issues(en, pl)), [])
        self.assertIn("inne glify akcji", list(issues(en, pl.replace(">r<", ">f<"))))
        self.assertIn("inne kości w treści", list(issues(en, pl.replace("2k6", "6k2"))))

    def test_units_and_placeholders(self):
        self.assertIn("metry zamiast stóp", list(issues("Range 30 feet.", "Zasięg 30 metrów.")))
        self.assertEqual(list(issues("A 5-foot penalty.", "Kara 5 stóp.")), [])
        self.assertEqual(list(issues("Your spell DC-10.", "Twoje ST zaklęć –10.")), [])
        self.assertIn("niezastąpiony znacznik roboczy", list(issues("An effect.", "Efekt <unk>.")))

    def test_queue_escape(self):
        self.assertEqual(decode("'+1 shield"), "+1 shield")
        self.assertEqual(decode("'Tis"), "'Tis")
        self.assertEqual(spreadsheet_cell("  =1+1"), "'  =1+1")
        self.assertEqual(spreadsheet_cell("@UUID[Item.X]"), "'@UUID[Item.X]")
        self.assertEqual(spreadsheet_cell("<p>+1</p>"), "<p>+1</p>")
