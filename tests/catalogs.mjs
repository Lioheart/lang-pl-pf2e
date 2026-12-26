// Test integracyjny. PF2E_JSON zawiera system.json i packs/ z json-assets.zip.
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { test } from "node:test";
import { MODULE_ID } from "../scripts/common.js";
import { canToggle, changeTranslation } from "../scripts/item-payload-language-toggle.js";

const { BABELE_MODULE, FOUNDRY_APP, PF2E_JSON, ADDON_DOCUMENTS } = process.env;
const file = (base, relative) => pathToFileURL(resolve(base, relative)).href;
const read = async path => JSON.parse(await readFile(path, "utf8"));

// Kopia przedmiotu po przeniesieniu z kompendium do świata.
async function checkLanguages(id, doc, actual) {
    const data = structuredClone(actual);
    data._stats ??= {};
    data._stats.compendiumSource = `Compendium.${id}.Item.${doc._id}`;
    const item = {
        ...data, _source: data, isOwner: true,
        toObject: () => structuredClone(data),
        async update(changes) {
            for (const [path, value] of Object.entries(changes)) foundry.utils.setProperty(data, path, value);
        }
    };
    const description = doc.system.description?.value;
    if (id.startsWith("pf2e.") && ["ancestry", "background", "class"].includes(doc.type) &&
        Object.keys(doc.system.items ?? {}).length) {
        const original = Object.fromEntries(Object.entries(doc.system.items).map(([k, ref]) => [k, ref.name]));
        assert.deepEqual(actual.flags.babele.originalPayload.grantedItems, original, doc.name);
    }
    const status = doc.system.identification?.status;
    if (doc.system.unidentified === true || (status && status !== "identified")) {
        assert.equal(canToggle(item), false, doc.name);
        return false;
    }
    if (!canToggle(item)) {
        if (description?.trim()) assert.equal(actual.system.description.value, description, doc.name);
        return false;
    }
    await changeTranslation(item);
    assert.equal(data.flags[MODULE_ID]?.lang, "en", doc.name);
    assert.equal(data.name, actual.name, doc.name);
    if (actual.flags.babele.originalPayload.grantedItems) {
        assert.deepEqual(data.system.items, doc.system.items, doc.name);
    }
    if (description?.trim()) assert.equal(data.system.description.value, description, doc.name);
    await changeTranslation(item);
    assert.equal(data.flags[MODULE_ID].lang, "pl", doc.name);
    assert.deepEqual(data.system, actual.system, doc.name);
    assert.deepEqual(data.effects, actual.effects, doc.name);
    return true;
}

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
    globalThis.Hooks = {
        once(name, fn) { if (name === "babele.init") fn(engine); },
        callAll() {}
    };
    await import("../babele-register.js");
    const documentMappings = engine.documentMappings();
    const manifest = await read(resolve(PF2E_JSON, "system.json"));
    globalThis.CONST = await import(file(FOUNDRY_APP, "common/constants.mjs"));
    globalThis.CONFIG = {};  // Brak kolekcji świata w teście samych kompendiów.
    await import(file(FOUNDRY_APP, "common/primitives/number.mjs"));
    const { default: Roll } = await import(file(FOUNDRY_APP, "client/dice/roll.mjs"));
    // Operatory dodawane przez PF2e podczas uruchamiania systemu.
    Math.gte = (value, threshold) => value >= threshold;
    Math.ternary = (condition, yes, no) => condition ? yes : no;
    const inputs = manifest.packs.map(meta => ({ id: "pf2e." + meta.name, meta, root: "lang" }));
    if (ADDON_DOCUMENTS) {
        const raw = await readFile(ADDON_DOCUMENTS, "utf8");
        for (const line of raw.trim().split("\n")) inputs.push({ ...JSON.parse(line), root: "../lang-pl-addons-pf2e/translation_addons" });
    }
    game.packs = new Map(inputs.map(({ id, meta }) => [id, { documentName: meta.type }]));
    game.settings = { get: module => module === MODULE_ID };
    globalThis.ui = { notifications: { info() {}, warn: assert.fail, error: assert.fail } };
    foundry.utils.getRoute = path => path;
    globalThis.fetch = async path => ({
        ok: true, json: () => read(new URL(path.replace(`modules/${MODULE_ID}/`, "../"), import.meta.url))
    });
    const groups = new Map();
    const failures = [];
    const names = new Map();
    const granted = [];
    function checkGrants(source, result, entry) {
        if (!entry.grantedItems) return;
        const refs = source.system.items;
        assert.deepEqual(Object.keys(entry.grantedItems).sort(), Object.keys(refs).sort(), source.name);
        for (const [key, ref] of Object.entries(refs)) {
            const name = entry.grantedItems[key];
            assert.deepEqual(result.system.items[key], { ...ref, name }, source.name + "." + key);
            granted.push({ ref, name });
        }
    }
    let count = 0;
    let cycles = 0;
    for (const { id, meta, root, docs: embedded } of inputs) {
        const catalog = await read(new URL(`../${root}/pl/compendium/${id}.json`, import.meta.url));
        const bestiary = root === "lang" && catalog.mapping?.publicNotes;
        const docs = embedded ?? await read(resolve(PF2E_JSON, meta.path + ".json"));
        const pack = new MappedCompendium({ ...meta, id }, catalog, { documentMappings, language: "pl" });
        game.babele = {
            documentMappings,
            mappedCompendiumFor: key => key === id ? pack : null,
            rollbackDocument: (type, data, options) => engine.rollbackDocument(type, data, {
                documentMappings, runtime: { currentCompendium: pack }, ...options
            })
        };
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
            if (meta.type === "Item") {
                names.set(`Compendium.${id}.Item.${doc._id}`, actual.name);
                checkGrants(doc, actual, entry);
            }
            if (meta.type === "Item" && doc.system && actual.flags?.babele?.originalPayload) {
                if (await checkLanguages(id, doc, actual)) cycles++;
            }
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
            if (id === "pf2e.kingmaker-features" && doc._id === "O58VXVbilHphAKDp") {
                assert.equal(doc.system.rules[0].selector, "kingdom-check");
                assert.deepEqual(actual.system.rules, [{
                    key: "FlatModifier", selector: "loyalty-based", type: "circumstance", value: 2,
                    predicate: [{ or: ["action:new-leadership", "action:pledge-of-fealty", "action:pledge-of-fealty-trained"] }]
                }]);
            }
            if (id === "pf2e.rollable-tables") {
                const sides = { "4th-Level Consumables Items": 141, "4th-Level Permanent Items": 99 }[doc.name];
                assert.equal(actual.formula, sides ? `1d${sides}` : doc.formula, doc.name);
                if (sides) {
                    for (let roll = 1; roll <= sides; roll++) {
                        assert.equal(actual.results.filter(({ range: [lo, hi] }) => lo <= roll && roll <= hi).length, 1);
                    }
                }
            }
            if (["pf2e.bestiary-effects", "pf2e.spell-effects", "pf2e.feat-effects"].includes(id) || familyUI) {
                // Poza udokumentowanymi poprawkami zmieniają się tylko teksty.
                const expected = structuredClone(doc.system);
                if (entry.description !== undefined) expected.description.value = entry.description;
                if (entry.gmNote !== undefined) expected.description.gm = entry.gmNote;
                if (entry.selfEffect) expected.selfEffect.name = entry.selfEffect;
                if (entry.badges) expected.badge.labels = entry.badges;
                const { changes, ...labels } = entry.rules ?? {};
                for (const [path, value] of Object.entries(helpers.flattenObject(labels))) {
                    helpers.setProperty(expected.rules, path, value);
                }
                if (changes) assert.equal(actual.flags.babele.originalPayload.rules?.changes, undefined);
                if (id === "pf2e.spell-effects" && doc._id === "UVrEe0nukiSmiwfF") {
                    assert.equal(doc.system.rules[1].value, "floor(@item.level/2)");
                    expected.rules[1].value = "max(1,floor(@item.level/2))";
                    const resistance = Array.from({ length: 10 }, (_, rank) => Roll.safeEval(
                        Roll.replaceFormulaData(actual.system.rules[1].value, { item: { level: rank + 1 } })
                    ));
                    assert.deepEqual(resistance, [1, 1, 1, 2, 2, 3, 3, 4, 4, 5]);
                }
                if (id === "pf2e.bestiary-effects" && ["37wbBpPBi5eBtNqM", "hdsl0XexqEL2emE3"].includes(doc._id)) {
                    assert.deepEqual(doc.system.rules[1].predicate, ["crushing-despair"]);
                    expected.rules[1].predicate = [{ or: [
                        "crushing-despair", "wave-of-despair", "item:slug:crushing-despair", "item:slug:wave-of-despair"
                    ] }];
                }
                if (id === "pf2e.spell-effects" && doc.name === "Spell Effect: Snake Fangs") {
                    assert.equal(doc.system.rules[0].damage.base.damageType, "slashing");
                    expected.rules[0].damage.base.damageType = "piercing";
                }
                if (id === "pf2e.spell-effects" && doc.name === "Spell Effect: Uplifting Overture") {
                    expected.rules[1].adjustment = { failure: "one-degree-better" };
                    assert.deepEqual(actual.system.rules[2].adjustment, { all: "to-critical-success" });
                }
                if (id === "pf2e.feat-effects") {
                    if (doc.name === "Effect: Rampaging Form") {
                        const forms = expected.rules.filter(rule => rule.key === "BattleForm");
                        assert.equal(forms.length, 2);
                        for (const { overrides } of forms) {
                            overrides.speeds.land = 30;
                            overrides.strikes.jaws.damage.dice = 2;
                            overrides.strikes.jaws.damage.modifier = 0;
                        }
                    }
                    if (doc.name === "Effect: Energize Wings") expected.rules[0].value = 25;
                    if (doc.name === "Effect: Juvenile Flight") expected.rules = [{ ...expected.rules[0], value: 25 }];
                }
                assert.deepEqual(actual.system, expected, doc.name);
            }
            if (id === "pf2e.spells-srd") {
                if (doc.name === "Scouring Pulse") {
                    const formula = actual.system.description.value.match(/@Damage\[\((.+?)\)d8\[persistent,vitality\]\]/)[1];
                    const dice = [5, 6, 7, 8, 9, 10].map(level =>
                        Roll.safeEval(Roll.replaceFormulaData(formula, { item: { level } })));
                    assert.deepEqual(dice, [1, 1, 1, 2, 2, 2]);
                }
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
                    if (field === "items") checkGrants(sub, target, expected);
                    if (id === "pf2e.quest-for-the-frozen-flame-bestiary" && field === "items" &&
                        sub.system.description?.value === "<p>[reaction]</p>") {
                        assert.equal(sub.system.actionType.value, "passive");
                        assert.equal(target.system.actionType.value, "reaction", doc.name);
                        const key = sub.name === "Shield Block" ? "ShieldBlock" : "AttackOfOpportunity";
                        assert.equal(target.system.description.value, `<p>@Localize[PF2E.NPC.Abilities.Glossary.${key}]</p>`);
                    }
                    if (id === "pf2e.curtain-call-bestiary" && doc.name === "The Final Herald" && sub.name === "Malicious Shadow") {
                        assert.equal(sub.system.damage[0].formula, "1d10");
                        assert.equal(sub.system.damage[0].applyMod, true);
                        assert.deepEqual(target.system.damage[0], { ...sub.system.damage[0], formula: "2d10", applyMod: false });
                        assert.deepEqual(target.system.heightening, sub.system.heightening);
                    }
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
    // Starsze podpisy PF2e bywają inne niż tytuł atutu. Rozstrzyga jego UUID.
    for (const { ref, name } of granted) {
        if (!names.has(ref.uuid) && !ref.uuid.startsWith("Compendium.pf2e.")) continue;
        const title = names.get(ref.uuid);
        assert.ok(title, ref.uuid);
        assert.equal(name.replace(/^\(Wybór\) /, "").replace(/ \((?:\d+\. poziom|Przetrwanie)\)$/, ""),
            title.replace(/ \(\d+\. poziom\)$/, ""), ref.uuid);
    }
    console.log("Dokumenty", count, "kompendia", inputs.length, "przełączenia PL → EN → PL", cycles,
        "nazwy przyznanych atutów i zdolności", granted.length);
    if (failures.length) console.log(failures, [...groups]);
    assert.equal(failures.length, 0);
});
