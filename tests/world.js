// Jednorazowy test uruchamiany przez MG w otwartym świecie PF2e 8.7.2.
// Żaden dokument testowy nie trafia do bazy. Raport pobiera wyłącznie MG.
async function testPolishPF2e() {
    const id = "lang-pl-pf2e";
    if (!game.ready || !game.user.isGM || game.system.id !== "pf2e") {
        return ui.notifications.error("Uruchom test po zalogowaniu się jako MG w świecie PF2e.");
    }
    const results = [];
    const report = { foundry: game.version, pf2e: game.system.version, lang: game.i18n.lang, modules: {}, results };
    const check = (name, value, details) => results.push({ name, ok: Boolean(value), details });
    async function test(name, fn) {
        try {
            await fn();
        } catch (error) {
            check(name, false, String(error.message).slice(0, 180));
            console.error(name, error);
        }
    }
    for (const key of [id, "babele", "xdy-pf2e-workbench", "sundry"]) {
        const mod = game.modules.get(key);
        report.modules[key] = mod?.active ? mod.version : null;
        check(key, mod?.active);
    }
    const nameKey = "dual-language-names";
    const pauseKey = "custom-pause-workbench";
    const keys = [nameKey, "changeTranslation", "refreshActor", "refreshActorName", pauseKey];
    for (const key of keys) {
        const setting = game.settings.settings.get(id + "." + key);
        check(key, setting?.type === Boolean && setting.config, setting?.scope);
    }
    // Zmiana odczytu tylko dla pięciu opcji na czas renderowania kopii.
    // Nie wywołujemy game.settings.set ani operacji na dokumentach świata.
    const options = { [nameKey]: true, changeTranslation: true, refreshActor: true, refreshActorName: false };
    const original = Object.getOwnPropertyDescriptor(game.settings, "get");
    const get = game.settings.get.bind(game.settings);
    const originalPause = document.documentElement.dataset.pf2ePlPause;
    const spellId = "sxQZ6yqTn0czJxVd";
    const wolfId = "BN5Lb6IsQ9Wyu3rL";
    async function copy(pack, key) {
        const source = await game.packs.get("pf2e." + pack).getDocument(key);
        const data = source.toObject();
        data._id = foundry.utils.randomID();
        data.folder = null;
        data._stats.compendiumSource = source.uuid;
        if (game.items.has(data._id) || game.actors.has(data._id) ||
            game.scenes.some(s => s.tokens.some(t => t.actorId === data._id))) throw Error("Konflikt ID kopii");
        const doc = new CONFIG[source.documentName].documentClass(data);
        doc.update = async changes => {
            doc.updateSource(changes);
            return doc;
        };
        doc.updateEmbeddedDocuments = async (type, changes) => changes.map(({ _id, ...fields }) => {
            const child = doc.getEmbeddedDocument(type, _id, { strict: true });
            child.updateSource(fields);
            return child;
        });
        return { source, doc };
    }
    async function onSheet(doc, fn) {
        const sheet = doc.sheet;
        try {
            await sheet._render(true, { focus: false });
            const root = sheet.element[0] ?? sheet.element;
            const button = cls => sheet._getHeaderButtons().find(b => b.class === cls);
            await fn(root, button);
        } finally {
            await sheet.close({ submit: false, force: true });
        }
    }
    function checkLabel(root, originalName) {
        const labels = root.querySelectorAll(".pf2e-pl-original-name");
        check("Nazwa EN • " + originalName, labels.length === 1 && labels[0].textContent === originalName, labels.length);
    }
    try {
        game.settings.get = (ns, key, opt) => ns === id && !opt?.document && Object.hasOwn(options, key)
            ? options[key] : get(ns, key, opt);
        await test("Karta zaklęcia", async () => {
            const { doc } = await copy("spells-srd", spellId);
            const pl = doc.toObject();
            const en = pl.flags.babele?.originalPayload?.description;
            check("Tłumaczenie Babele", pl.name === "Kula Ognia" && en && pl.system.description.value !== en);
            await onSheet(doc, async (root, button) => {
                checkLabel(root, "Fireball");
                check("Glif zaklęcia", root.querySelector(".sheet-header .action-glyph")?.textContent.trim() === "2");
                check("Zasięg na karcie", root.textContent.includes("500 stóp"));
                check("Przycisk PL / EN", root.querySelectorAll(".pf2e-pl-toggle").length === 1);
                const toggle = button("pf2e-pl-toggle");
                if (!toggle) return;
                await toggle.onclick();
                check("PL → EN", doc._source.system.description.value === en && doc.name === pl.name);
                await toggle.onclick();
                check("EN → PL", doc._source.system.description.value === pl.system.description.value &&
                    doc.name === pl.name && doc.flags[id]?.lang === "pl" &&
                    doc._source.system.time.value === pl.system.time.value && doc._source.system.range.value === pl.system.range.value);
            });
        });
        await test("Wyłączenie opcji", async () => {
            options[nameKey] = options.changeTranslation = options.refreshActor = false;
            const { doc } = await copy("spells-srd", spellId);
            await onSheet(doc, root => check("Ukrycie nazwy i przycisku", !root.querySelector(".pf2e-pl-original-name,.pf2e-pl-toggle")));
            const { doc: actor } = await copy("pathfinder-monster-core", wolfId);
            await onSheet(actor, root => check("Ukrycie odświeżania", !root.querySelector(".pf2e-pl-refresh")));
        });
        options[nameKey] = options.changeTranslation = options.refreshActor = true;
        await test("Karta BN", async () => {
            const { doc, source } = await copy("pathfinder-monster-core", wolfId);
            await onSheet(doc, async (root, button) => {
                checkLabel(root, "Wolf");
                check("Przycisk odświeżania", root.querySelectorAll(".pf2e-pl-refresh").length === 1);
                const refresh = button("pf2e-pl-refresh");
                if (!refresh) return;
                const hp = doc._source.system.attributes.hp.value;
                doc.updateSource({ name: "Test", "prototypeToken.name": "Test", "system.details.publicNotes": "Test" });
                const action = doc.items.get("GhRRqxvK6T21zheo", { strict: true });
                action.updateSource({ name: "Test" });
                await refresh.onclick();
                check("Opis BN i zachowanie PW", doc._source.system.details.publicNotes === source._source.system.details.publicNotes &&
                    doc._source.system.attributes.hp.value === hp);
                check("Nazwa zdolności", doc.items.get(action.id).name === source.items.get(action.id).name);
                check("Zachowanie własnych nazw", doc.name === "Test" && doc.prototypeToken.name === "Test");
                options.refreshActorName = true;
                await refresh.onclick();
                check("Odświeżenie nazw BN i prototypu żetonu", doc.name === "Wilk" && doc.prototypeToken.name === "Wilk");
            });
        });
        for (const [pack, key, name] of [["vehicles", "VNlJ7zPnOPThFEmR", "Airship"], ["hazards", "BsZ6o2YrwVovKfNh", "Armageddon Orb"]]) {
            await test(name, async () => {
                const { doc } = await copy(pack, key);
                await onSheet(doc, root => checkLabel(root, name));
            });
        }
        await test("Pauza", async () => {
            const style = game.settings.settings.get(id + "." + pauseKey).onChange;
            const probe = document.createElement("figure");
            probe.id = "pause";
            probe.style.display = "none";
            const img = document.createElement("img");
            img.src = "ui/pause.svg";
            probe.append(img);
            document.body.append(probe);
            try {
                const icon = () => getComputedStyle(img).content;
                img.className = "fa-spin";
                style(false);
                check("Ikona PF2e", icon().includes("pathfinder_icon.svg"));
                img.className = "";
                check("Ikona PF2e bez obrotu", icon().includes("pathfinder_icon.svg"));
                style(true);
                report.pause = document.documentElement.dataset.pf2ePlPause;
                check("Przekazanie pauzy dodatkom", !icon().includes("pathfinder_icon.svg"));
                if (game.modules.get("xdy-pf2e-workbench")?.active) {
                    probe.style.setProperty("--xdy-pf2e-workbench-pause", 'url("ui/pause.svg")');
                    check("Styl Workbench", icon().includes("ui/pause.svg"));
                    probe.style.setProperty("--xdy-pf2e-workbench-pause", "initial");
                }
                if (game.modules.get("sundry")?.active) {
                    img.src = "icons/svg/dice-target.svg";
                    check("Obraz Sundry", ["normal", "none"].includes(icon()) && img.src.endsWith("dice-target.svg"));
                }
            } finally {
                probe.remove();
                style(get(id, pauseKey));
            }
        });
        await test("Przeglądarka zaklęć", async () => {
            const tab = game.pf2e.compendiumBrowser.tabs.spell;
            await tab.init();
            const filters = tab.filterData.selects.timefilter.options;
            check("Filtr czasu", filters.reaction === "reakcja" && filters["2"] === "2 akcje",
                [filters.reaction, filters["2"]]);
            const spell = tab.indexData.find(row => row.uuid.endsWith(spellId));
            check("Glif w indeksie", spell?.actionGlyph === "2", spell?.actionGlyph);
        });
    } finally {
        if (original) Object.defineProperty(game.settings, "get", original);
        else delete game.settings.get;
        if (originalPause === undefined) delete document.documentElement.dataset.pf2ePlPause;
        else document.documentElement.dataset.pf2ePlPause = originalPause;
        const errors = results.filter(r => !r.ok);
        console.table(results);
        foundry.utils.saveDataToFile(JSON.stringify(report, null, 2), "application/json", "pf2e-pl-raport.json");
        ui.notifications[errors.length ? "warn" : "info"]("Test PF2e PL. Zaliczono " + (results.length - errors.length) +
            " z " + results.length + ". Raport w pliku pf2e-pl-raport.json.", { permanent: true });
    }
}
await testPolishPF2e();
