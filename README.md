# Pathfinder 2e po polsku

Moduł `lang-pl-pf2e` do Foundry VTT 14.371. Źródłem obecnego wydania jest [PF2e 8.7.2](https://github.com/foundryvtt/pf2e/releases/tag/pf2e-8.7.2). Moduł korzysta z [Babele 2.9.1](https://foundryvtt.com/packages/babele) oraz wymaganej przez Babele biblioteki [libWrapper](https://foundryvtt.com/packages/lib-wrapper).

[Glosariusz](GLOSARIUSZ.md) · [Indeks EN → PL](glossary.json) · [Status redakcji](#status-redakcji) · [Dodatki](https://github.com/Lioheart/lang-pl-addons-pf2e)

## Instalacja

1. Zatrzymaj Foundry. Jeśli masz już katalog `Data/modules/lang-pl-pf2e`, przenieś go w całości do kopii zapasowej poza `Data/modules`. Starszy moduł ma ten sam identyfikator i może zawierać własne kompendia.
2. Rozpakuj plik `module.zip` z [wydania na GitHubie](https://github.com/Lioheart/lang-pl-pf2e/releases) do katalogu `Data/modules/lang-pl-pf2e`. Manifest powinien znajdować się pod ścieżką `Data/modules/lang-pl-pf2e/module.json`.
3. Uruchom Foundry z PF2e. Włącz libWrapper, Babele i polskie tłumaczenie. Ustaw język polski i przeładuj świat. Do tłumaczenia samego Foundry można dodatkowo użyć PolishCore.

Polskie tłumaczenie systemu działa samodzielnie z Babele. Do tłumaczenia interfejsu i kompendiów dodatkowych modułów włącz osobno [lang-pl-addons-pf2e](https://github.com/Lioheart/lang-pl-addons-pf2e).

## Działanie w grze

- **Nazwa oryginalna** pokazuje nazwę angielską na kartach przedmiotów, BN-ów, zagrożeń i pojazdów, jeśli Babele ją zapisało.
- **PL / EN** na edytowalnym przedmiocie przełącza treść według [wzorca z tłumaczenia D&D 5e](https://github.com/Lioheart/lang-pl-dnd5/blob/main/scripts/item-payload-language-toggle.js). Zachowuje główną nazwę, a przed przełączeniem na EN zapisuje zmieniane teksty w polskiej wersji. Powrót do PL odtwarza tę kopię. Przycisk omija kompendia i niezidentyfikowane przedmioty. Jeśli teksty zapisane przez Babele są identyczne z treścią karty, przycisk się nie pojawia.
- **Odśwież tłumaczenie** pobiera teksty aktora i rozpoznanych przedmiotów z kompendium, w tym opisy umiejętności, etykiety reguł i warianty zaklęć. Może zastąpić lokalne opisy. Pomija przedmioty niezidentyfikowane i przełączone na EN. Zmiana nazw aktora i jego żetonów na oglądanej scenie jest domyślnie wyłączona i wymaga uprawnień MG. Jeśli kompendium podaje osobną nazwę żetonu, moduł ją zachowuje.
- **Atuty i zdolności** w zakładce „Szczegóły” pochodzenia, przeszłości i klasy mają polskie nazwy. PF2e przechowuje ich kopie w `system.items`. Babele tłumaczy pole `name` każdego wpisu przez `grantedItems`, zachowując poziom, ikonę i UUID. Na starszych kartach moduł może wyświetlić nazwę z indeksu kompendium, jeśli podpis nadal odpowiada angielskiemu oryginałowi.
- **Zaklęcia** pokazują czas i zasięg po polsku bezpośrednio w polach karty. Po kliknięciu edytowalnego pola widać wartość używaną przez PF2e. Przykładowo „1 do 3” odpowiada kodowi `1 to 3`, po którym system rozpoznaje koszt w akcjach. Skrypt uzupełnia też glify i polskie etykiety w oknie przygotowania zaklęć, na czacie i w filtrach przeglądarki kompendiów.
- **Stany** na liście „Zastępuje” mają polskie nazwy. W inspektorze danych pole `system.overrides` zachowuje identyfikatory, których PF2e używa do porównywania aktywnych stanów.
- **Drużyna i pauza** korzystają z grafiki oryginalnego tłumaczenia. Podmiana ikony obejmuje tylko domyślny obraz PF2e. Przy uruchomieniu świata zapisuje ją aktywny MG. W ustawieniach można pozostawić obsługę grafiki pauzy modułowi Workbench lub Sundry.
- **Czcionka** nagłówków korzystających ze zmiennej `--serif-condensed` to oryginalny Girassol Regular. Modesto Condensed pozostaje czcionką zapasową.

Wpisy `languages` w [module.json](module.json) wczytują cztery słowniki systemowe. Warunkowe słowniki dodatkowych modułów obsługuje manifest `lang-pl-addons-pf2e`.

Po zmianie ustawień przycisków zamknij i ponownie otwórz kartę. Foundry tworzy jej pasek przy pierwszym otwarciu okna.

## Skąd pochodzi przekład

Porównano [starsze tłumaczenie 0.8.2.0](https://gitlab.com/bartlomiejbielecki/pf2e-polskie-tlumaczenie/-/tree/39cced7b043d9b4b60325a381c421d794e826f0e), [projekt Transifex](https://app.transifex.com/foundry_pl/pf2e-pl/content/) oraz [stary moduł dodatków](https://github.com/Lioheart/lang-pl-addons-pf2e). Eksport Transifex obejmował 185 zasobów w dwóch językach. Przy pierwszym przeniesieniu sprawdzano najpierw parę EN/PL z Transifex, następnie GitLab. Zmienione teksty porównywano z nowym źródłem. Dalsze aktualizacje w pierwszej kolejności zachowują ręczne poprawki z tego repozytorium.

Źródła i przekłady znajdują się w `lang/en` i `lang/pl`, zgodnie z układem [projektu lang-pl-dnd5](https://github.com/Lioheart/lang-pl-dnd5). Tak jak w [starszym module z GitLaba](https://gitlab.com/bartlomiejbielecki/pf2e-polskie-tlumaczenie/-/blob/main/module.json) każdy z czterech słowników PF2e ma osobny wpis w [module.json](module.json). Kompendia systemu są w `lang/{en,pl}/compendium`.

W wydaniu dla PF2e 8.7.2 najpierw uzupełniono 9544 główne opisy z kolejki wygenerowanej przez `tools/report.py` dla pola `entries → klucz dokumentu → description`. Późniejsza redakcja objęła również notatki na kartach, strony dzienników, opisy osadzonych przedmiotów, zagrożenia i podpisy rzutów.

### Status redakcji

Z oryginałem porównano wszystkie 105 plików. To cztery słowniki interfejsu, słownik folderów oraz 100 kompendiów systemu, w tym 66 bestiariuszy i zbiorów BN. Identyczny tekst po obu stronach może być nazwą własną, wspólnym terminem lub poleceniem Foundry. W rzutach przetłumaczono etykiety po `#`. Składnia i parametry poleceń odpowiadają oryginałowi z uwzględnieniem opisanych poniżej poprawek.

Przy tłumaczeniu wykorzystano glosariusz, powtarzające się fragmenty wcześniejszego przekładu i lokalny model [OPUS-MT EN–PL z projektu Tatoeba Translation Challenge](https://github.com/Helsinki-NLP/Tatoeba-Challenge/tree/master/models/eng-pol) zespołu Helsinki-NLP (opus-2021-02-19, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). Wagi modelu nie wchodzą w skład modułu. Do porównania z oryginałem służą katalogi EN oraz przycisk PL / EN na przedmiotach.

Pliki EN porównano z eksportem [wydania systemu](https://github.com/foundryvtt/pf2e/releases/tag/pf2e-8.7.2). Suma SHA-256 pobranego pliku `json-assets.zip` wynosi `cc59653583a7d341061114e204773e25d9f0858566ad0d3d36f5fab17f01a854`. Poprawki przekładu dotyczą wyłącznie wersji polskiej. Pliki EN zachowują dane z wydania.

Dwa niejasne sformułowania w źródle rozstrzygnięto redakcyjnie. We **Wzmocnieniu Eidolona** odporność wynosi połowę rangi zaklęcia zaokrągloną w dół, minimum 1. W [polskim efekcie](lang/pl/compendium/pf2e.spell-effects.json) odpowiada za to formuła `max(1,floor(@item.level/2))`. W **Uderzeniu Gromu** modyfikator –1 opisano jako karę okolicznościową.

W [kompendium bóstw](lang/pl/compendium/pf2e.deities.json) urwany opis Zibika kończy się na czuwaniu nad naturalnym biegiem rzeczy. W Animizmie Shoanti przy edyktach i anatemie widnieje „nie określono”. Dwa pola powtórzone w angielskim eksporcie uzupełniono zgodnie z Archives of Nethys. Obszary zainteresowania [Neshena](https://2e.aonprd.com/Deities.aspx?ID=478) to pokuta, skrucha i cierpienie, a tytuł [Yiga](https://2e.aonprd.com/Deities.aspx?ID=579) brzmi „Ojciec Węży”.

Przy zmianie wydania ponownie sprawdź wpisy, których źródła się zmieniły. Po redakcji nowego bestiariusza dopisz jego identyfikator do `REVIEWED_BESTIARIES` w [tools/report.py](tools/report.py). Pozostałe pliki dodaj do `REVIEWED`. Odśwież indeks EN → PL poleceniem `python3 tools/report.py`.

### Ekwipunek

Wszystkie 6005 wpisów [ekwipunku](lang/pl/compendium/pf2e.equipment-srd.json) przeszło korektę językową i kontrolę techniczną względem wydania 8.7.2. Sprawdzono nazwy i warianty przedmiotów, opisy, notatki dla MG, etykiety reguł i podpisy odsyłaczy. W 15 opisach jedyną treścią jest polecenie `@Embed`. Foundry wstawia tam tekst z kompendium zdolności klasowych.

W [efektach ekwipunku](lang/pl/compendium/pf2e.equipment-effects.json) średni Koktajl Furii daje +3 do ataków wręcz, a w wariancie Sceptycznym także +2 do rzutów obronnych przeciwko magii. Potężniejszy Mutagen Giętkich Ramion zwiększa zasięg wręcz o 15 stóp, zgodnie z opisem przedmiotu i regułą PF2e. Angielski opis efektu podaje 10 stóp. W miksturze zionięcia młodego srebrnego smoka przyjęto zimno zgodnie z formułą `4d6[cold]`, choć zdanie w źródle mówi o ogniu.

**Pałka Rozdzierająca Umysł** zachowuje ST 32 dla Dyplomacji i ST 31 dla Zastraszania. ST samego efektu wynosi 31. [Opis w Archives of Nethys](https://2e.aonprd.com/Equipment.aspx?ID=1753) również wymienia obie wartości. W **Tubie z Pieprzem** poprawiono opcję rzutu na Refleks z `inflicts:ddazzled` na `inflicts:dazzled` (Zamroczony).

W polskich opisach skorygowano również sześć przedmiotów.

- **Płaszcz Monolitu (Większy)** daje Szybkość latania 40 stóp zarówno w statystykach, jak i w opisie aktywacji wirnika.
- **Pakt Udręczonego Niszczyciela** przy porażce w teście Zastraszania nadaje celowi stan Przestraszony 2. Przy krytycznej porażce efekt nie działa na cel.
- **Berło Zakłóceń Międzywymiarowych** ma w obu aktywacjach modyfikator przeciwdziałania +34 dla trzech części, +32 dla dwóch i +30 dla jednej. Rzuty używają wartości z podpisów.
- **Przewody Śluzowe (Jaskiniowa Zaraza)** wydzielają zielonkawy radioaktywny olej. Opis czarnej mazi dotyczy wariantu Żyjąca Smoła.
- **Rylec Zwiastuna Słońca** jest wykonany z pióra boskiego koguta, zgodnie z wymaganiami przy wytwarzaniu.
- **Bicz z Pnącza** zadaje obrażenia obuchowe w przypadku dusiciela i żmijowego pnącza, a cięte w przypadku mandragory. Do modyfikatora ataku +22 dodaje się premię broni. Przykład z wynikiem +24 dotyczy runy ulepszonej do +2.

### Zdolności chowańca

W PF2e 8.7.2 [Chowaniec Nieustającej Niedoli](lang/pl/compendium/pf2e.familiar-abilities.json) przedłuża o 1 rundę jeden wybrany negatywny stan. Każde wystąpienie stanu można przedłużyć tylko raz. W [opisie patrona Niechęć](lang/pl/compendium/pf2e.classfeatures.json) efekt obejmuje wszystkie negatywne stany i nie podano ograniczenia liczby użyć. Zachowano obie wersje zgodnie z ich angielskimi źródłami.

### Dziedzictwa

W [kompendium dziedzictw](lang/pl/compendium/pf2e.heritages.json) sprawdzono 357 opisów, 55 folderów oraz 11 tekstów i etykiet reguł. W 339 wpisach nazwa pochodzenia odpowiada [kompendium pochodzeń](lang/pl/compendium/pf2e.ancestries.json). Pozostałe 18 to dziedzictwa wszechstronne. [Glosariusz](GLOSARIUSZ.md#dziedzictwa) wyjaśnia m.in. oba warianty Pływającego Zwierzęcia.

U **Owocowego Leszego** rzut na leczenie uwzględnia już dodatkowe 1k8 PW za każde 2 poziomy powyżej 1. Kości te dolicza się tylko raz.

### Postacie ikoniczne

[Kompendium postaci ikonicznych](lang/pl/compendium/pf2e.iconics.json) zawiera 90 kart i 1017 osadzonych wpisów. Historie postaci znajdują się w 60 polach `backstory`, a 603 opisy na kartach w polach `items`. Pozostałe przedmioty na kartach korzystają z przekładów kompendiów źródłowych.

Opisy **Szału Amiri** na 1. i 3. poziomie ujednolicono z kartami na 5. i 7. poziomie. Szał nie nakłada kary do KP. Przez minutę po jego zakończeniu ponowne użycie tej akcji nie daje tymczasowych PW.

### Gotowe postacie do przygód

W [kompendium Paizo](lang/pl/compendium/pf2e.paizo-pregens.json) jest 59 kart postaci i 2 karty chowańców w 13 folderach. Przekład obejmuje 1283 wpisy osadzone na kartach, w tym 989 opisów. Historie i notatki zachowano w oryginalnych polach `backstory`, `appearance` i `campaignNotes`. W tekstach Grimmnir, Izni, Quizrel i Rhina angielski eksport zawiera łącznie 12 znaczników `</span>` bez znacznika otwierającego. W polskich akapitach je pominięto.

Na karcie Bookera Kaara **Tytaniczny Zapaśnik** pozwala również Przemieścić przeciwnika. Listę pięciu manewrów i odsyłacze uzgodniono z [opisem atutu](lang/pl/compendium/pf2e.feats-srd.json). [Glosariusz](GLOSARIUSZ.md#gotowe-postacie-do-przygód) wyjaśnia też różnice w nazwach pochodzeń i zaklęć.

### Bonusy Stowarzyszenia Odkrywców

W [kompendium bonusów](lang/pl/compendium/pf2e.pathfinder-society-boons.json) sprawdzono 157 nazw i opisów, 47 wymagań, 2 nazwy efektów nakładanych na postać i 100 odsyłaczy. [Glosariusz](GLOSARIUSZ.md#bonusy-stowarzyszenia-odkrywców) wyjaśnia nazwy frakcji, poziomy Reputacji i różnicę między Światowym Podróżnikiem a Obieżyświatem.

W PF2e 8.7.2 kilka zapisów wymaga uwagi.

- W wymaganiu **Niezłomnego Kompasu Wayfinder** widnieje „Vigilant Sea”. Zgodnie z jego opisem użyto nazwy frakcji Czujna Pieczęć. W **Towarzyszu Leszym** przy Przekwalifikowaniu wskazano atut Chowaniec Leszy wymieniony na początku opisu.
- Angielskie opisy **Usunięcia Stanu Odkrywcy** i **Skruszonego Odkrywcy** mają zamienione śródtytuły. Polskie śródtytuły odpowiadają nazwom i działaniu bonusów.
- Akapit o obrzędach w Bhopanie dotyczy **Ofiary Krwi**. We **Wpływie Fey** zastąpiono go informacją o dostępie do atutu pochodzenia i zachowano odsyłacz do tego atutu.
- Wszystkie trzy warianty **Iskry Życia** opisują Wskrzeszenie Umarłych jako rytuał. **Plan Wskrzeszenia** odróżnia zaklęcie Wskrzeszenie Umarłych od rytuału Wskrzeszenie. Każdy bonus zachowuje brzmienie swoich zasad.

### Dzienniki

W [siedmiu dziennikach](lang/pl/compendium/pf2e.journals.json) PF2e 8.7.2 jest łącznie 539 stron, z czego 535 zawiera pole `text`. Cztery strony mają tylko tytuł. [Glosariusz](GLOSARIUSZ.md#dzienniki) opisuje zasady zapisu tytułów, odsyłaczy i rzutów.

W polskich dziennikach wprowadzono następujące poprawki.

- **Poszukiwacz Niebios Jalmeri** zyskuje Zaklęcia Qi. Jeśli już je ma, może wybrać inny atut mnicha 1. poziomu.
- W opisie **Gwiezdnego Wartownika** dwa różne zaklęcia mają ten sam podpis. Drugi podpis poprawiono na „Atak Lśniących Gwiazd” zgodnie z identyfikatorem zaklęcia.
- W dziennikach klas osadzono zdolności z kart klas. **Przywoływacz** zyskuje Bliźniacze Niszczyciele na 11. poziomie, **Wiedźma** Wolę Ucznia na 17., **Wynalazca** Niestrudzony Umysł na 11., a **Taumaturg** Zdyscyplinowany Umysł na 7.
- W **Automatycznym Zwiększaniu Premii** na 20. poziomie wybierasz jedną z dwóch umiejętności z premią +1, zgodnie z tabelą na 17. poziomie.
- **Efekty Pogodowe** podają temperatury w pełnych stopniach Celsjusza. W [tabeli źródłowej](https://2e.aonprd.com/Rules.aspx?ID=2820) zakresy mrozu częściowo się pokrywają. W polskiej tabeli ekstremalny mróz kończy się przy –29°C, a silny zaczyna przy –28°C. Przy dużej wilgotności wskazane progi upału obniża się o około 8°C.

### Kingmaker

W [kompendium Kingmaker](lang/pl/compendium/pf2e.kingmaker-features.json) sprawdzono 132 wpisy, w tym 49 aktywności, 17 atutów i 9 cech królestwa oraz 57 wpisów dotyczących armii. [Glosariusz](GLOSARIUSZ.md#kingmaker) objaśnia m.in. różnicę między aktywnościami armii a akcjami wojennymi.

W wydaniu PF2e 8.7.2 trzy opisy zwykłego sukcesu odsyłają omyłkowo do tego samego wyniku. W tłumaczeniu przyjęto, że punktem odniesienia jest krytyczny sukces, z wyjątkami podanymi w opisie zwykłego sukcesu.

- **Nawadnianie** nie daje zwrotu PZ przy zwykłym sukcesie.
- **Przysięga Wierności** pozwala przyjąć grupę do królestwa bez zajmowania jej heksu. Koszt w PZ określa rzut jedną Kością Zasobów.
- **Prośba o Pomoc Zagraniczną** daje do wyboru PZ z rzutu jedną Kością Zasobów albo premię okolicznościową +2 do testu.

W opisie taktyki **Skrwawiona, lecz Niezłomna** użyto nazwy „Manewr” zgodnej z kartą armii i regułą `maneuver-check`. W taktyce **Strzelec Wyborowy** modyfikator –2 nazwano karą statusową zgodnie z wartością w regule i dalszą częścią opisu. Atut **Wolność i Sprawiedliwość** przyznaje premię +2 tylko do testów opartych na Lojalności w ramach Zmiany Przywództwa i Przysięgi Wierności. Polska reguła uwzględnia oba identyfikatory Przysięgi Wierności.

### Zaklęcia i rytuały

W [kompendium zaklęć](lang/pl/compendium/pf2e.spells-srd.json) sprawdzono 2036 wpisów, w tym 2033 opisy, 5 notatek MG i 138 wariantów. Trzy wpisy zawierają notatkę MG bez publicznego opisu. Spośród wariantów 119 ma własną nazwę, 18 zmienia wyłącznie cel, a jeden zmienia tylko czas rzucania. [Glosariusz](GLOSARIUSZ.md#zaklęcia-i-rytuały) opisuje zapis wzmocnień, wariantów i testów rytuałów.

W kilku miejscach angielski opis w PF2e 8.7.2 jest niespójny. W tłumaczeniu przyjęto następujące odczytania.

- W **Poniżających Przechwałkach** dodatni modyfikator +1 jest premią statusową, zgodnie z opisem wzmocnienia. We **Wspólnym Posiłku** i **Uderzeniu Gromu** ujemne modyfikatory do testów i rzutu obronnego są karami okolicznościowymi.
- W **Komunikacji z Corazalem** i **Boskim Spojrzeniu** opis sukcesu odsyła do samego siebie. Przyjęto efekt krytycznego sukcesu z ograniczeniem podanym przy zwykłym sukcesie.
- We **Wzmocnieniu Eidolona** odporność wynosi połowę rangi zaklęcia, co najmniej 1. W **Oddechu Zimy** gość wybiera jedno z wymienionych zaklęć. Oryginał zapowiada pięć, ale wymienia cztery.
- W **Zawieszonej Zemście** ostatni wyzwalacz występuje w oryginale dwukrotnie. W przekładzie występuje raz, na liście wyzwalaczy.
- W **Oczyszczającym Impulsie** przycisk rzutu na trwałe obrażenia od witalności uwzględnia rangę zaklęcia. Na rangach 5–7 rzuca 1k8, a od 8. rangi 2k8.

### Pojazdy

W [kompendium pojazdów](lang/pl/compendium/pf2e.vehicles.json) sprawdzono 100 pojazdów i 184 przypisane im zdolności. Źródło zawiera 69 opisów pojazdów i 182 opisy zdolności. W przypadku jednostek **Baochuan** i **Karakoa** całą regułę podatności na ogień podano w nazwie zdolności. [Glosariusz](GLOSARIUSZ.md#pojazdy) opisuje nazwy akcji, specjalizacje Wiedzy i terminy z kart pojazdów.

- Uzupełniono testy Pilotażu według Archives of Nethys. [Wóz Medyczny](https://2e.aonprd.com/Vehicles.aspx?ID=101) wymaga testu Wiedzy o Prowadzeniu Pojazdów ST 23 lub Natury ST 25–33, zależnie od zaprzęgu. [Tytaniczny Miażdżyciel](https://2e.aonprd.com/Vehicles.aspx?ID=34) wymaga testu Wiedzy o Prowadzeniu Pojazdów ST 34 lub Rzemiosła ST 36.
- W zapisie Szybkości **Smoka Oblężniczego** odczytano `40 fly 120 feet` jako 40 stóp na lądzie i 120 stóp w locie. Przy **Welocypedzie** zasady wiosłowania opisano po polsku przed oryginalnym dopiskiem `[as rowed]`.
- **Obrona Pryzmatyczna** Złotego Mostu Vonthosa przyznaje odporność 20 na wybrany rodzaj obrażeń. Ostatnie zdanie oryginału nazywa ten sam efekt niewrażliwością. W przekładzie zachowano odporność 20 do następnej aktywacji.

### Zdolności z bestiariusza

[Słownik zdolności](lang/pl/compendium/pf2e.bestiary-ability-glossary-srd.json) zawiera 55 nazw i 11 pól opisu. W PF2e 8.7.2 pełny tekst 43 zdolności pochodzi z [pl.json](lang/pl/pl.json) przez `@Localize`. Osiem kolejnych łączy taki odsyłacz z parametrami w kompendium. Trzy mają własne opisy, a premia statusowa +1 do rzutów obronnych przeciwko magii ma tylko nazwę i regułę mechaniczną.

W **Połknięciu w Całości** i **Tratowaniu** zachowano oryginalne pola `[Listed Size]`, `[Size]` i `[Listed Strike]`. Polskie objaśnienia poprzedzają nawiasy. W **Pochłanianiu** polski tekst zachowuje zamknięcie akapitu, którego brakuje w EN przed odsyłaczem do efektu.

W angielskim interfejsie etykieta `AttackEffectGreaterConstrict` brzmi „Improved Constrict”. System przypisuje ją do zdolności `greater-constrict`, więc karta ataku i [glosariusz](GLOSARIUSZ.md#zdolności-z-bestiariusza) używają tej samej nazwy „Większe Zaciskanie”.

### Efekty bestiariusza

W [kompendium efektów bestiariusza](lang/pl/compendium/pf2e.bestiary-effects.json) sprawdzono 720 nazw, 713 opisów, 26 etykiet w `badges`, 24 pola w `rules` i jedną notatkę MG. **Złowrogie Oko** ma opis wyłącznie w `gmNote`. Sześć innych efektów ma w katalogu tłumaczeń tylko nazwę. [Glosariusz](GLOSARIUSZ.md#efekty-bestiariusza) rozróżnia m.in. aury o podobnych nazwach.

- **Harmonizująca Aura** w wariancie dla wrogów nakłada kary statusowe –2 do rzutów na obrażenia od dźwięku oraz –1 do KP i rzutów obronnych przeciwko efektom dźwiękowym i słuchowym. Angielski opis nazywa te ujemne modyfikatory premiami. W przekładzie uwzględniono wartości z reguł PF2e.
- Obie wersje **Latarni Nadziei** odsyłają do **Fali Rozpaczy**. Przy rzucie obronnym reguły rozpoznają zarówno obecny identyfikator zaklęcia `wave-of-despair`, jak i starszy `crushing-despair`.

### Zdolności rodowe bestiariusza

W [słowniku zdolności rodowych](lang/pl/compendium/pf2e.bestiary-family-ability-glossary.json) sprawdzono 487 nazw i opisów, 74 foldery, 2 notatki MG, 5 nazw efektów w `selfEffect` i 4 pola tekstowe reguł. Dwie reguły zawierają wyłącznie znaczniki i odwołania systemowe. W rzutach przetłumaczono 39 podpisów po `#`. Pola `[damageType]`, `[save effect]` i `[Nymph Effect]` zachowują oryginalną pisownię.

[Glosariusz](GLOSARIUSZ.md#zdolności-rodowe-bestiariusza) rozróżnia warianty zdolności przypisane do konkretnych stworzeń. Przy porównywaniu kart z PF2e 8.7.2 warto uwzględnić dwie rozbieżności w źródle.

- W **Instynktownym Wyzwaniu** angielski opis wymienia smoka fortuny. Zdolność należy do smoka omenów i odwołuje się do jego reakcji **Wyzwanie Losu**. Polski opis wskazuje smoka omenów.
- W atucie [Zwierzę Domowe](lang/pl/compendium/pf2e.feats-srd.json) odsyłacz **Kopacz** prowadzi do [zdolności chowańca](lang/pl/compendium/pf2e.familiar-abilities.json) dającej Szybkość przekopywania 5 stóp.

### Krypty Abominacji

[Bestiariusz przygody](lang/pl/compendium/pf2e.abomination-vaults-bestiary.json) zawiera 97 postaci i stworzeń oraz 15 zagrożeń. Sprawdzono cztery foldery, 1210 osadzonych wpisów, 830 opisów na ich kartach, 879 odsyłaczy i 53 podpisy rzutów. [Glosariusz](GLOSARIUSZ.md#krypty-abominacji) wyjaśnia nazwy stworzeń, zdolności i miejsc. Pełne nazwy i skrócone podpisy żetonów mogą się różnić.

Przy redakcji przeniesiono poprawki identycznych angielskich tekstów do 65 pozostałych bestiariuszy i zbiorów BN. Test powtórzeń porównuje opisy w innych bestiariuszach z opisami z tej przygody.

W źródle PF2e 8.7.2 są trzy szczegóły istotne przy prowadzeniu przygody.

- **Pułapka z Oszałamiającym Gazem** ma w ostatnim wyniku rzutu nagłówek „Critical Effect”. Treść odwołuje się do porażki i podwaja obrażenia, dlatego w przekładzie widnieje „Krytyczna Porażka”.
- **Wybuch Mocy** w Wybuchowej Zapadce zadaje 8k12 obrażeń od mocy. Obrażenia zmniejsza podstawowy rzut na Wytrwałość o ST 29. Przy sukcesie stworzenie otrzymuje połowę obrażeń.
- W **Halucynacji** na karcie Seugathi Wypaczającego Rzeczywistość usunięto powtórzony akapit o krytycznym sukcesie.

### Era Popiołów

[Bestiariusz Ery Popiołów](lang/pl/compendium/pf2e.age-of-ashes-bestiary.json) obejmuje sześć ksiąg, 103 postacie i stworzenia oraz 27 zagrożeń. Na kartach sprawdzono 1438 osadzonych wpisów, w tym 1007 pól opisu. W całym bestiariuszu są 894 odsyłacze UUID i 52 podpisy rzutów po `#`. [Glosariusz](GLOSARIUSZ.md#era-popiołów) wyjaśnia nazwy własne i znaczenie powtarzających się terminów.

W PF2e 8.7.2 niektóre karty zachowują starsze nazwy zaklęć. W nazwie na karcie stosujemy przekład z przygody, a przy odsyłaczu do kompendium nazwę wskazanego zaklęcia.

- Wendigo ma na karcie **Spacer w Chmurach** (*Wind Walk*). Wyzwalacz **Pędu z Wiatrem** odsyła do **Migracji** (*Migration*).
- **Aluum Związany z Duchem** ma na karcie **Związanie Duszy** (*Bind Soul*). Jego zdolności odsyłają do **Przejęcia Duszy**. W angielskim opisie **Wrzasku Duszy** omyłkowo występuje aluum egzekutor. Polski opis wskazuje posiadacza zdolności. Obrażenia wynoszą 16k6 u aluuma związanego z duchem i 9k6 u egzekutora.

### Agenci Edgewatch

[Bestiariusz Agentów Edgewatch](lang/pl/compendium/pf2e.agents-of-edgewatch-bestiary.json) obejmuje sześć ksiąg, 147 postaci i stworzeń oraz 37 zagrożeń. Na kartach sprawdzono 1888 osadzonych wpisów, w tym 1286 opisów. W całym pliku zweryfikowano 1011 odsyłaczy UUID i 47 podpisów rzutów po `#`. [Glosariusz](GLOSARIUSZ.md#agenci-edgewatch) wyjaśnia nazwy postaci, przedmiotów i zdolności.

W polskich opisach uwzględniono działanie kart i cele odsyłaczy.

- W Nakręcaniu **Miotacza Beczek** podpis i przycisk testu Złodziejstwa podają ST 33.
- **Komandos Gwiezdnej Straży** ma zdolność o angielskiej nazwie *Binding Blast*. Opis mówi o błysku i stanach Zamroczony oraz Oślepiony. Stąd polska nazwa **Oślepiający Wybuch**.
- W **Wydajnym Nakręcaniu** mechanicznego amalgamatu i **Anatomii Proteańskiej** imentesha źródło wspomina inne stworzenia. Polskie opisy odnoszą się do właścicieli zdolności. W **Jeźdźczyni Koszmaru** z Eterycznego Wypadu korzystają jędza i jej wierzchowiec.
- W opisie Dołu Pozawymiarowego **Pełzającej Szczeliny** podpis odsyłacza wskazuje Ulepszone Złapanie zgodnie z jego celem.

Test powtórzeń porównuje pełne opisy ze sprawdzonych bestiariuszy z wpisami we wszystkich zbiorach BN o identycznym angielskim tekście. Obejmuje też notatki i pola zagrożeń.

### Bastion Bluźnierstw

[Bestiariusz Bastionu Bluźnierstw](lang/pl/compendium/pf2e.bastion-of-blasphemies-bestiary.json) obejmuje 68 postaci i stworzeń oraz 22 zagrożenia. Sprawdzono 614 osadzonych wpisów, w tym 340 opisów, a także 480 odsyłaczy UUID i 23 podpisy rzutów po `#`. [Glosariusz](GLOSARIUSZ.md#bastion-bluźnierstw) wyjaśnia m.in. różnicę między widmem, duchem a nawiedzeniem.

- W Przerażającej Obecności **Voldraka** uzupełniono pusty ST rzutu na Wolę. Przyjęto ST 36 na podstawie dwóch innych zdolności z tej karty.
- **Shirail Animender** ma trzy listy boskich zaklęć wrodzonych. W opisie Rzucania Zaklęć zastosowano tradycję boską także przy ST, choć w jednym zdaniu oryginału pojawia się tradycja okultystyczna.
- W opisie **Sługi ze Zwierzęcą Czaszką** uwzględniono Atak dziobem z karty kucharza. W oryginalnym wyliczeniu występują tylko rogi i szczęki.
- W opisie **Pożyczonej Skóry** imię Alisendry zapisano tak jak na karcie i w nazwie jej wachlarza. W notatkach MG pamiątki rodu Arudora zachowują układ akapitów z bestiariusza.

### Battlecry!

[Bestiariusz Battlecry!](lang/pl/compendium/pf2e.battlecry-bestiary.json) obejmuje 55 oddziałów, 50 notatek i 386 osadzonych wpisów, w tym 272 opisy. Sprawdzono 118 odsyłaczy UUID, 63 odwołania do interfejsu i 9 podpisów rzutów po `#`. Dwa niezmienione tytuły reguł zawierają wyłącznie zmienną `{item|name}` i ikonę akcji. [Glosariusz](GLOSARIUSZ.md#battlecry) opisuje nazwy oddziałów i warianty ich akcji.

Polskie karty oddziałów uwzględniają następujące poprawki.

- Opisy Obrony Oddziału i progi segmentów odpowiadają PW na kartach. **Gąszcz Dezullonów** ma 270 PW z progami 180 i 90 PW, a **Tłum Szkieletów** 90 PW z progami 60 i 30 PW.
- **Skoordynowane Manewry** mnichów mają osobne przyciski Rozbrojenia, Chwytania, Przemieszczenia i Przewracania.
- W **Oddziale Konnym** jeźdźców z Qadiry i xulgathów opis dotyczy właściciela zdolności. Źródło wspomina w obu miejscach Burzę Walkirii. W **Salwie z Proc** za pociski chwytają zwiadowcy boggardów zgodnie z kartą oddziału.
- W **Chwytających Żuwaczkach** mrówek opis wskazuje Szał Żuwaczek zgodnie z wymaganiami akcji. W oryginale zdolność odsyła w tym miejscu do samej siebie.
- **Pospiesznie Zastawione Pułapki** koboldów nakładają karę statusową –5 stóp do Szybkości podczas krwawienia. Rodzaj kary odpowiada regule `FlatModifier` w [efekcie pułapek](lang/pl/compendium/pf2e.bestiary-effects.json). W angielskim opisie akcji widnieje *enhancement penalty*.

### Blog Paizo

[Bestiariusz z bloga Paizo](lang/pl/compendium/pf2e.blog-bestiary.json) zawiera 31 kart i 297 osadzonych wpisów. Sprawdzono 181 opisów, siedem notatek publicznych i jedną prywatną, 111 odsyłaczy UUID, pięć odwołań do interfejsu oraz sześć podpisów rzutów po `#`. [Glosariusz](GLOSARIUSZ.md#blog-paizo) wyjaśnia gry słów z primaaprilisowych wpisów.

W dwóch opisach w PF2e 8.7.2 brakuje nazw zdolności. W polskiej wersji uzupełniono je na podstawie kart i odpowiadających im atutów.

- Po **Skuleniu się** Duhgik napastnik zyskuje na 24 godziny niewrażliwość na tę reakcję Duhgik.
- Urok może zużyć dzienne użycie **Krystalicznego Pyłu**, aby zachować dzienne użycie **Wyprzedzającej Rekonfiguracji**.

W opisach **Tłuszczu** i **Niewidzialnego Sługi** zachowano oryginalną treść nawiasów kwadratowych, w tym `[4 contiguous 5-foot squares]` i `[No Alignment]`. Na liście zaklęć przygotowanych Morlibinta użyto aktualnych nazw z odsyłaczy w jego księdze zaklęć.

### Krwawi Lordowie

[Bestiariusz Krwawych Lordów](lang/pl/compendium/pf2e.blood-lords-bestiary.json) obejmuje 135 kart stworzeń i 56 zagrożeń z sześciu ksiąg. Sprawdzono 1761 osadzonych wpisów, w tym 1226 opisów, a także 73 notatki publiczne i cztery notatki MG przy przedmiotach. Zachowano 1163 odsyłacze UUID i 32 odwołania do interfejsu. Wszystkie 50 podpisów rzutów po `#` jest po polsku.

[Glosariusz](GLOSARIUSZ.md#krwawi-lordowie) opisuje warianty Dotyku Zepsucia i starsze nazwy zdolności wampirów. W PF2e 8.7.2 warto zwrócić uwagę na trzy karty.

- Klątwa Grobu **Grobowej Jędzy** ustaje, gdy jędza ją zdejmie, gdy zginie lub gdy skradzione przedmioty wrócą na miejsce spoczynku.
- Na karcie **Urbulinex** Pożarcie Duszy i oba warianty Żarłocznego Zionięcia mają ST 39.
- W angielskim opisie Cienia Entropii **Umbraeksa** pojawia się nazwa innego stworzenia (`vanyver`). W przekładzie aura przyciąga ofiarę o 10 stóp w stronę swojego źródła.

### Księga Umarłych

[Bestiariusz Księgi Umarłych](lang/pl/compendium/pf2e.book-of-the-dead-bestiary.json) zawiera 79 stworzeń i 25 zagrożeń. Sprawdzono 797 osadzonych wpisów, 552 opisy i 77 notatek publicznych. Zachowano 622 odsyłacze UUID oraz 17 odwołań do interfejsu. Wszystkie 39 podpisów rzutów po `#` jest po polsku. [Glosariusz](GLOSARIUSZ.md#księga-umarłych) wyjaśnia m.in. różnice między odmianami zmór i zombie.

W kilku zdolnościach PF2e 8.7.2 wymienia inne stworzenie niż właściciel karty. W przekładzie uwzględniono kontekst poszczególnych opisów.

- **Cichy Łowca** widzi swoje odbicie w Odrazie do Siebie i ściga własnego mordercę w Nieśmiertelnej Wendecie. W obu opisach oryginał przechodzi od Cichego Łowcy do Bladego Nieznajomego.
- **Zmora Tropicielka** i **Zmora Dowódczyni** zyskują dzięki Wyssaniu Życia odpowiednio 9 i 12 tymczasowych PW. W obu opisach angielski tekst wymienia Zmorę Łowczynię. Na karcie Tropicielki pierwsze zdanie o tworzeniu pomiotu mówi o łowczyni, a kolejne o tropicielce. W przekładzie ofiara powstaje jako pomiot Tropicielki.
- **Wyschnięty** może użyć Nagłego Zrywu na początku własnej tury. W wyzwalaczu oryginał podaje nazwę Wysuszonego Zombie, a w efekcie wymienia Wyschniętego.

W Ścianie Cierni na karcie **Siabrae** każdy odcinek ma wymiary 5 × 5 stóp zgodnie z tą wersją zaklęcia. W Tłuszczu na karcie **Szkieletu Maga** zachowano oryginalne `[4 contiguous 5-foot squares]` i `[1 object of Bulk 1 or less]`. Wymiary obszaru i limit Masy podano po polsku w treści zaklęcia.

### Szpony Tyrana

[Bestiariusz Szponów Tyrana](lang/pl/compendium/pf2e.claws-of-the-tyrant-bestiary.json) zawiera 27 kart postaci i stworzeń oraz 15 zagrożeń. Sprawdzono 269 osadzonych wpisów, w tym 146 opisów, oraz 11 notatek publicznych. Zachowano 158 odsyłaczy UUID i 8 odwołań do interfejsu. Wszystkie 12 podpisów rzutów po `#` przetłumaczono na polski.

W PF2e 8.7.2 klucz karty ma pisownię `Seldeg Bhedlis`. Pozostał bez zmian, aby Babele rozpoznawało kartę. W wyświetlanej nazwie i tekstach użyto pisowni **Seldeg Bheldis**, zgodnej z opisem Niszczycielskiego Wybuchu i z kartą w [Krwawych Lordach](lang/pl/compendium/pf2e.blood-lords-bestiary.json).

Nazwy zdolności Brumesgartha pochodzą z karty Lisza Pokrytego Runami w [Księdze Umarłych](lang/pl/compendium/pf2e.book-of-the-dead-bestiary.json). Opisy zachowują parametry z przygody. [Glosariusz](GLOSARIUSZ.md#szpony-tyrana) wyjaśnia m.in. różnice między oboma mostami i sposobami wyboru ofiary.

### Korona Króla Koboldów

[Bestiariusz Korony Króla Koboldów](lang/pl/compendium/pf2e.crown-of-the-kobold-king-bestiary.json) zawiera 27 kart postaci i stworzeń oraz 15 zagrożeń. Sprawdzono 228 osadzonych wpisów, w tym 156 opisów, oraz 10 notatek publicznych. Zachowano 122 odsyłacze UUID i 3 odwołania do interfejsu. Wszystkie trzy podpisy rzutów po `#` przetłumaczono na polski.

W PF2e 8.7.2 kilka opisów wymaga uwzględnienia kontekstu karty.

- **Stół do Ćwiartowania** ma Pancerz Konstruktu. W angielskim opisie dwukrotnie pojawia się ożywiona zbroja. Polski opis odnosi się do stołu i zachowuje Twardość 8 oraz spadek KP do 18.
- **Drazmorg Potępiony** jest zmorą. W ostatnim zdaniu Wyssania Życia w oryginale pojawia się `wraith` zamiast `wight`. W przekładzie zachowano ten sam rodzaj nieumarłego w całej zdolności.
- U **Thoqqua** Krytyczny Zapłon wymaga trafienia krytycznego Atakiem dziobem, zgodnie z regułą `beak-damage`.

Król Merlokrep ma Salwę Mocy na liście zaklęć i w obu odsyłaczach. U Narlynarka Różdżka Pajęczej Wspinaczki zachowuje dawną nazwę i odsyła do Chwytu Gekona. [Glosariusz](GLOSARIUSZ.md#korona-króla-koboldów) zestawia dawne i obecne nazwy tych zaklęć.

### Wezwanie zza Kurtyny

[Bestiariusz Wezwania zza Kurtyny](lang/pl/compendium/pf2e.curtain-call-bestiary.json) obejmuje 61 kart postaci i stworzeń oraz 13 zagrożeń. Sprawdzono 703 osadzone wpisy, w tym 383 opisy, a także 44 notatki publiczne. Zachowano 434 odsyłacze UUID i 24 odwołania do interfejsu. Wszystkie 22 etykiety rzutów po `#` są po polsku.

Na trzech kartach poprawiono opisy lub rzuty.

- Notatka **Boskiego Strażnika Arshei** odsyła do karty Arshei, zgodnie z domenami i bronią strażnika.
- Przy porażce w rzucie na Refleks przeciwko Cofnięciu Zniszczeń **Odrodzonej Nemezis** przycisk i podpis podają 4k10 obrażeń obuchowych, 2k10 kłutych i 2k10 ciętych.
- Złośliwy Cień **Ostatniej Heroldki** zadaje bazowo 2k10 obrażeń. Opis i formuła ataku odpowiadają wersji z kompendium zaklęć.

[Glosariusz](GLOSARIUSZ.md#wezwanie-zza-kurtyny) zestawia nazwy masek Norgorbera, żetonów kapłanów i zdolności Nemezis.

### Wieczór z Pathfinderem

[Bestiariusz Wieczoru z Pathfinderem](lang/pl/compendium/pf2e.dawn-of-the-frogs.json) zawiera „Świt Żab” i „Smoczą Koronę”. Sprawdzono 17 kart postaci i stworzeń, jedną pułapkę oraz osiem nazw folderów. Karty zawierają 85 osadzonych wpisów, w tym 40 opisów, oraz pięć notatek publicznych. Zachowano wszystkie 30 odsyłaczy UUID, odwołanie do interfejsu i obie komendy rzutów z polskimi etykietami po `#`.

Przy korzystaniu z kart w PF2e 8.7.2 warto pamiętać o kilku różnicach.

- **Złapanie Językiem** ma trzy warianty. Żeby odciąć język, trzeba trafić strażnika ze „Świtu Żab” w język o KP 12 i zadać 1 obrażenie cięte. U strażnika ze „Smoczej Korony” progi wynoszą odpowiednio 13 i 2, a u Zungur 15 i 3. Strażnik ze „Smoczej Korony” po utracie języka nie może go użyć do końca przygody.
- **Dwukieł** ma bazową Wytrwałość +10. Zdolność daje mu +2 przeciwko Chwytaniu. W podsumowaniu na karcie widnieje łączna wartość +12.
- **Pułapka z Ukrytą Kuszą** ma w źródle reakcję o nazwie `Spear`. W polskiej wersji nosi ona nazwę „Wystrzał z Kuszy”, zgodnie z opisem i atakiem pułapki. Klucz Babele pozostał bez zmian.
- U **Poppy** drugi atak, opisany w źródle jako `New Attack`, nosi w polskiej wersji nazwę „Ogon”. Zadaje obrażenia obuchowe i ma cechę „zwinny”.

[Glosariusz](GLOSARIUSZ.md#wieczór-z-pathfinderem) zawiera nazwy zdolności boggardów, siorbaków i grzechotworów.

### Klątwa Wymierania

W sześciu księgach [bestiariusza Klątwy Wymierania](lang/pl/compendium/pf2e.extinction-curse-bestiary.json) sprawdzono 134 karty postaci i stworzeń, 28 zagrożeń oraz 58 notatek publicznych. Karty zawierają 1669 osadzonych wpisów, w tym 1121 opisów. Zachowano 1118 odsyłaczy UUID, 46 odwołań do interfejsu i 77 poleceń w podwójnych nawiasach kwadratowych. Wszystkie 53 etykiety po `#` są po polsku.

Przy korzystaniu z kart w PF2e 8.7.2 warto uwzględnić kilka różnic w źródle.

- **Kościany Krupier** ma te same nazwy zdolności co w „Księdze Umarłych”. W tej przygodzie Zmiana Szczęścia wymusza porażkę przed wykonaniem testu, a Rzut Kośćmi pozwala umierającemu zaryzykować rzut 1k4. W „Księdze Umarłych” krupier używa 2k6.
- Na karcie **Xulgatha Bombardiera** oba opisy skoncentrowanej żółci mają stadia 1, 2 i 3, zgodne z wartościami stanu Mdłości.
- U **Counteflory** Wściekły Zamach i Zaciśnięcie Podsadek odwołują się do Ataku pnączami.
- **Lyrt Cozurn** w Złowrogim Opętaniu odsyła do Zamieszkania w Ciele zgodnie z przygodą. Na karcie ma osobną zdolność Zamieszkanie w Przedmiocie.
- **Stirvyn Banyan** i **Tanessa Fleer** mają w źródle niepełne zdania. W Pewnym Czarowaniu Stirvyna przekład mówi o przerwaniu rzucania zaklęcia bez wskazywania przyczyny. U Tanessy z kontekstu wynika, że chodzi o reakcje na ataki dystansowe.

[Glosariusz](GLOSARIUSZ.md#klątwa-wymierania) zestawia nazwy z opisów przeszłości cyrkowców, zdolności przybyszów i kart xulgathów.

### Upadek Kamienia Plagi

[Bestiariusz przygody](lang/pl/compendium/pf2e.fall-of-plaguestone-bestiary.json) obejmuje 21 kart postaci i stworzeń oraz 3 pułapki. Sprawdzono 124 osadzone wpisy, 68 opisów i 3 notatki publiczne. Tekst Nieczystego Zagrania Halloda jest taki sam w opisie zdolności i w komunikacie dla MG. Kruszące Kopyta Kamiennego Konia obniżają Twardość tarczy o 5, do minimum 0.

W pułapce Spadające Odłamki podstawowy rzut obronny dotyczy środkowego pola. Na dwóch sąsiednich polach już zwykły sukces pozwala uniknąć wszystkich obrażeń. Zgodnie z tabelą wyników porażka w teście Atletyki pozwala odgruzować pole w 10 minut. [Glosariusz](GLOSARIUSZ.md#upadek-kamienia-plagi) wyjaśnia też różnice nazw wyposażenia Vilree.

### Związani z Fey

[Bestiariusz Feybound](lang/pl/compendium/pf2e.feybound-bestiary.json) zawiera 87 kart, 839 osadzonych wpisów, 406 opisów i 87 notatek publicznych. Eliksir Przywróconej Młodości ma również osobną notatkę dla MG. Wspólne zdolności Dzikiego Gonu opisano z uwzględnieniem właściciela każdej karty.

Gremlinopulta używa zwykłego rzutu 1k4, aby określić, ile PW traci rój. Na karcie Królowej Letnich Hor w opisie odnowienia zastosowano nazwę jej własnej zdolności „Ocalenie Lata”.

### Pięści Rubinowego Feniksa

[Bestiariusz turnieju](lang/pl/compendium/pf2e.fists-of-the-ruby-phoenix-bestiary.json) obejmuje 127 postaci i stworzeń oraz 11 zagrożeń w trzech księgach. Sprawdzono 1675 osadzonych wpisów, 1147 opisów i 39 notatek publicznych.

Nasycony Plączący Worek Błękitnej Żmii na 20. poziomie daje premię +2 do rzutów na atak i ma ST Uwolnienia 37. Zmienne Piaski w tym bestiariuszu można przesuwać o 10 stóp. W przypadku zaklęć i przedmiotów o różnych wariantach zachowano parametry z karty uczestnika.

### Wędrowcy Bram

[Bestiariusz przygody](lang/pl/compendium/pf2e.gatewalkers-bestiary.json) zawiera 64 karty postaci i stworzeń oraz 25 zagrożeń. Sprawdzono 496 osadzonych wpisów, 273 opisy i 42 notatki publiczne. Informacja o przeznaczeniu kluczy Valmara pozostaje w notatce MG.

W Wysysaniu Umysłu Ilakniego angielska krytyczna porażka odsyła do samej siebie. W przekładzie odsyła do porażki, z zachowaniem obrażeń i wartości stanu Ogłupiony z wyniku krytycznego. W Podwójnym Rozbrojeniu Kitari Lambossa używa bułata i lewaka, zgodnie z listą ataków.

### Łamacze Piekieł

[Bestiariusz Łamaczy Piekieł](lang/pl/compendium/pf2e.hellbreakers-bestiary.json) obejmuje 58 kart postaci i stworzeń oraz 20 zagrożeń. Sprawdzono 555 osadzonych wpisów, 245 opisów i 31 notatek publicznych.

W Bitwie na Jedzenie każdy z czterech talerzy odpowiada jednej akcji nawiedzenia. W Tłumie na Gali wynik rzutu k12 decyduje o zachowaniu gości. Przy Odrzucie Rytuału o dostępnych efektach decyduje liczba pozostałych akcji.

### Przeznaczenie Piekła

[Bestiariusz Przeznaczenia Piekła](lang/pl/compendium/pf2e.hells-destiny-bestiary.json) obejmuje 83 karty postaci i stworzeń oraz 28 zagrożeń. Sprawdzono 970 osadzonych wpisów, 496 opisów i 39 notatek publicznych.

Podparcie Walącego się Budynku w Egorianie obniża ST płaskiego testu. Przy ST 0 budynek jest bezpieczny. W Pięściach Rubinowego Feniksa podparcie budowli podnosi ST, a zagrożenie ustaje przy ST co najmniej 21.

Łupy Wojenne porywaczy ulat-kini wymagają wcześniejszego użycia akcji „Gotowi... Pal!”. W Rzucie Duchem Wiążącego Udrękę i Zaklinacza Duchów z [NPC Core](lang/pl/compendium/pf2e.pathfinder-npc-core.json) dodano rzut na 3k6 obrażeń duchowych i 2k6 trwałych obrażeń duchowych. Notatka Brygady Morskiej Piekielnych Rycerzy zachowuje pełny opis kawalerii z przygody.

### Zew Dziczy

[Bestiariusz Zewu Dziczy](lang/pl/compendium/pf2e.howl-of-the-wild-bestiary.json) zawiera 76 kart stworzeń i 533 osadzone wpisy. Sprawdzono 347 opisów i 71 notatek publicznych.

W Kojącym Źródle Strażniczki Szczytów i Niebios Duże stworzenie zajmuje miejsce czterech Średnich, tak jak w [kompendium zaklęć](lang/pl/compendium/pf2e.spells-srd.json). Basen mieści 16 Średnich stworzeń.

U Strażnika Lasów i Łąk Zmiana Kształtu obejmuje także rozmiar Duży. Zasięg wynosi 0 stóp przy rozmiarze Malutkim, 5 stóp przy Małym, Średnim lub Dużym oraz 10 stóp przy Wielkim.

### Bestiariusz – Kingmaker

Katalog obejmuje również armie i karty towarzyszy na różnych poziomach. Starsze wersje zdolności zachowują zasady z tych kart. W Połknięciu w Całości podpisy odpowiadają rzutom. Rezatha zadaje 2k10+8 obrażeń obuchowych, a Niodrhast 3k12 obrażeń od kwasu.

### Bestiariusz – Lost Omens

Smoki i ich warianty czarujące mają oddzielne wpisy. Zachowano wspólne nazwy żetonów, różnice w ST i obrażeniach, notatki dla MG oraz przypisanie do folderów. Wariant Walącej się Budowli związany z Ebeshrą ma własne rzuty na liczbę celów i obrażenia.

### Bestiariusz – Wrogość

[Bestiariusz dworu Xarwin](lang/pl/compendium/pf2e.malevolence-bestiary.json) zawiera 12 postaci i 8 zagrożeń. Tabela widm ma 12 wyników. Dręcząca Wizja, Portrety Xarwinów i Nawiedzający Dotyk korzystają z nazwy stanu z [efektów kampanii](lang/pl/compendium/pf2e.campaign-effects.json).

### Bestiariusz – Zestaw Nowicjusza

W [Zagrożeniu pod Otari i Sekretach Wygasłej Gwiazdy](lang/pl/compendium/pf2e.menace-under-otari-bestiary.json) skrót „ZN” oznacza wariant z Zestawu Nowicjusza. Żetony zachowują wiek smoka i kolory koboldzich magów. Podniesienie Tarczy u hobgoblina i gnoma cienia korzysta z efektu ekwipunku.

### Bestiariusz – Piewca Mitów

[Trzy tomy Piewcy Mitów](lang/pl/compendium/pf2e.myth-speaker-bestiary.json) obejmują 68 postaci, 13 zagrożeń i statek Łowca Pływów. W opisie kary wymierzanej przez Amneriona przyjęto pisownię Bothrios zgodną z pozostałymi wzmiankami. W opisie Chóralnego Wycia Omorphosa w źródle brakuje orzeczenia. Premię +2 do rzutu obronnego odczytano jako wskazówkę, że efekt obejmuje też stworzenia niewrażliwe na wycie innych keribosów.

### Bestiariusz – Noc Szarej Śmierci

W [Nocy Szarej Śmierci](lang/pl/compendium/pf2e.night-of-the-gray-death-bestiary.json) opisy Szarych Ogrodników korzystają z terminologii Galtu z dzienników. W Dole z Wahadłami można przywrócić komnatę do pierwotnego położenia przed wyłączeniem wszystkich platform.

### Galeria BN

W [Galerii BN](lang/pl/compendium/pf2e.npc-gallery.json) zachowano tabelę kosztów rytuału Stworzenie Nieumarłego w księdze Nyctessy oraz warianty zaklęć Antypaladyna i Kapłana Pharasmy.

### Przygody jednostrzałowe

W [bestiariuszu przygód jednostrzałowych](lang/pl/compendium/pf2e.one-shot-bestiary.json) jest 28 postaci i stworzeń oraz 8 zagrożeń. Nazwy dziewięciu folderów odpowiadają nazwom w kompendium gotowych postaci Paizo. Zachowano warianty Symulakrum, Usypiającej Strzały i Wzmocnionej Broni z przygód. Opis klątwy butów Vilma pozostaje w notatce dla MG. W polskich opisach Złych Wibracji i Chwiejnego Stosu pominięto po jednym osieroconym znaczniku `</span>` z eksportu.

### Banici z Alkenstaru

[Bestiariusz Banitów z Alkenstaru](lang/pl/compendium/pf2e.outlaws-of-alkenstar-bestiary.json) obejmuje 82 postacie i stworzenia oraz 16 zagrożeń w trzech tomach. Pięć przedmiotów Shomy Lyzeriusa zachowuje źródłowy zapis `[Infused]`. W opisie jego zdolności i na karcie ataku nazwa Plączący Worek odpowiada nazwie przedmiotu w ekwipunku postaci. W notatce MG na karcie Parsusa pozostawiono oznaczenie obszaru F8.

### Bestiariusz 2

[Bestiariusz 2](lang/pl/compendium/pf2e.pathfinder-bestiary-2.json) zawiera 151 kart stworzeń i 1425 wpisów na tych kartach. Zachowano oba warianty Sieci, w tym odsyłacze w wersji Bagiennego Nartnika. W Trzęsieniu Ziemi krytyczny sukces przy zawaleniu zmniejsza obrażenia o połowę, a przy zwykłym sukcesie stworzenie dodatkowo pada na ziemię. Na karcie Leśnego Olbrzyma przedmiot o nazwie `Hide` ma typ pancerza.

### Bestiariusz 3

[Bestiariusz 3](lang/pl/compendium/pf2e.pathfinder-bestiary-3.json) zawiera 157 kart stworzeń i 1356 wpisów na kartach. Dobra Jagoda ghorana i Palące Światło gliminala zachowują zasady ze starszych wersji tych zaklęć. W Złocie Głupców duende opis i przycisk testu Rzemiosła podają ST 20. Test Percepcji zachowuje ST 18. W niepełnym zdaniu o Opanowaniu Zwłok przyjęto, że magia chroniąca zwłoki powstrzymuje rój piekielnych os.

### Bestiariusz

[Bestiariusz](lang/pl/compendium/pf2e.pathfinder-bestiary.json) obejmuje 165 kart i 2335 wpisów. Każdy z dziesięciu rodzajów smoków występuje w trzech kategoriach wieku, z osobnymi kartami dla wariantów czarujących. Na żetonie smoka czarującego widać ten sam wiek i rodzaj co na karcie. W przypadku zielonego smoka zwykłe Splątanie i Splątanie dostępne do woli zachowują zasady starszej wersji zaklęcia.

### Mroczne Archiwum

[Mroczne Archiwum](lang/pl/compendium/pf2e.pathfinder-dark-archive.json) zawiera 11 postaci i stworzeń oraz 20 zagrożeń. Lustra Powielające odsyłają do karty Odbicia. W Oknie Duchów obie metody unieszkodliwienia zachowują ST 48. W opisie uwolnienia duchów użyto słowa „szyba”, ponieważ pozostałe pola mówią o oknie. W opisie krytycznej porażki przy Dezorientujących Iluzjach pominięto słowo „Archive”, które w angielskim tekście znalazło się między podmiotem a orzeczeniem.

### Monster Core 2

[Monster Core 2](lang/pl/compendium/pf2e.pathfinder-monster-core-2.json) zawiera 445 kart stworzeń i jedno zagrożenie. Ciemiernik ma taki sam opis i sposoby unieszkodliwienia jak w kompendium zagrożeń. Odsyłacze w dzienniku zmian prowadzą do kart Dusz po Osądzie z nazwą odpowiedniego planu.

W wydaniu PF2e 8.7.2 ostatni wynik Wodnej Otchłani powtarza nagłówek „Critical Success”. Podwójne obrażenia, przewrócenie i kara do Szybkości odpowiadają krytycznej porażce, dlatego taki nagłówek widnieje w przekładzie. W Tańcu Odwracającym Uwagę zapis „–2 circumstance bonus” odczytano jako karę okolicznościową –2. W obu przypadkach zachowano oryginalne wartości i polecenia rzutów.

### Monster Core

[Monster Core](lang/pl/compendium/pf2e.pathfinder-monster-core.json) zawiera 492 karty stworzeń i 4069 wpisów na kartach. Nazwy ośmiu rodzin smoków odpowiadają nazwom w słowniku zdolności rodzin. Każda rodzina ma sześć kart. Wiek i rodzaj smoka widać także na żetonie wariantu czarującego.

Wzmocnienie Demonicznego Paktu brimoraka podnosi maksymalny poziom przyzywanych demonów o 2, zgodnie z [kompendium zaklęć](lang/pl/compendium/pf2e.spells-srd.json). W opisach zdolności driady, czerwia jaskiniowego i rekhepa użyto nazw stworzeń z ich kart. Angielskie opisy wspominają w tych miejscach odpowiednio najadę, purpurowego czerwia i qarnę.

### NPC Core

[Podręcznik BN](lang/pl/compendium/pf2e.pathfinder-npc-core.json) zawiera 271 kart i 2364 wpisy na kartach. Nazwy folderów pochodzeń odpowiadają nazwom z kompendium postaci. Na kartach BN przedmiot może mieć własną nazwę i działać jak inna broń. Przykładowo opat Abadara używa Gryfiej Laski jak kostura, a inżynier wojskowy walczy saperką jak kilofem.

### Wprowadzenie PFS

[Wprowadzenie PFS](lang/pl/compendium/pf2e.pfs-introductions-bestiary.json) obejmuje cztery karty stworzeń i dziewięć zagrożeń. Trzy nawiedzenia związane z Zewem Głodu mają wspólny wyzwalacz. Różnią się skutkami i sposobem unieszkodliwienia. Wariant Bagiennych Ruchomych Piasków ma po naruszeniu powierzchni ST 0.

### PFS — sezon 1

[Pierwszy sezon PFS](lang/pl/compendium/pf2e.pfs-season-1-bestiary.json) obejmuje 259 kart BN i 72 zagrożenia. Na kartach wariantów zachowano przedziały poziomów i identyfikatory scenariuszy. Krótsze nazwy żetonów pozwalają ukryć przed graczami część informacji, np. o uzbrojeniu prefekta.

Notatka publiczna Roju Żab opisuje, jak żaby rozpraszają uwagę humanoidów i płoszą zwierzęta.

### PFS — sezon 2

[Drugi sezon PFS](lang/pl/compendium/pf2e.pfs-season-2-bestiary.json) obejmuje 199 kart BN i 55 zagrożeń. W opisach Zmiany Kształtu każda postać ma własne etykiety ataków. W dwóch opisach rozbrajania zagrożeń w PF2e 8.7.2 występuje nadmiarowy znacznik `</span>`. W polskich opisach Wybuchowego Monolitu i Ognistej Burzy Urxehla pominięto go, żeby poprawnie wyświetlały się w Foundry.

### PFS — sezon 3

[Trzeci sezon PFS](lang/pl/compendium/pf2e.pfs-season-3-bestiary.json) obejmuje 197 kart BN i 80 zagrożeń. Na kartach Marciena Blakrosa i jego sobowtórów pistolet nosi nazwę „Obmówca”. Ta sama nazwa występuje w opisach akcji i etykietach rzutów. Żetony sobowtórów wyświetlają samo imię i nazwisko.

W PF2e 8.7.2 w opisie unieszkodliwiania Większej Runy Przywołania Muesella pominięto otwarcie znacznika `span`. W przekładzie usunięto samotne zamknięcie. W opisie Uciążliwej Mutacji wihsaaka oryginał omyłkowo wspomina poroże perytona. Przekład odwołuje się do karabinu wihsaaka. W tekście reguły Wzmocnionej Lojalności ujednolicono pisownię nazwiska „Blakros” z nazwą karty.

### PFS — sezon 4

[Czwarty sezon PFS](lang/pl/compendium/pf2e.pfs-season-4-bestiary.json) obejmuje 175 kart BN, 45 zagrożeń i 1628 wpisów na kartach. Trzy warianty Runy Kuli Ognia różnią się obrażeniami oraz ST rozbrojenia, przeciwdziałania i rzutu obronnego. Przy sprawdzaniu nazw mechanizmów odróżniaj nawiedzenie od opętania.

W obu wariantach Spowitej Mrokiem Armaty Cienia Wystrzał z Armaty zadaje 2k8+5 obrażeń obuchowych. Zbieracza Żywności elfiego tropiciela uzupełniono według pełnego atutu. Przy sukcesie tropiciel może wyżywić siebie i 16 dodatkowych stworzeń, a przy krytycznym sukcesie siebie i dwa razy więcej dodatkowych stworzeń.

### PFS — sezon 5

[Piąty sezon PFS](lang/pl/compendium/pf2e.pfs-season-5-bestiary.json) obejmuje 184 karty BN, 47 zagrożeń i 1420 wpisów na kartach. W czterech wersjach azlanckiego węzła osobne wartości Twardości, PW i PU dotyczą pojedynczego kolca. W opisie Zionięcia trójgłowej kozy poprawiono wzmiankę o dwóch głowach na podstawie nazwy karty i trzech wariantów ataku.

### PFS — sezon 6

[Szósty sezon PFS](lang/pl/compendium/pf2e.pfs-season-6-bestiary.json) obejmuje 252 karty BN, 87 zagrożeń i 1814 wpisów na kartach. Na kartach kapitana Fraeza sprawdzana jest także premia +1 zapisana w źródle bez spacji. W zdolności „Połknięte Plugastwo” krytyczna porażka przedłuża ogłupienie z porażki do końca następnej tury. Odwołanie w oryginale do sukcesu było sprzeczne z brakiem efektu przy sukcesie.

Na obu kartach Najida Krzyk Fenka ma cztery wyniki. Krytyczny sukces chroni przed efektem, sukces daje Ogłuszenie 2, a porażka Ogłuszenie na rundę. Krytyczna porażka oznacza rundę Ogłuszenia, a następnie rundę Spowolnienia 1. W `History's Repetition (7-8)` polski opis uzupełnia brakujący nawias w poleceniu `@Check[thievery|dc:28]`. Oba testy zachowują oryginalne ST 28 i 24.

### PFS — sezon 7

[Siódmy sezon PFS](lang/pl/compendium/pf2e.pfs-season-7-bestiary.json) obejmuje 58 kart BN, 32 zagrożenia i 486 wpisów na kartach. Unieszkodliwienie Jesieni Talhindira uruchamia nawiedzenie „Ścigani przez Łańcuchy”, a następnie „Wspinaczkę po Łańcuchu”. Po zakończeniu tej sekwencji bohaterowie wracają do obszaru B3.

W opisie Związanych Kończyn określenie „kwartet” zastąpiono nazwą Rozdartego Tria. Karta nadal wskazuje, że stworzenie jest wariantem osłabionego kwartetu. Rozszarpanie zadaje 5k6+2 obrażeń za każdą kończynę, maksymalnie 15k6+6 za trzy kończyny. W opisie wierzchowca Kizrech przyjęto, że słowo `fend` oznacza `fiend` (czarta).

### Zdobycz Śmierci

[Zdobycz Śmierci](lang/pl/compendium/pf2e.prey-for-death-bestiary.json) obejmuje 36 kart BN, 4 zagrożenia i 418 wpisów na kartach. Tytuł przygody jest zgodny z folderem w efektach kampanii. W pięciu wersjach Ataku Modlitewnego sprawdzono odwołanie do Finty i czas działania stanu Odsłonięty. Saviya i Talaro korzystają z Karmazynowego Całunu z kompendium efektów atutów.

Próba Ostateczności wyłącza się, gdy w pomieszczeniu nie ma żywych stworzeń. Próba Tolerancji i Próba Bogów wymagają, by pomieszczenie opuściły wszystkie stworzenia. W każdym przypadku ponowne przygotowanie próby trwa minutę.

### W poszukiwaniu Zamarzniętego Płomienia

[W poszukiwaniu Zamarzniętego Płomienia](lang/pl/compendium/pf2e.quest-for-the-frozen-flame-bestiary.json) obejmuje 66 kart BN, 19 zagrożeń i 593 wpisy na kartach. Na kartach łowcy i łupieżcy Płonącego Mamuta opisy zdolności zgadzają się z tekstem wyświetlanym przez reguły. Blok Tarczą Burzyciela Bram z Klanu Graylok oraz Atak Okazyjny Ivarsy i Metuaka mają typ reakcji. Na wszystkich trzech kartach opis pochodzi ze słownika zdolności PF2e.

Paraliż Wiecznie Płonącego Mamuta działa na żywe stworzenia trafione szczękami. W notatce o nekropowłokach zastosowano dla Turkek rodzaj żeński zgodnie z jej kartą.

### Gniew Żywiołów

[Gniew Żywiołów](lang/pl/compendium/pf2e.rage-of-elements-bestiary.json) obejmuje 81 kart BN i 762 wpisy na kartach. Cztery wiatry mają pełne imiona z przydomkami na kartach i krótkie imiona na żetonach. W opisach zdolności wspólnych dla Budowniczego i Strażnika Sklepień używamy nazwy „xiomorn”, ponieważ oryginał na obu kartach nazywa wykonawcę strażnikiem. Wybuch Kryształów zachowuje osobne wartości obrażeń i ST dla każdego z nich.

W wersji 8.7.2 Słony Uścisk tropicieli zrodzonych z soli pozwala uniknąć pochwycenia po udanym rzucie na Refleks, ale angielski opis przypisuje stan Obezwładniony krytycznemu sukcesowi. W polskiej wersji cel zyskuje stan Pochwycony przy porażce, a Obezwładniony **przy krytycznej porażce**. ST 33 i oba odsyłacze do stanów pozostają zgodne ze źródłem.

### Zemsta Władców Run

[Zemsta Władców Run](lang/pl/compendium/pf2e.revenge-of-the-runelords-bestiary.json) obejmuje 68 kart BN, 32 zagrożenia i 865 wpisów na kartach. Wersje podstawowe i eskalacje katastrof mają własne progi, obrażenia i skutki. Opis lotu Gwiazdy Trójcy pozostaje w polu `reset` zgodnie z układem źródła.

W wydaniu 8.7.2 przy Zionięciu Roztapiającym Dusze Lythazossy polecenie sprawdza Wolę, a dalsze zdanie wspomina Refleks. W przekładzie „ten rzut obronny” oznacza rzut na Wolę o ST 42. Potem następuje rzut na Wytrwałość o ST 42. W Połechtanym Ego Xanderghula podwójne „Stride or Stride” skrócono do jednego Biegu. U Belimarius uzupełniono urwane pole `allSavesBonus` według danych odporności na karcie. Belimarius ma odporność 20 na obrażenia mentalne i 3 na trwałe obrażenia. W nagłówku Milczącego Wyznawcy przyjęto imię Xin-Undoros z opisu, a w Dziedzictwie Zuthy zapisano „A1 a” łącznie jako „A1a”.

### Rusthenge

[Rusthenge](lang/pl/compendium/pf2e.rusthenge-bestiary.json) obejmuje 18 kart BN, 7 zagrożeń i 172 wpisy na kartach. Rdzawa Entropia ma siedem etapów. Na pięciu kartach jej ST wynosi 15, a u vloriańskiego cythnigota wynosi 20. W Rwących Wodach i Dole z Kolcami zachowano powiązanie między pułapkami i odrębne skutki krytycznej porażki.

Na karcie Mechanicznej Belimarius przedmiot i zdolność „Mechaniczna Różdżka” mają osobne identyfikatory. Oba opisy wskazują zaklęcie 2. rangi.

### Pora Duchów

[Pora Duchów](lang/pl/compendium/pf2e.season-of-ghosts-bestiary.json) obejmuje 76 kart BN, 20 zagrożeń i 594 wpisy na kartach. Sześć odmian naśladowcy noppera-bo ma wspólną nazwę żetonu. Obie wersje gubernatora używają nazwy „Wiedza o Willowshore”, także przy kluczu `Willowshire Lore`. W wersji Usunięcia Dolegliwości na karcie Imprecasii i w kompendium zaklęć wzmocnienie do 3. rangi pozwala przeciwdziałać chorobie lub truciźnie. Wzmocnienie do 4. rangi obejmuje też klątwę.

W tekście źródłowym zdolności babci Hu sukces odsyła do samego siebie. W przekładzie stosuje się skutek krytycznego sukcesu ze stanem Przestraszony 1. Podobnie w Przerażającej Wizji wrogiej fasady porażka odsyła do siebie. Opis powtarza wizję i podaje skutki porażki wprost. Przy Papierowym Zdrewnieniu odwołanie do korzenia zastąpiono nazwą Ataku z karty waldgeista, Dłonią Zdrewnienia. W Wyniszczającym Lamencie zapisano „C3 a” łącznie jako „C3a”.

### Siedem Klęsk dla Sandpoint

Bestiariusz [Siedem Klęsk dla Sandpoint](lang/pl/compendium/pf2e.seven-dooms-for-sandpoint-bestiary.json) zawiera 53 karty BN i 16 zagrożeń. Spośród 555 wpisów na kartach 319 ma własny opis. W przypadku Czaszek Strachu i Płomieni przemknięcie poza zasięgiem ich wzroku pozwala przejść przez salę. Dopiero starcie run z oczodołów oślepia daną czaszkę.

### Odcienie Krwi

W bestiariuszu [Odcienie Krwi](lang/pl/compendium/pf2e.shades-of-blood-bestiary.json) sprawdzono 73 karty BN i 24 zagrożenia. Pułapka Pryzmatycznych Promieni ma cztery pryzmaty. Jednym testem można wyłączyć jeden z nich. Unieszkodliwienie całej pułapki wymaga czterech sukcesów.

Notatka Sługi Strzygi w PF2e 8.7.2 urywa się na „a moro”. Zakończenie o tym, że moroi potrzebuje zaproszenia do domu, pochodzi z pełnej wersji tego samego akapitu na karcie Pramatki Strzyg. W opisie tormonwirda użyto pisowni z nazwy karty.

### Cienie o Zachodzie Słońca

Bestiariusz [Cienie o Zachodzie Słońca](lang/pl/compendium/pf2e.shadows-at-sundown-bestiary.json) zawiera 13 kart BN i 5 zagrożeń. W Ucieczce z Piekła na karcie Powłoki Ileosy opis sukcesu w PF2e 8.7.2 odsyła do samego siebie. W przekładzie sukces odwołuje się do krytycznego sukcesu, z którego pochodzi dodatkowa akcja. Przy zwykłym sukcesie można ją wykorzystać tylko na Bieg.

### Grobowiec Króla Niebios

Bestiariusz [Grobowiec Króla Niebios](lang/pl/compendium/pf2e.sky-kings-tomb-bestiary.json) obejmuje 85 kart BN i 21 zagrożeń. Każda z pięciu odmian czerwia jaskiniowego ma kartę młodego osobnika i oddzielną kartę wylęgu larw. Dziewięć wariantów Rozpruwacza ze Związaną Duszą odróżnia charakter podany w nawiasie.

### Wojna Zarodników

Bestiariusz [Wojna Zarodników](lang/pl/compendium/pf2e.spore-war-bestiary.json) zawiera 61 kart BN, 17 zagrożeń i 698 wpisów na kartach. Na karcie Grzybowej Abominacji starszy podpis `Effect: Toxic Cloud` wskazuje na efekt `JWCcndHToYH8luab`. W polskim opisie i powiązanym efekcie występuje ta sama nazwa „Chmura Toksycznych Zarodników”.

### Skradzione Przeznaczenie

Bestiariusz [Skradzione Przeznaczenie](lang/pl/compendium/pf2e.stolen-fate-bestiary.json) zawiera 87 kart BN i 10 zagrożeń. Nazwy kart Harrow są zgodne z ekwipunkiem, a nazwy wspólnych zdolności wróżebnych ze słownikiem zdolności rodowych.

W opisie Naporu Cieni (Rush of Shadows) na karcie Markisha Aghayarei w PF2e 8.7.2 oba warianty dotyczą krytycznej porażki. W polskiej wersji przyjęto, że przy **porażce** cel zostaje odepchnięty o 10 stóp i zyskuje stan Osłabiony 1, a przy **krytycznej porażce** o 20 stóp i stan Osłabiony 2. Zachowano podstawowy rzut na Refleks o ST 36 i oryginalną formułę obrażeń.

### Siła Tysięcy

Bestiariusz [Siła Tysięcy](lang/pl/compendium/pf2e.strength-of-thousands-bestiary.json) zawiera 146 kart BN i 13 zagrożeń. Nazwy wariantów Kłębka Zaklęć odwołują się do rytuałów Konsekracja, Kontrolowanie Pogody i Uczta Bohaterów. Na pięciu kartach postaci bez cienia występuje ta sama nazwa Parzącego Jaja.

Okrzyk Bitewny Worknesh odsyła do efektu o tej samej nazwie (`Yqq4AkZ9lrm4CcID`). Na karcie Haibrama poprawiono literówkę „Haibam” w opisach.

### Dłoń Martwego Boga

Bestiariusz [Dłoń Martwego Boga](lang/pl/compendium/pf2e.the-dead-gods-hand-bestiary.json) zawiera 29 kart BN, 10 zagrożeń i kartę statku Provarion. W Postawie Żmii i Gradzie Ciosów Irabel etykiety `Effect: Asp Stance` i `Effect: Asp Coil` wskazują na jeden efekt (`7SFfnWTAUIjnbMfR`). Oba pola mają więc nazwę „Efekt: Postawa Żmii (Irabel)”.

Przy unieszkodliwianiu Dołu Pełnego Robactwa podstawowy rzut na Refleks o ST 20 zmniejsza 4k6 obrażeń od ognia. Z polecenia usunięto dodatkowe nawiasy i słowo `save`.

### Cykl Wrogości

Bestiariusz [Cykl Wrogości](lang/pl/compendium/pf2e.the-enmity-cycle-bestiary.json) zawiera 12 kart BN i 5 zagrożeń. Unieszkodliwienie Skażonej Wersji Roboczej wymaga dwóch sukcesów, a pełnego Cyklu Wrogości trzech. Na karcie Zridi przywrócono opis Rogu Zamglenia i jego aktywacji.

### Pełzająca Zaraza

Bestiariusz [Pełzająca Zaraza](lang/pl/compendium/pf2e.the-slithering-bestiary.json) zawiera 9 kart BN i 4 zagrożenia. Na karcie Globblita do odcięcia języka trzeba trafić w KP 18 i zadać co najmniej 6 obrażeń ciętych. W opisie drzwi przy Pułapce z Porażającymi Zwojami zapis `[BT 36]` oznacza próg uszkodzenia 36. Pozostawiono go w postaci źródłowej.

### Triumf Kła

Bestiariusz [Triumf Kła](lang/pl/compendium/pf2e.triumph-of-the-tusk-bestiary.json) zawiera 70 kart BN i 19 zagrożeń. W opisie zmiany broni na karcie Mologa użyto imienia z nagłówka karty. Źródło podaje w tym miejscu „Moloch”.

W Tumanie Kurzu Szczeciniastego Dzika (`Dustup`) PF2e 8.7.2 dwukrotnie podaje „Success”. Pierwszy wynik, który dodatkowo daje niewrażliwość na 24 godziny, zinterpretowano jako **krytyczny sukces**. Drugi pozostawiono jako zwykły sukces. Nie zmieniono rzutu na Wytrwałość o ST 17.

### Kłopoty w Grayce

Bestiariusz [Kłopoty w Grayce](lang/pl/compendium/pf2e.troubles-in-grayce-bestiary.json) zawiera 27 kart BN i 26 zagrożeń. W opisie Obdzieracza zachowano grę słów „Obdzieracz” i „Wydzieracz” odnoszącą się do wyglądu ofiar oraz krzyku kryptydy.

W rutynie Chwytających Klejnotów test Atletyki używa modyfikatora +14, zgodnie z podpisem przycisku.

### Kłopoty w Otari

Bestiariusz [Kłopoty w Otari](lang/pl/compendium/pf2e.troubles-in-otari-bestiary.json) zawiera 12 kart BN i 6 zagrożeń. W Magicznej Pułapce z Gwiezdnymi Nożami zapis `[BT 24]` oznacza próg uszkodzenia drzwi. W Potężnym Pchnięciu Kotgara zachowano pola `{item|name}` i `{item|system.description.value}`, dzięki którym Foundry pobiera nazwę i opis z karty zdolności.

### Vaultlines

W bestiariuszu [Vaultlines](lang/pl/compendium/pf2e.vaultlines-bestiary.json) karta Pożerających Węży odsyła przy porażce do tej samej porażki. W polskim opisie Widmowych Ukąszeń Węży przyjęto obrażenia jak przy sukcesie i dodatkowo 2k6 trwałych obrażeń od krwawienia. Przy krytycznej porażce krwawienie wzrasta do 4k6. Wartości i formuły pozostały bez zmian.

Opis odnowienia u Zwiastuna Zagłady używa w źródle nazwy „Lightning Blast”, choć zdolność na karcie nazywa się „Storm Blast”. W obu miejscach w przekładzie występuje Uderzenie Burzy. Na karcie Gałęzi Fasetala odwołania do węzła w opisach własnej postaci i projekcji dotyczą gałęzi. Węzeł Fasetala ma osobną kartę. W opisie Wysuszającej Aury pominięto urwany początek przykładu „(such”. Nadal obowiązuje zasada obniżenia wyniku rzutu dla stworzeń roślinnych i zbudowanych z wody.

### Wojna Nieśmiertelnych

W bestiariuszu [Wojna Nieśmiertelnych](lang/pl/compendium/pf2e.war-of-immortals-bestiary.json) w opisie sukcesu przeciwko Porywowi Wiatru po „pushed 15” brakuje jednostki. W polskim opisie wiatr odpycha stworzenie o 15 stóp, zgodnie z jednostką podaną dla pozostałych wyników rzutu. Na karcie Verexa zachowano oryginalną nazwę materiału „sloughstone” przy regeneracji i w etykiecie trafienia bronią.

### Strażnicy Dzikiej Kniei

Bestiariusz [Strażnicy Dzikiej Kniei](lang/pl/compendium/pf2e.wardens-of-wildwood-bestiary.json) zawiera 73 karty postaci i stworzeń oraz 17 zagrożeń. W opisie Zbieracza Żywności użyto wspólnego sformułowania dla Inrika, Koaty i Siostry Aldori z „Kingmakera”. W zdolnościach Starego Cierniokorego i Ruzadoi przyjęto imiona z nagłówków kart. W Pożerającej Szafie niejasne „each or two doors” odczytano jako wymóg osobnego testu przy zdejmowaniu każdego z dwóch skrzydeł drzwi.

W Obsypaniu Pyłkiem Pixie na karcie Strażnika Pixie Związanego z Cieniem Nadprzyrodzony Chłód zadaje 5k6 obrażeń od zimna. Opis i przycisk wskazują podstawowy rzut na Wolę o ST 24.

### Efekty zaklęć

W [kompendium efektów zaklęć](lang/pl/compendium/pf2e.spell-effects.json) sprawdzono 553 wpisy, 43 etykiety w polu `badges` i 16 pól tekstowych reguł. [Glosariusz](GLOSARIUSZ.md#efekty-zaklęć) wyjaśnia m.in. różnicę między Doładowaniem Eidolona a Wzmocnieniem Eidolona.

W **Kwasowym Chwycie** i wariancie **Przebiegu Dolegliwości** utrudniającym rzut obronny angielskie opisy nazywają ujemne modyfikatory premiami. W przekładzie są to kary statusowe zgodne z zaklęciami i ich regułami (odpowiednio –10 stóp i –2).

W dwóch efektach reguły PF2e dostosowano do opisów zaklęć.

- **Kły Węża** zadają obrażenia kłute oraz dodatkowe obrażenia od trucizny.
- **Krzepiąca Uwertura** do stopnia Mistrza włącznie zamienia porażkę w sukces. Na stopniu Legendy zapewnia automatyczny krytyczny sukces.

### Tabele losowe

W [69 tabelach losowych](lang/pl/compendium/pf2e.rollable-tables.json) sprawdzono 1465 wyników. Nazwy 1077 wyników powiązanych z dokumentami porównano z ekwipunkiem, kartami krytycznymi, bóstwami i zaklęciami. Podpisy 52 kart z Talii Punktów Bohaterstwa odpowiadają tytułom stron w [dzienniku](lang/pl/compendium/pf2e.journals.json). [Glosariusz](GLOSARIUSZ.md#tabele-losowe) opisuje zasady zapisu wyników.

W polskich tabelach 4. poziomu rzut na przedmioty zużywalne ma formułę `1d141`, a na przedmioty trwałe `1d99`. Dzięki temu można wylosować także dziewięć pozycji pomijanych przez formuły z PF2e 8.7.2.

### Inne efekty

W [kompendium innych efektów](lang/pl/compendium/pf2e.other-effects.json) sprawdzono 53 wpisy. Podpisy odsyłaczy odpowiadają polskim nazwom akcji, stanów, kart i sekcji dziennika. [Glosariusz](GLOSARIUSZ.md#inne-efekty) wyjaśnia m.in., czyj poziom określa liczbę tymczasowych PW z karty „Złap Oddech”.

„Złamana noga” na [karcie nr 41 Talii Trafień Krytycznych](lang/pl/compendium/pf2e.criticaldeck.json) nakłada karę statusową –15 stóp do Szybkości lądowej, zgodnie z opisem i regułą efektu.

### Zagrożenia i pułapki

W [kompendium zagrożeń](lang/pl/compendium/pf2e.hazards.json) sprawdzono 53 zagrożenia i 80 osadzonych wpisów. W **Wyrzutni Włóczni** akcja i atak mają tę samą nazwę, dlatego Babele rozróżnia je po identyfikatorach. W **Uścisku Potępionych** nawet przy krytycznym sukcesie stworzenie zyskuje stan Potępiony 1, zgodnie ze źródłem PF2e 8.7.2.

Kolejka `--queue` uwzględnia także opisy zagrożeń z pola `descriptionHazard` w bestiariuszach i zbiorach BN. Wcześniejsza kolejka 9544 opisów obejmowała wyłącznie pole `description`. [Glosariusz](GLOSARIUSZ.md#zagrożenia-i-pułapki) objaśnia nazwy pól i elementów pułapek.

### Atuty

W [kompendium atutów](lang/pl/compendium/pf2e.feats-srd.json) porównano z angielskim źródłem 6486 wpisów i 372 foldery. Przegląd objął nazwy, opisy, wymagania, etykiety reguł i nazwy efektów nakładanych na postać. Wszystkie wpisy sprawdzono automatycznie. Ręczna redakcja objęła nazwy oraz wybrane opisy, w tym atuty archetypów, biegłości i czarowania. [Glosariusz](GLOSARIUSZ.md#atuty) zawiera zasady doboru terminów.

W `rules` pozostają klucze lokalizacji PF2e oraz wyrażenia pobierające nazwę przedmiotu. W komendach rzutów tłumaczeniu podlega podpis po `#`. W odsyłaczach do stron dziennika znak `#` wraz z dalszą częścią adresu wskazuje konkretny fragment strony.

### Efekty atutów

W [kompendium efektów atutów](lang/pl/compendium/pf2e.feat-effects.json) sprawdzono 878 wpisów. Na podstawie atutów uzupełniono opisy efektów **Złoża Minerałów** i **Postura Tytana**. Odsyłacze w **Szybkim Wsparciu** i **Postawie Podsycanego Płomienia** prowadzą do odpowiednich atutów.

W obu wariantach **Szaleńczej Postaci**, ognistym i lodowym, reguła `BattleForm` ustawia Szybkość lądową 30 stóp i 2k8 obrażeń kłutych od szczęk. Szybkość latania pozostaje równa 40 stóp.

W opisach i regułach trzech kolejnych efektów przyjęto wartości z powiązanych atutów i akcji.

- **Wzmocnienie Skrzydeł** zwiększa Szybkość latania do 25 stóp.
- **Młodzieńczy Lot** zwiększa Szybkość latania z Lotu Żółtodzioba do 25 stóp. Efekt nie dolicza kolejnych 10 stóp.
- **Żywa Fortyfikacja** daje premię okolicznościową +1 do KP do końca pierwszej tury. Jeśli wybrana broń ma już cechę „parowanie”, premia wynosi +2.

### Akcje z przygód

W [akcjach z przygód](lang/pl/compendium/pf2e.adventure-specific-actions.json) poprawiono opisy i odsyłacze. W *Recruit Wildlife* sukces odsyła do krytycznego sukcesu, bo tylko tam opisano wspomniany atak wilkoworów. W *Loot the Vaults* podpis „Pas Długiego Życia” odpowiada przedmiotowi wskazanemu przez UUID.

W **Spojrzeniach w Zaświaty** Wyczucie Duchów pozostaje zmysłem precyzyjnym ze szczególnym wymogiem Szukania, by ustalić położenie Niewykrytej istoty. W **Rozstawieniu Snajperów** obie wzmianki dotyczą Łowców z Narlmarch. W **Skrócie przez Pustkowia** tabela obejmuje poziomy 5–6 i 7–8, zgodnie z [zakresem poziomów scenariusza Paizo](https://store.paizo.com/pfs-scenario-1-24-lightning-strikes-stars-fall/).

## Aktualizacja tłumaczenia

Wymagany jest Python 3.10 lub nowszy. Eksport systemu, kontrola danych i aktualizacja glosariusza korzystają z biblioteki standardowej. Tylko eksport z Transifex wymaga pakietów z [requirements.txt](requirements.txt).

```bash
python3 -m pip install -r requirements.txt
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

### Opcjonalny import z Transifex

[Downloader](tools/download_translate.py) korzysta ze zmiennej środowiskowej `TRANSIFEX_TOKEN` lub z pliku wskazanego przez `--env`. Wykonuje wyłącznie eksport. Nie wpisuj tokenu do kodu. Opcja `--resume` wznawia rozpoczęty eksport.

```bash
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

## Źródła i licencje

Autorzy wcześniejszego przekładu są wymienieni w [manifeście](module.json). Z projektu zachowano [licencję kodu](LICENSE), czcionkę [Girassol](licenses/Girassol-OFL.txt) i grafiki. Tekstom PF2e towarzyszą dołączone do systemu [ORC License](licenses/ORCLicense.md) oraz [Open Game License](licenses/OpenGameLicense.md).
