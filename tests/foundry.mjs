import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { beforeEach, test } from "node:test";
import { MODULE_ID, compendiumSource } from "../scripts/common.js";
import { changeTranslation } from "../scripts/item-payload-language-toggle.js";

const hooks = new Map();
function register(name, fn) {
    if (!hooks.has(name)) hooks.set(name, []);
    hooks.get(name).push(fn);
}
async function run(name, ...args) {
    for (const fn of hooks.get(name) ?? []) await fn(...args);
}
globalThis.Hooks = { on: register, once: register, callAll: run };
const { updatePauseStyle } = await import("../scripts/main.js");
const { completeSpellIndex, rangeLabel } = await import("../scripts/spells-glyph.js");
const { pf2eText, pf2eRules, pf2eValue } = await import("../babele-register.js");

function getProperty(target, path) {
    return path.split(".").reduce((object, key) => object?.[key], target);
}
function setProperty(target, path, value) {
    const keys = path.split(".");
    const last = keys.pop();
    for (const key of keys) target = target[key] ??= {};
    target[last] = value;
}

function documentStub(data) {
    const updates = [];
    return {
        isOwner: true, ...data, updates,
        toObject() {
            const { update, toObject, updates, ...source } = this;
            return structuredClone(source);
        },
        async update(changes) {
            updates.push(changes);
            for (const [path, value] of Object.entries(changes)) setProperty(this, path, value);
        }
    };
}

beforeEach(async () => {
    const settings = new Map();
    globalThis.game = {
        system: { id: "pf2e" }, i18n: { lang: "pl" }, user: { isGM: true, isActiveGM: true },
        modules: new Map(), packs: new Map(), scenes: {},
        settings: {
            register: (_id, key, options) => settings.set(key, options.default),
            get: (_id, key) => settings.get(key)
        }
    };
    globalThis.foundry = { utils: { getProperty, setProperty, getRoute: p => p, deepClone: structuredClone } };
    globalThis.document = { documentElement: { dataset: {} } };
    globalThis.ui = { notifications: { info() {}, warn() {}, error: assert.fail } };
    globalThis.fetch = async path => ({
        ok: true, json: async () => JSON.parse(await readFile(new URL(path.replace(`modules/${MODULE_ID}/`, "../"), import.meta.url)))
    });
    await run("init");
});

test("Ustawienia zachowują klucze, zakres i wartości domyślne", async () => {
    const registered = {};
    game.settings.register = (id, key, spec) => {
        assert.equal(id, MODULE_ID);
        assert.equal(spec.type, Boolean);
        registered[key] = [spec.scope, spec.default, spec.restricted];
        if (key === "custom-pause-workbench") assert.equal(spec.onChange, updatePauseStyle);
    };
    await run("init");
    assert.deepEqual(registered, {
        "dual-language-names": ["world", true, true],
        changeTranslation: ["world", true, true],
        refreshActor: ["world", true, true],
        refreshActorName: ["client", false, true],
        "custom-pause-workbench": ["world", false, true]
    });
});

test("Przyciski respektują ustawienia, język, identyfikację i uprawnienia", async () => {
    const item = documentStub({ flags: { babele: { originalPayload: { description: "Text" } } } });
    const actor = documentStub({ type: "npc", sourceId: "Compendium.pf2e.npcs.Actor.x" });
    async function visible() {
        const buttons = [];
        await run("getItemSheetPF2eHeaderButtons", { document: item, isEditable: true }, buttons);
        await run("getActorSheetPF2eHeaderButtons", { actor, isEditable: true }, buttons);
        return buttons.map(entry => entry.class).sort();
    }
    assert.deepEqual(await visible(), ["pf2e-pl-refresh", "pf2e-pl-toggle"]);
    const settings = game.settings.get;
    game.settings.get = (_, key) => key === "refreshActor";
    assert.deepEqual(await visible(), ["pf2e-pl-refresh"]);
    game.settings.get = (_, key) => key === "changeTranslation";
    assert.deepEqual(await visible(), ["pf2e-pl-toggle"]);
    game.settings.get = settings;
    game.i18n.lang = "en";
    assert.deepEqual(await visible(), []);
    game.i18n.lang = "pl";
    item.system = { unidentified: true };
    actor.isOwner = false;
    assert.deepEqual(await visible(), []);
    item.system = {};
    item.parent = { pack: "pf2e.npcs" };
    actor.isOwner = true;
    actor.type = "character";
    assert.deepEqual(await visible(), []);
});

test("Przeglądarka zachowuje filtry, obsługuje ponowne ładowanie i pomija glify rytuałów", async () => {
    const options = { "1-to-3": "1-to-3", "2-hours": "2-hours", "10-minut": "10-minut" };
    const tab = {
        filterData: { selects: { timefilter: { options, selected: "1-to-3" } } },
        async loadData(id) {
            this.indexData = [{ options: new Set(["time:1-to-3"]) },
                { options: new Set(["time:1-to-3", "category:ritual"]) }, { actionGlyph: "R" }];
            return id;
        }
    };
    game.pf2e = { compendiumBrowser: { tabs: { spell: tab } } };
    game.user.isActiveGM = false;
    await run("ready");
    const wrapped = tab.loadData;
    await run("babele.ready");
    assert.equal(tab.loadData, wrapped);
    assert.deepEqual(options, { "1-to-3": "1 do 3", "2-hours": "2 godziny", "10-minut": "10 minut" });
    assert.equal(tab.filterData.selects.timefilter.selected, "1-to-3");
    for (const id of ["pierwsze", "kolejne"]) {
        assert.equal(await tab.loadData(id), id);
        assert.deepEqual(tab.indexData.map(row => row.actionGlyph), ["1 – 3", undefined, "R"]);
    }
});

test("Odświeżanie zmienia tylko wskazane teksty i pobiera powtórzone zaklęcie raz", async () => {
    const rule = { key: "Strike", label: "Attack", value: "my-formula" };
    const spell = { type: "spell", name: "Light", sourceId: "Compendium.pf2e.spells-srd.Item.light",
        system: { description: { value: "Text" }, time: { value: "my-time" } } };
    const action = { id: "action", name: "Attack", type: "action",
        system: { rules: [rule], actionType: { value: "passive" } } };
    const actor = documentStub({ type: "npc", id: "A", name: "Lis", sourceId: "Compendium.pf2e.npcs.Actor.x",
        items: [action, ...["one", "two", "english", "hidden"].map(id => ({ id, ...spell }))],
        system: { skills: { arcana: { special: [{ label: "Old", mod: 5 }] } } } });
    actor.items[3].flags = { [MODULE_ID]: { lang: "en" } };
    actor.items[4].isIdentified = false;
    const writes = [];
    actor.updateEmbeddedDocuments = (type, changes) => writes.push([type, changes]);
    const flags = { babele: { translated: true, hasTranslation: true } };
    const entry = { type: "npc", name: "Lis polarny", flags,
        system: { skills: { arcana: { special: [{ label: "Nowy", mod: 99 }] } } },
        items: new Map([["action", { id: "action", name: "Atak", flags, type: "action", system: {
            rules: [{ label: "Atak", value: "other-formula" }], actionType: { value: "reaction" }
        } }]]) };
    const actorMapping = { skills: { path: "system.skills", converter: "pf2eText" },
        items: { path: "items", mapping: { name: "name", actionType: { path: "system.actionType.value", converter: "pf2eValue" },
            rules: { path: "system.rules", converter: "pf2eText" } } } };
    const catalogs = {
        "pf2e.npcs": { customMapping: actorMapping },
        "pf2e.spells-srd": { customMapping: { name: "name", description: "system.description.value", time: "system.time.value" },
            translation: { entries: { light: { name: "Światło", description: "Opis" } } } }
    };
    game.babele = { mappedCompendiumFor: key => catalogs[key] };
    let reads = 0;
    game.packs.set("pf2e.npcs", { getDocument: async () => entry });
    game.packs.set("pf2e.spells-srd", { getDocument: async () => {
        reads++;
        return { ...spell, name: "Światło", flags, system: { description: { value: "Opis" }, time: { value: "2" } } };
    } });
    const buttons = [];
    await run("getActorSheetPF2eHeaderButtons", { actor, isEditable: true }, buttons);
    await Promise.all([buttons[0].onclick(), buttons[0].onclick()]);
    assert.equal(reads, 1);
    assert.deepEqual(actor.updates, [{ "system.skills.arcana.special": [{ label: "Nowy", mod: 5 }] }]);
    assert.deepEqual(writes, [["Item", [
        { _id: "action", name: "Atak", "system.rules": [{ ...rule, label: "Atak" }] },
        ...["one", "two"].map(_id => ({ _id, name: "Światło", "system.description.value": "Opis" }))
    ]]]);
});

test("Nazwa żetonu z kompendium jest niezależna od nazwy aktora i wymaga MG", async () => {
    game.settings.get = () => true;
    const actor = documentStub({ type: "npc", id: "A", name: "Lis", items: [], sourceId: "Compendium.pf2e.npcs.Actor.x" });
    const entry = { type: "npc", name: "Lis polarny", flags: { babele: { hasTranslation: true } } };
    game.packs.set("pf2e.npcs", { getDocument: async () => entry });
    game.babele = { mappedCompendiumFor: () => ({ customMapping: { name: "name" },
        translation: { entries: { x: { tokenName: "Lisek" } } } }) };
    const writes = [];
    game.scenes.viewed = { tokens: [{ id: "one", actorId: "A" }, { id: "two", actorId: "A" }, { id: "other", actorId: "B" }],
        updateEmbeddedDocuments: (type, changes) => writes.push([type, changes]) };
    const buttons = [];
    await run("getActorSheetPF2eHeaderButtons", { actor, isEditable: true }, buttons);
    game.user.isGM = false;
    await buttons[0].onclick();
    assert.deepEqual(actor.updates, []);
    assert.deepEqual(writes, []);
    game.user.isGM = true;
    actor.isToken = true;
    actor.token = { id: "two" };
    await buttons[0].onclick();
    assert.deepEqual(actor.updates, [{ name: "Lis polarny", "prototypeToken.name": "Lisek" }]);
    assert.deepEqual(writes, [["Token", [{ _id: "two", name: "Lisek" }]]]);
});

test("Przełączenie ponawia brakujący katalog i rozpoznaje przedmiot po oryginalnej nazwie z indeksu", async () => {
    const item = documentStub({ name: "Mój łuk", sourceId: "Compendium.pf2e.test.Item.x", system: { description: { value: "Opis" } } });
    game.packs.set("pf2e.test", { index: new Map([["x", { originalName: "Bow" }]]) });
    let requests = 0;
    globalThis.fetch = async () => ({ ok: ++requests > 1, json: () => ({
        entries: { Bow: { description: "Original" } }, mapping: { description: "system.description.value" }
    }) });
    game.babele = { mappedCompendiumFor: () => null, rollbackDocument: (_type, data) =>
        ({ system: { description: { value: data.flags.babele.originalPayload.description } } }) };
    await changeTranslation(item);
    assert.deepEqual(item.updates, []);
    await changeTranslation(item);
    assert.equal(item.system.description.value, "Original");
    assert.equal(item.name, "Mój łuk");
    await changeTranslation(item);
    assert.equal(item.system.description.value, "Opis");
    assert.equal(requests, 2);
});

test("Źródło przedmiotu wymaga właściwego typu kompendium", () => {
    const source = uuid => compendiumSource({ _stats: { compendiumSource: uuid } }, "Item");
    const expected = { pack: "pf2e.spells-srd", id: "abc" };
    assert.deepEqual(source("Compendium.pf2e.spells-srd.Item.abc"), expected);
    assert.deepEqual(source("Compendium.pf2e.spells-srd.abc"), expected);
    assert.equal(source("Compendium.pf2e.bestiary.Actor.abc"), null);
    assert.equal(source("Compendium.pf2e.bestiary.Actor.abc.Item.def"), null);
    assert.equal(source("Compendium.pf2e../escape.Item.def"), null);
});

test("Tylko aktywny MG zmienia istniejące domyślne ikony drużyn", async () => {
    const original = { type: "party", img: "systems/pf2e/icons/default-icons/party.svg", id: "A" };
    const updates = [];
    game.actors = {
        contents: [original, { ...original, img: "custom.png" }, { ...original, type: "npc" }],
        documentClass: { updateDocuments: list => updates.push(...list) }
    };
    game.user.isActiveGM = false;
    await run("ready");
    assert.deepEqual(updates, []);
    game.user.isActiveGM = true;
    await run("ready");
    assert.deepEqual(updates, [{ _id: "A", img: `modules/${MODULE_ID}/static/party.png` }]);
    const party = { ...original, updateSource: data => Object.assign(party, data) };
    await run("preCreateActor", party);
    assert.equal(party.img, updates[0].img);
    const dataset = document.documentElement.dataset;
    assert.equal(dataset.pf2ePlPause, "pathfinder");
    updatePauseStyle(true);
    assert.equal(dataset.pf2ePlPause, "core");
});

test("Pauza działa z Workbench i Sundry osobno i razem, także po zmianie ustawień", async () => {
    const { dataset } = document.documentElement;
    for (const workbench of [false, true]) {
        for (const sundry of [false, true]) {
            game.modules.set("xdy-pf2e-workbench", { active: workbench });
            game.modules.set("sundry", { active: sundry });
            updatePauseStyle(true);
            assert.equal(dataset.pf2ePlPause, workbench || sundry ? "external" : "core");
            updatePauseStyle(false);
            assert.equal(dataset.pf2ePlPause, "pathfinder");
        }
    }
    game.i18n.lang = "en";
    updatePauseStyle(true);
    assert.equal(dataset.pf2ePlPause, undefined);
});

test("Glify w indeksie 8.7.2, filtr czasu i widok przygotowania zaklęć", async () => {
    const rows = ["1-to-3", "2-lub-3", "2-to-2-rounds", "darmowa-akcja", "reaction", "10-minutes"]
        .map(time => ({ options: new Set(["type:spell", "time:" + time]) }));
    const options = { reaction: "reaction" };
    completeSpellIndex({ indexData: rows, filterData: { selects: { timefilter: { options } } } });
    assert.deepEqual(rows.map(row => row.actionGlyph), ["1 – 3", "2/3", "3,3", "F", "R", undefined]);
    assert.equal(options.reaction, "reakcja");
    const spell = { system: { time: { value: "1 lub 2" }, range: { value: "5 feet" } } };
    const row = { id: "x", range: spell.system.range.value };
    await run("preRenderSpellPreparationApp", { actor: { items: new Map([["x", spell]]) } },
        { state: { groups: [{ spells: [row] }] } });
    assert.deepEqual(row, { id: "x", range: "5 stóp (1,5 m)", glyph: "1/2" });
    assert.equal(spell.system.range.value, "5 feet");
    assert.equal(rangeLabel("Touch"), "dotyk");
    assert.equal(rangeLabel("12-ft."), "12 stóp (3,6 m)");
    assert.equal(rangeLabel("22 feet"), "22 stopy (6,6 m)");
    assert.equal(rangeLabel("1 footnote"), "1 footnote");
    assert.equal(rangeLabel("30 feet (see text)"), "30 stóp (9 m) (patrz opis)");
    assert.equal(rangeLabel("1,000 feet"), "1000 stóp (300 m)");
});

test("Starsze kopie kart korzystają z indeksu po UUID i zachowują własne podpisy", async () => {
    game.packs.set("pf2e.ancestryfeatures", { index: new Map([
        ["a", { originalName: "Fangs", name: "Kły" }]
    ]) });
    const uuid = "Compendium.pf2e.ancestryfeatures.Item.a";
    const item = { type: "ancestry", system: { items: { x: { uuid, name: "Fangs" } } } };
    const row = (itemUuid, data) => {
        const firstChild = { data };
        return { dataset: { itemUuid }, firstChild, querySelector: () => ({ firstChild }) };
    };
    const rows = [row(uuid, " Fangs "), row(uuid, "Własna nazwa"), row("Item.a", "Fangs")];
    const root = { querySelector: () => null, querySelectorAll: () => rows };
    await run("renderItemSheetPF2e", { document: item }, root);
    assert.deepEqual(rows.map(r => r.firstChild.data), ["Kły", "Własna nazwa", "Fangs"]);
    assert.equal(item.system.items.x.name, "Fangs");
    item.flags = { [MODULE_ID]: { lang: "en" } };
    rows[0].firstChild.data = "Fangs";
    await run("renderItemSheetPF2e", { document: item }, root);
    assert.equal(rows[0].firstChild.data, "Fangs");
});

test("Czas i zasięg są po polsku w polach, a formularz zwraca kody PF2e", async () => {
    const form = new EventTarget();
    const field = (name, value, disabled = false) => Object.assign(new EventTarget(), {
        form, name, value, disabled, matches: () => false
    });
    const cast = field("system.time.value", "1 or 2");
    const variant = field("system.overlays.alt.system.time.value", "1 to 3", true);
    const range = field("system.range.value", "30 feet");
    form.elements = [cast, variant, range];
    const root = { querySelector: () => null, querySelectorAll: key => key.startsWith("input") ? form.elements : [] };
    const sheet = { document: { type: "spell" } };
    function submit() {
        const formData = new FormData();
        for (const input of form.elements) formData.set(input.name, input.value);
        form.dispatchEvent(Object.assign(new Event("formdata"), { formData }));
        return [...formData.values()];
    }
    await run("renderItemSheetPF2e", sheet, root);
    await run("renderItemSheetPF2e", sheet, root);
    assert.deepEqual(form.elements.map(input => input.value), ["1 lub 2", "1 do 3", "30 stóp (9 m)"]);
    assert.deepEqual(submit(), ["1 or 2", "1 to 3", "30 feet"]);
    cast.dispatchEvent(new Event("focus"));
    assert.equal(cast.value, "1 or 2");
    cast.value = "2 or 3";
    assert.deepEqual(submit(), ["2 or 3", "1 to 3", "30 feet"]);
    cast.dispatchEvent(new Event("blur"));
    assert.equal(cast.value, "2 lub 3");
    range.value = "Touch";
    assert.deepEqual(submit(), ["2 or 3", "1 to 3", "Touch"]);
    sheet.document.flags = { [MODULE_ID]: { lang: "en" } };
    form.elements = [field("system.time.value", "1 to 3")];
    await run("renderItemSheetPF2e", sheet, root);
    assert.equal(form.elements[0].value, "1 to 3");
});

test("Zastępuje pokazuje nazwy stanów i zachowuje identyfikatory mechaniki", async () => {
    const ui = JSON.parse(await readFile(new URL("../lang/pl/pl.json", import.meta.url), "utf8"));
    game.i18n.localize = key => getProperty(ui, key) ?? key;
    const overrides = Object.freeze(["helpful", "friendly", "indifferent", "hostile", "unknown"]);
    const item = { type: "condition", system: { overrides } };
    const tags = [...overrides, "slowed"].map(textContent => ({ textContent }));
    const root = { querySelector: () => null, querySelectorAll: () => tags };
    await run("renderItemSheetPF2e", { document: item }, [root]);
    assert.deepEqual(tags.map(t => t.textContent), ["Pomocny", "Przyjazny", "Obojętny", "Wrogi", "unknown", "slowed"]);
    assert.equal(item.system.overrides, overrides);
    item.flags = { [MODULE_ID]: { lang: "en" } };
    tags[0].textContent = "helpful";
    await run("renderItemSheetPF2e", { document: item }, root);
    assert.equal(tags[0].textContent, "helpful");
});

test("Powrót do PL działa też po usunięciu źródła z kompendium", async () => {
    const backup = [{ path: "system.description.value", value: "Własny opis" }];
    const item = documentStub({ system: { description: { value: "English" } },
        flags: { [MODULE_ID]: { lang: "en", plPayload: backup } } });
    const buttons = [];
    await run("getItemSheetPF2eHeaderButtons", { document: item, isEditable: true }, buttons);
    assert.equal(buttons.length, 1);
    await buttons[0].onclick();
    assert.equal(item.system.description.value, "Własny opis");
    assert.equal(item.flags[MODULE_ID].lang, "pl");
    assert.equal(item.flags[MODULE_ID].plPayload, null);
});

test("Przycisk nie ujawnia przedmiotów niezidentyfikowanych ani nie zmienia źródeł", async () => {
    for (const options of [{ isIdentified: false }, { pack: "pf2e.items" }, { isOwner: false }]) {
        const item = documentStub({ ...options, flags: { babele: { originalPayload: { name: "test" } } } });
        const buttons = [];
        await run("getItemSheetPF2eHeaderButtons", { document: item, isEditable: item.isOwner }, buttons);
        assert.deepEqual(buttons, []);
        await changeTranslation(item);
        assert.deepEqual(item.updates, []);
    }
});

test("PL / EN pomija puste lub jednakowe opisy i zachowuje możliwość odtworzenia pustego tekstu", async () => {
    for (const description of ["", "<p>@Localize[PF2E.test]</p>"]) {
        const document = documentStub({ system: { description: { value: description } },
            flags: { babele: { originalPayload: { name: "Other", description } } } });
        const buttons = [];
        await run("getItemSheetPF2eHeaderButtons", { document, isEditable: true }, buttons);
        assert.deepEqual(buttons, []);
    }
    const item = documentStub({ system: { description: { value: "English" } }, flags: {
        [MODULE_ID]: { lang: "en", plPayload: [{ path: "system.description.value", value: "" }] }
    } });
    await changeTranslation(item);
    assert.equal(item.system.description.value, "");
    assert.equal(item.flags[MODULE_ID].lang, "pl");
});

test("Odświeżanie aktora zachowuje lokalną nazwę, grafikę i PW", async () => {
    const actor = documentStub({ type: "npc", name: "Lis", img: "wlasny.png", items: [],
        sourceId: "Compendium.pf2e.npcs.Actor.x", system: { attributes: { hp: { value: 5 } } } });
    const entry = { type: "npc", name: "Inny", flags: { babele: { hasTranslation: true } },
        system: { details: { publicNotes: "Nowy opis" }, attributes: { hp: { value: 60 } } } };
    game.packs.set("pf2e.npcs", { getDocument: () => entry });
    game.babele = { mappedCompendiumFor: () => ({ customMapping: { publicNotes: "system.details.publicNotes" } }) };
    const buttons = [];
    await run("getActorSheetPF2eHeaderButtons", { actor, isEditable: true }, buttons);
    await buttons[0].onclick();
    assert.deepEqual(actor.updates, [{ "system.details.publicNotes": "Nowy opis" }]);
});

test("PL → EN → PL zapisuje zmianę atomowo, z regułami i nazwami wariantów", async () => {
    const payload = { name: "Original", description: "Text", rules: { 0: { label: "Rule" } }, spellVariants: { x: { name: "Variant" } } };
    const item = documentStub({ name: "Moja nazwa", flags: { babele: { originalPayload: payload } },
        system: { description: { value: "Mój opis" }, rules: [{ label: "Reguła", value: 1 }], overlays: { x: { name: "Wariant" } } } });
    game.babele = { documentMappings: {}, rollbackDocument(type, data, { customMapping }) {
        assert.equal(type, "Item");
        assert.equal(customMapping.rules.converter, "pf2eText");
        assert.deepEqual(data.flags.babele.originalPayload, payload);
        data.name = payload.name;
        data.system.overlays.x.name = payload.spellVariants.x.name;
        data.system.description.value = payload.description;
        data.system.rules = pf2eText(data.system.rules, payload.rules, data, null, null, null, customMapping.rules);
        return data;
    } };
    const before = structuredClone(item.system);
    await Promise.all([changeTranslation(item), changeTranslation(item)]);
    assert.equal(item.updates.length, 1);
    assert.equal(item.name, "Moja nazwa");
    assert.equal(item.system.description.value, "Text");
    assert.equal(item.system.rules[0].label, "Rule");
    assert.equal(item.flags[MODULE_ID].lang, "en");
    assert.equal(item.system.overlays.x.name, "Variant");
    item.system.rules[0].value = before.rules[0].value = 7;
    await changeTranslation(item);
    assert.equal(item.updates.length, 2);
    assert.equal(item.flags[MODULE_ID].lang, "pl");
    assert.deepEqual(item.system, before);
    assert.deepEqual(item.flags.babele.originalPayload, payload);
});

// Opcjonalny test integracyjny z lokalną instalacją, bez dostępu do plików świata.
const { FOUNDRY_APP, BABELE_MODULE } = process.env;
if (FOUNDRY_APP && BABELE_MODULE) test("Babele 2.9.1 i Foundry 14, odwrócenie rzeczywistego mapowania", async () => {
    const file = (root, path) => pathToFileURL(resolve(root, path)).href;
    const utils = await import(file(FOUNDRY_APP, "common/utils/helpers.mjs"));
    const { default: Collection } = await import(file(FOUNDRY_APP, "common/utils/collection.mjs"));
    Object.assign(foundry.utils, utils, { Collection });
    const { Babele } = await import(file(BABELE_MODULE, "script/core/babele.js"));
    const { MappedCompendium } = await import(file(BABELE_MODULE, "script/compendium/mapped-compendium.js"));
    const engine = Babele.create({ registerConfiguredDirectory: false });
    engine.registerConverters({ pf2eText, pf2eRules, pf2eValue });
    const documentMappings = engine.documentMappings();
    const mapping = JSON.parse(await readFile(new URL("../lang/en/item-mapping.json", import.meta.url)));
    const entry = { name: "Kruk", gmNote: "Tajemnica", rules: { 0: { choices: { 0: { label: "Opcja" } } } },
        prerequisites: [{ value: "Skradanie się" }], spellVariants: { x: { name: "Wariant" } },
        heightening: { 2: { description: "Większe obrażenia" } } };
    const pack = new MappedCompendium({ id: "pf2e.test", type: "Item" },
        { mapping, entries: { Raven: entry } }, { documentMappings, language: "pl" });
    game.babele = { documentMappings, rollbackDocument: engine.rollbackDocument.bind(engine) };
    const original = { _id: "x", type: "spell", name: "Raven", effects: [], system: {
        description: { gm: "Secret" }, range: { value: "touch" }, time: { value: "reaction" },
        rules: [{ key: "ChoiceSet", choices: [{ value: "x", label: "Choice" }] }],
        prerequisites: { value: [{ value: "Stealth" }] }, overlays: { x: { name: "Variant" } },
        heightening: { levels: { 2: { description: { value: "More damage" } } } }
    } };
    const item = documentStub(pack.translate(original));
    const translated = structuredClone(item.system);
    assert.equal(translated.rules[0].choices[0].label, "Opcja");
    assert.equal(translated.heightening.levels[2].description.value, "Większe obrażenia");
    await changeTranslation(item);
    assert.equal(item.name, "Kruk");
    assert.deepEqual(item.system, original.system);
    await changeTranslation(item);
    assert.deepEqual(item.system, translated);

    // Po zmianie języka znikają tylko polskie etykiety, warunek premii zostaje.
    const catalog = await polishCatalog("bestiary-effects");
    const effects = new MappedCompendium({ id: "pf2e.bestiary-effects", type: "Item" },
        catalog, { documentMappings, language: "pl" });
    const lamp = documentStub(effects.translate({
        _id: "lamp", type: "effect", name: "Effect: Lantern of Hope", effects: [],
        system: { description: { value: "Light" }, rules: [{ key: "Test" }, {
            key: "FlatModifier", selector: "saving-throw", label: "Lantern", predicate: ["crushing-despair"]
        }] }
    }));
    assert.deepEqual(lamp.flags.babele.originalPayload.rules, { 1: { label: "Lantern" } });
    const localized = structuredClone(lamp.system.rules);
    assert.ok(localized[1].predicate[0].or.includes("wave-of-despair"));
    await changeTranslation(lamp);
    assert.equal(lamp.system.rules[1].label, "Lantern");
    assert.deepEqual(lamp.system.rules[1].predicate, localized[1].predicate);
    await changeTranslation(lamp);
    assert.deepEqual(lamp.system.rules, localized);
});

test("Główny moduł rejestruje wyłącznie kompendia systemu PF2e", async () => {
    const registered = [];
    const engine = {
        register: setup => registered.push(setup),
        registerConverters: converters => assert.equal(converters.pf2eText, pf2eText)
    };
    await run("babele.init", engine);
    game.modules.set("lang-pl-addons-pf2e", { active: true });
    await run("babele.init", engine);
    game.system.id = "other";
    await run("babele.init", engine);
    assert.deepEqual(registered, [
        { module: MODULE_ID, lang: "pl", dirs: ["lang/pl/compendium"] },
        { module: MODULE_ID, lang: "pl", dirs: ["lang/pl/compendium"] }
    ]);
});

test("Przełącznik szuka katalogów dodatków wyłącznie w aktywnym module z włączonym tłumaczeniem", async () => {
    const addon = "lang-pl-addons-pf2e";
    const item = documentStub({
        _stats: { compendiumSource: "Compendium.example.equipment.Item.A" },
        system: { description: { value: "Własny opis" } }
    });
    const fetched = [];
    globalThis.fetch = async path => {
        fetched.push(path);
        return { ok: true, json: () => ({ mapping: {}, entries: { A: { description: "Original" } } }) };
    };
    game.babele = {
        mappedCompendiumFor: () => null,
        rollbackDocument: (_type, data) => ({ system: { description: { value: data.flags.babele.originalPayload.description } } })
    };
    await changeTranslation(item);
    game.modules.set(addon, { active: true });
    game.settings.settings = new Map([[`${addon}.enableAddonTranslations`, {}]]);
    game.settings.get = () => false;
    await changeTranslation(item);
    assert.deepEqual(fetched, []);
    assert.deepEqual(item.updates, []);
    game.settings.get = () => true;
    await changeTranslation(item);
    assert.deepEqual(fetched, [`modules/${addon}/translation_addons/en/compendium/example.equipment.json`]);
    assert.equal(item.system.description.value, "Original");
    await changeTranslation(item);
    assert.equal(item.system.description.value, "Własny opis");
});

async function polishCatalog(name) {
    return JSON.parse(await readFile(new URL(`../lang/pl/compendium/pf2e.${name}.json`, import.meta.url), "utf8"));
}

test("Wzmocnienie Eidolona zachowuje zmienione reguły i angielski oryginał", async () => {
    const { entries } = await polishCatalog("spell-effects");
    const { rules } = entries["Spell Effect: Reinforce Eidolon"];
    const original = [{ key: "Resistance", type: "all-damage", value: "floor(@item.level/2)" }];
    const convert = (value, language = "pl") => pf2eRules(value, rules, null, { language }) ?? value;
    assert.equal(convert(original, "en"), original);
    const custom = [{ ...original[0], value: 3 }];
    assert.equal(convert(custom), custom);
    const translated = convert(original);
    assert.equal(translated[0].value, "max(1,floor(@item.level/2))");
    assert.equal(original[0].value, "floor(@item.level/2)");
    assert.equal(convert(translated), translated);
    assert.equal(pf2eRules.extract(original, null, null, { field: "rules" }), undefined);
});

test("Młodzieńczy Lot wymaga zgodności obu reguł i zachowuje pozostałe", async () => {
    const { entries } = await polishCatalog("feat-effects");
    const { rules } = entries["Effect: Juvenile Flight"];
    const extra = { key: "Test", value: 3 };
    const original = [extra, ...rules.changes.map(change => structuredClone(change.from))];
    const convert = () => pf2eRules(original, rules, null, { language: "pl" });
    assert.deepEqual(convert(), [extra, { ...original[1], value: 25 }]);
    assert.equal(original.length, 3);
    original[2].value = 7;
    assert.equal(convert(), undefined);
});

test("Polskie rzuty tabel zachowują własne formuły", async () => {
    const { entries } = await polishCatalog("rollable-tables");
    const { formula } = entries["4th-Level Consumables Items"];
    const convert = value => pf2eValue(value, formula, null, { language: "pl" }) ?? value;
    assert.equal(convert("1d111"), "1d141");
    assert.equal(convert("2d50"), "2d50");
    game.i18n.lang = "en";
    assert.equal(convert("1d111"), "1d111");
});

test("Konwerter Babele zachowuje mechanikę, indeksy reguł i oryginalny dokument", () => {
    const rules = [{ key: "Test", value: 5 }, {
        key: "ChoiceSet", label: "Combat", choices: [{ value: "fortitude", label: "Fortitude" }]
    }];
    const translation = { 1: { label: "Walka", key: "Inna", value: 99,
        choices: { 0: { label: "Wytrwałość", value: "will" } } }, 2: { label: "Nadmiar" } };
    const convert = (path, target) => pf2eText(rules, target, null, null, null, null, { path });
    const output = convert("system.rules", translation);
    assert.deepEqual(output, [{ key: "Test", value: 5 }, {
        key: "ChoiceSet", label: "Walka", choices: [{ value: "fortitude", label: "Wytrwałość" }]
    }]);
    assert.deepEqual(pf2eText.extract(rules, null, null, { field: "rules" }),
        { 1: { label: "Combat", choices: { 0: { label: "Fortitude" } } } });
    assert.equal(rules[1].choices[0].label, "Fortitude");
    assert.equal(convert("system.attributes", translation), undefined);
    assert.equal(convert("system.rules", JSON.parse('{"__proto__":{"label":"A"}}')), undefined);
});

test("Foundry ładuje cztery polskie słowniki bez włączonych dodatków", {
    skip: !process.env.FOUNDRY_APP
}, async () => {
    const app = path => pathToFileURL(resolve(process.env.FOUNDRY_APP, path)).href;
    const { default: Localization } = await import(app("client/helpers/localization.mjs"));
    foundry.utils = await import(app("common/utils/helpers.mjs"));
    globalThis.CONFIG = { supportedLanguages: { pl: "Polski", en: "English" }, debug: {} };
    globalThis.CONST = { CORE_SUPPORTED_LANGUAGES: [], vtt: "Foundry" };
    document.documentElement.setAttribute = () => {};
    const manifest = JSON.parse(await readFile(new URL("../module.json", import.meta.url), "utf8"));
    game.modules.set(MODULE_ID, { ...manifest, active: true });
    game.system.languages = [];
    game.i18n = new Localization("pl");
    const fetched = [];
    globalThis.fetch = async path => {
        fetched.push(path);
        return new Response(await readFile(new URL("../" + path, import.meta.url)));
    };
    await game.i18n.setLanguage("pl");
    await run("i18nInit");
    assert.deepEqual(fetched, [
        "lang/pl/pl.json", "lang/pl/action-pl.json", "lang/pl/re-pl.json", "lang/pl/kingmaker-pl.json"
    ]);
    assert.equal(game.i18n.localize("COMBAT.Begin"), "Rozpocznij starcie");
    assert.equal(game.i18n.localize("PF2E.Actions.AdministerFirstAid.Title"), "Pierwsza Pomoc");
    assert.equal(game.i18n.localize("PF2E.AmmunitionNotes.AntlerArrow.Title"), "Strzała z Porożem");
    assert.equal(game.i18n.localize("PF2E.Kingmaker.Abilities.culture"), "Kultura");
    assert.equal(game.i18n.localize("PF2E.Background"), "Przeszłość");
    assert.equal(game.i18n.localize("PF2E.MAPAbbreviationLabel"), "KARA {penalty}");
    assert.equal(game.i18n.localize("PF2E.MAPAbbreviationValueLabel"), "{value} (KARA {penalty})");
    assert.equal(game.i18n.localize("PF2E.UI.RuleElements.MultipleAttackPenalty.Breakdown"), "KARA ({label})");
    assert.equal(game.i18n.localize("PF2E.Publication.Remaster"), "Remaster?");
    assert.ok(game.i18n.has("PF2E.Background", false));
    assert.ok(game.i18n.has("PF2E.Background.Favored", false));
    for (const path of fetched) {
        const source = JSON.parse(await readFile(new URL("../" + path, import.meta.url), "utf8"));
        for (const [key, value] of Object.entries(foundry.utils.flattenObject(source))) {
            assert.equal(game.i18n.localize(key), value, `${path} – ${key}`);
        }
    }
});
