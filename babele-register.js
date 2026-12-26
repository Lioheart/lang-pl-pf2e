import { MODULE_ID, isPolish } from "./scripts/common.js";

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

// Only fields explicitly mapped in a PL catalog can replace a value. Check
// the original first so newer PF2e data and local edits take precedence.
function matches(value, from) {
    if (typeof from !== "object" || from === null) return value === from;
    const checks = Object.entries(from);
    return checks.length > 0 && checks.every(([path, expected]) =>
        JSON.stringify(foundry.utils.getProperty(value, path)) === JSON.stringify(expected));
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
    // Embedded items in Babele have no language of their own.
    if (change && isPolish() && (!pack?.language || pack.language === "pl") && matches(value, change.from)) {
        return replace(value, change);
    }
}

export function pf2eRules(value, translation, _source, pack) {
    const localized = visit(value, fields.rules, translation, false);
    const changes = translation?.changes;
    if (!Array.isArray(changes) || !Array.isArray(value) || pack?.language !== "pl" || !isPolish()) return localized;
    // Apply related changes together, including removal of a rule (to: null).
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
