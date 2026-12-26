# Pathfinder 2e po polsku

Moduł `lang-pl-pf2e` do Foundry VTT 14.371. Źródłem obecnego wydania jest [PF2e 8.7.2](https://github.com/foundryvtt/pf2e/releases/tag/pf2e-8.7.2). Moduł korzysta z [Babele 2.9.1](https://foundryvtt.com/packages/babele) oraz wymaganej przez Babele biblioteki [libWrapper](https://foundryvtt.com/packages/lib-wrapper).

[Glosariusz](GLOSARIUSZ.md) · [Indeks EN → PL](glossary.json) · [Raport językowy](RAPORT.md) · [Postęp tłumaczenia](POSTEP.md) · [Dodatki](https://github.com/Lioheart/lang-pl-addons-pf2e)

## Instalacja

1. Zatrzymaj Foundry. Jeśli masz już katalog `Data/modules/lang-pl-pf2e`, przenieś go w całości do kopii zapasowej poza `Data/modules`. Starszy moduł ma ten sam identyfikator i może zawierać własne kompendia.
2. Umieść pliki modułu z wydania na GitHubie w katalogu `Data/modules/lang-pl-pf2e`. Manifest powinien znajdować się pod ścieżką `Data/modules/lang-pl-pf2e/module.json`.
3. Uruchom Foundry z PF2e. Włącz libWrapper, Babele i polskie tłumaczenie. Ustaw język polski i przeładuj świat. Do tłumaczenia samego Foundry można dodatkowo użyć PolishCore.

Polskie tłumaczenie systemu działa samodzielnie z Babele. Do tłumaczenia interfejsu i kompendiów dodatkowych modułów włącz osobno [lang-pl-addons-pf2e](https://github.com/Lioheart/lang-pl-addons-pf2e).

## Działanie w grze

- **Nazwa oryginalna** pokazuje nazwę angielską na kartach przedmiotów, BN-ów, zagrożeń i pojazdów, jeśli Babele ją zapisało.
- **PL / EN** na edytowalnym przedmiocie przełącza treść według [wzorca z tłumaczenia D&D 5e](https://github.com/Lioheart/lang-pl-dnd5/blob/main/scripts/item-payload-language-toggle.js). Zachowuje główną nazwę, a przed przełączeniem na EN zapisuje zmieniane teksty w polskiej wersji. Powrót do PL odtwarza tę kopię. Przycisk omija kompendia oraz niezidentyfikowane przedmioty.
- **Odśwież tłumaczenie** pobiera teksty aktora i rozpoznanych przedmiotów z kompendium. Może zastąpić lokalne opisy. Opcja zmiany nazw aktora i żetonów na oglądanej scenie jest domyślnie wyłączona i wymaga uprawnień MG.
- **Zaklęcia** zachowują kody czasu i zasięgu używane przez PF2e. Skrypt uzupełnia glify akcji, podpowiedzi i polskie etykiety, także w przeglądarce kompendiów.
- **Drużyna i pauza** korzystają z grafiki oryginalnego tłumaczenia. Podmiana ikony obejmuje tylko domyślny obraz PF2e. Przy uruchomieniu świata zapisuje ją aktywny MG. W ustawieniach można pozostawić obsługę grafiki pauzy modułowi Workbench lub Sundry.
- **Czcionka** nagłówków korzystających ze zmiennej `--serif-condensed` to oryginalny Girassol Regular. Modesto Condensed pozostaje czcionką zapasową.

Wpisy `languages` w [module.json](module.json) wczytują cztery słowniki systemowe. Warunkowe słowniki dodatkowych modułów obsługuje manifest `lang-pl-addons-pf2e`.

## Skąd pochodzi przekład

Porównano [starsze tłumaczenie 0.8.2.0](https://gitlab.com/bartlomiejbielecki/pf2e-polskie-tlumaczenie/-/tree/39cced7b043d9b4b60325a381c421d794e826f0e), [projekt Transifex](https://app.transifex.com/foundry_pl/pf2e-pl/content/) oraz [stary moduł dodatków](https://github.com/Lioheart/lang-pl-addons-pf2e). Eksport Transifex obejmował 185 zasobów w dwóch językach. Przy pierwszym przeniesieniu sprawdzano najpierw parę EN/PL z Transifex, następnie GitLab. Zmienione teksty porównywano z nowym źródłem. Dalsze aktualizacje w pierwszej kolejności zachowują ręczne poprawki z tego repozytorium.

Źródła i przekłady znajdują się w `lang/en` i `lang/pl`, zgodnie z układem [projektu lang-pl-dnd5](https://github.com/Lioheart/lang-pl-dnd5). Tak jak w [starszym module z GitLaba](https://gitlab.com/bartlomiejbielecki/pf2e-polskie-tlumaczenie/-/blob/main/module.json) każdy z czterech słowników PF2e ma osobny wpis w [module.json](module.json). Kompendia systemu są w `lang/{en,pl}/compendium`.

W wydaniu dla PF2e 8.7.2 najpierw uzupełniono 9544 główne opisy z kolejki wygenerowanej przez `tools/report.py` dla pola `entries → klucz dokumentu → description`. Późniejsza redakcja objęła również notatki na kartach, strony dzienników, opisy osadzonych przedmiotów, zagrożenia i podpisy rzutów. [Raport](RAPORT.md) podaje liczby dla poszczególnych kompendiów.

### Status redakcji

Z oryginałem porównano [wszystkie 105 plików](POSTEP.md). To cztery słowniki interfejsu, słownik folderów oraz 100 kompendiów systemu, w tym 66 bestiariuszy i zbiorów BN. Identyczny tekst po obu stronach może być nazwą własną, wspólnym terminem lub poleceniem Foundry. W wyrażeniach w nawiasach kwadratowych zachowano składnię i parametry, a w rzutach przetłumaczono etykiety po `#`. Poniżej opisano wyjątki i rozbieżności w źródłach.

Przy tłumaczeniu wykorzystano glosariusz, powtarzające się fragmenty wcześniejszego przekładu i lokalny model [OPUS-MT EN–PL z projektu Tatoeba Translation Challenge](https://github.com/Helsinki-NLP/Tatoeba-Challenge/tree/master/models/eng-pol) zespołu Helsinki-NLP (opus-2021-02-19, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). Wagi modelu nie wchodzą w skład modułu. Do porównania z oryginałem służą katalogi EN oraz przycisk PL / EN na przedmiotach.

Pliki EN porównano z eksportem [wydania systemu](https://github.com/foundryvtt/pf2e/releases/tag/pf2e-8.7.2). Suma SHA-256 pobranego pliku `json-assets.zip` wynosi `cc59653583a7d341061114e204773e25d9f0858566ad0d3d36f5fab17f01a854`. Niektóre błędy są już obecne w wydaniu źródłowym, np. rozbieżność ST 31 w opisie i ST 32 w teście przedmiotu Mindrender Baton oraz `inflicts:ddazzled` w Blindpepper Tube. Parametry mechaniki pozostają zgodne z EN.

Dwa niejasne sformułowania w źródle rozstrzygnięto redakcyjnie. W opisie **Wzmocnienia Eidolona** odporność wynosi połowę rangi zaklęcia, minimum 1. Efekt PF2e zawiera formułę `floor(@item.level/2)` bez jawnego minimum. W **Uderzeniu Gromu** modyfikator –1 opisano jako karę okolicznościową. Tłumaczenie nie zmienia działania reguł systemu.

W [kompendium bóstw](lang/pl/compendium/pf2e.deities.json) wielokropek w opisie Zibika oznacza urwane zdanie w wydaniu angielskim. Wpis *Shoanti Animism* ma puste pola edyktów i anatemy. We wpisach *Neshen* i *Yig* pola tytułu oraz obszarów zainteresowania powtarzają tę samą treść. Zachowano dane z wydania PF2e bez dopisywania brakujących zasad. W opisie Zogmugot ogólniej oddano wzmiankę o ryzyku utonięcia.

Przy zmianie wydania ponownie sprawdź wpisy, których źródła się zmieniły. Po redakcji nowego bestiariusza dopisz jego identyfikator do `REVIEWED_BESTIARIES` w [tools/report.py](tools/report.py). Pozostałe pliki dodaj do `REVIEWED`. Usuń plik z `PARTIAL_REVIEW`, jeśli tam występuje, i odśwież wykaz poleceniem `python3 tools/report.py`.

### Ekwipunek

Wszystkie 6005 wpisów [ekwipunku](lang/pl/compendium/pf2e.equipment-srd.json) przeszło korektę językową i kontrolę techniczną względem wydania 8.7.2. Sprawdzono nazwy i warianty przedmiotów, opisy, notatki dla MG, etykiety reguł i podpisy odsyłaczy. W 15 opisach jedyną treścią jest polecenie `@Embed`. Foundry wstawia tam tekst z kompendium zdolności klasowych.

W [efektach ekwipunku](lang/pl/compendium/pf2e.equipment-effects.json) potężniejszy Mutagen Giętkich Ramion zwiększa zasięg wręcz o 15 stóp, zgodnie z opisem przedmiotu i regułą PF2e. Angielski opis efektu podaje 10 stóp. W miksturze zionięcia młodego srebrnego smoka przyjęto zimno zgodnie z formułą `4d6[cold]`, choć zdanie w źródle mówi o ogniu.

W wydaniu 8.7.2 kilka rozbieżności wymaga decyzji MG.

- **Płaszcz Monolitu (Większy)** ma Szybkość latania 50 stóp w statystykach i 40 stóp w opisie wirnika.
- **Pakt Udręczonego Niszczyciela** ma dwa ostatnie wyniki testu oznaczone jako „Porażka”.
- **Berło Zakłóceń Międzywymiarowych** przy jednej lub dwóch połączonych częściach może wyświetlać niższy modyfikator od użytego w formule rzutu. Przykładowo podpis `+30` towarzyszy rzutowi `1d20+32`. Zachowano oryginalne formuły i podpisy.
- **Przewody Śluzowe (Jaskiniowa Zaraza)** opisują wydzielinę zarówno jako czarną, lepką maź, jak i zielonkawy olej.
- **Rylec Zwiastuna Słońca** wykonano według opisu z ostrogi boskiego koguta. Wymagania przy wytwarzaniu wymieniają pióra.
- **Bicz z Pnącza** zadaje według opisu obrażenia obuchowe lub cięte, a w przykładzie również kłute. Modyfikator ataku wynosi +22 plus premia broni. W przykładzie podano łącznie +24, choć broń ma premię +1.

### Zdolności chowańca

W PF2e 8.7.2 [Chowaniec Nieustającej Niedoli](lang/pl/compendium/pf2e.familiar-abilities.json) przedłuża o 1 rundę jeden wybrany negatywny stan. Każde wystąpienie stanu można przedłużyć tylko raz. W [opisie patrona Niechęć](lang/pl/compendium/pf2e.classfeatures.json) efekt obejmuje wszystkie negatywne stany i nie podano ograniczenia liczby użyć. Zachowano obie wersje zgodnie z ich angielskimi źródłami.

### Dziedzictwa

W [kompendium dziedzictw](lang/pl/compendium/pf2e.heritages.json) sprawdzono 357 opisów, 55 folderów oraz 11 tekstów i etykiet reguł. W 339 wpisach nazwa pochodzenia odpowiada [kompendium pochodzeń](lang/pl/compendium/pf2e.ancestries.json). Pozostałe 18 to dziedzictwa wszechstronne. [Glosariusz](GLOSARIUSZ.md#dziedzictwa) wyjaśnia m.in. oba warianty Pływającego Zwierzęcia.

W wydaniu 8.7.2 u **Owocowego Leszego** liczba kości leczenia w formule rośnie wraz z poziomem. Tekst po formule również wymienia dodatkowe 1k8 PW za każde 2 poziomy powyżej 1. W przekładzie zachowano oba zapisy źródłowe.

### Postacie ikoniczne

[Kompendium postaci ikonicznych](lang/pl/compendium/pf2e.iconics.json) zawiera 90 kart i 1000 osadzonych wpisów. Historie postaci znajdują się w 60 polach `backstory`, a 603 opisy na kartach w polach `items`. W [raporcie](RAPORT.md) uwzględnia je kolumna „Wszystkie pola EN = PL”. Pozostałe przedmioty na kartach korzystają z przekładów kompendiów źródłowych.

Opisy na kartach zachowują zasady z odpowiedniej wersji postaci. Na przykład na 1. i 3. poziomie Szał Amiri nakłada karę –1 do KP. Na 5. i 7. poziomie opis Szału pomija tę karę i inaczej określa, kiedy można ponownie zyskać tymczasowe PW.

### Gotowe postacie do przygód

W [kompendium Paizo](lang/pl/compendium/pf2e.paizo-pregens.json) jest 59 kart postaci i 2 karty chowańców w 13 folderach. Przekład obejmuje 1253 wpisy osadzone na kartach, w tym 989 opisów. W [raporcie](RAPORT.md) opisy te wliczają się do ostatniej kolumny. Historie i notatki zachowano w oryginalnych polach `backstory`, `appearance` i `campaignNotes`. W tekstach Grimmnir, Izni, Quizrel i Rhina angielski eksport zawiera łącznie 12 znaczników `</span>` bez znacznika otwierającego. W polskich akapitach je pominięto.

Niektóre karty w PF2e 8.7.2 korzystają ze starszych zasad. Na przykład Tytaniczny Zapaśnik na karcie Bookera Kaara wymienia cztery manewry. [Współczesny atut](lang/pl/compendium/pf2e.feats-srd.json) pozwala również Przemieścić przeciwnika. W tłumaczeniu każdej karty zachowano jej własną wersję zasad. [Glosariusz](GLOSARIUSZ.md#gotowe-postacie-do-przygód) wyjaśnia też różnice w nazwach pochodzeń i zaklęć.

### Bonusy Stowarzyszenia Odkrywców

W [kompendium bonusów](lang/pl/compendium/pf2e.pathfinder-society-boons.json) sprawdzono 157 nazw i opisów, 47 wymagań, 2 nazwy efektów nakładanych na postać i 100 odsyłaczy. [Glosariusz](GLOSARIUSZ.md#bonusy-stowarzyszenia-odkrywców) wyjaśnia nazwy frakcji, poziomy Reputacji i różnicę między Światowym Podróżnikiem a Obieżyświatem.

W PF2e 8.7.2 kilka zapisów wymaga uwagi.

- W wymaganiu **Niezłomnego Kompasu Wayfinder** widnieje „Vigilant Sea”. Zgodnie z jego opisem użyto nazwy frakcji Czujna Pieczęć. W **Towarzyszu Leszym** przy Przekwalifikowaniu wskazano atut Chowaniec Leszy wymieniony na początku opisu.
- Angielskie opisy **Usunięcia Stanu Odkrywcy** i **Skruszonego Odkrywcy** mają zamienione śródtytuły. Polskie śródtytuły odpowiadają nazwom i działaniu bonusów.
- **Ofiara Krwi** i **Wpływ Fey** mają w źródle ten sam akapit o obrzędach w Bhopanie. Zachowano obie wersje z właściwymi kategoriami i dodatkowym odsyłaczem do atutu we Wpływie Fey.
- Wszystkie trzy warianty **Iskry Życia** opisują Wskrzeszenie Umarłych jako rytuał. **Plan Wskrzeszenia** odróżnia zaklęcie Wskrzeszenie Umarłych od rytuału Wskrzeszenie. Każdy bonus zachowuje brzmienie swoich zasad.

### Dzienniki

W [siedmiu dziennikach](lang/pl/compendium/pf2e.journals.json) PF2e 8.7.2 jest łącznie 539 stron, z czego 535 zawiera pole `text`. Cztery strony mają tylko tytuł. W [raporcie](RAPORT.md) teksty stron wliczają się do kolumny „Wszystkie pola EN = PL”. [Glosariusz](GLOSARIUSZ.md#dzienniki) opisuje zasady zapisu tytułów, odsyłaczy i rzutów.

W źródle występuje kilka rozbieżności istotnych przy grze.

- **Poszukiwacz Niebios Jalmeri** ma do wyboru dwa atuty, ale oba odsyłacze wskazują Zaklęcia Qi. Zachowano oba identyfikatory.
- W opisie **Gwiezdnego Wartownika** dwa różne zaklęcia mają ten sam podpis. Drugi podpis poprawiono na „Atak Lśniących Gwiazd” zgodnie z identyfikatorem zaklęcia.
- Niektóre nagłówki klas różnią się od zdolności osadzonych przez `@Embed`. U **Przywoływacza** pod „Bliźniaczymi Niszczycielami” jest Wspólny Refleks, a u **Wiedźmy** pod „Wolą Ucznia” jest Specjalizacja w Broni. U **Wynalazcy** i **Taumaturga** pod „Determinacją” jest Dwojaka Wola. Zachowano polecenia z wydania systemu.
- W **Automatycznym Zwiększaniu Premii** tabela na 17. poziomie podaje dwie umiejętności z premią +1, a opis wyboru na 20. poziomie mówi o trzech. W **Efektach Pogodowych** przedziały temperatur częściowo na siebie zachodzą. W obu miejscach zachowano wartości źródłowe.

### Kingmaker

W [kompendium Kingmaker](lang/pl/compendium/pf2e.kingmaker-features.json) sprawdzono 132 wpisy, w tym 49 aktywności, 17 atutów i 9 cech królestwa oraz 57 wpisów dotyczących armii. [Glosariusz](GLOSARIUSZ.md#kingmaker) objaśnia m.in. różnicę między aktywnościami armii a akcjami wojennymi.

W wydaniu PF2e 8.7.2 trzy opisy zwykłego sukcesu odsyłają omyłkowo do tego samego wyniku. W tłumaczeniu przyjęto, że punktem odniesienia jest krytyczny sukces, z wyjątkami podanymi w opisie zwykłego sukcesu.

- **Nawadnianie** nie daje zwrotu PZ przy zwykłym sukcesie.
- **Przysięga Wierności** pozwala przyjąć grupę do królestwa bez zajmowania jej heksu. Koszt w PZ określa rzut jedną Kością Zasobów.
- **Prośba o Pomoc Zagraniczną** daje do wyboru PZ z rzutu jedną Kością Zasobów albo premię okolicznościową +2 do testu.

W opisie taktyki **Skrwawiona, lecz Niezłomna** użyto nazwy „Manewr” zgodnej z kartą armii i regułą `maneuver-check`. W taktyce **Strzelec Wyborowy** modyfikator –2 nazwano karą statusową zgodnie z wartością w regule i dalszą częścią opisu. W atucie **Wolność i Sprawiedliwość** zachowano podane w opisie ograniczenie premii do testów opartych na Lojalności. Sama reguła systemu wymienia tylko dwie aktywności. Tłumaczenie pozostawia mechanikę systemu bez zmian.

### Zaklęcia i rytuały

W [kompendium zaklęć](lang/pl/compendium/pf2e.spells-srd.json) sprawdzono 2036 wpisów, w tym 2033 opisy, 5 notatek MG i 138 wariantów. Trzy wpisy zawierają notatkę MG bez publicznego opisu. Spośród wariantów 119 ma własną nazwę, 18 zmienia wyłącznie cel, a jeden zmienia tylko czas rzucania. [Glosariusz](GLOSARIUSZ.md#zaklęcia-i-rytuały) opisuje zapis wzmocnień, wariantów i testów rytuałów.

W kilku miejscach angielski opis w PF2e 8.7.2 jest niespójny. W tłumaczeniu przyjęto następujące odczytania.

- W **Poniżających Przechwałkach** dodatni modyfikator +1 jest premią statusową, zgodnie z opisem wzmocnienia. We **Wspólnym Posiłku** i **Uderzeniu Gromu** ujemne modyfikatory do testów i rzutu obronnego są karami okolicznościowymi.
- W **Komunikacji z Corazalem** i **Boskim Spojrzeniu** opis sukcesu odsyła do samego siebie. Przyjęto efekt krytycznego sukcesu z ograniczeniem podanym przy zwykłym sukcesie.
- We **Wzmocnieniu Eidolona** odporność wynosi połowę rangi zaklęcia, co najmniej 1. W **Oddechu Zimy** gość wybiera jedno z wymienionych zaklęć. Oryginał zapowiada pięć, ale wymienia cztery.
- W **Zawieszonej Zemście** ostatni wyzwalacz występuje w oryginale dwukrotnie. W przekładzie występuje raz, na liście wyzwalaczy.
- W **Oczyszczającym Impulsie** opis wzmocnienia 8. rangi podaje 2k8 trwałych obrażeń od witalności. Wbudowana formuła `@Damage` przy wartości `@item.level` co najmniej 5 wybiera 1k8. Zachowano oryginalną formułę i wartość z opisu. Tłumaczenie nie zmienia mechaniki systemu.

### Pojazdy

W [kompendium pojazdów](lang/pl/compendium/pf2e.vehicles.json) sprawdzono 100 pojazdów i 184 przypisane im zdolności. Źródło zawiera 69 opisów pojazdów i 182 opisy zdolności. W przypadku jednostek **Baochuan** i **Karakoa** całą regułę podatności na ogień podano w nazwie zdolności. [Glosariusz](GLOSARIUSZ.md#pojazdy) opisuje nazwy akcji, specjalizacje Wiedzy i terminy z kart pojazdów.

- W PF2e 8.7.2 **Wóz Medyczny** nie ma pola testu Pilotażu. Przy **Tytanicznym Miażdżycielu** podano ST 34 dla Wiedzy o Prowadzeniu Pojazdów, a przy Rzemiośle nie podano ST. Nie dopisano brakujących wartości.
- W zapisie Szybkości **Smoka Oblężniczego** odczytano `40 fly 120 feet` jako 40 stóp na lądzie i 120 stóp w locie. Przy **Welocypedzie** zasady wiosłowania opisano po polsku przed oryginalnym dopiskiem `[as rowed]`.
- **Obrona Pryzmatyczna** Złotego Mostu Vonthosa przyznaje odporność 20 na wybrany rodzaj obrażeń. Ostatnie zdanie oryginału nazywa ten sam efekt niewrażliwością. W przekładzie zachowano odporność 20 do następnej aktywacji.

### Zdolności z bestiariusza

[Słownik zdolności](lang/pl/compendium/pf2e.bestiary-ability-glossary-srd.json) zawiera 55 nazw i 11 pól opisu. W PF2e 8.7.2 pełny tekst 43 zdolności pochodzi z [pl.json](lang/pl/pl.json) przez `@Localize`. Osiem kolejnych łączy taki odsyłacz z parametrami w kompendium. Trzy mają własne opisy, a premia statusowa +1 do rzutów obronnych przeciwko magii ma tylko nazwę i regułę mechaniczną.

W **Połknięciu w Całości** i **Tratowaniu** zachowano oryginalne pola `[Listed Size]`, `[Size]` i `[Listed Strike]`. Polskie objaśnienia poprzedzają nawiasy. W **Pochłanianiu** polski tekst zachowuje zamknięcie akapitu, którego brakuje w EN przed odsyłaczem do efektu.

W angielskim interfejsie etykieta `AttackEffectGreaterConstrict` brzmi „Improved Constrict”. System przypisuje ją do zdolności `greater-constrict`, więc karta ataku i [glosariusz](GLOSARIUSZ.md#zdolności-z-bestiariusza) używają tej samej nazwy „Większe Zaciskanie”.

### Efekty bestiariusza

W [kompendium efektów bestiariusza](lang/pl/compendium/pf2e.bestiary-effects.json) sprawdzono 720 nazw, 713 opisów, 26 etykiet w `badges`, 24 pola w `rules` i jedną notatkę MG. **Złowrogie Oko** ma opis wyłącznie w `gmNote`. Sześć innych efektów ma w katalogu tłumaczeń tylko nazwę. [Glosariusz](GLOSARIUSZ.md#efekty-bestiariusza) rozróżnia m.in. aury o podobnych nazwach.

- **Harmonizująca Aura** w wariancie dla wrogów nakłada kary statusowe –2 do rzutów na obrażenia od dźwięku oraz –1 do KP i rzutów obronnych przeciwko efektom dźwiękowym i słuchowym. Angielski opis nazywa te ujemne modyfikatory premiami. W przekładzie uwzględniono wartości z reguł PF2e.
- Obie wersje **Latarni Nadziei** odsyłają do zaklęcia **Fala Rozpaczy**. Polska etykieta wariantu Gestalt używa nazwy tego zaklęcia, choć angielska etykieta podaje „Crushing Despair”. W PF2e 8.7.2 obie reguły sprawdzają warunek `crushing-despair`, a zaklęcie ma identyfikator `wave-of-despair`. Przekład nie zmienia tego warunku.

### Zdolności rodowe bestiariusza

W [słowniku zdolności rodowych](lang/pl/compendium/pf2e.bestiary-family-ability-glossary.json) sprawdzono 487 nazw i opisów, 74 foldery, 2 notatki MG, 5 nazw efektów w `selfEffect` i 4 pola tekstowe reguł. Dwie reguły zawierają wyłącznie znaczniki i odwołania systemowe. W rzutach przetłumaczono 39 podpisów po `#`. Pola `[damageType]`, `[save effect]` i `[Nymph Effect]` zachowują oryginalną pisownię.

[Glosariusz](GLOSARIUSZ.md#zdolności-rodowe-bestiariusza) rozróżnia warianty zdolności przypisane do konkretnych stworzeń. Przy porównywaniu kart z PF2e 8.7.2 warto uwzględnić dwie rozbieżności w źródle.

- W **Instynktownym Wyzwaniu** angielski opis wymienia smoka fortuny. Zdolność należy do smoka omenów i odwołuje się do jego reakcji **Wyzwanie Losu**. Polski opis wskazuje smoka omenów.
- W atucie [Zwierzę Domowe](lang/pl/compendium/pf2e.feats-srd.json) opcja **Kopacz** (Burrower) ma w źródle UUID `ICnpftxZEilrYjn0`. Prowadzi on do **Klątwy Zwierzołaka**. Zachowano identyfikator z PF2e i podpis odpowiadający zdolności zwierzęcia.

### Krypty Abominacji

[Bestiariusz przygody](lang/pl/compendium/pf2e.abomination-vaults-bestiary.json) zawiera 97 postaci i stworzeń oraz 15 zagrożeń. Sprawdzono cztery foldery, 1210 osadzonych wpisów, 830 opisów na ich kartach, 879 odsyłaczy i 53 podpisy rzutów. [Glosariusz](GLOSARIUSZ.md#krypty-abominacji) wyjaśnia nazwy stworzeń, zdolności i miejsc. Pełne nazwy i skrócone podpisy żetonów mogą się różnić.

Przy redakcji przeniesiono poprawki identycznych angielskich tekstów do 65 pozostałych bestiariuszy i zbiorów BN. W [wykazie postępu](POSTEP.md) zaznaczenie oznacza sprawdzenie całego pliku. Test powtórzeń porównuje opisy w innych bestiariuszach z opisami z tej przygody.

W źródle PF2e 8.7.2 są trzy szczegóły istotne przy prowadzeniu przygody.

- **Pułapka z Oszałamiającym Gazem** ma w ostatnim wyniku rzutu nagłówek „Critical Effect”. Treść odwołuje się do porażki i podwaja obrażenia, dlatego w przekładzie widnieje „Krytyczna Porażka”.
- **Wybuch Mocy** w Wybuchowej Zapadce opisuje uniknięcie obrażeń przy sukcesie. Przycisk rzutu na Wytrwałość o ST 29 ma w systemie parametr `basic`. Zachowano opis i parametr z oryginału.
- W jednym z wariantów **Halucynacji** powtarza się akapit o krytycznym sukcesie. Oba akapity pozostały na karcie.

### Era Popiołów

[Bestiariusz Ery Popiołów](lang/pl/compendium/pf2e.age-of-ashes-bestiary.json) obejmuje sześć ksiąg, 103 postacie i stworzenia oraz 27 zagrożeń. Na kartach sprawdzono 1438 osadzonych wpisów, w tym 1007 pól opisu. W całym bestiariuszu są 894 odsyłacze UUID i 52 podpisy rzutów po `#`. [Glosariusz](GLOSARIUSZ.md#era-popiołów) wyjaśnia nazwy własne i znaczenie powtarzających się terminów.

W PF2e 8.7.2 niektóre karty zachowują starsze nazwy zaklęć. W nazwie na karcie stosujemy przekład z przygody, a przy odsyłaczu do kompendium nazwę wskazanego zaklęcia.

- Wendigo ma na karcie **Spacer w Chmurach** (*Wind Walk*). Wyzwalacz **Pędu z Wiatrem** odsyła do **Migracji** (*Migration*).
- **Aluum Związany z Duchem** ma na karcie **Związanie Duszy** (*Bind Soul*). Jego zdolności odsyłają do **Przejęcia Duszy**. W angielskim opisie **Wrzasku Duszy** omyłkowo występuje aluum egzekutor. Polski opis wskazuje posiadacza zdolności. Obrażenia wynoszą 16k6 u aluuma związanego z duchem i 9k6 u egzekutora.

### Agenci Edgewatch

[Bestiariusz Agentów Edgewatch](lang/pl/compendium/pf2e.agents-of-edgewatch-bestiary.json) obejmuje sześć ksiąg, 147 postaci i stworzeń oraz 37 zagrożeń. Na kartach sprawdzono 1888 osadzonych wpisów, w tym 1286 opisów. W całym pliku zweryfikowano 1011 odsyłaczy UUID i 47 podpisów rzutów po `#`. [Glosariusz](GLOSARIUSZ.md#agenci-edgewatch) wyjaśnia nazwy postaci, przedmiotów i zdolności.

W źródłach PF2e 8.7.2 warto zwrócić uwagę na kilka różnic między opisami a działaniem kart.

- **Miotacz Beczek** ma w opisie Nakręcania podpis „Złodziejstwa o ST 31”, ale kliknięcie uruchamia polecenie `[[/act disable-device dc=33]]`. Zachowano obie wartości z oryginału.
- **Komandos Gwiezdnej Straży** ma zdolność o angielskiej nazwie *Binding Blast*. Opis mówi o błysku i stanach Zamroczony oraz Oślepiony. Stąd polska nazwa **Oślepiający Wybuch**.
- W **Wydajnym Nakręcaniu** mechanicznego amalgamatu i **Anatomii Proteańskiej** imentesha źródło wspomina inne stworzenia. Polskie opisy odnoszą się do właścicieli zdolności. W **Jeźdźczyni Koszmaru** z Eterycznego Wypadu korzystają jędza i jej wierzchowiec.
- Na karcie **Pełzającej Szczeliny** odsyłacz w opisie Dołu Pozawymiarowego ma podpis *Grab*, chociaż prowadzi do *Improved Grab*. Zachowano podpis odpowiadający Złapaniu i oryginalny identyfikator Ulepszonego Złapania.

Test powtórzeń porównuje pełne opisy ze sprawdzonych bestiariuszy z wpisami we wszystkich zbiorach BN o identycznym angielskim tekście. Obejmuje też notatki i pola zagrożeń. W [wykazie postępu](POSTEP.md) zaznaczamy plik dopiero po redakcji całego zbioru.

### Bastion Bluźnierstw

[Bestiariusz Bastionu Bluźnierstw](lang/pl/compendium/pf2e.bastion-of-blasphemies-bestiary.json) obejmuje 68 postaci i stworzeń oraz 22 zagrożenia. Sprawdzono 614 osadzonych wpisów, w tym 340 opisów, a także 480 odsyłaczy UUID i 23 podpisy rzutów po `#`. [Glosariusz](GLOSARIUSZ.md#bastion-bluźnierstw) wyjaśnia m.in. różnicę między widmem, duchem a nawiedzeniem.

- **Voldrak** ma w oryginale PF2e 8.7.2 pusty ST rzutu na Wolę w Przerażającej Obecności. Zachowano oryginalną komendę `@Check[will|dc:|options:area-effect,inflicts:frightened]`. Przy stole ST musi ustalić MG.
- **Shirail Animender** ma trzy listy boskich zaklęć wrodzonych. W opisie Rzucania Zaklęć zastosowano tradycję boską także przy ST, choć w jednym zdaniu oryginału pojawia się tradycja okultystyczna.
- W opisie **Sługi ze Zwierzęcą Czaszką** uwzględniono Atak dziobem z karty kucharza. W oryginalnym wyliczeniu występują tylko rogi i szczęki.
- W opisie **Pożyczonej Skóry** imię Alisendry zapisano tak jak na karcie i w nazwie jej wachlarza. W notatkach MG pamiątki rodu Arudora zachowują układ akapitów z bestiariusza.

### Battlecry!

[Bestiariusz Battlecry!](lang/pl/compendium/pf2e.battlecry-bestiary.json) obejmuje 55 oddziałów, 50 notatek i 386 osadzonych wpisów, w tym 272 opisy. Sprawdzono 118 odsyłaczy UUID, 63 odwołania do interfejsu i 9 podpisów rzutów po `#`. Dwa niezmienione tytuły reguł zawierają wyłącznie zmienną `{item|name}` i ikonę akcji. [Glosariusz](GLOSARIUSZ.md#battlecry) opisuje nazwy oddziałów i warianty ich akcji.

W PF2e 8.7.2 występują rozbieżności, które mogą mieć znaczenie podczas gry.

- **Gąszcz Dezullonów** ma na karcie 270 PW, a w opisie Obrony Oddziału 180 PW. **Tłum Szkieletów** ma odpowiednio 90 i 240 PW. Zachowano wartości i progi z poszczególnych pól oryginału.
- W **Skoordynowanych Manewrach** mnichów polecenie `[[/act reposition]]` występuje dwa razy. Tekst wymienia także Przewracanie, ale oba przyciski uruchamiają Przemieszczenie. Zachowano oryginalne polecenia.
- W **Oddziale Konnym** jeźdźców z Qadiry i xulgathów opis dotyczy właściciela zdolności. Źródło wspomina w obu miejscach Burzę Walkirii. W **Salwie z Proc** za pociski chwytają zwiadowcy boggardów zgodnie z kartą oddziału.
- W **Chwytających Żuwaczkach** mrówek opis wskazuje Szał Żuwaczek zgodnie z wymaganiami akcji. W oryginale zdolność odsyła w tym miejscu do samej siebie.
- **Pospiesznie Zastawione Pułapki** koboldów nakładają karę statusową –5 stóp do Szybkości podczas krwawienia. Rodzaj kary odpowiada regule `FlatModifier` w [efekcie pułapek](lang/pl/compendium/pf2e.bestiary-effects.json). W angielskim opisie akcji widnieje *enhancement penalty*.

### Blog Paizo

[Bestiariusz z bloga Paizo](lang/pl/compendium/pf2e.blog-bestiary.json) zawiera 31 kart i 297 osadzonych wpisów. Sprawdzono 181 opisów, siedem notatek publicznych i jedną prywatną, 111 odsyłaczy UUID, pięć odwołań do interfejsu oraz sześć podpisów rzutów po `#`. [Glosariusz](GLOSARIUSZ.md#blog-paizo) wyjaśnia gry słów z primaaprilisowych wpisów.

W dwóch opisach w PF2e 8.7.2 brakuje nazw zdolności. W polskiej wersji uzupełniono je na podstawie kart i odpowiadających im atutów.

- Po **Skuleniu się** Duhgik napastnik zyskuje na 24 godziny niewrażliwość na tę reakcję Duhgik.
- Urok może zużyć dzienne użycie **Krystalicznego Pyłu**, aby zachować dzienne użycie **Wyprzedzającej Rekonfiguracji**.

W opisach **Tłuszczu** i **Niewidzialnego Sługi** zachowano oryginalną treść nawiasów kwadratowych, w tym `[4 contiguous 5-foot squares]` i `[No Alignment]`. W księdze zaklęć Morlibinta podpisy odsyłaczy odpowiadają obecnym nazwom zaklęć, a lista przygotowanych zaklęć zachowuje starsze nazwy z karty.

### Krwawi Lordowie

[Bestiariusz Krwawych Lordów](lang/pl/compendium/pf2e.blood-lords-bestiary.json) obejmuje 135 kart stworzeń i 56 zagrożeń z sześciu ksiąg. Sprawdzono 1761 osadzonych wpisów, w tym 1226 opisów, a także 73 notatki publiczne i cztery notatki MG przy przedmiotach. Zachowano 1163 odsyłacze UUID i 32 odwołania do interfejsu. Wszystkie 50 podpisów rzutów po `#` jest po polsku.

[Glosariusz](GLOSARIUSZ.md#krwawi-lordowie) opisuje warianty Dotyku Zepsucia i starsze nazwy zdolności wampirów. W PF2e 8.7.2 warto zwrócić uwagę na trzy karty.

- W Klątwie Grobu **Grobowej Jędzy** pierwszy akapit wyklucza zdjęcie klątwy przez zwrot przedmiotów. Ma ona ustać z woli jędzy albo po jej śmierci. Ostatnie zdanie dopuszcza zdjęcie klątwy przez zwrot przedmiotów na miejsce. Przekład zachowuje oba zapisy.
- Na karcie **Urbulinex** Pożarcie Duszy odsyła do ST Zionięcia, ale w poleceniu rzutu ma ST 44. Oba warianty Żarłocznego Zionięcia mają ST 39. Przyciski zachowują wartości z oryginału.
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
- **Thoqqua** ma na karcie tylko Atak dziobem, choć Krytyczny Zapłon w źródle wymaga trafienia krytycznego Atakiem ciałem. Przekład zachowuje zapisany warunek. O zastosowaniu zdolności przy ataku dziobem decyduje MG.

[Glosariusz](GLOSARIUSZ.md#korona-króla-koboldów) zestawia dawne nazwy zaklęć z aktualnymi nazwami w odsyłaczach Merlokrepa i Narlynarka.

### Wezwanie zza Kurtyny

[Bestiariusz Wezwania zza Kurtyny](lang/pl/compendium/pf2e.curtain-call-bestiary.json) obejmuje 61 kart postaci i stworzeń oraz 13 zagrożeń. Sprawdzono 703 osadzone wpisy, w tym 383 opisy, a także 44 notatki publiczne. Zachowano 434 odsyłacze UUID i 24 odwołania do interfejsu. Wszystkie 22 etykiety rzutów po `#` są po polsku.

W źródłach PF2e 8.7.2 warto zwrócić uwagę na trzy karty.

- **Boski Strażnik Arshei** ma na karcie cep i zaklęcia domen Arshei. Notatka publiczna wymienia Nethysa i odsyła do jego karty. Przekład zachowuje tę rozbieżność oraz oryginalny identyfikator bóstwa.
- **Odrodzona Nemezis** może użyć Cofnięcia Zniszczeń. Przy porażce w rzucie na Refleks podpis podaje 4k10 obrażeń obuchowych, 2k10 kłutych i 2k10 ciętych. Kliknięcie rzutu w Foundry wykonuje polecenie z oryginału, czyli po 4k10 każdego typu.
- **Ostatnia Heroldka** ma inną wersję Złośliwego Cienia niż ta w kompendium zaklęć. Na jej karcie obrażenia wynoszą 1k10 plus modyfikator atrybutu rzucania zaklęć. W kompendium wynoszą 2k10.

[Glosariusz](GLOSARIUSZ.md#wezwanie-zza-kurtyny) zestawia nazwy masek Norgorbera, żetonów kapłanów i zdolności Nemezis.

### Wieczór z Pathfinderem

[Bestiariusz Wieczoru z Pathfinderem](lang/pl/compendium/pf2e.dawn-of-the-frogs.json) zawiera „Świt Żab” i „Smoczą Koronę”. Sprawdzono 17 kart postaci i stworzeń, jedną pułapkę oraz osiem nazw folderów. Karty zawierają 85 osadzonych wpisów, w tym 40 opisów, oraz pięć notatek publicznych. Zachowano wszystkie 30 odsyłaczy UUID, odwołanie do interfejsu i obie komendy rzutów z polskimi etykietami po `#`.

Przy korzystaniu z kart w PF2e 8.7.2 warto pamiętać o kilku różnicach.

- **Złapanie Językiem** ma trzy warianty. Żeby odciąć język, trzeba trafić strażnika ze „Świtu Żab” w język o KP 12 i zadać 1 obrażenie cięte. U strażnika ze „Smoczej Korony” progi wynoszą odpowiednio 13 i 2, a u Zungur 15 i 3. Strażnik ze „Smoczej Korony” po utracie języka nie może go użyć do końca przygody.
- **Dwukieł** ma bazową Wytrwałość +10. Zdolność daje mu +2 przeciwko Chwytaniu. W podsumowaniu na karcie widnieje łączna wartość +12.
- **Pułapka z Ukrytą Kuszą** ma w źródle reakcję o nazwie `Spear`. W polskiej wersji nosi ona nazwę „Wystrzał z Kuszy”, zgodnie z opisem i atakiem pułapki. Klucz Babele pozostał bez zmian.
- **Poppy** ma w źródle drugi atak o nazwie `New Attack` bez opisu. W przekładzie widnieje „Nowy Atak”. Karta określa obrażenia obuchowe i cechę „zwinny”, lecz nie wskazuje, czym Poppy uderza.

[Glosariusz](GLOSARIUSZ.md#wieczór-z-pathfinderem) zawiera nazwy zdolności boggardów, siorbaków i grzechotworów.

### Klątwa Wymierania

W sześciu księgach [bestiariusza Klątwy Wymierania](lang/pl/compendium/pf2e.extinction-curse-bestiary.json) sprawdzono 134 karty postaci i stworzeń, 28 zagrożeń oraz 58 notatek publicznych. Karty zawierają 1669 osadzonych wpisów, w tym 1121 opisów. Zachowano 1118 odsyłaczy UUID, 46 odwołań do interfejsu i 77 poleceń w podwójnych nawiasach kwadratowych. Wszystkie 53 etykiety po `#` są po polsku.

Przy korzystaniu z kart w PF2e 8.7.2 warto uwzględnić kilka różnic w źródle.

- **Kościany Krupier** ma te same nazwy zdolności co w „Księdze Umarłych”. W tej przygodzie Zmiana Szczęścia wymusza porażkę przed wykonaniem testu, a Rzut Kośćmi pozwala umierającemu zaryzykować rzut 1k4. W „Księdze Umarłych” krupier używa 2k6.
- **Xulgath Bombardier** ma dwa opisy skoncentrowanej żółci. Przy przedmiocie źródło podaje kolejno stadia 1, 2 i 2, a przy zdolności 1, 2 i 3. W obu wersjach ostatni wiersz wywołuje Mdłości 3. Przekład zachowuje numerację obu kart.
- **Counteflora** odsyła we Wściekłym Zamachu do Uderzenia Kwiatostanem. W danych stworzenia jedynym osobnym atakiem są pnącza. **Lyrt Cozurn** w Złowrogim Opętaniu odsyła do Zamieszkania w Ciele, choć na karcie widnieje tylko Zamieszkanie w Przedmiocie. Oba odwołania zachowano zgodnie z tekstem przygody.
- **Stirvyn Banyan** i **Tanessa Fleer** mają w źródle niepełne zdania. W Pewnym Czarowaniu Stirvyna przekład mówi o przerwaniu rzucania zaklęcia bez wskazywania przyczyny. U Tanessy z kontekstu wynika, że chodzi o reakcje na ataki dystansowe.

[Glosariusz](GLOSARIUSZ.md#klątwa-wymierania) zestawia nazwy z opisów przeszłości cyrkowców, zdolności przybyszów i kart xulgathów.

### Upadek Kamienia Plagi

[Bestiariusz przygody](lang/pl/compendium/pf2e.fall-of-plaguestone-bestiary.json) obejmuje 21 kart postaci i stworzeń oraz 3 pułapki. Sprawdzono 124 osadzone wpisy, 68 opisów i 3 notatki publiczne. Tekst Nieczystego Zagrania Halloda jest taki sam w opisie zdolności i w komunikacie dla MG. Kruszące Kopyta Kamiennego Konia obniżają Twardość tarczy o 5, do minimum 0.

W pułapce Spadające Odłamki podstawowy rzut obronny dotyczy środkowego pola. Na dwóch sąsiednich polach już zwykły sukces pozwala uniknąć wszystkich obrażeń. Zgodnie z tabelą wyników porażka w teście Atletyki pozwala odgruzować pole w 10 minut. [Glosariusz](GLOSARIUSZ.md#upadek-kamienia-plagi) wyjaśnia też różnice nazw wyposażenia Vilree.

### Związani z Fey

[Bestiariusz Feybound](lang/pl/compendium/pf2e.feybound-bestiary.json) zawiera 87 kart, 839 osadzonych wpisów, 406 opisów i 87 notatek publicznych. Eliksir Przywróconej Młodości ma również osobną notatkę dla MG. Wspólne zdolności Dzikiego Gonu opisano z uwzględnieniem właściciela każdej karty.

W Gremlinopulcie tekst źródłowy mówi o utracie PW przez rój, choć w formule rzutu używa typu `healing`. Zachowano formułę systemu. Na karcie Królowej Letnich Hor w opisie odnowienia zastosowano nazwę jej własnej zdolności „Ocalenie Lata”.

### Pięści Rubinowego Feniksa

[Bestiariusz turnieju](lang/pl/compendium/pf2e.fists-of-the-ruby-phoenix-bestiary.json) obejmuje 127 postaci i stworzeń oraz 11 zagrożeń w trzech księgach. Sprawdzono 1675 osadzonych wpisów, 1147 opisów i 39 notatek publicznych.

Nasycony Plączący Worek Błękitnej Żmii na 20. poziomie daje premię +2 do rzutów na atak i ma ST Uwolnienia 37. Zmienne Piaski w tym bestiariuszu można przesuwać o 10 stóp. W przypadku zaklęć i przedmiotów o różnych wariantach zachowano parametry z karty uczestnika.

### Wędrowcy Bram

[Bestiariusz przygody](lang/pl/compendium/pf2e.gatewalkers-bestiary.json) zawiera 64 karty postaci i stworzeń oraz 25 zagrożeń. Sprawdzono 496 osadzonych wpisów, 273 opisy i 42 notatki publiczne. Informacja o przeznaczeniu kluczy Valmara pozostaje w notatce MG.

W Wysysaniu Umysłu Ilakniego angielska krytyczna porażka odsyła do samej siebie. W przekładzie odsyła do porażki, z zachowaniem obrażeń i wartości stanu Ogłupiony z wyniku krytycznego. Na karcie Kitari Lambossy pozostawiono rapier w opisie rozbrojenia i bułat na liście ataków, zgodnie ze źródłem.

### Łamacze Piekieł

[Bestiariusz Łamaczy Piekieł](lang/pl/compendium/pf2e.hellbreakers-bestiary.json) obejmuje 58 kart postaci i stworzeń oraz 20 zagrożeń. Sprawdzono 555 osadzonych wpisów, 245 opisów i 31 notatek publicznych.

W Bitwie na Jedzenie każdy z czterech talerzy odpowiada jednej akcji nawiedzenia. W Tłumie na Gali wynik rzutu k12 decyduje o zachowaniu gości. Przy Odrzucie Rytuału o dostępnych efektach decyduje liczba pozostałych akcji.

### Przeznaczenie Piekła

[Bestiariusz Przeznaczenia Piekła](lang/pl/compendium/pf2e.hells-destiny-bestiary.json) obejmuje 83 karty postaci i stworzeń oraz 28 zagrożeń. Sprawdzono 970 osadzonych wpisów, 496 opisów i 39 notatek publicznych.

Podparcie Walącego się Budynku w Egorianie obniża ST płaskiego testu. Przy ST 0 budynek jest bezpieczny. W Pięściach Rubinowego Feniksa podparcie budowli podnosi ST, a zagrożenie ustaje przy ST co najmniej 21.

W danych PF2e 8.7.2 Łupy Wojenne porywaczy ulat-kini wymagają akcji „Dajcie Im Popalić!”, której nie ma na karcie. Wpis Rzut Duchem zawiera wyłącznie symbol dwóch akcji. Notatka Brygady Morskiej Piekielnych Rycerzy opisuje kawalerię. Zachowano te szczegóły źródła.

### Zew Dziczy

[Bestiariusz Zewu Dziczy](lang/pl/compendium/pf2e.howl-of-the-wild-bestiary.json) zawiera 76 kart stworzeń i 533 osadzone wpisy. Sprawdzono 347 opisów i 71 notatek publicznych.

W PF2e 8.7.2 Kojące Źródło na karcie Strażniczki Szczytów i Niebios liczy Duże stworzenie jak osiem Średnich. W [kompendium zaklęć](lang/pl/compendium/pf2e.spells-srd.json) zajmuje ono miejsce czterech Średnich. Obie wersje zachowują pojemność basenu wynoszącą 16 Średnich stworzeń.

U Strażnika Lasów i Łąk Zmiana Kształtu wymienia rozmiary Malutki, Mały, Średni i Wielki. W tym samym opisie zasięg 5 stóp przypisano rozmiarom Średniemu i Dużemu. Zachowano obie listy ze źródła.

### Bestiariusz – Kingmaker

Katalog obejmuje również armie i karty towarzyszy na różnych poziomach. Starsze wersje zdolności zachowują zasady z tych kart. W PF2e 8.7.2 dwa opisy Połknięcia w Całości zawierają różnice między formułą a podpisem. U Rezathy formuła ma `2d10+8`, a podpis `2k10+10`. U Niodrhasta kwas w formule ma `3d12`, a w podpisie `2k12`. Zachowano obie wartości z wydania systemu.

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

[Bestiariusz 3](lang/pl/compendium/pf2e.pathfinder-bestiary-3.json) zawiera 157 kart stworzeń i 1356 wpisów na kartach. Dobra Jagoda ghorana i Palące Światło gliminala zachowują zasady ze starszych wersji tych zaklęć. W Złocie Głupców duende tekst podaje ST 20, a polecenie testu Rzemiosła ma ST 18. Obie wartości pochodzą z wydania PF2e 8.7.2. W niepełnym zdaniu o Opanowaniu Zwłok przyjęto, że magia chroniąca zwłoki powstrzymuje rój piekielnych os.

### Bestiariusz

[Bestiariusz](lang/pl/compendium/pf2e.pathfinder-bestiary.json) obejmuje 165 kart i 2335 wpisów. Każdy z dziesięciu rodzajów smoków występuje w trzech kategoriach wieku, z osobnymi kartami dla wariantów czarujących. Na żetonie smoka czarującego widać ten sam wiek i rodzaj co na karcie. W przypadku zielonego smoka zwykłe Splątanie i Splątanie dostępne do woli zachowują zasady starszej wersji zaklęcia.

### Mroczne Archiwum

[Mroczne Archiwum](lang/pl/compendium/pf2e.pathfinder-dark-archive.json) zawiera 11 postaci i stworzeń oraz 20 zagrożeń. Lustra Powielające odsyłają do karty Odbicia. W Oknie Duchów obie metody unieszkodliwienia zachowują ST 48. W opisie uwolnienia duchów użyto słowa „szyba”, ponieważ pozostałe pola mówią o oknie. W opisie krytycznej porażki przy Dezorientujących Iluzjach pominięto słowo „Archive”, które w angielskim tekście znalazło się między podmiotem a orzeczeniem.

### Monster Core 2

[Monster Core 2](lang/pl/compendium/pf2e.pathfinder-monster-core-2.json) zawiera 445 kart stworzeń i jedno zagrożenie. Ciemiernik ma taki sam opis i sposoby unieszkodliwienia jak w kompendium zagrożeń. Odsyłacze w dzienniku zmian prowadzą do kart Dusz po Osądzie z nazwą odpowiedniego planu.

W wydaniu PF2e 8.7.2 ostatni wynik Wodnej Otchłani powtarza nagłówek „Critical Success”. Podwójne obrażenia, przewrócenie i kara do Szybkości odpowiadają krytycznej porażce, dlatego taki nagłówek widnieje w przekładzie. W Tańcu Odwracającym Uwagę zapis „–2 circumstance bonus” odczytano jako karę okolicznościową –2. W obu przypadkach zachowano oryginalne wartości i polecenia rzutów.

### Monster Core

[Monster Core](lang/pl/compendium/pf2e.pathfinder-monster-core.json) zawiera 492 karty stworzeń i 4069 wpisów na kartach. Nazwy ośmiu rodzin smoków odpowiadają nazwom w słowniku zdolności rodzin. Każda rodzina ma sześć kart. Wiek i rodzaj smoka widać także na żetonie wariantu czarującego.

W PF2e 8.7.2 Demoniczny Pakt brimoraka po wzmocnieniu podnosi maksymalny poziom przyzywanych demonów o 1, a [wersja z kompendium zaklęć](lang/pl/compendium/pf2e.spells-srd.json) o 2. Obie karty zachowują własne wartości. W opisach zdolności driady, czerwia jaskiniowego i rekhepa użyto nazw stworzeń z ich kart. Angielskie opisy wspominają w tych miejscach odpowiednio najadę, purpurowego czerwia i qarnę.

### NPC Core

[Podręcznik BN](lang/pl/compendium/pf2e.pathfinder-npc-core.json) zawiera 271 kart i 2364 wpisy na kartach. Nazwy folderów pochodzeń odpowiadają nazwom z kompendium postaci. Na kartach BN przedmiot może mieć własną nazwę i działać jak inna broń. Przykładowo opat Abadara używa Gryfiej Laski jak kostura, a inżynier wojskowy walczy saperką jak kilofem.

### Wprowadzenie PFS

[Wprowadzenie PFS](lang/pl/compendium/pf2e.pfs-introductions-bestiary.json) obejmuje cztery karty stworzeń i dziewięć zagrożeń. Trzy nawiedzenia związane z Zewem Głodu mają wspólny wyzwalacz. Różnią się skutkami i sposobem unieszkodliwienia. Wariant Bagiennych Ruchomych Piasków ma po naruszeniu powierzchni ST 0.

### PFS — sezon 1

[Pierwszy sezon PFS](lang/pl/compendium/pf2e.pfs-season-1-bestiary.json) obejmuje 259 kart BN i 72 zagrożenia. Na kartach wariantów zachowano przedziały poziomów i identyfikatory scenariuszy. Krótsze nazwy żetonów pozwalają ukryć przed graczami część informacji, np. o uzbrojeniu prefekta.

W wydaniu 8.7.2 pole `publicNotes` karty `Frog Swarm` opisuje rój skolopendr. Przekład zachowuje tę rozbieżność źródła. Nazwa i zdolności karty dotyczą żab.

### PFS — sezon 2

[Drugi sezon PFS](lang/pl/compendium/pf2e.pfs-season-2-bestiary.json) obejmuje 199 kart BN i 55 zagrożeń. W opisach Zmiany Kształtu każda postać ma własne etykiety ataków. W dwóch opisach rozbrajania zagrożeń w PF2e 8.7.2 występuje nadmiarowy znacznik `</span>`. W polskich opisach Wybuchowego Monolitu i Ognistej Burzy Urxehla pominięto go, żeby poprawnie wyświetlały się w Foundry.

### PFS — sezon 3

[Trzeci sezon PFS](lang/pl/compendium/pf2e.pfs-season-3-bestiary.json) obejmuje 197 kart BN i 80 zagrożeń. Na kartach Marciena Blakrosa i jego sobowtórów pistolet nosi nazwę „Obmówca”. Ta sama nazwa występuje w opisach akcji i etykietach rzutów. Żetony sobowtórów wyświetlają samo imię i nazwisko.

W PF2e 8.7.2 w opisie unieszkodliwiania Większej Runy Przywołania Muesella pominięto otwarcie znacznika `span`. W przekładzie usunięto samotne zamknięcie. W opisie Uciążliwej Mutacji wihsaaka oryginał omyłkowo wspomina poroże perytona. Przekład odwołuje się do karabinu wihsaaka. W tekście reguły Wzmocnionej Lojalności ujednolicono pisownię nazwiska „Blakros” z nazwą karty.

### PFS — sezon 4

[Czwarty sezon PFS](lang/pl/compendium/pf2e.pfs-season-4-bestiary.json) obejmuje 175 kart BN, 45 zagrożeń i 1628 wpisów na kartach. Trzy warianty Runy Kuli Ognia różnią się obrażeniami oraz ST rozbrojenia, przeciwdziałania i rzutu obronnego. Przy sprawdzaniu nazw mechanizmów odróżniaj nawiedzenie od opętania.

W eksporcie 8.7.2 atak `Cannon Blast` na karcie `Darkened Shadow Cannon` podaje obszar i rzut na Refleks, ale brakuje wartości obrażeń. Opis `Forager` na karcie `Elven Tracker` urywa się po wzmiance o 16 dodatkowych stworzeniach. Przekład zachowuje dostępne dane.

### PFS — sezon 5

[Piąty sezon PFS](lang/pl/compendium/pf2e.pfs-season-5-bestiary.json) obejmuje 184 karty BN, 47 zagrożeń i 1420 wpisów na kartach. W czterech wersjach azlanckiego węzła osobne wartości Twardości, PW i PU dotyczą pojedynczego kolca. W opisie Zionięcia trójgłowej kozy poprawiono wzmiankę o dwóch głowach na podstawie nazwy karty i trzech wariantów ataku.

### PFS — sezon 6

[Szósty sezon PFS](lang/pl/compendium/pf2e.pfs-season-6-bestiary.json) obejmuje 252 karty BN, 87 zagrożeń i 1814 wpisów na kartach. Na kartach kapitana Fraeza sprawdzana jest także premia +1 zapisana w źródle bez spacji. W zdolności „Połknięte Plugastwo” krytyczna porażka przedłuża ogłupienie z porażki do końca następnej tury. Odwołanie w oryginale do sukcesu było sprzeczne z brakiem efektu przy sukcesie.

W PF2e 8.7.2 „Krzyk Fenka” ma dwa różne skutki oznaczone jako porażka. Zachowano obie wersje bez przypisywania im innych stopni sukcesu. W `History's Repetition (7-8)` polski opis uzupełnia brakujący nawias w poleceniu `@Check[thievery|dc:28]`. Oba testy zachowują oryginalne ST 28 i 24.

### PFS — sezon 7

[Siódmy sezon PFS](lang/pl/compendium/pf2e.pfs-season-7-bestiary.json) obejmuje 58 kart BN, 32 zagrożenia i 486 wpisów na kartach. Unieszkodliwienie Jesieni Talhindira uruchamia nawiedzenie „Ścigani przez Łańcuchy”, a następnie „Wspinaczkę po Łańcuchu”. Po zakończeniu tej sekwencji bohaterowie wracają do obszaru B3.

W opisie Związanych Kończyn określenie „kwartet” zastąpiono nazwą Rozdartego Tria. Karta nadal wskazuje, że stworzenie jest wariantem osłabionego kwartetu. W Rozszarpaniu zachowano zarówno wzór obrażeń za kończynę, jak i podany w źródle limit 15k6. W opisie wierzchowca Kizrech przyjęto, że słowo `fend` oznacza `fiend` (czarta).

### Zdobycz Śmierci

[Zdobycz Śmierci](lang/pl/compendium/pf2e.prey-for-death-bestiary.json) obejmuje 36 kart BN, 4 zagrożenia i 418 wpisów na kartach. Tytuł przygody jest zgodny z folderem w efektach kampanii. W pięciu wersjach Ataku Modlitewnego sprawdzono odwołanie do Finty i czas działania stanu Odsłonięty. Saviya i Talaro korzystają z Karmazynowego Całunu z kompendium efektów atutów.

Próba Ostateczności wyłącza się, gdy w pomieszczeniu nie ma żywych stworzeń. Próba Tolerancji i Próba Bogów wymagają, by pomieszczenie opuściły wszystkie stworzenia. W każdym przypadku ponowne przygotowanie próby trwa minutę.

### W poszukiwaniu Zamarzniętego Płomienia

[W poszukiwaniu Zamarzniętego Płomienia](lang/pl/compendium/pf2e.quest-for-the-frozen-flame-bestiary.json) obejmuje 66 kart BN, 19 zagrożeń i 593 wpisy na kartach. Na kartach łowcy i łupieżcy Płonącego Mamuta opisy zdolności zgadzają się z tekstem wyświetlanym przez reguły. Na trzech kartach źródło zawiera wyłącznie znacznik `[reaction]`. Pozostał bez zmian.

W PF2e 8.7.2 Paraliż Wiecznie Płonącego Mamuta działa według opisu na stworzenia nieżywe. Zachowano tę nietypową zasadę. W notatce o nekropowłokach zastosowano dla Turkek rodzaj żeński zgodnie z jej kartą.

### Gniew Żywiołów

[Gniew Żywiołów](lang/pl/compendium/pf2e.rage-of-elements-bestiary.json) obejmuje 81 kart BN i 762 wpisy na kartach. Cztery wiatry mają pełne imiona z przydomkami na kartach i krótkie imiona na żetonach. W opisach zdolności wspólnych dla Budowniczego i Strażnika Sklepień używamy nazwy „xiomorn”, ponieważ oryginał na obu kartach nazywa wykonawcę strażnikiem. Wybuch Kryształów zachowuje osobne wartości obrażeń i ST dla każdego z nich.

W wersji 8.7.2 Słony Uścisk tropicieli zrodzonych z soli pozwala uniknąć pochwycenia po udanym rzucie na Refleks, ale angielski opis przypisuje stan Obezwładniony krytycznemu sukcesowi. W polskiej wersji cel zyskuje stan Pochwycony przy porażce, a Obezwładniony **przy krytycznej porażce**. ST 33 i oba odsyłacze do stanów pozostają zgodne ze źródłem.

### Zemsta Władców Run

[Zemsta Władców Run](lang/pl/compendium/pf2e.revenge-of-the-runelords-bestiary.json) obejmuje 68 kart BN, 32 zagrożenia i 865 wpisów na kartach. Wersje podstawowe i eskalacje katastrof mają własne progi, obrażenia i skutki. Opis lotu Gwiazdy Trójcy pozostaje w polu `reset` zgodnie z układem źródła.

W wydaniu 8.7.2 przy Zionięciu Roztapiającym Dusze Lythazossy polecenie sprawdza Wolę, a dalsze zdanie wspomina Refleks. W przekładzie „ten rzut obronny” oznacza rzut na Wolę o ST 42. Potem następuje rzut na Wytrwałość o ST 42. W Połechtanym Ego Xanderghula podwójne „Stride or Stride” skrócono do jednego Biegu. U Belimarius pole `allSavesBonus` urywa się na „R”. Zachowano obie premie, 350 PW i obie niewrażliwości, bez zgadywania brakującej treści. W nagłówku Milczącego Wyznawcy przyjęto imię Xin-Undoros z opisu, a w Dziedzictwie Zuthy zapisano „A1 a” łącznie jako „A1a”.

### Rusthenge

[Rusthenge](lang/pl/compendium/pf2e.rusthenge-bestiary.json) obejmuje 18 kart BN, 7 zagrożeń i 172 wpisy na kartach. Rdzawa Entropia ma siedem etapów. Na pięciu kartach jej ST wynosi 15, a u vloriańskiego cythnigota wynosi 20. W Rwących Wodach i Dole z Kolcami zachowano powiązanie między pułapkami i odrębne skutki krytycznej porażki.

W karcie Mechanicznej Belimarius występują dwa wpisy o nazwie „Mechaniczna Różdżka”. W wydaniu 8.7.2 przedmiot przechowuje zaklęcie 2. rangi, a zdolność opisuje zaklęcie 1. rangi. Zachowano obie wersje i ich odrębne identyfikatory.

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

W Okrzyku Bitewnym Worknesh źródłowy podpis „Effect: Battle Cry” wskazuje na efekt „No Quarter!” (`TjRZbd52qWPjTbNT`). Zachowano oryginalny odsyłacz i przetłumaczono podpis jako „Efekt: Okrzyk Bitewny”. Oba efekty przyznają premię statusową +1 do rzutów ataku i obrażeń. Na karcie Haibrama poprawiono literówkę „Haibam” w opisach.

### Dłoń Martwego Boga

Bestiariusz [Dłoń Martwego Boga](lang/pl/compendium/pf2e.the-dead-gods-hand-bestiary.json) zawiera 29 kart BN, 10 zagrożeń i kartę statku Provarion. W Postawie Żmii i Gradzie Ciosów Irabel etykiety `Effect: Asp Stance` i `Effect: Asp Coil` wskazują na jeden efekt (`7SFfnWTAUIjnbMfR`). Oba pola mają więc nazwę „Efekt: Postawa Żmii (Irabel)”.

W sposobie unieszkodliwienia Dołu Pełnego Robactwa słowo `save` występuje w dodatkowych nawiasach kwadratowych wokół testu. Zachowano całe wyrażenie `[@Check[reflex|dc:20|basic] save]` oraz obrażenia od ognia z oryginału.

### Cykl Wrogości

Bestiariusz [Cykl Wrogości](lang/pl/compendium/pf2e.the-enmity-cycle-bestiary.json) zawiera 12 kart BN i 5 zagrożeń. Unieszkodliwienie Skażonej Wersji Roboczej wymaga dwóch sukcesów, a pełnego Cyklu Wrogości trzech. Na karcie Zridi przywrócono opis Rogu Zamglenia i jego aktywacji.

### Pełzająca Zaraza

Bestiariusz [Pełzająca Zaraza](lang/pl/compendium/pf2e.the-slithering-bestiary.json) zawiera 9 kart BN i 4 zagrożenia. Na karcie Globblita do odcięcia języka trzeba trafić w KP 18 i zadać co najmniej 6 obrażeń ciętych. W opisie drzwi przy Pułapce z Porażającymi Zwojami zapis `[BT 36]` oznacza próg uszkodzenia 36. Pozostawiono go w postaci źródłowej.

### Triumf Kła

Bestiariusz [Triumf Kła](lang/pl/compendium/pf2e.triumph-of-the-tusk-bestiary.json) zawiera 70 kart BN i 19 zagrożeń. W opisie zmiany broni na karcie Mologa użyto imienia z nagłówka karty. Źródło podaje w tym miejscu „Moloch”.

W Tumanie Kurzu Szczeciniastego Dzika (`Dustup`) PF2e 8.7.2 dwukrotnie podaje „Success”. Pierwszy wynik, który dodatkowo daje niewrażliwość na 24 godziny, zinterpretowano jako **krytyczny sukces**. Drugi pozostawiono jako zwykły sukces. Nie zmieniono rzutu na Wytrwałość o ST 17.

### Kłopoty w Grayce

Bestiariusz [Kłopoty w Grayce](lang/pl/compendium/pf2e.troubles-in-grayce-bestiary.json) zawiera 27 kart BN i 26 zagrożeń. W opisie Obdzieracza zachowano grę słów „Obdzieracz” i „Wydzieracz” odnoszącą się do wyglądu ofiar oraz krzyku kryptydy.

W rutynie Chwytających Klejnotów (`Grasping Gems`) polecenie `[[/r 1d20+4#Atletyka]]` dodaje **+4**, chociaż widoczny podpis podaje **+14**. Obie wartości pochodzą z PF2e 8.7.2. Kliknięcie rzutu w Foundry używa +4.

### Kłopoty w Otari

Bestiariusz [Kłopoty w Otari](lang/pl/compendium/pf2e.troubles-in-otari-bestiary.json) zawiera 12 kart BN i 6 zagrożeń. W Magicznej Pułapce z Gwiezdnymi Nożami zapis `[BT 24]` oznacza próg uszkodzenia drzwi. W Potężnym Pchnięciu Kotgara zachowano pola `{item|name}` i `{item|system.description.value}`, dzięki którym Foundry pobiera nazwę i opis z karty zdolności.

### Vaultlines

W bestiariuszu [Vaultlines](lang/pl/compendium/pf2e.vaultlines-bestiary.json) karta Pożerających Węży odsyła przy porażce do tej samej porażki. W polskim opisie Widmowych Ukąszeń Węży przyjęto obrażenia jak przy sukcesie i dodatkowo 2k6 trwałych obrażeń od krwawienia. Przy krytycznej porażce krwawienie wzrasta do 4k6. Wartości i formuły pozostały bez zmian.

Opis odnowienia u Zwiastuna Zagłady używa w źródle nazwy „Lightning Blast”, choć zdolność na karcie nazywa się „Storm Blast”. W obu miejscach w przekładzie występuje Uderzenie Burzy. Na karcie Gałęzi Fasetala odwołania do węzła w opisach własnej postaci i projekcji dotyczą gałęzi. Węzeł Fasetala ma osobną kartę. W opisie Wysuszającej Aury pominięto urwany początek przykładu „(such”. Nadal obowiązuje zasada obniżenia wyniku rzutu dla stworzeń roślinnych i zbudowanych z wody.

### Wojna Nieśmiertelnych

W bestiariuszu [Wojna Nieśmiertelnych](lang/pl/compendium/pf2e.war-of-immortals-bestiary.json) w opisie sukcesu przeciwko Porywowi Wiatru po „pushed 15” brakuje jednostki. W polskim opisie wiatr odpycha stworzenie o 15 stóp, zgodnie z jednostką podaną dla pozostałych wyników rzutu. Na karcie Verexa zachowano oryginalną nazwę materiału „sloughstone” przy regeneracji i w etykiecie trafienia bronią.

### Strażnicy Dzikiej Kniei

Bestiariusz [Strażnicy Dzikiej Kniei](lang/pl/compendium/pf2e.wardens-of-wildwood-bestiary.json) zawiera 73 karty postaci i stworzeń oraz 17 zagrożeń. W opisie Zbieracza Żywności użyto wspólnego sformułowania dla Inrika, Koaty i Siostry Aldori z „Kingmakera”. W zdolnościach Starego Cierniokorego i Ruzadoi przyjęto imiona z nagłówków kart. W Pożerającej Szafie niejasne „each or two doors” odczytano jako wymóg osobnego testu przy zdejmowaniu każdego z dwóch skrzydeł drzwi.

W Obsypaniu Pyłkiem Pixie na karcie Strażnika Pixie Związanego z Cieniem przy Nadprzyrodzonym Chłodzie występuje rozbieżność. Przycisk `@Check[will|dc:24|basic|traits:cold,shadow]` wywołuje podstawowy rzut na Wolę o ST 24, a tekst przy obrażeniach 5k6 od zimna mówi o podstawowym rzucie na Wytrwałość. Oba zapisy pochodzą z PF2e 8.7.2.

### Efekty zaklęć

W [kompendium efektów zaklęć](lang/pl/compendium/pf2e.spell-effects.json) sprawdzono 553 wpisy, 43 etykiety w polu `badges` i 16 pól tekstowych reguł. [Glosariusz](GLOSARIUSZ.md#efekty-zaklęć) wyjaśnia m.in. różnicę między Doładowaniem Eidolona a Wzmocnieniem Eidolona.

W **Kwasowym Chwycie** i wariancie **Przebiegu Dolegliwości** utrudniającym rzut obronny angielskie opisy nazywają ujemne modyfikatory premiami. W przekładzie są to kary statusowe zgodne z zaklęciami i ich regułami (odpowiednio –10 stóp i –2).

W dwóch innych efektach PF2e 8.7.2 opis i automatyzacja podają różne wyniki. Polski tekst zachowuje treść opisu. Tłumaczenie nie zmienia działania reguł.

- **Kły Węża** według opisu zadają obrażenia kłute. Reguła ataku ustawia obrażenia cięte.
- **Krzepiąca Uwertura** według opisu zmienia porażkę w sukces. Do stopnia Mistrza włącznie reguła poprawia sukces do krytycznego sukcesu. Na stopniu Legendy opis i reguła przewidują automatyczny krytyczny sukces.

### Tabele losowe

W [69 tabelach losowych](lang/pl/compendium/pf2e.rollable-tables.json) sprawdzono 1465 wyników. Nazwy 1077 wyników powiązanych z dokumentami porównano z ekwipunkiem, kartami krytycznymi, bóstwami i zaklęciami. Podpisy 52 kart z Talii Punktów Bohaterstwa odpowiadają tytułom stron w [dzienniku](lang/pl/compendium/pf2e.journals.json). [Glosariusz](GLOSARIUSZ.md#tabele-losowe) opisuje zasady zapisu wyników.

W PF2e 8.7.2 domyślne rzuty w dwóch tabelach 4. poziomu pomijają łącznie dziewięć pozycji. Dla przedmiotów zużywalnych formuła `1d111` pomija sześć pozycji w zakresie 112–141. Dla przedmiotów trwałych `1d84` pomija trzy pozycje w zakresie 85–99. Przekład obejmuje również te wyniki. Formuły i zakresy pozostają zgodne z systemem.

### Inne efekty

W [kompendium innych efektów](lang/pl/compendium/pf2e.other-effects.json) sprawdzono 53 wpisy. Podpisy odsyłaczy odpowiadają polskim nazwom akcji, stanów, kart i sekcji dziennika. [Glosariusz](GLOSARIUSZ.md#inne-efekty) wyjaśnia m.in., czyj poziom określa liczbę tymczasowych PW z karty „Złap Oddech”.

W PF2e 8.7.2 „Złamana noga” na [karcie nr 41 Talii Trafień Krytycznych](lang/pl/compendium/pf2e.criticaldeck.json) nakłada karę okolicznościową –15 stóp do Szybkości lądowej. Opis powiązanego efektu i jego reguła w systemie określają tę karę jako statusową. W obu miejscach zachowano typ kary podany w oryginale.

### Zagrożenia i pułapki

W [kompendium zagrożeń](lang/pl/compendium/pf2e.hazards.json) sprawdzono 53 zagrożenia i 80 osadzonych wpisów. W **Wyrzutni Włóczni** akcja i atak mają tę samą nazwę, dlatego Babele rozróżnia je po identyfikatorach. W **Uścisku Potępionych** nawet przy krytycznym sukcesie stworzenie zyskuje stan Potępiony 1, zgodnie ze źródłem PF2e 8.7.2.

[Raport](RAPORT.md) i kolejka `--queue` uwzględniają także opisy zagrożeń z pola `descriptionHazard` w bestiariuszach i zbiorach BN. Wcześniejsza kolejka 9544 opisów obejmowała wyłącznie pole `description`. [Glosariusz](GLOSARIUSZ.md#zagrożenia-i-pułapki) objaśnia nazwy pól i elementów pułapek.

### Atuty

W [kompendium atutów](lang/pl/compendium/pf2e.feats-srd.json) porównano z angielskim źródłem 6486 wpisów i 372 foldery. Przegląd objął nazwy, opisy, wymagania, etykiety reguł i nazwy efektów nakładanych na postać. Wszystkie wpisy sprawdzono automatycznie. Ręczna redakcja objęła nazwy oraz wybrane opisy, w tym atuty archetypów, biegłości i czarowania. [Glosariusz](GLOSARIUSZ.md#atuty) zawiera zasady doboru terminów.

W `rules` pozostają klucze lokalizacji PF2e oraz wyrażenia pobierające nazwę przedmiotu. W komendach rzutów tłumaczeniu podlega podpis po `#`. W odsyłaczach do stron dziennika znak `#` wraz z dalszą częścią adresu wskazuje konkretny fragment strony.

### Efekty atutów

W [kompendium efektów atutów](lang/pl/compendium/pf2e.feat-effects.json) sprawdzono 878 wpisów. W wydaniu 8.7.2 dwa z nich, **Złoża Minerałów** i **Postura Tytana**, nie mają pola opisu. Odsyłacze w **Szybkim Wsparciu** i **Postawie Podsycanego Płomienia** prowadzą do samych efektów. Zachowano oryginalne identyfikatory.

Opis **Szaleńczej Postaci** rozróżnia postać z ognia i lodowy wariant Kitsune Zamarzniętego Wiatru zgodnie z atutem. Angielski opis efektu podaje Szybkość lądową 30 stóp i 2k8 obrażeń kłutych od szczęk. Reguła `BattleForm` ustawia 40 stóp i 4k8+7. Polski tekst zachowuje wartości z opisu. Tłumaczenie nie zmienia automatyzacji.

Inne rozbieżności w wydaniu 8.7.2 dotyczą następujących efektów.

- **Wzmocnienie Skrzydeł** daje w efekcie Szybkość latania 30 stóp. Atut podaje 25 stóp.
- **Młodzieńczy Lot** w opisie efektu uzależnia Szybkość latania od Szybkości lądowej i przewiduje premię +10 stóp. Atut podaje 25 stóp.
- **Żywa Fortyfikacja** w efekcie daje +1 do KP do początku następnej tury. Akcja daje +1 lub +2 do końca pierwszej tury.

### Akcje z przygód

W [akcjach z przygód](lang/pl/compendium/pf2e.adventure-specific-actions.json) przyjęto dwie poprawki redakcyjne. W *Recruit Wildlife* sukces odsyła do krytycznego sukcesu, bo tylko tam opisano wspomniany atak wilkoworów. W *Loot the Vaults* podpis „Pas Długiego Życia” odpowiada przedmiotowi wskazanemu przez UUID.

Zachowano rozbieżności wydania 8.7.2 tam, gdzie zmiana mogłaby wpłynąć na zasady. W *Glimpses to Beyond* zmysł jest precyzyjny, a ustalenie położenia Niewykrytej istoty nadal wymaga Szukania. W *Post Snipers* występują dwie nazwy oddziału, Strażnicy i Łowcy Narlmarchy. W *Shortcut Through the Wastes* opis mówi o poziomach 7–8, a nagłówki tabeli podają 1–2 i 3–4.

## Aktualizacja tłumaczenia

Wymagany jest Python 3.10 lub nowszy. Eksport systemu, kontrola danych i aktualizacja glosariusza korzystają z biblioteki standardowej. Tylko eksport z Transifex wymaga pakietów z [requirements.txt](requirements.txt).

```bash
python3 -m pip install -r requirements.txt
python3 tools/update.py --output .cache/nowe
```

[Skrypt aktualizacji](tools/update.py) pobiera stabilne wydanie z tagiem `pf2e-X.Y.Z`, przygotowuje nowe EN i PL, a następnie porównuje pary plików. Używa nowego katalogu roboczego i nie nadpisuje istniejącego wyniku. Po weryfikacji przenieś razem sprawdzone katalogi językowe, zaktualizuj wersje w manifeście i ponownie wygeneruj raport.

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

Migracja wymaga sparowanych katalogów `en` i `pl`. Najpierw porównuje klucz i tekst źródłowy, potem sprawdza jednoznaczne tłumaczenie w polach tego samego rodzaju. Nierozstrzygnięte pozycje trafiają do plików `*-migracja.tsv`. Pliki `*-przeglad.tsv` obejmują także wpisy z polskimi etykietami i niezmienioną prozą. Kolumny to nazwa zasobu, przyczyna, ścieżka pola i tekst EN.

## Kontrola i wydanie

### Cztery pliki interfejsu

Poprawki zapisuj w odpowiednim polskim pliku. Zachowuj układ kluczy z jego angielskiego odpowiednika, w tym dosłowny klucz `PF2E.Kingmaker`. Foundry ładuje wszystkie cztery słowniki w podanej kolejności, także bez dodatku przygody Kingmaker.

| Zawartość | Źródło z PF2e | Tłumaczenie |
|---|---|---|
| Interfejs główny | [en.json](lang/en/en.json) | [pl.json](lang/pl/pl.json) |
| Akcje | [action-en.json](lang/en/action-en.json) | [action-pl.json](lang/pl/action-pl.json) |
| Elementy reguł | [re-en.json](lang/en/re-en.json) | [re-pl.json](lang/pl/re-pl.json) |
| Kingmaker | [kingmaker-en.json](lang/en/kingmaker-en.json) | [kingmaker-pl.json](lang/pl/kingmaker-pl.json) |

W pliku głównym `PF2E.Background` jest etykietą „Przeszłość”. W słowniku reguł pod tym samym kluczem znajdują się teksty zdolności. Obie definicje pozostają w swoich plikach. W trakcie ładowania Foundry używa późniejszej definicji, tak jak w oryginalnym systemie.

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

Opcja `--queue` dopisuje w katalogu `dist` osobny wykaz `opisy-do-przegladu.tsv`. Zawiera po jednym wierszu na główny opis z niezmienioną prozą. Klucz Babele i nazwa kompendium pozwalają odszukać dokument w JSON.

Do porównania obu wersji po udanej kontroli możesz wygenerować plik z nazwami i pełnymi opisami obok siebie, łącznie z kodem Foundry. W arkuszu wybierz kodowanie UTF-8 i tabulator jako separator.

```bash
python3 tools/check_descriptions.py dist/opisy-przed-edycja.tsv --comparison dist/porownanie-opisow.tsv
```

Przed rozpoczęciem nowej partii przekładu zachowaj kopię tego wykazu. Po edycji uruchom np. `python3 tools/check_descriptions.py dist/opisy-przed-edycja.tsv`, podając ścieżkę do zachowanej kopii. Skrypt sprawdza każdą wskazaną pozycję, także po jej zniknięciu z bieżącej kolejki. Porównuje kolejność znaczników i poleceń, glify akcji, liczby w prozie, zapisy kości i znaki modyfikatorów. Sygnalizuje też podejrzane zamiany stóp na metry. Rozbieżność może wynikać z poprawnej zmiany zapisu, np. liczebnika słownego na cyfry. Wynik wymaga wtedy porównania obu wersji.

Kontrola porównuje strukturę, typy, mapowania, składnię odsyłaczy, parametry rzutów i równowagę znaczników HTML. Pliki z powtórzonymi kluczami są odrzucane.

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

Test katalogów przepuszcza dokumenty systemu i opcjonalnie dodatków przez rzeczywisty mechanizm mapowania Babele. Dla PF2e 8.7.2 i zestawu z repozytorium `../lang-pl-addons-pf2e` sprawdzono 33 858 dokumentów ze 178 kompendiów. Testy nie otwierają świata. Przed publikacją warto jeszcze sprawdzić w testowym świecie karty aktora, przełącznik języka, czat, przeglądarkę zaklęć, pauzę i ikonę drużyny.

## Źródła i licencje

Autorzy wcześniejszego przekładu są wymienieni w [manifeście](module.json). Z projektu zachowano [licencję kodu](LICENSE), czcionkę [Girassol](licenses/Girassol-OFL.txt) i grafiki. Tekstom PF2e towarzyszą dołączone do systemu [ORC License](licenses/ORCLicense.md) oraz [Open Game License](licenses/OpenGameLicense.md).
