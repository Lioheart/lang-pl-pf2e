import { MODULE_ID, isPolish, sheetRoot } from "./common.js";

// PF2e rozpoznaje zasięg, ataki wręcz i akcje po angielskich kodach.
// Tłumaczymy ich prezentację, bez zapisywania wartości w dokumencie.
const actions = new Map();
for (const [glyph, label, ...aliases] of [
    ["F", "darmowa akcja", "0", "free", "akcja darmowa"],
    ["1", "1 akcja", "1"], ["2", "2 akcje", "2"], ["3", "3 akcje", "3"],
    ["1/2", "1 lub 2", "1 or 2", "1 to 2", "1 do 2"],
    ["1 – 3", "1 do 3", "1 to 3"],
    ["2/3", "2 lub 3", "2 or 3", "2 to 3", "2 do 3"],
    ["3,3", "2 rundy", "2 rounds", "2 to 2 rounds", "2 do 2 rund", "2 do 2 rundy"],
    ["R", "reakcja", "reaction"]
]) {
    for (const key of [label, ...aliases]) actions.set(key, { glyph, label });
}

function action(time) {
    return actions.get(String(time).trim().toLowerCase().replace(/[-\s]+/g, " "));
}

export function rangeLabel(value) {
    if (/^touch$/i.test(value)) return "dotyk";
    const match = /^([\d,]+)[ -]+(?:feet|ft)\b\.?(.*)$/i.exec(value);
    if (!match) return value;
    const feet = Number(match[1].replaceAll(",", ""));
    if (!Number.isFinite(feet)) return value;
    const extra = {
        " (see text)": " (patrz opis)",
        " (burst only)": " (tylko wybuch)",
        "; 10-foot radius, 60-foot tall cylinder": "; walec o promieniu 10 stóp i wysokości 60 stóp",
        "; 1 cube 20 feet on each side": "; sześcian o krawędzi 20 stóp"
    };
    const meters = (feet * 0.3).toLocaleString("pl-PL", { maximumFractionDigits: 1 });
    const unit = feet === 1 ? "stopa" : feet % 10 >= 2 && feet % 10 <= 4 && (feet % 100 < 12 || feet % 100 > 14)
        ? "stopy" : "stóp";
    return `${feet} ${unit}${feet ? ` (${meters} m)` : ""}${extra[match[2]] ?? match[2]}`;
}

function addGlyph(parent, spell) {
    if (!parent || !spell || spell.isRitual || parent.querySelector(".action-glyph")) return;
    const info = action(spell.system?.time?.value);
    if (!info) return;
    const span = document.createElement("span");
    span.className = "action-glyph";
    span.textContent = info.glyph;
    span.setAttribute("aria-label", info.label);
    const level = parent.querySelector(".level");
    if (level) level.before(span);
    else parent.append(" ", span);
}

function localizeSpellDetails(root) {
    const range = game.i18n.localize("PF2E.TraitRange");
    const cast = game.i18n.localize("PF2E.Item.Spell.Cast.Noun");
    for (const label of root.querySelectorAll(".item-block-line > span > strong")) {
        const key = label.textContent.trim();
        if (key === range || key === "Range") {
            const text = label.nextSibling;
            if (text?.nodeType !== Node.TEXT_NODE) continue;
            const value = text.data.trim().replace(/;$/, "");
            text.data = text.data.replace(value, () => rangeLabel(value));
        } else if (key === cast || key === "Cast") {
            const time = label.nextElementSibling;
            const info = action(time?.textContent);
            if (time && info) time.textContent = info.label;
        }
    }
}

Hooks.on("renderItemSheetPF2e", (sheet, html) => {
    const spell = sheet.document ?? sheet.item;
    const root = sheetRoot(html);
    if (!isPolish() || spell?.type !== "spell" || !root) return;
    addGlyph(root.querySelector(".sheet-header .details"), spell);
    if (spell.flags?.[MODULE_ID]?.lang === "en") return;
    localizeSpellDetails(root);

    for (const input of root.querySelectorAll('input[name$=".range.value"], input[name$=".time.value"]')) {
        const label = input.closest(".form-group")?.querySelector("label");
        const text = input.name.endsWith(".range.value") ? rangeLabel(input.value) : action(input.value)?.label;
        if (!text || text === input.value || !label || label.querySelector(".pf2e-pl-spell-hint")) continue;
        const hint = document.createElement("small");
        hint.className = "pf2e-pl-spell-hint";
        hint.textContent = text;
        label.append(hint);
    }
});

// PF2e wypełnia rozwijane opisy dopiero po kliknięciu nazwy zaklęcia.
const summaryObservers = new WeakMap();
Hooks.on("closeActorSheetPF2e", sheet => summaryObservers.get(sheet)?.disconnect());
Hooks.on("renderActorSheetPF2e", (sheet, html) => {
    summaryObservers.get(sheet)?.disconnect();
    const root = sheetRoot(html);
    if (!isPolish() || !root) return;
    const observer = new MutationObserver(records => {
        for (const { target } of records) localizeSpellDetails(target);
    });
    summaryObservers.set(sheet, observer);
    for (const row of root.querySelectorAll(".spell[data-item-id]")) {
        const spell = sheet.actor.items.get(row.dataset.itemId);
        addGlyph(row.querySelector(".item-name .name"), spell);
        if (spell?.flags?.[MODULE_ID]?.lang === "en") continue;
        const range = row.querySelector(".range");
        if (range) range.textContent = rangeLabel(range.textContent.trim());
        const summary = row.querySelector(".item-summary");
        if (summary) {
            localizeSpellDetails(summary);
            observer.observe(summary, { childList: true });
        }
    }
});

// Okno przygotowania to w PF2e 8 aplikacja Svelte, z własnymi danymi widoku.
Hooks.on("preRenderSpellPreparationApp", (app, context) => {
    if (!isPolish()) return;
    for (const group of context.state?.groups ?? []) {
        for (const row of group.spells) {
            const spell = app.actor.items.get(row.id);
            if (!row.glyph && !spell?.isRitual) row.glyph = action(spell?.system?.time?.value)?.glyph ?? "";
            if (row.range && spell?.flags?.[MODULE_ID]?.lang !== "en") row.range = rangeLabel(row.range);
        }
    }
});

Hooks.on("renderChatMessageHTML", async (message, root) => {
    if (!isPolish()) return;
    const origin = message.flags?.pf2e?.origin;
    if (origin?.type !== "spell") return;
    const title = root.querySelector("header.card-header h3");
    if (!title) return;
    try {
        const spell = message.item ?? (origin.uuid ? await fromUuid(origin.uuid) : null);
        if (spell?.flags?.[MODULE_ID]?.lang !== "en") localizeSpellDetails(root);
        addGlyph(title, spell);
    } catch (error) {
        // Stara wiadomość może odnosić się do usuniętego zaklęcia.
        localizeSpellDetails(root);
        console.debug(MODULE_ID, "Nie udało się odczytać zaklęcia.", error);
    }
});

export function completeSpellIndex(tab) {
    for (const row of tab.indexData ?? []) {
        if (row.actionGlyph) continue;
        // Od wersji 8.7.2 czas w indeksie jest dostępny jako opcja time:<slug>.
        const time = row.time?.value ?? Array.from(row.options ?? []).find(option => option.startsWith("time:"))?.slice(5);
        const info = action(time);
        if (info) row.actionGlyph = info.glyph;
    }
    const options = tab.filterData?.selects?.timefilter?.options ?? {};
    for (const key of Object.keys(options)) options[key] = action(key)?.label ?? options[key];
}

Hooks.once("ready", () => {
    if (!isPolish()) return;
    const tab = game.pf2e?.compendiumBrowser?.tabs?.spell;
    if (typeof tab?.loadData !== "function") return;
    completeSpellIndex(tab);
    // PF2e tworzy indeks wyszukiwania bezpośrednio po loadData, przed renderowaniem.
    const loadData = tab.loadData;
    tab.loadData = async function (...args) {
        const result = await loadData.apply(this, args);
        completeSpellIndex(this);
        return result;
    };
});
