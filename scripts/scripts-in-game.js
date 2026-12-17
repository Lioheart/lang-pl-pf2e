import { MODULE_ID, isPolish } from "./common.js";

const PARTY_ICON = `modules/${MODULE_ID}/static/party.png`;

function usesDefaultPartyIcon(actor) {
    return actor.type === "party" && actor.img === "systems/pf2e/icons/default-icons/party.svg";
}

// preCreate działa tylko u użytkownika tworzącego dokument, przed zapisem.
Hooks.on("preCreateActor", actor => {
    if (isPolish() && !actor.pack && usesDefaultPartyIcon(actor)) actor.updateSource({ img: PARTY_ICON });
});

Hooks.once("ready", async () => {
    if (!isPolish()) return;
    updatePauseStyle(game.settings.get(MODULE_ID, "custom-pause-workbench"));
    if (!game.user.isActiveGM) return;
    const updates = game.actors.contents.filter(usesDefaultPartyIcon)
        .map(actor => ({ _id: actor.id, img: PARTY_ICON }));
    if (!updates.length) return;
    try {
        await game.actors.documentClass.updateDocuments(updates);
    } catch (error) {
        console.error(MODULE_ID, "Nie udało się zmienić ikon drużyn.", error);
    }
});

export function updatePauseStyle(enabled) {
    if (!isPolish()) return;
    const external = ["xdy-pf2e-workbench", "pf2e-sundry-items"].some(id => game.modules.get(id)?.active);
    document.documentElement.dataset.pf2ePlPause = enabled ? (external ? "workbench" : "core") : "pathfinder";
}
