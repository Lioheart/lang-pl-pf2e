// Wspólna lista pól tekstowych dla Babele, odświeżania aktora i przełącznika PL / EN.
// W oryginalnym tekście zapisanym przez Babele nie mogą znaleźć się statystyki.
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
    for (const key of Object.keys(translations ?? source)) {
        if (["__proto__", "constructor", "prototype"].includes(key) || !Object.hasOwn(source, key)) continue;
        const text = visit(source[key], predicate, translations?.[key], extract, path ? `${path}.${key}` : key);
        if (text === undefined) continue;
        // W eksporcie zachowujemy indeksy oryginalnej tablicy.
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

export function translateCollection(field, value, translation) {
    const allowed = fields[field];
    return allowed && visit(value, allowed, translation, false);
}

export function pf2eText(value, translation, _source, _pack, _all, _runtime, params) {
    return translateCollection(paths[params?.path], value, translation);
}

pf2eText.extract = (value, _source, _pack, { field }) => {
    const allowed = fields[field];
    return allowed && visit(value, allowed, undefined, true);
};

// Odczytujemy wyłącznie teksty. Reguła może zawierać obok siebie np. etykietę
// i formułę rzutu. Obie są napisami, ale do zapisu nadaje się tylko etykieta.
function* textLeaves(value, path, reference) {
    if (typeof value === "string") {
        yield { path, value, reference };
    } else if (value && typeof value === "object") {
        for (const [key, nested] of Object.entries(value)) yield* textLeaves(nested, path + "." + key, reference?.[key]);
    }
}

export function* mappedTexts(data, mapping, payload, prefix = "") {
    for (const [field, spec] of Object.entries(mapping)) {
        if (payload && payload[field] == null) continue;
        const path = typeof spec === "string" ? spec : spec.path;
        const fullPath = prefix + path;
        if (fullPath !== "name" && !fullPath.startsWith("system.")) continue;
        const value = foundry.utils.getProperty(data, path);
        if (typeof spec === "string") {
            if (typeof value === "string") yield { path: fullPath, value, reference: payload?.[field] };
        } else if (spec.converter === "pf2eText" || spec.converter === "pf2eRules") {
            if (fields[field]) {
                const texts = visit(value, fields[field], payload?.[field], true);
                yield* textLeaves(texts, fullPath, payload?.[field]);
            }
        } else if (spec.converter === "structured" && (spec.mapping || spec.valuePath === "name")) {
            for (const [key, row] of Object.entries(value ?? {})) {
                if (!row || key.includes(".") || (payload && !payload[field][key])) continue;
                const rowPath = fullPath + "." + key + ".";
                const reference = payload?.[field]?.[key];
                if (spec.valuePath === "name") {
                    if (typeof row.name === "string") yield { path: rowPath + "name", value: row.name, reference };
                } else {
                    yield* mappedTexts(row, spec.mapping, reference, rowPath);
                }
            }
        }
    }
}

// Foundry zapisuje tablice w całości. Kopiujemy każdą zmienioną tablicę
// tylko raz i tylko z bieżącego dokumentu, zachowując lokalne modyfikatory.
export function textUpdate(data, changes, { includeName = false, backup, restoring = false } = {}) {
    const update = {};
    for (const { path, value } of changes) {
        if (typeof path !== "string" || typeof value !== "string") continue;
        if (!restoring && !value.trim()) continue;
        if (!(includeName && path === "name") && !/^(?:system|effects)\./.test(path)) continue;
        if (path.startsWith("system.rules.") && !fields.rules.test(path.slice("system.rules.".length))) continue;
        const keys = path.split(".");
        if (keys.some(key => !key || key.startsWith("-=") || ["__proto__", "constructor", "prototype"].includes(key))) continue;
        let current = data;
        let arrayPath;
        for (const [index, key] of keys.entries()) {
            if (current == null || !Object.hasOwn(current, key)) {
                current = undefined;
                break;
            }
            if (Array.isArray(current)) arrayPath ??= keys.slice(0, index).join(".");
            current = current[key];
        }
        if (current === value) continue;
        // Nie twórz wariantu zaklęcia, reguły lub umiejętności, której nie ma na karcie.
        if (typeof current !== "string" && (backup || current !== undefined || arrayPath ||
            /^system\.(?:items|skills|overlays|heightening|rules)\./.test(path) || /\.\d+\./.test(path))) continue;
        backup?.push({ path, value: current });
        if (arrayPath) {
            update[arrayPath] ??= foundry.utils.deepClone(foundry.utils.getProperty(data, arrayPath));
            foundry.utils.setProperty(update[arrayPath], path.slice(arrayPath.length + 1), value);
        } else {
            update[path] = value;
        }
    }
    return update;
}
