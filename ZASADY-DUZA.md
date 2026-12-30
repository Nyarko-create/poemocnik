# Zasady dużej ekspedycji (Grand Expedition)

Spisane 2026-12-28, uzupełnione 2026-12-29 dla wersji gry 1.0.1, z poradników i danych gry. Kod: `duza.py`.
**(założenie)** oznacza liczbę dobraną na oko.

## Co mówią poradniki
1. Obejdź całą mapę, wybierz nagrody w kamieniach, dopiero potem stawiaj ładunki [1][2].
2. Świecące skrzynie z walutą są najlepsze. W ok. 40% dają Divine Orb (dane z wersji 0.5.5) [2][3].
3. Zwykłe, ciemniejsze skrzynie bierz tylko wtedy, gdy leżą blisko trasy [3].
4. Słabsza postać: otwieraj skrzynie z walutą i pomijaj większość kamieni [4].
5. Kamień jest wart walki, gdy daje co najmniej ok. 11 Ex za falę, np. 33 Ex za 3 fale (dobrane do tabeli „fight or skip” [9]).
6. Runa w złotej ramce przechodzi na wszystko, co wybuchnie później [1][6].
7. Na początku trasy warto przekazać dalej Opulent (więcej rzadkich potworów) i Power [1][3].
8. Kamienie z wieloma runami zostaw na koniec, bo zbierają wszystkie wzmocnienia [1][3].
9. Death, Soul i Time razem z Power najczęściej kończą próbę śmiercią [2].
10. Premie z mapy i tabletów do Rarity działają na potwory. Czy działają na skrzynie, poradniki się różnią [5][7].

## Jak to liczy aplikacja (w Exalted)
| Cel | Wartość | Skąd |
|---|---|---|
| Świecąca waluta | 40% ceny Divine | poradnik [3] |
| Jaskinia | 20 | założenie |
| Zwykła waluta | 17, czyli ok. 1 Chaos Orb | założenie |
| Losowa skrzynia | 12 | założenie |
| Unikaty, skrzynia ekspedycji | 10 | założenie |
| Biżuteria, runy, gemy, fragmenty, esencje | 8 | założenie |
| Mapy | 6 | założenie |
| Broń, zbroja | 2 | założenie |
| Boss (czaszka) | 30 | założenie |
| Iks, np. Sulphite Stalagmite | 3 i 0,4 za każdy późniejszy ładunek | założenie |
| Kamień z runami | cena nagrody | poe.ninja |

- Każda runa po pierwszej to jedna fala. Kamień poniżej 11 Ex za falę jest omijany, a w planie każda fala kosztuje 5 Ex (założenie).
- Boon z kamienia z 10 kółkami liczy się za 500 Ex (założenie), bo to stałe wzmocnienie postaci i nie ma ceny.
- Groźna runa w złotej ramce: nagroda liczy się za 65% i kamień trafia raczej na koniec.
- Opulent w złotej ramce: dodatkowe punkty za wczesne miejsce, nawet przy taniej nagrodzie.
- Power w ramce nie dostaje punktów. Wzmacnia też potwory, a to model dla bezpiecznej gry.

## Kamienie
- Kamień ma od 2 do 10 kółek i jedną wpisaną runę. Pasuje każdy przepis, który ma tę runę na tym samym miejscu. **Przepis może być krótszy niż kamień**, nigdy dłuższy [10].
- Runa w złotej ramce przechodzi na potwory z następnych kamieni. Ramka może się przesunąć po wyborze nagrody [9].
- Pasywka Atlasu „Double or Nothing”: przy wyborze „Will not add” runy nie przechodzą dalej. Wtedy wyłącz w aplikacji „Runy dalej”.
- Nagrody zależą od poziomu obszaru. Duża ekspedycja wymaga Tier 6, czyli poziomu 70. Aldur's Legacy, Boony i Chaos Orb x10 są od 78.

## Wyspy
| Wyspa | Co znaczy X | Co robi aplikacja |
|---|---|---|
| Moor of Fallen Skies | Runic Henge; duży kamień jest zamknięty, aż trafisz wszystkie [11] | 20 ładunków, najpierw Henge, duży kamień na końcu |
| Exhumed Ruins | 3 Leylines, razem odkrywają nowy obszar | bierze je chętniej |
| Frigid Bluffs | bossy w lodzie; Vaal Relic ma stałe wzmocnienia potworów [11][12] | omija Vaal Relic |
| Stagnant Basin | Oil Derrick powiększa ten i następne wybuchy [11][12] | bierze X wcześnie |
| Scorched Cay | Sulphite Stalagmite daje Rarity dalej [12] | bierze X wcześnie |
| Lush Isle | Karui Totem (200% doświadczenia), totem Arohongui (waluta), Beast Skin [11][12] | bierze X wcześnie |
| Grazed Prairie | uwięzione duchy Azmeri [12] | bierze X dość wcześnie |
| Bleached Shoals | małże z Pearlescent Amulet [12] | mały plus, kolejność obojętna |
| Barren Atoll, Sloughed Gully, Craggy Peninsula | nie znaleziono | mały plus i podpowiedź, czego szukać |
| Inna | różnie | mały plus za X |

Znaczenie X na wyspach od Stagnant Basin w dół wynika z opisów wysp. Poradniki nie pokazują ikon przy nazwach, więc to dopasowanie, nie pewność. Punkty za X są założeniem.

## Skąd aplikacja wie, co gdzie leży
- Czyta ikony z minimapy. Wzory pochodzą z bazy poe2db [8].
- Świecąca waluta ma ten sam kształt co zwykła, ale jest o ok. 40% jaśniejsza. Przy ciemniejszym obrazie progi jasności same się dopasowują.
- Ikona przy krawędzi minimapy pokazuje tylko kierunek. Stąd napis „Sprawdź jeszcze: prawo, góra”.
- Czarna chorągiewka z białym wzorem to skrzynia z walutą. Sprawdzone na zrzucie z 2026-12-28.

## Czego nie wie
- Czerwonych flag z potworami i przeszkód, których nie ma na minimapie.
- Rzadszych rodzajów skrzyń nie sprawdzono na żywo: runy, gemy, fragmenty, esencje, broń, zbroja, stare ligi. Boss i relikt też nie. Sprawdzone są tylko wzory z gry wklejone na prawdziwe minimapy (`testy/test_rzadkie.py`).
- Wszystkie znaki X wyglądają tak samo, więc aplikacja nie odróżni Oil Derrick od innych.
- Nie wie, które przepisy masz już odkryte. Gdy nagrody nie ma na liście w grze, kliknij w aplikacji następną.

## Źródła
1. https://epoe.io/blog/path-of-exile-2-expedition-guide
2. https://guides-factory.com/guides/poe2-expedition-farming-guide
3. https://www.aoeah.com/news/4804--poe-2-055-expedition-farm-tablets-rumors-logbooks-atlas-map-strategy
4. https://rankedboost.com/path-of-exile-2/farming/expedition/
5. https://note.com/ripple_poe2/n/n281f576bf5f2?hl=en
6. https://www.u4n.com/news/a-complete-guide-to-path-of-exile-2-grand-expeditions-and-logbooks.html
7. https://www.poe2.com/juice-box/grand-expedition
8. https://poe2db.tw/us/Expedition
9. https://raidrelay.com/poe-2-grand-expedition-farming
10. https://rankedboost.com/path-of-exile-2/runeshape-combinations/
11. https://playerecho.com/path-of-exile-2/expedition-guide
12. https://conquestcapped.com/guides/path-of-exile-2/expedition-logbooks/
11. https://mobalytics.gg/poe-2/guides/grand-expeditions-and-logbooks
12. https://playerecho.com/path-of-exile-2/expedition-guide
