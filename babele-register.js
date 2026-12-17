import { MODULE_ID } from "./scripts/common.js";

// The same filters apply to translations and to Babele's originalPayload.
// Never copy a predicate, selector, roll option, formula or statistic into it.
const fields = {
    rules: /^\d+\.(?:label|text|title|prompt|relabel|allowedDrops\.label|(?:choices|suboptions)\.\d+\.label|overrides\.strikes\.[^.]+\.label)$/,
    skills: /^[^.]+\.(?:note|special\.\d+\.label)$/,
    skillVariants: /^\d+\.label$/,
    prerequisites: /^\d+\.value$/,
    trainedLore: /^\d+$/,
    badges: /^\d+$/
};

function visit(source, predicate, translations, extract, path = "") {
    if (typeof source === "string") {
        if (!predicate.test(path)) return undefined;
        if (extract) return source;
        return typeof translations === "string" && translations.trim() ? translations : undefined;
    }
    if (!source || typeof source !== "object") return undefined;
    if (!extract && (!translations || typeof translations !== "object")) return undefined;

    let result;
    for (const key of Object.keys(extract ? source : translations)) {
        if (["__proto__", "constructor", "prototype"].includes(key) || !Object.hasOwn(source, key)) continue;
        const text = visit(source[key], predicate, translations?.[key], extract, path ? `${path}.${key}` : key);
        if (text === undefined) continue;
        // A sparse object preserves the original indexes in exported translation data.
        result ??= extract ? {} : Array.isArray(source) ? source.slice() : { ...source };
        result[key] = text;
    }
    return result;
}

const paths = {
    "system.rules": "rules",
    "system.skills": "skills",
    "system.variants": "skillVariants",
    "system.prerequisites.value": "prerequisites",
    "system.trainedSkills.lore": "trainedLore",
    "system.badge.labels": "badges"
};

export function pf2eText(value, translation, _source, _pack, _all, _runtime, params) {
    const allowed = fields[paths[params?.path]];
    return allowed && visit(value, allowed, translation, false);
}

pf2eText.extract = (value, _source, _pack, { field }) => {
    const allowed = fields[field];
    return allowed && visit(value, allowed, undefined, true);
};

Hooks.once("babele.init", (babele) => {
    if (game.system.id !== "pf2e") return;
    const dirs = ["lang/pl/compendium"];
    // The standalone module owns its setting for opting out of add-on translations.
    if (!game.modules.get("lang-pl-addons-pf2e")?.active) dirs.push("addons/pl/compendium");
    babele.register({ module: MODULE_ID, lang: "pl", dirs });
    babele.registerConverters({ pf2eText });
});
