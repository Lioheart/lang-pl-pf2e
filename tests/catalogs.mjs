// Test integracyjny. PF2E_JSON zawiera system.json i packs/ z json-assets.zip.
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { test } from "node:test";

const { BABELE_MODULE, FOUNDRY_APP, PF2E_JSON, ADDON_DOCUMENTS } = process.env;
const file = (base, relative) => pathToFileURL(resolve(base, relative)).href;
const read = async path => JSON.parse(await readFile(path, "utf8"));

test("Przetwarzanie dokumentów z wydania PF2e przez Babele", {
    skip: !BABELE_MODULE || !FOUNDRY_APP || !PF2E_JSON
}, async () => {
    const helpers = await import(file(FOUNDRY_APP, "common/utils/helpers.mjs"));
    const { default: Collection } = await import(file(FOUNDRY_APP, "common/utils/collection.mjs"));
    globalThis.foundry = { utils: { ...helpers, Collection } };
    globalThis.game = { system: { id: "pf2e" }, modules: new Map(), i18n: { lang: "pl" } };
    const { Babele } = await import(file(BABELE_MODULE, "script/core/babele.js"));
    const { MappedCompendium } = await import(file(BABELE_MODULE, "script/compendium/mapped-compendium.js"));
    const engine = Babele.create({ registerConfiguredDirectory: false });
    globalThis.Hooks = { once(name, fn) { if (name === "babele.init") fn(engine); }, callAll() {} };
    await import("../babele-register.js");
    const documentMappings = engine.documentMappings();
    const manifest = await read(resolve(PF2E_JSON, "system.json"));
    globalThis.CONST = await import(file(FOUNDRY_APP, "common/constants.mjs"));
    globalThis.CONFIG = {};  // Brak kolekcji świata w teście samych kompendiów.
    const inputs = manifest.packs.map(meta => ({ id: "pf2e." + meta.name, meta, root: "lang" }));
    if (ADDON_DOCUMENTS) {
        const raw = await readFile(ADDON_DOCUMENTS, "utf8");
        for (const line of raw.trim().split("\n")) inputs.push({ ...JSON.parse(line), root: "../lang-pl-addons-pf2e/translation_addons" });
    }
    game.packs = new Map(inputs.map(({ id, meta }) => [id, { documentName: meta.type }]));
    const groups = new Map();
    const failures = [];
    let count = 0;
    for (const { id, meta, root, docs: embedded } of inputs) {
        const catalog = await read(new URL(`../${root}/pl/compendium/${id}.json`, import.meta.url));
        const bestiary = root === "lang" && catalog.mapping?.publicNotes;
        const docs = embedded ?? await read(resolve(PF2E_JSON, meta.path + ".json"));
        const pack = new MappedCompendium({ ...meta, id }, catalog, { documentMappings, language: "pl" });
        const glossaryUI = id === "pf2e.bestiary-ability-glossary-srd"
            ? await read(new URL("../lang/pl/pl.json", import.meta.url)) : null;
        const familyUI = id === "pf2e.bestiary-family-ability-glossary"
            ? await read(new URL("../lang/pl/re-pl.json", import.meta.url)) : null;
        assert.equal(docs.length, Object.keys(catalog.entries).length, id);
        for (const doc of docs) {
            const entry = catalog.entries[doc._id] ?? catalog.entries[doc.name];
            assert.ok(entry, `${id}.${doc.name}`);
            const actual = pack.translate(doc);
            count++;
            const check = (key, value, expected) => {
                if (expected !== undefined && value !== expected) {
                    const error = id + "." + key;
                    groups.set(error, (groups.get(error) ?? 0) + 1);
                    if (failures.length < 10) failures.push([id, doc.name, key, String(value).slice(0, 40), String(expected).slice(0, 40)]);
                }
            };
            check("name", actual.name, entry.name);
            check("_id", actual._id, doc._id);
            check("type", actual.type, doc.type);
            check("command", actual.command, doc.command);
            for (const [field, path] of Object.entries(catalog.mapping ?? {})) {
                if (typeof path === "string") check(field, helpers.getProperty(actual, path), entry[field]);
            }
            if (bestiary && entry.skills) {
                for (const [path, value] of Object.entries(helpers.flattenObject(entry.skills))) {
                    check("skills." + path, helpers.getProperty(actual.system.skills, path), value);
                }
            }
            if (glossaryUI) {
                // Opisy z samym @Localize pochodzą z systemu i nie mają pola w katalogu Babele.
                const text = actual.system.description.value;
                assert.equal(text, entry.description ?? doc.system.description.value, doc.name);
                for (const [, key] of text.matchAll(/@Localize\[([^\]]+)\]/g)) {
                    assert.ok(helpers.getProperty(glossaryUI, key)?.trim(), doc.name + " – " + key);
                }
            }
            if (familyUI) {
                for (const { value } of doc.system.rules) {
                    if (typeof value === "string" && /^PF2E\.NPCAbility\..+\.Name$/.test(value)) {
                        assert.equal(helpers.getProperty(familyUI, value), entry.name.replace(/^\([^)]+\) /, ""), value);
                    }
                }
            }
            if (id === "pf2e.bestiary-effects" || familyUI) {
                // Po zastosowaniu tłumaczenia mogą się zmienić tylko pola tekstowe.
                const expected = structuredClone(doc.system);
                if (entry.description !== undefined) expected.description.value = entry.description;
                if (entry.gmNote !== undefined) expected.description.gm = entry.gmNote;
                if (entry.selfEffect) expected.selfEffect.name = entry.selfEffect;
                if (entry.badges) expected.badge.labels = entry.badges;
                for (const [path, value] of Object.entries(helpers.flattenObject(entry.rules ?? {}))) {
                    helpers.setProperty(expected.rules, path, value);
                }
                assert.deepEqual(actual.system, expected, doc.name);
            }
            if (id === "pf2e.spells-srd") {
                for (const field of ["heightening", "spellVariants"]) {
                    if (!entry[field]) continue;
                    const { path, mapping } = catalog.mapping[field];
                    const variants = helpers.getProperty(actual, path);
                    for (const [key, variant] of Object.entries(entry[field])) {
                        assert.ok(variants?.[key], `${doc.name}.${field}.${key}`);
                        for (const [name, expected] of Object.entries(variant)) {
                            check(`${field}.${key}.${name}`, helpers.getProperty(variants[key], mapping[name]), expected);
                        }
                    }
                }
            }
            for (const field of ["items", "pages", "results"]) {
                if (!doc[field]) continue;
                check(field + ".length", actual[field].length, doc[field].length);
                for (const sub of doc[field]) {
                    const key = field === "results" ? sub.range?.join("-") : sub.name;
                    const expected = entry[field]?.[sub._id] ?? entry[field]?.[key];
                    if (!expected) continue;
                    const target = actual[field].find(v => v._id === sub._id);
                    check(field + ".name", target?.name, expected.name);
                    check(field + ".text", target?.text?.content, expected.text);
                    check(field + ".description", field === "items" ? target?.system?.description?.value : target?.description, expected.description);
                    if (field === "items") check("items.selfEffect", target?.system?.selfEffect?.name, expected.selfEffect);
                    if (field === "items" && bestiary) {
                        const mapping = catalog.mapping.items.mapping;
                        for (const [name, value] of Object.entries(expected)) {
                            if (["name", "description", "selfEffect"].includes(name)) continue;
                            const path = mapping[name];
                            if (typeof path === "string") check("items." + name, helpers.getProperty(target, path), value);
                            if (path?.converter === "pf2eText") {
                                for (const [key, text] of Object.entries(helpers.flattenObject(value))) {
                                    check("items." + name + "." + key, helpers.getProperty(target, path.path + "." + key), text);
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    console.log("Dokumenty", count, "kompendia", inputs.length);
    if (failures.length) console.log(failures, [...groups]);
    assert.equal(failures.length, 0);
});
