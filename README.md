# Pathfinder 2e po polsku

Moduł tłumaczy interfejs i kompendia Pathfinder 2e w Foundry VTT. Zawiera też [poprawki wybranych opisów, rzutów i reguł](REDAKCJA.md).

## Wymagania

- Foundry VTT 14 (minimum 14.371) i [Pathfinder 2e](https://github.com/foundryvtt/pf2e/releases/tag/pf2e-8.7.2) w wersji 8.7.2 lub nowszej.
- [Babele](https://foundryvtt.com/packages/babele) od wersji 2.9.1 oraz [libWrapper](https://foundryvtt.com/packages/lib-wrapper).

Możesz też zainstalować **PolishCore** do tłumaczenia interfejsu Foundry i [lang-pl-addons-pf2e](https://github.com/Lioheart/lang-pl-addons-pf2e) do tłumaczenia dodatkowych modułów.

## Instalacja

> **Jeśli zastępujesz starszy moduł z własnymi kompendiami**, zatrzymaj Foundry i przenieś katalog `Data/modules/lang-pl-pf2e` w bezpieczne miejsce poza `Data/modules`. Oba moduły używają tego samego identyfikatora.

1. Na [stronie wydań](https://github.com/Lioheart/lang-pl-pf2e/releases) wybierz wydanie zgodne z Twoją wersją PF2e i skopiuj adres pliku `module.json`.
2. Na ekranie konfiguracji Foundry wybierz **Moduły dodatkowe → Instaluj moduł**. Wklej adres w polu **URL manifestu** i zainstaluj moduł.
3. Otwórz świat PF2e i włącz **libWrapper**, **Babele** oraz **Pathfinder 2e – polskie tłumaczenie**. Ustaw język polski i przeładuj świat.

Przy instalacji ręcznej rozpakuj `module.zip` z wybranego wydania tak, aby powstał plik `Data/modules/lang-pl-pf2e/module.json`. Następnie wykonaj krok 3.

## Ustawienia modułu

| Opcja | Działanie |
| --- | --- |
| Nazwa oryginalna | Pokazuje angielską nazwę na karcie, jeśli Babele ją zapisało. |
| Przełączanie języka przedmiotu | Przycisk **PL / EN** zmienia język treści karty, zachowując nazwę przedmiotu. Działa na edytowalnych kartach zidentyfikowanych przedmiotów poza kompendiami. |
| Odświeżanie tłumaczenia aktora | Przycisk **Odśwież tłumaczenie** pobiera teksty z kompendium. **Może nadpisać własne opisy** aktora i jego przedmiotów. |
| Odświeżanie nazw aktora i żetonów | Pozwala MG odświeżyć także nazwę aktora i jego żetonów na bieżącej scenie. Domyślnie wyłączone. |
| Obraz pauzy z PF2e Workbench lub Sundry | Wyświetla obraz pauzy z aktywnego dodatku. Gdy oba są wyłączone, używa obrazu Foundry. |

Po zmianie ustawień przycisków zamknij kartę i otwórz ją ponownie.

## Materiały

[Glosariusz](GLOSARIUSZ.md) · [Indeks EN → PL](glossary.json) · [Praca nad tłumaczeniem](CONTRIBUTING.md) · [Autorzy](module.json)

Licencje obejmują [kod modułu](LICENSE), [czcionkę Girassol](licenses/Girassol-OFL.txt) i treści PF2e ([ORC](licenses/ORCLicense.md) oraz [OGL](licenses/OpenGameLicense.md)).
