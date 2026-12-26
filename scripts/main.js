import { MODULE_ID, isPolish } from "./common.js";
import "./sheets.js";

Hooks.on("i18nInit", () => {
    if (!isPolish()) return;
    const { translations } = game.i18n;
    // Foundry najpierw sprawdza klucz dosłowny, potem ścieżkę w słowniku.
    // Dzięki temu PF2E.Background.Favored pozostaje dostępne.
    if (translations.PF2E?.Background && typeof translations.PF2E.Background === "object" &&
        typeof translations.TYPES?.Item?.background === "string") {
        translations["PF2E.Background"] ??= translations.TYPES.Item.background;
    }
});

Hooks.once("init", () => {
    if (game.system.id !== "pf2e") return;
    function register(key, name, hint, options = {}) {
        game.settings.register(MODULE_ID, key, {
            name, hint, type: Boolean, scope: "world", restricted: true, config: true, default: true,
            ...options
        });
    }
    register("dual-language-names", "Nazwa oryginalna",
        "Pokazuje nazwę angielską na kartach przedmiotów, BN-ów, zagrożeń i pojazdów.");
    register("changeTranslation", "Przełączanie języka przedmiotu",
        "Pozwala przełączać treść karty między polskim i angielskim. Nazwa przedmiotu pozostaje bez zmian.");
    register("refreshActor", "Odświeżanie tłumaczenia aktora",
        "Dodaje na karcie aktora przycisk pobierania tekstów z kompendium.");
    register("refreshActorName", "Odświeżanie nazw aktora i żetonów",
        "Podczas odświeżania tłumaczenia zmienia także nazwę aktora oraz jego żetonów na bieżącej scenie.",
        { scope: "client", default: false });
    register("custom-pause-workbench", "Obraz pauzy z PF2e Workbench lub Sundry",
        "Pozwala tym modułom ustawiać obraz pauzy. Gdy oba są wyłączone, używa obrazu Foundry.",
        { default: false, onChange: updatePauseStyle });
});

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
    const { dataset } = document.documentElement;
    if (!isPolish()) {
        delete dataset.pf2ePlPause;
        return;
    }
    const external = enabled && ["xdy-pf2e-workbench", "sundry"].some(id => game.modules.get(id)?.active);
    dataset.pf2ePlPause = external ? "external" : enabled ? "core" : "pathfinder";
}
