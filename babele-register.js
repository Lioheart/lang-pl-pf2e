import { MODULE_ID, isPolish } from "./scripts/common.js";
import { pf2eText, translateCollection } from "./scripts/text-fields.js";

export { pf2eText };

// Nakładaj zmiany z katalogu PL tylko na pasującą wersję danych PF2e.
function matches(value, from) {
    if (typeof from !== "object" || from === null) return value === from;
    const checks = Object.entries(from);
    return checks.length > 0 && checks.every(([path, expected]) => {
        const actual = foundry.utils.getProperty(value, path);
        return actual === expected || (expected && typeof expected === "object" &&
            JSON.stringify(actual) === JSON.stringify(expected));
    });
}

function replace(value, { from, to }) {
    if (typeof value !== "object" || to === null) return to;
    const result = structuredClone(value);
    for (const [path, replacement] of Object.entries(to)) {
        if (Object.hasOwn(from, path)) foundry.utils.setProperty(result, path, structuredClone(replacement));
    }
    return result;
}

export function pf2eValue(value, change, _source, pack) {
    // Osadzone przedmioty w Babele mogą dziedziczyć język aktora.
    if (change && isPolish() && (!pack?.language || pack.language === "pl") && matches(value, change.from)) {
        return replace(value, change);
    }
}

export function pf2eRules(value, translation, _source, pack) {
    const localized = translateCollection("rules", value, translation);
    const changes = translation?.changes;
    if (!Array.isArray(changes) || !Array.isArray(value) || pack?.language !== "pl" || !isPolish()) return localized;
    // Wszystkie powiązane zmiany muszą pasować, także usunięcie reguły (to: null).
    const edits = value.map(rule => changes.find(change => change.from?.key && matches(rule, change.from)));
    if (!changes.every(change => edits.includes(change))) return localized;
    return (localized ?? value).map((rule, i) => edits[i] ? replace(rule, edits[i]) : rule)
        .filter(rule => rule !== null);
}

pf2eRules.extract = pf2eText.extract;

Hooks.once("babele.init", (babele) => {
    if (game.system.id !== "pf2e") return;
    babele.register({ module: MODULE_ID, lang: "pl", dirs: ["lang/pl/compendium"] });
    babele.registerConverters({ pf2eText, pf2eRules, pf2eValue });
});
