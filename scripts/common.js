export const MODULE_ID = "lang-pl-pf2e";

export function isPolish() {
    return game.system?.id === "pf2e" && game.i18n?.lang === "pl";
}

export function enabled(key) {
    return isPolish() && game.settings.get(MODULE_ID, key);
}

export function itemLanguage(item) {
    return item?.flags?.[MODULE_ID]?.lang ?? item?.flags?.babele?.lang ?? "pl";
}

export function isUnidentified(item) {
    const status = item.system?.identification?.status;
    return item.isIdentified === false || item.system?.unidentified === true || Boolean(status && status !== "identified");
}

export function canEdit(doc) {
    return doc?.isOwner && !doc.limited && !doc.pack && !doc.parent?.pack && !isUnidentified(doc);
}

// Wpisy Babele mogą być indeksowane po ID lub po nazwie sprzed tłumaczenia.
export function catalogEntry(entries, doc, source) {
    if (!entries) return null;
    const babele = doc.flags?.babele;
    const index = source && game.packs.get(source.pack)?.index?.get(source.id);
    for (const key of [source?.id, doc.id, doc._id, babele?.originalName, babele?.originalPayload?.name,
        index?.originalName, index?.flags?.babele?.originalName, index?.name, doc.name]) {
        if (key && Object.hasOwn(entries, key)) return entries[key];
    }
    return null;
}

export function compendiumSource(document, type) {
    const candidates = [
        document._stats?.compendiumSource, document._source?._stats?.compendiumSource,
        document.flags?.core?.sourceId, document.sourceId
    ];
    for (const uuid of candidates) {
        if (typeof uuid !== "string") continue;
        // Również starsze UUID bez typu dokumentu. Osadzone przedmioty aktora
        // nie są samodzielnymi dokumentami w kompendium przedmiotów.
        const parts = /^Compendium\.([\w-]+\.[\w-]+)\.(?:(\w+)\.)?([\w-]+)$/.exec(uuid);
        if (parts && (!parts[2] || parts[2] === type)) return { pack: parts[1], id: parts[3] };
    }
    return null;
}
