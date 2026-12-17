import { MODULE_ID } from "./common.js";
import { updatePauseStyle } from "./scripts-in-game.js";
import "./original-name.js";
import "./buttons.js";
import "./spells-glyph.js";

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
