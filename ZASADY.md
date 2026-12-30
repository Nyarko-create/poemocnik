# Zasady, według których działa Poemocnik

Spisane z kodu 2026-12-28. Zmieniasz wagę w kodzie, zmień też tutaj.
**(szacunek)** oznacza liczbę dobraną na oko, a nie zmierzoną w grze.

## 1. Odczyt ekranu
- Jedno naciśnięcie klawisza to jeden zrzut albo jeden odczyt schowka.
- Program nic nie klika i nie wysyła do gry.
- Ostatnie 12 widoków zostaje w `dane/ostatnie`, tylko na tym komputerze.
- Zrzut obejmuje samo wnętrze okna gry, bez paska tytułu.
- Każdy ekran jest sprowadzany do wysokości 656. Środek gry liczy się od środka obrazu, a minimapa od prawej krawędzi (`mapa.py`, `kadr`), więc działa 21:9, 16:9, 16:10 i 32:9.
- Ekrany inne niż 3440x1440 sprawdzono tylko na obrazach przerobionych z 3440x1440 (`testy/ekran.py`), nie na prawdziwych zrzutach.
- Kamień, którego panel jest ucięty krawędzią albo zasłonięty, nie dostaje nagrody: lepiej nie zgadywać (`silnik.py`, `uciety`). Trzeba podejść bliżej i nacisnąć klawisz jeszcze raz.

## 2. Łączenie widoków (`mapa.py`, `widok`)
- Decyduje tylko kształt ścian na minimapie. Wynik ponad 1,05: ta sama ekspedycja.
- Niższy wynik: nowa ekspedycja, stara mapka znika.
- Jeśli kolejny widok pasuje do poprzedniej mapki, wraca poprzednia.

## 3. Nagroda z kamienia (`nagrody.py`, `licz`)
- Zwykła ekspedycja ma własny model (`mala.py`), duża własny (`duza.py`, `ZASADY-DUZA.md`).
- Pasują tylko nagrody zgodne z widocznymi runami, liczbą kółek i poziomem mapy (64 + Tier). Przepis musi zająć wszystkie kółka: sprawdzone w książce w grze 2026-12-29. Krótsze przepisy działają tylko w dużej ekspedycji.
- Wybierana jest najdroższa. Nagroda z groźną koroną liczy się jak 65% ceny (szacunek).
- Kliknięcie innej nagrody ma pierwszeństwo.
- Od 2,5 Ex kamień jest opłacalny (zielony). Tańszy dostaje „pomiń” i plan go omija.
- Kamień, który ma tylko losowe nagrody, liczy się jak 25 Ex (szacunek).

Groźne korony: Bloodletting, Toxic, Vision, Arcane, Momentum, Death, Rebirth, Time, Bond.

## 4. Ile co jest warte w planie (`mapa.py`, `EX`), w Exalted
| Cel | Wartość | Skąd |
|---|---|---|
| Opłacalny kamień | jego cena | poe.ninja |
| Biała skrzynia (mały biały znak) | 1,5 | szacunek z ceny tabletu, niżej |
| Niebieska skrzynia (duży niebieski znak) | 3, czyli 2 razy biała | założenie, brak źródła |
| Żółta skrzynia (duży żółty znak) | 14 | założenie: 4% szansy na Divine Orb |
| Boss, gdy włączony | 30 | założenie: ma być na trasie |
| Boss, gdy wyłączony | -30 | plan go omija |
| Kamień „pomiń” | -2 | |

**Skąd 1,5 Ex (2026-12-28):** nie ma opublikowanych średnich łupów ze zwykłej ekspedycji.
Biały Expedition Tablet kosztuje ok. 65 Ex i ma 10 użyć, czyli ok. 6,5 Ex za ekspedycję, a magiczny i rzadki 1,6-3 Ex.
W 7 zapisanych ekspedycjach było średnio ok. 10 skrzyń, więc wychodzi najwyżej ok. 0,65 Ex za skrzynię.
Cena tabletu nie liczy czasu gracza, więc wzięto trochę więcej: 1,5 Ex.
Wielka ekspedycja daje ok. 1758 Ex na mapę (67 map, farmofexile.com), ale z drogimi tabletami i 15 ładunkami, więc nie nadaje się do porównania.
Czerwone flagi (potwory) mogą dać Logbook za ok. 22 Ex, ale szansy nikt nie podał, a program flag nie widzi.

## 5. Trasa ładunków
- Jeden ciąg od detonatora. Bez detonatora nie ma planu.
- Najdłuższy skok to 42 jednostki minimapy, promień wybuchu 12,6.
- Plan wybiera trasę z największą sumą punktów, a mały minus daje za długie skoki i puste ładunki.
- Kamień z groźną koroną raczej później, bo wzmacnia potwory odkopane po nim.
- Kamień na ostatnim ładunku ma mały minus.
- Opłacalny kamień, który się nie zmieścił, ma napis „Poza trasą”.
- Ściany, skały i łódki czyta z fioletowych konturów na minimapie. Ładunek nie stanie w ścianie, a połączenie nie przejdzie przez nią. Plan szuka drogi dookoła.
- Nick gracza na minimapie nie jest ścianą. To, co zasłania, uzupełniają inne widoki.
- Nieodkryty kawałek mapy nie ma jeszcze ścian. Podejdź bliżej i dodaj kolejny widok.
- Przeszkód, których nie ma na minimapie, program nie zna. Wtedy przesuń ładunek.

## 6. Ceny
- Orby, runy, tablety i unikaty: poe.ninja, odświeżane co 30 minut.
- Waystone'y i białe bazy: oferty na oficjalnym rynku.
- Rzadkie i magiczne: najpierw wszystkie statystyki (co najmniej 85% wartości), potem około 65% z nich.
- Liczy się jedna oferta od sprzedawcy. Podejrzanie tanie oferty są pomijane.
- To ceny wystawienia, a nie sprzedaży.
- Najwyżej 20 wyszukiwań na 5 minut.

## 7. Licznik łupów (`lupy.py`)
- Liczba skrzyń, złotych skrzyń, boss i nagrody z kamieni na trasie wpisują się z planu. Można je poprawić.
- Nagrody z kamieni nie liczą się do wartości skrzyń.
- Od 10 zapisanych ekspedycji wartość zwykłej i złotej skrzyni w planie pochodzi z łupów gracza. Założenia z punktu 4 ważą wtedy tyle, co 10 ekspedycji, więc z czasem tracą znaczenie.
- Wartość bossa w planie zostaje 30 Ex.

## 8. Duża ekspedycja
Ma osobny model i osobne zasady: `ZASADY-DUZA.md`.
- 15 ładunków, można zmienić od 1 do 40. Zwykła i duża pamiętają swoje liczby osobno.
- Zasięg i wybuch: premie procentowe z modyfikatorów obszaru, liczone od 42 i 12,6.
- Widok, którego nie da się dokleić, jest pomijany, a mapka zostaje. Nową zaczyna się klawiszem F8 albo zmianą trybu.
- Łupy z dużych nie zmieniają wartości skrzyń w zwykłych.

## Doradca map i Farma (2026-12-30, `doradca.py`, `farma.py`)
- Mapa z 4 modami ma 2 miejsca na tablety, z 6 modami 3 miejsca i zero wskrzeszeń. Źródło: mgn.gg.
- T16 powstaje tylko przez Vaal Orb na T15. Sprawdzone na rynku: ponad 100 tys. T16 i żadnego nieskorumpowanego. Trzy T14 dają T15.
- T15 z Irradiated ma potwory na poziomie 80, a rzadkie potwory i bossowie dają przedmioty o 2 poziomy wyższe. Źródło: poradniki, nie sprawdzone w grze.
- „Rozważ sprzedaż” od 40 Ex (szacunek).
- Ocena mapy liczy tylko czerwone modyfikatory (szacunek, zatwierdzone 2026-12-30). „Każda”: 0 = wchodź, 1 = ostrożnie, 2 = nie wchodź. Lich: „nie wchodź” od 3, bo gracz robi mapy z 6 modami i nie ginie.
- Czerwone: niższe maksymalne odporności, przebijanie odporności, wolniejsze odzyskiwanie, krytyki, Elemental Weakness, brak obrażeń przez 3 z 10 sekund. Powtarzają się w poradnikach (ExileHUD, Dads of Exile), dwa ostatnie to nasz wybór.
- Żółte: zależne od postaci i groźne mody Desecrated. Nie zmieniają oceny. U Licha żółte są słabsze klątwy i mody Desecrated, a tego, co go nie dotyczy, program nie pokazuje.
- Trucizna i krwawienie są dla Licha szare: ma Eternal Life, życie się nie zmienia, dopóki jest Energy Shield. Bez tej pasywki trzeba dać żółty.
- Symulacja map T15 z 6 modami (równe szanse modów): „nie wchodź” 23% dla „Każda”, 4% dla Licha. Po Vaal Orbie 26% i 5%.
- Przed każdą zmianą w programie najpierw opisz ją użytkownikowi i poczekaj na zgodę.
- Zysk z farmienia = zmiana stanu skrytki po dzisiejszych cenach + sprzęt - tablety (średnia cena niebieskiego / 10 użyć).
- Zakładka czytana drugi raz zastępuje poprzednią, gdy ma co najmniej 60% tych samych rzeczy (szacunek).
- Kroki strategii w `farma.py` pochodzą z poradników do 1.0 z grudnia 2026. Mogą się zestarzeć.
