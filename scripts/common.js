export const MODULE_ID = "lang-pl-pf2e";

export function isPolish() {
    return game.system.id === "pf2e" && game.i18n.lang === "pl";
}

export function sheetRoot(html) {
    // PF2e 8 nadal używa kart ApplicationV1. Okna Svelte i czat v14 przekazują HTMLElement.
    return html?.querySelector ? html : html?.[0];
}

export function isUnidentified(item) {
    const status = item.system?.identification?.status;
    return item.isIdentified === false || Boolean(status && status !== "identified");
}

export function compendiumSource(document, type) {
    const candidates = [
        document._stats?.compendiumSource, document._source?._stats?.compendiumSource,
        document.flags?.core?.sourceId, document.sourceId
    ];
    for (const uuid of candidates) {
        // Również starsze UUID bez typu dokumentu. Osadzone przedmioty aktora
        // nie są samodzielnymi dokumentami w kompendium przedmiotów.
        const parts = /^Compendium\.([\w-]+\.[\w-]+)\.(?:(\w+)\.)?([\w-]+)$/.exec(uuid);
        if (parts && (!parts[2] || parts[2] === type)) return { pack: parts[1], id: parts[3] };
    }
    return null;
}
