# Zasady dużej ekspedycji (Grand Expedition)

Spisane 2026-12-28 z poradników i danych gry. Kod: `duza.py`.
**(założenie)** oznacza liczbę dobraną na oko.

## Co mówią poradniki
1. Obejdź całą mapę, wybierz nagrody w kamieniach, dopiero potem stawiaj ładunki [1][2].
2. Świecące skrzynie z walutą są najlepsze. W ok. 40% dają Divine Orb (dane z wersji 0.5.5) [2][3].
3. Zwykłe, ciemniejsze skrzynie bierz tylko wtedy, gdy leżą blisko trasy [3].
4. Słabsza postać: otwieraj skrzynie z walutą i pomijaj większość kamieni [4].
5. Kamień jest wart ładunku od ok. 0,5 Divine. Poniżej lepiej zebrać więcej skrzyń [5].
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

- Kamień musi dać co najmniej 4 Ex przy 3 kółkach i 3 Ex więcej za każde następne (założenie). Tańszy jest omijany.
- To niżej niż 0,5 Divine z poradnika, bo kamień po drodze nie kosztuje dodatkowego ładunku. Plan sam porównuje go ze skrzyniami.
- Groźna runa w złotej ramce: nagroda liczy się za 65% i kamień trafia raczej na koniec.
- Opulent w złotej ramce: dodatkowe punkty za wczesne miejsce, nawet przy taniej nagrodzie.
- Power w ramce nie dostaje punktów. Wzmacnia też potwory, a to model dla bezpiecznej gry.

## Skąd aplikacja wie, co gdzie leży
- Czyta ikony z minimapy. Wzory pochodzą z bazy poe2db [8].
- Świecąca waluta ma ten sam kształt co zwykła, ale jest o ok. 40% jaśniejsza.
- Ikona przy krawędzi minimapy pokazuje tylko kierunek. Stąd napis „Sprawdź jeszcze: prawo, góra”.
- Czarna chorągiewka z białym wzorem to skrzynia z walutą. Sprawdzone na zrzucie z 2026-12-28.

## Czego nie wie
- Czerwonych flag z potworami i przeszkód, których nie ma na minimapie.
- Rzadszych rodzajów skrzyń nie sprawdzono na żywo: runy, gemy, fragmenty, esencje, broń, zbroja, stare ligi. Boss i relikt też nie.
- Kamienia z 3 kółkami powyżej poziomu 74 nie ma w tabeli. Pokazuje wtedy nagrody z 74.

## Źródła
1. https://epoe.io/blog/path-of-exile-2-expedition-guide
2. https://guides-factory.com/guides/poe2-expedition-farming-guide
3. https://www.aoeah.com/news/4804--poe-2-055-expedition-farm-tablets-rumors-logbooks-atlas-map-strategy
4. https://rankedboost.com/path-of-exile-2/farming/expedition/
5. https://note.com/ripple_poe2/n/n281f576bf5f2?hl=en
6. https://www.u4n.com/news/a-complete-guide-to-path-of-exile-2-grand-expeditions-and-logbooks.html
7. https://www.poe2.com/juice-box/grand-expedition
8. https://poe2db.tw/us/Expedition
