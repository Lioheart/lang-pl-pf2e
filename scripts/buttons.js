import { MODULE_ID, compendiumSource, isPolish, isUnidentified } from "./common.js";
import { changeTranslation } from "./item-payload-language-toggle.js";

// Standardowe karty przedmiotów i aktorów PF2e 8 nadal dziedziczą po ApplicationV1.
Hooks.on("getItemSheetPF2eHeaderButtons", (sheet, buttons) => {
    const item = sheet.document;
    if (!isPolish() || !sheet.isEditable || item.pack || isUnidentified(item)) return;
    if (!game.settings.get(MODULE_ID, "changeTranslation")) return;
    const flags = item.flags?.[MODULE_ID];
    const canRestore = flags?.lang === "en" && flags.plPayload?.length;
    if (!canRestore && !item.flags?.babele?.originalPayload && !compendiumSource(item, "Item")) return;
    buttons.unshift({
        class: "pf2e-pl-toggle", icon: "fa-solid fa-language", label: "PL / EN",
        onclick: () => changeTranslation(item)
    });
});

Hooks.on("getActorSheetPF2eHeaderButtons", (sheet, buttons) => {
    const actor = sheet.actor;
    if (!isPolish() || !sheet.isEditable || actor.pack || ["character", "party"].includes(actor.type)) return;
    if (!game.settings.get(MODULE_ID, "refreshActor")) return;
    const source = compendiumSource(actor, "Actor");
    if (!source) return;
    buttons.unshift({
        class: "pf2e-pl-refresh", icon: "fa-solid fa-arrows-rotate", label: "Odśwież tłumaczenie",
        onclick: () => refreshActor(actor, source)
    });
});

async function itemTranslation(item, entry) {
    if (item.flags?.[MODULE_ID]?.lang === "en" || isUnidentified(item)) return;
    const source = compendiumSource(item, "Item");
    let translated = entry.items.get(item.id);
    if (item.type === "spell" && source && !translated?.flags?.babele?.translated) {
        translated = await game.packs.get(source.pack)?.getDocument(source.id) ?? translated;
    }
    if (translated?.type !== item.type || !translated.flags?.babele?.translated) return;
    const update = {};
    for (const path of ["name", "system.description.value", "system.description.gm"]) {
        const value = foundry.utils.getProperty(translated, path);
        if (value && value !== foundry.utils.getProperty(item, path)) update[path] = value;
    }
    if (Object.keys(update).length) return { _id: item.id, ...update };
}

async function refreshActor(actor, source) {
    try {
        const entry = await game.packs.get(source.pack)?.getDocument(source.id);
        const mapping = game.babele.mappedCompendiumFor(source.pack)?.customMapping;
        if (!entry || entry.type !== actor.type || !mapping || !entry.flags?.babele?.hasTranslation) {
            ui.notifications.warn("W kompendium nie ma tłumaczenia tego aktora.");
            return;
        }

        // Nie kopiujemy całego aktora. Zachowujemy m.in. PW, grafikę, folder i własne przedmioty.
        const update = {};
        for (const field of Object.values(mapping)) {
            if (typeof field !== "string" || !field.startsWith("system.")) continue;
            const value = foundry.utils.getProperty(entry, field);
            if (value && typeof value === "string" && value !== foundry.utils.getProperty(actor, field)) {
                update[field] = value;
            }
        }
        const rename = game.user.isGM && game.settings.get(MODULE_ID, "refreshActorName");
        if (rename) {
            update.name = entry.name;
            update["prototypeToken.name"] = entry.name;
        }
        const items = await Promise.all(actor.items.map(item => itemTranslation(item, entry)));
        const itemUpdates = items.filter(Boolean);
        if (Object.keys(update).length) await actor.update(update);
        if (itemUpdates.length) await actor.updateEmbeddedDocuments("Item", itemUpdates);

        const scene = game.scenes.viewed;
        if (rename && scene) {
            const tokens = scene.tokens.filter(token => actor.isToken
                ? token.id === actor.token.id
                : token.actorId === actor.id);
            if (tokens.length) {
                await scene.updateEmbeddedDocuments("Token", tokens.map(token => ({ _id: token.id, name: entry.name })));
            }
        }
        ui.notifications.info("Odświeżono tłumaczenie aktora.");
    } catch (error) {
        console.error(MODULE_ID, error);
        ui.notifications.error("Nie udało się odświeżyć tłumaczenia aktora.");
    }
}
