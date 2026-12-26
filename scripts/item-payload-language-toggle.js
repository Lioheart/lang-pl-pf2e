import { MODULE_ID, canEdit, catalogEntry, compendiumSource, enabled, itemLanguage } from "./common.js";
import { mappedTexts, textUpdate } from "./text-fields.js";

const ADDON_ID = "lang-pl-addons-pf2e";
const files = new Map();
const pending = new WeakSet();

function loadJSON(path) {
    // Współdziel pobranie przy równoczesnych kliknięciach. Nie trzymaj w pamięci
    // wszystkich otwartych bestiariuszy ani nieudanych odpowiedzi.
    if (files.has(path)) return files.get(path);
    if (files.size >= 4) files.delete(files.keys().next().value);
    const request = fetch(foundry.utils.getRoute(path))
        .then(response => response.ok ? response.json() : null)
        .catch(error => {
            console.debug(MODULE_ID, path, error);
            return null;
        });
    files.set(path, request);
    request.then(data => {
        if (!data && files.get(path) === request) files.delete(path);
    });
    return request;
}

function catalogFor(pack, language) {
    if (pack.startsWith("pf2e.")) {
        return loadJSON(`modules/${MODULE_ID}/lang/${language}/compendium/${pack}.json`);
    }
    if (!game.modules.get(ADDON_ID)?.active) return null;
    const setting = "enableAddonTranslations";
    if (game.settings.settings?.has(`${ADDON_ID}.${setting}`) && !game.settings.get(ADDON_ID, setting)) return null;
    return loadJSON(`modules/${ADDON_ID}/translation_addons/${language}/compendium/${pack}.json`);
}

function hasText(payload) {
    return payload && Object.keys(payload).some(key => key !== "name" && payload[key] != null);
}

function savedPolish(item) {
    const saved = item.flags?.[MODULE_ID]?.plPayload;
    return itemLanguage(item) === "en" && Array.isArray(saved) && saved.length ? saved : null;
}

export function canToggle(item) {
    if (!enabled("changeTranslation") || !canEdit(item)) return false;
    if (savedPolish(item)) return true;
    const source = compendiumSource(item, "Item");
    const payload = item.flags?.babele?.originalPayload;
    if (itemLanguage(item) === "en" || !hasText(payload)) return Boolean(source);

    // Najczęstszy przypadek nie wymaga ani odczytu katalogu, ani kopii dokumentu.
    const data = item._source ?? item;
    if (payload.description?.trim() && payload.description !== data.system?.description?.value) return true;
    const mapping = source && game.babele?.mappedCompendiumFor(source.pack)?.customMapping;
    if (!mapping) return Object.keys(payload).some(key => !["name", "description"].includes(key) && payload[key]);
    for (const { path, value, reference } of mappedTexts(data, mapping, payload)) {
        if (path !== "name" && typeof reference === "string" && reference.trim() && reference !== value) return true;
    }
    return false;
}

async function translatedTexts(item, target) {
    const source = compendiumSource(item, "Item");
    const api = game.babele;
    const pack = source && api.mappedCompendiumFor(source.pack);
    let mapping = pack?.customMapping;
    let payload = target === "en" && item.flags?.babele?.originalPayload;

    if (source && !hasText(payload)) {
        const catalog = target === "pl" && pack?.translation || await catalogFor(source.pack, target);
        payload = catalogEntry(catalog?.entries, item, source);
        mapping = catalog?.mapping ?? mapping;
    }
    if (!hasText(payload)) return null;

    // Dla osadzonych przedmiotów bez UUID używamy mapowania z eksportu PF2e.
    mapping ??= await loadJSON(`modules/${MODULE_ID}/lang/en/item-mapping.json`);
    if (!mapping) return null;
    const data = item.toObject();
    data.flags ??= {};
    data.flags.babele = { ...data.flags.babele, originalPayload: payload };
    const restored = api.rollbackDocument("Item", data, {
        pack: source?.pack,
        customMapping: mapping,
        ...(!pack && { runtime: { currentCompendium: { documentMappings: api.documentMappings } } })
    });
    if (!restored) return null;
    // Wbudowane mapowanie Babele uwzględnia opis również bez własnego wpisu.
    return mappedTexts(restored, { description: "system.description.value", ...mapping }, payload);
}

export async function changeTranslation(item) {
    if (pending.has(item) || !canToggle(item)) return;
    pending.add(item);
    try {
        const target = itemLanguage(item) === "en" ? "pl" : "en";
        const saved = savedPolish(item);
        const changes = saved ?? await translatedTexts(item, target);
        if (!changes) {
            ui.notifications.warn(`Brak danych przedmiotu w języku ${target.toUpperCase()}.`);
            return;
        }
        const backup = [];
        const update = textUpdate(item._source ?? item.toObject(), changes, { backup, restoring: Boolean(saved) });
        if (!backup.length && !saved) {
            ui.notifications.warn("Brak tekstów do przełączenia.");
            return;
        }
        // Jeden zapis obejmuje teksty i obie flagi. Nazwa przedmiotu pozostaje lokalna.
        update[`flags.${MODULE_ID}.plPayload`] = target === "en" ? backup : null;
        update[`flags.${MODULE_ID}.lang`] = target;
        await item.update(update);
        ui.notifications.info(`Przełączono język przedmiotu na ${target === "en" ? "angielski" : "polski"}.`);
    } catch (error) {
        console.error(MODULE_ID, error);
        ui.notifications.error("Nie udało się przełączyć języka przedmiotu.");
    } finally {
        pending.delete(item);
    }
}
