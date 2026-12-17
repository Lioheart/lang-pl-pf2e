import { MODULE_ID, isPolish, isUnidentified, sheetRoot } from "./common.js";

const actorAnchors = {
    npc: [".image-container", "afterend"],
    hazard: [".sidebar", "afterbegin"],
    vehicle: [".char-name", "afterend"]
};

function addOriginalName(sheet, html) {
    if (!isPolish() || !game.settings.get(MODULE_ID, "dual-language-names")) return;
    const doc = sheet.document ?? sheet.object;
    const root = sheetRoot(html);
    if (!root || !doc || doc.limited || isUnidentified(doc)) return;
    const original = doc.flags?.babele?.originalName || doc.flags?.babele?.originalPayload?.name;
    const input = root.querySelector('input[name="name"]');
    if (!original || original === (input?.value ?? doc.name) || root.querySelector(".pf2e-pl-original-name")) return;

    const label = document.createElement("div");
    label.className = "pf2e-pl-original-name";
    label.lang = "en";
    label.textContent = original;
    if (doc.documentName === "Actor") {
        const [selector, position] = actorAnchors[doc.type] ?? [];
        if (selector) root.querySelector(selector)?.insertAdjacentElement(position, label);
    } else if (input) {
        const group = document.createElement("div");
        group.className = "pf2e-pl-item-name";
        input.replaceWith(group);
        group.append(input, label);
    }
}

Hooks.on("renderItemSheetPF2e", addOriginalName);
Hooks.on("renderActorSheetPF2e", addOriginalName);
