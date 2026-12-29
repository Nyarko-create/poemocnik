# Poemocnik

Pomocnik do Path of Exile 2: ekspedycje, ceny, skrytka i ocena map.

Liczy wszystko na tym komputerze, bez AI i bez tokenów. Uruchom: `Start.bat`.

| Klawisz | Co robi |
|---|---|
| **F9** | Dodaje widok ekspedycji: kamienie, nagrody, ceny, skrzynie, plan ładunków. Obejdź teren i naciśnij F9 w każdym miejscu. |
| **F10** | Cena przedmiotu. Najpierw najedź na przedmiot i wciśnij Ctrl+C. |
| **F8** | Nowa ekspedycja, czyści mapkę. |
| **F7** | Wartość otwartej zakładki skrytki albo nagród Ritual: suma i co najcenniejsze. |

Po F7, F9 i F10 wynik pojawia się w małym okienku nad grą. Zostaje, dopóki go nie zamkniesz, i można je przesunąć. Klawisze zmienisz w Ustawieniach.

**X** w głównym oknie tylko chowa je na pasek zadań, klawisze działają dalej. Program wyłączysz w Ustawieniach. Drugie uruchomienie pokazuje okno, które już działa.

## Sekcje
- **Ekspedycja:** kamienie, nagrody i mapka z planem.
- **Ceny:** ostatnio sprawdzone przedmioty. Ceny z poe.ninja odświeżają się same co 30 minut.
- **Łupy:** licznik tego, co wypadło z ekspedycji. Po 10 zapisanych plan liczy skrzynie z Twoich danych.
- **Ustawienia:** widoczność okna i okienek, zawsze na wierzchu, klawisze, wielkość tekstu, kolor, animacje, start z Windowsem.

## Obsługa ekspedycji
- Wybierz **Zwykła** albo **Duża** (15 ładunków).
- Ustaw **Tier** i liczbę **ładunków**, a w dużej poziom obszaru i premie do zasięgu.
- Kliknięcie w inną nagrodę na liście wybiera ją i przelicza plan.
- Kolory skrzyń na mapce: szary to biała, niebieski to niebieska, złoty to żółta. Plan najchętniej idzie po żółte.
- Plan omija ściany, skały i łódki widoczne na minimapie (fioletowe kropki na mapce).
- Na mapce lewy klik dodaje skrzynię albo wyłącza i włącza znak, a prawy klik dodaje bossa.
- Ceny z giełdy odświeżają się same co 30 minut, w tle: ekspedycja, skrytka, Ritual, runy. Otwarte okno skrytki przelicza się od razu, a plan ekspedycji przy następnym F9, żeby nie zmienił się w trakcie stawiania.
- Waystone.y i rzadkie przedmioty program porównuje z ofertami na oficjalnym rynku. To ceny wystawienia, a nie sprzedaży.

## Waystone'y
Ctrl+C na mapie i F10: oprócz ceny zobaczysz „Możesz wchodzić”, „Ostrożnie” albo „Nie wchodź” i powody. Postać wybierasz w Ustawieniach. Progi to szacunek, a nie dane z gry.

## Ritual
Otwórz okno nagród i wciśnij F7. Program wskaże najcenniejszą rzecz z ceną na giełdzie. Kosztu w Tribute nie widać na ekranie bez najechania, więc porównaj go sam. Sprzęt sprawdź przez Ctrl+C i F10.

## Skrytka
F7 czyta tylko otwartą zakładkę. Sprawdzone na zakładce z walutami. Trzy pary Ancient Rune mają ten sam obrazek, wtedy program pokazuje obie: cenę, działanie i do czego pasują. Do sumy liczy tańszą. Ctrl+C i F10 na runie mówi, którą masz. Sprzęt i przedmioty bez ceny pokazuje osobno, wtedy użyj Ctrl+C i F10.

## Aktualizacje
Przy starcie program pyta GitHuba o nową wersję. Zaktualizujesz ją przyciskiem w Ustawieniach, bez Twojej zgody nic się nie pobiera. Ustawienia i łupy zostają.

## Zasady gry
Jedno naciśnięcie klawisza to jeden odczyt ekranu albo schowka. Program nic nie klika w grze i nie czyta jej pamięci ani plików.

This product isn't affiliated with or endorsed by Grinding Gear Games in any way.

## Ekrany
Powstał na 3440x1440. Obsługuje też 1920x1080, 2560x1440, 1366x768, 16:10 i 32:9, ale te sprawdzono tylko na przerobionych obrazach.

## Wymagania
Windows, Python 3.12 ze Sklepu Microsoft oraz `pip install pillow numpy scipy pywin32`.

## Testy
Pliki `testy/test_*.py`. Większość potrzebuje zrzutów z gry, które zostają tylko na komputerze autora, bo widać na nich czat innych graczy.
