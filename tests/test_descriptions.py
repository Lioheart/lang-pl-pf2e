import re
import unittest
from tools.check_descriptions import decode, issues, plain, spreadsheet_cell
from tools.interface import check_text
from tools.localize import ROLL_LABEL, ROOT, TOKEN, UI_FILES, leaves, read, read_reference, read_translation, source_for_comparison, square_brackets
from tools.report import REVIEWED, REVIEWED_BESTIARIES, stats


def catalog_pair(pack):
    name = f"compendium/pf2e.{pack}.json"
    return read_reference(ROOT / "lang/en" / name), read_translation(ROOT / "lang/pl" / name)


class DescriptionTests(unittest.TestCase):
    def test_bestiary_abilities(self):
        source, translated = [
            read(ROOT / "lang" / locale / "compendium/pf2e.bestiary-ability-glossary-srd.json")
            for locale in ("en", "pl")
        ]
        ui = read(ROOT / "lang/pl/pl.json")["PF2E"]
        glossary = read(ROOT / "glossary.json")
        names = glossary[translated["label"]]
        self.assertEqual(source["mapping"], translated["mapping"])
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        self.assertEqual(len(names), len(source["entries"]))
        for key, entry in source["entries"].items():
            with self.subTest(ability=key):
                local = translated["entries"][key]
                self.assertEqual(local["name"], names[entry["name"]])
                for group in ("Akcje", "Atuty", "Zdolności Klasowe", "Zdolności Chowańca", "Zaklęcia"):
                    if key in glossary[group]:
                        self.assertEqual(names[key], glossary[group][key])
                suffix = re.sub(r"[ -]", "", key)
                for labels, code in ((ui["Actor"]["Creature"]["Sense"]["Type"], suffix),
                                     (ui, "AttackEffect" + suffix)):
                    if code in labels:
                        self.assertEqual(names[key], labels[code])
                for field, text in entry.items():
                    value = local[field]
                    check_text((key, field), text, value)
                    self.assertEqual(TOKEN.findall(text), TOKEN.findall(value))
                    self.assertEqual(re.findall(r"\[[^\[\]]*\]", TOKEN.sub("", text)),
                                     re.findall(r"\[[^\[\]]*\]", TOKEN.sub("", value)))
                    if text == value and field == "name":
                        self.assertEqual(text, "Aura")
                    elif text == value:
                        self.assertNotRegex(plain(text), r"\w")
                    else:
                        self.assertEqual(list(issues(text, value)), [])
        feats = read(ROOT / "lang/pl/compendium/pf2e.feats-srd.json")["entries"]
        self.assertEqual(translated["entries"]["Nimble Dodge"], feats["Nimble Dodge"])
        for key in ("Engulf", "Swallow Whole"):
            self.assertIn("Rozerwanie [0]", translated["entries"][key]["description"])

    def test_bestiary_effects(self):
        source, translated = catalog_pair("bestiary-effects")
        glossary = read(ROOT / "glossary.json")
        names = glossary[translated["label"]]
        effects = translated["entries"]
        ui = {path: value for file in UI_FILES.values() for path, value in leaves(read(ROOT / "lang/pl" / file))}
        self.assertEqual(source["mapping"], translated["mapping"])
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        self.assertEqual(len(effects), len({entry["name"] for entry in effects.values()}))
        for key, entry in source["entries"].items():
            with self.subTest(effect=key):
                local = effects[key]
                self.assertEqual(local["name"], names[entry["name"]])
                title = entry["name"].removeprefix("Effect: ")
                for group in ("Akcje", "Atuty", "Zaklęcia", "Zdolności Chowańca", "Bestiariusz – Słownik Zdolności"):
                    if title in glossary[group]:
                        self.assertEqual(local["name"], "Efekt: " + glossary[group][title])
                fields = dict(leaves(local))
                for path, text in leaves(entry):
                    value = fields[path]
                    check_text((key, *path), text, value)
                    if text == value:
                        self.assertTrue(re.fullmatch(r"-?\d+", value) or "@Localize[" in value, path)
                    else:
                        self.assertEqual(list(issues(text, value)), [], path)
                    for code in re.findall(r"@Localize\[([^\]]+)\]", value):
                        self.assertTrue(ui[tuple(code.split("."))].strip(), code)
        engulf = effects["Effect: Engulf and Swallow Whole"]["description"]
        for ability in ("Engulf", "Swallow Whole"):
            self.assertIn("{" + glossary["Bestiariusz – Słownik Zdolności"][ability] + "}", engulf)
        self.assertIn("lekkiej lub mniejszej Masie", engulf)
        self.assertIn("podatność 2", effects["Effect: A Thousand Cuts"]["description"])
        self.assertIn("nie ma cechy Bezmyślny", effects["Effect: Unsettled Aura"]["description"])
        for key in ("Effect: Grab Debris", "Effect: Flesh Mutation"):
            headers = re.findall(r"<strong>(?:\d+ )?([^<]+)</strong>", effects[key]["description"])
            self.assertEqual(headers, effects[key]["badges"])

    def test_bestiary_family_abilities(self):
        source, translated = [
            read(ROOT / "lang" / locale / "compendium/pf2e.bestiary-family-ability-glossary.json")
            for locale in ("en", "pl")
        ]
        glossary = read(ROOT / "glossary.json")
        names = glossary[translated["label"]]
        ui = dict(leaves(read(ROOT / "lang/pl/pl.json")))
        abilities = translated["entries"]
        self.assertEqual(source["mapping"], translated["mapping"])
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        self.assertEqual(len(abilities), len({entry["name"] for entry in abilities.values()}))
        for key, entry in source["entries"].items():
            with self.subTest(ability=key):
                local = abilities[key]
                self.assertEqual(local["name"], names[entry["name"]])
                family = entry["name"].split(") ", 1)[0][1:]
                if family in translated["folders"]:
                    self.assertTrue(local["name"].startswith(f"({translated['folders'][family]}) "))
                if "selfEffect" in entry:
                    self.assertEqual(local["selfEffect"], glossary["Efekty Bestiariusza"][entry["selfEffect"]])
                fields = dict(leaves(local))
                for path, text in leaves(entry):
                    value = fields[path]
                    check_text((key, *path), text, value)
                    if path[0] == "rules" and path[-1] == "text" and "{item|name}" in text:
                        self.assertEqual(text, value)
                    else:
                        self.assertNotEqual(text, value)
                        self.assertEqual(list(issues(text, value)), [], path)
                    self.assertEqual(re.findall(r"\[[^\[\]]*\]", TOKEN.sub("", text)),
                                     re.findall(r"\[[^\[\]]*\]", TOKEN.sub("", value)))
                    for en, pl in zip(ROLL_LABEL.findall(text), ROLL_LABEL.findall(value), strict=True):
                        self.assertNotEqual(en, pl)
                    for code in re.findall(r"@Localize\[([^\]]+)\]", value):
                        self.assertTrue(ui[tuple(code.split("."))].strip(), code)

    def test_reviewed_bestiaries(self):
        for pack in REVIEWED_BESTIARIES:
            with self.subTest(pack=pack):
                self.check_bestiary(pack)

    def check_bestiary(self, pack):
        source, translated = catalog_pair(pack)
        glossary = read(ROOT / "glossary.json")
        names = glossary[translated["label"]]
        ui = {path: value for file in UI_FILES.values() for path, value in leaves(read(ROOT / "lang/pl" / file))}
        self.assertEqual(source["mapping"], translated["mapping"])
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        self.assertEqual(set(names), {entry["name"] for entry in source["entries"].values()})
        self.assertEqual(len(names), len(set(names.values())))
        self.assertEqual(list(source), list(translated))
        for key, title in source.get("folders", {}).items():
            local_title = translated["folders"][key]
            if pack == "pathfinder-npc-core" and title in glossary["Pochodzenia"]:
                # Nazwy takie jak Elf i Kholo są identyczne w obu językach.
                self.assertEqual(local_title, glossary["Pochodzenia"][title])
            else:
                self.assertNotEqual(title, local_title)
            check_text((pack, "folders", key), title, local_title)
        for key, entry in source["entries"].items():
            with self.subTest(actor=key):
                local = translated["entries"][key]
                self.assertEqual(local["name"], names[entry["name"]])
                for item, card in entry.get("items", {}).items():
                    for group in ("Dziedziny wiedzy", "Bestiariusz – Słownik Zdolności"):
                        if card["name"] in glossary[group]:
                            self.assertEqual(local["items"][item]["name"], glossary[group][card["name"]])
                fields = dict(leaves(local))
                for path, text in leaves(entry):
                    value = fields[path]
                    check_text((key, *path), text, value)
                    # W tych akapitach eksport 8.7.2 zawiera zamknięcie bez otwarcia.
                    if pack == "one-shot-bestiary" and (key, path) in {
                        ("Bad Vibrations", ("disable",)),
                        ("Precarious Pile", ("descriptionHazard",)),
                    } and text.endswith("</span></p>") and "<span" not in text:
                        text = text.removesuffix("</span></p>") + "</p>"
                    if path == ("disable",) and (pack, key) in {
                        ("pfs-season-2-bestiary", "Explosive Monolith (3-4)"),
                        ("pfs-season-2-bestiary", "Urxehl's Firestorm (7-8)"),
                        ("pfs-season-3-bestiary", "Muesello's Greater Summoning Rune"),
                    }:
                        self.assertNotIn("<span", text)
                        self.assertEqual(text.count("</span></p>"), 1)
                        self.assertNotIn("</span>", value)
                        text = text.replace("</span></p>", "</p>")
                    if path[-1] == "selfEffect":
                        # BN korzystają też z efektów atutów i ekwipunku.
                        if text in {"Effect: Rage", "Effect: Whispers of Weakness", "Effect: Hunt Prey",
                                    "Effect: Unleash Psyche", "Effect: Crimson Shroud"}:
                            effects = "Efekty Atutów"
                        elif text == "Effect: Raise a Shield":
                            effects = "Efekty Ekwipunku"
                        else:
                            effects = "Efekty Bestiariusza"
                        # W tych kartach PF2e 8.7.2 zachowało starszy podpis odsyłacza.
                        # Docelową nazwę ustalono na podstawie UUID efektu.
                        effect_name = {
                            "Effect: Breach the Abyss": "Effect: Breach the Outer Rifts",  # 68oispwYGLUUxjzt
                            "Effect: Toxic Cloud": "Effect: Toxic Sporecloud",  # JWCcndHToYH8luab
                            "Effect: Asp Stance": "Effect: Asp Stance (Irabel)",  # 7SFfnWTAUIjnbMfR
                            "Effect: Asp Coil": "Effect: Asp Stance (Irabel)",  # 7SFfnWTAUIjnbMfR
                        }.get(text, text)
                        self.assertEqual(value, glossary[effects][effect_name])
                    for code in re.findall(r"@Localize\[([^\]]+)\]", text):
                        self.assertTrue(ui[tuple(code.split("."))].strip(), code)
                    # Obsadę i liczbę pasażerów sprawdzamy jak w kompendium pojazdów.
                    if (path == ("passengers",) and text.isdecimal()) or (path == ("crew",) and text == "1 pilot"):
                        self.assertEqual(value, text)
                        continue
                    if path == ("blurb",) and text == "Pixie":
                        self.assertEqual(value, glossary["Bestiariusz – Monster Core"][text])
                        continue
                    # W przeszłości Nomada <Terrain> oznacza wybór terenu, jak u gotowych postaci Paizo.
                    if path[-2:] == ("trainedLore", "0") and text == "<Terrain> Lore":
                        self.assertEqual(value, "Wiedza o wybranym terenie")
                        continue
                    # Opcje wyboru bliźniaka to imiona postaci.
                    if (pack == "fists-of-the-ruby-phoenix-bestiary" and key == "Ki Adept (Ahmoza Twins)"
                            and path[-3:] in {("suboptions", "0", "label"), ("suboptions", "1", "label")}
                            and text in {"Manyala", "Rijana"}):
                        self.assertEqual(value, text)
                        continue
                    # Imiona, nazwy własne i tytuł zawierający sam kod mogą zostać bez zmian.
                    if path[-1] == "title" and (
                        text.startswith("@Localize[") or text == "TYPES.Item.effect" or
                        text == '<span class="action-glyph">F</span> {item|name}' or
                        re.fullmatch(r"""{item\|name} <span class=(["'])(?:action-glyph|pf2-icon)\1>[1-3FfR]</span>""", text)
                    ):
                        self.assertEqual(text, value)
                    elif path[-1] == "text" and text == "<p><strong>{item|name}</strong></p><p>{item|system.description.value}</p>":
                        # W Otari tytuł i treść są wstawiane z tłumaczenia przedmiotu.
                        self.assertEqual(value, text, path)
                    elif path[-1] == "text" and re.fullmatch(
                        r'<p><strong><span class="action-glyph">1</span> @Localize\[PF2E\.AttackEffect(Grab|Push)\]'
                        r'</strong> \((?:\{item\|name\}|@Localize\[PF2E\.BattleForm\.Attack\.Wave\])\)</p>'
                        r'@Localize\[PF2E\.NPC\.Abilities\.Glossary\.\1\]', text
                    ):
                        # Tekst akcji i jej opis pochodzą w całości z odsyłaczy do interfejsu.
                        self.assertEqual(value, text, path)
                    elif path[-1] == "description" and re.fullmatch(
                        r'<p>(?:<span class="action-glyph">[1-3FR]</span>|'
                        r'@Localize\[PF2E\.NPC\.Abilities\.Glossary\.(?:ShieldBlock|AttackOfOpportunity)\]|'
                        r'@Damage\[\d+d\d+\[[a-z-]+\]\])</p>', text
                    ):
                        # Sam glif akcji, odsyłacz do opisu reakcji lub rzut obrażeń bez etykiety.
                        self.assertEqual(value, text, path)
                    elif path[-2:-1] == ("grantedItems",) and text == value:
                        self.assertEqual(value, glossary["Zdolności Klasowe"][text], path)
                    elif path[-1] not in {"name", "tokenName"}:
                        self.assertNotEqual(text, value, path)
                        self.assertEqual(list(issues(text, value)), [], path)
                    for en, pl in zip(ROLL_LABEL.findall(text), ROLL_LABEL.findall(value), strict=True):
                        self.assertNotEqual(en, pl, path)
                    self.assertEqual(re.findall(r"\[[^\[\]]*\]", TOKEN.sub("", text)),
                                     re.findall(r"\[[^\[\]]*\]", TOKEN.sub("", value)))

    def test_age_of_ashes_abilities(self):
        entries = read(ROOT / "lang/pl/compendium/pf2e.age-of-ashes-bestiary.json")["entries"]
        families = read(ROOT / "glossary.json")["Bestiariusz – Słownik Zdolności Rodowych"]
        # Te nazwy występują również w atutach postaci z innym przekładem.
        for actor, family, ability in (("Candlaron's Echo", "Ghost", "Frightful Moan"),
                                       ("Falrok", "Ghoul", "Swift Leap")):
            title = families[f"({family}) {ability}"].split(") ", 1)[1]
            self.assertEqual(entries[actor]["items"][ability]["name"], title)

        # W źródle oba warianty wskazują egzekutora, choć mają różnych właścicieli.
        for actor in ("Aluum Enforcer", "Spiritbound Aluum"):
            shriek = entries[actor]["items"]["Soul Shriek"]
            self.assertIn(entries[actor]["name"].casefold(), plain(shriek["description"]).casefold())

    def test_agents_of_edgewatch_abilities(self):
        entries = read(ROOT / "lang/pl/compendium/pf2e.agents-of-edgewatch-bestiary.json")["entries"]
        glossary = read(ROOT / "glossary.json")
        # Warianty spotkań mają własne nazwy, ale żetony pomijają numer obszaru.
        for actor, area in (("Black Whale Guard", "F3"), ("Water Elemental Vessel", "I2")):
            variant = entries[f"{actor} ({area})"]
            self.assertEqual(variant["tokenName"], entries[actor]["name"])
            self.assertEqual(variant["name"], f"{entries[actor]['name']} ({area})")

        # Dwie akcje Nakręcarki mają różne funkcje. Tylko druga nakręca konstrukty.
        winder = entries["The Winder"]
        actions = winder["items"]
        winding = glossary["Bestiariusz – Słownik Zdolności Rodowych"]["(Clockwork Creature) Wind-Up"]
        self.assertEqual(actions["Wind"]["name"], winding.split(") ", 1)[1])
        self.assertNotEqual(actions["Wind Up"]["name"], actions["Wind"]["name"])
        self.assertIn(actions["Wind"]["name"], winder["routine"])

        # Tytuł reguły i podpis odsyłacza powinny wskazywać tę samą tabelę.
        title = glossary["Tabele Losowe"]["Warpwaves"].replace("Fale ", "Fala ", 1)
        for actor in ("Il'setsya Wyrmtouched", "Olansa Terimor"):
            rules = [rule for item in entries[actor]["items"].values()
                     for rule in item.get("rules", {}).values() if ".RollTable." in rule.get("text", "")]
            self.assertEqual(len(rules), 1, actor)
            self.assertEqual(rules[0]["title"], title)
            self.assertIn("]{" + title + "}", rules[0]["text"])

    def test_bastion_of_blasphemies_mementos(self):
        root = ROOT / "lang/pl/compendium"
        actors = read(root / "pf2e.bastion-of-blasphemies-bestiary.json")["entries"]
        equipment = read(root / "pf2e.equipment-srd.json")["entries"]
        mementos = {
            "Alisendra": "Fan", "Augsten": "Cudgel", "Dazerien": "Thumbscrew",
            "Irrokcis": "Medallion", "Jinnivere": "Riding Crop", "Raudltz": "Telescope",
            "Ryhasphinea": "Hourglass",
        }
        for owner, item in mementos.items():
            with self.subTest(owner=owner):
                key = f"{owner}'s {item}"
                card = actors[f"{owner} Arudora"]["items"][key]
                self.assertEqual(card["name"], equipment[key]["name"])
                # W bestiariuszu treść efektu zaczyna się w akapicie aktywacji.
                note = equipment[key]["gmNote"].replace("</p><p><strong>Efekt</strong>", "")
                self.assertEqual(card["gmNote"], note)

    def test_battlecry_troops(self):
        troops = read(ROOT / "lang/pl/compendium/pf2e.battlecry-bestiary.json")["entries"]
        for name, troop in troops.items():
            with self.subTest(troop=name):
                items = troop["items"]
                self.assertIn("Troop Movement", items)
                self.assertIn("Troop Defenses", items)
                for item in items.values():
                    if "selfEffect" in item:
                        self.assertEqual(item["selfEffect"].split(" (")[0], "Efekt: " + item["name"])
                    # Interfejs PF2e sam dodaje pełną etykietę podstawowego rzutu.
                    self.assertNotRegex(item.get("description", ""), r"(?i)rzut obronny @Check\[[^\]]+\|basic\b")

        for name in ("Qadiran Camel Corps", "Xulgath Dinosaur Cavalry"):
            self.assertNotIn("walkirii", troops[name]["items"]["Mounted Troop"]["description"].casefold())

        # Wariant z karabinami zawiera instrukcję podmiany akcji z karty kuszników.
        crossbows = troops["Dwarf Longshot Squad"]
        rifles = troops["Dwarf Longshot Squad (Guns)"]
        note = rifles["publicNotes"]
        self.assertTrue(note.startswith(crossbows["publicNotes"]))
        for item in ("Bolts from the Blue", "Hampering Fusillade"):
            self.assertIn(crossbows["items"][item]["name"], note)
        for item in ("Bullets from the Blue", "Bullet Smog"):
            self.assertIn(rifles["items"][item]["name"], note)
        self.assertTrue(note.endswith(rifles["items"]["Bullet Smog"]["description"].removeprefix("<p>")))

    def test_blog_bestiary_abilities(self):
        items = read(ROOT / "lang/pl/compendium/pf2e.blog-bestiary.json")["entries"]["Morlibint"]["items"]
        for key in ("Mage Hand", "Magic Missile", "Color Spray", "Dancing Lights",
                    "Comprehend Language", "Unseen Servant"):
            self.assertIn("{" + items[key]["name"] + "}", items["Spellbook"]["description"])
        entries = read(ROOT / "lang/pl/compendium/pf2e.blog-bestiary.json")["entries"]
        families = read(ROOT / "glossary.json")["Bestiariusz – Słownik Zdolności Rodowych"]
        warden = entries["Divine Warden of Brigh"]["items"]
        for ability in ("Divine Destruction", "Divine Domain Spells", "Faith Bound",
                        "Faithful Weapon", "Instrument of Faith"):
            self.assertEqual(families[f"(Divine Warden) {ability}"], f"(Boski Strażnik) {warden[ability]['name']}")

        feat = read(ROOT / "lang/pl/compendium/pf2e.feats-srd.json")["entries"]["Cringe"]
        reaction = entries["Duhgik"]["items"]["Cringe"]
        self.assertEqual(reaction["name"], feat["name"])
        for ability in (feat, reaction):
            self.assertIn(ability["name"], ability["description"])

        # Trzy reakcje i opis przywołania wymieniają tę samą zdolność.
        centaur = entries["Nonsequitaur"]["items"]
        for ability in ("At Least That's Over", "Forget about Me?",
                        "You Should Have Paid Attention to the Centaur", "MORE! CENTAURS!"):
            self.assertIn(centaur["MORE! CENTAURS!"]["name"], centaur[ability]["description"])

        cat = entries["Rt5rrmn"]["items"]
        for name in ("b9000", "g7ujik", "Rt5rrmn Yyumn", "Yidsfh"):
            self.assertEqual(cat[name]["name"], name)
        self.assertIn(cat["g7ujik"]["name"], cat["Yidsfh"]["description"])
        self.assertIn(cat["But I'm Adorable"]["name"], cat["Extra Reverberation"]["description"])

        monk = entries["Zhang Yong"]["items"]
        wraps = monk["+2 Axiomatic Striking Handwraps of Mighty Blows"]
        self.assertEqual(wraps["rules"]["0"]["label"], wraps["rules"]["1"]["title"])
        self.assertEqual(monk["Greater Ghost Charge"]["name"], monk["Ghost Charge (Greater)"]["name"])

    def test_blood_lords_abilities(self):
        root = ROOT / "lang/pl/compendium"
        entries = read(root / "pf2e.blood-lords-bestiary.json")["entries"]
        families = read(ROOT / "glossary.json")["Bestiariusz – Słownik Zdolności Rodowych"]
        ravener = entries["Urbulinex"]
        for ability in ("Cowering Fear", "Discorporate", "Soul Ward", "Consume Soul", "Vicious Criticals"):
            self.assertEqual(families[f"(Ravener) {ability}"].split(") ", 1)[1],
                             ravener["items"][ability]["name"])
        self.assertEqual(ravener["hpDetails"], ravener["items"]["Soul Ward"]["name"])
        core = read(root / "pf2e.pathfinder-monster-core-2.json")["entries"]
        husk = core["Ravener Husk"]["name"]
        self.assertEqual(husk, "Powłoka Pożeracza Dusz")
        self.assertIn("{" + husk.replace("Powłoka", "Powłoką") + "}",
                      ravener["items"]["Soul Ward"]["description"])

        vaults = read(root / "pf2e.abomination-vaults-bestiary.json")["entries"]
        for ability in ("Claw", "Tentacle Transfer", "Tremorsense (Imprecise) 30 feet"):
            self.assertEqual(entries["Zombie Chuul"]["items"][ability]["name"],
                             vaults["Voidbracken Chuul"]["items"][ability]["name"])
        self.assertNotEqual(entries["Zombie Chuul"]["items"]["Claw"]["name"],
                            ravener["items"]["Claw"]["name"])

        for actor in ("Ghoul Antipaladin", "Seldeg Bheldis"):
            spell = entries[actor]["items"]["Touch of Corruption"]
            variants = {v["name"] for v in spell["spellVariants"].values()}
            self.assertEqual(variants, {f"{spell['name']} (przeciwko żywym)", f"{spell['name']} (leczenie)"})

    def test_book_of_the_dead_abilities(self):
        root = ROOT / "lang/pl/compendium"
        entries = read(root / "pf2e.book-of-the-dead-bestiary.json")["entries"]
        families = read(ROOT / "glossary.json")["Bestiariusz – Słownik Zdolności Rodowych"]
        for family, actors, abilities in (
            ("Siabrae", ("Siabrae",),
             ("Blight Mastery", "Earth Glide", "Miasma", "Rejuvenation", "Stony Shards")),
            ("Vampire, Jiang-Shi, Basic", ("Minister Of Tumult", "Provincial Jiang-shi"),
             ("Drain Qi", "Jiang-Shi Vulnerabilities", "One More Breath", "Rigor Mortis", "Warped Fulu")),
            ("Vampire, Vetalarana, Manipulator", ("Vetalarana Manipulator",),
             ("Control Comatose", "Drain Thoughts", "Paralyzing Claws")),
        ):
            for actor in actors:
                for ability in abilities:
                    with self.subTest(actor=actor, ability=ability):
                        expected = families[f"({family}) {ability}"].split(") ", 1)[1]
                        self.assertEqual(entries[actor]["items"][ability]["name"], expected)

        bastion = read(root / "pf2e.bastion-of-blasphemies-bestiary.json")["entries"]
        change = entries["Bone Croupier"]["items"]["Change of Luck"]
        self.assertEqual(change, bastion["Mister Moxie"]["items"]["Change of Luck"])
        self.assertIn("#Odnowienie Zmiany Szczęścia]]", change["description"])
        skin = entries["Ecorche"]["items"]["Wear Skin"]
        self.assertEqual(skin["selfEffect"], f"Efekt: {skin['name']}")

        # Podpisy odsyłaczy do innych kart z tej samej księgi.
        for ability in ("Pallid Plague", "Wake the Dead"):
            text = entries["Child of Urgathoa"]["items"][ability]["description"]
            self.assertIn("{" + entries["Zombie Lord"]["name"] + "}", text)
        creation = entries["Harlo Krant"]["items"]["Create Zombies"]["description"]
        for zombie in ("Husk Zombie", "Zombie Snake"):
            self.assertIn("{" + entries[zombie]["name"] + "}", creation)

    def test_claws_of_the_tyrant_abilities(self):
        root = ROOT / "lang/pl/compendium"
        entries = read(root / "pf2e.claws-of-the-tyrant-bestiary.json")["entries"]
        families = read(ROOT / "glossary.json")["Bestiariusz – Słownik Zdolności Rodowych"]

        # Klucz PF2e różni się pisownią od nazwiska w opisie i w Krwawych Lordach.
        seldeg = entries["Seldeg Bhedlis"]
        previous = read(root / "pf2e.blood-lords-bestiary.json")["entries"]["Seldeg Bheldis"]
        self.assertEqual(seldeg["name"], previous["name"])
        self.assertIn(seldeg["name"], seldeg["items"]["Devastating Blast"]["description"])
        self.assertIn(seldeg["name"], entries["Twist of Fate"]["reset"])
        for ability in ("Rejuvenation", "Devastating Blast", "Graveknight's Curse",
                        "Phantom Mount", "Sacrilegious Aura", "Ruinous Weapons", "Weapon Master"):
            expected = families[f"(Graveknight) {ability}"].split(") ", 1)[1]
            self.assertEqual(seldeg["items"][ability]["name"], expected)

        lich = read(root / "pf2e.book-of-the-dead-bestiary.json")["entries"]["Runecarved Lich"]
        for ability in ("Stored Items", "Spellstealing Counter", "Consult the Text",
                        "Drain Spell Tome", "Summon Weapon"):
            self.assertEqual(entries["Brumesgarth"]["items"][ability]["name"], lich["items"][ability]["name"])
        for deity in ("Arazni", "Iomedae"):
            warden = entries[f"Divine Warden of {deity}"]["items"]
            for ability in ("Divine Destruction", "Faithful Weapon", "Instrument of Faith"):
                self.assertEqual(warden[ability]["name"], families[f"(Divine Warden) {ability}"].split(") ", 1)[1])

    def test_crown_of_the_kobold_king_abilities(self):
        root = ROOT / "lang/pl/compendium"
        entries = read(root / "pf2e.crown-of-the-kobold-king-bestiary.json")["entries"]
        glossary = read(ROOT / "glossary.json")
        edgewatch = read(root / "pf2e.agents-of-edgewatch-bestiary.json")["entries"]
        for creature in ("Grick", "Vargouille"):
            self.assertEqual(entries[creature]["name"], edgewatch[creature]["name"])

        # Dwa warianty niewskrzeszonego mają te same nazwy, ale różne warunki użycia zdolności.
        mistake = read(root / "pf2e.bastion-of-blasphemies-bestiary.json")["entries"]["The Mistake"]
        disciples = entries["The Disciples"]
        for ability in ("Rise Again", "Agonized Howl", "Awful Approach"):
            self.assertEqual(disciples["items"][ability]["name"], mistake["items"][ability]["name"])
        self.assertIn("#Odnowienie Wycia Męki]]", disciples["items"]["Agonized Howl"]["description"])
        self.assertIn("#Odnowienie Odrażającego Podejścia]]", disciples["items"]["Awful Approach"]["description"])

        spawn = entries["Drazmorg The Damned"]["items"]["Wight Spawn"]
        self.assertIn("{" + spawn["name"] + "}", spawn["description"])
        self.assertIn("#Przemiana w " + spawn["name"] + "]]", spawn["description"])

        # Klucz Babele zachowuje dawną nazwę, a karta i odsyłacze mają tę samą etykietę.
        king = entries["King Merlokrep"]["items"]
        self.assertEqual(king["Magic Missile"]["name"], glossary["Zaklęcia"]["Force Barrage"])
        for key in ("Signature Spells", "Shield"):
            self.assertIn("{" + king["Magic Missile"]["name"] + "}", king[key]["description"])

    def test_curtain_call_abilities(self):
        root = ROOT / "lang/pl/compendium"
        entries = read(root / "pf2e.curtain-call-bestiary.json")["entries"]
        glossary = read(ROOT / "glossary.json")
        norgorber = read(root / "pf2e.deities.json")["entries"]["Norgorber"]["description"]
        for aspect in ("Blackfingers", "Father Skinsaw", "Gray Master", "Reaper of Reputation"):
            self.assertIn(entries[aspect]["name"], norgorber)
        for aspect in ("Blackfingers", "Father Skinsaw", "Gray Master", "the Reaper"):
            mask = entries[f"Mask of {aspect}"]
            suffix = mask["name"].removeprefix("Maska ")
            self.assertEqual(mask["tokenName"], f"Maska Norgorbera (Aspekt {suffix})")
            self.assertEqual(mask["items"]["Faith Tattoo (True)"]["name"],
                             glossary["Ekwipunek"]["Faith Tattoo (True)"])

        # Różdżka odróżnia warianty kapłana na liście, a żeton ma wspólną nazwę.
        for spell in ("Dispel Magic", "Divine Immolation", "Eclipse Burst"):
            priest = entries[f"Karumzek Priest ({spell})"]
            name = glossary["Zaklęcia"][spell]
            self.assertEqual(priest["tokenName"], "Kapłan Karumzek")
            self.assertEqual(priest["name"], f"{priest['tokenName']} ({name})")
            self.assertIn("{" + name + "}", priest["items"][f"Wand of {spell} (Rank 7)"]["description"])

        warden = entries["Arshean Warden"]["items"]
        for ability in ("Divine Destruction", "Faith Bound", "Faithful Weapon", "Instrument of Faith"):
            expected = glossary["Bestiariusz – Słownik Zdolności Rodowych"][f"(Divine Warden) {ability}"]
            self.assertEqual(warden[ability]["name"], expected.split(") ", 1)[1])

        for actor, ability in (("Blackfingers", "Consumed by Bloodlust"), ("Furnerico", "Feast on Illness"),
                               ("Vorens", "Dueling Dance")):
            action = entries[actor]["items"][ability]
            self.assertEqual(action["selfEffect"], f"Efekt: {action['name']}")

        undo = entries["Risen Nemesis"]["items"]["Undo Destruction"]
        self.assertIn("#Odnowienie Cofnięcia Zniszczeń]]", undo["description"])
        self.assertIn("@Damage[4d10[bludgeoning],2d10[piercing],2d10[slashing]", undo["description"])
        shadow = entries["The Final Herald"]["items"]["Malicious Shadow"]["description"]
        self.assertIn("2k10 obrażeń", shadow)
        self.assertNotIn("modyfikator atrybutu", shadow)
        puppets = entries["Mocking Puppets"]
        self.assertIn(puppets["items"]["Puppet Attack"]["name"], puppets["routine"])

    def test_dawn_of_the_frogs_abilities(self):
        root = ROOT / "lang/pl/compendium"
        pack = read(root / "pf2e.dawn-of-the-frogs.json")
        entries = pack["entries"]
        belmazog = read(root / "pf2e.age-of-ashes-bestiary.json")["entries"]["Belmazog"]["items"]

        # W obu przygodach żeton strażnika nosi tę samą nazwę, ale zasady chwytu są różne.
        guard = entries["Boggard Guard"]
        crown = entries["Boggard Guard (The Dragon's Crown)"]
        self.assertEqual(crown["tokenName"], guard["name"])
        adventure = pack["folders"]["The Dragon's Crown"]
        self.assertEqual(crown["name"], f"{guard['name']} ({adventure})")
        zungur = entries["Zungur"]["items"]
        for items, ac in ((guard["items"], 12), (crown["items"], 13), (zungur, 15)):
            grab = items["Tongue Grab"]
            self.assertEqual(grab["name"], belmazog["Tongue Grab"]["name"])
            self.assertIn(f"KP {ac}", grab["description"])
        self.assertIn("[[/act escape dc=15]]", guard["items"]["Tongue Grab"]["description"])
        self.assertIn("@Damage[2[slashing]]", crown["items"]["Tongue Grab"]["description"])
        for items in (crown["items"], zungur):
            self.assertEqual(items["Terrifying Croak"]["name"], belmazog["Terrifying Croak"]["name"])

        # +12 to łączny wynik. Zdolność dodaje +2 do bazowej Wytrwałości +10.
        slurk = entries["Two Tusk"]
        self.assertTrue(slurk["allSavesBonus"].startswith("+12 "))
        self.assertTrue(slurk["items"]["+2 to Fortitude Saves vs. Grapple"]["name"].startswith("+2 "))
        slime = slurk["items"]["Entangling Slime"]
        effect = read(root / "pf2e.bestiary-effects.json")["entries"]["Effect: Entangling Slime"]
        self.assertEqual(effect["name"], f"Efekt: {slime['name']}")
        self.assertIn("{" + effect["name"] + "}", slime["description"])

        breath = entries["King Stankus"]["items"]["Goblin Breath"]
        self.assertIn("#Odnowienie Goblińskiego Zionięcia]]", breath["description"])
        self.assertIn("#Odnowienie Niszczycielskiego Rechotu]]", zungur["Destructive Croak"]["description"])

    def test_extinction_curse_abilities(self):
        root = ROOT / "lang/pl/compendium"
        entries = read(root / "pf2e.extinction-curse-bestiary.json")["entries"]
        families = read(ROOT / "glossary.json")["Bestiariusz – Słownik Zdolności Rodowych"]
        for animal, ability in (("Chimpanzee Visitant", "Vengeful Presence"), ("Lion Visitant", "Roar")):
            family, name = families[f"(Visitant) {ability}"].split(") ", 1)
            self.assertTrue(entries[animal]["name"].endswith(family.removeprefix("(")))
            self.assertEqual(entries[animal]["items"][ability]["name"], name)

        backgrounds = read(root / "pf2e.backgrounds.json")["entries"]
        self.assertIn(entries["Mistress Dusklight"]["name"].lower(),
                      backgrounds["Animal Wrangler"]["description"].lower())
        assault = entries["Urushil"]["items"]["Defensive Assault"]
        self.assertEqual(assault["selfEffect"], f"Efekt: {assault['name']}")

        # Krupier z tej przygody rozstrzyga los umierającego jednym rzutem k4.
        dead = read(root / "pf2e.book-of-the-dead-bestiary.json")["entries"]
        croupier = entries["Bone Croupier"]
        self.assertEqual(croupier["name"], dead["Bone Croupier"]["name"])
        for key in ("Change of Luck", "Roll the Bones"):
            local = croupier["items"][key]
            other = dead["Bone Croupier"]["items"][key]
            self.assertEqual(local["name"], other["name"])
            self.assertNotEqual(local["description"], other["description"])
        self.assertIn("[[/r 1d4]]", croupier["items"]["Roll the Bones"]["description"])

    def test_plaguestone_abilities(self):
        pack = read(ROOT / "lang/pl/compendium/pf2e.fall-of-plaguestone-bestiary.json")
        entries = pack["entries"]
        trick = entries["Hallod"]["items"]["Dirty Trick"]
        self.assertIn(trick["description"].replace("\n<hr />\n", ""), trick["rules"]["0"]["text"])
        self.assertIn("#Odnowienie Grzechotu Pioruna]]",
                      entries["Giant Lightning Serpent"]["items"]["Lightning Rattle"]["description"])
        self.assertEqual(entries["The Behemoth"]["items"]["Empathy Link"]["name"],
                         entries["Alchemical Drudge"]["items"]["Empathy Link"]["name"])

    def test_feybound_abilities(self):
        entries = read(ROOT / "lang/pl/compendium/pf2e.feybound-bestiary.json")["entries"]
        items = entries["Bagman"]["items"]
        elixir = items["jlJE3W8LoQQzAOOm"]
        ability = items["dizcjiY0C8yZypCR"]
        self.assertEqual(elixir["name"], ability["name"])
        self.assertEqual(ability["description"],
                         elixir["description"].removesuffix("</p>") + " " + elixir["gmNote"].removeprefix("<p>"))
        stab = entries["Spring-Heeled Jack"]["items"]["Malicious Stab"]
        for rule in stab["rules"].values():
            self.assertTrue(rule["label"].startswith(stab["name"] + " ("))

    def test_ruby_phoenix_variants(self):
        pack = read(ROOT / "lang/pl/compendium/pf2e.fists-of-the-ruby-phoenix-bestiary.json")
        entries = pack["entries"]
        razu = entries["Razu"]["items"]
        self.assertEqual(razu["Erhu Bow"]["name"], "Smyczek Erhu")
        self.assertEqual(razu["+3 Greater Striking Erhu Bow"]["description"], razu["Bow Basher"]["description"])
        bag = entries["Blue Viper (Level 20)"]["items"]["Tanglefoot Bag (Major) (Infused)"]
        self.assertIn("+2", bag["description"])
        self.assertIn("37", bag["description"])
        self.assertEqual(entries["Collapsing Structure"]["routine"].count("#cele]]"), 2)

    def test_gatewalkers_gear(self):
        pack = read(ROOT / "lang/pl/compendium/pf2e.gatewalkers-bestiary.json")
        entries = pack["entries"]
        swabbie = entries["Capstan Swabbie"]["items"]
        self.assertEqual(sum(it["name"] == "Kotwica" for it in swabbie.values()), 3)
        keys = entries["Valmar"]["items"]["Keys"]["gmNote"]
        self.assertIn("<strong>E2</strong>", keys)
        self.assertIn("<strong>E12</strong>", keys)
        self.assertIn("{Ożywione Sny}", entries["Dream-Poisoned Door"]["descriptionHazard"])

    def test_hellbreakers_abilities(self):
        pack = read(ROOT / "lang/pl/compendium/pf2e.hellbreakers-bestiary.json")
        entries = pack["entries"]
        fault = entries["Brakknap"]["items"]["Evoke Fault"]
        self.assertEqual(fault["selfEffect"], "Efekt: " + fault["name"])
        items = entries["Illcayna Alonnor"]["items"]
        heart, effect = items["yv9pzOssNyhsrK3Z"], items["pXsNYef3IV97NIee"]
        self.assertEqual(heart["name"], effect["name"])
        self.assertNotEqual(heart["description"], effect["description"])
        self.assertIn("Symbol Konfliktu (Większy)", heart["description"])
        self.assertIn("Symbol Konfliktu (Większy)", effect["description"])

    def test_collapsing_buildings(self):
        root = ROOT / "lang/pl/compendium"
        egorian = read(root / "pf2e.hells-destiny-bestiary.json")
        tournament = read(root / "pf2e.fists-of-the-ruby-phoenix-bestiary.json")
        for pack, key, change, limit in (
            (egorian, "Collapsing Egorian Building", "maleje o 4", "do 0"),
            (tournament, "Collapsing Structure", "wzrasta o 4", "do co najmniej 21"),
        ):
            with self.subTest(key=key):
                disable = pack["entries"][key]["disable"]
                self.assertIn(change, disable)
                self.assertIn("przy krytycznym sukcesie o 8", disable)
                self.assertIn(f"{limit} stabilizuje budowlę", disable)

    def test_howl_of_the_wild_variants(self):
        root = ROOT / "lang/pl/compendium"
        entries = read(root / "pf2e.howl-of-the-wild-bestiary.json")["entries"]
        spells = read(root / "pf2e.spells-srd.json")["entries"]
        spring = entries["Warden of Peaks and Skies"]["items"]["Soothing Spring"]
        self.assertEqual(spring["name"], spells["Soothing Spring"]["name"])
        self.assertIn("jak cztery Średnie", spring["description"])
        shape = entries["Warden of Forests and Meadows"]["items"]["Change Shape"]["description"]
        self.assertIn("na Malutki, Mały, Średni, Duży lub Wielki", shape)
        self.assertIn("5 stóp przy Małym, Średnim lub Dużym", shape)
        self.assertIn("jak cztery Średnie", spells["Soothing Spring"]["description"])
        self.assertEqual(entries["Decapod Dinghy"]["items"]["Claw"]["name"], "Szczypce")
        self.assertEqual(entries["Barded Manticore"]["items"]["Claw"]["name"], "Pazur")

        hydra = entries["Stargut Hydra"]["items"]["Skymetal Metamorphosis"]
        families = read(ROOT / "glossary.json")["Bestiariusz – Słownik Zdolności Rodowych"]
        metals = {value.rsplit(" (", 1)[1].removesuffix(")") for key, value in families.items()
                  if key.startswith("(Stargut Hydra) Skymetal Metamorphosis (")}
        self.assertEqual(len(metals), 7)
        for metal in metals:
            self.assertIn("]{" + metal + "}", hydra["description"])

    def test_kingmaker_variants(self):
        pack = read(ROOT / "lang/pl/compendium/pf2e.kingmaker-bestiary.json")
        entries = pack["entries"]
        self.assertEqual(pack["folders"]["Armies"], "Armie")
        storm = entries["Nyrissa's Tempest"]["routine"]
        self.assertIn("[[/r 10*(2d8) #Wysokość upadku w stopach]]", storm)
        self.assertIn(entries["Nyrissa's Tempest"]["items"]["Raging Storm"]["name"], storm)
        self.assertIn("20 stóp", entries["Avatar of the Lantern King"]["items"]["Create Demiplane"]["description"])
        label = entries["Cursed Guardian"]["items"]["Mauler"]["rules"]["1"]["label"]
        self.assertIn(read(ROOT / "glossary.json")["Stany"]["Grabbed"], label)
        for actor, formula, label in (("Rezatha", "2d10+8", "2k10+8"), ("Niodrhast", "3d12[acid]", "3k12 obrażeń od kwasu")):
            swallow = entries[actor]["items"]["Swallow Whole"]["description"]
            self.assertIn(formula, swallow)
            self.assertIn(label, swallow)

    def test_lost_omens_variants(self):
        pack = read(ROOT / "lang/pl/compendium/pf2e.lost-omens-bestiary.json")
        entries = pack["entries"]
        for key, entry in entries.items():
            if "Spellcaster)" in key and "dragon" in key.lower():
                base = key.removesuffix(" (Spellcaster)").replace(", Spellcaster)", ")")
                self.assertEqual(entry["tokenName"], entries[base]["name"])
                self.assertNotEqual(entry["name"], entry["tokenName"])
        prophet = entries["Failed Prophet"]
        families = read(ROOT / "glossary.json")["Bestiariusz – Słownik Zdolności Rodowych"]
        for key, item in prophet["items"].items():
            title = families.get(f"(Failed Prophet) {key}")
            if title:
                self.assertEqual(f"({prophet['name']}) {item['name']}", title)
        self.assertIn("5 × 5 stóp", entries["Maliadi"]["items"]["Wall of Stone"]["description"])
        # Pinion u Kuworsysa jest reakcją, a u smoka nazwą ataku.
        self.assertEqual(entries["Kuworsys"]["items"]["Pinion"]["name"], "Strącenie")
        self.assertEqual(entries["Vorpal Dragon (Adult)"]["items"]["Pinion"]["name"], "Lotka")
        variants = entries["Diabolic Archdragon (Spellcaster)"]["items"]["Chilling Darkness"]["spellVariants"]
        self.assertIn("Mrożąca Ciemność", variants["tsL9OtpmoVJcZbcV"]["name"])
        ammo = entries["Kuworsys"]["items"]["Explosive Ammunition"]["description"]
        self.assertIn("@Check[reflex|dc:25|basic|options:area-effect]", ammo)
        self.assertNotIn("podstawowy rzut obronny @Check", ammo)
        collapse = entries["Collapsing Structure"]
        self.assertIn("do co najmniej 21 stabilizuje budowlę", collapse["disable"])
        self.assertIn("[[[/act force-open dc=38]], [[/act escape dc=35]]]", collapse["routine"])

    def test_malevolence_haunts(self):
        entries = read(ROOT / "lang/pl/compendium/pf2e.malevolence-bestiary.json")["entries"]
        state = read(ROOT / "glossary.json")["Efekty Kampanii"]["Malevolence"]
        phantasm = entries["Xarwin Manor Phantasm"]
        table = phantasm["descriptionHazard"]
        self.assertEqual(table.count("[[/r 1d12]]"), 2)
        self.assertEqual(re.findall(r"<td>(\d+)</td>", table), [str(n) for n in range(1, 13)])
        self.assertIn(f"nie ma jeszcze stanu {state}", phantasm["items"]["Haunting Vision"]["description"])
        self.assertIn(state, entries["Xarwin Portraits"]["routine"])
        items = entries["Xarwin's Manifestation"]["items"]
        rule = items["Spectral Hand"]["rules"]["0"]
        self.assertEqual(rule["title"], items["Haunting Touch"]["name"])
        self.assertEqual(rule["text"], plain(items["Haunting Touch"]["description"]).strip())
        self.assertIn("8k4", entries["Ioseff Xarwin"]["items"]["Grim Tendrils"]["description"])

    def test_otari_tokens_and_actions(self):
        entries = read(ROOT / "lang/pl/compendium/pf2e.menace-under-otari-bestiary.json")["entries"]
        for key, entry in entries.items():
            if "tokenName" in entry:
                self.assertIn("ZN)", entry["name"], key)
                self.assertEqual(entry["tokenName"], entry["name"].replace(" (ZN)", "").replace(", ZN)", ")"), key)
        self.assertEqual(entries["Reefclaw (BB)"]["items"]["Claw"]["name"], "Szczypce")
        self.assertEqual(entries["Leopard (BB)"]["items"]["Maul"]["name"], "Rozszarpanie")
        self.assertEqual(entries["Orc Commander (BB)"]["items"]["fI8bsqTQlNTlSpdF"]["name"], "Ciężki Młot")
        walls = entries["Shadow Walls"]
        self.assertIn(walls["items"]["Shadow Lash"]["name"], walls["routine"])
        self.assertIn("[[/gmr 1d10 #Wynik rutyny]]{k10}", walls["routine"])
        self.assertIn("Planetarium Światła", walls["disable"])
        for pack, actor in (("kingmaker", "Winged Owlbear"), ("lost-omens", "Irriseni Owlbear"),
                            ("menace-under-otari", "Owlbear (BB)")):
            data = read(ROOT / f"lang/pl/compendium/pf2e.{pack}-bestiary.json")
            items = data["entries"][actor]["items"]
            self.assertIn(items["Bloodcurdling Screech"]["name"], items["Screeching Advance"]["description"])

    def test_myth_speaker_hazards_and_equipment(self):
        entries = read(ROOT / "lang/pl/compendium/pf2e.myth-speaker-bestiary.json")["entries"]
        ship = entries["Tide Hunter"]
        self.assertEqual(ship["crew"], "1 pilot, 20 wioślarzy")
        self.assertEqual(ship["passengers"], "6")
        self.assertEqual(re.findall(r"ST (\d+)", ship["pilotingCheck"]), ["25", "27", "27"])
        self.assertIn("Łowcy Pływów", entries["The Ketos"]["routine"])
        tail = entries["Swatted Like Flies"]
        self.assertIn(tail["name"], entries["Shaken Loose"]["items"]["Shake"]["description"])
        self.assertIn(entries["Shaken Loose"]["name"], tail["descriptionHazard"])
        self.assertIn("co najmniej 21", tail["disable"])
        self.assertIn("@Check[flat|dc:9]", tail["routine"])
        self.assertIn("Wiedza o Boskich Bohaterach", entries["Sapping Slumber"]["disable"])
        shield = entries["Painted Soldier"]["items"]["Shield"]
        self.assertIn("<td>5</td><td>25</td><td>13</td>", shield["description"])
        self.assertEqual(entries["Sappil"]["items"]["Spellbook"]["description"].count("@UUID["), 6)
        self.assertEqual(entries["Molted Reefclaw"]["items"]["Claw"]["name"], "Szczypce")

    def test_gray_death_abilities(self):
        entries = read(ROOT / "lang/pl/compendium/pf2e.night-of-the-gray-death-bestiary.json")["entries"]
        invader = entries["Conqueror Worm"]["items"]["Mental Invader"]["name"]
        self.assertIn(invader, entries["Worm Prophet"]["items"]["Invaded"]["description"])
        bound = entries["Miss Whisper"]["items"]["Bound"]
        self.assertIn("srebra jutrzenki", bound["rules"]["0"]["label"])
        self.assertIn("srebra jutrzenki", bound["description"])
        self.assertIn("ST przeciwdziałania 44", entries["Pendulum Pit"]["disable"])
        self.assertIn("ST przeciwdziałania 40", entries["Planar Eviction Trap"]["disable"])

    def test_npc_gallery_spells(self):
        entries = read(ROOT / "lang/pl/compendium/pf2e.npc-gallery.json")["entries"]
        staff = read(ROOT / "glossary.json")["Ekwipunek"]["Nyctessa's Staff"]
        self.assertIn(staff, {item["name"] for item in entries["Nyctessa"]["items"].values()})
        self.assertIn("45 000 sz", entries["Nyctessa"]["items"]["Create Undead"]["description"])
        vitality = entries["Priest of Pharasma"]["items"]["Infuse Vitality"]
        self.assertIn("do dwóch", vitality["target"])
        self.assertIn("do trzech", vitality["heightening"]["5"]["target"])
        touch = entries["Antipaladin"]["items"]["Touch of the Void"]["description"]
        self.assertIn("{Efekt Zaklęcia: Dotyk Pustki}", touch)
        self.assertIn("{Efekt Zaklęcia: Dotyk Pustki (Leczenie)}", touch)

    def test_one_shot_adventures(self):
        packs = ROOT / "lang/pl/compendium"
        book = read(packs / "pf2e.one-shot-bestiary.json")
        pregens = read(packs / "pf2e.paizo-pregens.json")
        for key, name in book["folders"].items():
            self.assertEqual(name, pregens["folders"][key])
        entries = book["entries"]
        self.assertIn("czerwonych wełnianych skarpet", entries["Vilm"]["items"]["Boots of Elvenkind"]["gmNote"])
        self.assertIn("ST 17", entries["Auldegrund Grimcarver"]["items"]["Sleep Arrow"]["description"])
        self.assertIn("3 dodatkowych kości", entries["Cultist of Alocer"]["items"]["Weapon Surge"]["description"])
        self.assertEqual(entries["Lawn Crawfish"]["items"]["Claw"]["name"], "Szczypce")

    def test_outlaws_equipment(self):
        entries = read(ROOT / "lang/pl/compendium/pf2e.outlaws-of-alkenstar-bestiary.json")["entries"]
        items = entries["Shoma Lyzerius"]["items"]
        self.assertEqual(sum(it["name"].endswith("[Infused]") for it in items.values()), 5)
        bag = items["Tanglefoot Bag"]["name"]
        self.assertTrue(items["Tanglefoot Bag (Lesser) [Infused]"]["name"].startswith(bag))
        self.assertIn("Plączące Worki", items["Infused Items"]["description"])
        self.assertIn("3k6 obrażeń od ognia i 3k6 obrażeń obuchowych",
                      entries["Gilded Gunner Safecracker"]["items"]["Pyronite"]["description"])
        self.assertIn("Nagły Rozprysk", entries["Stink-Sap Trap"]["disable"])

    def test_bestiary_two(self):
        entries = read(ROOT / "lang/pl/compendium/pf2e.pathfinder-bestiary-2.json")["entries"]
        gift = entries["Blodeuwedd"]["items"]["Nature's Infusion"]
        self.assertEqual(gift["selfEffect"], "Efekt: " + gift["name"])
        spawn = entries["Cairn Wight"]["items"]["Cairn Wight Spawn"]
        self.assertIn("#Przemiana w " + spawn["name"] + "]]", spawn["description"])
        for actor in ("Vrykolakas Ancient", "Vrykolakas Master", "Vrykolakas Spawn"):
            self.assertEqual(entries[actor]["items"]["Drink Blood"]["name"], "Picie Krwi")
        self.assertIn("połowę obrażeń od zawalenia", entries["Lerritan"]["items"]["Earthquake"]["description"])

    def test_bestiary_three(self):
        entries = read(ROOT / "lang/pl/compendium/pf2e.pathfinder-bestiary-3.json")["entries"]
        self.assertEqual(entries["Giant Hermit Crab"]["items"]["Claw"]["name"], "Szczypce")
        self.assertEqual(entries["Giant Pangolin"]["items"]["Claw"]["name"], "Pazur")
        ability = entries["Soul Skelm"]["items"]["Bully the Departed"]
        self.assertEqual(ability["selfEffect"], "Efekt: " + ability["name"])
        for swarm in ("Clacking Sea Skull Swarm", "Clacking Skull Swarm"):
            scream = entries[swarm]["items"]["Shrieking Scream"]
            self.assertIn("#Odnowienie Przerażającego Wrzasku]]", scream["description"])
        gold = entries["Duende"]["items"]["Fool's Gold"]["description"]
        self.assertIn("ST 20", gold)
        self.assertIn("@Check[crafting|dc:20]", gold)

    def test_original_bestiary(self):
        entries = read(ROOT / "lang/pl/compendium/pf2e.pathfinder-bestiary.json")["entries"]
        self.assertEqual(entries["Skum"]["name"], "Skum")
        self.assertEqual(entries["Chuul"]["items"]["Claws"]["name"], "Szczypce")
        for metal in ("Brass", "Bronze", "Copper"):
            for age in ("Young", "Adult", "Ancient"):
                base = entries[f"{metal} Dragon ({age})"]
                caster = entries[f"{metal} Dragon ({age}, Spellcaster)"]
                self.assertEqual(base["name"], caster["tokenName"])
                self.assertEqual(caster["name"], base["name"][:-1] + ", czarujący)")
        normal = entries["Green Dragon (Adult)"]["items"]["Entangle"]
        at_will = entries["Green Dragon (Ancient)"]["items"]["Entangle (At Will)"]
        self.assertEqual(at_will["name"], normal["name"] + " (do woli)")

    def test_dark_archive(self):
        packs = ROOT / "lang/pl/compendium"
        entries = read(packs / "pf2e.pathfinder-dark-archive.json")["entries"]
        third = read(packs / "pf2e.pathfinder-bestiary-3.json")["entries"]
        self.assertEqual(entries["Kuchisake-Onna"]["items"], third["Kuchisake-Onna"]["items"])
        self.assertIn("{" + entries["Reflection"]["name"] + "}", entries["Clone Mirrors"]["routine"])
        self.assertEqual(entries["Spirit Window"]["disable"].count("|dc:48|"), 2)
        echo = entries["K. H. W.'s Echo"]["items"]
        spindle = echo["Astral Spindel Implement"]
        self.assertIn(spindle["rules"]["0"]["text"].replace("rzutką linową", "<em>rzutką linową</em>"),
                      spindle["description"])
        self.assertIn("#Odnowienie Sieci Wrzeciona]]", echo["Spindle's Web"]["description"])

    def test_monster_core_two(self):
        packs = ROOT / "lang/pl/compendium"
        entries = read(packs / "pf2e.pathfinder-monster-core-2.json")["entries"]
        self.assertEqual(entries["Giant Crab"]["items"]["Claw"]["name"], "Szczypce")
        self.assertEqual(entries["Giant Dragonfly"]["items"]["Mandibles"]["name"], "Żuwaczki")
        mind = entries["Hārakasura"]["items"]["Dual Mind"]
        self.assertEqual(mind["selfEffect"], "Efekt: " + mind["name"])
        void = entries["Deep One Elder"]["items"]["Watery Void"]["description"]
        self.assertIn("#Odnowienie Wodnej Otchłani]]", void)
        self.assertIn("<strong>Krytyczna Porażka</strong> Stworzenie otrzymuje podwójne obrażenia", void)
        hazards = read(packs / "pf2e.hazards.json")["entries"]["Sportlebore"]
        for field in ("descriptionHazard", "disable", "stealth"):
            self.assertEqual(entries["Sportlebore"][field], hazards[field])
        journal = read(packs / "pf2e.journals.json")["entries"]["Remaster Changes"]["pages"]["Bestiaries"]["text"]
        for key in ("Shade (Maelstrom)", "Shade (Netherworld)"):
            self.assertIn("{" + entries[key]["name"] + "}", journal)
        cratonys = read(packs / "pf2e.abomination-vaults-bestiary.json")["entries"]["Cratonys"]
        self.assertIn("twarzy ewangelistki", cratonys["items"]["Unnerving Gaze"]["description"])
        self.assertIn("twarzy ewangelisty", entries["Evangelist"]["items"]["Unnerving Gaze"]["description"])

    def test_monster_core(self):
        packs = ROOT / "lang/pl/compendium"
        entries = read(packs / "pf2e.pathfinder-monster-core.json")["entries"]
        families = read(packs / "pf2e.bestiary-family-ability-glossary.json")["folders"]
        for kind in ("Adamantine", "Conspirator", "Diabolic", "Empyreal", "Fortune", "Horned", "Mirage", "Omen"):
            dragon = kind + " Dragon"
            for age in ("Young", "Adult", "Ancient"):
                base = entries[f"{dragon} ({age})"]
                caster = entries[f"{dragon} ({age}, Spellcaster)"]
                self.assertEqual(base["name"].split(" (")[0], families[dragon])
                self.assertEqual(caster["tokenName"], base["name"])
                self.assertEqual(caster["name"], base["name"][:-1] + ", czarujący)")
        for actor, key in (("Rune Giant", "Invoke Rune"), ("Axiomite", "Crystalline Dust Form")):
            action = entries[actor]["items"][key]
            self.assertEqual(action["selfEffect"], "Efekt: " + action["name"])
        self.assertEqual(entries["Reefclaw"]["items"]["Claw"]["name"], "Szczypce")
        self.assertEqual(entries["Leopard"]["items"]["Claw"]["name"], "Pazur")
        self.assertEqual(entries["Leopard"]["items"]["Maul"]["name"], "Rozszarpanie")
        self.assertEqual(entries["Pridespawn"]["items"]["eewMjb6HShos73ZE"]["name"], "Ciężki Młot")
        self.assertEqual(entries["Imp"]["name"], "Chochlik")
        self.assertEqual(entries["Pixie"]["name"], "Pixie")
        self.assertEqual(entries["Zombie Shambler"]["name"], "Zombie Szwendacz")
        second = read(packs / "pf2e.pathfinder-monster-core-2.json")["entries"]
        self.assertEqual(entries["Sewer Ooze"]["name"], "Szlam Kanałowy")
        self.assertIn("{szlamów kanałowych}", second["Gutter Ooze"]["publicNotes"])
        suboptions = entries["Warsworn"]["items"]["Animated Weapon"]["rules"]["0"]["suboptions"]
        self.assertEqual([opt["label"] for opt in suboptions.values()], ["k4", "k6", "k8", "k10", "k12"])
        brimorak = entries["Brimorak"]["items"]
        self.assertIn("#Odnowienie Spienionej Plwociny]]", brimorak["Frothing Spew"]["description"])
        pact = read(packs / "pf2e.spells-srd.json")["entries"]["Demonic Pact"]
        self.assertIn("wzrasta o 2 w każdym wariancie", brimorak["Demonic Pact"]["description"])
        self.assertIn("wzrasta o 2 w każdym wariancie", pact["description"])

    def test_npc_core(self):
        pack = read(ROOT / "lang/pl/compendium/pf2e.pathfinder-npc-core.json")
        entries = pack["entries"]
        self.assertEqual(pack["folders"]["Primalist"], "Adept Magii Pierwotnej")
        self.assertEqual(entries["Arrester Squadron"]["name"], "Oddział Pościgowy")
        abbot = entries["Abbot of Abadar"]["items"]
        cane = abbot["Griffon Cane"]["name"]
        self.assertEqual(cane, "Gryfia Laska")
        self.assertEqual(abbot["Griffon Cane (Functions as a Staff)"]["name"], cane + " (działa jak Kostur)")
        self.assertEqual(entries["Construction Worker"]["items"]["Maul"]["name"], "Ciężki Młot")
        self.assertIn("Przemówień", entries["Political Upstart"]["items"]["Soapbox"]["name"])
        for actor, ability, label in (
            ("Juggernaut", "Energy Projector", "Projektora Energii"),
            ("Peerless Healer", "Healing Echo", "Echa Uzdrowienia"),
            ("Subaquatic Marauder", "Depth Charge", "Bomby Głębinowej"),
        ):
            self.assertIn(f"#Odnowienie {label}]]", entries[actor]["items"][ability]["description"])

    def test_pfs_introductions(self):
        packs = ROOT / "lang/pl/compendium"
        entries = read(packs / "pf2e.pfs-introductions-bestiary.json")["entries"]
        quicksand = read(packs / "pf2e.hazards.json")["entries"]["Quicksand"]
        swamp = entries["Swampy Quicksand"]
        self.assertIn("ST 0", swamp["stealth"])
        self.assertEqual(swamp["items"]["Submerge"], quicksand["items"]["Submerge"])
        self.assertEqual(entries["Ghoul (PFS Intro 2)"]["tokenName"], "Ghul")
        for haunt in ("Befuddled Thoughts", "Blood Hunger", "Spite of the Righteous"):
            self.assertIn("Zewem Głodu", entries[haunt]["disable"])
        breath = entries["Sun-Scorched Shadow Drake"]["items"]["Shadow Breath"]["description"]
        self.assertIn("[[/r 1d20+8 #Przeciwdziałanie światłu]]{+8}", breath)
        self.assertIn("[[/gmr 1d6 #Odnowienie Zionięcia Cieniem]]", breath)

    def test_pfs_season_one(self):
        packs = ROOT / "lang/pl/compendium"
        entries = read(packs / "pf2e.pfs-season-1-bestiary.json")["entries"]
        frogs = entries["Frog Swarm"]["publicNotes"].lower()
        self.assertIn("żaby", frogs)
        self.assertNotIn("skolopendr", frogs)
        self.assertEqual(entries["Pine Brute"]["items"]["Sap"]["name"], "Żywica")
        guard = entries["Palace Guard (PFS 1-17)"]["items"]
        self.assertIn("Głuszak", [item["name"] for item in guard.values()])
        self.assertEqual(entries["Leopard (1-14)"]["items"]["Maul"]["name"], "Rozszarpanie")
        for creature in ("Reefclaw (PFS 1-12)", "Reefclaw Spawn"):
            self.assertEqual(entries[creature]["items"]["Claw"]["name"], "Szczypce")
        self.assertEqual(entries["Zombie Shambler (PFS 1-03)"]["tokenName"], "Zombie Szwendacz")
        self.assertIn("[DC 18 in Subtier 3-4]", entries["Creeping Slime"]["disable"])
        self.assertIn("ST 20", entries["Deeply Flawed Ritual"]["disable"])
        self.assertIn("ST 18", entries["Flawed Ritual"]["disable"])
        pirate = read(packs / "pf2e.feats-srd.json")["entries"]["Pirate Dedication"]
        self.assertIn("Wiedza o Port Peril", pirate["description"])

    def test_pfs_season_two(self):
        entries = read(ROOT / "lang/pl/compendium/pf2e.pfs-season-2-bestiary.json")["entries"]
        for key in ("Scorched Earth Orc (Clipper) (7-8)", "Scorched Earth Orc (Sharpshooter) (5-6)",
                    "Scorched Earth Orc (Sharpshooter) (7-8)"):
            self.assertEqual(entries[key]["items"]["Hide"]["name"], "Pancerz Skórzany")
        for key in ("Awakened Giant Chameleon", "Ssalarn"):
            self.assertIn("do Ukrywania", entries[key]["skills"]["stealth"]["special"]["0"]["label"])
        self.assertEqual(entries["Unkillable Zombie Shambler"]["tokenName"], "Zombie Szwendacz")
        self.assertEqual(entries["Planar Nixie"]["name"], "Planarna Wodnica")
        change = entries["Barrow Quasit"]["items"]["Change Shape"]["description"]
        self.assertEqual(len(ROLL_LABEL.findall(change)), 15)
        self.assertIn("[[/r 1d20+5#Szczęki]]", change)
        stick = entries["Drandlesticks (7-8)"]["items"]["Stick"]
        self.assertEqual(stick["name"], "Ukłucie")
        self.assertIn("[[/r {1dc}#Orzeł (1) — zdmuchnięcie za krawędź]]", stick["description"])

    def test_pfs_season_three(self):
        packs = ROOT / "lang/pl/compendium"
        entries = read(packs / "pf2e.pfs-season-3-bestiary.json")["entries"]
        self.assertEqual(entries["Raseri Kanton Skeleton"]["items"]["Collapse"]["name"], "Rozpadanie się")
        for levels in ("1-2", "3-4", "5-6"):
            column = entries[f"Unstable Column ({levels})"]
            self.assertEqual(column["items"]["Collapse"]["name"], "Zawalenie")
        for levels, bonus in (("7-8", 14), ("9-10", 17)):
            key = f"Marcien Blakros ({levels})"
            doubles = entries[key]["items"]["Shadow Doubles"]["description"]
            self.assertIn(f"[[/r {{1d20+{bonus}}}#Atak Obmówcą]]", doubles)
            for name in (key, key + " (Shadow Double)"):
                self.assertEqual(entries[name]["tokenName"], "Marcien Blakros")
                titles = [item["name"] for item in entries[name]["items"].values()]
                self.assertEqual(titles.count("Obmówca"), 2)
        self.assertIn("ST przeciwdziałania 20", entries["Muesello's Greater Summoning Rune"]["disable"])
        self.assertIn("wymaga dwóch akcji", entries["Caustic Mud Pot"]["disable"])
        self.assertIn("#Test przeciwdziałania]]", entries["Cleansing Cascade"]["items"]["Purifying Blast"]["description"])
        self.assertEqual(entries["Aspis Agent"]["name"], "Agent Żmijowego Konsorcjum")
        second = read(packs / "pf2e.pfs-season-2-bestiary.json")["entries"]
        self.assertEqual(second["Aspis Guard"]["name"], "Strażnik Żmijowego Konsorcjum")

    def test_pfs_season_four(self):
        entries = read(ROOT / "lang/pl/compendium/pf2e.pfs-season-4-bestiary.json")["entries"]
        for cannon in ("Darkened Shadow Cannon", "Darkened Shadow Cannon (4-17)"):
            shot = entries[cannon]["items"]["Cannon Blast"]["description"]
            self.assertIn("@Damage[(2d8+5)[bludgeoning]]", shot)
            self.assertIn("@Check[reflex|dc:21|basic]", shot)
        for prefix, dice, reflex, counteract in (("", 6, 22, 20), ("Greater ", 8, 25, 23), ("Major ", 10, 28, 26)):
            rune = entries[prefix + "Fireball Rune"]
            attack = rune["items"]["Fireball"]["description"]
            self.assertIn(f"@Damage[{dice}d6[fire]]", attack)
            self.assertIn(f"@Check[reflex|dc:{reflex}|basic]", attack)
            self.assertIn(f"ST przeciwdziałania {counteract}", rune["disable"])
        for prefix in ("", "Elite "):
            wight = entries[prefix + "Smokesight Deadeye Wight"]
            self.assertEqual(wight["items"]["Smoke Vision"]["name"], "Widzenie przez Dym")
            self.assertIn("Strzelczyni Wyborowa", wight["name"])
        self.assertIn("Nawiedzona", entries["Infested Clockwork Heap"]["name"])
        self.assertIn("Opętana", entries["Possessed Clockwork Heap"]["name"])

    def test_pfs_season_five(self):
        entries = read(ROOT / "lang/pl/compendium/pf2e.pfs-season-5-bestiary.json")["entries"]
        for prefix, suffix, hardness, hp, threshold in (
            ("", "", 7, 10, 5), ("", " (5-6)", 11, 16, 8),
            ("Augmented ", "", 10, 14, 7), ("Augmented ", " (5-6)", 12, 18, 9),
        ):
            nexus = entries[prefix + "Azlanti Elemental Nexus" + suffix]
            self.assertIn(f"Twardość {hardness} i {hp} PW (PU {threshold})", nexus["hpDetails"])
            self.assertIn("6 żywiołów", nexus["disable"])
        for prefix in ("", "Tough "):
            self.assertIn("Tytaniczna Muchołówka", entries[prefix + "Titanic Flytrap"]["name"])
        for heads, adjective in (("Three", "trójgłowa"), ("Two", "dwugłowa")):
            breath = entries[heads + "-Headed Goat Eidolon"]["items"]["Breath Weapon"]["description"]
            self.assertIn(adjective + " koza", breath.lower())
            self.assertEqual(breath.count("@Damage["), 3 if heads == "Three" else 2)

    def test_pfs_season_six(self):
        pack = "compendium/pf2e.pfs-season-6-bestiary.json"
        source = read(ROOT / "lang/en" / pack)["entries"]
        entries = read(ROOT / "lang/pl" / pack)["entries"]
        name = "History's Repetition (7-8)"
        for actor in ("Najid Ouidda", "Burning Silver Najid"):
            scream = entries[actor]["items"]["Fennic Scream"]["description"]
            self.assertEqual(re.findall(r"<strong>([^<]*)</strong>", scream)[-4:],
                             ["Krytyczny Sukces", "Sukces", "Porażka", "Krytyczna Porażka"])
            self.assertIn("<strong>Sukces</strong> Cel zyskuje stan Ogłuszony 2.", scream)
        original, disable = source[name]["disable"], entries[name]["disable"]
        self.assertEqual(re.findall(r"@Check\[[^][]+\]", disable),
                         ["@Check[thievery|dc:28]", "@Check[warfare-lore|dc:24]"])
        check_text((name, "disable"), original, disable)
        for wrong in ("dc:28 ", "dc:27] "):
            with self.assertRaises(ValueError):
                check_text((name, "disable"), original, disable.replace("dc:28] ", wrong))
        for name in ("Captain Fraez", "Incensed Captain Fraez"):
            original = source[name]["items"]["No Quarter!"]["description"]
            orders = entries[name]["items"]["No Quarter!"]["description"]
            self.assertIn("premię statusową +1", orders)
            check_text((name,), original, orders)
            for wrong in ("–1", "1"):
                with self.assertRaisesRegex(ValueError, "modyfikatory"):
                    check_text((name,), original, orders.replace("+1", wrong))
        for animal in ("Lion", "Tiger"):
            base = "Azlanti-Altered " + animal
            variants = [entries[base + " (" + part + ")"] for part in
                        ("Additional Head", "Additional Legs", "Armor Plating", "Chameleon Fur")]
            self.assertEqual(len({entry["name"] for entry in variants}), 4)
            self.assertEqual(len({entry["tokenName"] for entry in variants}), 1)
        for levels in ("1-2", "3-4", "5-6", "7-8"):
            orca = entries[f"Abendego's Squall ({levels})"]
            self.assertIn("Lwiej Paszczy", orca["routine"])
            self.assertEqual("reset" in orca, levels in ("1-2", "7-8"))
            if "reset" in orca:
                self.assertIn("Lwią Paszczę", orca["reset"])
        for key in ("Yollen Frivetti", "Empowered Yollen Frivetti"):
            spell = entries[key]["items"]["Thunderous Strike"]
            self.assertIn("podstawowy rzut obronny na Wytrwałość", spell["description"])

    def test_pfs_season_seven(self):
        entries = read(ROOT / "lang/pl/compendium/pf2e.pfs-season-7-bestiary.json")["entries"]
        chains = entries["Hunted by Chains"]
        climb = entries["Scaling the Chain"]
        self.assertIn(chains["name"], entries["Talhindir's Autumn"]["disable"])
        self.assertIn(climb["name"], chains["disable"])
        self.assertIn("<strong>B3</strong>", climb["disable"])
        for name in ("Athamaru Pirate", "Athamaru Swab"):
            self.assertEqual(entries[name]["items"]["Fan Bolt"]["name"], "Bełt Wachlarzowy")
        self.assertEqual(entries["Infested Attendant"]["tokenName"], "Siarkowy Zombie")
        self.assertEqual(entries["Pile of Orts"]["items"]["Bubble"]["name"], "Bąblowanie")
        trio = entries["Torn Trio"]["items"]
        self.assertNotIn("kwartet", trio["Bound Limbs"]["description"].lower())
        self.assertIn("15k6", trio["Tear Asunder"]["description"])

    def test_prey_for_death(self):
        packs = ROOT / "lang/pl/compendium"
        book = read(packs / "pf2e.prey-for-death-bestiary.json")
        entries = book["entries"]
        campaign = read(packs / "pf2e.campaign-effects.json")["folders"]["Prey for Death"]
        self.assertEqual(book["label"], "Bestiariusz – " + campaign)
        hammer = read(packs / "pf2e.equipment-srd.json")["entries"]["Temperbrand"]["name"]
        self.assertEqual(entries["Temperbrand"]["name"], hammer)
        self.assertIn("Item.596xrLHt1Sx0p7Pm]{" + hammer + "}", entries["Temperbrand"]["publicNotes"])
        scythes = [item["name"] for item in entries["Mantis Keeper"]["items"].values()
                   if item["name"] == "Kosa Zieleni"]
        self.assertEqual(len(scythes), 3)
        for key in ("Dronuk", "Red Mantis Assassin", "Red Mantis Conspirator", "Saviya", "Talaro"):
            prayer = entries[key]["items"]["Prayer Attack"]
            self.assertEqual(prayer["name"], "Atak Modlitewny")
            self.assertIn("[[/act feint]]", prayer["description"])
            self.assertIn("Finta", prayer["description"])
            self.assertIn("do końca jej tury" if key == "Saviya" else "do końca tej tury", prayer["description"])
        self.assertIn("żywych stworzeń", entries["The Trial of Finality"]["reset"])
        for name in ("Trial of Tolerance", "Trial of the Gods"):
            self.assertIn("żadnych stworzeń", entries[name]["reset"])

    def test_quest_for_the_frozen_flame(self):
        pack = read(ROOT / "lang/pl/compendium/pf2e.quest-for-the-frozen-flame-bestiary.json")
        entries = pack["entries"]
        self.assertIn("Każde żywe stworzenie", entries["Everburning Mammoth"]["items"]["Paralysis"]["description"])
        for role, action in (("Hunter", "Muscle Slicer"), ("Reaver", "Reaver's Howl")):
            item = entries["Burning Mammoth " + role]["items"][action]
            self.assertEqual(item["description"], "<p>" + item["rules"]["0"]["text"] + "</p>")
        for role, dice in (("Mammoth", 7), ("Predator", 6), ("Snatcher", 5)):
            tar = entries["Tar Zombie " + role]["items"]["Vomit Tar"]
            self.assertIn(f"@Damage[{dice}d6[bludgeoning]", tar["description"])
            self.assertIn("#Odnowienie Wymiotowania Smołą]]", tar["description"])
        self.assertEqual(entries["Elk"]["name"], "Jeleń Wapiti")
        self.assertEqual(entries["Pakano (Level 12)"]["tokenName"], entries["Pakano"]["name"])

    def test_rage_of_elements(self):
        pack = read(ROOT / "lang/pl/compendium/pf2e.rage-of-elements-bestiary.json")
        entries = pack["entries"]
        for role, dice, dc in (("Builder", 24, 46), ("Keeper", 15, 35)):
            items = entries["Vault " + role]["items"]
            burst = items["Crystal Burst"]["description"]
            self.assertIn(f"@Damage[{dice}d6[piercing]", burst)
            self.assertIn(f"@Check[reflex|dc:{dc}|basic", burst)
            self.assertIn("#Odnowienie Wybuchu Kryształów]]", burst)
            self.assertIn("xiomorn", items["Item Caster"]["description"].lower())
        wind = entries["Zephyr, The West Wind"]
        self.assertEqual(wind["tokenName"], "Zefir")
        self.assertEqual(wind["name"], "Zefir, Zachodni Wiatr")
        clutch = entries["Saltborn Stalkers"]["items"]["Salty Clutch"]["description"]
        self.assertIn("@Check[reflex|dc:33]", clutch)
        self.assertIn("{Obezwładniony} przy krytycznej porażce", clutch)
        self.assertNotIn("przy krytycznym sukcesie", clutch)

    def test_revenge_of_the_runelords(self):
        pack = read(ROOT / "lang/pl/compendium/pf2e.revenge-of-the-runelords-bestiary.json")
        entries = pack["entries"]
        for suffix, anticipate, prepare in (("", 40, 42), (" (Escalation)", 43, 45)):
            rift = entries["Cataclysmic Planar Rift" + suffix]["descriptionHazard"]
            self.assertIn(f"ST {anticipate} (ekspert)", rift)
            self.assertIn(f"ST {prepare} (ekspert)", rift)
        breath = entries["Lythazossa"]["items"]["Soul-Melting Breath"]["description"]
        self.assertIn("@Check[will|dc:42|basic]", breath)
        self.assertIn("@Check[fortitude|dc:42]", breath)
        self.assertNotIn("Refleks", breath)
        envy = entries["Belimarius"]["items"]["Never Enough"]
        self.assertEqual(envy["selfEffect"], "Efekt: " + envy["name"])
        for variant in ("Disaster", "Disorder", "Famine", "Plague"):
            npc = entries[f"Animate Nightmare ({variant})"]
            self.assertEqual(npc["tokenName"], "Ożywiony Koszmar")

    def test_rusthenge(self):
        pack = read(ROOT / "lang/pl/compendium/pf2e.rusthenge-bestiary.json")
        entries = pack["entries"]
        affected = {key: d["items"]["Rust Creep"] for key, d in entries.items() if "Rust Creep" in d.get("items", {})}
        self.assertEqual(len(affected), 6)
        for key, item in affected.items():
            dc = 20 if key == "Vlorian Cythnigot" else 15
            self.assertEqual(item["name"], "Rdzawa Entropia")
            self.assertIn(f"@Check[fortitude|dc:{dc}", item["description"])
            self.assertIn("<strong>Etap 7</strong>", item["description"])
        pit = entries["Spiky Pit Trap"]
        self.assertIn("skóry", pit["descriptionHazard"])
        self.assertIn("skórę", pit["reset"])
        self.assertEqual(pit["items"]["Pitfall"]["name"], "Zapadnia")
        wands = entries["Clockwork Belimarius"]["items"]
        for key in ("LNRtNrzHIseTefIq", "fH4zN6EufktPqbW4"):
            self.assertEqual(wands[key]["name"], "Mechaniczna Różdżka")
            self.assertIn("2. rangi", wands[key]["description"])
            self.assertNotIn("1. rangi", wands[key]["description"])

    def test_season_of_ghosts(self):
        path = ROOT / "lang/pl/compendium"
        entries = read(path / "pf2e.season-of-ghosts-bestiary.json")["entries"]
        copies = [d for key, d in entries.items() if key.startswith("Noppera-Bo Impersonator (")]
        self.assertEqual(len({d["name"] for d in copies}), 6)
        self.assertEqual({d["tokenName"] for d in copies}, {"Noppera-bo Naśladowca"})
        for actor, key in (("Heh Shan-Bao", "Willowshore Lore"), ("Heh Shan-Bao (Level 13)", "Willowshire Lore")):
            self.assertEqual(entries[actor]["items"][key]["name"], "Wiedza o Willowshore")
        spell = read(path / "pf2e.spells-srd.json")["entries"]["Cleanse Affliction"]["description"]
        version = entries["Imprecasia"]["items"]["Cleanse Affliction (Curse Only)"]["description"]
        self.assertTrue(version.endswith(spell))
        third = spell.split("Wzmocnienie (3.)")[1].split("Wzmocnienie (4.)")[0]
        self.assertIn("chorobą lub trucizną", third)
        self.assertNotIn("klątwą", third)
        for key, dc in (("Fan Hongrui", 18), ("Red-Hooded Thatchling", 18), ("Thatchling", 16)):
            curse = entries[key]["items"]["Thatchling's Curse"]
            self.assertEqual(curse["name"], "Klątwa Strzechy")
            self.assertIn(f"@Check[will|dc:{dc}]", curse["description"])

    def test_bestiary_save_outcomes(self):
        root = ROOT / "lang/pl/compendium"
        entries = read(root / "pf2e.shadows-at-sundown-bestiary.json")["entries"]
        escape = entries["Ileosa's Shell"]["items"]["Escape From Hell"]["description"]
        self.assertRegex(escape, r"<strong>Sukces</strong> Jak przy krytycznym sukcesie, [^<]+wyłącznie na Bieg\.")

        entries = read(root / "pf2e.stolen-fate-bestiary.json")["entries"]
        rush = entries["Markish Aghayarea"]["items"]["Rush of Shadows"]["description"]
        self.assertIn("@Check[reflex|dc:36|basic", rush)
        self.assertRegex(rush, r"Przy porażce [^.]+o 10 stóp \(przy krytycznej porażce o 20 stóp\)")
        self.assertEqual(re.findall(r"\{Osłabiony (\d+)\}", rush), ["1", "2"])

        entries = read(root / "pf2e.triumph-of-the-tusk-bestiary.json")["entries"]
        dust = entries["Bristle Boar"]["items"]["Dustup"]["description"]
        self.assertIn("@Check[fortitude|dc:17]", dust)
        self.assertRegex(dust, r"<strong>Krytyczny Sukces</strong> [^<]+24 godziny\.")
        self.assertEqual(dust.count("<strong>Sukces</strong>"), 1)

        entries = read(root / "pf2e.vaultlines-bestiary.json")["entries"]
        bites = entries["Devouring Serpents"]["items"]["Spectral Snakebites"]["description"]
        self.assertIn("<strong>Porażka</strong> Jak przy sukcesie", bites)
        self.assertIn("@Damage[2d6[persistent,bleed]]", bites)
        self.assertRegex(bites, r"<strong>Krytyczna Porażka</strong> Jak przy porażce, [^<]+4k6\.")

    def test_bestiary_hazards_and_rolls(self):
        root = ROOT / "lang/pl/compendium"
        entries = read(root / "pf2e.the-enmity-cycle-bestiary.json")["entries"]
        self.assertIn("dwóch sukcesów", entries["Corrupted Draft"]["disable"])
        self.assertIn("trzech sukcesów", entries["The Enmity Cycle"]["disable"])
        entries = read(root / "pf2e.troubles-in-grayce-bestiary.json")["entries"]
        self.assertIn("[[/r 1d20+14#Atletyka]]{modyfikator +14}", entries["Grasping Gems"]["routine"])
        entries = read(root / "pf2e.war-of-immortals-bestiary.json")["entries"]
        wind = entries["Wind Surge"]["items"]["Hurricane Flyby"]["description"]
        self.assertRegex(wind, r"<strong>Sukces</strong> [^<]+o 15 stóp wzdłuż linii")

    def test_bestiary_context_and_shared_text(self):
        root = ROOT / "lang/pl/compendium"
        entries = read(root / "pf2e.shades-of-blood-bestiary.json")["entries"]
        for key in ("Strigoi Servant", "Strigoi Progenitor"):
            self.assertIn("progu domu bez zaproszenia", entries[key]["publicNotes"])
        entries = read(root / "pf2e.the-dead-gods-hand-bestiary.json")["entries"]
        irabel = entries["Irabel of Eiseth"]["items"]
        for key in ("Asp Stance", "Flurry of Blows"):
            self.assertEqual(irabel[key]["selfEffect"], "Efekt: Postawa Żmii (Irabel)")
        entries = read(root / "pf2e.wardens-of-wildwood-bestiary.json")["entries"]
        self.assertIn("pixie", entries["Thrailorn"]["publicNotes"])
        self.assertIn("Iskrzące nietoperze", entries["Tumbo"]["publicNotes"])
        guard = entries["Shadebound Pixie Guard"]["items"]["Sprinkle Pixie Dust"]["description"]
        self.assertIn("@Check[will|dc:24|basic|traits:cold,shadow]", guard)
        self.assertIn("podstawowy rzut na Wolę", guard)
        sentry = entries["Verdant Swordkeeper"]["items"]["Colossal Echo"]
        self.assertEqual(sentry["name"], "Potężne Echo")
        self.assertIn("#Odnowienie Potężnego Echa]]", sentry["description"])

    def test_repeated_bestiary_descriptions(self):
        # Tylko pełne opisy. Ta sama nazwa zdolności może oznaczać inny wariant.
        root = ROOT / "lang"
        packs = [f"pf2e.{pack}.json" for pack in REVIEWED_BESTIARIES]

        def descriptions(name):
            source = read_reference(root / "en/compendium" / name)
            if "publicNotes" not in source.get("mapping", {}):
                return
            translated = read(root / "pl/compendium" / name)["entries"]
            for key, entry in source["entries"].items():
                local = translated[key]
                for field in ("publicNotes", "privateNotes", "blurb", "descriptionHazard",
                              "disable", "reset", "routine", "stealth"):
                    if field in entry:
                        yield key, field, entry[field], local[field]
                for item, card in entry.get("items", {}).items():
                    if "description" in card:
                        value = local["items"][item]["description"]
                        if (name, key, item) == ("pf2e.abomination-vaults-bestiary.json", "Cratonys", "Unnerving Gaze"):
                            # Cratonys jest ewangelistką. Ogólna karta w Monster Core 2 opisuje ewangelistę.
                            value = value.replace("twarzy ewangelistki", "twarzy ewangelisty")
                        yield key, "description", card["description"], value

        memory = {}
        for pack in packs:
            for key, field, text, value in descriptions(pack):
                self.assertEqual(memory.setdefault((field, text), value), value, (pack, key, field))
        for path in (root / "en/compendium").glob("pf2e.*.json"):
            if path.name in packs:
                continue
            for key, field, text, value in descriptions(path.name):
                if (field, text) not in memory:
                    continue
                self.assertEqual(value, memory[field, text], (path.name, key, field))

    def test_vehicles(self):
        source, translated = catalog_pair("vehicles")
        glossary = read(ROOT / "glossary.json")
        vehicles = translated["entries"]
        self.assertEqual(source["mapping"], translated["mapping"])
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        self.assertEqual(len(vehicles), len({entry["name"] for entry in vehicles.values()}))
        same_names = {"Atakebune", "Baochuan", "Bunta", "Djong", "Helepolis", "Karakoa", "Smog"}
        item_names = {}
        for key, entry in source["entries"].items():
            with self.subTest(vehicle=key):
                local = vehicles[key]
                self.assertEqual(local["name"], glossary["Pojazdy"][entry["name"]])
                fields = dict(leaves(local))
                for path, text in leaves(entry):
                    value = fields[path]
                    check_text((key, *path), text, value)
                    if text == value:
                        self.assertTrue((path[-1] == "name" and text in same_names)
                                        or (path == ("passengers",) and text.isdecimal())
                                        or (path == ("crew",) and text == "1 pilot"), path)
                    else:
                        self.assertEqual(list(issues(text, value)), [], path)
                    if path == ("pilotingCheck",):
                        self.assertEqual(re.findall(r"\d+", text), re.findall(r"\d+", value))
                        self.assertNotIn("DC", value)
                        self.assertEqual(value.count("("), value.count(")"))
                    if path[0] == "items" and path[-1] == "name":
                        self.assertEqual(item_names.setdefault(text, value), value, text)
        bubble = vehicles["Shadow Chaser"]["items"]["Air Bubble"]
        self.assertEqual(bubble["name"], glossary["Zaklęcia"]["Air Bubble"])
        self.assertEqual(bubble["selfEffect"], "Efekt: " + bubble["name"])
        self.assertEqual(item_names["Raise Ramparts"], glossary["Akcje z Przygód"]["Raise Ramparts"])
        self.assertEqual(item_names["Wind-Up"], item_names["Wind Up"])
        self.assertEqual(item_names["Swallow"], "Połknięcie")
        self.assertIn("[as rowed]", vehicles["Velocipede"]["speed"])

    def test_spells(self):
        source, translated = catalog_pair("spells-srd")
        glossary = read(ROOT / "glossary.json")
        spells = translated["entries"]
        self.assertEqual(source["mapping"], translated["mapping"])
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        self.assertEqual(len(spells), len({entry["name"] for entry in spells.values()}))
        shared = glossary["Atuty"].keys() & spells.keys()
        for key in shared:
            self.assertEqual(spells[key]["name"], glossary["Atuty"][key], key)
        unchanged_names = {"Alarm", "Allegro", "Déjà Vu", "Geas", "Lament", "Shillelagh"}
        for key, entry in source["entries"].items():
            with self.subTest(spell=key):
                local = spells[key]
                self.assertEqual(local["name"], glossary[translated["label"]][entry["name"]])
                fields = dict(leaves(local))
                for path, text in leaves(entry):
                    value = fields[path]
                    check_text((key, *path), text, value)
                    self.assertTrue(value.strip(), path)
                    if text == value:
                        self.assertTrue((path == ("name",) and text in unchanged_names)
                                        or (path == ("target",) and text == "1 portal"), path)
                    else:
                        self.assertEqual(list(issues(text, value)), [], path)
                    if path[0] == "spellVariants" and path[-1] == "name" and text.startswith(entry["name"]):
                        self.assertTrue(value.startswith(local["name"]), path)
                    if path[-1] in ("description", "gmNote"):
                        self.assertNotRegex(value, r"\}\w|\w<(?:em|strong)>|</(?:em|strong)>\w")

    def test_spell_links_and_rules(self):
        source, spells = [
            read(ROOT / "lang" / locale / "compendium/pf2e.spells-srd.json")["entries"]
            for locale in ("en", "pl")
        ]
        effects = read(ROOT / "glossary.json")["Efekty Zaklęć"]
        link = re.compile(r"@UUID\[Compendium\.pf2e\.(spell-effects|conditionitems)\.Item\.(\w+)\]\{([^}]+)\}")
        for key, entry in source.items():
            original = link.findall(entry.get("description", ""))
            local = link.findall(spells[key].get("description", ""))
            for (pack, uid, caption), (target, item, label) in zip(original, local, strict=True):
                self.assertEqual((pack, uid), (target, item), key)
                if pack == "conditionitems":
                    self.assertEqual(re.findall(r"\d+", caption), re.findall(r"\d+", label), key)
                elif caption in effects:
                    self.assertEqual(label, effects[caption], key)
                else:
                    # Te zaklęcia wyświetlają nazwę postaci albo modyfikator zamiast tytułu efektu.
                    self.assertIn(key, {"Dinosaur Form", "Element Embodied", "Take its Course"})
        self.assertIn("Atak lub Bieg", spells["Haste"]["description"])
        self.assertIn("2k4 obrażeń ciętych", spells["Slashing Gust"]["description"])
        self.assertIn("1 godzina", spells["Reed Whistle"]["duration"])
        self.assertIn("{premię statusową +2}", spells["Take its Course"]["description"])
        self.assertIn("{karę statusową –2}", spells["Take its Course"]["description"])
        for key in ("Harm", "Heal"):
            variants = spells[key]["spellVariants"].values()
            self.assertEqual({variant["name"] for variant in variants if "name" in variant},
                             {spells[key]["name"] + suffix for suffix in (" (wobec żywych)", " (wobec nieumarłych)")})
            self.assertIn({"target": "wszystkie żywe i nieumarłe stworzenia"}, variants)

    def test_spell_effects(self):
        source, translated = catalog_pair("spell-effects")
        glossary = read(ROOT / "glossary.json")
        self.assertEqual(source["mapping"], translated["mapping"])
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        prefixes = {"Spell Effect": "Efekt Zaklęcia", "Effect": "Efekt", "Aura": "Aura"}
        for key, entry in source["entries"].items():
            with self.subTest(effect=key):
                local = translated["entries"][key]
                self.assertEqual(local["name"], glossary[translated["label"]][entry["name"]])
                kind, title = entry["name"].split(": ", 1)
                prefix, name = local["name"].split(": ", 1)
                self.assertEqual(prefix, prefixes[kind])
                if title in glossary["Zaklęcia"]:
                    self.assertEqual(name, glossary["Zaklęcia"][title])
                fields = dict(leaves(local))
                for path, text in leaves(entry):
                    value = fields[path]
                    check_text((key, *path), text, value)
                    self.assertEqual(TOKEN.findall(text), TOKEN.findall(value))
                    if text == value:
                        self.assertTrue(text.startswith(("@Localize[", "TYPES.Item.")))
                    if path == ("description",):
                        self.assertEqual(list(issues(text, value)), [])
                    if path[0] == "badges" and (match := re.fullmatch(r"(\d+) ft\.", text)):
                        self.assertEqual(value, match[1] + " stóp")
                if title in ("Cinder Gaze", "Touch of the Moon"):
                    headings = re.findall(r"<strong>([^<]+)</strong>", local["description"])
                    self.assertEqual(local["badges"], headings)

    def test_spell_effect_links(self):
        source, translated = [
            read(ROOT / "lang" / locale / "compendium/pf2e.spell-effects.json")["entries"]
            for locale in ("en", "pl")
        ]
        glossary = read(ROOT / "glossary.json")
        targets = {
            "spells-srd": glossary["Zaklęcia"], "spell-effects": glossary["Efekty Zaklęć"],
            "equipment-srd": glossary["Ekwipunek"], "conditionitems": glossary["Stany"],
            "actionspf2e": glossary["Akcje"], "feats-srd": glossary["Atuty"],
            "bestiary-ability-glossary-srd": glossary["Bestiariusz – Słownik Zdolności"],
        }
        link = re.compile(r"@UUID\[Compendium\.pf2e\.([\w-]+)\.Item\.(\w+)\]\{([^}]+)\}")
        for key, entry in source.items():
            with self.subTest(effect=key):
                original = link.findall(entry["description"])
                local = link.findall(translated[key]["description"])
                self.assertEqual(len(original), entry["description"].count("@UUID["))
                for (pack, uid, caption), (target, item, label) in zip(original, local, strict=True):
                    self.assertEqual((target, item), (pack, uid))
                    title = re.sub(r" \d+$", "", caption) if pack == "conditionitems" else caption
                    expected = targets[pack][title] + caption[len(title):]
                    if title == "Coerce":
                        self.assertIn(label, (expected, "Przymuszenia"))
                    else:
                        self.assertEqual(label, expected)

    def test_rollable_tables(self):
        source, translated = catalog_pair("rollable-tables")
        glossary = read(ROOT / "glossary.json")
        ui = read(ROOT / "lang/pl/pl.json")["PF2E"]
        self.assertEqual(translated["label"], ui["RollTable"]["Plural"])
        fields = dict(leaves(translated))
        self.assertEqual(list(dict(leaves(source))), list(fields))
        for path, text in leaves(source):
            with self.subTest(field=path):
                local = fields[path]
                check_text(path, text, local)
                self.assertEqual(re.findall(r"\[[^\[\]]*\]", TOKEN.sub("", text)),
                                 re.findall(r"\[[^\[\]]*\]", TOKEN.sub("", local)))
                if text != local:
                    self.assertEqual(list(issues(text, local)), [])
                elif path[-1] == "description":
                    # W Talii Kart Iluzji występują m.in. Centaur, Troll i Hydra.
                    self.assertEqual(path[1], "Deck of Illusions Cards")
                    self.assertIn("results", path)

        packs = ROOT / "lang/pl/compendium"
        deck = read(packs / "pf2e.journals.json")["entries"]["Hero Point Deck"]
        cards = read(packs / "pf2e.criticaldeck.json")["entries"]
        tables = translated["entries"]
        self.assertEqual(tables["Hero Point Deck"]["name"], deck["name"])
        for key in ("Rod of Wonder", "Deck of Many Things"):
            self.assertEqual(tables[key]["name"], glossary["Ekwipunek"][key])
        for key, entry in source["entries"].items():
            local = tables[key]
            self.assertEqual(local["name"], glossary[translated["label"]][entry["name"]])
            for span, result in entry["results"].items():
                with self.subTest(table=key, result=span):
                    target = local["results"][span]
                    if key == "Hero Point Deck":
                        link, title = result["description"].split("{")
                        page = deck["pages"][title.removesuffix("}")]
                        self.assertEqual(target["description"], link + "{" + page["name"] + "}")
                    elif "name" in result:
                        name = result["name"]
                        if key in ("Critical Fumble Deck", "Critical Hit Deck"):
                            expected = cards[name]["name"]
                        elif key == "Deities, Faiths and Philosophies":
                            expected = glossary["Bóstwa"][name]
                        elif key == "Rod of Wonder":
                            expected = glossary["Zaklęcia"][name]
                        else:
                            expected = glossary["Ekwipunek"][name]
                        self.assertEqual(target["name"], expected)

    def test_pf2e_macros(self):
        source, translated = [
            read(ROOT / "lang" / locale / "compendium/pf2e.pf2e-macros.json")
            for locale in ("en", "pl")
        ]
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        glossary = read(ROOT / "glossary.json")
        ui = read(ROOT / "lang/pl/pl.json")["PF2E"]
        checks = read(ROOT / "lang/pl/action-pl.json")["PF2E"]["ActionsCheck"]
        expected = {
            "Earn Income": glossary["Akcje"]["Earn Income"],
            "Generate Check Prompt": ui["Actor"]["Party"]["CheckPrompt"]["Submit"],
            "Perception for Selected Tokens": checks["perception"] + " dla zaznaczonych tokenów",
            "Rest for the Night": ui["Actor"]["Character"]["Rest"]["Label"],
            "Stealth for Selected Tokens": checks["stealth"] + " dla zaznaczonych tokenów",
            "Take a Breather": glossary["Akcje"]["Take a Breather"],
            "Toggle Compendium Browser": ui["Keybinding"]["OpenCompendiumBrowser"]["Label"],
            "Travel Duration": ui["TravelSpeed"]["TravelDuration"],
            "Treat Wounds": glossary["Akcje"]["Treat Wounds"],
            "XP": ui["Encounter"]["XP"],
        }
        self.assertEqual(translated["label"], "Makra PF2e")
        self.assertEqual(glossary[translated["label"]], expected)
        for key, entry in source["entries"].items():
            with self.subTest(macro=key):
                self.assertEqual(translated["entries"][key], {"name": expected[entry["name"]]})

    def test_pathfinder_society_boons(self):
        source, translated = [
            read(ROOT / "lang" / locale / "compendium/pf2e.pathfinder-society-boons.json")
            for locale in ("en", "pl")
        ]
        self.assertEqual(source["mapping"], translated["mapping"])
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        glossary = read(ROOT / "glossary.json")
        ui = read(ROOT / "lang/pl/pl.json")["PF2E"]
        self.assertEqual(translated["label"], ui["FeatPFSBoonHeader"])
        boons = translated["entries"]
        descriptions = {}
        for key, entry in source["entries"].items():
            local = boons[key]
            with self.subTest(boon=key):
                self.assertEqual(local["name"], glossary[translated["label"]][entry["name"]])
                fields = dict(leaves(local))
                for path, text in leaves(entry):
                    check_text((key, *path), text, fields[path])
                    self.assertNotEqual(text, fields[path])
                en, pl = entry["description"], local["description"]
                self.assertEqual(list(issues(en, pl)), [])
                self.assertEqual(re.findall(r"\[[^\[\]]*\]", TOKEN.sub("", en)),
                                 re.findall(r"\[[^\[\]]*\]", TOKEN.sub("", pl)))
                self.assertEqual(en.count("□"), pl.count("□"))
                self.assertEqual(descriptions.setdefault(en, pl), pl)
                if "selfEffect" in entry:
                    self.assertEqual(local["selfEffect"], glossary["Efekty Kampanii"][entry["selfEffect"]])
                for req, label in zip(entry.get("prerequisites", []), local.get("prerequisites", []), strict=True):
                    self.assertEqual(re.findall(r"\d+", req["value"]), re.findall(r"\d+", label["value"]))
                    for op, word in ((" OR ", " lub "), (" AND ", " i ")):
                        if op in req["value"]:
                            self.assertIn(word, label["value"])
        self.assertEqual(boons["Wayfinder"]["name"], glossary["Ekwipunek"]["Wayfinder"])
        self.assertIn(glossary["Atuty"]["Leshy Familiar"], boons["Leshy Companion"]["description"])
        backgrounds = read(ROOT / "lang/pl/compendium/pf2e.backgrounds.json")["entries"]
        regions = {name for item in backgrounds.values()
                   for name in re.findall(r"Region – ([^<]+)</p>", item["description"])}
        self.assertTrue(regions)
        for name in regions:
            self.assertIn(name, boons["World Traveler"]["description"])

    def test_pathfinder_society_links(self):
        source, translated = [
            read(ROOT / "lang" / locale / "compendium/pf2e.pathfinder-society-boons.json")
            for locale in ("en", "pl")
        ]
        glossary = read(ROOT / "glossary.json")
        pages = read(ROOT / "lang/pl/compendium/pf2e.journals.json")["entries"]["Archetypes"]["pages"]
        targets = {
            "actionspf2e": glossary["Akcje"], "backgrounds": glossary["Przeszłość"],
            "campaign-effects": glossary["Efekty Kampanii"], "conditionitems": glossary["Stany"],
            "equipment-srd": glossary["Ekwipunek"], "feats-srd": glossary["Atuty"],
            "journals": {key: page["name"] for key, page in pages.items()},
            "pathfinder-society-boons": glossary[translated["label"]], "spells-srd": glossary["Zaklęcia"],
        }
        # Niektóre podpisy w źródle opisują użycie akcji lub wariant przedmiotu.
        aliases = {"Aids": "Aid", "Make a Request": "Request", "Request Assistance": "Request",
                   "Deadly Poison Weapons": "Deadly Poison Weapon", "Wayfinders": "Wayfinder",
                   "Standard Wayfinder": "Wayfinder"}
        variants = {
            "Kompas": {"Kompasu"}, "Ukryty": {"ukryte"}, "Wsparcie": {"Wsparcia"},
            "Kompas Wayfinder": {"Kompasu Wayfinder", "Kompasy Wayfinder", "standardowy Kompas Wayfinder"},
            "Tropienie": {"Tropienia"}, "Ukrywanie": {"Ukrywania"}, "Zarabianie": {"Zarabiania"},
            "Skradanie się": {"Skradania się"}, "Wyczucie kierunku": {"Wyczucia kierunku"},
        }
        link = re.compile(r"@UUID\[Compendium\.pf2e\.([\w-]+)\.([^\]]+)\]\{([^}]+)\}")
        for key, entry in source["entries"].items():
            local = translated["entries"][key]
            for original, label in zip(link.findall(entry["description"]), link.findall(local["description"]), strict=True):
                pack, address, title = original
                with self.subTest(boon=key, target=title):
                    self.assertEqual(label[:2], (pack, address))
                    target = targets[pack][aliases.get(title, title)]
                    self.assertIn(label[2], {target} | variants.get(target, set()))
                    if pack == "campaign-effects":
                        self.assertEqual(target, "Efekt: " + local["name"].split(" - ")[-1])

    def test_paizo_pregens(self):
        source, translated = catalog_pair("paizo-pregens")
        self.assertEqual(source["mapping"], translated["mapping"])
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        glossary = read(ROOT / "glossary.json")
        names = glossary[translated["label"]]
        for folder, title in source["folders"].items():
            self.assertNotEqual(translated["folders"][folder], title)

        descriptions = {}
        for key, entry in source["entries"].items():
            local = translated["entries"][key]
            with self.subTest(actor=key):
                self.assertEqual(local["name"], names[entry["name"]])
                if key.endswith(" (Beginner Box)"):
                    self.assertEqual(local["name"], f'{local["tokenName"]} ({translated["folders"]["Beginner Box"]})')
                if key.endswith(" (Level 4)"):
                    self.assertEqual(local["tokenName"], names[entry["tokenName"]])
                    self.assertEqual(local["name"], f'{local["tokenName"]} (poziom 4)')
            fields = dict(leaves(local))
            for path, text in leaves(entry):
                label = fields[path]
                with self.subTest(actor=key, field=path):
                    check_text((key, *path), text, label)
                    if text.startswith("PF2E.") or text.startswith("<p>@Localize["):
                        self.assertEqual(label, text)
                    elif path[-1] in ("appearance", "backstory", "campaignNotes", "description") or "rules" in path:
                        # W tych czterech biografiach PF2e 8.7.2 zamyka nieotwarte znaczniki span.
                        if path == ("appearance",) and key in {"Grimmnir", "Izni", "Quizrel", "Rhin"}:
                            text = text.replace("</span>", "")
                        self.assertEqual(list(issues(text, label)), [])
                        self.assertEqual(re.findall(r"\[[^\[\]]*\]", TOKEN.sub("", text)),
                                         re.findall(r"\[[^\[\]]*\]", TOKEN.sub("", label)))
                        if path[-1] == "description":
                            self.assertEqual(descriptions.setdefault(text, label), label)
                    elif path[-1] == "selfEffect":
                        self.assertEqual(label, glossary["Efekty Atutów"][text])
                    elif path[-1] == "ancestryName":
                        self.assertEqual(label, glossary["Pochodzenia"].get(text, text))
                    elif path[-1] == "name" and text in glossary["Dziedziny wiedzy"]:
                        self.assertEqual(label, glossary["Dziedziny wiedzy"][text])

    def test_other_effects(self):
        source, translated = [
            read(ROOT / "lang" / locale / "compendium/pf2e.other-effects.json")
            for locale in ("en", "pl")
        ]
        self.assertEqual(source["mapping"], translated["mapping"])
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        glossary = read(ROOT / "glossary.json")
        packs = ROOT / "lang/pl/compendium"
        cards = read(packs / "pf2e.criticaldeck.json")["entries"]
        journals = read(packs / "pf2e.journals.json")["entries"]
        heroes = journals["Hero Point Deck"]["pages"]
        battles = journals["GM Screen"]["pages"]["Special Battles"]["text"]
        headings = {
            "aquatic-combat": "Walka w wodzie",
            "mounted-combat": "Walka na wierzchowcu",
            "drowning-and-suffocating": "Tonięcie i duszenie się",
        }
        targets = {
            "actionspf2e": glossary["Akcje"],
            "conditionitems": glossary["Stany"],
            "other-effects": glossary[translated["label"]],
            "criticaldeck": {key: card["name"] for key, card in cards.items()},
            "journals": {key: page["name"] for key, page in heroes.items()},
        }
        link = re.compile(r"@UUID\[Compendium\.pf2e\.([\w-]+)\.([^\]]+)\]\{([^}]+)\}")
        for key, entry in source["entries"].items():
            local = translated["entries"][key]
            fields = dict(leaves(local))
            for path, text in leaves(entry):
                with self.subTest(effect=key, field=path):
                    check_text((key, *path), text, fields[path])
                    self.assertEqual(list(issues(text, fields[path])), [])
            with self.subTest(effect=key):
                self.assertEqual(local["name"], targets["other-effects"][entry["name"]])
                en, pl = entry["description"], local["description"]
                for (pack, address, title), (_, _, caption) in zip(link.findall(en), link.findall(pl), strict=True):
                    if pack == "journals" and "#" in address:
                        self.assertEqual(caption, headings[address.rsplit("#", 1)[1]])
                        self.assertIn(caption, re.findall(r"<h[23]>(.*?)</h[23]>", battles))
                    else:
                        self.assertEqual(caption, targets[pack][title])
                    if pack == "journals" and title in heroes:
                        self.assertEqual(local["name"], "Efekt: " + caption)
                    if title == "Critical Fumble Deck #6":
                        card = cards[title]["pages"][title]["text"]
                        ranged = re.findall(r"<h1>(.*?)</h1>", card)[1]
                        self.assertIn(f"„{ranged}”", local["rules"]["1"]["label"])

    def test_kingmaker_features(self):
        source, translated = catalog_pair("kingmaker-features")
        self.assertEqual(source["mapping"], translated["mapping"])
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        glossary = read(ROOT / "glossary.json")[translated["label"]]
        ui = read(ROOT / "lang/pl/kingmaker-pl.json")["PF2E.Kingmaker"]
        for kind in ("Basic", "Tactical"):
            self.assertEqual(translated["folders"][f"Army War Actions ({kind})"],
                             ui["Army"][kind + "WarActions"])
        rolls = {"RP": ui["Kingdom"]["Resources"]["RP"], "Unrest": ui["Kingdom"]["Unrest"],
                 "damage": "obrażenia"}
        link = re.compile(r"@UUID\[Compendium\.pf2e\.kingmaker-features\.Item\.\w+\]\{([^}]+)\}")
        for key, entry in source["entries"].items():
            local = translated["entries"][key]
            self.assertEqual(local["name"], glossary[entry["name"]])
            fields = dict(leaves(local))
            for path, text in leaves(entry):
                with self.subTest(entry=key, field=path):
                    label = fields[path]
                    check_text((key, *path), text, label)
                    self.assertEqual(label.strip(), label)
                    self.assertEqual(list(issues(text, label)), [])
            en, pl = entry["description"], local["description"]
            with self.subTest(entry=key):
                # Każdy stopień wyniku ma własne koszty, rzuty i odsyłacze.
                for a, b in zip(en.splitlines(), pl.splitlines(), strict=True):
                    self.assertEqual(list(issues(a, b)), [])
                for a, b in zip(ROLL_LABEL.finditer(en), ROLL_LABEL.finditer(pl), strict=True):
                    self.assertEqual(b["label"], rolls[a["label"]])
                for a, b in zip(link.findall(en), link.findall(pl), strict=True):
                    name = re.sub(r" \d+$", "", a)
                    target = "Deploy Army" if name == "deployed" else name
                    self.assertEqual(b, glossary[target] + a[len(name):])

    def test_journals(self):
        source, translated = catalog_pair("journals")
        glossary = read(ROOT / "glossary.json")
        titles = {"Ancestries": glossary["Pochodzenia"], "Classes": glossary["Klasy"]}
        fields = dict(leaves(translated))
        self.assertEqual(list(dict(leaves(source))), list(fields))
        for path, text in leaves(source):
            with self.subTest(path=path):
                local = fields[path]
                check_text(path, text, local)
                self.assertTrue(local.strip())
                if path[-1] == "text":
                    self.assertEqual(list(issues(text, local)), [])
                    self.assertEqual(re.findall(r"\[[^\[\]]*\]", TOKEN.sub("", text)),
                                     re.findall(r"\[[^\[\]]*\]", TOKEN.sub("", local)))
                elif len(path) == 5 and path[-1] == "name" and text in titles.get(path[1], {}):
                    self.assertEqual(local, titles[path[1]][text])
        archetypes = translated["entries"]["Archetypes"]["pages"]
        self.assertIn("[[/r 1d6 #rundy]]{1k6 rund}", archetypes["Vampire"]["text"])
        self.assertIn("{" + glossary["Zaklęcia"]["Shining Starlight Attack"] + "}",
                      archetypes["Starlit Sentinel"]["text"])
        jalmeri = archetypes["Jalmeri Heavenseeker"]["text"]
        self.assertEqual(jalmeri.count("feats-srd.Item.yA9tsWT9uzL2REnw]"), 1)
        self.assertIn("atut mnicha 1. poziomu", jalmeri)
        gm = translated["entries"]["GM Screen"]["pages"]
        self.assertIn("jedną z dwóch umiejętności z premią mocy +1", gm["Automatic Bonus Progression"]["text"])

    def test_weather_celsius(self):
        gm = read(ROOT / "lang/pl/compendium/pf2e.journals.json")["entries"]["GM Screen"]["pages"]
        weather = gm["Weather Effects"]["text"]
        self.assertNotRegex(weather, r"[°º]F")
        self.assertIn("o około 8°C", weather)
        ranges = re.findall(r"<td>([^<]*°C[^<]*)</td>", weather)
        endpoints = [[int(n) for n in re.findall(r"-?\d+(?=°C)", cell.replace("–", "-"))] for cell in ranges]
        self.assertEqual(len(endpoints), 9)
        self.assertEqual(endpoints[1:3], [[-61, -29], [-28, -11]])
        for previous, current in zip(endpoints, endpoints[1:]):
            self.assertEqual(previous[-1] + 1, current[0])

    def test_journal_class_features(self):
        root = ROOT / "lang/pl/compendium"
        classes = read(root / "pf2e.journals.json")["entries"]["Classes"]["pages"]
        features = read(root / "pf2e.classfeatures.json")["entries"]
        for character, level, feature, identifier in [
            ("Summoner", 9, "Shared Reflexes", "dZNAXTQovlWVvAyX"),
            ("Summoner", 11, "Twin Juggernauts", "q1Y12Pg2gQg2FJPR"),
            ("Witch", 13, "Weapon Specialization", "9EqIasqfI8YIM3Pt"),
            ("Witch", 17, "Will of the Pupil", "FuVO8ksHI1B5ozVI"),
            ("Inventor", 11, "Churning Mind", "VSbNezLoWtWRDok7"),
            ("Thaumaturge", 7, "Disciplined Mind", "cF7GqQQvQbnUVf5o"),
        ]:
            title = features[feature]["name"]
            self.assertIn(f'{title} <span style="float:right">Poziom {level}</span></h2>'
                          f'<p>@Embed[Compendium.pf2e.classfeatures.Item.{identifier} inline',
                          classes[character]["text"], character)

    def test_iconics(self):
        source, translated = catalog_pair("iconics")
        for catalog in (source, translated):
            rage = [catalog["entries"][f"Amiri (Level {level})"]["items"][key]["description"]
                    for level, key in [(1, "rFqHBHBWCJ7SSzKu"), (3, "6B6UvFxKwDuxrK8Q"),
                                       (5, "1wm3dtTWJobaNm53"), (7, "1wm3dtTWJobaNm53")]]
            self.assertEqual(len(set(rage)), 1)
        self.assertEqual(source["mapping"], translated["mapping"])
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        glossary = read(ROOT / "glossary.json")
        stories = {}
        for key, entry in source["entries"].items():
            with self.subTest(actor=key):
                local = translated["entries"][key]
                self.assertEqual(local["tokenName"], entry["tokenName"])
                self.assertEqual(local["name"], entry["name"].replace(" (Level ", " (poziom "))
                if "backstory" in entry:
                    story = stories.setdefault(entry["backstory"], local["backstory"])
                    self.assertEqual(local["backstory"], story)
                fields = dict(leaves(local))
                for path, text in leaves(entry):
                    label = fields[path]
                    check_text((key, *path), text, label)
                    if text.startswith("PF2E."):
                        self.assertEqual(label, text)
                    elif path[-1] in ("backstory", "description") or "rules" in path:
                        self.assertEqual(list(issues(text, label)), [])
                        # Poza poleceniami są też np. warunki wyboru celu w zaklęciu Tłuszcz.
                        self.assertEqual(re.findall(r"\[[^\[\]]*\]", TOKEN.sub("", text)),
                                         re.findall(r"\[[^\[\]]*\]", TOKEN.sub("", label)))
                    elif path[-1] == "selfEffect":
                        self.assertEqual(label, glossary["Efekty Atutów"][text])
                    elif path[-1] == "ancestryName":
                        self.assertEqual(label, glossary["Pochodzenia"][text])
                    elif path[-1] == "name" and text in glossary["Dziedziny wiedzy"]:
                        self.assertEqual(label, glossary["Dziedziny wiedzy"][text])

    def test_heritages(self):
        source, translated = [
            read(ROOT / "lang" / locale / "compendium/pf2e.heritages.json")
            for locale in ("en", "pl")
        ]
        self.assertEqual(source["mapping"], translated["mapping"])
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        glossary = read(ROOT / "glossary.json")
        ancestries = glossary["Pochodzenia"]
        for key, name in source["folders"].items():
            if name in ancestries:
                self.assertEqual(translated["folders"][key], ancestries[name])
        for key, entry in source["entries"].items():
            with self.subTest(heritage=key):
                local = translated["entries"][key]
                self.assertEqual(local["name"], glossary["Dziedzictwa"][entry["name"]])
                if "ancestryName" in entry:
                    self.assertEqual(local["ancestryName"], ancestries[entry["ancestryName"]])
                fields = dict(leaves(local))
                for path, text in leaves(entry):
                    label = fields[path]
                    check_text((key, *path), text, label)
                    if path[0] in ("description", "rules"):
                        self.assertEqual(list(issues(text, label)), [])
                    if path[-1] == "label" and text.startswith(entry["name"] + " ("):
                        self.assertTrue(label.startswith(local["name"] + " ("))

    def test_heritage_references(self):
        path = ROOT / "lang/pl/compendium"
        names = read(ROOT / "glossary.json")["Dziedzictwa"]
        feats = read(path / "pf2e.feats-srd.json")["entries"]
        for feat, heritage in [("Iruxi Glide", "Cloudleaper Lizardfolk"),
                               ("Kaiju's Footfalls", "Mightyfall Kobold"),
                               ("Phantom Charm", "Ghost Bull Minotaur")]:
            self.assertIn(names[heritage], feats[feat]["prerequisites"][0]["value"])
        rules = read(ROOT / "lang/pl/re-pl.json")["PF2E"]["SpecificRule"]
        breath = rules["Dragonet"]["DragonetBreath"]["Description"]
        variants = {key.replace(" ", ""): name for key, name in names.items()}
        for variant in breath.keys() - {"Base"}:
            with self.subTest(variant=variant):
                name = variants[variant]
                self.assertIn(f"**{name}**", breath[variant])
                self.assertIn(f"<strong>{name}</strong>", feats["Dragonet Breath"]["description"])

    def test_hazards(self):
        source, translated = [
            read(ROOT / "lang" / locale / "compendium/pf2e.hazards.json")
            for locale in ("en", "pl")
        ]
        self.assertEqual(source["mapping"], translated["mapping"])
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        glossary = read(ROOT / "glossary.json")
        names = glossary["Zagrożenia i pułapki"]
        condition = re.compile(r"@UUID\[Compendium\.pf2e\.conditionitems\.Item\.\w+\]\{([^}]+)\}")
        for key, entry in source["entries"].items():
            localized = translated["entries"][key]
            self.assertEqual(localized["name"], names[entry["name"]])
            fields = dict(leaves(localized))
            for path, text in leaves(entry):
                with self.subTest(hazard=key, field=path):
                    label = fields[path]
                    check_text((key, *path), text, label)
                    self.assertEqual(list(issues(text, label)), [])
                    for en, pl in zip(condition.findall(text), condition.findall(label), strict=True):
                        name = re.sub(r" \d+$", "", en)
                        self.assertEqual(pl, glossary["Stany"][name] + en[len(name):])

    def test_hazard_description_queue(self):
        source = {"entries": {"Trap": {
            "descriptionHazard": "<p>A trapdoor covers the pit.</p>",
            "items": {"Blade": {"description": "<p>A blade falls.</p>"}},
        }}}
        pending = []
        counts = stats(source, source, pending)
        self.assertEqual(counts["description"], 1)
        self.assertEqual(pending, ["Trap"])

    def test_feats(self):
        source, translated = catalog_pair("feats-srd")
        self.assertEqual(source["mapping"], translated["mapping"])
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        glossary = read(ROOT / "glossary.json")
        feats = glossary["Atuty"]
        groups = ("Efekty Atutów", "Efekty Ekwipunku", "Efekty Zaklęć")
        effects = {name for group in groups for name in glossary[group].values()}
        technical = ("PF2E.", "<em>@Localize[", "{item|name}", '<span class="action-glyph">')
        for key, entry in source["entries"].items():
            with self.subTest(feat=key):
                localized = translated["entries"][key]
                self.assertEqual(localized["name"], feats[entry["name"]])
                fields = dict(leaves(localized))
                for path, text in leaves(entry):
                    label = fields[path]
                    check_text((key, *path), text, label)
                    if path == ("description",):
                        self.assertEqual(list(issues(text, label)), [])
                        self.assertNotIn("</strong> You ", label)
                    elif path == ("selfEffect",):
                        self.assertIn(label, effects)
                    elif path[0] == "prerequisites" and text in feats:
                        self.assertEqual(label, feats[text])
                    elif path[0] == "rules" and text == label:
                        # Wspólne klucze lokalizacji i tytuły z nazwą dokumentu.
                        self.assertTrue(text.startswith(technical), text)

    def test_feat_effects(self):
        source, translated = catalog_pair("feat-effects")
        self.assertEqual(source["mapping"], translated["mapping"])
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        glossary = read(ROOT / "glossary.json")
        effects = glossary["Efekty Atutów"]
        feats = set(glossary["Atuty"].values())
        feat_link = re.compile(r"@UUID\[Compendium\.pf2e\.feats-srd\.Item\.\w+\]\{([^}]+)\}")
        for key, entry in source["entries"].items():
            with self.subTest(effect=key):
                localized = translated["entries"][key]
                self.assertEqual(localized["name"], effects[entry["name"]])
                fields = dict(leaves(localized))
                for path, text in leaves(entry):
                    label = fields[path]
                    check_text((key, *path), text, label)
                    if text == label:
                        # Klucze lokalizacji Foundry oraz wspólna dla obu języków ranga.
                        self.assertRegex(text, r"^(?:PF2E\.Weapon\.Base\.|TYPES\.Item\.|@Localize\[|Adept$)")
                    if path == ("description",):
                        self.assertEqual(list(issues(text, label)), [])
                        if text.startswith("<p>Granted by "):
                            self.assertTrue(label.startswith("<p>Źródło efektu: "))
                        for caption in feat_link.findall(label):
                            self.assertIn(caption, feats)

    def test_familiar_abilities(self):
        source, translated = [
            read(ROOT / "lang" / locale / "compendium/pf2e.familiar-abilities.json")
            for locale in ("en", "pl")
        ]
        self.assertEqual(source["mapping"], translated["mapping"])
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        glossary = read(ROOT / "glossary.json")
        abilities = glossary["Zdolności Chowańca"]
        effects = glossary["Efekty Atutów"]
        links = re.compile(r"@UUID\[Compendium\.pf2e\.(familiar-abilities|feat-effects)\.Item\.\w+\]\{([^}]+)\}")
        for key, entry in source["entries"].items():
            with self.subTest(ability=key):
                localized = translated["entries"][key]
                self.assertEqual(localized["name"], abilities[entry["name"]])
                for field in ("name", "description"):
                    check_text((key, field), entry[field], localized[field])
                text, label = entry["description"], localized["description"]
                self.assertNotEqual(text, label)
                self.assertEqual(list(issues(text, label)), [])
                for (pack, name), (_, caption) in zip(links.findall(text), links.findall(label), strict=True):
                    titles = effects if pack == "feat-effects" else abilities
                    self.assertEqual(caption, titles[name])

    def test_familiar_patron_titles(self):
        # Nazwy zgadzają się z kartą chowańca. W 8.7.2 same opisy
        # mogą być inne, np. u patrona The Resentment.
        source, translated = [
            read(ROOT / "lang" / locale / "compendium/pf2e.classfeatures.json")["entries"]
            for locale in ("en", "pl")
        ]
        abilities = read(ROOT / "glossary.json")["Zdolności Chowańca"]
        headings = re.compile(r"<strong>(Familiar of [^<]+)</strong>")
        for key, entry in source.items():
            for name in headings.findall(entry.get("description", "")):
                with self.subTest(patron=key):
                    self.assertIn(f"<strong>{abilities[name]}</strong>", translated[key]["description"])

    def test_equipment(self):
        source, translated = catalog_pair("equipment-srd")
        self.assertEqual(source["mapping"], translated["mapping"])
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        items = read(ROOT / "glossary.json")["Ekwipunek"]
        embedded = re.compile(r"<p>@Embed\[Compendium\.pf2e\.classfeatures\.Item\.\w+ inline\]</p>")
        for key, entry in source["entries"].items():
            with self.subTest(item=key):
                localized = translated["entries"][key]
                self.assertEqual(localized["name"], items[entry["name"]])
                fields = dict(leaves(localized))
                for path, text in leaves(entry):
                    label = fields[path]
                    check_text((key, *path), text, label)
                    if path == ("description",) and embedded.fullmatch(text):
                        # Tekst wstawia Foundry z przetłumaczonej zdolności klasowej.
                        self.assertEqual(label, text)
                    elif path[0] in ("description", "gmNote"):
                        self.assertNotEqual(text, label)
                        self.assertEqual(list(issues(text, label)), [])
                    elif path[0] == "rules" and text == label:
                        self.assertRegex(text, r"^<b>@Localize\[[\w.]+\]</b> @Localize\[[\w.]+\]$")

    def test_mindrender_baton(self):
        items = read(ROOT / "lang/pl/compendium/pf2e.equipment-srd.json")["entries"]
        baton = items["Mindrender Baton"]["description"]
        self.assertIn("@Check[diplomacy|dc:32|", baton)
        self.assertIn("@Check[intimidation|dc:31|", baton)
        self.assertIn("ST efektu wynoszącemu 31", baton)

    def test_equipment_errata(self):
        items = read(ROOT / "lang/pl/compendium/pf2e.equipment-srd.json")["entries"]
        rod = items["Rod of Transdimensional Disruption"]["description"]
        rolls = re.findall(r"\[\[/r 1d20\+(\d+) #Przeciwdziałanie\]\]\{\+(\d+)\}", rod)
        self.assertEqual(rolls, [("34", "34"), ("32", "32"), ("30", "30")] * 2)
        pact = items["Pact of the Agonized Destroyer"]["description"]
        self.assertIn("<strong>Krytyczna Porażka</strong> Efekt nie działa na cel.", pact)
        self.assertNotIn("smolista maź", items["Slime Ducts (Cave Blight)"]["description"])
        self.assertNotIn("ostrogi", items["Sun Herald's Stylus"]["description"])
        whip = items["Vine Whip"]["description"]
        self.assertNotIn("kłute", whip)
        self.assertIn("mandragory zadaje obrażenia cięte", whip)
        self.assertIn("do +2 łączny modyfikator wynosi +24", whip)

    def test_hide_context(self):
        packs = ROOT / "lang/pl/compendium"
        equipment = read(packs / "pf2e.equipment-srd.json")["entries"]
        actions = read(packs / "pf2e.actionspf2e.json")["entries"]
        armor = equipment["Hide Armor"]["name"]
        self.assertEqual(armor, "Pancerz Skórzany")
        self.assertEqual(equipment["Leather Armor"]["name"], "Skórznia")
        self.assertEqual(equipment["Hide Shield"]["name"], "Skórzana Tarcza")
        self.assertEqual(actions["Hide"]["name"], "Ukrywanie")
        self.assertIn("[[/act hide]]", actions["Hide"]["description"])
        eye = equipment["Ixamè's Eye"]["description"]
        self.assertIn("przysłonięcie", eye)
        self.assertNotIn("osłon", eye)
        for action in ("Hide", "Sneak"):
            self.assertIn("{" + actions[action]["name"] + "}", eye)
        for pack, actors in {
            "pathfinder-bestiary-2": ["Wood Giant"],
            "pfs-season-2-bestiary": [
                "Scorched Earth Orc (Clipper) (7-8)",
                "Scorched Earth Orc (Sharpshooter) (5-6)",
                "Scorched Earth Orc (Sharpshooter) (7-8)",
            ],
        }.items():
            entries = read(packs / f"pf2e.{pack}.json")["entries"]
            for actor in actors:
                with self.subTest(actor=actor):
                    self.assertEqual(entries[actor]["items"]["Hide"]["name"], armor)

    def test_equipment_base_names(self):
        source, translated = [
            read(ROOT / "lang" / locale / f"{locale}.json")["PF2E"]
            for locale in ("en", "pl")
        ]
        items = read(ROOT / "glossary.json")["Ekwipunek"]
        for kind in ("Weapon", "Armor", "Shield", "Ammo"):
            en, pl = [(ui if kind == "Weapon" else ui["Item"])[kind]["Base"]
                      for ui in (source, translated)]
            for key, name in en.items():
                # Część nazw w menu dotyczy kategorii bez własnej karty przedmiotu.
                if name in items:
                    with self.subTest(kind=kind, item=key):
                        self.assertEqual(pl[key], items[name])

    def test_equipment_weapon_groups(self):
        source, translated = [
            read(ROOT / "lang" / locale / "compendium/pf2e.equipment-srd.json")["entries"]["Grievous"]
            for locale in ("en", "pl")
        ]
        interface = read(ROOT / "lang/pl/pl.json")["PF2E"]
        headings = re.compile(r"<strong>([^<]+)</strong>")
        groups = headings.findall(source["description"])
        self.assertTrue(groups)
        self.assertEqual(headings.findall(translated["description"]),
                         [interface["WeaponGroup" + group] for group in groups])

    def test_equipment_effects(self):
        source, translated = catalog_pair("equipment-effects")
        self.assertEqual(source["mapping"], translated["mapping"])
        self.assertEqual(list(dict(leaves(source))), list(dict(leaves(translated))))
        glossary = read(ROOT / "glossary.json")
        effects = glossary["Efekty Ekwipunku"]
        items = glossary["Ekwipunek"]
        item_link = re.compile(r"@UUID\[Compendium\.pf2e\.equipment-srd\.Item\.[^\]]+\]\{([^}]+)\}")
        for key, entry in source["entries"].items():
            with self.subTest(effect=key):
                localized = translated["entries"][key]
                self.assertEqual(localized["name"], effects[entry["name"]])
                fields = dict(leaves(localized))
                for path, text in leaves(entry):
                    label = fields[path]
                    self.assertNotEqual(text, label, path)
                    if path == ("description",):
                        # W 8.7.2 opis efektu powtarza premię do ataku. Przedmiot i reguła
                        # fury-cocktail-moderate-skeptic dają +2 do obrony przed magią.
                        if key == "Effect: Fury Cocktail (Moderate)":
                            self.assertIn("+3 do rzutów na atak wręcz", label)
                            self.assertIn("<strong>Sceptyczny</strong> Zyskujesz premię z przedmiotu +2", label)
                        # W 8.7.2 opis efektu podaje 10, ale przedmiot i reguła
                        # ActiveEffectLike dodają do system.attributes.reach.base 15 stóp.
                        if key == "Effect: Bendy-Arm Mutagen (Major)":
                            self.assertIn("zasięg wręcz zwiększa się o 15 stóp", label)
                        self.assertEqual(list(issues(text, label)), [])
                        header = text.partition("</p>")[0]
                        title = label.partition("</p>")[0]
                        self.assertEqual(header.startswith("<p>Granted by "), title.startswith("<p>Źródło efektu: "))
                        if header.startswith("<p>Granted by "):
                            for name, caption in zip(item_link.findall(header), item_link.findall(title), strict=True):
                                if name in items:
                                    self.assertEqual(caption, items[name])
                    check_text((key, *path), text, label)

    def test_equipment_links_to_effects(self):
        source, translated = [
            read(ROOT / "lang" / locale / "compendium/pf2e.equipment-srd.json")["entries"]
            for locale in ("en", "pl")
        ]
        effects = read(ROOT / "glossary.json")["Efekty Ekwipunku"]
        link = re.compile(r"@UUID\[(Compendium\.pf2e\.equipment-effects\.Item\.[^\]]+)\](?:\{([^}]+)\})?")
        for key, entry in source.items():
            original = link.findall(entry.get("description", ""))
            localized = link.findall(translated[key].get("description", ""))
            expected = [(uid, effects[name] if name else "") for uid, name in original]
            self.assertEqual(expected, localized, key)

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
                    if key == "Shoanti Animism" and title in {"Edicts", "Anathema"}:
                        self.assertEqual(text.strip(), "")
                        self.assertEqual(body.strip(), "nie określono")
                        continue
                    self.assertEqual(bool(text.strip()), bool(body.strip()), title)
                    check_text((key, title), text, body)

        deities = translated["entries"]
        self.assertIn("naturalnym biegiem rzeczy.</p>", deities["Zibik"]["description"])
        self.assertIn("<strong>Obszary zainteresowania</strong> pokuta, skrucha, cierpienie</p>",
                      deities["Neshen"]["description"])
        self.assertIn("<strong>Tytuł</strong> Ojciec Węży</p>", deities["Yig"]["description"])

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
        source, translated = catalog_pair("adventure-specific-actions")
        snipers = translated["entries"]["Post Snipers"]["description"]
        self.assertEqual(snipers.count("Łowcy z Narlmarch"), 2)
        tiers = translated["entries"]["Shortcut Through the Wastes"]["description"]
        self.assertEqual(re.findall(r"<th>Poziomy ([^<]+)</th>", tiers), ["5–6", "7–8"])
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

    def test_roll_labels(self):
        for source, translated in [
            ("[[/r 1d20+28 #Counteract]]", "[[/r 1d20+28 #Przeciwdziałanie]]"),
            ("[[/r {1d20+9}#Counteract Check]]", "[[/r {1d20+9}#Test przeciwdziałania]]"),
            ("[[/gmr 1d4 #Recharge Breath Weapon]]", "[[/gmr 1d4 #Odnowienie zionięcia]]"),
            ("[[/br 1d6 #Stage 2]]{days}", "[[/br 1d6 #Etap 2]]{dni}"),
        ]:
            with self.subTest(roll=source):
                check_text(("roll",), source, translated)
                self.assertEqual(list(issues(source, translated)), [])
        roll = "[[/r 1d20+28 #Counteract]]"
        for altered in ["[[/r 1d20+29 #Przeciwdziałanie]]", "[[/r 1d20+28 #]]",
                        "[[/r 1d20+28 #Przeciwdziałanie]", "[[/br 1d20+28 #Przeciwdziałanie]]",
                        "[[/r 1d20+28 #Etap 2]]", "[[/r 1d20+28]]",
                        "[[/r 1d20+28 #Przeciwdziałanie]]]"]:
            with self.subTest(altered=altered):
                self.assertTrue(list(issues(roll, altered)))
                with self.assertRaises(ValueError):
                    check_text(("roll",), roll, altered)

    def test_reviewed_brackets_and_roll_labels(self):
        ui_sources = {target: source for source, target in UI_FILES.items()}

        def labels(text):
            return [match["label"].strip() for token in TOKEN.findall(text)
                    if (match := ROLL_LABEL.fullmatch(token))]

        for name in sorted(REVIEWED):
            folder = "" if name in ui_sources else "compendium"
            source = read_reference(ROOT / "lang/en" / folder / ui_sources.get(name, name))
            translated = dict(leaves(read(ROOT / "lang/pl" / folder / name)))
            for path, text in leaves(source):
                label = translated[path]
                if "[" not in text and "[" not in label and "]" not in text and "]" not in label:
                    continue
                with self.subTest(file=name, field=path):
                    self.assertEqual(square_brackets(source_for_comparison(text)), square_brackets(label))
                    if "#" in text and "[[" in text:
                        check_text(path, text, label)
                        for en, pl in zip(labels(text), labels(label), strict=True):
                            self.assertNotEqual(en, pl)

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
