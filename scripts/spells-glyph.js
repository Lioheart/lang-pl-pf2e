import { MODULE_ID, isPolish, itemLanguage } from "./common.js";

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
    const info = { glyph, label };
    for (const key of [label, ...aliases]) actions.set(key, info);
}

function action(time) {
    if (time == null) return;
    return actions.get(String(time).trim().toLowerCase().replace(/[-\s]+/g, " "));
}

const distance = new Intl.NumberFormat("pl-PL", { maximumFractionDigits: 1 });

function unitForm(n) {
    if (n === 1) return 0;
    return n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 12 || n % 100 > 14) ? 1 : 2;
}

const feetForms = ["stopa", "stopy", "stóp"];
const extra = {
    " (see text)": " (patrz opis)",
    " (burst only)": " (tylko wybuch)",
    "; 10-foot radius, 60-foot tall cylinder": "; walec o promieniu 10 stóp i wysokości 60 stóp",
    "; 1 cube 20 feet on each side": "; sześcian o krawędzi 20 stóp"
};

export function rangeLabel(value) {
    if (!value) return value;
    if (/^touch$/i.test(value)) return "dotyk";
    const match = /^([\d,]+)[ -]+(?:feet|foot|ft)\b\.?(.*)$/i.exec(value);
    if (!match) return value;
    const feet = Number(match[1].replaceAll(",", ""));
    if (!Number.isFinite(feet)) return value;
    const meters = distance.format(feet * 0.3);
    const unit = feetForms[unitForm(feet)];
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
    const labels = root.querySelectorAll(".item-block-line > span > strong");
    if (!labels.length) return;
    const range = game.i18n.localize("PF2E.TraitRange");
    const cast = game.i18n.localize("PF2E.Item.Spell.Cast.Noun");
    for (const label of labels) {
        const key = label.textContent.trim();
        if (key === range || key === "Range") {
            const text = label.nextSibling;
            if (text?.nodeType !== Node.TEXT_NODE) continue;
            const value = text.data.trim().replace(/;$/, "");
            const localized = rangeLabel(value);
            if (value !== localized) text.data = text.data.replace(value, () => localized);
        } else if (key === cast || key === "Cast") {
            const time = label.nextElementSibling;
            const info = action(time?.textContent);
            if (info && time.textContent !== info.label) time.textContent = info.label;
        }
    }
}

// Foundry zbiera cały formularz także przy zmianie pojedynczego, innego pola.
// FormDataExtended emituje formdata przed zapisem. Oddajemy wówczas kod PF2e
// tylko dla niezmienionych wartości, które sami wyświetliliśmy po polsku.
const spellFields = new WeakMap();
function preserveSpellCodes(event) {
    for (const input of event.currentTarget.elements) {
        const shown = spellFields.get(input);
        if (shown && event.formData.get(input.name) === shown.label) {
            event.formData.set(input.name, shown.code);
        }
    }
}

function showSpellField(input) {
    const code = input.value;
    const label = input.name.endsWith(".range.value") ? rangeLabel(code) : action(code)?.label;
    if (!label || label === code) return;
    spellFields.set(input, { code, label });
    input.value = label;
}

function editSpellField({ currentTarget: input }) {
    const shown = spellFields.get(input);
    if (shown && input.value === shown.label) input.value = shown.code;
    spellFields.delete(input);
}

function finishSpellEdit({ currentTarget: input }) {
    showSpellField(input);
}

export function renderSpell(spell, root) {
    addGlyph(root.querySelector(".sheet-header .details"), spell);
    if (itemLanguage(spell) === "en") return;
    localizeSpellDetails(root);
    for (const input of root.querySelectorAll('input[name$=".range.value"], input[name$=".time.value"]')) {
        if (!spellFields.has(input) && !input.matches(":focus")) showSpellField(input);
        input.form?.addEventListener("formdata", preserveSpellCodes);
        if (input.disabled || input.readOnly) continue;
        input.addEventListener("focus", editSpellField);
        input.addEventListener("blur", finishSpellEdit);
    }
}

// PF2e wypełnia rozwijane opisy dopiero po kliknięciu nazwy zaklęcia.
const summaryObservers = new WeakMap();
function disconnectSummaries(sheet) {
    summaryObservers.get(sheet)?.disconnect();
    summaryObservers.delete(sheet);
}
Hooks.on("closeActorSheetPF2e", disconnectSummaries);

export function renderActorSpells(sheet, actor, root) {
    disconnectSummaries(sheet);
    let observer;
    for (const row of root.querySelectorAll(".spell[data-item-id]")) {
        const spell = actor.items.get(row.dataset.itemId);
        addGlyph(row.querySelector(".item-name .name"), spell);
        if (itemLanguage(spell) === "en") continue;
        const range = row.querySelector(".range");
        if (range) {
            const value = range.textContent.trim();
            const localized = rangeLabel(value);
            if (value !== localized) range.textContent = localized;
        }
        const summary = row.querySelector(".item-summary");
        if (!summary) continue;
        if (summary.childElementCount) localizeSpellDetails(summary);
        observer ??= new MutationObserver(records => {
            for (const record of records) {
                if (record.addedNodes.length) localizeSpellDetails(record.target);
            }
        });
        observer.observe(summary, { childList: true });
    }
    if (observer) summaryObservers.set(sheet, observer);
}

// Okno przygotowania to w PF2e 8 aplikacja Svelte, z własnymi danymi widoku.
Hooks.on("preRenderSpellPreparationApp", (app, context) => {
    if (!isPolish()) return;
    for (const group of context.state?.groups ?? []) {
        for (const row of group.spells ?? []) {
            const spell = app.actor.items.get(row.id);
            if (!row.glyph && !spell?.isRitual) row.glyph = action(spell?.system?.time?.value)?.glyph ?? "";
            if (row.range && itemLanguage(spell) !== "en") row.range = rangeLabel(row.range);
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
        if (itemLanguage(spell) !== "en") localizeSpellDetails(root);
        addGlyph(title, spell);
    } catch (error) {
        // Stara wiadomość może odnosić się do usuniętego zaklęcia.
        localizeSpellDetails(root);
        console.debug(MODULE_ID, "Nie udało się odczytać zaklęcia.", error);
    }
});

// Klucze filtrów służą też do wyszukiwania. Poprawiamy tylko podpisy.
const units = {
    minute: ["minuta", "minuty", "minut"], hour: ["godzina", "godziny", "godzin"],
    day: ["dzień", "dni", "dni"], week: ["tydzień", "tygodnie", "tygodni"]
};

function timeLabel(key, fallback) {
    const info = action(key);
    if (info) return info.label;
    const match = /^(\d+)[ -](minute|hour|day|week)s?$/.exec(key);
    if (!match) return String(fallback).replace(/^(\d+)-(?=\p{L})/u, "$1 ");
    const n = Number(match[1]);
    return n + " " + units[match[2]][unitForm(n)];
}

export function completeSpellIndex(tab) {
    for (const row of tab.indexData ?? []) {
        if (row.actionGlyph || row.options?.has?.("category:ritual")) continue;
        let time = row.time?.value;
        if (time == null) {
            for (const option of row.options ?? []) {
                if (option.startsWith("time:")) {
                    time = option.slice(5);
                    break;
                }
            }
        }
        const info = action(time);
        if (info) row.actionGlyph = info.glyph;
    }
    for (const filter of [tab.filterData, tab.defaultFilterData]) {
        const options = filter?.selects?.timefilter?.options;
        if (!options) continue;
        for (const key of Object.keys(options)) options[key] = timeLabel(key, options[key]);
    }
}

const installed = new WeakSet();
function prepareBrowser() {
    if (!isPolish()) return;
    const tab = game.pf2e?.compendiumBrowser?.tabs?.spell;
    if (typeof tab?.loadData !== "function" || installed.has(tab)) return;
    installed.add(tab);
    completeSpellIndex(tab);
    // PF2e buduje indeks wyszukiwania zaraz po loadData, przed renderowaniem.
    const loadData = tab.loadData;
    tab.loadData = async function (...args) {
        const result = await loadData.apply(this, args);
        if (isPolish()) completeSpellIndex(this);
        return result;
    };
}

Hooks.once("ready", prepareBrowser);
Hooks.once("babele.ready", prepareBrowser);
