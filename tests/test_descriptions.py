import re
import unittest
from tools.check_descriptions import decode, issues, spreadsheet_cell
from tools.interface import check_text
from tools.localize import ROOT, leaves, read


class DescriptionTests(unittest.TestCase):
    def test_deities(self):
        source, translated = [
            read(ROOT / "lang" / locale / "compendium/pf2e.deities.json")
            for locale in ("en", "pl")
        ]
        self.assertEqual(source["mapping"], translated["mapping"])
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        glossary = read(ROOT / "glossary.json")["Bóstwa"]
        headings = {
            "title": "Tytuł", "areas of concern": "Obszary zainteresowania",
            "edicts": "Edykty", "anathema": "Anatema",
            "edicts (redeemer)": "Edykty (Odkupiciel)", "anathema (redeemer)": "Anatema (Odkupiciel)",
            "edicts (nightwarden)": "Edykty (Strażnik Nocy)", "anathema (nightwarden)": "Anatema (Strażnik Nocy)",
            "pantheon members": "Członkowie panteonu", "covenant members": "Członkowie przymierza",
        }
        # Kolejność i liczba pól zależą od wpisu. Niektóre mają sam nagłówek.
        paragraph = re.compile(r"<p>(?:<strong>(.*?)</strong>)?(.*?)</p>", re.S)
        for key, entry in source["entries"].items():
            with self.subTest(deity=key):
                localized = translated["entries"][key]
                self.assertEqual(localized["name"], glossary[entry["name"]])
                en, pl = entry["description"], localized["description"]
                self.assertEqual(list(issues(en, pl)), [])
                for (title, text), (label, body) in zip(paragraph.findall(en), paragraph.findall(pl), strict=True):
                    if title.lower() in headings:
                        self.assertEqual(label, headings[title.lower()])
                    self.assertEqual(bool(text.strip()), bool(body.strip()), title)
                    check_text((key, title), text, body)

    def test_critical_deck(self):
        source, translated = [
            read(ROOT / "lang" / locale / "compendium/pf2e.criticaldeck.json")["entries"]
            for locale in ("en", "pl")
        ]
        tables = read(ROOT / "lang/pl/compendium/pf2e.rollable-tables.json")["entries"]
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        categories = {
            "Melee": "Atak wręcz", "Ranged": "Atak dystansowy", "Unarmed": "Atak bez broni",
            "Spell": "Zaklęcie", "Bludgeoning": "Obuchowe", "Piercing": "Kłute",
            "Slashing": "Cięte", "Bomb or Spell": "Bomba lub zaklęcie",
        }
        variant = re.compile(
            r"<h1>(.*?)</h1>\s*<blockquote>(.*?)</blockquote>\s*<p><code>(.*?)</code></p>", re.S
        )
        for key, entry in source.items():
            with self.subTest(card=key):
                table, number = key.rsplit(" #", 1)
                result = tables[table]["results"][f"{number}-{number}"]
                card = translated[key]
                page = card["pages"][key]
                self.assertEqual(card["name"], page["name"])
                self.assertEqual(card["name"], result["name"])
                check_text((key, "name"), entry["name"], card["name"])
                en, pl = entry["pages"][key]["text"], page["text"]
                self.assertEqual(list(issues(en, pl)), [])
                originals, localized = variant.findall(en), variant.findall(pl)
                self.assertEqual(len(originals), 4)
                # Liczby i polecenia muszą zostać w odpowiednim wariancie karty.
                for (title, text, label), (name, body, category) in zip(originals, localized, strict=True):
                    self.assertEqual(category, categories[label])
                    self.assertNotEqual(title, name)
                    check_text((key, label), text, body)
                    self.assertEqual(list(issues(text, body)), [], label)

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
