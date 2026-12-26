"""Wzorce do kontroli polskich poprawek względem eksportu PF2e 8.7.2 i dodatków.

Kluczem jest kompendium i pełna ścieżka w entries. Ten sam angielski
opis na innej karcie nadal podlega zwykłej kontroli. Zmiany dotyczą tylko
wzorca w pamięci, bez zapisu w plikach EN ani kopiowania kodu z tłumaczenia.
"""

from functools import reduce
from operator import getitem


def class_feature(level, old, new):
    # Identyczny @Embed może być poprawny na wcześniejszym poziomie.
    prefix = f"Level {level}</span></h2><p>@Embed[Compendium.pf2e.classfeatures.Item."
    return prefix + old, prefix + new


EDITS = {
    "pf2e.equipment-srd": {
        ("Blindpepper Tube", "description"): [
            ("inflicts:ddazzled]", "inflicts:dazzled]"),
        ],
        ("Monolith Mantle (Greater)", "description"): [
            ("fly 50 feet (when rotor is active)", "fly 40 feet (when rotor is active)"),
        ],
        ("Rod of Transdimensional Disruption", "description"): [
            ("[[/r 1d20+32 #Counteract]]{+30}", "[[/r 1d20+30 #Counteract]]{+30}"),
            ("[[/r 1d20+34 #Counteract]]{+32}", "[[/r 1d20+32 #Counteract]]{+32}"),
            ("[[/r 1d20+34 #Counteract]]{+30}", "[[/r 1d20+30 #Counteract]]{+30}"),
        ],
        ("Vine Whip", "description"): [
            ("(normally +24 total)", "(+24 total with a +2 potency rune)"),
        ],
    },
    "pf2e.equipment-effects": {
        ("Effect: Fury Cocktail (Moderate)", "description"): [
            ("<strong>Skeptical</strong> +3 item bonus to saves against magic",
             "<strong>Skeptical</strong> +2 item bonus to saves against magic"),
        ],
        ("Effect: Bendy-Arm Mutagen (Major)", "description"): [
            ("increase your reach by 10 feet", "increase your reach by 15 feet"),
        ],
    },
    "pf2e.spell-effects": {
        ("Spell Effect: Reinforce Eidolon", "description"): [
            ("half the spell's rank.</p>", "half the spell's rank (minimum 1).</p>"),
        ],
    },
    "pf2e.paizo-pregens": {
        ("Booker Kaar", "items", "Titan Wrestler", "description"): [
            ("{Grapple}, ", "{Grapple}, @UUID[Compendium.pf2e.actionspf2e.Item.lOE4yjUnETTdaf2T]{Reposition}, "),
        ],
    },
    "pf2e.journals": {
        ("Archetypes", "pages", "Jalmeri Heavenseeker", "text"): [
            ("{Qi Spells} or @UUID[Compendium.pf2e.feats-srd.Item.yA9tsWT9uzL2REnw]{Qi Spells}", "{Qi Spells}"),
        ],
        ("Classes", "pages", "Summoner", "text"): [
            class_feature(11, "dZNAXTQovlWVvAyX", "q1Y12Pg2gQg2FJPR"),
        ],
        ("Classes", "pages", "Witch", "text"): [
            class_feature(17, "9EqIasqfI8YIM3Pt", "FuVO8ksHI1B5ozVI"),
        ],
        ("Classes", "pages", "Inventor", "text"): [
            class_feature(11, "JQAujUXjczVnYDEI", "VSbNezLoWtWRDok7"),
        ],
        ("Classes", "pages", "Thaumaturge", "text"): [
            class_feature(7, "JQAujUXjczVnYDEI", "cF7GqQQvQbnUVf5o"),
        ],
        ("GM Screen", "pages", "Weather Effects", "text"): [
            ("–80ºF or colder", "–62°C or colder"),
            ("–79ºF to –20ºF", "–61°C to –29°C"),
            ("–21ºF to 12ºF", "–28°C to –11°C"),
            ("13ºF to 32ºF", "–10°C to 0°C"),
            ("33ºF to 94ºF", "1°C to 34°C"),
            ("95ºF* to 104ºF*", "35°C* to 40°C*"),
            ("105ºF* to 114ºF", "41°C* to 45°C"),
            ("115ºF to 139ºF", "46°C to 59°C"),
            ("140ºF or warmer", "60°C or warmer"),
            ("down by 15º in areas", "down by about 8°C in areas"),
        ],
    },
    "pf2e.spells-srd": {
        ("Scouring Pulse", "description"): [
            ("ternary(gte(@item.level,5),1,2)", "ternary(gte(@item.level,8),2,1)"),
        ],
    },
    "pf2e.vehicles": {
        ("Titanic Stomper", "pilotingCheck"): [
            ("Driving Lore (DC 34) or Crafting", "Driving Lore (DC 34) or Crafting (DC 36)"),
        ],
    },
    "pf2e.feats-srd": {
        ("Pet", "description"): [
            ("bestiary-family-ability-glossary.Item.ICnpftxZEilrYjn0", "familiar-abilities.Item.uy15sDBuYNK48N3v"),
        ],
    },
    "pf2e.abomination-vaults-bestiary": {
        ("Blast Tumbler", "items", "Force Blast", "description"): [
            ("must succeed a @Check[fortitude|dc:29|basic|options:area-effect] saving throw or take @Damage[8d12[force]|options:area-damage] damage.",
             "take @Damage[8d12[force]|options:area-damage] damage (@Check[fortitude|dc:29|basic|options:area-effect])."),
        ],
        ("Seugathi Reality Warper", "items", "Hallucination", "description"): [
            ("<p><strong>Critical Success</strong> The creature is unaffected.</p>\n<hr />\n", ""),
        ],
    },
    "pf2e.agents-of-edgewatch-bestiary": {
        ("Barrel Launcher", "items", "Wind-Up", "description"): [
            ("dc=33]]{DC 31 Thievery}", "dc=33]]{DC 33 Thievery}"),
        ],
    },
    "pf2e.bastion-of-blasphemies-bestiary": {
        ("Voldrak", "items", "Frightful Presence", "description"): [
            ("will|dc:|", "will|dc:36|"),
        ],
    },
    "pf2e.battlecry-bestiary": {
        ("Dezullon Thicket", "items", "Troop Defenses", "description"): [
            ("180 (4 segments)", "270 (4 segments)"),
        ],
        ("Skeleton Mob", "items", "Troop Defenses", "description"): [
            ("240 (4 segments)", "90 (4 segments)"),
            ("160 (3 segments), 80 (2 segments)", "60 (3 segments), 30 (2 segments)"),
        ],
        ("Skeleton Mob", "hpDetails"): [
            ("160 (3 segments), 80 (2 segments)", "60 (3 segments), 30 (2 segments)"),
        ],
        ("Monk Cadre", "items", "Coordinated Maneuvers", "description"): [
            ("or [[/act reposition]]", "or [[/act trip]]"),
        ],
    },
    "pf2e.blood-lords-bestiary": {
        ("Urbulinex", "items", "Consume Soul", "description"): [
            ("fortitude|dc:44", "fortitude|dc:39"),
        ],
    },
    "pf2e.curtain-call-bestiary": {
        ("Arshean Warden", "publicNotes"): [
            ("deities.Item.9EKyWmjLUu42evxC]{Nethys}", "deities.Item.KDFujU3Yug6AwCOz]{Arshea}"),
        ],
        ("Risen Nemesis", "items", "Undo Destruction", "description"): [
            ("4d10[bludgeoning],4d10[piercing],4d10[slashing]", "4d10[bludgeoning],2d10[piercing],2d10[slashing]"),
        ],
        ("The Final Herald", "items", "Malicious Shadow", "description"): [
            ("1d10 plus your spellcasting attribute modifier.", "2d10."),
        ],
    },
    "pf2e.extinction-curse-bestiary": {
        ("Xulgath Bomber", "items", "Concentrated Xulgath Bile (Infused)", "description"): [
            ("{Sickened 2} (1 round)</p>\n<p><strong>Stage 2</strong>",
             "{Sickened 2} (1 round)</p>\n<p><strong>Stage 3</strong>"),
        ],
    },
    "pf2e.feybound-bestiary": {
        ("Gremlin Swarm", "items", "Grem-a-pult", "description"): [
            ("@Damage[1d4[healing]|options:area-damage]", "[[/r 1d4 #Hit Points lost]]{1d4}"),
        ],
    },
    "pf2e.hells-destiny-bestiary": {
        ("Torment Binder", "items", "Spirit Pitch", "description"): [
            ("</span></p>", "</span> @Damage[3d6[spirit],2d6[persistent,spirit]] damage.</p>"),
        ],
    },
    "pf2e.pathfinder-npc-core": {
        ("Spirit Binder", "items", "Spirit Pitch", "description"): [
            ("</span></p>", "</span> @Damage[3d6[spirit],2d6[persistent,spirit]] damage.</p>"),
        ],
    },
    "pf2e.gatewalkers-bestiary": {
        ("Kitari Lambossa", "items", "Dual Disarm", "description"): [
            ("one with their rapier", "one with their scimitar"),
        ],
    },
    "pf2e.kingmaker-bestiary": {
        ("Rezatha", "items", "Swallow Whole", "description"): [
            ("2d10+10 bludgeoning damage", "2d10+8 bludgeoning damage"),
        ],
        ("Niodrhast", "items", "Swallow Whole", "description"): [
            ("2d12 acid damage", "3d12 acid damage"),
        ],
    },
    "pf2e.pathfinder-bestiary-3": {
        ("Duende", "items", "Fool's Gold", "description"): [
            ("@Check[crafting|dc:18]", "@Check[crafting|dc:20]"),
        ],
    },
    "pf2e.pathfinder-monster-core": {
        ("Brimorak", "items", "Demonic Pact", "description"): [
            ("by 1 for each option.", "by 2 for each option."),
        ],
    },
    "pf2e.pfs-season-1-bestiary": {
        ("Frog Swarm", "publicNotes"): [
            ("Swarms of centipedes", "Swarms of frogs"),
        ],
    },
    "pf2e.pfs-season-4-bestiary": {
        ("Darkened Shadow Cannon", "items", "Cannon Blast", "description"): [
            ("<p>to creatures", "<p>@Damage[(2d8+5)[bludgeoning]] damage to creatures"),
        ],
    },
    "pf2e.pfs-season-7-bestiary": {
        ("Torn Trio", "items", "Tear Asunder", "description"): [
            ("maximum 15d6)", "maximum 15d6+6)"),
        ],
    },
    "pf2e.revenge-of-the-runelords-bestiary": {
        ("Belimarius", "allSavesBonus"): [
            ("disease; R", "disease; Resistances mental 20, persistent damage 3"),
        ],
    },
    "pf2e.rusthenge-bestiary": {
        ("Clockwork Belimarius", "items", "fH4zN6EufktPqbW4", "description"): [
            ("last 1st-rank", "last 2nd-rank"),
            ("cast a 1st-rank spell", "cast a 2nd-rank spell"),
        ],
    },
    "pf2e.strength-of-thousands-bestiary": {
        ("Worknesh", "items", "Battle Cry", "description"): [
            ("bestiary-effects.Item.TjRZbd52qWPjTbNT", "bestiary-effects.Item.Yqq4AkZ9lrm4CcID"),
        ],
    },
    "pf2e.the-dead-gods-hand-bestiary": {
        ("Infested Pit", "disable"): [
            ("[@Check[reflex|dc:20|basic] save]", "@Check[reflex|dc:20|basic]"),
        ],
    },
    "pf2e.troubles-in-grayce-bestiary": {
        ("Grasping Gems", "routine"): [
            ("1d20+4#Athletics", "1d20+14#Athletics"),
        ],
    },
    "pf2e.quest-for-the-frozen-flame-bestiary": {
        ("Graylok Gatebreaker", "items", "Shield Block", "description"): [
            ("[reaction]", "@Localize[PF2E.NPC.Abilities.Glossary.ShieldBlock]"),
        ],
        ("Ivarsa", "items", "Attack of Opportunity", "description"): [
            ("[reaction]", "@Localize[PF2E.NPC.Abilities.Glossary.AttackOfOpportunity]"),
        ],
        ("Metuak", "items", "Attack of Opportunity", "description"): [
            ("[reaction]", "@Localize[PF2E.NPC.Abilities.Glossary.AttackOfOpportunity]"),
        ],
    },
    "pf2e.adventure-specific-actions": {
        ("Shortcut Through the Wastes", "description"): [
            ("Tier 1-2", "Tier 5-6"),
            ("Tier 3-4", "Tier 7-8"),
        ],
    },
    "pf2e.feat-effects": {
        ("Effect: Swift Support", "description"): [
            ("feat-effects.Item.nplVDMxYDqdMC32k", "feats-srd.Item.3MVDp4uEQpY3LEfF"),
        ],
        ("Stance: Stoked Flame Stance", "description"): [
            ("feat-effects.Item.rp1YauUSULuqW8rs", "feats-srd.Item.GuEdTz1VMEptQnOd"),
        ],
        ("Effect: Energize Wings", "description"): [
            ("30 feet", "25 feet"),
        ],
        ("Effect: Juvenile Flight", "description"): [
            ("You gain a fly Speed equal to your land Speed while your wings are unfurled.",
             "Granted by @UUID[Compendium.pf2e.feats-srd.Item.pe6cHJzzMm5Tr25G]{Juvenile Flight}"),
            ("you gain a +10-foot status bonus to your fly Speed with Juvenile Flight.",
             "your fly Speed increases to 25 feet."),
        ],
        ("Effect: Living Fortification", "description"): [
            ("until the start of your next turn.", "until the end of your first turn, or +2 with a parry weapon."),
        ],
    },
}


# Companion Compendia 7.8. Karta kreta używa tego samego odsyłacza poprawnie.
ADDON_EDITS = {
    "pf2e-animal-companions.AC-effects": {
        ("Effect: Mongoose Support Benefit", "description"): [
            ("@UUID[Compendium.pf2e-animal-companions.AC-Support.Item.vvuB2kEzRYSs4IpH]",
             "@UUID[Compendium.pf2e-animal-companions.AC-Support.Item.D8uiA6qJN2NfxDjx]"),
        ],
    },
}


# Wzorce kontrolne dla pól nieobecnych w eksporcie. Kolejność pól jest
# istotna dla kontroli katalogów. Pełny wpis z przyszłego wydania ma pierwszeństwo.
SUPPLEMENTS = {
    "pf2e.vehicles": [
        ("Medical Wagon", "passengers", "pilotingCheck",
         "Driving Lore (DC 23) or Nature (DC 25–33, depending on the pulling creature)"),
    ],
    "pf2e.feat-effects": [
        ("Effect: Mineral Deposits", "name", "description",
         "<p>Granted by @UUID[Compendium.pf2e.feats-srd.Item.BSrYYphRONIkM19m]{Mineral Deposits}</p>\n"
         "<p>Select an unarmed attack and a metal. At level 17 you can also select adamantine.</p>"),
        ("Effect: Titan's Stature", "name", "description",
         "<p>Granted by @UUID[Compendium.pf2e.feats-srd.Item.nI67dTzKYg5kKMsd]{Titan's Stature}</p>\n"
         "<p>Become Huge. If previously Medium or smaller, increase your reach by 10 feet.</p>"),
    ],
}


# Tylko te pola PL uzupełniają tekstowy eksport Babele o mechanikę.
# Wartości źródłowe i docelowe są w kartach w lang/pl/compendium.
RULE_CHANGES = {
    "pf2e.spell-effects": ("Spell Effect: Reinforce Eidolon", "Spell Effect: Snake Fangs",
                           "Spell Effect: Uplifting Overture"),
    "pf2e.feat-effects": ("Effect: Rampaging Form", "Effect: Energize Wings", "Effect: Juvenile Flight"),
    "pf2e.bestiary-effects": ("Effect: Lantern of Hope", "Effect: Lantern of Hope (Gestalt)"),
    "pf2e.kingmaker-features": ("Free and Fair",),
}
VALUE_CHANGES = {
    "pf2e.rollable-tables": ("formula", "formula", (
        ("4th-Level Consumables Items",), ("4th-Level Permanent Items",))),
    "pf2e.curtain-call-bestiary": ("damage", "system.damage.0", (
        ("The Final Herald", "items", "Malicious Shadow"),)),
    "pf2e.quest-for-the-frozen-flame-bestiary": ("actionType", "system.actionType.value", (
        ("Graylok Gatebreaker", "items", "Shield Block"),
        ("Ivarsa", "items", "Attack of Opportunity"),
        ("Metuak", "items", "Attack of Opportunity"))),
}


def _valid_change(field, change):
    if not isinstance(change, dict) or change.keys() != {"from", "to"}:
        return False
    before, after = change["from"], change["to"]
    if field in {"formula", "actionType"}:
        return all(isinstance(s, str) and s.strip() for s in (before, after))
    if not isinstance(before, dict) or not before:
        return False
    if field == "changes" and not before.get("key"):
        return False
    if after is None:
        return field == "changes"
    return isinstance(after, dict) and bool(after) and after.keys() <= before.keys()


def take_automation(pack, catalog, *, required=True):
    """Oddziel zatwierdzone pola techniczne od tekstów przed porównaniem z EN."""
    mapping = catalog.get("mapping", {})
    if pack in RULE_CHANGES:
        if mapping.get("rules", {}).get("converter") != "pf2eRules":
            if not required:
                return {}
            raise ValueError(f"{pack}: brak mapowania pf2eRules")
        mapping["rules"]["converter"] = "pf2eText"
        paths = [(name, "rules", "changes") for name in RULE_CHANGES[pack]]
    elif pack in VALUE_CHANGES:
        field, target, cards = VALUE_CHANGES[pack]
        fields = mapping if field == "formula" else mapping.get("items", {}).get("mapping", {})
        if not required and field not in fields:
            return {}
        if fields.pop(field, None) != {"path": target, "converter": "pf2eValue"}:
            raise ValueError(f"{pack}: niezgodne mapowanie {field}")
        if not mapping:
            del catalog["mapping"]
        paths = [(*card, field) for card in cards]
    else:
        return {}

    result = {}
    for path in paths:
        try:
            parent = reduce(getitem, path[:-1], catalog["entries"])
            value = parent.pop(path[-1])
        except KeyError as exc:
            raise ValueError(f"{pack}: brak pola {'/'.join(path)}") from exc
        field = path[-1]
        if field == "changes" and not parent:
            del catalog["entries"][path[0]]["rules"]
        changes = value if field == "changes" else [value]
        if not isinstance(changes, list) or not changes or not all(_valid_change(field, c) for c in changes):
            raise ValueError(f"{pack}: nieprawidłowa zmiana {'/'.join(path)}")
        result[path] = value
    return result


def restore_automation(pack, catalog, changes):
    """Przenieś mechanikę z poprzedniego PL bez tłumaczenia parametrów."""
    if not changes:
        return catalog
    if pack in RULE_CHANGES:
        catalog["mapping"]["rules"]["converter"] = "pf2eRules"
    else:
        field, target, _ = VALUE_CHANGES[pack]
        if field == "formula":
            catalog = {"label": catalog["label"], "mapping": {}, **catalog}
            fields = catalog["mapping"]
        else:
            fields = catalog["mapping"]["items"]["mapping"]
        fields[field] = {"path": target, "converter": "pf2eValue"}
    for path, value in changes.items():
        card = catalog["entries"]
        for key in path[:-1]:
            if key == "rules":
                card.setdefault(key, {})
            if key not in card:
                raise ValueError(f"{pack}: sprawdź zmianę po aktualizacji {'/'.join(path)}")
            card = card[key]
        card[path[-1]] = value
        if path[-1] == "formula":
            card["results"] = card.pop("results")
    return catalog


def supplement(pack, data):
    """Odtwórz pola pominięte w eksporcie podczas porównywania i migracji."""
    entries = data.get("entries", {})
    for key, previous, field, reference in SUPPLEMENTS.get(pack, ()):
        entry = entries.get(key, {})
        if previous in entry and field not in entry:
            fields = list(entry.items())
            fields.insert(list(entry).index(previous) + 1, (field, reference))
            entries[key] = dict(fields)
    return data


def corrections(pack, data):
    """Zwróć tylko zmienione wzorce. Nowsze źródła mogą już zawierać poprawki."""
    result = {}
    entries = data.get("entries", {})
    edits = EDITS.get(pack) or ADDON_EDITS.get(pack, {})
    for path, replacements in edits.items():
        try:
            original = reduce(getitem, path, entries)
        except KeyError:
            continue
        text = original
        for before, after in replacements:
            if text.count(before) == 1 and (before not in after or after not in text):
                text = text.replace(before, after)
        if text != original:
            result[("entries", *path)] = text

    # Szał Amiri ma na poziomach 5 i 7 taki sam opis. Dotyczy tylko kart ikonicznych.
    if pack == "pf2e.iconics":
        newer = entries.get("Amiri (Level 5)", {}).get("items", {}).get("1wm3dtTWJobaNm53", {})
        for level, item in [(1, "rFqHBHBWCJ7SSzKu"), (3, "6B6UvFxKwDuxrK8Q")]:
            actor = f"Amiri (Level {level})"
            older = entries.get(actor, {}).get("items", {}).get(item, {})
            if (older.get("name") == newer.get("name") == "Rage"
                    and "You take a -1 penalty to AC." in older.get("description", "")
                    and "can't gain temporary Hit Points from using the Rage action" in newer.get("description", "")):
                result[("entries", actor, "items", item, "description")] = newer["description"]
    return result
