MiBOX4 OPTIMIZER  -  wersja 1.5
Autor: GAMUSINO
===============================

Usuwa reklamy, śledzenie i zbędne aplikacje z przystawki Xiaomi Mi Box S / "Mi Box 4" z
Android TV 9, za pomocą adb z komputera z Windows 10/11. Nie trzeba niczego instalować ani
rootować telewizora. Wszystko, co robi aplikacja, można cofnąć, chyba że zaznaczono inaczej.


*******************************************************************************
  OSTRZEŻENIE: PRZED UŻYCIEM SPRAWDŹ MODEL I WERSJĘ ANDROIDA
*******************************************************************************

ZGODNY (stworzona i przetestowana dla tego modelu):
  - Xiaomi Mi Box S, oznaczenie MDZ-22-AB lub MDZ-22-AG.
    W niektórych krajach sprzedawany jako "Mi Box 4".
    Z Android TV 9.
    System rozpoznaje go jako model MIBOX4 (nazwa wewnętrzna "oneday").

ZGODNY TYLKO CZĘŚCIOWO:
  - Ta sama przystawka z Android TV 8.1 (bez aktualizacji).
    Działa wszystko oprócz prywatnego DNS AdGuard, którego nie ma w Androidzie 8.1:
    aplikacja sprawdza, czy reklamy są naprawdę blokowane, a jeśli nie, sama cofa zmianę.
    Lepiej najpierw zaktualizować: Ustawienia > Ustawienia urządzenia > Informacje >
    Aktualizacja systemu.

NIEZGODNY (nie używaj):
  - Chiński Mi Box 4 (MDZ-16-AA) z chińskim oprogramowaniem i bez Google.
  - Xiaomi TV Box S 2. i 3. generacji oraz każda przystawka z Google TV
    (Android 11 lub nowszy).
  - Każdy inny model lub marka (TV Stick, telewizory, inne przystawki z Androidem).

JAK TO SPRAWDZIĆ NA TELEWIZORZE:
  Ustawienia > Ustawienia urządzenia > Informacje
    - "Model" musi mieć wartość:          MIBOX4
    - "Wersja Android TV" musi wynosić:   9
  Oznaczenie (MDZ-22-AB / MDZ-22-AG) znajduje się na naklejce pod przystawką.

APLIKACJA TEŻ TO SPRAWDZA:
  - Po uruchomieniu wyświetla to ostrzeżenie, które trzeba zaakceptować, aby kontynuować.
  - Podczas łączenia odczytuje model (MIBOX4), nazwę wewnętrzną (oneday) i wersję Androida (9).
    Jeśli coś się nie zgadza, wyjaśnia co i blokuje zmiany, chyba że zdecydujesz się
    kontynuować na własną odpowiedzialność.

Użycie aplikacji na niezgodnym modelu może zostawić telewizor bez ekranu głównego lub bez
internetu. Aplikacja tworzy kopię zapasową przed jakąkolwiek zmianą i prawie wszystko można
cofnąć, ale używasz jej na własną odpowiedzialność.


JĘZYKI
------
Po uruchomieniu aplikacji język można wybrać już w ostrzeżeniu: ostrzeżenie od razu się zmienia, a aplikacja otwiera się w tym języku.

Aplikacja jest dostępna po hiszpańsku, angielsku, niemiecku, francusku, włosku, portugalsku,
rumuńsku, polsku, turecku, rosyjsku i arabsku. Wybierz język z listy "Język" w prawym górnym
rogu: zmienia się od razu i jest zapamiętywany na następny raz. Za pierwszym razem używany
jest język systemu Windows. "Otwórz instrukcję" (lewy górny róg) otwiera tę instrukcję w
wybranym języku. Przyciski OK / Anuluj w komunikatach są w języku systemu Windows.


ZANIM ZACZNIESZ (na telewizorze, pilotem)
-----------------------------------------
1. Sprawdź model i wersję Androida (patrz wyżej).
2. Ustawienia > Ustawienia urządzenia > Informacje: naciśnij 7 razy "Kompilacja", aż pojawi
   się informacja, że jesteś programistą.
3. Ustawienia > Ustawienia urządzenia > Opcje programisty: włącz "Debugowanie USB".
4. Zapisz IP telewizora: Ustawienia > Ustawienia urządzenia > Informacje > Stan.
5. Aby usunąć sponsorowany baner z ekranu głównego, zainstaluj "Projectivity Launcher" ze
   Sklepu Play (aplikacja ma też przycisk, który otwiera jego stronę na telewizorze).

Na komputerze: rozłącz każdy VPN na czas korzystania z aplikacji (VPN blokuje połączenie z TV).


UŻYCIE
------
1. Kliknij dwukrotnie MiBOX4 Optimizer (.exe / .bat) i przeczytaj ostrzeżenie.
2. Jeśli nie masz adb, kliknij "Pobierz adb od Google" (oficjalne pobieranie z dl.google.com,
   ok. 7 MB).
3. Wpisz IP telewizora (lub kliknij "Szukaj w sieci") i kliknij "Połącz".
   Za pierwszym razem telewizor zapyta, czy zezwolić na debugowanie: zaznacz "Zawsze zezwalaj"
   i zaakceptuj.
4. Zaznacz wybrane kroki. Po wybraniu kroku po prawej widać, których pakietów dotyczy i jakich
   poleceń używa. Aby zobaczyć wszystko bez wprowadzania zmian, włącz "Tryb symulacji".
5. Kliknij "Zastosuj zaznaczone". Najpierw automatycznie tworzona jest kopia zapasowa.
   W dzienniku na dole każde polecenie jest wyjaśniane (# ...) przed wykonaniem (> ...).


KROKI
-----
W każdym kroku każda aplikacja ma własne pole: zalecane są zaznaczone, a te, które chcesz zachować, możesz odznaczyć.

- Reklamy i treści sponsorowane: rzędy rekomendacji, PatchWall, Mi Channel oraz automatyczna
  instalacja promowanych aplikacji. Darmowe kanały Mi TV+ i Pluto TV zostają.
- Śledzenie i statystyki: statystyki Xiaomi, Alphonso (rozpoznaje, co oglądasz) i raporty do
  Google.
- Preinstalowane aplikacje: Play Filmy, Gry Play, YouTube Music, odtwarzacz wideo Xiaomi,
  Aparat, drukowanie, tryb Ambient, MiLink i TalkBack.
- Opcjonalnie (niezaznaczone): Chromecast i wyszukiwanie głosowe. Zaznacz tylko, jeśli z nich
  nie korzystasz.
- Zastąpienie launchera: otwiera Projectivity i sprawdza, czy działa; dopiero wtedy ustawia go
  jako ekran główny i wyłącza launcher Google. Jeśli coś się nie uda, zmiany są cofane
  automatycznie.
- Prywatny DNS AdGuard: blokuje domeny reklamowe na całym telewizorze. Sprawdza, czy internet
  nadal działa i czy reklamy są naprawdę blokowane; w przeciwnym razie cofa zmiany
  automatycznie.
- Identyfikator reklamowy: otwiera ekran Reklamy na telewizorze, a Ty wybierasz
  "Usuń identyfikator reklamowy".

Aplikacja NIGDY nie zmienia: interfejsu systemu, Ustawień, wejść TV, Bluetooth i pilota,
instalatora pakietów, Sklepu Play ani Usług Google Play. Jeśli pakietu nie ma na Twoim
telewizorze, jest pomijany.


COFANIE
-------
- "Cofnij ostatni krok": cofa tylko ostatni zastosowany krok.
- "Cofnij wszystko": cofa wszystkie zmiany wprowadzone aplikacją na tym telewizorze, w
  odwrotnej kolejności.
Zmiany są zapisywane dla każdego telewizora (według numeru seryjnego), więc zmiana IP nie ma
znaczenia. Nie da się cofnąć: usuniętego identyfikatora reklamowego (na tym samym ekranie
można wygenerować nowy). Po cofnięciu DNS Android przechowuje odpowiedzi w pamięci podręcznej:
blokowanie reklam może trwać jeszcze kilka minut (lub do ponownego uruchomienia telewizora),
mimo że ustawienie zostało już usunięte.


GDZIE WSZYSTKO JEST ZAPISYWANE
------------------------------
Dokumenty\MiBOX4 Optimizer\<MODEL>_<NUMER SERYJNY>\
  diario.json   wprowadzone zmiany (z tego korzysta "Cofnij")
  copias\       kopia zapasowa każdej sesji: paquetes.csv, estado.txt, captura.png
Dokumenty\MiBOX4 Optimizer\config.json   ostatni IP i wybrany język


JEŚLI COŚ PÓJDZIE NIE TAK
-------------------------
- Windows blokuje MiBOX4 Optimizer.exe ('Inteligentna kontrola aplikacji'): plik .exe nie ma podpisu
  cyfrowego. Użyj wersji z MiBOX4 Optimizer.bat (MiBOX4 Optimizer.zip), która robi dokładnie to samo.
- Brak połączenia: sprawdź IP, czy telewizor jest włączony, czy debugowanie jest aktywne i czy
  VPN jest wyłączony. Jeśli adb zawiesi się w stanie "offline", aplikacja sama uruchomi
  ponownie jego usługę.
- Telewizor nie ma internetu: kliknij "Cofnij ostatni krok", jeśli był to DNS, albo z komputera
  z adb:
    adb shell settings delete global private_dns_mode
- Brak ekranu głównego: na telewizorze Ustawienia > Aplikacje > Zobacz wszystkie aplikacje >
  Pokaż aplikacje systemowe > Android TV Launcher > Włącz. Albo "Cofnij wszystko" w aplikacji.


PLIKI
-----
  MiBOX4 Optimizer.bat     uruchamia aplikację
  MiBOX4Optimizer.ps1      okno
  MiBOX4Optimizer.Core.ps1 kroki, polecenia adb i dziennik do cofania (można go przeczytać)
  lang\*.json              teksty aplikacji w każdym języku
  README_es.txt            instrukcja po hiszpańsku
  README_xx.txt            instrukcja w pozostałych językach (en, de, fr, it, pt, ro, pl, tr, ru, ar)
  MiBOX4 Optimizer.exe     wersja jednoplikowa (zawiera wszystko powyższe)


--
MiBOX4 Optimizer v1.5
Autor: GAMUSINO
Używasz na własną odpowiedzialność.
