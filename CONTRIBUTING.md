# Praca nad tłumaczeniem

Porównaj wpis w [polskim przekładzie](lang/pl) z [angielskim źródłem](lang/en). Przy wyborze terminów korzystaj z [glosariusza](GLOSARIUSZ.md), [indeksu EN → PL](glossary.json) i [notatek redakcyjnych](REDAKCJA.md).

## Pola kart używane przez PF2e

- Na kartach pochodzeń, przeszłości i klas Babele tłumaczy nazwy w `system.items` przez `grantedItems`. Ustal nazwę atutu lub zdolności na podstawie UUID. Zachowaj lokalny klucz, poziom i ikonę.
- W zaklęciach PF2e rozpoznaje czas i zasięg po kodach takich jak `1 to 3` i `touch`. [Skrypt zaklęć](scripts/spells-glyph.js) wyświetla tłumaczenie w polu, a podczas edycji przywraca kod.
- W stanach zachowaj identyfikatory w `system.overrides`. [Skrypt kart](scripts/sheets.js) pobiera polskie nazwy na listę „Zastępuje” ze słownika interfejsu.

## Aktualizacja tłumaczenia

Wymagany jest Python 3.10 lub nowszy. Eksport systemu, kontrola danych i aktualizacja glosariusza korzystają z biblioteki standardowej. Tylko eksport z Transifex wymaga pakietów z [requirements.txt](requirements.txt).

```bash
python3 tools/update.py --output .cache/nowe
```

[Skrypt aktualizacji](tools/update.py) pobiera stabilne wydanie z tagiem `pf2e-X.Y.Z`, przygotowuje nowe EN i PL, a następnie porównuje pary plików. Używa nowego katalogu roboczego i nie nadpisuje istniejącego wyniku. Po weryfikacji przenieś razem sprawdzone katalogi językowe, zaktualizuj wersje w manifeście i odśwież indeks EN → PL poleceniem `python3 tools/report.py`.

```bash
# Wybrane wydanie systemu
python3 tools/update.py --tag pf2e-8.7.2 --output .cache/system-8.7.2

# Przebieg offline z wydaniem dostępnym lokalnie
python3 tools/update.py --release .cache/pf2e-8.7.2 --output .cache/offline

# Poszczególne etapy
python3 pf2e.py --save-release .cache --output .cache/eksport/en
python3 tools/localize.py migrate --source .cache/eksport/en --target .cache/eksport/pl --old lang
```

Skrypt [pf2e.py](pf2e.py) pomija wydania SF2e, testowe, robocze i te bez `json-assets.zip`. Bez `--output` zapisuje bezpośrednio do `lang/en`. W trybie offline `--release` skryptu aktualizacji oznacza katalog z `system.json` i `json-assets.zip`.

Przy zmianie wydania ponownie sprawdź wpisy, których źródła się zmieniły. Po redakcji nowego bestiariusza dopisz jego identyfikator do `REVIEWED_BESTIARIES` w [tools/report.py](tools/report.py). Pozostałe pliki dodaj do `REVIEWED`. Odśwież indeks EN → PL poleceniem `python3 tools/report.py`.

### Opcjonalny import z Transifex

[Downloader](tools/download_translate.py) korzysta ze zmiennej środowiskowej `TRANSIFEX_TOKEN` lub z pliku wskazanego przez `--env`. Wykonuje wyłącznie eksport. Nie wpisuj tokenu do kodu. Opcja `--resume` wznawia rozpoczęty eksport.

```bash
python3 -m pip install -r requirements.txt
python3 tools/download_translate.py --env /ścieżka/do/.env --output .cache/transifex
python3 tools/update.py --transifex .cache/transifex --output .cache/z-transifex
```

Migracja wymaga sparowanych katalogów `en` i `pl`. Najpierw porównuje klucz i tekst źródłowy, potem sprawdza jednoznaczne tłumaczenie w polach tego samego rodzaju. Na kartach postaci rozróżnia wpisy o tej samej nazwie po identyfikatorach. Zachowuje też sprawdzone nazwy identyczne w obu językach, takie jak **Crescendo** u Ożywionej Arii.

Nierozstrzygnięte pozycje trafiają do plików `*-migracja.tsv`. Pliki `*-przeglad.tsv` obejmują także wpisy z polskimi etykietami i niezmienioną prozą. Kolumny to nazwa zasobu, przyczyna, ścieżka pola i tekst EN.

## Kontrola i wydanie

### Cztery pliki interfejsu

Poprawki zapisuj w odpowiednim polskim pliku. Zachowuj układ kluczy z jego angielskiego odpowiednika, w tym dosłowny klucz `PF2E.Kingmaker`. Foundry ładuje wszystkie cztery słowniki w podanej kolejności, także bez dodatku przygody Kingmaker.

| Zawartość | Źródło z PF2e | Tłumaczenie |
|---|---|---|
| Interfejs główny | [en.json](lang/en/en.json) | [pl.json](lang/pl/pl.json) |
| Akcje | [action-en.json](lang/en/action-en.json) | [action-pl.json](lang/pl/action-pl.json) |
| Elementy reguł | [re-en.json](lang/en/re-en.json) | [re-pl.json](lang/pl/re-pl.json) |
| Kingmaker | [kingmaker-en.json](lang/en/kingmaker-en.json) | [kingmaker-pl.json](lang/pl/kingmaker-pl.json) |

W pliku głównym `PF2E.Background` jest etykietą „Przeszłość”. W słowniku reguł pod tym samym kluczem znajdują się teksty zdolności. Po wczytaniu słowników moduł udostępnia etykietę pod dosłownym kluczem `PF2E.Background`. Zagnieżdżone klucze, w tym `PF2E.Background.Favored`, nadal zwracają opisy zdolności.

```bash
python3 tools/interface.py
python3 tools/interface.py --release .cache/tlumaczenie/release/pf2e-8.7.2
```

Skrypt [interface.py](tools/interface.py) sprawdza pary EN/PL oraz kolejność plików w manifeście. Z opcją `--release` dodatkowo porównuje każdy plik EN bajt po bajcie z oryginałem. Wskaż katalog zawierający `system.json` i `json-assets.zip` z tego samego wydania.

Kontrola obejmuje też liczby w tekście i podpisach łączy, oznaczenia kości, znaki modyfikatorów, glify akcji, kolejność poleceń Foundry i domknięcie znaczników HTML. Polskie zdania mogą zmieniać kolejność zmiennych takich jak `{actor}` i `{item}`. Podpis łącza musi pozostać przy właściwym poleceniu.

W tłumaczeniu poprawiono m.in. uszkodzone znaczniki HTML w opisie Tropienia. Dla `Retrieve2H` użyto oznaczenia „2R” zgodnego z wariantem dwuręcznym. Angielska etykieta powtarza „1H” z wariantu jednoręcznego. Oryginały w `en/` zachowują pisownię z wydania.

### Kontrola katalogów

```bash
python3 -m unittest discover -s tests
python3 tools/localize.py check --report /tmp/pf2e-przeglad.tsv
python3 tools/report.py --queue
python3 tools/report.py --check
```

Skrypt `tools/report.py` aktualizuje `glossary.json`. Opcja `--check` sprawdza aktualność indeksu bez zapisywania zmian. Opcja `--queue` tworzy w katalogu `dist` osobny wykaz `opisy-do-przegladu.tsv`. Zawiera po jednym wierszu na główny opis z niezmienioną prozą. Klucz Babele i nazwa kompendium pozwalają odszukać dokument w JSON.

Do porównania obu wersji po udanej kontroli możesz wygenerować plik z nazwami i pełnymi opisami obok siebie, łącznie z kodem Foundry. W arkuszu wybierz kodowanie UTF-8 i tabulator jako separator.

```bash
python3 tools/check_descriptions.py dist/opisy-przed-edycja.tsv --comparison dist/porownanie-opisow.tsv
```

Przed rozpoczęciem nowej partii przekładu zachowaj kopię tego wykazu. Po edycji uruchom np. `python3 tools/check_descriptions.py dist/opisy-przed-edycja.tsv`, podając ścieżkę do zachowanej kopii. Skrypt sprawdza każdą wskazaną pozycję, także po jej zniknięciu z bieżącej kolejki. Porównuje kolejność znaczników i poleceń, glify akcji, liczby w prozie, zapisy kości i znaki modyfikatorów. Sygnalizuje też podejrzane zamiany stóp na metry. Rozbieżność może wynikać z poprawnej zmiany zapisu, np. liczebnika słownego na cyfry. Wynik wymaga wtedy porównania obu wersji.

Kontrola porównuje strukturę, typy, mapowania, składnię odsyłaczy, parametry rzutów i równowagę znaczników HTML. Pliki z powtórzonymi kluczami są odrzucane.

Poprawki mechaniki są zapisane bezpośrednio w [polskich kompendiach](lang/pl/compendium). W polu `rules.changes` znajdują się zmiany reguł, a w polach `formula`, `actionType` i `damage` odpowiednio rzuty tabel, typy akcji i obrażenia zaklęcia. Konwertery Babele stosują wartość `to` tylko wtedy, gdy dane karty odpowiadają wzorcowi `from`. W regułach `to: null` usuwa pasującą regułę. Kopie zapisane wcześniej w świecie pozostają bez zmian.

[tools/errata.py](tools/errata.py) określa, które pola techniczne przenosić przy aktualizacji, i uwzględnia poprawki liczb, poleceń i odsyłaczy przy kontroli tekstów. Po zmianie wersji PF2e porównaj te pola z nowym eksportem.

Testy JavaScript można uruchomić przez `node tests/foundry.mjs`. Integracja z bibliotekami Foundry i Babele wymaga lokalnej instalacji oraz Node.js obsługującego moduły ES, np. Node.js 22. Wskaż katalog aplikacji zawierający `common/`, katalog Babele i katalog z `system.json` oraz rozpakowanym `packs/` z tego samego wydania. Bez tych ścieżek odpowiednie testy integracyjne są pomijane.

```bash
export FOUNDRY_APP=/ścieżka/do/Foundry/resources/app
export BABELE_MODULE=/ścieżka/do/Data/modules/babele
export PF2E_JSON=/ścieżka/do/rozpakowanego/wydania
node tests/foundry.mjs

# Opcjonalnie dołącz dokumenty z tych samych archiwów dodatków co eksport
python3 ../lang-pl-addons-pf2e/tests/addon_documents.py .cache/archiwa-dodatkow > .cache/dokumenty.jsonl
export ADDON_DOCUMENTS=.cache/dokumenty.jsonl
node tests/catalogs.mjs
```

Test katalogów korzysta z mechanizmu mapowania Babele. Dla PF2e 8.7.2 i zestawu z repozytorium `../lang-pl-addons-pf2e` sprawdzono 33 858 dokumentów ze 178 kompendiów. Na kopiach 24 534 przedmiotów test przełączył język z PL na EN i z powrotem, a następnie porównał dane i efekty ze stanem początkowym. Testy nie otwierają świata. Przed publikacją warto jeszcze sprawdzić w testowym świecie karty aktora, przełącznik języka, czat, przeglądarkę zaklęć, pauzę i ikonę drużyny.

### Publikacja wydania

Po opublikowaniu wydania na GitHubie [workflow wydania](.github/workflows/release-creation.yml) dołącza do niego `module.json` i `module.zip`. Wersję modułu pobiera z tagu, pomijając początkowe `v`. W obu kopiach manifestu ustawia adresy repozytorium i plików tego wydania.
