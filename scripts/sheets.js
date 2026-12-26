import { MODULE_ID, canEdit, catalogEntry, compendiumSource, enabled, isPolish, isUnidentified, itemLanguage } from "./common.js";
import { canToggle, changeTranslation } from "./item-payload-language-toggle.js";
import { mappedTexts, textUpdate } from "./text-fields.js";
import { renderActorSpells, renderSpell } from "./spells-glyph.js";

const anchors = {
    npc: [".image-container", "afterend"],
    hazard: [".sidebar", "afterbegin"],
    vehicle: [".char-name", "afterend"]
};

function originalName(doc, root, actor = false) {
    const original = doc.flags?.babele?.originalName || doc.flags?.babele?.originalPayload?.name;
    if (!original || !enabled("dual-language-names")) return;
    const input = root.querySelector('input[name="name"]');
    if (original === (input?.value ?? doc.name) || root.querySelector(".pf2e-pl-original-name")) return;
    const label = document.createElement("div");
    label.className = "pf2e-pl-original-name";
    label.lang = "en";
    label.textContent = original;
    if (actor) {
        const [selector, position] = anchors[doc.type] ?? [];
        if (selector) root.querySelector(selector)?.insertAdjacentElement(position, label);
    } else if (input) {
        const group = document.createElement("div");
        group.className = "pf2e-pl-item-name";
        input.replaceWith(group);
        group.append(input, label);
    }
}

// Starsze kopie kart w świecie nie mają tłumaczenia system.items w Babele.
// Wymieniamy tylko oryginalny podpis w widoku, zachowując własne nazwy gracza.
function renderLegacyGrants(root) {
    for (const row of root.querySelectorAll(".item-refs li[data-item-uuid]")) {
        const source = compendiumSource({ sourceId: row.dataset.itemUuid }, "Item");
        const entry = source && game.packs.get(source.pack)?.index?.get(source.id);
        const original = entry?.originalName ?? entry?.flags?.babele?.originalName;
        if (!original || !entry.name || original === entry.name) continue;
        const label = row.querySelector("a.name")?.firstChild;
        if (label?.data?.trim() === original) label.data = entry.name;
    }
}

// PF2e porównuje system.overrides z kluczami aktywnych stanów aktora.
// Listę w panelu bocznym lokalizujemy bez zmiany tych kluczy.
function renderOverrides(item, root) {
    const overrides = item.system.overrides;
    if (!overrides?.length) return;
    for (const tag of root.querySelectorAll(".item-summary + ol.item-tags > li.tag")) {
        const slug = tag.textContent.trim();
        if (!overrides.includes(slug)) continue;
        const key = `PF2E.condition.${slug}.name`;
        const name = game.i18n.localize(key);
        if (name && name !== key) tag.textContent = name;
    }
}

// Karty PF2e 8 nadal używają ApplicationV1. W zależności od okna dostajemy
// element DOM lub obiekt jQuery.
Hooks.on("renderItemSheetPF2e", (sheet, html) => {
    const item = sheet.document ?? sheet.item ?? sheet.object;
    const root = html?.querySelector ? html : html?.[0];
    if (!isPolish() || !root || !item || item.limited || isUnidentified(item)) return;
    originalName(item, root);
    if (item.type === "spell") renderSpell(item, root);
    if (itemLanguage(item) === "en") return;
    if (item.type === "condition") renderOverrides(item, root);
    if (["ancestry", "background", "class"].includes(item.type) && !item.flags?.babele?.originalPayload?.grantedItems) {
        renderLegacyGrants(root);
    }
});

Hooks.on("renderActorSheetPF2e", (sheet, html) => {
    const actor = sheet.actor ?? sheet.document ?? sheet.object;
    const root = html?.querySelector ? html : html?.[0];
    if (!isPolish() || !root || !actor || actor.limited) return;
    if (anchors[actor.type]) originalName(actor, root, true);
    renderActorSpells(sheet, actor, root);
});

Hooks.on("getItemSheetPF2eHeaderButtons", (sheet, buttons) => {
    const item = sheet.document ?? sheet.item;
    if (!sheet.isEditable || !canToggle(item)) return;
    buttons.unshift({
        class: "pf2e-pl-toggle", icon: "fa-solid fa-language", label: "PL / EN",
        onclick: () => changeTranslation(item)
    });
});

Hooks.on("getActorSheetPF2eHeaderButtons", (sheet, buttons) => {
    const actor = sheet.actor ?? sheet.document;
    if (!sheet.isEditable || !canEdit(actor) || !enabled("refreshActor") || ["character", "party"].includes(actor.type)) return;
    const source = compendiumSource(actor, "Actor");
    if (!source) return;
    buttons.unshift({
        class: "pf2e-pl-refresh", icon: "fa-solid fa-arrows-rotate", label: "Odśwież tłumaczenie",
        onclick: () => refreshActor(actor, source)
    });
});

const refreshing = new WeakSet();
const itemFields = { name: "name", description: "system.description.value", gmNote: "system.description.gm" };

async function itemTranslation(item, { entry, mapping, payload, spells }) {
    if (itemLanguage(item) === "en" || isUnidentified(item)) return;
    let translated = entry.items?.get(item.id);
    let fields = mapping.items?.mapping;
    let texts = translated && catalogEntry(payload?.items, translated);
    // Kilka przygotowanych kopii tego samego zaklęcia wymaga jednego pobrania.
    if (item.type === "spell" && !translated?.flags?.babele?.translated) {
        const source = compendiumSource(item, "Item");
        if (!source) return;
        const key = source.pack + "." + source.id;
        if (!spells.has(key)) spells.set(key, game.packs.get(source.pack)?.getDocument(source.id));
        translated = await spells.get(key);
        if (!translated) return;
        const pack = game.babele.mappedCompendiumFor(source.pack);
        fields = pack?.customMapping;
        texts = catalogEntry(pack?.translation?.entries, translated, source);
    }
    if (!translated?.flags?.babele?.translated || translated.type !== item.type || isUnidentified(translated)) return;
    const changes = mappedTexts(translated._source ?? translated, fields ?? itemFields, texts);
    const update = textUpdate(item._source ?? item, changes, { includeName: true });
    if (Object.keys(update).length) return { _id: item.id, ...update };
}

async function refreshActor(actor, source) {
    if (refreshing.has(actor) || !canEdit(actor) || !enabled("refreshActor")) return;
    refreshing.add(actor);
    try {
        const entry = await game.packs.get(source.pack)?.getDocument(source.id);
        const pack = game.babele.mappedCompendiumFor(source.pack);
        const mapping = pack?.customMapping;
        if (!entry || entry.type !== actor.type || !mapping || !entry.flags?.babele?.hasTranslation) {
            ui.notifications.warn("W kompendium nie ma tłumaczenia tego aktora.");
            return;
        }
        const payload = catalogEntry(pack.translation?.entries, entry, source);
        const context = { entry, mapping, payload, spells: new Map() };
        const items = await Promise.all(actor.items.map(item => itemTranslation(item, context)));
        const itemUpdates = items.filter(Boolean);
        const rename = game.user.isGM && game.settings.get(MODULE_ID, "refreshActorName");
        const sheetData = actor._source ?? actor;
        const update = textUpdate(sheetData, mappedTexts(entry._source ?? entry, mapping, payload));
        const tokenName = payload?.tokenName || entry.name;
        if (rename) {
            if (actor.name !== entry.name) update.name = entry.name;
            if (actor.prototypeToken?.name !== tokenName) update["prototypeToken.name"] = tokenName;
        }
        if (Object.keys(update).length) await actor.update(update);
        if (itemUpdates.length) await actor.updateEmbeddedDocuments("Item", itemUpdates);

        const scene = game.scenes.viewed;
        if (rename && scene) {
            const tokens = scene.tokens.filter(token => token.name !== tokenName && (actor.isToken
                ? token.id === actor.token.id
                : token.actorId === actor.id));
            if (tokens.length) {
                await scene.updateEmbeddedDocuments("Token", tokens.map(token => ({ _id: token.id, name: tokenName })));
            }
        }
        ui.notifications.info("Odświeżono tłumaczenie aktora.");
    } catch (error) {
        console.error(MODULE_ID, error);
        ui.notifications.error("Nie udało się odświeżyć tłumaczenia aktora.");
    } finally {
        refreshing.delete(actor);
    }
}
