# Dziennik zmian

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

Zmiany w nieoficjalnej kompilacji dla systemu Windows. Zmiany z projektu upstream znajdują się w [dzienniku zmian FreeHand](https://github.com/microsoft/FreeHand/blob/main/CHANGELOG.md). Wersje mają postać `<upstream>-win.<n>` (zob. README).

## [0.2.2-win.4] - 2027-01-01

- Dodano arabski i hindi: interfejs pulpitu, podręczniki, historia wydań, dostępność i grafika powitalna obsługują teraz 20 języków.
- Przeprojektowano ekran wypróbowania Delivery Guard: czytelne karty przykładów, lepsze odstępy, fokus klawiatury i styl zgodny z motywem. Niedostępne polecenia natywne są wyłączane w trakcie okna modalnego i przywracane po jego zamknięciu.
- Okno O programie przedstawia Freehand DG jako niezależną edycję Windows utrzymywaną przez ADADP AI LTD, zachowując informację o autorstwie Microsoft i braku powiązania.

## [0.2.2-win.3] - 2026-12-31

- Czytelniejsze potwierdzenia Delivery Guard rozdzielają wynik, dokładne pochodzenie lokalnej decyzji i aktualną możliwość zatwierdzenia. Szczegóły techniczne pozostają dostępne, a pasywne odczyty stanu są nadal rejestrowane bez zaśmiecania rozmowy.
- Zachowuje dokładnie wybrany przegląd i dane formularza po błędach. Dowody odświeżają się po powrocie fokusu i wykryciu zmian, wyświetlają czas ostatniej weryfikacji i wyłączają zatwierdzenie, gdy aktualność jest nieznana. Dotychczasowe zabezpieczenia odmowy zatwierdzenia powiązanego z przeglądem i przywracania pozostają bez zmian.
- Git i Evidence współdzielą jedno widoczne miejsce panelu bocznego. Przejrzyj moje zmiany otwiera istniejący jawny przegląd różnic. Nieblokujące ostrzeżenie przy Commit przedstawia zarejestrowane fakty oraz niezweryfikowane pokrycie; nie wykonuje nowego skanowania w potwierdzeniu, nie dowodzi pokrycia pojedynczych fragmentów diff i nie egzekwuje polityki dostaw.
- Dodaje opcjonalne, jasno oznaczone symulacje z przewodnikiem dla zmienionego kodu i oczekiwań testowych, bez wywołań modelu, zmian projektu czy zapisywania decyzji. Nadal obsługiwane są wszystkie osiemnaście języków, cztery motywy i istniejące lokalne polecenia dowodowe.
- Cofanie i przewijanie z przywracaniem plików odrzucają teraz całą operację, gdy konieczne jest odtworzenie wcześniej zarejestrowanego usunięcia, ale plik zastępczy jest wykluczony przez bieżące reguły migawek. Plik zastępczy, pozostałe pliki, rozmowa i historia punktów kontrolnych pozostają nienaruszone; przeniesienie przeszkody umożliwia odzyskanie.

## [0.2.2-win.2] - 2026-12-31

- Zatwierdzenie powiązane z przeglądem czeka teraz na początkowy, ograniczony czasowo zapis stanu obszaru roboczego i wymaga kompletnych, spójnych obserwacji na początku, na końcu i podczas zapieczętowania. Dane wejściowe modelu, zaobserwowany obszar roboczy i zapieczętowany zakres pozostają odrębne; brak lub zmiana dowodów powoduje odmowę zatwierdzenia.
- Lokalne decyzje wiążą dokładną pieczęć, przegląd, odcisk dowodów, czas UTC, źródło lokalnej czynności i zapisy kontroli doradczych. Tożsamość operatora nie jest niezależnie uwierzytelniana. Potwierdzenie ustalenia nie oznacza jego rozwiązania ani zatwierdzenia.
- Dodano opcjonalny natywny CheckWash 0.13.2 dla jawnie wybranego, czystego zakresu zatwierdzonych commitów Git oraz niezależny od zadania adapter i import OffScript. Wyniki pozostają doradcze i lokalne; niekompletne kontrole blokują zatwierdzenie, a brak ustaleń nie dowodzi sprawdzenia celu.
- Aktualizator Windows wiąże informacje o wersji z rzeczywistą wersją docelową, wyświetla kompletne treści w odpowiednim języku i wspólne szczegóły jako czytelny, nieaktywny tekst oraz wyraźnie odróżnia wersję zainstalowaną od pobranej. Dotychczasowe zabezpieczenia podpisywania, cofania i współistnienia pozostają zachowane.

## [0.2.2-win.1] - 2026-12-30

- Przeniesienie na Microsoft FreeHand 0.2.2 Preview obejmuje zapisywanie wyników narzędzi, ulepszenia połączeń, logowania i terminala oraz poprawki bezpieczeństwa upstream. Zachowano niezależny profil i tożsamość DG oraz opcjonalne działanie Delivery Guard.
- Dodano tradycyjny chiński, indonezyjski, turecki, ukraiński i wietnamski. Interfejs, natywne kontrolki Windows, podręczniki, historia wydań, dostępność i odręczna grafika powitalna obsługują osiemnaście języków, w tym hebrajski i niderlandzki.
- Migawki pomijają typowe częściowe pobrania i pojedyncze pliki powyżej 10 MiB. Budżet zmienionej zawartości wynosi 100 MiB na turę; mała ilość miejsca na dysku może uniemożliwić dopuszczenie punktu kontrolnego. Historia jest ograniczona do 100 punktów na sesję i wygasa po 30 dniach bez nowej zapisanej granicy.
- DG zachowuje dopuszczanie przez zweryfikowane uchwyty plików, ochronę ignorowanych ścieżek i przed ujawnieniem, historyczne kontrole przywracania oraz przywracanie z przygotowanej zawartości. Odrzucony lub wygasły punkt kontrolny nie jest punktem pomyślnie wykorzystanym; przy niedostatecznym pokryciu należy odmówić przywrócenia przed zmianą plików lub historii rozmowy.
- Cofanie samej rozmowy nie czeka na skanowanie plików. Jawne całkowite zamknięcie zapisuje wersje robocze i zatrzymuje bezczynną usługę; działające zadania lub terminale blokują je. Zachowano zasobnik DG, aktualizator i oddzielną tożsamość instalacji.
- Integralność zatwierdzania Delivery Guard, powiązanie z przeglądem, niezawodność pierwszej próby, potwierdzanie zaleceń i eksperymentalne integracje pozostają osobnymi obszarami prac; to wydanie nie twierdzi, że je naprawiono.

## [0.2.1-win.1] - 2026-12-30

- Przeniesiono na bazę Microsoft FreeHand 0.2.1 Preview. Freehand DG zachowuje osobny katalog danych Windows, natywne menu, kanał aktualizacji, dziewięć języków i dotychczasowe limity Delivery Guard.
- Do dotychczasowych dziewięciu języków dodano koreański, brazylijski portugalski, polski i niderlandzki. Interfejs, natywne menu i okna dialogowe Windows, etykiety dostępności, podręczniki, historia wersji i odręczne hasła powitalne obsługują teraz trzynaście języków. Selektor zawsze wyświetla nazwę języka w jego własnym brzmieniu, a następnie nazwę angielską.
- Cofanie i przewijanie z przywracaniem plików chronią wcześniej istniejące ignorowane pliki, gdy zmieniają się reguły ignorowania Git lub gałęzie. Domyślny widok Zmiany nie ujawnia ich zawartości. Historyczne punkty kontrolne bez wystarczających dowodów zachowują niejednoznaczne pliki lub odmawiają przywrócenia; brak zapisu końca tury powoduje odmowę. Przed przywróceniem wykonaj kopię zapasową plików i sprawdź proponowane zmiany.
- Jeśli wymagane punkty kontrolne lub zapisane treści są niedostępne, przywracanie plików jest odrzucane przed zmianą plików lub historii rozmowy. Punkty kontrolne mogą zależeć od obiektów Git w projekcie, które mogą zniknąć podczas czyszczenia repozytorium; nie zastępują kopii zapasowej.
- Zapis obszaru roboczego, który wykrywa niespójny stan Git lub wykaz plików, pozostaje niezweryfikowany. Niekompletnych, nieaktualnych lub rozbieżnych dowodów przeglądu nadal nie można zatwierdzić. To wydanie bezpieczeństwa nie obiecuje wyższego odsetka zatwierdzeń za pierwszym razem ani niezależnego uwierzytelnienia tożsamości operatora.
- W systemie Windows oczekiwanie na punkt kontrolny jest ograniczone do dziesięciu sekund. Zakończone punkty kontrolne prawidłowo wykorzystane podczas udanego przywracania nie blokują już kolejnego poprawnego cofnięcia. Jeśli nie można zakończyć zapisu historii przywracania, kolejne przywracanie plików zostaje odrzucone; pliki lub historia rozmowy mogły już ulec zmianie. Sprawdź obszar roboczy i historię przed kolejnym cofnięciem; nie powtarzaj przywracania.
- Push zwykle kieruje zmiany do gałęzi o nazwie bieżącej gałęzi w wybranym repozytorium zdalnym, nawet jeśli śledzi ona gałąź o innej nazwie. Jawne ustawienia upstream lub tracking są respektowane. Potwierdzenia push i pull request pokazują dokładny cel, a Pull pokazuje śledzoną gałąź.

## [0.2.0-win.2] - 2026-12-28

- Dodano francuski, niemiecki, włoski, japoński, rosyjski i hiszpański obok angielskiego, hebrajskiego i chińskiego uproszczonego. Wybierz język w Ustawieniach → Wygląd. Hebrajski zachowuje układ od prawej do lewej, a pozostałe języki używają układu od lewej do prawej. Selektor zawsze wyświetla rodzimą nazwę języka i jego nazwę angielską, niezależnie od aktywnego języka.
- Zlokalizowano interfejs aplikacji, menu Windows, zasobnik systemowy, okna dialogowe, aktualizator i komunikaty Delivery Guard we wszystkich dziewięciu językach, w tym komunikaty dynamiczne z licznikami i nazwami plików. Polecenia, dane projektu, identyfikatory i odciski dowodów pozostają bez zmian; wybór języka nie zmienia modelu ani nie zatwierdza pracy.
- Hasło powitalne wykorzystuje grafikę SVG o charakterze odręcznym lub kaligraficznym, dopasowaną do pisma i treści witryny we wszystkich dziewięciu językach i czterech motywach. Grafika jest dołączona lokalnie i nie wymaga instalowania czcionek ani ich pobierania z sieci.
- Zawiera kompletne zlokalizowane instrukcje oraz historię wydań w sekcji Co nowego we wszystkich dziewięciu językach. Pomoc → Instrukcja Freehand DG (F1) otwiera przewodnik w wybranym języku; jeśli go brakuje, aplikacja wskazuje angielską wersję zastępczą, zamiast udawać, że istnieje tłumaczenie. Zlokalizowane dzienniki zmian Markdown uzupełniają kanoniczny dziennik angielski.
- Nadal bazuje na Microsoft FreeHand v0.2.0 Preview. Wymagany jest Git for Windows; niezależny katalog danych Freehand DG (%USERPROFILE%\.freehand-dg), tożsamość aplikacji, produkcyjny aktualizator i zasady Delivery Guard 0.3.0 pozostają bez zmian. Delivery Guard jest opcjonalny i domyślnie wyłączony. Instalator pozostaje niepodpisany do czasu walidacji i uruchomienia Azure Artifact Signing.
- Nowe instalacje dla użytkownika korzystają z %LOCALAPPDATA%\Programs\freehand-dg, oddzielnie od Microsoft FreeHand. Instalator zachowuje prawidłowe dedykowane ścieżki aktualizacji, odmawia instalacji w zajętych lub mieszanych lokalizacjach oraz przy aktywnych procesach DG, i może zastąpić zweryfikowaną brakującą rejestrację win.1 bez usuwania żadnego profilu danych.
- Wstążkowe F z tarczą powiększono do wysokości oryginalnego F FreeHand na pasku bocznym, ekranie powitalnym i animacji uruchamiania, zachowując płynne przejście.
- Wzmocniono oznaczenie autorstwa ADADP AI LTD za oryginalny Delivery Guard, ulepszenia dla Windows, lokalizację i dokumentację. Dystrybucje źródłowe i zainstalowane zachowują informacje licencyjne MIT Microsoft i ADADP; zalecane widoczne uznanie autorstwa jest dobrowolne. Warunki licencji MIT i prawa osób trzecich pozostają bez zmian.

## [0.2.0-win.1] - 2026-12-27

Oparte na [Microsoft FreeHand v0.2.0 Preview](https://github.com/microsoft/FreeHand/blob/v0.2.0/CHANGELOG.md).

- Ważne przy aktualizacji: Freehand DG 0.2.0-win.1 używa katalogu `%USERPROFILE%\.freehand-dg`, oddzielnego od `%USERPROFILE%\.freehand` w Microsoft FreeHand. Aktualizacja ze starszych wydań DG uruchamia świeży profil danych, o ile nowy katalog domowy jeszcze nie istnieje. Stare rozmowy, wersje robocze, umiejętności (skills), ustawienia i dane logowania nie są przenoszone ani usuwane. Do nieistniejącego domyślnego katalogu DG przenoszone są wyłącznie zapisany język i motyw aplikacji desktopowej; istniejące ustawienia nowego katalogu ani jawnie nadpisane profile nie są nadpisywane. Pusta lista rozmów nie oznacza utraty danych. Zachowaj stary folder i kopię zapasową. Jawna zmienna `FREEHAND_HOME` nadpisuje wartość domyślną; nie wskazuj obu edycji na ten sam folder danych. Przed aktualizacją wyeksportuj oddzielnie rozmowy do HTML oraz zapieczętowane raporty dowodów w celach archiwalnych i wykonaj kopię zapasową starego profilu. Automatyczny import nie istnieje. Instrukcje bezpiecznego cofnięcia znajdziesz w podręczniku.
- Oparte na Microsoft FreeHand v0.2.0 Preview. Zachowuje niezależną tożsamość desktopową DG, mechanizm aktualizacji, interfejs angielski i hebrajski oraz cztery motywy. Git for Windows pozostaje wymagany; terminal korzysta z natywnego ConPTY z upstream zamiast pywinpty.
- Delivery Guard 0.3.0 pozostaje opcjonalny i domyślnie wyłączony, oferując ograniczony Review, deterministyczne inline Work/Verify oraz lokalne dowody. Persistent reasoning nie jest obsługiwane w ograniczonym Review. Płatne odświeżanie pamięci podręcznej Anthropic pozostaje domyślnie wyłączone i jest wykluczone z Delivery Guard.
- Ujednolica wykrywanie rozmów w Windows, Changes i Undo w obszarze roboczym, Git, załączniki, gotowość ekranu powitalnego, lokalizację, narzędzia pomocnicze desktopu oraz poprawki bezpieczeństwa z upstream. Poprawia dwie zawsze prawdziwe asercje w testach dowodów. Hebrajska grafika powitalna używa kroju Gveret Levin z napisem AI w kolejności od lewej do prawej.
- Niepodpisany cyfrowo do czasu zatwierdzenia i uruchomienia Azure Artifact Signing. OffScript pozostaje osobnym pilotażem; szersza lokalizacja stanowi odrębny strumień prac.

## [0.1.6-win.4] - 2026-12-24

Oparte na Microsoft FreeHand v0.1.6.

- Strona powitalna nowej rozmowy wyświetla dwuwierszowe hasło "Give your AI agents a free hand." / "Keep the final say." w dotychczasowym gradientowym liternictwie. W języku hebrajskim wyświetla "תנו לסוכני ה־AI שלכם יד חופשית." / "המילה האחרונה היא שלכם.", a zmiana języka przełącza napis.
- Plik instalatora Windows nazywa się teraz `Freehand-DG-Windows-<version>-x64-Setup.exe` wraz z odpowiadającym plikiem `.blockmap`. Mechanizm aktualizacji z 0.1.6-win.3 akceptuje zarówno tę nazwę, jak i wcześniejszą `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`. Aktualizacja do 0.1.6-win.4: wersja 0.1.6-win.3 aktualizuje się automatycznie do 0.1.6-win.4. Wersje 0.1.6-win.2 i starsze nie potrafią zaktualizować się automatycznie po zmianie nazwy pliku Setup: uruchom ręcznie `Freehand-DG-Windows-0.1.6-win.4-x64-Setup.exe` (aktualizacja w miejscu zachowuje istniejący folder instalacji i ustawienia) albo zaktualizuj najpierw do 0.1.6-win.3, a następnie pozwól na automatyczną aktualizację. Kompilacja Windows testuje obie ręczne aktualizacje w miejscu — z 0.1.6-win.3 do 0.1.6-win.4 oraz z 0.1.6-win.2 do 0.1.6-win.4 — z przygotowaną przed instalacją wersją roboczą i preferencjami desktopowymi sprawdzanymi po aktualizacji. Identyfikator aplikacji, foldery profili, nazwy pliku wykonywalnego i dezinstalatora, folder instalacji oraz wydawca (Publisher) pozostają bez zmian.
- Delivery Guard dodaje opcjonalne, jawnie wywoływane polecenia dowodowe (`/adadp-delivery-guard DG/1 evidence=...`). Działają lokalnie i deterministycznie, nigdy nie wywołują modelu i pozostawiają akceptację w stanie HOLD.
- `evidence=seal` zapisuje odciski SHA-256 wymagania, przeglądanej rewizji (commitu Git, zmian drzewa roboczego i wskazanych plików), zakresu oraz wykluczeń. Z parametrem `"review": "<run>"` wiąże się z potwierdzeniem przeglądu Delivery Guard i zapisuje ID tego potwierdzenia, dokładne dane wejściowe przeglądu oraz wynik przeglądu hosta (dowód powiązany z przeglądem). Bez potwierdzenia przeglądu jest to samodzielne przechwycenie stanu, a jego wynik hosta to `CAPTURED`, nigdy `FINISHED`. Wynik hosta i decyzja człowieka zapisywane są osobno; `evidence=approve` zapisuje Twoją decyzję i odmawia zatwierdzenia nieaktualnych dowodów.
- `evidence=status` oraz późniejsze potwierdzenia dowodów oznaczają dowody jako nieaktualne (stale), gdy commit, zmiany drzewa roboczego, przeglądany plik lub wymaganie różnią się od zapieczętowanego stanu.
- `evidence=export` zapisuje **lokalny raport gotowy pod PR** (Markdown) powiązany z zapieczętowanym commitem, oznaczony dla pull requestu po podaniu jego numeru. Nie jest to integracja z GitHub PR Artifacts: nic nie jest przesyłane ani zapisywane na GitHubie. Usuwanie sekretów i ścieżek lokalnych działa w trybie best-effort, więc przed udostępnieniem obejrzyj podgląd raportu (`{"preview": true}` lub **Export...** w panelu) i sprawdź jego treść.
- `evidence=checkwash` uruchamia opcjonalne **lokalne kontrole integralności testów (eksperymentalne)**: pominięte testy, tautologiczne lub zawsze prawdziwe asercje, usunięte lub osłabione asercje, zmienione wartości oczekiwane w asercjach (np. zmiana `0042` na `42`) oraz testy bez asercji. Wyniki to `NO_FINDINGS`, `FINDINGS`, `NOT_RUN` lub `INCOMPLETE`; brak znalezisk nie dowodzi poprawności testów, a rzeczywista integracja z CheckWash nie została jeszcze oceniona.
- `evidence=offscript` dołącza opcjonalny zapis OffScript dostarczony przez operatora wraz z jego sumą SHA-256, powiązaniem z commitem i wynikiem zaliczenia/niepowodzenia oraz oznacza go jako nieaktualny, gdy dotyczy innego commitu. Jest to opcjonalny zapis dostarczony przez operatora; pochodzenie nie jest niezależnie weryfikowane. Sam OffScript nie jest uruchamiany; adapter odłożono do win.5. Nie dołączono żadnego zewnętrznego korpusu.
- Host obserwuje stan obszaru roboczego (Git `HEAD`, skrót zmian drzewa roboczego oraz skrót plików projektu) w okolicach rozpoczęcia przeglądu Delivery Guard i ponownie po jego zakończeniu. Przechwytywanie to działa w tle, poza limitem czasu Delivery Guard: nigdy nie opóźnia uruchomienia licznika czasu, anulowania przeglądu ani wyświetlenia potwierdzenia przekroczenia czasu. Jest to stan obszaru roboczego zaobserwowany przez hosta, oddzielony od faktycznie przeglądanego tekstu (dokładnego wejścia przekazanego modelowi, zapisanego na potwierdzeniu przeglądu). Gdy `evidence=seal` wiąże się z tym potwierdzeniem, porównuje stan projektu w chwili pieczętowania z migawką z czasu przeglądu. Jeśli projekt zmienił się między przeglądem a pieczętowaniem (np. przeglądano rewizję A, a przed pieczętowaniem plik zmieniono na B), pieczęć otrzymuje oznaczenie **rozbieżna z przeglądem (diverged from the review)**: pozostaje nieaktualna, nie jest pokazywana jako bieżąca dla tego przeglądu i nie może zostać zatwierdzona jako jego ukończony przegląd. Jeśli stan obszaru roboczego zaobserwowany przez hosta na początku lub na końcu przeglądu brakuje, jest niedostępny albo nie zakończył się w chwili pieczętowania dowodów, powiązanie jest niezweryfikowane, a dowody niekompletne. Przechwycenie z początku przeglądu liczy się jako stan z czasu przeglądu tylko wtedy, gdy zakończyło się przed wysłaniem przeglądu do modelu: host rejestruje moment przechwycenia względem wysyłki i zakończenia, więc przechwycenie ukończone później (np. po zakończeniu przeglądu) jest opóźnioną obserwacją, nigdy zweryfikowanym stanem z czasu przeglądu, przez co powiązanie jest niezweryfikowane, a zatwierdzenie jako ukończonego przeglądu tej rewizji zostaje odrzucone. Dokładny wysłany tekst pozostaje powiązany niezależnie. Panel i raport rozdzielają **tekst faktycznie przeglądany** (przekazany modelowi), **stan obszaru roboczego zaobserwowany przez hosta** wokół przeglądu oraz **stan projektu w chwili pieczętowania** (przechwycony później podczas pieczętowania dowodów).
- Polityka zatwierdzania (fail closed): zatwierdzenie jest odrzucane, dopóki pieczęć jest nieaktualna, rozbieżna z przeglądem lub niekompletna, a także dopóki ostatnio zapisana kontrola doradcza (lokalne kontrole integralności testów) jest niekompletna — aż do ponownego jej uruchomienia z kompletnym wynikiem. Kontrola doradcza, która nigdy nie była uruchamiana, nie blokuje zatwierdzenia. Niekompletna kontrola doradcza pozostaje oznaczona jako niekompletna mimo odświeżania statusu. Zatwierdzenie jest zawsze decyzją człowieka.
- Zapisanie raportu wymaga `expected_digest` — sumy SHA-256 podglądanego raportu. Jeśli dowody zmieniły się od czasu podglądu, zapis zostaje odrzucony, nic nie jest zapisywane i raport trzeba ponownie podejrzeć; zapisany plik zawiera dokładnie podglądane bajty.
- **View evidence** na potwierdzeniu otwiera pieczęć tego potwierdzenia; na potwierdzeniu przeglądu otwiera najnowszą pieczęć powiązaną z tym przeglądem. Każde żądanie i potwierdzenie panelu jest przypisane do swojej rozmowy i wybranej pieczęci lub przeglądu, więc opóźniona odpowiedź lub potwierdzenie po przełączeniu rozmowy, pieczęci lub przeglądu nigdy nie pokaże ani nie zmieni dowodów innej rozmowy lub wyboru. Na potwierdzeniu przeglądu niemającym jeszcze pieczęci **View evidence** wyświetla **No seal for this review** i wstępnie wybiera ten przegląd w formularzu pieczętowania, zamiast pokazywać późniejszą niepowiązaną pieczęć. Przed pierwszą pieczęcią panel wymienia potwierdzenia przeglądów, do których pierwsza pieczęć może się przywiązać.
- Dowody działają w trybie bezpiecznego błędu (fail closed): nieudany odczyt Git albo brakujący, nieczytelny lub niebędący UTF-8 plik testowy zapisywany jest jako **niekompletny (incomplete)** zamiast pustego diffu lub pominiętego pliku, a niekompletnych dowodów nie można zatwierdzić. Ocena nieaktualności wyniku integralności testów porównuje zarówno zapisany skrót drzewa roboczego, jak i commit.
- Zwijany panel **Delivery evidence** otwiera się przyciskiem **Evidence** w nagłówku rozmowy lub przez **View evidence** na potwierdzeniu Delivery Guard. Utrzymuje rozmowę widoczną obok, po angielsku i hebrajsku oraz we wszystkich czterech motywach. Pokazuje, czy dowody są aktualne, nieaktualne czy niekompletne, oddziela wynik hosta od Twojej decyzji (oczekująca, zatwierdzona lub odrzucona), grupuje odciski i zakres w **Fingerprints & scope details** oraz udostępnia kontrole doradcze, **Check current state**, **New seal...**, **Record approval...**, **Reject...** i **Export...**. Zwykły czat i wpisywane polecenia dowodowe działają jak dotąd; zatwierdzenie jest zawsze decyzją człowieka.

## [0.1.6-win.3] - 2026-12-24

Oparte na Microsoft FreeHand v0.1.6.

- Instalator wyświetla teraz grafikę Freehand DG Ribbon: strony powitalna i końcowa używają paska bocznego Freehand DG, pozostałe strony kreatora mają nagłówek Freehand DG, a programy Setup i dezinstalator noszą ikonę Ribbon. Tytuły kreatora, strony i wyświetlana nazwa zainstalowanego programu brzmią Freehand DG.
- Nowa instalacja dla bieżącego użytkownika domyślnie trafia teraz do `%LOCALAPPDATA%\Programs\Adadp\Freehand-DG`. Istniejąca instalacja zachowuje zapisany folder (np. `%LOCALAPPDATA%\Programs\Freehand (Unofficial Windows)` z 0.1.6-win.2) i aktualizuje się w miejscu.
- Identyfikator aplikacji, foldery profili, nazwa pliku wykonywalnego, nazwa dezinstalatora, nazwa pliku Setup oraz kanał aktualizacji pozostają bez zmian, dzięki czemu istniejąca instalacja zachowuje dane i skróty.
- Mechanizm aktualizacji akceptuje instalator pod obiema nazwami: opublikowaną `Freehand-Unofficial-Windows-<version>-x64-Setup.exe` oraz `Freehand-DG-Windows-<version>-x64-Setup.exe`, a każdą inną nazwę odrzuca. To wydanie nadal publikuje dotychczasową nazwę.
- Delivery Guard Review akceptuje zapisane, odnawialne logowanie ChatGPT w podglądzie offline zgodnie z Ustawieniami. Jawne Send odnawia wygasły lub brakujący token dostępu; w razie niepowodzenia odnowienia przegląd zatrzymuje się ze statusem HOLD i prosi o ponowną próbę lub ponowne logowanie.
- Przegląd zachowuje połączenie i konto pokazane w podglądzie. Wylogowanie, zmiana konta lub zmiana ustawień połączenia między podglądem a Send zatrzymuje przegląd ze statusem HOLD zamiast przełączać się na inne poświadczenia.
- Zmiany logowania ChatGPT i odnowienia tokenów ze zwykłego czatu oraz z Delivery Guard są serializowane, dzięki czemu odnowienie nigdy nie przywraca wylogowanego konta ani nie zużywa tego samego refresh tokenu dwukrotnie.
- Instalator Windows pozostaje niepodpisany do czasu zatwierdzenia i zweryfikowania Microsoft Azure Artifact Signing.

## [0.1.6-win.2] - 2026-12-22

Oparte na Microsoft FreeHand v0.1.6. Freehand DG jest niezależnie utrzymywaną edycją dla systemu Windows.

- Repozytorium i produkcyjny mechanizm aktualizacji przenoszą się do `adadp/freehand-dg`. Identyfikator instalacji, ścieżki profili i nazewnictwo zasobów Setup pozostają bez zmian dla aktualizacji.
- Nowe instalacje oferują opcjonalną, domyślnie odznaczoną akcję instalacji Git for Windows. Git i Git Bash są wymagane; aktualizacje i ciche instalacje nigdy nie inicjują pobierania Gita.
- Podręczniki po angielsku i hebrajsku wyjaśniają zalecane ustawienia Git Setup.
- Przywraca oryginalny napis Microsoft FreeHand i animację pociągnięcia piórem z przejściem w grafikę Ribbon i logotyp Freehand DG.
- Wpisanie polecenia ukośnikowego Delivery Guard otwiera pomoc polecenia bez wysyłania; nową rozmowę można nazwać i zapisać przed wysłaniem.
- Tarcza Delivery Guard otwiera się na trybie Probe bez inferencji. Pole tworzenia pokazuje rzeczywistą ścieżkę oraz jawny podgląd tego, co zostanie wysłane.
- Ustrukturyzowane potwierdzenia hosta i jawna akcja Review selected diff odróżniają lokalne dowody od odpowiedzi modelu.
- Git zachowuje wybrane pliki po odświeżeniu; Changes punktów kontrolnych są odróżniane od zmian Git, w tym dla stanów niedostępnych i pustych.
- Czytelniejsze etykiety kopiowania i przenoszenia przy zachowaniu dotychczasowej semantyki projektów i plików.
- Freehand DG otrzymuje nową ikonę Ribbon i tożsamość wizualną, zachowuje istniejący identyfikator instalacji oraz migruje kwalifikujące się zarządzane skróty bez nadpisywania niepowiązanych odnośników.

## [0.1.6-win.1] - 2026-12-20

Oparte na [Microsoft FreeHand v0.1.6](https://github.com/microsoft/FreeHand/releases/tag/v0.1.6). Jest to nieoficjalny port dla systemu Windows; oddzielne wydanie v0.1.5-win.9 nie zostało opublikowane.

- Zachowuje wzmocnienia bezpieczeństwa z upstream v0.1.6 w zakresie poświadczeń, przekierowań, Gita i zależności przy jednoczesnym zachowaniu izolacji migawek w Windows.
- Delivery Guard 0.3.0 pozostaje domyślnie wyłączony, z jawnym Probe, ograniczonym Review oraz deterministycznym inline Work i Verify.
- Płatne odświeżanie pamięci podręcznej Anthropic jest domyślnie wyłączone w Windows. Zwykłe sesje mogą je włączyć w konfiguracji; chronione tury nigdy z niego nie korzystają.
- Changes, przywracanie pojedynczego pliku (Revert) oraz Undo zachowują aktywną rozmowę i odróżniają błędy odświeżania od pustej listy.
- Gotowość połączenia i odświeżanie w tle zachowują oczekującą nawigację projektu; Wygląd aktualizuje się przy przełączaniu między angielskim a hebrajskim.
- Zawiera menu kontekstowe Windows, spójne cienkie paski przewijania oraz zaktualizowane przewodniki po angielsku i hebrajsku.

### Naprawiono
- **Aktualizacja oprogramowania.** Panel opisu zmian korzysta ze wspólnego cienkiego paska przewijania odsuniętego od zaokrąglonej krawędzi karty i zachowuje pozycję przewijania podczas pobierania.
- Tarcza Delivery Guard obok Załącz otwiera panel z przykładami, limitami oraz bezpiecznym dla wersji roboczej Kopiuj lub Wstaw. Nigdy nie wysyła wiadomości.
- Poprawiono położenie potwierdzeń Guard na stronach historii oraz odbite kontrolki obrazów i Git w języku hebrajskim.
- Otwórz folder roboczy (Open working folder) pokazuje folder roboczy bieżącej rozmowy w Eksploratorze plików Windows.
- Rozmowy, które nazwiesz lub przypniesz, pozostają w historii i można je wyszukać bez wysyłania wiadomości. Dotyczy to także wcześniej zapisanych nazw.
- Git Changes wyświetla nieśledzony tekst bezpośrednio w widoku i zachowuje ostatni wybór pliku oraz diffu.
- Zapisz kopię (Save a Copy), Kopiuj projekt (Copy) i potwierdzone Przenieś (Move) obsługują bezwzględne ścieżki dysków Windows, w tym ze spacjami i znakami hebrajskimi.

## [0.1.5-win.8] - 2026-12-15

Nadal oparte na FreeHand v0.1.5. To wydanie poprawia stylizację i układ pasków przewijania.

### Naprawiono
- **Paski przewijania.** Cienkie paski przewijania bez strzałek renderują się teraz w całej aplikacji i jej własnych oknach, a nie tylko w Ustawieniach. Motywy wysokiego kontrastu Windows zachowują systemowe paski przewijania.
- **Co nowego (What's new).** Pasek przewijania szczegółów przylega do krawędzi okna, z większym odstępem między listą wydań a jej paskiem przewijania.

## [0.1.5-win.7] - 2026-12-15

Nadal oparte na FreeHand v0.1.5. Niewielkie wydanie porządkujące: repozytorium znajduje się teraz w organizacji `adadp`, okno Co nowego otwierane przez aktualizację to pełne okno, a paski przewijania wyglądają jednakowo w całym programie.

### Zmieniono
- **Nowy dom.** Repozytorium przeniesiono z `saharben/freehand-windows` do [`adadp/freehand-windows`](https://github.com/adadp/freehand-windows). README, podręczniki, O programie, komunikat instalatora i adres aktualizacji wskazują nowe miejsce; zainstalowane kopie nadal znajdują aktualizacje, ponieważ GitHub przekierowuje stary adres, a identyfikator aplikacji (`io.github.saharben.freehand-windows`) celowo pozostał bez zmian, więc Windows traktuje aktualizację jako tę samą aplikację.
- **Co nowego po aktualizacji.** Jest to teraz to samo okno co **Pomoc → Co nowego**: wszystkie wydania na liście po lewej, zaznaczone najnowsze, ten sam wygląd. Wcześniej wyświetlało wyłącznie wydania od poprzedniej wersji i bez listy.
- **Paski przewijania.** Każdy pasek przewijania w aplikacji i jej oknach (Co nowego, podręcznik, O programie, okno aktualizacji) ma teraz cienki, dyskretny styl z nawigacji Ustawień, bez przycisków strzałek, we wszystkich motywach.
- Testy: testy okien O programie, podręcznika, aktualizacji, języka i Co nowego podążają za nowym właścicielem i ujednoliconym oknem.

## [0.1.5-win.6] - 2026-12-12

Nadal oparte na FreeHand v0.1.5. Wydanie wzmacniające bezpieczeństwo: zaostrza obsługę niezaufanych danych wejściowych we Freehand oraz poprawia dokumentację bezpieczeństwa i aktualizacji. Nie dodaje nowych funkcji.

### Bezpieczeństwo
- **Serwery MCP (zdalne).** Zdalny serwer MCP nie może już przekazać Twoich poświadczeń pod inny adres. Jego adres komunikatów oraz wszelkie przekierowania muszą pozostać w obrębie skonfigurowanego pochodzenia (schemat, host i port), adresy z osadzonymi nazwami użytkownika lub hasłami są odrzucane, a połączenia z poświadczeniami wymagają HTTPS (zwykły HTTP jest akceptowany wyłącznie dla adresów lokalnych, takich jak `localhost`). Dotyczy to zarówno transportu streamable HTTP, jak i starszego SSE. Komunikaty błędów i log instalacji nie powtarzają już adresów, nagłówków ani wartości sekretów.
- **Dodanie serwera MCP pyta raz i dokładnie tego przestrzega.** Instalowane jest dokładnie to, co pokazano na ekranie potwierdzenia: jeśli szczegóły zmienią się po przeglądzie, instalacja zostaje odrzucona i weryfikujesz je ponownie. Używany jest wpis rejestru w dokładnie pokazanej wersji.
- **Archiwa umiejętności.** Import umiejętności jest bardziej rygorystyczny: nazwy traktowane specjalnie przez Windows (zarezerwowane nazwy urządzeń, końcowe kropki lub spacje, alternatywne strumienie danych, krótkie nazwy `~1`, `.git`), wpisy różniące się jedynie wielkością liter lub postacią Unicode, konflikty nazw plików i folderów, dowiązania i wpisy specjalne oraz zainstalowany folder umiejętności będący dowiązaniem lub punktem ponownej analizy są odrzucane przed rozpakowaniem. Podgląd wygasa, a w razie niepowodzenia zastąpienia zachowywana jest dotychczasowa umiejętność.
- **Sekrety w Windows.** Sekrety pozostają w Menedżerze poświadczeń Windows. Magazyn w pliku tekstowym na Windows działa teraz wyłącznie wtedy, gdy test jawnie o to poprosi (`FREEHAND_SECRET_STORE=file` wraz z `FREEHAND_TEST_FILE_SECRETS=1`); w przeciwnym razie Freehand o tym informuje, wskazuje sposób przełączenia i nigdy nie zmienia ani nie usuwa istniejącego `secrets.json`.
- **Aktualizacje.** Metadane aktualizacji muszą opisywać dokładnie jeden instalator o oczekiwanej nazwie, prawidłowym rozmiarze i sumie SHA-512; nic innego nie jest oferowane. Jeśli późniejsze sprawdzenie nie powiedzie się, wcześniej zaoferowanej aktualizacji nie można już pobrać z niezweryfikowanych danych.

### Zmieniono
- **Kontrole wydań.** Kompilacja odrzuca `latest.yml` lub `SHA256SUMS.txt` niezgodne z dokładnie tym, co publikujemy, a wydanie produkcyjne może być uruchomione wyłącznie z domyślnej gałęzi (codzienny obserwator upstream nadal działa).
- **Dokumentacja.** README, podręczniki (angielski i hebrajski), SECURITY.md i komunikat instalatora jasno stwierdzają, że instalatory nie są jeszcze podpisane cyfrowo, polecenia agenta działają z uprawnieniami konta bez piaskownicy, jak działają automatyczne aktualizacje i jak prywatnie zgłosić podatność.
- Testy: testy jednostkowe pochodzenia, przekierowań, HTTPS i ukrywania sekretów zdalnego MCP, weryfikacji migawki potwierdzenia MCP, ścieżek, nazw urządzeń, konfliktów i wygasania archiwów umiejętności, ochrony magazynu sekretów Windows oraz walidacji metadanych aktualizacji.

## [0.1.5-win.5] - 2026-12-12

Nadal oparte na FreeHand v0.1.5. Jedna niewielka zmiana w aplikacji (sprawdzanie aktualizacji działa teraz co godzinę), a poza tym wydanie zaplecza dotyczące sposobu przygotowywania, sprawdzania i publikowania kompilacji Windows.

### Zmieniono
- **Aktualizacje są sprawdzane co godzinę, gdy Freehand jest otwarty** (wcześniej co cztery godziny), dzięki czemu nowa wersja pojawia się bez restartowania aplikacji. Pierwsze ciche sprawdzenie nadal następuje 15 sekund po starcie, a wybudzenie komputera ze snu również wyzwala sprawdzenie, jeśli poprzednie było sprzed godziny. Sprawdzanie respektuje przełącznik **automatycznego sprawdzania**, nigdy nie nakłada się na inne sprawdzenie ani pobieranie, zatrzymuje się po pobraniu oczekującej aktualizacji (powiadomienie **Uruchom ponownie, aby zaktualizować** pojawia się raz, nie wielokrotnie), milczy w trybie offline i ponawia próbę o kolejnej godzinie, a timery nie blokują zamknięcia aplikacji. Już zaoferowana aktualizacja (przy wyłączonym automatycznym pobieraniu) pozostaje na ekranie przez kolejne kontrole. Interwał jest stałą w `overlay/desktop/windows/updater.js` (`EVERY_MS`) nadpisywaną przez testy.
- **Przygotowanie źródeł.** Pliki dodawane przez port mieszkają teraz w `overlay/`, a mniejsza pojedyncza łatka integracyjna modyfikuje pliki upstream. `scripts/prepare-source.js` nakłada oba elementy ściśle i odrzuca niebezpieczne ścieżki nakładki przed skopiowaniem czegokolwiek: ścieżki poza checkoutem, dowiązania symboliczne, `.git` i krótkie nazwy 8.3 takie jak `GIT~1`, nazwy urządzeń Windows (`CON`, `NUL`, `CONIN$`, `COM¹` i pozostałe, także ze spacjami przed rozszerzeniem) oraz nazwy różniące się jedynie wielkością liter. Poza powyższą zmianą sprawdzania aktualizacji przygotowane źródła są identyczne z poprzednią kompilacją (drzewo win.4 to `888b1e1b2cf321c2d4785a171c6393a429a54b44` dla upstream v0.1.5; tego wydania — `224c7233e83fccd2e5c8cba729d4aeeca6dc6895`).
- **Kontrole przed i w trakcie kompilacji.** Najpierw uruchamiany jest szybki preflight na Linuksie (notatki wydania, przygotowanie źródeł, kontrola składni, testy własnych skryptów). Kompilacja Windows zatrzymuje się, jeśli jej klon tagu upstream i przygotowane drzewo nie są dokładnie tym, co widział preflight.
- **Przypięte narzędzia budowania.** Obraz runnera Windows, Node.js, uv, Python i PyInstaller są przypięte do dokładnych wersji, które są wypisywane w logu.
- **Publikowanie.** Wydanie tworzone jest jako wersja robocza (draft), dla każdego przesłanego pliku sprawdzana jest nazwa, rozmiar i SHA-256 względem zbudowanych plików, i dopiero wtedy jest publikowane oraz oznaczane jako Latest. Nieudane uruchomienie raportuje to, co potwierdza GitHub zamiast zgadywać, a istniejące wydanie lub tag Git nigdy nie są nadpisywane.
- **Obserwator upstream.** Nieudane sprawdzenie wydań zatrzymuje teraz uruchomienie zamiast interpretować je jako „brak wydań”; pozostawione wydanie robocze zatrzymuje codzienne sprawdzanie i otwiera (lub aktualizuje) jedno zgłoszenie śledzące zamiast cicho zawodzić.
- Testy: godzinne sprawdzanie w `tests/desktop_update_window_windows.js` (symulowane timery: interwał, przełącznik, brak nakładania, zatrzymanie po pobraniu, ciche błędy, uśpienie), `scripts/prepare-source.test.js`, `source-identity.test.js`, `publish-release.test.js`, `report-draft-issue.test.js` (z fałszywym `gh`) oraz więcej przypadków w `next-version.test.js`.

## [0.1.5-win.4] - 2026-12-11

Nadal oparte na FreeHand v0.1.5.

### Dodano
- **Opcje uruchamiania.** **Ustawienia → Ogólne → Uruchamianie** ma dwa przełączniki, oba domyślnie wyłączone i zapamiętywane przy kolejnym uruchomieniu: **Uruchamiaj Freehand zmaksymalizowany** oraz **Uruchamiaj Freehand na pełnym ekranie**. Nie mogą działać jednocześnie: włączenie jednego wyłącza drugi, a gdy ręcznie edytowany `state.json` ma oba włączone, wygrywa pełny ekran. Okno nadal tworzone jest jako ukryte w kolorze motywu i pokazywane po narysowaniu strony — już zmaksymalizowane lub pełnoekranowe, bez mignięcia. F11 zamyka tryb pełnoekranowy.
- **Okno Co nowego (What's new)**, wzorowane na oknie Co nowego z ADADP CAB. Otwiera się samoczynnie przy pierwszym uruchomieniu po aktualizacji (chwilę po pojawieniu się okna) oraz z **Pomoc → Co nowego** (i Ustawienia → O programie → Co nowego). Zaprojektowane jak O programie i okno aktualizacji: z motywem, od prawej do lewej po hebrajsku, bez mignięcia, bez przycisku Zamknij (zamykają je Esc i pasek tytułu).
  - Dla każdego wydania od poprzedniej wersji wyświetla dwie sekcje: **zmiany oryginalnego FreeHand** (opis zmian z microsoft/FreeHand pokazywany przy pierwszym wydaniu opartym na danej wersji upstream) oraz **zmiany tej kompilacji Windows**: dodano, zmieniono, naprawiono. Z menu wyświetla wszystkie wydania. Wersje są w kolumnie obok notatek, jak w CAB.
  - Notatki znajdują się w `whatsnew/releases.json` w tym repozytorium po angielsku i hebrajsku i są kopiowane do aplikacji podczas kompilacji; `scripts/check-whatsnew.js` przerywa kompilację, jeśli plik nie pasuje do tego dziennika zmian.
  - Pole wyboru w stopce **Pokaż ponownie przy następnym uruchomieniu** jest odznaczone przy każdym otwarciu okna, jak w CAB. Zamknięcie okna w dowolny sposób oznacza notatki tej wersji jako przeczytane, więc pojawiają się raz; wcześniejsze zaznaczenie pola sprawi, że pojawią się przy kolejnym uruchomieniu.
  - Instalacja bez zapisanej poprzedniej wersji (0.1.5-win.3 jej nie zapisywała) jest traktowana jako pochodząca z 0.1.5-win.3; nowa instalacja nic nie wyświetla.

### Zmieniono
- **Lepsze zapamiętywanie położenia okna.** Zapisane położenie jest sprawdzane względem podłączonych ekranów (okno pozostawione na odłączonym ekranie otwiera się na głównym, a rozmiar większy od ekranu jest zmniejszany), a przy zamykaniu zapamiętywane jest położenie zwykłego okna, więc wyjście z maksymalizacji lub pełnego ekranu przywraca poprzednią pozycję.
- **Przewodnik Freehand** (angielski i hebrajski) obejmuje teraz ustawienia, okno i powiadomienie aktualizacji, wybór modelu, O programie, opcje uruchamiania oraz Co nowego.
- Testy: `tests/desktop_startup_windows.js` i `tests/desktop_whatsnew_windows.js` (obie opcje i ich wzajemne wykluczanie, zapisane położenie, kiedy pojawia się Co nowego i działanie pola wyboru, okno, notatki w obu językach) oraz `scripts/check-whatsnew.test.js`. Test dymny instalatora robi zrzuty obu przełączników, Co nowego po hebrajsku i angielsku oraz uruchamia aplikację zmaksymalizowaną i pełnoekranową (z zapisaną wcześniejszą wersją, aby Co nowego otworzyło się samo).

## [0.1.5-win.3] - 2026-12-11

Nadal oparte na FreeHand v0.1.5.

### Dodano
- **Aktualizacje jak w aplikacjach desktopowych.** Freehand po cichu sprawdza nowe wydania przy starcie i co cztery godziny, pobiera je w tle, a następnie wyświetla małe powiadomienie nad stopką paska bocznego: **Aktualizacja gotowa** z przyciskiem **Uruchom ponownie, aby zaktualizować**. Aktualizacja instaluje się (po cichu) po kliknięciu lub przy zamknięciu Freehand. Żadne okno komunikatu nie przerywa pracy.
  - **Ustawienia → Ogólne → Aktualizacje** zawiera dwa przełączniki, oba domyślnie włączone i zapamiętywane: **Automatycznie sprawdzaj aktualizacje** oraz **Automatycznie pobieraj aktualizacje w tle**. Przy wyłączonym pobieraniu powiadomienie pokazuje **Dostępna aktualizacja** i przycisk **Pobierz**.
  - **Okno aktualizacji.** **Pomoc → Sprawdź aktualizacje…**, **Sprawdź aktualizacje…** w zasobniku i **Sprawdź aktualizacje…** w Ustawieniach otwierają okno w stylu O programie, z motywem i po hebrajsku od prawej do lewej, bez mignięcia. Pokazuje sprawdzanie, aktualność wersji, aktualizację z wersją i opisem zmian (**Pobierz**, **Później**, **Opis zmian**), postęp pobierania, **Uruchom ponownie, aby zaktualizować** albo opis błędu z przyciskami **Spróbuj ponownie** i **Otwórz stronę pobierania**. Zastępuje systemowe okna komunikatów ze starego przepływu, w tym tryb awaryjny „zainstaluj ręcznie”.
  - Instalator uruchamia się wyłącznie, gdy lokalna usługa jest bezczynna: najpierw zostaje zatrzymana (wersje robocze są zapisywane), ponieważ instalator musi ją zastąpić. Jeśli działają zadania, **Uruchom ponownie, aby zaktualizować** informuje o tym i zachowuje aktualizację; wyjście pozostawia ją na następny raz.
  - Wydania są wyszukiwane dokładnie tak jak dotąd (wydania GitHub tego repozytorium, `latest.yml`, SHA-512 instalatora), więc 0.1.5-win.2 i starsze kompilacje otrzymują to wydanie dotychczasową ścieżką.
- Testy: `tests/desktop_update_window_windows.js` (przełączniki i wartości domyślne, harmonogram, wszystkie stany, instalacja przy restarcie lub wyjściu wyłącznie przy bezczynnej usłudze, okno aktualizacji oraz znajdowanie tego wydania przez win.2). Hebrajski test dymny fotografuje okno aktualizacji w każdym stanie po angielsku i hebrajsku, powiadomienie na stronie i przełączniki oraz sprawdza zapis wyłączenia przełącznika w `state.json`.

### Naprawiono
- **Hebrajski: wybór modelu nie miał odstępu między ikoną modelu a jego nazwą** (na liście modeli i na chipie w polu tworzenia). Ikona podlegała regule od lewej do prawej przeznaczonej dla kodu, więc margines lądował po złej stronie. Teraz odstęp działa w obu kierunkach; język angielski pozostaje bez zmian.

### Zmieniono
- **Okno O programie jest szersze (740 px) i bez przycisku Zamknij.** Każdy wiersz mieści się bez zawijania jednego lub dwóch słów (zastrzeżenie ma po jednym zdaniu w wierszu) po angielsku i hebrajsku, a wysokość okna dopasowuje się do treści. Zamyka je `Esc` oraz przycisk zamknięcia na pasku tytułu.
- Przeredagowano hebrajskie zastrzeżenie, aby dwie łacińskie nazwy nie zlewały się na przełomie wiersza.

## [0.1.5-win.2] - 2026-12-11

Nadal oparte na FreeHand v0.1.5. Wydanie poświęcone interfejsowi.

### Naprawiono
- **Przewodnik Freehand nie błyska już na biało w trybie ciemnym.** Okno podręcznika otwierało się wcześniej na biało i ciemniało po sekundzie. Teraz otwiera się ukryte, w kolorze tła motywu, otrzymuje motyw, paletę, język i kierunek w adresie, by ustawić je w `<head>` przed pierwszym malowaniem (`desktop/windows/shared/boot.js`), i pokazuje się przy `ready-to-show`. Główne okno i nowe okno O programie otwierają się tak samo, w kolorze tła motywu.

### Dodano
- **Układ od prawej do lewej w języku hebrajskim.** Po wyborze hebrajskiego cała strona jest układana od prawej do lewej (`<html dir="rtl" lang="he">`) i zmienia się natychmiast przy przełączeniu języka bez przeładowania. Język angielski pozostaje bez zmian.
  - Arkusze stylów używają właściwości logicznych (`margin-inline-start`, `inset-inline-end`, `border-inline-start`, `text-align: start`, …) zamiast lewej i prawej, dzięki czemu jeden arkusz obsługuje oba kierunki. Niewielki plik `rtl.css` dopina resztę: odbija pasek boczny i ikony kierunkowe (strzałki, wstecz, panel), przełączniki, strzałki list rozwijanych oraz wąski pasek boczny.
  - Kod, ścieżki, terminale, diffy, diagramy Mermaid, skróty klawiszowe i nazwy modeli pozostają od lewej do prawej. Wiadomości czatu i pola tekstowe podążają za własnym tekstem (`unicode-bidi: plaintext`), więc odpowiedź po angielsku nadal układa się od lewej do prawej.
  - `direction.js` ustawia język i kierunek przed pierwszym malowaniem, dzięki czemu strona nie przeskakuje.
- **Hebrajski wszędzie.** Każdy widoczny napis interfejsu webowego i powłoki desktopowej ma teraz tłumaczenie hebrajskie, w tym długie wyjaśnienia. To 60 nowych wpisów słownika (i 8 poprawionych), 102 hebrajskie wzorce dla komunikatów składanych z części (liczby, nazwy, ścieżki) oraz 32 nowe napisy powłoki desktopowej (okno O programie, błędy aktualizacji, nazwy dźwięków). Nazwy takie jak Freehand, MCP, GitHub, Git, gh, `SKILL.md` i nazwy modeli pozostają po angielsku, a ścieżki i nazwy w zdaniu hebrajskim są izolowane, by nie ulegały odwróceniu. Nowy test `tests/web_hebrew_complete.js` zgłasza błąd, jeśli jakikolwiek tekst interfejsu lub powłoki nie ma wersji hebrajskiej.
- **Dwa motywy: CAB Parchment i Omarchy (Tokyo Night)** w kolorach aplikacji ADADP CAB. Znajdują się w Ustawienia → **Wygląd** → **Motyw** (po hebrajsku: קלף CAB, Omarchy (לילה בטוקיו)) i stylizują stronę, listy rozwijane i ich opcje, Ustawienia, Przewodnik wraz z diagramami Mermaid oraz O programie. Każde okno otwiera się w kolorze tła swojego motywu.
- **O programie Freehand ma własne okno**, zaprojektowane jak Przewodnik zamiast systemowego komunikatu: wersja, wersja i commit upstream, nota o nieoficjalnej kompilacji, prawa autorskie (ADADP AI LTD) oraz linki do repozytorium, licencji i not stron trzecich. Dopasowuje się do motywu, otwiera bez mignięcia, po hebrajsku działa w RTL i zamyka się klawiszem `Esc` lub przyciskiem **Zamknij**.

### Zmieniono
- Ustawienia → **Wygląd** → **Motyw** jest listą rozwijaną (Systemowy, Jasny, Ciemny, CAB Parchment, Omarchy).
- CI: hebrajski test dymny sprawdza również, czy strona jest w RTL z kodem w LTR, czy Przewodnik otwiera się w trybie ciemnym oraz czy O programie otwiera się po hebrajsku i zamyka przez Esc i Zamknij, a także robi zrzuty Ustawień, obu nowych motywów oraz O programie po hebrajsku i angielsku. `tests/desktop_themes_windows.js` sprawdza motywy, opcje okien bez mignięcia oraz brak fizycznych left/right w arkuszach stylów.

## [0.1.5-win.1] - 2026-12-10

### Zmieniono
- **Oparte na FreeHand v0.1.5** (microsoft/FreeHand, wersja wstępna): kompaktowanie kontekstu ostatniej szansy przy wyłączonych automatycznych podsumowaniach, usuwanie sekwencji sterujących terminala z treści pokazywanych w interfejsie terminala, kopiowanie myszą w terminalu zachowujące tekst jak w zapisie, prywatne `~/.freehand` (`FREEHAND_HOME`, 0700), restart trwałych serwerów MCP po awarii ze zgłaszaniem błędów gniazd jako komunikatów, poprawka undo zmiany samej wielkości liter oraz usunięcie nieaktualnego `index.lock` w migawkach.
- Przeniesiono łatkę Windows. Dwa konflikty rozwiązane ręcznie:
  - `mcp.py`: adres brokera TCP loopback (`tcp:127.0.0.1:<port>:<secret>`) zachowano w przepisanym `_sock_call` z upstream, wraz z kontrolą limitu czasu i opakowaniem przekroczeń czasu oraz błędów gniazd jako `McpError`. Ukryte uruchamianie, wyszukiwanie `npx.cmd` oraz obsługa `${secret:}`/`${gh:token}` pozostały bez zmian; zrestartowany serwer trwały uruchamia się w ten sam ukryty sposób. (Sam trwały serwer proxy pozostaje wyłącznie dla POSIX: wymaga gniazda Unix.)
  - `snapshots.py`: nakładkę blokady (`fcntl` na POSIX, `msvcrt` na Windows) i ukryte uruchamianie `git` zachowano w nowych `_git`/`_locked`, które teraz dodatkowo czyszczą nieaktualny `index.lock` po uzyskaniu blokady.
- `~/.freehand` 0700 (#412): upstream wywołuje `os.getuid()`, którego brak na Windows, przez co każdy start kończyłby się błędem. Na Windows sprawdzenie jest pomijane (folder jest prywatny dzięki ACL).
- Hebrajski: nowy komunikat kompaktowania („Context compacted: … → ~… tokens” oraz „Context nearly full, compacted as a fallback: …”) otrzymał wzorce hebrajskie (i chińskie).

## [0.1.4-win.3] - 2026-12-09

### Naprawiono
- **ACP — dokończenie poprawek.** Uruchomienie testów ACP z upstream na Windows ujawniło trzy prawdziwe błędy (już naprawione) oraz cztery założenia w testach:
  - Klient, który przestał czytać stdout, utrzymywał agenta otwartego: blokujący zapis nie miał limitu czasu. Teraz zapis wykonuje wątek pomocniczy i po `STALL_S` rezygnuje jak na POSIX, dzięki czemu agent kończy pracę i nic nie czeka bez końca.
  - Sprawdzanie procesów w testach używało `os.kill(pid, 0)`, co na Windows kończy proces (lub zwraca WinError 87), a `$$` w Git Bash nie jest PID-em Windows. Teraz używają `tests/pidutil.py` i `/proc/$$/winpid`.
  - Testy porównywały `pwd` (ścieżkę MSYS `/c/Users/...`) ze ścieżką Windows; używają teraz `pwd -W`. Test „prompt taken first” importował `fcntl` bezpośrednio; używa teraz tej samej nakładki blokady co produkt. Broker na Windows nie ma prywatnego katalogu gniazda (nasłuchuje na 127.0.0.1 z sekretem), a sprawdzanie ścieżki znacznika używało `/` zamiast windowsowego `\`.
- CI uruchamia `test_acp.py` i `test_acp_mcp.py` z upstream jako wymagane testy na runnerze Windows.

## [0.1.4-win.2] - 2026-12-09

### Dodano
- **ACP w systemie Windows.** `freehand acp` działa: wątek demona czyta stdin (potoki Windows nie obsługują `select()`), zapisy są blokujące, a ścieżka POSIX pozostaje bez zmian. Sesyjny broker MCP (`acp_mcp.py`) korzysta z portu loopback z sekretem na sesję zamiast gniazda Unix, ponieważ Python na Windows nie ma `AF_UNIX`. Komunikat „niedostępne” z 0.1.4-win.1 został usunięty.
  - Testy: `tests/test_windows_acp.py` uruchamia `freehand acp` przez prawdziwe potoki bez okna konsoli, wykonuje initialize, nową sesję i jeden prompt; CI uruchamia też `scripts/smoke-acp.js` na zainstalowanym `freehand.exe` oraz informacyjnie `test_acp.py` i `test_acp_mcp.py` z upstream.
- **Pełniejszy język hebrajski.**
  - Menu aplikacji (File, Edit, View, Window, Help z Podręcznikiem Freehand, Sprawdź aktualizacje… i O programie Freehand), menu zasobnika, okna aktualizacji i odzyskiwania oraz okno O programie podążają za językiem strony i przebudowują się przy jego zmianie (`desktop/windows/language.js`; strona zgłasza język przez `freehandDesktop.setLanguage`).
  - 138 dodatkowych napisów interfejsu bez hebrajskiego wpisu (komunikaty, okna Git i projektu, podpowiedzi ustawień) oraz własne teksty powłoki desktopowej.
  - **Hebrajski podręcznik:** `docs/FREEHAND-MANUAL.he.md`. Przeglądarka otwiera go, gdy ustawiono hebrajski (w przeciwnym razie lub przy braku pliku — angielski) i układa od prawej do lewej wyłącznie w jego własnym oknie, zachowując bloki kodu i diagramy od lewej do prawej.
  - Okno O programie jest przetłumaczone; ponieważ jest oknem natywnym, nie ma układu od prawej do lewej.
- Podręcznik (angielski i hebrajski) oraz ten dziennik zmian opisują ACP i dodatki hebrajskie.

## [0.1.4-win.1] - 2026-12-09

### Zmieniono
- **Oparte na FreeHand v0.1.4** (microsoft/FreeHand). Zmiany z upstream: interfejs przeglądarkowy nie trzyma już tokenu w cookie (#289), sesje ACP (#228), workery MCP uruchamiane z wbudowanej CLI aplikacji desktopowej (#348), lepsza matematyka w czacie, przełączanie obrazów w podglądzie, undo i rewind zachowujące własne edycje oraz poprawki modeli.
- Przeniesiono łatkę Windows na v0.1.4: launcher MCP stdio nadal rozwiązuje `npx` i startuje ukryty, `${secret:...}` i `${gh:token}` nadal działają w argumentach, a sesyjne workery MCP (`acp_mcp.py`) startują ukryte we własnej grupie procesów i są zatrzymywane przez `taskkill /T`.
- `freehand acp` nie działało jeszcze na Windows w tym wydaniu (czekało na potok stdin przez `select()`); wyświetlało komunikat i kończyło pracę. Naprawiono w 0.1.4-win.2.
- Nowe operacje merge i odczytu blobów w undo/rewind uruchamiają `git` bez okna konsoli; test ukrytej konsoli sprawdził oba przypadki.
- Hebrajskie napisy dla nowych przycisków podglądu obrazów. Podręcznik opisuje teraz v0.1.4.

## [0.1.3-win.4] - 2026-12-09

### Dodano
- **Pomoc → Podręcznik Freehand** (`F1`) oraz **Ustawienia → Podręcznik Freehand** (po O programie): podręcznik [`docs/FREEHAND-MANUAL.md`](docs/FREEHAND-MANUAL.md) we własnym oknie.
  - Działa offline: marked, DOMPurify i Mermaid są dołączone (`vendor/manual/`, weryfikowane podczas budowania z `SHA256SUMS`, z licencjami). Nic nie jest pobierane z sieci.
  - Oczyszcza HTML, otwiera linki sieciowe w domyślnej przeglądarce, przewija linki `#` i spis treści, rysuje tabele, kod i diagramy Mermaid oraz dopasowuje się do jasnego lub ciemnego motywu aplikacji.
  - Potok Markdown bazuje na przeglądarce z `saharben/adadp-kanban-roadmap` (Copyright (c) 2026 ADADP AI LTD).
- **Hebrajski (עברית)** w Ustawienia → Wygląd → Język przez tablicę indeksowaną tekstem angielskim (`i18n-he.js`), tak jak język chiński. Bez układu od prawej do lewej, a pasek menu desktopu pozostał po angielsku.
- Testy: `tests/desktop_manual_windows.js` (pozycja menu, wpis w Ustawieniach, linki, przeglądarka offline i podręcznik wyrenderowany w Electronie ze wszystkimi diagramami) oraz `tests/web_hebrew.js` (pokrycie tablicy, nazwy zachowane po angielsku, przełączanie języka). CI: test dymny instalatora otwiera podręcznik przez Ustawienia.

## [0.1.3-win.3] - 2026-12-09

### Naprawiono
- **Ustawienia → Umiejętności → Importuj… wczytywało plik .zip jako tekst.**
  - Przyczyna: Importuj… odczytywało dowolny wybrany plik przez `file.text()` i wstawiało go do edytora „Napisz umiejętność”. Nazwa pochodziła z nazwy pliku po usunięciu jedynie `.md`, więc `.zip` pojawiał się jako śmieci `PK…` o nazwie `android-kotlin-skill.zip`.
  - Plik `.zip`, rozpoznawany po nazwie lub nagłówku `PK`, trafia teraz do instalatora umiejętności, który pokazuje podgląd przed instalacją.
  - Każdy inny plik niebędący tekstem UTF-8 jest odrzucany z komunikatem.
  - Nazwa pochodzi z front matter w SKILL.md; w przeciwnym razie tworzony jest slug z nazwy pliku bez rozszerzeń.
  - Okno wyboru oferuje wyłącznie pliki Markdown.
- Tekst pustego stanu wspomina teraz o **Zainstaluj…** dla pliku `.zip` lub repozytorium GitHub.

### Dodano
- **CI:** test dymny instalatora steruje Ustawienia → Umiejętności w zainstalowanej aplikacji przez protokół DevTools. Klika **Importuj…** i **Zainstaluj… → Wybierz .zip…**, przekazuje do okna wyboru `tests/fixtures/android-kotlin-skill.zip` i sprawdza pełną instalację umiejętności.

## [0.1.3-win.2] - 2026-12-09

### Dodano
- **Minimalizuj do zasobnika przy zamknięciu**, domyślnie włączone (Ustawienia → Ogólne):
  - Zamknięcie okna ukrywa Freehand pod ikoną w obszarze powiadomień z podpowiedzią „Freehand (Unofficial Windows)”.
  - Kliknięcie ikony przywraca okno. Jej menu zawiera Pokaż Freehand, Sprawdź aktualizacje… i Zakończ.
  - Przy pierwszym ukryciu okna jednorazowe powiadomienie informuje, że Freehand nadal działa w zasobniku.
  - Zamykają aplikację nadal: Zakończ, Plik → Zakończ, Ctrl+Q, wyłączanie Windows oraz restart i instalacja aktualizacji.
  - Ponowne uruchomienie Freehand pokazuje ukryte okno.
- **Pomoc → O programie Freehand:**
  - wersja kompilacji oraz wersja, tag i commit upstream
  - nota o nieoficjalnej kompilacji
  - link do repozytorium
  - licencja i noty stron trzecich
- **Ustawienia → GitHub:**
  - wykrywa gh i Git for Windows wraz z wersjami i instaluje je przez winget po potwierdzeniu
  - loguje przez `gh auth login --web` (wyświetla jednorazowy kod i otwiera przeglądarkę)
  - wyświetla konto i oferuje `gh auth setup-git` oraz wylogowanie
  - przełącznik dodaje serwer MCP GitHub, którego token pobierany jest każdorazowo przez `gh auth token` i nigdy nie jest zapisywany przez Freehand
- **Ustawienia → Serwery MCP → Dodaj z rejestru / repozytorium:**
  - przeszukuje oficjalny MCP Registry lub przyjmuje URL repozytorium GitHub (najpierw dopasowanie z rejestru, w przeciwnym razie wnioskowanie z plików)
  - dodaje serwery npm (`npx`), PyPI (`uvx`), OCI (`docker`) oraz zdalne (`streamable-http`, `sse`)
  - wyświetla dokładne polecenie i każde ustawienie przed uruchomieniem czegokolwiek
  - zapisuje sekrety w Menedżerze poświadczeń Windows
  - testuje połączenie z serwerem przez pobranie listy jego narzędzi
  - oferuje instalację Node.js, uv i Docker przez winget
- **Ustawienia → Umiejętności → Zainstaluj…:**
  - instaluje umiejętności z repozytorium GitHub, jego podfolderu lub pliku .zip
  - wyświetla podgląd umiejętności i sprawdza ich front matter
  - instaluje cały folder każdej umiejętności
  - odrzuca archiwa z path traversal lub dowiązaniami
- **Odwołania konfiguracji MCP:**
  - `${secret:NAME}` (Menedżer poświadczeń) i `${gh:token}` są rozwiązywane przy starcie serwera i nigdy nie trafiają do `config.json`
  - klient MCP obsługuje starszy transport HTTP+SSE (`"transport": "sse"`)
- **CI:** test dymny instalatora obserwuje dwa zwykłe uruchomienia aplikacji i kończy się błędem, jeśli pojawi się okno konsoli.

### Naprawiono
- **Przy starcie aplikacji mogło mignąć okno cmd.**
  - Program uruchamiający serwer startuje teraz całkowicie bez konsoli (`DETACHED_PROCESS`).
  - Serwer w tle ukrywa każdą przekazaną mu konsolę.
- **Wybór modelu nowej sesji wyświetlał te same modele dwukrotnie** („ChatGPT” i „OpenAI”).
  - Przyczyna: starsze połączenie OpenAI bez klucza spadało na logowanie ChatGPT.
  - Połączenie pokrywające się usługą, poświadczeniami i modelami z domyślnym nie jest już pokazywane jako osobna grupa.
- **Listy rozwijane w Ustawieniach były nieczytelne w ciemnym motywie** (jasny tekst na białej liście Windows). Ich opcje przyjmują teraz kolory motywu.
- **Usuwanie umiejętności** usuwa teraz cały jej folder (po potwierdzeniu), a nie wyłącznie `SKILL.md`.

## [0.1.3-win.1] - 2026-12-09

### Dodano
- Pierwsza natywna kompilacja Windows x64 programu FreeHand v0.1.3: CLI, serwer w tle oraz aplikacja desktopowa bez WSL, z aktualizacjami z wydań tego repozytorium.
