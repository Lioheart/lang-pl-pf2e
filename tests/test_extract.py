"""Regresje eksportu PF2e. Wszystkie dane testowe są lokalne."""

import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import pf2e


def response(payload, next_page=False):
    data = io.BytesIO(json.dumps(payload).encode())
    data.headers = {"Link": '<page2>; rel="next"'} if next_page else {}
    return data


def release(tag, **extra):
    return {"tag_name": tag, "prerelease": False, "draft": False,
            "assets": [{"name": "json-assets.zip"}], **extra}


class Releases(unittest.TestCase):
    @patch("pf2e._request")
    def test_selects_pf2e_across_pages(self, fetch):
        correct = release("pf2e-8.7.2")
        fetch.side_effect = [
            response([release("sf2e-1.7.2"), release("pf2e-anachronism-2.5.2"),
                      release("pf2e-9.0.0-beta.1"), release("pf2e-9.0.0", draft=True),
                      release("pf2e-8.8.0", prerelease=True), release("pf2e-8.7.3", assets=[])], True),
            response([correct, release("pf2e-8.7.1")]),
        ]
        self.assertEqual(pf2e.get_release(), correct)
        self.assertIn("page=2", fetch.call_args.args[0])

    @patch("pf2e._request")
    def test_pinned_or_missing(self, fetch):
        tag = "pf2e-8.7.2"
        fetch.side_effect = [response(release(tag)), response([release("sf2e-1.1.1")])]
        self.assertEqual(pf2e.get_release(tag)["tag_name"], tag)
        fetch.assert_called_once_with(f"{pf2e.RELEASES}/tags/{tag}")
        with self.assertRaises(ValueError):
            pf2e.get_release()
        with self.assertRaises(ValueError):
            pf2e.get_release("pf2e-anachronism-1.0.0")

    @patch("pf2e._request")
    def test_rejects_bad_checksum_and_different_version(self, fetch):
        asset = {"name": "system.json", "browser_download_url": "mock", "digest": "sha256:wrong"}
        info = release("pf2e-8.7.2", assets=[asset])
        payload = {"version": "8.7.1", "id": "pf2e"}
        fetch.side_effect = [response(payload), response(payload)]
        with self.assertRaisesRegex(ValueError, "suma kontrolna"):
            pf2e.get_manifest(info)
        del asset["digest"]
        with self.assertRaisesRegex(ValueError, "Manifest"):
            pf2e.get_manifest(info)


class Catalogs(unittest.TestCase):
    def test_granted_items_export_only_display_names(self):
        grants = {"dzt52": {"name": "Fangs", "uuid": "Compendium.pf2e.ancestryfeatures.Item.x",
                            "level": 1, "img": "icon.webp"}}
        for kind in ("ancestry", "background", "class", "kit"):
            with self.subTest(kind=kind):
                doc = {"type": kind, "name": "Test", "system": {"items": grants}}
                catalog = pf2e.build_pack([doc], "Items")
                if kind == "kit":
                    self.assertNotIn("grantedItems", catalog["entries"]["Test"])
                    continue
                self.assertEqual(catalog["entries"]["Test"]["grantedItems"], {"dzt52": "Fangs"})
                self.assertEqual(catalog["mapping"]["grantedItems"], {
                    "path": "system.items", "converter": "structured", "cardinality": "many",
                    "container": "keyed", "valuePath": "name",
                })

    def test_spells_preserve_automation(self):
        for cost in ("1", "free", "1 or 2", "2 or 3", "1 to 3", "Reaction", "2 rounds", "2 to 2 rounds"):
            with self.subTest(cost=cost):
                spell = {"type": "spell", "name": "Test", "system": {
                    "time": {"value": cost}, "range": {"value": "Touch"},
                    "duration": {"value": "1 minute", "sustained": True},
                    "heightening": {"levels": {"3": {"range": {"value": "30 feet"},
                                                       "target": {"value": "three allies"}}}},
                    "overlays": {"alt": {"name": "Other", "system": {"time": {"value": cost}}}},
                }}
                entry = pf2e.build_pack([spell], "Spells")["entries"]["Test"]
                self.assertEqual(entry, {"name": "Test", "duration": "1 minute",
                                         "heightening": {"3": {"target": "three allies"}},
                                         "spellVariants": {"alt": {"name": "Other"}}})

    def test_nested_text_without_flags_or_rules_logic(self):
        doc = {"name": "Test", "system": {
            "description": {"value": "<p>@Localize[PF2E.Label]</p>"},
            "trainedSkills": {"lore": ["Mining Lore"]}, "overrides": ["slowed"],
            "prerequisites": {"value": [{"value": "Expert", "predicate": ["foo"]}]},
            "rules": [{"label": "PF2E.Label"}, {"text": "Note", "label": "Name",
                      "choices": [{"label": "SF2E.Thing"}, {"label": "Choice", "value": "key"}],
                      "overrides": {"strikes": {"x": {"label": "Strike", "value": 2}}}}],
        }}
        catalog = pf2e.build_pack([doc], "Backgrounds")
        self.assertEqual(catalog["entries"]["Test"], {
            "name": "Test", "trainedLore": ["Mining Lore"], "prerequisites": [{"value": "Expert"}],
            "rules": {"1": {"label": "Name", "text": "Note", "choices": {"1": {"label": "Choice"}},
                            "overrides": {"strikes": {"x": {"label": "Strike"}}}}},
        })
        self.assertEqual(catalog["mapping"]["trainedLore"]["path"], "system.trainedSkills.lore")

    def test_actor_source_fallback_and_repeated_names(self):
        actor = {"name": "Actor", "items": [
            {"_id": "a", "name": "One", "_stats": {"compendiumSource": "src"}},
            {"_id": "b", "name": "One", "system": {"description": {"value": "Custom"}}},
        ], "system": {"skills": {"athletics": {"special": [{"label": "first"}, {"label": "second"}]}}}}
        catalog = pf2e.build_pack([actor], "Actors", sources={"src": {"name": "One"}})
        entry = catalog["entries"]["Actor"]
        self.assertEqual(entry["items"], {"b": {"name": "One", "description": "Custom"}})
        self.assertEqual(entry["skills"]["athletics"]["special"]["1"]["label"], "second")
        self.assertEqual(catalog["mapping"]["items"]["converter"], "document")

    def test_journal_tables_and_macros(self):
        pages = [{"_id": "p1", "name": "Page", "text": {"content": "Text"}}, {"_id": "p2", "name": "Page"}]
        journal = pf2e.build_pack([{"name": "Journal", "pages": pages}], "Journals")
        self.assertEqual(set(journal["entries"]["Journal"]["pages"]), {"p1", "p2"})
        table = {"name": "Table", "results": [{"range": [1, 4], "name": "One", "description": "Text"}]}
        catalog = pf2e.build_pack([table], "Tables")
        self.assertEqual(catalog["entries"]["Table"]["results"]["1-4"], {"name": "One", "description": "Text"})
        macro = pf2e.build_pack([{"name": "Macro", "command": "code()"}], "Macros")
        self.assertEqual(macro["entries"]["Macro"], {"name": "Macro"})


class OfflineExport(unittest.TestCase):
    def test_manifest_controls_files_and_names(self):
        manifest = {
            "id": "pf2e", "version": "8.7.2",
            "languages": [{"lang": "en", "path": f"lang/{name}"} for name in
                          ("en.json", "action-en.json", "re-en.json", "kingmaker-en.json")],
            "packs": [{"name": "spells-srd", "label": "Spells", "path": "packs/spells", "type": "Item"}],
            "packFolders": [{"name": "Main", "folders": [{"name": "Child"}]}],
        }
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            out = path / "en"
            with zipfile.ZipFile(path / "assets.zip", "w") as archive:
                archive.writestr("lang/en.json", '{"PF2E":{"Background":"Background","N":{"one":"a","other":"b"}}}')
                archive.writestr("lang/action-en.json", '{"PF2E":{"Actions":{"A":"Action"}}}')
                archive.writestr("lang/re-en.json", '{"PF2E":{"Background":{"Favored":"X"}}}')
                archive.writestr("lang/kingmaker-en.json", '{"PF2E.Kingmaker":{"Y":"Z"}}')
                archive.writestr("lang/sf2e-overrides-en.json", '{"PF2E":{"N":null}}')
                archive.writestr("packs/spells.json", '[{"name":"Test","_stats":{"systemVersion":"8.7.2"}}]')
                archive.writestr("packs/spells_folders.json", '[{"name":"Folder"}]')
                archive.writestr("../module.json", "must not be extracted")
            self.assertEqual(pf2e.export(path / "assets.zip", manifest, out), 1)
            language = json.loads((out / "en.json").read_bytes())["PF2E"]
            self.assertEqual(language, {"Background": "Background", "N": {"one": "a", "other": "b"}})
            with zipfile.ZipFile(path / "assets.zip") as archive:
                for entry in manifest["languages"]:
                    name = entry["path"]
                    self.assertEqual((out / Path(name).name).read_bytes(), archive.read(name))
            self.assertFalse((out / "sf2e-overrides-en.json").exists())
            pack = json.loads((out / "compendium/pf2e.spells-srd.json").read_bytes())
            self.assertEqual(pack["folders"], {"Folder": "Folder"})
            folders = json.loads((out / "compendium/pf2e._packs-folders.json").read_bytes())
            self.assertEqual(folders["entries"], {"Main": "Main", "Child": "Child"})
            self.assertFalse((path / "module.json").exists())
            (out / "en.json").write_text("keep", encoding="utf-8")
            manifest["version"] = "8.7.1"
            with self.assertRaisesRegex(ValueError, "różnych wersji"):
                pf2e.export(path / "assets.zip", manifest, out)
            self.assertEqual((out / "en.json").read_text(encoding="utf-8"), "keep")


if __name__ == "__main__":
    unittest.main()
