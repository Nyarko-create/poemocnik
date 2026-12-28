# Zasady, według których działa PoE2 Pomocnik

Spisane z kodu 2026-12-28. Zmieniasz wagę w kodzie, zmień też tutaj.
**(szacunek)** oznacza liczbę dobraną na oko, a nie zmierzoną w grze.

## 1. Odczyt ekranu
- Jedno naciśnięcie klawisza to jeden zrzut albo jeden odczyt schowka.
- Program nic nie klika i nie wysyła do gry.
- Ostatnie 12 widoków zostaje w `dane/ostatnie`, tylko na tym komputerze.

## 2. Łączenie widoków (`mapa.py`, `widok`)
- Decyduje tylko kształt ścian na minimapie. Wynik ponad 1,05: ta sama ekspedycja.
- Niższy wynik: nowa ekspedycja, stara mapka znika.
- Jeśli kolejny widok pasuje do poprzedniej mapki, wraca poprzednia.

## 3. Nagroda z kamienia (`nagrody.py`, `licz`)
- Pasują tylko nagrody zgodne z widocznymi runami, liczbą kółek i poziomem mapy (64 + Tier).
- Wybierana jest najdroższa. Nagroda z groźną koroną liczy się jak 65% ceny (szacunek).
- Kliknięcie innej nagrody ma pierwszeństwo.
- Od 2,5 Ex kamień jest opłacalny (zielony). Tańszy dostaje „pomiń” i plan go omija.
- Kamień, który ma tylko losowe nagrody, liczy się jak 25 Ex (szacunek).

Groźne korony: Bloodletting, Toxic, Vision, Arcane, Momentum, Death, Rebirth, Time, Bond.

## 4. Ile co jest warte w planie (`mapa.py`, `plan`)
| Cel | Punkty |
|---|---|
| Opłacalny kamień | cena × 4, ale najwyżej cena + 35 |
| Boss, gdy włączony | 50 (szacunek) |
| Boss, gdy wyłączony | -30, plan go omija |
| Złota skrzynia | 14 (szacunek) |
| Zwykła skrzynia | 6 (szacunek) |
| Kamień „pomiń” | -6 |

Przykłady: 4,7 Ex to 19 punktów, 11 Ex to 44, 31 Ex to 66.

## 5. Trasa ładunków
- Jeden ciąg od detonatora. Bez detonatora nie ma planu.
- Najdłuższy skok to 42 jednostki minimapy, promień wybuchu 12,6.
- Plan wybiera trasę z największą sumą punktów, a mały minus daje za długie skoki i puste ładunki.
- Kamień z groźną koroną raczej później, bo wzmacnia potwory odkopane po nim.
- Kamień na ostatnim ładunku ma mały minus.
- Opłacalny kamień, który się nie zmieścił, ma napis „Poza trasą”.
- Program nie zna przeszkód na ziemi. Jeśli gra nie pozwala postawić ładunku, przesuń go.

## 6. Ceny
- Orby, runy, tablety i unikaty: poe.ninja, odświeżane co 30 minut.
- Waystone'y i białe bazy: oferty na oficjalnym rynku.
- Rzadkie i magiczne: najpierw wszystkie statystyki (co najmniej 85% wartości), potem około 65% z nich.
- Liczy się jedna oferta od sprzedawcy. Podejrzanie tanie oferty są pomijane.
- To ceny wystawienia, a nie sprzedaży.
- Najwyżej 20 wyszukiwań na 5 minut.
