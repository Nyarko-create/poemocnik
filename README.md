# PoE2 Pomocnik

Liczy wszystko na tym komputerze, bez AI i bez tokenów. Uruchom: `Start.bat`.

| Klawisz | Co robi |
|---|---|
| **F9** | Dodaje widok ekspedycji: kamienie, nagrody, ceny, skrzynie, plan ładunków. Obejdź teren i naciśnij F9 w każdym miejscu. |
| **F10** | Cena przedmiotu. Najpierw najedź na przedmiot i wciśnij Ctrl+C. |
| **F8** | Nowa ekspedycja, czyści mapkę. |

Po F9 i F10 wynik pojawia się w małym okienku nad grą. Zostaje, dopóki go nie zamkniesz, i można je przesunąć. Klawisze zmienisz w Ustawieniach.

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
- Na mapce lewy klik dodaje skrzynię albo wyłącza i włącza znak, a prawy klik dodaje bossa.
- Waystone.y i rzadkie przedmioty program porównuje z ofertami na oficjalnym rynku. To ceny wystawienia, a nie sprzedaży.

## Zasady gry
Jedno naciśnięcie klawisza to jeden odczyt ekranu albo schowka. Program nic nie klika w grze i nie czyta jej pamięci ani plików.

This product isn't affiliated with or endorsed by Grinding Gear Games in any way.

## Ekrany
Powstał na 3440x1440. Obsługuje też 1920x1080, 2560x1440, 1366x768, 16:10 i 32:9, ale te sprawdzono tylko na przerobionych obrazach.

## Wymagania
Windows, Python 3.12 ze Sklepu Microsoft oraz `pip install pillow numpy scipy pywin32`.

## Testy
Pliki `testy/test_*.py`. Większość potrzebuje zrzutów z gry, które zostają tylko na komputerze autora, bo widać na nich czat innych graczy.
