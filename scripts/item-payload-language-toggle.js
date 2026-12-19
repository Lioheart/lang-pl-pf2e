import { MODULE_ID, compendiumSource, isUnidentified } from "./common.js";

const ADDON_ID = "lang-pl-addons-pf2e";
const files = new Map();
const pending = new WeakSet();

async function loadJSON(path) {
    if (!files.has(path)) {
        files.set(path, fetch(foundry.utils.getRoute(path)).then(response => response.ok ? response.json() : null));
    }
    try {
        return await files.get(path);
    } catch (error) {
        files.delete(path);
        console.debug(MODULE_ID, path, error);
        return null;
    }
}

async function catalogFor(pack, language) {
    if (pack.startsWith("pf2e.")) {
        return loadJSON(`modules/${MODULE_ID}/lang/${language}/compendium/${pack}.json`);
    }
    if (!game.modules.get(ADDON_ID)?.active) return null;
    const setting = "enableAddonTranslations";
    if (game.settings.settings?.has(`${ADDON_ID}.${setting}`) && !game.settings.get(ADDON_ID, setting)) return null;
    return loadJSON(`modules/${ADDON_ID}/translation_addons/${language}/compendium/${pack}.json`);
}

function findEntry(catalog, item, source) {
    const babele = item.flags?.babele;
    const entries = catalog?.entries ?? {};
    for (const key of [source.id, babele?.originalName, babele?.originalPayload?.name, item._id, item.name]) {
        if (key && Object.hasOwn(entries, key)) return entries[key];
    }
    return null;
}

async function targetData(item, target) {
    const source = compendiumSource(item, "Item");
    const api = game.babele;
    const pack = source && api.mappedCompendiumFor(source.pack);
    let mapping = pack?.customMapping;
    let payload = target === "en" && item.flags?.babele?.originalPayload;

    // Starsze dokumenty mogą mieć tylko UUID albo oryginalną nazwę.
    if (source && (!payload || !Object.keys(payload).some(key => key !== "name"))) {
        const catalog = target === "pl" && pack?.translation || await catalogFor(source.pack, target);
        payload = findEntry(catalog, item, source);
        mapping = catalog?.mapping ?? mapping;
    }
    if (!payload || typeof payload !== "object") return null;

    // Również dla osadzonych przedmiotów bez UUID używamy mapowania wygenerowanego
    // przez pf2e.py. Babele potrzebuje kontekstu dla swoich wbudowanych konwerterów.
    if (!mapping) mapping = await loadJSON(`modules/${MODULE_ID}/lang/en/item-mapping.json`);
    const data = item.toObject();
    data.flags ??= {};
    data.flags.babele = { ...data.flags.babele, originalPayload: payload };
    return api.rollbackDocument("Item", data, {
        pack: source?.pack,
        customMapping: mapping,
        ...(!pack && { runtime: { currentCompendium: { documentMappings: api.documentMappings } } })
    });
}

// Zmiany dotyczą tylko tekstów. Zachowujemy nazwę główną, nazwy zagnieżdżone
// (np. warianty zaklęcia) są natomiast częścią przełączanego tłumaczenia.
function changedTexts(before, after, path, changes) {
    if (typeof before === "string" && typeof after === "string") {
        if (before !== after) changes.push({ path, value: after });
        return;
    }
    if (!before || !after || typeof before !== "object" || typeof after !== "object") return;
    for (const key of Object.keys(before)) {
        if (!key.includes(".") && Object.hasOwn(after, key)) {
            changedTexts(before[key], after[key], `${path}.${key}`, changes);
        }
    }
}

// Foundry wymaga podmiany całej tablicy. Odtwarzamy ją z bieżącego dokumentu,
// aby np. korekta wartości liczbowej reguły przetrwała powrót z EN do PL.
function prepareUpdate(data, changes) {
    const update = {};
    const backup = [];
    for (const { path, value } of changes) {
        if (typeof value !== "string" || !/^(?:system|effects)\./.test(path)) continue;
        const keys = path.split(".");
        let current = data;
        let arrayPath;
        for (const [index, key] of keys.entries()) {
            if (current == null || !Object.hasOwn(current, key) || key.startsWith("-=")) {
                current = undefined;
                break;
            }
            if (Array.isArray(current)) arrayPath ??= keys.slice(0, index).join(".");
            current = current[key];
        }
        if (typeof current !== "string" || current === value) continue;
        backup.push({ path, value: current });
        if (arrayPath) {
            update[arrayPath] ??= foundry.utils.deepClone(foundry.utils.getProperty(data, arrayPath));
            foundry.utils.setProperty(update[arrayPath], path.slice(arrayPath.length + 1), value);
        } else {
            update[path] = value;
        }
    }
    return { update, backup };
}

export async function changeTranslation(item) {
    if (pending.has(item) || !item.isOwner || item.pack) return;
    if (isUnidentified(item)) {
        ui.notifications.warn("Najpierw zidentyfikuj przedmiot.");
        return;
    }
    pending.add(item);
    try {
        const flags = item.flags?.[MODULE_ID];
        const current = flags?.lang ?? item.flags?.babele?.lang ?? "pl";
        const target = current === "pl" ? "en" : "pl";
        const changes = target === "pl" && Array.isArray(flags?.plPayload) ? flags.plPayload : [];
        if (!changes.length) {
            const translated = await targetData(item, target);
            if (!translated) {
                ui.notifications.warn(`Brak danych przedmiotu w języku ${target.toUpperCase()}.`);
                return;
            }
            const data = item.toObject();
            for (const key of ["system", "effects"]) changedTexts(data[key], translated[key], key, changes);
        }
        const { update, backup } = prepareUpdate(item.toObject(), changes);
        if (!backup.length) {
            ui.notifications.warn("Brak tekstów do przełączenia.");
            return;
        }
        // Jedna operacja zapobiega rozbieżności między treścią i flagą języka.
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
