# Freehand DG: przegląd i podręcznik

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

Ten podręcznik składa się z czterech części: czym jest Freehand DG, co dodaje edycja dla systemu Windows, kilka zalecanych przepływów pracy oraz krótkie wskazówki dotyczące rozwiązywania problemów. Opisuje FreeHand v0.2.2 upstream oraz Freehand DG 0.2.2-win.4. Aby zmienić język podręcznika, przejdź do **Ustawienia → Wygląd → Język**, wybierz jeden z dwudziestu języków i ponownie otwórz **Pomoc → Podręcznik Freehand DG** (F1).


> Cofanie i przewijanie z przywracaniem plików chronią wcześniej istniejące ignorowane pliki, gdy zmieniają się reguły ignorowania Git lub gałęzie. Domyślny widok Zmiany nie ujawnia ich zawartości. Historyczne punkty kontrolne bez wystarczających dowodów zachowują niejednoznaczne pliki lub odmawiają przywrócenia; brak zapisu końca tury powoduje odmowę. Przed przywróceniem wykonaj kopię zapasową plików i sprawdź proponowane zmiany. Jeśli wymagane punkty kontrolne lub zapisane treści są niedostępne, przywracanie plików jest odrzucane przed zmianą plików lub historii rozmowy. Punkty kontrolne mogą zależeć od obiektów Git w projekcie, które mogą zniknąć podczas czyszczenia repozytorium; nie zastępują kopii zapasowej. W systemie Windows oczekiwanie na punkt kontrolny jest ograniczone do dziesięciu sekund. Zakończone punkty kontrolne prawidłowo wykorzystane podczas udanego przywracania nie blokują już kolejnego poprawnego cofnięcia. Jeśli nie można zakończyć zapisu historii przywracania, kolejne przywracanie plików zostaje odrzucone; pliki lub historia rozmowy mogły już ulec zmianie. Sprawdź obszar roboczy i historię przed kolejnym cofnięciem; nie powtarzaj przywracania. Push zwykle kieruje zmiany do gałęzi o nazwie bieżącej gałęzi w wybranym repozytorium zdalnym, nawet jeśli śledzi ona gałąź o innej nazwie. Jawne ustawienia upstream lub tracking są respektowane. Potwierdzenia push i pull request pokazują dokładny cel, a Pull pokazuje śledzoną gałąź. Migawki pomijają typowe częściowe pobrania i pojedyncze pliki powyżej 10 MiB. Budżet zmienionej zawartości wynosi 100 MiB na turę; mała ilość miejsca na dysku może uniemożliwić dopuszczenie punktu kontrolnego. Historia jest ograniczona do 100 punktów na sesję i wygasa po 30 dniach bez nowej zapisanej granicy. DG zachowuje dopuszczanie przez zweryfikowane uchwyty plików, ochronę ignorowanych ścieżek i przed ujawnieniem, historyczne kontrole przywracania oraz przywracanie z przygotowanej zawartości. Odrzucony lub wygasły punkt kontrolny nie jest punktem pomyślnie wykorzystanym; przy niedostatecznym pokryciu należy odmówić przywrócenia przed zmianą plików lub historii rozmowy.

## Spis treści

1. [Czym jest Freehand DG](#1-czym-jest-freehand-dg)
2. [Freehand DG dla Windows](#2-freehand-dg-dla-windows-adadpfreehand-dg)
3. [Zalecane przepływy pracy](#3-zalecane-przepływy-pracy)
4. [Rozwiązywanie problemów](#4-rozwiązywanie-problemów)

---

## 1. Czym jest Freehand DG

Logo animuje się przy otwarciu okna oraz rozpoczęciu nowej rozmowy. Jeśli w systemie Windows włączono ograniczenie animacji, zamiast tego wyświetlane jest statyczne logo. To ustawienie można sprawdzić w Ustawienia Windows → Ułatwienia dostępu → Efekty wizualne → Efekty animacji.

Freehand DG to utrzymywana przez ADADP społecznościowa kompilacja dla systemu Windows projektu FreeHand — środowiska uruchomieniowego dla agentów (agent harness) stworzonego przez Microsoft Research. Zapewnia ono zaawansowanemu modelowi krótki opis środowiska (około 200 słów), jedno narzędzie (`bash`) oraz kontrolę nad własnym kontekstem. Ty opisujesz zadanie, a model sam decyduje, jak je wykonać: jakie pliki przeczytać, jakie polecenia uruchomić i co zachować w pamięci.

Z aplikacji desktopowej DG, interfejsu przeglądarkowego i wbudowanego CLI można korzystać na trzy sposoby. Przy uruchomieniu z tym samym katalogiem danych DG współdzielą one sesje i ustawienia. Jeśli w PATH znajduje się również Microsoft FreeHand, użyj wbudowanego `freehand.exe` z DG:

- **Aplikacja desktopowa:** okno z rozmową obok paneli **Pliki (Files)**, **Zmiany (Changes)**, **Git** i **Podgląd (Preview)** oraz wysuwanego terminala.
- **Interfejs przeglądarkowy:** uruchom `freehand web`, aby otworzyć ten sam interfejs w przeglądarce pod adresem `127.0.0.1`.
- **Interfejs terminala:** uruchom `freehand` w folderze projektu. `freehand -p "task"` wykonuje pojedyncze zadanie bez interakcji.

### Jak działa rozmowa

```mermaid
flowchart TD
    U["Ty: polecenie w rozmowie"] --> C["Freehand DG dodaje kontekst: folder, system,<br/>AGENTS.md, listę umiejętności, nazwy serwerów MCP"]
    C --> M["Model"]
    M -- "uruchamia polecenie bash" --> B["Powłoka: pliki, git, testy, kompilacje"]
    B -- "freehand mcp call" --> X["Serwery MCP"]
    B -- "czyta SKILL.md" --> S["Umiejętności (Skills)"]
    X --> B
    S --> B
    B -- "wynik" --> M
    M -- "odpowiedź" --> R["Rezultat: odpowiedź, zmienione pliki, diff"]
    R --> U
```

- **Foldery i projekty.** Pasek boczny wyświetla **Projekty** — foldery, w których pracowałeś, wraz z ich sesjami. **Rozmowy** przechowują sesje bez projektu działające w folderze tworzonym przez Freehand DG w `~/.freehand-dg/workspaces/`. Przy pierwszej pracy w folderze Freehand DG pyta: *„Czy ufasz plikom w tym folderze?”*. Odpowiedź decyduje wyłącznie o tym, czy `AGENTS.md` oraz umiejętności projektu z tego folderu zostaną przekazane modelowi.
- **Modele i usługi.** Możesz zalogować się planem ChatGPT lub użyć klucza API. Obsługiwane są OpenAI, Anthropic, GitHub Copilot (eksperymentalnie), Amazon Bedrock, Azure, Google Vertex AI oraz punkty końcowe i bramy zgodne z OpenAI. Polecenie `/model` lub przycisk modelu obok przycisku wysyłania przełącza model. Zapisane połączenia obsługuje zakładka Ustawienia → **Modele**.
- **Narzędzia.** Model dysponuje jednym narzędziem — `bash` — i na jego podstawie wykonuje resztę zadań. Z serwerami MCP komunikuje się za pomocą `freehand mcp tools` i `freehand mcp call`.
- **Umiejętności (Skills).** Umiejętność to folder zawierający plik `SKILL.md`. Model widzi nazwę, opis i ścieżkę każdej umiejętności i odczytuje plik, gdy pasuje do zadania. Wpisanie `/NAME` prosi model o skorzystanie z tej umiejętności.
- **AGENTS.md.** Twój osobisty plik `~/.freehand-dg/AGENTS.md` oraz pliki `AGENTS.md` z zaufanego folderu są dołączane do pierwszej wiadomości.
- **Brak okien potwierdzania.** Freehand DG nie ma piaskownicy i nic nie pyta o zgodę przed uruchomieniem polecenia. Polecenia działają z uprawnieniami Twojego konta. Dla niezaufanego kodu odizoluj Freehand DG z zewnątrz, np. w kontenerze lub maszynie wirtualnej. Hook `pre_bash` w `config.json` może odrzucać polecenia, a cofanie (undo) przywraca pliki.

### Najważniejsze możliwości

- Strumieniowane odpowiedzi, przerywanie klawiszem **Esc** oraz wysyłanie nowej wiadomości podczas pracy modelu. Trafia ona do kolejnej tury lub koryguje bieżącą odpowiedź w modelach GPT-6 od OpenAI.
- Cofanie (Undo) i przewijanie wstecz (rewind). Przed każdą Twoją wiadomością tworzona jest migawka plików, a **Cofnij te zmiany (Undo these)** lub `/undo` przywraca je. Przywracanie wymaga dostępnego, prawidłowego punktu kontrolnego i zapisanej treści.
- Widok diffu zmian od ostatniej wiadomości z opcją **Komentarz / uwaga (Comment / feedback)** dla pliku. Komentarz trafia do Twojej wersji roboczej, a nie bezpośrednio do modelu.
- Wbudowany Git: status, diff, staging, commity, gałęzie, fetch, pull, push i pull requesty przez `gh`.
- Worktree, wbudowany terminal oraz podgląd plików i lokalnych stron.
- Sesje: wyszukiwanie, zmiana nazwy, przypinanie, archiwizacja, eksport do strony WWW i kosz z możliwością przywracania.
- Nowości w v0.1.4: ulepszone wyświetlanie matematyki w odpowiedziach, przełączanie obrazów w podglądzie, zachowywanie własnych edycji przy undo i rewind. Sesje ACP (`freehand acp`) pozwalają edytorom i innym narzędziom sterować Freehand DG z osobnymi serwerami MCP na sesję (działa w kompilacji Windows od win.2). Interfejs przeglądarkowy nie przechowuje już tokenu logowania w pliku cookie: strona usuwa go z adresu i wysyła w nagłówku (upstream #289).

### Zapisywanie rozmowy przed wysłaniem wiadomości

Kliknij tytuł nowej rozmowy, naciśnij **F2** lub wpisz `/rename`, aby nazwać ją przed wysłaniem jakiejkolwiek wiadomości. Zostanie zapisana lokalnie bez wysyłania. Jeśli w kolejce czeka utworzenie nowego Git worktree, najpierw wyczyść ten wybór przed zmianą nazwy niewysłanej rozmowy.

Nazwij lub przypnij rozmowę, a pojawi się ona w swojej sekcji na pasku bocznym, w **Wyszukiwaniu (Search)** i w **Przejdź dokądkolwiek (Go anywhere)**. Nietknięta pusta rozmowa nie trafia do historii. Zarchiwizowane rozmowy nadal można znaleźć w wyszukiwarce. Rozmowa **Bez projektu (No project)** zachowuje pierwotny folder roboczy po skopiowaniu lub przeniesieniu jej zawartości do projektu; otworzysz go przez **Pliki → Akcje folderu → Otwórz folder roboczy (Open working folder)**.

### Sekcje Ustawień

| Sekcja | Przeznaczenie |
|---|---|
| Ogólne | Zachowanie rozmów, edytor do otwierania plików, powiadomienia oraz w kompilacji Windows: minimalizacja do zasobnika przy zamknięciu, **Uruchamianie (Startup)** (start zmaksymalizowany lub pełnoekranowy) i **Aktualizacje (Updates)** (automatyczne sprawdzanie i pobieranie) |
| Wygląd | Motyw (Systemowy, Jasny, Ciemny oraz w kompilacji Windows: CAB Parchment i Omarchy), czcionka, gęstość, język (dwadzieścia języków) |
| Skróty klawiszowe | Dostosowanie skrótów do częstych akcji |
| Modele | Domyślny model, połączenia i logowania do kont |
| Kontekst | Opcjonalne automatyczne podsumowywanie długich rozmów (domyślnie wyłączone) |
| Serwery MCP | Dodawanie, testowanie i usuwanie serwerów MCP |
| Umiejętności (Skills) | Twoje umiejętności: instalacja, import, tworzenie, edycja, usuwanie |
| GitHub | Kompilacja Windows: gh, Git for Windows, logowanie do GitHub, serwer MCP GitHub |
| Zużycie | Szacunkowy koszt na podstawie zużycia tokenów |
| Obszary robocze (Workspaces) | Foldery tworzone przez Freehand DG dla rozmów bez projektu |
| Kosz | Usunięte rozmowy |
| O programie | Wersja, stan usługi oraz (w kompilacji Windows) **Co nowego (What's new)** |
| Podręcznik Freehand DG | Kompilacja Windows: otwiera ten podręcznik w osobnym oknie |

### Skróty i polecenia ukośnikowe

| Klawisz (aplikacja / przeglądarka) | Akcja |
|---|---|
| `Ctrl+N` | Nowa sesja |
| `Ctrl+O` (aplikacja) | Otwórz folder |
| `Ctrl+K` | Przejdź dokądkolwiek / wyszukaj sesje |
| `Ctrl+B` | Pokaż lub ukryj pasek boczny |
| `Ctrl+,` | Ustawienia |
| `Ctrl+F`, `Ctrl+G` | Szukaj w rozmowie, następne dopasowanie |
| `Alt+1` … `Alt+3` (aplikacja) | Panele Pliki, Git, Terminal |
| `Enter` / `Shift+Enter` / `Ctrl+Enter` | Wyślij / nowy wiersz / dodaj kolejną wiadomość do kolejki |
| `Esc` | Zatrzymaj model |

| Polecenie ukośnikowe | Akcja |
|---|---|
| `/new`, `/resume`, `/rename` | Rozpocznij, wznów lub zmień nazwę sesji |
| `/model`, `/effort` | Zmień model lub poziom wysiłku rozumowania |
| `/diff`, `/undo` | Zobacz zmiany, przywróć pliki |
| `/mcp`, `/skills` | Otwórz ustawienia Serwerów MCP lub Umiejętności |
| `/login`, `/settings`, `/help` | Zaloguj się, otwórz Ustawienia, pokaż listę poleceń |
| `/NAME` | Poproś model o użycie umiejętności NAME |

Interfejs terminala dodaje kolejne klawisze i polecenia, w tym `/init`, `/review` oraz `/export`; `?` i `/help` wyświetlają ich listę.

---


## 2. Freehand DG dla Windows (adadp/freehand-dg)

> Freehand DG to edycja projektu FreeHand firmy Microsoft dla systemu Windows, niezależnie utrzymywana przez ADADP AI LTD. ADADP nie jest powiązana z firmą Microsoft. Microsoft nie sponsoruje ani nie zatwierdza tej edycji.

Microsoft FreeHand obsługuje macOS i Linux. [Wersja zapoznawcza v0.2.0](https://github.com/microsoft/FreeHand/releases/tag/v0.2.0) zawiera również oficjalny natywny instalator Windows x64, CLI i interfejs przeglądarkowy; zobacz [przewodnik Windows](https://github.com/microsoft/FreeHand/blob/v0.2.0/docs/windows.md). Kompilacja ze źródeł jest opcjonalna.

Freehand DG 0.2.2-win.4 to niezależna edycja dla Windows oparta na upstream v0.2.2. Obie edycje natywne korzystają z Git for Windows bez WSL. DG dodaje opcjonalny Delivery Guard, weryfikowalne dowody dostarczenia i zapisy ludzkiego zatwierdzenia, interfejs w dwudziestu językach z układem od prawej do lewej dla hebrajskiego i arabskiego, dodatkowe motywy, zlokalizowane podręczniki oraz własne ulepszenia aplikacji desktopowej i mechanizmu aktualizacji Windows. Błędy specyficzne dla DG zgłaszaj w [adadp/freehand-dg](https://github.com/adadp/freehand-dg/issues), a błędy Microsoft FreeHand w projekcie upstream.

**Ważne przy aktualizacji:** Freehand DG 0.2.2-win.4 używa katalogu `%USERPROFILE%\.freehand-dg`, oddzielnego od `%USERPROFILE%\.freehand` w Microsoft FreeHand. Aktualizacja ze starszych wydań DG uruchamia świeży profil danych, o ile nowy katalog domowy jeszcze nie istnieje. Stare rozmowy, wersje robocze, umiejętności, ustawienia i dane logowania nie są przenoszone ani usuwane. Do nieistniejącego domyślnego katalogu DG przenoszone są wyłącznie zapisany język i motyw aplikacji desktopowej; istniejące ustawienia nowego katalogu ani jawnie nadpisane profile nie są nadpisywane. Pusta lista rozmów nie oznacza utraty danych. Zachowaj stary folder i kopię zapasową. Jawna zmienna `FREEHAND_HOME` nadpisuje wartość domyślną; nie wskazuj obu edycji na ten sam folder danych. Współdzielony katalog `~/.agents/skills`, Menedżer poświadczeń Windows oraz zewnętrzne poświadczenia Git/GitHub nie są izolowane przez ten katalog domowy; jawne niestandardowe profile nie wykrywają współdzielonych umiejętności.

**Przed aktualizacją z 0.1.6-win.4:** dopóki korzystasz z oryginalnej instalacji DG i jej oryginalnego profilu danych, wyeksportuj potrzebne rozmowy do HTML (wraz z podsumowaniami potwierdzeń hosta). W przypadku zapieczętowanych dowodów Delivery Guard użyj dodatkowo Evidence → Export, aby zapisać raport Markdown. Są to kopie referencyjne, a nie profile do importu ani pełne dzienniki potwierdzeń; przejrzyj je przed udostępnieniem. Zamknij obie edycje i wykonaj prywatną kopię zapasową starego folderu danych oraz preferencji desktopowych DG. Nie kopiuj `auth.json`, poświadczeń ani całego starego folderu do nowego profilu i nie wskazuj obu edycji na ten sam katalog domowy. Aby wykonać cofnięcie (rollback), zamknij DG i ponownie zainstaluj zweryfikowany starszy instalator w jego pierwotnej lokalizacji; zachowaj oba foldery danych i używaj starego folderu dopiero po upewnieniu się, że Microsoft FreeHand z niego nie korzysta. Jeśli po aktualizacji musisz sięgnąć do starych danych, zachowaj oryginał i przetestuj odzyskiwanie najpierw na osobnej kopii. Przetestowane kroki współistnienia i odzyskiwania opisano w dokumencie [kontroli współistnienia i odzyskiwania](https://github.com/adadp/freehand-dg/blob/main/docs/EDITION-ACCEPTANCE.md).

### Instalacja

1. **Wymagany jest Git for Windows.** Zainstaluj go w opcjonalnym kroku instalatora Setup lub postępuj zgodnie z sekcją [Konfiguracja Git for Windows](#konfiguracja-git-for-windows-wymagana) poniżej.
2. **Pobierz** `Freehand-DG-Windows-<version>-x64-Setup.exe` (wydania przed 0.1.6-win.4 używały nazwy `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`) oraz `SHA256SUMS.txt` z [najnowszego wydania](https://github.com/adadp/freehand-dg/releases/latest).
3. **Zweryfikuj pobrany plik:** uruchom w PowerShell `Get-FileHash .\Freehand-*-Windows-*.exe` i porównaj skrót z wierszem tego pliku w `SHA256SUMS.txt`.
4. **Uruchom instalator po weryfikacji.** Nawet instalator podpisany cyfrowo może wywołać ostrzeżenie SmartScreen. Sprawdź wydawcę, oczekiwany status podpisu i sumę kontrolną na stronie wydania GitHub. Setup oferuje instalację dla bieżącego użytkownika z wyborem folderu. W wersji 0.2.2-win.4 nowa instalacja dla użytkownika domyślnie korzysta z `%LOCALAPPDATA%\Programs\freehand-dg`. Aktualizacje zachowują prawidłowy, oddzielny folder instalacji DG. Nigdy nie wybieraj katalogu `freehand-desktop` firmy Microsoft. Jeśli Setup zgłasza instalację mieszaną lub nierozwiązaną starą rejestrację, przerwij i uzyskaj wskazówki dotyczące odzyskiwania; nie usuwaj żadnego z profili. Zakończ aktywną pracę i zamknij Freehand DG; jego usługa w tle może działać do osiągnięcia stanu bezczynności. Setup i deinstalator odmawiają działania, gdy działa własny plik wykonywalny lub backend DG, zamiast wymuszać zakończenie procesu.
5. **Uruchom Freehand DG** z menu Start po przygotowaniu Git for Windows i zaloguj się. (Aktualizacje mogą zachować istniejący zarządzany skrót, jeśli nowa nazwa jest już zajęta.)

### Konfiguracja Git for Windows (wymagana)

Freehand DG korzysta zarówno z **Git**, jak i z **Git Bash** do obsługi repozytoriów, śledzenia zmian plików i poleceń powłoki. Git for Windows jest wymagany do prawidłowego działania Freehand DG. Opcjonalne, domyślnie odznaczone pole instalacji Gita pojawia się na ostatniej stronie instalatora Setup podczas nowej instalacji, gdy Git jest nieobecny. Jeśli je zobaczysz, zakończ Setup Freehand DG, ukończ własny instalator Gita, a następnie uruchom Freehand DG z menu Start. Krok ten używa pakietu WinGet `Git.Git` z oficjalnego źródła `winget` w trybie interaktywnym, pozwalając przejrzeć każdą opcję bez automatycznych aktualizacji. WinGet jest katalogiem utrzymywanym przez Microsoft, a nie przez projekt Git for Windows. Jeśli WinGet jest niedostępny, użyj [oficjalnego pobierania Git for Windows](https://git-scm.com/download/win). Anulowanie, brak sieci lub pominięcie nie cofa instalacji Freehand DG. Zainstaluj Git przed rozpoczęciem pracy z Freehand DG. Jeśli Git jest skonfigurowany tylko częściowo, postępuj zgodnie z poniższą tabelą zamiast przeinstalowywać w ciemno.

Gdy instalator Git Setup pokaże liczne opcje, skorzystaj z poniższych zaleceń. Dokładne etykiety mogą się nieznacznie różnić zależnie od wersji instalatora; zobacz [oficjalne zestawienie opcji GUI](https://gitforwindows.org/mapping-between-git-installer-gui-settings-and-command-line-arguments.html).

| Strona Setup | Zalecany wybór | Powód |
|---|---|---|
| Lokalizacja / komponenty | Zachowaj domyślną lokalizację Git for Windows i domyślne komponenty, w tym Git Bash. Skróty, Git GUI, skojarzenia plików i Git LFS zależą od Twoich preferencji. | Działa standardowe wykrywanie; bash z WSL nie jest zamiennikiem. |
| Domyślny edytor | Nano lub Visual Studio Code / preferowany edytor, jeśli jest już zainstalowany. | Wybierz edytor wygodny do pisania komunikatów commitów; Vim nie jest wymagany. |
| Nazwa początkowej gałęzi | Nadpisz na `main`. | Dotyczy wyłącznie nowych repozytoriów; istniejące gałęzie nie ulegają zmianie. |
| PATH | **Git from the command line and also from 3rd-party software** (środkowa opcja, wymagana do niezawodnej pracy Freehand DG). | Freehand DG potrzebuje `git.exe` w PATH; unikaj globalnego zastępowania poleceń systemowych Windows narzędziami Uniksa. |
| Plik wykonywalny SSH | Wbudowany OpenSSH (Bundled OpenSSH). | Działa bez osobnej konfiguracji SSH. Istniejące zarządzane konfiguracje SSH mogą używać zewnętrznego OpenSSH. |
| Transport HTTPS | Natywna biblioteka Windows Secure Channel (Schannel); OpenSSL jest także obsługiwany. | Korzysta z magazynu zaufanych certyfikatów Windows, szczególnie przydatnego na komputerach firmowych. Nigdy nie wyłączaj weryfikacji TLS. |
| Zakończenia wierszy | Checkout as-is, commit Unix-style line endings (zalecane dla kodu wieloplatformowego). | Zapobiega niezamierzonym konwersjom; zawsze respektuj `.gitattributes` repozytorium i zasady projektu. |
| Terminal Git Bash | MinTTY (domyślnie) lub konsola Windows według upodobania. | Wpływa wyłącznie na Twoje interaktywne okno Git Bash, nie na wewnętrzny terminal Freehand DG. |
| Domyślne zachowanie `git pull` | Only ever fast-forward (zalecane). | W razie rozbieżności gałęzi Git zatrzyma się i pozwoli Ci zdecydować zamiast cichego merge lub rebase. |
| Pomocnik poświadczeń | Git Credential Manager. | Bezpieczne logowanie przez przeglądarkę w razie potrzeby. GitHub CLI jest osobne i opcjonalne; nigdy nie wklejaj sekretów do czatu. |
| Opcje dodatkowe / eksperymentalne | Włącz buforowanie systemu plików; pozostaw dowiązania symboliczne wyłączone, chyba że projekt wyraźnie ich wymaga, a host je obsługuje. Opcje eksperymentalne pozostaw domyślne. | Pozwala uniknąć zbędnych zmian w Windows i dodatkowych wymagań uprawnień. |

Zamknij i ponownie otwórz terminal po zakończeniu Git Setup. W **nowym oknie PowerShell** sprawdź:

```powershell
git --version
where.exe git
```

Następnie otwórz **Git Bash** z menu Start i uruchom:

```bash
bash --version
git --version
```

Oba testy powinny wypisać numery wersji. Jeśli PowerShell nie znajduje Gita, uruchom instalator Gita ponownie i wybierz środkową opcję PATH albo skontaktuj się z administratorem. Jeśli brakuje Git Bash, zainstaluj standardową dystrybucję Git for Windows. Uruchom ponownie Freehand DG i sprawdź **Ustawienia → GitHub → Narzędzia**. Przestrzegaj zatwierdzonych zasad instalacji i bezpieczeństwa swojej organizacji. Instalator i dezinstalator Freehand DG nigdy nie modyfikują ani nie usuwają istniejących ustawień Gita, repozytoriów, poświadczeń ani instalacji Gita.

### Jak docierają aktualizacje

Automatyczne sprawdzanie nowych wydań Microsoft (`watch-upstream`) jest obecnie wyłączone. Gdy ADADP opublikuje wydanie DG na GitHubie, aplikacja desktopowa może je wykryć i pobrać zgodnie z Twoimi ustawieniami.

```mermaid
flowchart TD
    RL["ADADP publikuje wydanie Freehand DG na GitHubie"]
    RL --> A["Aplikacja cicho sprawdza 15 s po starcie<br/>i co godzinę (gdy przełącznik jest włączony),<br/>albo przez Pomoc → Sprawdź aktualizacje…"]
    A --> Q{"Czy jest nowsza<br/>wersja?"}
    Q -- "nie" --> Z["Nic nie jest wyświetlane<br/>(okno aktualizacji pokazuje: Masz najnowszą wersję)"]
    Q -- "tak" --> D{"Pobieranie w tle<br/>włączone?"}
    D -- "nie" --> AV["Powiadomienie: Dostępna aktualizacja.<br/>Pobierz"]
    AV --> V
    D -- "tak" --> V["Ciche pobieranie, weryfikacja SHA-512<br/>z latest.yml"]
    V --> RS["Powiadomienie: Aktualizacja gotowa.<br/>Uruchom ponownie, aby zaktualizować"]
    RS --> IN["Instalacja przy restarcie lub wyjściu,<br/>gdy usługa w tle może się zatrzymać"]
    IN --> WN["Pierwsze uruchomienie nowej wersji:<br/>okno Co nowego otwiera się raz"]
```

Aplikacja odczytuje wydania wyłącznie z adadp/freehand-dg i nigdy nie korzysta z kanałów wydań Microsoft. Od 0.1.5-win.3 aktualizuje się jak zwykłe aplikacje desktopowe: po cichu sprawdza i pobiera aktualizacje, a po pobraniu wyświetla dyskretne powiadomienie nad stopką paska bocznego; **Uruchom ponownie, aby zaktualizować** instaluje aktualizację, która może też zostać zainstalowana przy zamknięciu Freehand DG. W Ustawienia → **Ogólne** → **Aktualizacje** znajdują się dwa przełączniki (**Automatycznie sprawdzaj aktualizacje**, **Automatycznie pobieraj aktualizacje w tle**), oba domyślnie włączone. **Pomoc → Sprawdź aktualizacje…** otwiera dedykowane okno aktualizacji prezentujące sprawdzanie, nową wersję i opis zmian, postęp pobierania oraz **Uruchom ponownie, aby zaktualizować**.

Przy wyłączonym automatycznym pobieraniu powiadomienie pokazuje **Dostępna aktualizacja** z przyciskiem **Pobierz**. W oknie aktualizacji **Później** zachowuje pobraną aktualizację do następnego restartu lub wyjścia. Po aktualizacji okno **Co nowego (What's new)** otwiera się samoczynnie raz — to samo okno co **Pomoc → Co nowego**, ze wszystkimi wydaniami po lewej i zaznaczonym najnowszym (zob. tabela poniżej).

### Bezpieczne zamykanie Freehand DG i aktualizacja

- **Minimalizuj** (`–`) pozostawia Freehand DG na pasku zadań. **Zamknij** (`X`) domyślnie ukrywa okno w zasobniku systemowym. Kliknij ikonę w zasobniku, aby przywrócić okno. Jeśli wyłączysz **Minimalizuj do zasobnika przy zamknięciu** w Ustawienia → **Ogólne**, zamknięcie ostatniego okna zakończy aplikację desktopową.
- **Plik → Całkowicie zamknij Freehand** (Ctrl+Q) lub to samo polecenie w zasobniku zapisuje wersje robocze i zatrzymuje bezczynną usługę. Najpierw zakończ aktywne zadania i zamknij zintegrowane terminale, które blokują pełne zamknięcie.
- Usługa zatrzymuje się domyślnie po **10 minutach bezczynności**. Nie jest bezczynna, gdy trwa zadanie rozmowy, otwarty jest terminal lub dowolna strona Freehand DG nasłuchuje aktualizacji (w tym inna karta przeglądarki). Samo zamknięcie okna aplikacji nie uruchamia sztywnego 10-minutowego licznika.
- Przed aktualizacją dokończ aktywne zadania, zapisz wersje robocze i pracę w terminalu oraz zamknij niepotrzebne terminale i inne strony Freehand DG. Do aktualizacji w aplikacji użyj **Uruchom ponownie, aby zaktualizować**; pobrana aktualizacja może też zainstalować się przy wyjściu. Freehand DG odkłada instalację, jeśli usługa jest zajęta lub nie można jej bezpiecznie zatrzymać.
- Przy ręcznej aktualizacji użyj **Plik → Całkowicie zamknij Freehand** lub tego samego polecenia w zasobniku przed uruchomieniem instalatora. Odłóż aktualizację, jeśli usługa nadal działa; nie wymuszaj zatrzymania w celu ominięcia ostrzeżenia.
- **Aktualizacja do edycji opartej na 0.2.0:** przed aktualizacją przeczytaj informację o osobnym katalogu domowym na początku tej sekcji. Stary profil danych nie jest migrowany automatycznie.
- **Starsze instalacje.** W 0.1.6-win.4 zmieniła się nazwa pliku instalatora. Jeśli masz wersję 0.1.6-win.2 lub starszą, najpierw wykonaj kopię zapasową starego profilu, a potem ręcznie pobierz, zweryfikuj i uruchom najnowszy instalator DG.

### Co wyróżnia ten natywny port

- **Git Bash.** Polecenia modelu, `!commands` i hooki działają w `bash.exe` z Git for Windows. `bash.exe` z WSL nigdy nie jest używany. W tej powłoce ścieżki Windows mają postać `/c/...`.
- **ConPTY.** Wbudowany terminal korzysta z natywnego Windows ConPTY z upstream, bez pywinpty. Uwzględnia kolejno `FREEHAND_TERMINAL_SHELL`, obsługiwane `SHELL`, Git Bash, PowerShell i na końcu cmd. Ten terminal użytkownika jest oddzielony od narzędzia Git Bash agenta.
- **ACP.** `freehand acp` działa w Windows tak samo jak na Linuksie i macOS: JSON-RPC przez stdin i stdout. Ponieważ potoki Windows nie obsługują odpytywania (poll), wątek w tle czyta stdin, a zapisy są blokujące. Python na Windows nie ma gniazd Unix, więc broker, przez który polecenia modelu `freehand mcp` rozmawiają z serwerami MCP sesji, nasłuchuje na porcie loopback, a każde żądanie niesie sekret z folderu sesji. Serwery te startują ukryte we własnej grupie procesów i są zatrzymywane przez `taskkill /T`.
- **Ukryte konsole.** Procesy w tle (git, bash, hooki, serwery MCP) startują bez konsoli, aby okna nie migały. Od win.2 program uruchamiający aplikację desktopową również uruchamia się bez konsoli.

### Funkcje dodane w kompilacji Windows

| Funkcja | Lokalizacja | Działanie |
|---|---|---|
| GitHub | Ustawienia → **GitHub** | **Narzędzia:** pokazuje, czy gh i Git for Windows są zainstalowane wraz z wersjami, i oferuje **Zainstaluj przez winget…** po pokazaniu polecenia i potwierdzeniu.<br/>**Konto:** **Zaloguj przez GitHub** uruchamia `gh auth login --web --git-protocol https`. Wyświetla jednorazowy kod z przyciskiem **Kopiuj kod** i otwiera github.com/login/device. Po zalogowaniu udostępnia **Skonfiguruj poświadczenia Git** (`gh auth setup-git`) i **Wyloguj…**.<br/>**MCP:** przełącznik **Dodaj serwer MCP GitHub** dodaje `https://api.githubcopilot.com/mcp/`. Jego nagłówek to `Bearer ${gh:token}`, więc Freehand DG każdorazowo pobiera token z gh i nigdy go nie zapisuje. |
| Instalator MCP | Ustawienia → **Serwery MCP** → **Dodaj z rejestru / repozytorium** | Przeszukuje oficjalny MCP Registry lub przyjmuje URL repozytorium GitHub. Obsługuje npm (`npx`), PyPI (`uvx`), obrazy Docker i serwery zdalne (streamable HTTP, SSE). Przed potwierdzeniem nic nie jest uruchamiane. |
| Instalator umiejętności | Ustawienia → **Umiejętności** → **Zainstaluj…** | Odczytuje repozytorium GitHub, folder `tree/<branch>/<path>` lub plik `.zip`. Pokazuje listę znalezionych umiejętności, sprawdza ich front matter i instaluje każdą w całości w folderze umiejętności po kliknięciu **Zainstaluj**. |
| Importuj… | Ustawienia → **Umiejętności** → **Importuj…** | Służy do pojedynczego pliku `SKILL.md`. Od win.3 wybór `.zip` otwiera tutaj podgląd Instalatora. Inne pliki nietekstowe są odrzucane z komunikatem. Nazwa pochodzi z front matter lub ze sluga nazwy pliku. |
| Minimalizuj do zasobnika przy zamknięciu  |  Ustawienia → **Ogólne** | Domyślnie zamknięcie ukrywa okno w zasobniku. Kliknij ikonę, aby je przywrócić; menu umożliwia pokazanie i całkowite zamknięcie, zapisujące wersje robocze i zatrzymujące bezczynną usługę. |
| O programie | **Pomoc → O programie Freehand DG** | Osobne okno z wersją kompilacji, wersją i commitem upstream, informacją o nieoficjalnej kompilacji, prawami autorskimi oraz linkami do repozytorium, licencji i not stron trzecich. Dopasowuje się do motywu i języka, zamyka klawiszem `Esc` lub przyciskiem na pasku tytułu. |
| Aktualizacje | Automatyczne; **Pomoc → Sprawdź aktualizacje…**; Ustawienia → **Ogólne** → **Aktualizacje** | Sprawdza po cichu 15 sekund po starcie, a następnie co godzinę przy otwartej aplikacji (oraz po wybudzeniu ze snu), pobiera w tle i wyświetla **Aktualizacja gotowa → Uruchom ponownie, aby zaktualizować** na pasku bocznym; instalacja możliwa jest też przy wyjściu. **Sprawdź aktualizacje…** otwiera okno aktualizacji (sprawdzanie, aktualna wersja, nowa wersja i opis, postęp, restart lub błąd). Dwa przełączniki domyślnie włączone: automatyczne sprawdzanie i automatyczne pobieranie. |
| Uruchamianie | Ustawienia → **Ogólne** → **Uruchamianie** | Dwa przełączniki, oba **domyślnie wyłączone**: **Uruchamiaj Freehand DG zmaksymalizowany** i **Uruchamiaj Freehand DG na pełnym ekranie**. Działają od kolejnego startu; okno otwiera się ukryte w kolorze motywu i pojawia już zmaksymalizowane lub pełnoekranowe bez mignięcia. Wzajemnie wykluczające: włączenie jednego wyłącza drugi (jeśli plik ustawień ma oba włączone, wygrywa pełny ekran). `F11` opuszcza pełny ekran. Zapamiętuje ostatnią zwykłą pozycję okna i resetuje pozycję z odłączonego monitora. |
| Co nowego (What's new) | Otwiera się samoczynnie przy pierwszym uruchomieniu po aktualizacji; **Pomoc → Co nowego**; Ustawienia → **O programie** → **Co nowego** | Okno w stylu O programie i okna aktualizacji (z motywem, RTL po hebrajsku, bez mignięcia, zamykane przez `Esc` lub pasek tytułu). Po lewej wypisuje wszystkie wydania z najnowszym na górze i zaznaczonym; dla wybranego wydania pokazuje dwie sekcje: **zmiany oryginalnego FreeHand** (przy pierwszym wydaniu dla danej wersji upstream) oraz **zmiany tej kompilacji Windows** (dodano, zmieniono, naprawiono). Wygląda i działa tak samo po aktualizacji oraz z menu. Pole **Pokaż ponownie przy następnym uruchomieniu** jest zawsze odznaczone przy otwarciu; każde zamknięcie oznacza notatki jako przeczytane i wracają one tylko po zaznaczeniu pola. Nowa instalacja nic nie wyświetla. |
| Podręcznik Freehand DG | **Pomoc → Podręcznik Freehand DG** (`F1`) lub Ustawienia → **Podręcznik Freehand DG** → **Otwórz podręcznik** | Otwiera ten podręcznik w osobnym oknie. Działa offline: przeglądarka Markdown i diagramy Mermaid są wbudowane w aplikację, nic nie jest pobierane z sieci. Spis treści po lewej i linki `#` przewijają stronę, linki sieciowe otwierają się w domyślnej przeglądarce, a kolory dopasowują się do motywu aplikacji (bez białego mignięcia). |
| Hebrajski | Ustawienia → **Wygląd** → **Język** → **עברית** | Tłumaczy interfejs (pasek boczny, ustawienia, panele, przyciski, podpowiedzi). Nazwy takie jak Freehand DG, MCP, GitHub, Git, gh, `SKILL.md` i `AGENTS.md` pozostają po angielsku. Menu aplikacji (File, Edit, View, Window, Help), menu zasobnika, okna aktualizacji i odzyskiwania oraz okno **O programie Freehand DG** również podążają za językiem i natychmiast się przebudowują. Od 0.1.5-win.2 cała strona układa się od prawej do lewej z paskiem bocznym po prawej i natychmiastowym przełączaniem. Kod, ścieżki, terminale i diagramy pozostają od lewej do prawej, a każda wiadomość czatu podąża za swoim tekstem. Podręcznik otwiera się po hebrajsku (`FREEHAND-MANUAL.he.md`) w układzie RTL z powrotem do angielskiego w razie braku pliku. Na liście modeli i na chipie obok przycisku wysyłania ikona marki modelu zachowuje odstęp przed nazwą po hebrajsku i po angielsku. |
| Motywy | Ustawienia → **Wygląd** → **Motyw** | Oprócz Systemowego, Jasnego i Ciemnego: **CAB Parchment** (ciepły motyw papierowy) oraz **Omarchy (Tokyo Night)** (ciemnoniebieski motyw), oba w kolorach aplikacji ADADP CAB. Stylizują stronę, Ustawienia, listy rozwijane, podręcznik z diagramami i okno O programie. |

```mermaid
flowchart TD
    S["Ustawienia → Serwery MCP →<br/>Dodaj z rejestru / repozytorium"] --> Q["Wyszukaj w MCP Registry<br/>lub wklej URL repozytorium GitHub"]
    Q --> C["Wybierz serwer"]
    C --> W["Wybierz sposób uruchomienia:<br/>npx, uvx, docker lub zdalny"]
    W --> F["Wypełnij ustawienia; sekrety<br/>wpisz w polach hasła"]
    F --> P{"Środowisko zainstalowane?<br/>Node.js, uv, Docker"}
    P -- "nie" --> WI["Zainstaluj przez winget…<br/>(po potwierdzeniu)"]
    WI --> RV
    P -- "tak" --> RV["Sprawdź i dodaj…: dokładne polecenie,<br/>źródło i miejsce zapisu sekretów"]
    RV -- "anuluj" --> S
    RV -- "Dodaj i przetestuj" --> ST["Sekrety zapisane w Menedżerze<br/>poświadczeń Windows jako Freehand/NAME"]
    ST --> CF["Serwer zapisany w config.json;<br/>tylko nazwy sekretów"]
    CF --> TT["Test: pobierz listę narzędzi serwera"]
```

### Opcjonalne odświeżanie pamięci podręcznej Anthropic

W systemie Windows płatne odświeżanie pamięci podręcznej jest domyślnie wyłączone. W zwykłej sesji Anthropic odświeżenie pamięci podręcznej promptu podczas długiego polecenia może wygenerować opłaty u dostawcy nawet wtedy, gdy nie pojawi się żadna odpowiedź. Suma sesji uwzględnia te koszty i zlicza je osobno. Delivery Guard zawsze wyłącza takie odświeżanie.

Aby włączyć funkcję, dodaj `"cache_keepalive_s": 240` do istniejącego obiektu JSON w pliku `config.json`. Wybierz interwał większy od zera i mniejszy niż 300 sekund. Użyj `0` lub `null`, aby wyłączyć. Zapisana sesja może zachować jawnie ustawiony interwał.

Przykładowa konfiguracja z wyłączonym odświeżaniem pamięci podręcznej:

```json
{"cache_keepalive_s": 0}
```

### Delivery Guard 0.3.0

**Zacznij tutaj.** Wybierz **Wypróbuj Delivery Guard**, aby skorzystać z prowadzonych, wyraźnie oznaczonych symulacji zmiany kodu i oczekiwanej wartości w teście. Przykłady nie powodują wywołań modelu, nie tworzą plików ani decyzji o dostawie. Aby wykonać rzeczywisty przegląd, wybierz **Przejrzyj moje zmiany** i dostępny tekstowy diff w Git. Sprawdź wymaganie, przekazywany tekst i ścieżkę przed świadomym wysłaniem. Dodaj zamierzone zmiany do indeksu przed przeglądem różnic w indeksie.

Po zakończonym przeglądzie wybierz **Wyświetl dowody** i utwórz pieczęć dla dokładnie tego potwierdzenia przeglądu. Błędy formularza zachowują wybrany przegląd oraz wprowadzone pola. Zatwierdzenie powiązane z przeglądem, ręczne zatwierdzenie bez przeglądu i decyzje historyczne mają odrębne etykiety; pomyślna kontrola nie oznacza akceptacji. Jeśli powiązane dowody się zmienią, wykonaj nowy przegląd i opieczętuj jego nowe potwierdzenie. Czas ostatniej weryfikacji oznacza obserwację, a nie ciągłe monitorowanie. Sprawdź stan aktualny przed podjęciem decyzji. Potwierdzenie akceptuje konkretne ustalenie bez jego rozwiązania lub zatwierdzenia dostawy. Opcjonalne ostrzeżenie przy Commit informuje o ostatnio zarejestrowanych dowodach i niezweryfikowanym pokryciu bez uruchamiania nowego skanowania w potwierdzeniu lub blokowania Git.

[Obejrzyj demo przeglądu](https://freehand.adadp.com/#demo) (35 sekund) · [Obejrzyj przykład z rozliczeniami](https://freehand.adadp.com/#evidence) (42 sekundy)

W przykładzie z rozliczeniami przegląd obejmuje `return subtotal + tax`. Ktoś usuwa `+ tax` przed zapieczętowaniem dowodów. Delivery Guard wykrywa zmianę i wyłącza **Zapisz zatwierdzenie (Record approval)**. Przejrzyj zaktualizowany diff i zapieczętuj nowe potwierdzenie, zanim podejmiesz decyzję. Odpowiedź modelu jest wyreżyserowana; lokalna weryfikacja dowodów działa na testowym projekcie Git.

**Trasa i potwierdzenie.** Wskaźnik obok Wyślij (Send) pokazuje Zwykły czat (Regular chat), chroniony Review (guarded Review) albo lokalne Probe, Work lub Verify. Podgląd wysyłki podaje wybrane połączenie, limit czasu i limit prób; nagłówek nie wchodzi w skład treści Review. Host ponownie weryfikuje wszystko przy wysyłce. Zablokowane lub błędnie sformułowane polecenie pozostawia wersję roboczą nietkniętą. Potwierdzenie rozdziela próby dozwolone, zarezerwowane i wysłane, lokalne sprzątanie, zaobserwowane zużycie oraz status akceptacji HOLD. Brakujące zużycie wyświetlane jest jako Unknown. Akcja Git „Review selected diff” otwiera jawny podgląd przeglądu; dodaj swoje wymaganie i sprawdź zaznaczony tekst oraz stronę przed wysłaniem. Jeśli diff się zmienił, odśwież i zaznacz ponownie. Kopiuj (Copy) zachowuje zajętą wersję roboczą. Zmiany od ostatniego punktu kontrolnego (Changes since last checkpoint) porównują z punktem kontrolnym rozmowy, a nie ze statusem Git; obejmują ręczne edycje. Do zmian repozytorium użyj „Pokaż zmiany Git” (View Git changes). Nazwa wyświetlana Freehand DG nie zmienia dotychczasowej tożsamości produktu ani profilu.

Kliknij tarczę **Delivery Guard** obok **Załącz (Attach)**. Panel objaśnia **Probe**, **Review**, **Work** i **Verify**. Tarcza otwiera się na Probe — lokalnym teście możliwości. Wybór `/adadp-delivery-guard` w menu ukośnikowym otwiera ten sam panel bez wysyłania. Rozwiń **Parametry i limity (Parameters and limits)**, aby zobaczyć obie formy Probe. **Wstaw przykład (Insert example)** wypełnia puste kwalifikujące się pole tekstowe bez wysyłania; edytuj przykład, a następnie jawnie kliknij **Wyślij (Send)**. Jeśli pole zawiera tekst (nawet spacje), załącznik lub jest zajęte, użyj **Kopiuj (Copy)**. Otwarcie ani zamknięcie panelu nigdy nie aktywuje Guard ani nie zmienia wersji roboczej.

Używaj Delivery Guard do przeglądu planu, wykrywania pominiętych wymagań albo próbnej edycji i weryfikacji krótkiego fragmentu tekstu bez modyfikowania plików. Funkcja jest wbudowana i domyślnie wyłączona. Uruchamia ją wyłącznie polecenie wysłane przez Ciebie bezpośrednio z pola czatu. Zwykły czat pozostaje bez zmian; każde polecenie obejmuje jedną turę.

**Zacznij od Probe.** Wklej jedną z poniższych linii samodzielnie. Sprawdza ona lokalne możliwości bez wywołania modelu. Druga forma działa nawet wtedy, gdy podpowiedzi ukośnikowe są niedostępne.

~~~text
/adadp-delivery-guard DG/1 probe
~~~

~~~text
DG/1 invoke=adadp-delivery-guard probe
~~~

**Przegląd tekstu (Review).** Rozpocznij polecenie od pierwszego znaku, rozdziel parametry spacjami i wpisz prośbę w kolejnym wierszu. Host wysyła tekst do przeglądu wraz ze stałymi instrukcjami — bez wcześniejszego czatu, instrukcji projektu i załączników. Korzysta ze zwykłego połączenia modelu Freehand DG. Wykonuje co najwyżej jedną próbę wywołania modelu — bez narzędzi, agentów potomnych, zastępników i automatycznych ponowień. Wszystkie potrzebne wymagania lub punkty kontrolne umieść w samym tekście.

~~~text
/adadp-delivery-guard DG/1 mode=review wall=30s calls=1 tools=0 agents=0 require=timer,calls,tools,agents
Ticket IDs must remain exact and distinct. Does this diff meet that requirement?
-Maya=0042
+Maya=42
 Leo=42
~~~

**Work i Verify inline.** W nowej rozmowie najpierw wyślij Work, a potem Verify jako drugą wiadomość w tej samej rozmowie. Work zastępuje jedno dosłowne dopasowanie w podanym tekście i zapisuje prywatnego kandydata lokalnie w rozmowie. Verify porównuje zapisanego kandydata z tekstem oczekiwanym. Przykład Verify zawiera skrót (digest) dla tej próbki; dla własnego tekstu skopiuj skrót kandydata z potwierdzenia Work. Żadne z poleceń nie wywołuje modelu ani nie otwiera plików projektu. Nie wklejaj sekretów w tych przykładach.

~~~text
/adadp-delivery-guard DG/1 mode=work order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"baseline":"state=draft","find":"draft","replace":"ready","expected":"state=ready"}
~~~

~~~text
/adadp-delivery-guard DG/1 mode=verify order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"candidate":"444cd35535a17281c7002994c0df5f1d131a95415fe9073ddc6a45be050f8828"}
~~~

| Parametr | Znaczenie |
|---|---|
| `mode` | `review` — przegląd tekstu, `work` — jedno dosłowne zastąpienie, `verify` — sprawdzenie zapisanego wyniku. |
| `wall` | Limit czasu tury: dodatnia liczba całkowita z przyrostkiem `s` (sekundy) lub `m` (minuty). |
| `calls`, `tools`, `agents` | Podaj wszystkie trzy. Użyj `1/0/0` dla Review oraz `0/1/0` dla Work lub Verify. Jedyną wbudowaną operacją jest lokalna akcja na tekście, nie zgoda na uruchamianie narzędzi. |
| `order`, `batch` | Wymagane tylko dla Work i Verify. Każda nazwa zaczyna się od litery lub cyfry ASCII i zawiera wyłącznie litery, cyfry, podkreślenia lub myślniki (do 64 znaków). Do weryfikacji kandydata użyj tych samych order, batch i allocation. |
| `allocation` | Wymagana dla Work/Verify i stała dla całego zamówienia (order). Trzy dodatnie liczby całkowite: łączny czas operacji w milisekundach, łączna liczba operacji hosta oraz maksymalna liczba partii Work. `30000:10:5` oznacza 30 sekund, 10 operacji i 5 partii. Work i nowy Verify kosztują po jednej operacji; ponowne użycie dokładnej zapisanej weryfikacji jest bezpłatne. |
| `require`, `tokens` | Opcjonalny `require` w Review wymienia po przecinku gwarancje, które host musi egzekwować (np. `timer,calls,tools,agents`). Pomiń `tokens`: twarde limity tokenów nie są obsługiwane. Niedostępna wymagana gwarancja zwraca HOLD. |

**Zatrzymania i budżety.** Reguły te dotyczą jednego zamówienia w jednej rozmowie, nie całego projektu. Po dwóch różnych poprawkach, które nie przeszły weryfikacji, albo przy dwóch niezweryfikowanych partiach nowy Work jest wstrzymywany (held). Istniejący kandydaci nadal mogą być weryfikowani w ramach budżetu. Najbardziej zużyty wymiar budżetu ostrzega przy **70%** i blokuje nowy Work przy **85%**. Na łącznym limicie czasu (**100%**) bieżąca akcja nie może zakończyć się powodzeniem. Wyczerpany limit operacji blokuje nowe płatne operacje; wyczerpany limit partii blokuje nowe partie, ale nie dozwolony Verify. Dokładną zapisaną weryfikację można zawsze użyć ponownie. Wspólne Work/Verify między rozmowami i globalne budżety projektu nie są obsługiwane.

**Czytanie potwierdzenia.** `FINISHED` oznacza, że host ukończył krok; Verify nadal może zgłosić niezgodność, a nawet dokładna zgodność nie stanowi zatwierdzenia wydania. `HOLD` oznacza brak warunku wstępnego lub odmowę hosta. Sprawdź pierwszy wiersz, usuń załączniki i użyj tych samych order, batch oraz skrótu dla Verify. Jeśli osobista umiejętność ma tę samą nazwę, nie uruchomi się żadna kopia; rozwiąż konflikt nazw przed ponowieniem. `TIMEOUT` lub `CANCELLED`: poczekaj na lokalne sprzątanie przed ponownym wysłaniem — host nie może potwierdzić, kiedy dostawca zakończył przetwarzanie. `BUDGET_STOP`: zweryfikuj zapisany wynik tam, gdzie to dozwolone, zamiast powtarzać zablokowaną partię. `INCOMPLETE` lub `ERROR`: sprawdź potwierdzenie; zapisana przerwana rezerwacja nie resetuje się po ponownym otwarciu. Nie powtarzaj niezmienionej pracy ani nie zakładaj nowego zamówienia wyłącznie w celu zresetowania limitu.

**Weryfikowalne dowody dostarczenia (opcjonalnie, od 0.1.6-win.4).** Te lokalne polecenia rejestrują, o co poproszono, co sprawdzono i kto podjął decyzję. Nigdy nie wywołują modelu ani sieci i nic nie jest zapisywane, dopóki nie wyślesz polecenia. Każde generuje potwierdzenie hosta z sekcją **Evidence** pokazującą odciski; akceptacja pozostaje w stanie HOLD.

```text
/adadp-delivery-guard DG/1 evidence=seal
{"requirement":"Ticket IDs stay distinct.","scope":"src/","exclusions":"docs/","files":["src/billing.py"]}
```

- `evidence=seal` zapisuje odciski SHA-256 wymagania, zadeklarowanego zakresu, wyłączeń i stanu projektu (Git HEAD, zmian oraz wybranych plików). Dodaj `"review":"<run>"`, aby powiązać potwierdzenie ukończonego Review. Host kończy początkową, ograniczoną czasowo obserwację obszaru roboczego przed wysłaniem żądania do modelu i zapisuje oddzielną obserwację końcową. Limit czasu modelu nie jest wydłużany. Zapieczętowanie wymaga spójnych i kompletnych obserwacji początkowej, końcowej i z chwili zapieczętowania; zmiany podczas przeglądu lub przed zapieczętowaniem powodują rozbieżność, a obserwacje niedostępne, niespójne lub nieukończone skutkują niekompletnymi dowodami. Zatwierdzenie nieukończonych, nieaktualnych, rozbieżnych lub niekompletnych powiązanych dowodów jest odrzucane. Dane przesłane do modelu, zaobserwowany stan obszaru roboczego i zapieczętowany zakres są odrębne; obecność pliku w pieczęci nie dowodzi, że model go przejrzał. Samodzielna pieczęć ma stan `CAPTURED`, a nie jest przeglądem modelu.
- `evidence=status` porównuje najnowszą pieczęć (lub `{"seal":"<run>"}`) z bieżącym stanem projektu i oznacza dowody jako **nieaktualne (stale)**, jeśli zmienił się commit, drzewo robocze lub przeglądany plik. Dodaj `{"requirement":"..."}`, aby sprawdzić, czy wymaganie pokrywa się z zapieczętowanym.
- `evidence=approve` z `{"decision":"approved"}` lub `{"decision":"rejected"}` zapisuje decyzję lokalnego operatora oddzielnie od wyniku hosta. Potwierdzenie wiąże czas UTC, źródło lokalnej czynności, dokładną pieczęć, powiązany przegląd (jeśli istnieje), odcisk dowodów i bieżące zapisy kontroli doradczych. Tożsamość nie jest niezależnie uwierzytelniana; starsze zapisy zachowują pierwotne przypisanie. Nie można zatwierdzić nieaktualnych, rozbieżnych, niekompletnych lub nieukończonych powiązanych przeglądów ani niekompletnych ostatnich kontroli doradczych. Kontrole doradcze, których nigdy nie uruchomiono, są opcjonalne. Decyzja nie zezwala na scalanie w GitHub.
- Użyj `evidence=acknowledge` z dokładnym `seal`, potwierdzeniem `check` i identyfikatorem `finding` z `evidence=status`, opcjonalnie dodając `note`. Potwierdzenie przyjmuje do wiadomości konkretne zarejestrowane ustalenie, a nie jego rozwiązanie czy zatwierdzenie dostawy. Nowa kontrola lub pieczęć go nie dziedziczy. Potwierdzenie jest opcjonalne; niekompletne kontrole nadal blokują zatwierdzenie.
- `evidence=checkwash` uruchamia istniejące eksperymentalne lokalne kontrole integralności testów, a nie natywny silnik CheckWash. `evidence=checkwashrun` jawnie wywołuje dołączony CheckWash 0.13.2; podaj `{"seal":"<run>","base":"<full base commit>","head":"<full head commit>"}` lub wybierz Uruchom CheckWash w panelu dowodów. Wymaga aktualnej, czystej pieczęci Git, dokładnych surowych bajtów zatwierdzonej zawartości, niepustego zakresu commitów z relacją przodek–potomek oraz obsługiwanego zwykłego magazynu obiektów Git for Windows. Oba identyfikatory commitów muszą być pełne i zapisane małymi literami. Tymczasowa kopia lokalna wyklucza zawartość ignorowaną i nieśledzoną, wykorzystuje oczyszczone środowisko i ustaloną ścieżkę Git oraz nigdy nie przesyła ustaleń na zewnątrz. Obowiązują wspólny limit 30 sekund, limit 6 000 obiektów/ścieżek, limity 32 MiB dla obiektów/pakietów, limit wyjścia 256 KiB oraz limit 200 ustaleń. Płytkie (shallow), alternatywne (alternate) i promisor magazyny obiektów, powiązane drzewa robocze, punkty ponownej analizy, podmoduły, niezweryfikowane filtry lub kodowanie, nieczytelne dane wejściowe oraz nieobsługiwane lub puste zakresy są odrzucane albo jawnie oznaczane jako niekompletne/nie mające zastosowania. Dopuszczony, ale niekompletny wynik blokuje zatwierdzenie do czasu pełnego ponownego uruchomienia. Pomyślny wynik natywnego silnika może zawierać ustalenia doradcze; brak ustaleń nie dowodzi poprawności ani sprawdzenia celu.
- `evidence=offscript` importuje zapis dostarczony przez operatora, powiązany z dokładną pieczęcią. Nadal obsługiwany jest poprzedni format `commit` i `result` (`PASS` lub `FAIL`). Rozszerzony `record` zawiera `base`, `head`, `exit_code`, opcjonalny `contract_sha256` oraz `adapter` (schema_version, gate, version, verdict i findings). Rzeczywiste skróty zapisu i adaptera są odróżniane od deklarowanych zewnętrznych skrótów. Niezależny od zadania adapter kodu źródłowego `scripts/offscript-checkwash-adapter.py --repo CHECKOUT --base BASE --head HEAD` emituje protokół OffScript v1 (allow/0, flag/1, error/2); kontrakty zadań nie są obsługiwane. Wynik bramki nie jest zatwierdzeniem; pochodzenie zaimportowanego zapisu podaje operator i nie jest ono niezależnie weryfikowane. Nie dołączono ślepego korpusu ani punktacji.
- Panel dowodów udostępnia te same czynności lokalne, w tym natywny CheckWash i potwierdzanie ustaleń. Otwarcie panelu, zwykła rozmowa, odtwarzanie lub importowanie dowodów nigdy nie uruchamia silnika. Trwającą kontrolę można anulować bez przerywania niezwiązanej z nią pracy w rozmowie.
- `evidence=export` zapisuje **lokalny raport gotowy pod PR** (Markdown), powiązany z zapieczętowanym commitem, w folderze rozmowy `delivery-guard-evidence/`. Dodaj `{"preview": true}`, aby obejrzeć bez zapisu. Zapis wymaga `"expected_digest"` — SHA-256 podglądanego raportu; jeśli dowody zmieniły się po podglądzie, zapis zostaje odrzucony bez tworzenia pliku i wymagany jest ponowny podgląd, dzięki czemu zapisany plik w 100% zgadza się z przejrzanym. Dodaj `{"pull_request":12}`, aby oznaczyć raport dla pull requestu; pominięcie tworzy lokalny plik powiązany z commitem. Tokeny, sekrety i lokalne ścieżki bezwzględne są usuwane, ale redakcja działa w trybie best-effort: sprawdź podgląd przed udostępnieniem. Na GitHub nic nie jest przesyłane ani zapisywane.

**Panel Dowodów dostarczenia (Delivery evidence).** Otwierany przyciskiem **Evidence** w nagłówku rozmowy lub **View evidence** na potwierdzeniu Delivery Guard. Wyświetla się obok widocznej rozmowy — w dwudziestu językach i we wszystkich czterech motywach. Pokazuje, czy dowody są aktualne, nieaktualne czy niekompletne, wynik hosta (Captured lub wynik powiązanego przeglądu) oddzielony od Twojej decyzji (Oczekująca, Zatwierdzona lub Odrzucona) oraz zapieczętowane dane z odciskami i zakresem pod **Fingerprints & scope details**. **Advisory checks** (oznaczone **Not approval**) pozwalają uruchomić kontrolę integralności testów i dołączyć zapis OffScript. **Check current state**, **New seal...**, **Record approval...**, **Reject...** i **Export...** wykonują te same lokalne akcje co wpisywane polecenia; **Export...** wyświetla podgląd lokalnego raportu gotowego pod PR przed zapisaniem lub skopiowaniem. Zatwierdzenie i odrzucenie zapisywane są dopiero po Twoim potwierdzeniu. **View evidence** na potwierdzeniu otwiera jego pieczęć; na potwierdzeniu przeglądu — najnowszą powiązaną z nim pieczęć. Żądania i potwierdzenia panelu są przypisane do swojej rozmowy oraz wybranej pieczęci lub przeglądu, więc przełączenie nigdy nie wyświetli ani nie zmieni dowodów innej rozmowy czy wyboru. Na potwierdzeniu przeglądu bez pieczęci **View evidence** wyświetla **No seal for this review** i wstępnie wybiera ten przegląd w formularzu pieczętowania zamiast pokazywać późniejszą niepowiązaną pieczęć. Przed pierwszą pieczęcią panel wymienia dostępne do powiązania potwierdzenia przeglądów.

Dowody pozostają w rozmowie, w której zostały zapieczętowane. Odcisk dowodzi, że treść nie uległa zmianie — nie stanowi zatwierdzenia.

### Wersje i historia wydań

Wydanie ma nazwę `<upstream version>-win.<n>` i tag `v<version>`. Przykładowo `0.1.3-win.3` to trzecia kompilacja Windows oparta na FreeHand v0.1.3.

| Wersja | Data | Najważniejsze zmiany |
|---|---|---|
| 0.1.3-win.1 | 9 gru 2026 | Pierwsza natywna kompilacja FreeHand v0.1.3 dla Windows z aktualizacjami z tego repozytorium |
| 0.1.3-win.2 | 9 gru 2026 | Minimalizacja do zasobnika, O programie Freehand DG, Ustawienia → GitHub, instalator MCP, instalator umiejętności. Poprawki: mignięcie okna cmd przy starcie, zduplikowane grupy modeli, nieczytelne listy rozwijane, usuwanie umiejętności |
| 0.1.3-win.3 | 9 gru 2026 | Importuj… kieruje `.zip` do instalatora umiejętności i odrzuca pliki binarne. CI testuje stronę Umiejętności |
| 0.1.3-win.4 | 9 gru 2026 | **Pomoc → Podręcznik Freehand DG** (`F1`) i Ustawienia → **Podręcznik Freehand DG**: ten podręcznik w przeglądarce offline z diagramami. Hebrajski (עברית) w Ustawienia → Wygląd → Język |
| 0.1.4-win.1 | 9 gru 2026 | Oparte na FreeHand v0.1.4: poprawka bezpieczeństwa cookie tokenu, matematyka i podgląd obrazów, undo zachowujące własne edycje. Łatka Windows przeniesiona na workery MCP wbudowanego CLI; `freehand acp` jeszcze niedostępne |
| 0.1.4-win.2 | 9 gru 2026 | `freehand acp` (sesje ACP) działa w Windows. Hebrajski obejmuje menu, zasobnik, okna dialogowe i O programie, plus 138 napisów interfejsu oraz podręcznik po hebrajsku (RTL w przeglądarce) |
| 0.1.4-win.3 | 9 gru 2026 | ACP: poprawki limitu czasu zapisu blokującego oraz testów procesów, ścieżek i blokad w Windows; oba zestawy testów ACP upstream są obowiązkowe w CI Windows. |
| 0.1.5-win.1 | 10 gru 2026 | Oparte na FreeHand v0.1.5: awaryjne kompaktowanie kontekstu, ochrona przed sekwencjami sterującymi i lepsze kopiowanie myszą w terminalu, prywatne `~/.freehand`, poprawki MCP i undo. Łatka Windows przeniesiona; kontrola uprawnień katalogu domowego nie psuje Windows; hebrajski dla komunikatu kompaktowania |
| 0.1.5-win.2 | 11 gru 2026 | Wydanie interfejsu: podręcznik otwiera się ciemny bez białego mignięcia, hebrajski dla każdego napisu, układ RTL po hebrajsku, motywy CAB Parchment i Omarchy (Tokyo Night) oraz stylizowane okno O programie |
| 0.1.5-win.3 | 11 gru 2026 | Ciche aktualizacje (sprawdzanie, pobieranie w tle, Uruchom ponownie, aby zaktualizować, instalacja przy wyjściu) z dwoma przełącznikami w Ustawieniach oraz oknem aktualizacji zastępującym komunikaty Windows. Odstęp po ikonie w wyborze modelu po hebrajsku; szersze okno O programie bez przycisku Zamknij |
| 0.1.5-win.4 | 11 gru 2026 | **Ustawienia → Ogólne → Uruchamianie** (zmaksymalizowany, pełny ekran) i lepsze zapamiętywanie pozycji okna; okno **Co nowego** po aktualizacji i z **Pomoc → Co nowego** ze zmianami oryginalnego FreeHand i tej kompilacji; zaktualizowany podręcznik |
| 0.1.5-win.5 | 12 gru 2026 | Godzinne sprawdzanie aktualizacji przy otwartej aplikacji (wcześniej co 4 godziny) i po uśpieniu. Zmiany wewnętrzne: przygotowanie źródeł przez overlay, kontrole tożsamości źródeł, przypięte narzędzia budowania, publikacja przez wersję roboczą. Bez zmian zachowania aplikacji |
| 0.1.5-win.6 | 12 gru 2026 | Wzmocnienie bezpieczeństwa: zdalne serwery MCP nie otrzymują poświadczeń pod innym adresem ani przez zwykłe HTTP, dodawanie serwera MCP instaluje dokładnie to co potwierdzono, ostrzejszy import umiejętności, sekrety Windows wyłącznie w Menedżerze poświadczeń, ścisła walidacja metadanych aktualizacji oraz wyraźne ostrzeżenia o niepodpisanych instalatorach. Bez nowych funkcji |
| 0.1.5-win.7 | 15 gru 2026 | Przeniesienie repozytorium do **adadp/freehand-windows** (linki, O programie i adres aktualizacji zaktualizowane; zainstalowane kopie nadal się aktualizują). **Co nowego** po aktualizacji odpowiada teraz pełnemu oknu **Pomoc → Co nowego** ze wszystkimi wydaniami po lewej. Jednolite cienkie paski przewijania w całej aplikacji |
| 0.1.5-win.8 | 15 gru 2026 | Cienkie paski przewijania bez strzałek w całej aplikacji. W **Co nowego** pasek przewijania szczegółów przylega do krawędzi okna, a lista wydań ma większy odstęp. Motywy wysokiego kontrastu Windows zachowują systemowe paski przewijania. |
| 0.1.6-win.1 | 20 gru 2026 | Oparte na FreeHand v0.1.6. Dodaje Delivery Guard 0.3.0, menu kontekstowe Windows i opcjonalne odświeżanie pamięci podręcznej Anthropic. Poprawia akcje folderów Windows oraz wykrywanie nazwanych lub przypiętych rozmów. |
| 0.1.6-win.2 | 22 gru 2026 | Tożsamość marki Freehand DG, ikona Ribbon, podgląd Delivery Guard i przegląd wybranego diffu Git, lepszy wybór plików i Changes punktów kontrolnych, nazwane wersje robocze rozmów oraz opcjonalna instalacja Git for Windows. |
| 0.1.6-win.3 | 24 gru 2026 | Grafika Freehand DG Ribbon na stronach powitalnej, końcowej i w nagłówkach Setup oraz na Setup i dezinstalatorze. Delivery Guard Review akceptuje zapisane odnawialne logowanie ChatGPT w podglądzie offline i odnawia wygasły token przy jawnym Send. Przegląd zachowuje połączenie i konto z podglądu; wylogowanie lub zmiana połączenia przed Send zatrzymuje go zamiast użycia innych poświadczeń. ID instalacji, foldery, skróty i nazwa pliku Setup bez zmian. |
| 0.1.6-win.4 | 24 gru 2026 | Strona powitalna pokazuje dwuwierszowe hasło „Give your AI agents a free hand.” / „Keep the final say.” (po hebrajsku odpowiedni napis). Plik Setup nazywa się `Freehand-DG-Windows-<version>-x64-Setup.exe`; aktualizator nadal akceptuje poprzednią nazwę. Delivery Guard dodaje opcjonalne lokalne polecenia dowodowe: odciski SHA-256 potwierdzeń, rozdzielenie wyniku hosta i decyzji człowieka, oznaczanie nieaktualnych dowodów, lokalny raport gotowy pod PR z podglądem, lokalne kontrole integralności testów (eksperymentalne) i opcjonalne zapisy OffScript od operatora. Pieczęć może wiązać się z potwierdzeniem przeglądu Delivery Guard; w przeciwnym razie jest przechwyceniem stanu (`CAPTURED`). Niekompletne dowody działają w trybie fail closed. Zwijany panel Delivery evidence wyświetla dowody obok rozmowy. |
| [0.2.0-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.1) | 27 gru 2026 | Oparte na Microsoft FreeHand v0.2.0 Preview z natywnym ConPTY. DG używa osobnego profilu `.freehand-dg`. Stare rozmowy pozostają na miejscu bez automatycznego importu. |
| [0.2.0-win.2](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.2) | 28 gru 2026 | Interfejs, podręczniki i sekcja Co nowego są dostępne w dziewięciu językach. Nowe instalacje domyślnie używają osobnego folderu DG. Setup sprawdza aktywne procesy DG. |
| [0.2.1-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.1-win.1) | 2026-12-30 | Bezpieczeństwo Undo, 13 języków, cyfrowo podpisany instalator i niezależny zapis akceptacji. |
| 0.2.2-win.1 | 2026-12-30 | Migracja do Microsoft v0.2.2, 18 języków i ograniczone przechowywanie punktów kontrolnych; zachowano ochronę DG. |
| 0.2.2-win.2 | 2026-12-31 | Powiązanie przeglądów Delivery Guard i przypisanie lokalnych decyzji, potwierdzanie ustaleń, opcjonalne dowody CheckWash i OffScript, poprawka informacji o aktualizacji. |
| 0.2.2-win.3 | 2026-12-31 | Czytelniejsze potwierdzenia Delivery Guard rozdzielają wynik, dokładne pochodzenie lokalnej decyzji i aktualną możliwość zatwierdzenia. Szczegóły techniczne pozostają dostępne, a pasywne odczyty stanu są nadal rejestrowane bez zaśmiecania rozmowy. |
| 0.2.2-win.4 | 2027-01-01 | Dodano arabski i hindi: interfejs pulpitu, podręczniki, historia wydań, dostępność i grafika powitalna obsługują teraz 20 języków. Przeprojektowano ekran wypróbowania Delivery Guard: czytelne karty przykładów, lepsze odstępy, fokus klawiatury i styl zgodny z motywem. Niedostępne polecenia natywne są wyłączane w trakcie okna modalnego i przywracane po jego zamknięciu. |

### Gdzie przechowywane są dane i sekrety

| Lokalizacja | Zawartość |
|---|---|
| `%USERPROFILE%\.freehand-dg\` (lub `%FREEHAND_HOME%`) | Sesje, `config.json` (ustawienia i serwery MCP), `auth.json` (logowania modeli i klucze), `skills\`, `AGENTS.md`, migawki |
| Menedżer poświadczeń Windows, `Freehand/<NAME>` | Sekrety zapisane przez instalator MCP. `config.json` przechowuje wyłącznie `${secret:NAME}` |
| Własny magazyn gh | Token GitHub. Freehand DG pobiera go przez `gh auth token` w razie potrzeby |
| `%APPDATA%\Freehand (Unofficial Windows)\state.json` | Preferencje desktopowe: położenie okna, skróty klawiszowe, `minimizeToTray` |

### Znane ograniczenia

- Powłoką modelu jest Git Bash, więc ścieżki mają postać `/c/...`.
- Trwałe serwery MCP uruchamiają się ponownie przy każdym wywołaniu.
- ACP na Windows zapisuje do klienta blokująco, więc klient, który przestanie czytać, może go zablokować; na Linuksie i macOS jest to wykrywane i kończone.
- W terminalach obsługujących obrazy ze schowka Ctrl+V może dołączyć obraz, jeśli nie jest wklejany tekst. Terminale true-color używają obsługiwanych kolorów.
- Instalator MCP uruchamia kod serwera, więc dodawaj wyłącznie zaufane serwery. Obsługiwane są tylko pakiety stdio i serwery zdalne, a polecenie wywnioskowane z repozytorium może wymagać poprawki.
- Instalacje przez winget mogą wymagać uprawnień Windows, a do wykrycia nowo zainstalowanego narzędzia może być potrzebny restart Freehand DG.
- Status podpisu cyfrowego swojej kompilacji sprawdzaj w notatkach wydania na GitHubie.
- Systemowe okna odzyskiwania są przetłumaczone, ale wyświetlają się od lewej do prawej (aktualizacje mają własne okno). Daty używają formatu angielskiego, a model odpowiada w języku, w którym pisze.

---


**Zaufanie do dystrybucji:** sprawdzaj status podpisu instalatora w notatkach wydania na GitHubie; nie zakładaj, że jest podpisany. Kontrole SHA-256 i SHA-512 weryfikują integralność względem zaufanych metadanych wydania, a nie niezależną tożsamość wydawcy. Poświadczenia Windows korzystają z Menedżera poświadczeń; zapis otwartym tekstem służy wyłącznie do jawnych testów. Zdalne połączenia MCP z poświadczeniami wymagają HTTPS z wyjątkiem lokalnego loopbacku.

## 3. Zalecane przepływy pracy

### 3.1 Praca nad repozytorium GitHub

1. Zaloguj się raz: Ustawienia → **GitHub** → **Zaloguj przez GitHub**. Wpisz pokazany kod i wybierz **Skonfiguruj poświadczenia Git**.
2. Sklonuj repozytorium w terminalu, np. `git clone https://github.com/<owner>/<repo>`.
3. W aplikacji wybierz **Plik → Otwórz folder…** (`Ctrl+O`) i wskaż sklonowany katalog. Odpowiedz na pytanie o zaufanie.
4. Rozpocznij **Nową rozmowę** w tym projekcie i opisz zadanie. Przejrzyj wynik w **Changes**.
5. Użyj menu **Akcje Git…** w przeglądzie obszaru roboczego, aby wykonać commit i push, lub **Commit, push & PR**, aby utworzyć pull request przez `gh`.

```mermaid
flowchart LR
    A["Ustawienia → GitHub:<br/>logowanie, konfiguracja poświadczeń Git"] --> B["git clone"]
    B --> C["Plik → Otwórz folder…"]
    C --> D["Nowa rozmowa:<br/>opisz zadanie"]
    D --> E["Przejrzyj Changes"]
    E --> F["Akcje Git…:<br/>Commit, push & PR"]
```

### 3.2 Dodawanie serwera MCP z rejestru

1. Otwórz Ustawienia → **Serwery MCP** i przewiń do **Dodaj z rejestru / repozytorium**.
2. Wpisz nazwę lub wklej URL repozytorium GitHub, kliknij **Szukaj**, a potem **Wybierz** przy odpowiednim wyniku.
3. Wybierz sposób uruchomienia w **Uruchom przez (Run with)** i uzupełnij wymienione ustawienia.
4. Kliknij **Sprawdź i dodaj…**. Zweryfikuj dokładne polecenie oraz źródło i kliknij **Dodaj i przetestuj**.
5. W nowej rozmowie poproś model o skorzystanie z serwera — sam pobierze listę jego narzędzi.

### 3.3 Instalacja i używanie umiejętności

1. Otwórz Ustawienia → **Umiejętności** → **Zainstaluj…**.
2. Kliknij **Wybierz .zip…**, aby wskazać plik `.zip` umiejętności, lub wklej URL GitHub i kliknij **Odczytaj (Read)**.
3. W podglądzie zaznacz wybrane umiejętności i kliknij **Zainstaluj**. Wybór `.zip` przez **Importuj…** otwiera ten sam podgląd.
4. W rozmowie wpisz `/android-kotlin`, aby poprosić model o użycie umiejętności, albo po prostu opisz zadanie na Androida, a model sam odczyta odpowiednią umiejętność.
5. Aby później usunąć umiejętność, kliknij **Usuń…** obok niej. Po potwierdzeniu usuwany jest cały jej folder.

```mermaid
flowchart TD
    A["Ustawienia → Umiejętności"] --> B{"Źródło"}
    B -- "zip" --> C["Zainstaluj… → Wybierz .zip…"]
    B -- "GitHub URL" --> D["Zainstaluj… → wklej URL → Odczytaj"]
    C --> E["Podgląd: zaznacz umiejętności"]
    D --> E
    E --> F["Zainstaluj"]
    F --> G["Rozmowa: /android-kotlin<br/>lub opisz zadanie"]
```

### 3.4 Pętla przeglądu i poprawek

Freehand DG nie pyta o zgodę przed uruchomieniem poleceń. Kontrolę zachowujesz, przeglądając diff i cofając nieudane tury.

1. Poproś o zmianę, np. „Dodaj testy dla parsera”.
2. Po zakończeniu tury otwórz **Changes** (chip w nagłówku), aby zobaczyć modyfikacje.
3. Przy pliku wybierz **Komentarz / uwaga** i opisz, co należy poprawić. Komentarz trafi do wersji roboczej; dodaj kolejne w razie potrzeby i wyślij.
4. Jeśli tura się nie udała, kliknij **Cofnij te zmiany (Undo these)** lub **Przywróć ten plik… (Revert this file…)**.
5. Powtarzaj, aż diff będzie poprawny, a potem zrób commit.

### 3.5 Utrzymywanie aktualnej wersji

1. Nie musisz nic robić: aplikacja po cichu sprawdza aktualizacje 15 sekund po starcie i co godzinę, gdy jest otwarta, oraz pobiera nowe wydania w tle (oba przełączniki są w Ustawienia → **Ogólne** → **Aktualizacje**). Do natychmiastowego sprawdzenia użyj **Pomoc → Sprawdź aktualizacje…**.
2. Po zakończeniu pobierania nad stopką paska bocznego pojawi się **Aktualizacja gotowa**. Kliknij **Uruchom ponownie, aby zaktualizować** albo zamknij Freehand DG po zakończeniu pracy — instalacja wykona się, gdy usługa w tle będzie mogła bezpiecznie się zatrzymać. Najpierw zapisz wersje robocze i pracę. Przy wyłączonym automatycznym pobieraniu powiadomienie pokaże **Dostępna aktualizacja** z przyciskiem **Pobierz**.
3. Po aktualizacji okno **Co nowego (What's new)** otworzy się raz ze wszystkimi wydaniami i zaznaczonym najnowszym. W każdej chwili możesz je otworzyć ponownie przez **Pomoc → Co nowego**.
4. Aktualną wersję sprawdzisz w **Pomoc → O programie Freehand DG**.

---

## 4. Rozwiązywanie problemów

| Problem | Co wypróbować |
|---|---|
| SmartScreen ostrzega przed instalatorem | Sprawdź status podpisu wydania i sumę SHA-256. Zatrzymaj się, jeśli nie pasują lub Twoja organizacja blokuje instalator. |
| „Git for Windows' bash.exe was not installed” | Zainstaluj Git for Windows albo ustaw `FREEHAND_BASH` na pełną ścieżkę do jego `bash.exe` |
| Nowo zainstalowane przez winget narzędzie nie jest znajdowane | Uruchom ponownie Freehand DG, aby odczytał zaktualizowany PATH |
| Dodany serwer MCP nie odpowiada | Sprawdź jego ustawienia w kroku testu oraz obecność Node.js, uv lub Docker. Usuń go w Ustawienia → **Serwery MCP** i dodaj ponownie |
| Serwer MCP GitHub nie włącza się | Zaloguj się najpierw w Ustawienia → **GitHub**. Jeśli inny serwer nazywa się już `github`, usuń go |
| Freehand DG otwiera się zmaksymalizowany lub na pełnym ekranie mimo braku chęci | Wyłącz opcje w Ustawienia → **Ogólne** → **Uruchamianie**. `F11` zamyka pełny ekran, a cofnięcie maksymalizacji przywraca poprzedni zwykły rozmiar |
| Okno Co nowego znów się otwiera lub chcesz je zobaczyć ponownie | Pojawia się raz po aktualizacji albo ponownie, jeśli przed zamknięciem zaznaczono **Pokaż ponownie przy następnym uruchomieniu**. Zawsze otworzysz je przez **Pomoc → Co nowego** |
| Okno zniknęło po zamknięciu | Zminimalizowało się do zasobnika (domyślnie włączone). Kliknij ikonę w zasobniku lub wyłącz Ustawienia → **Ogólne** → **Minimalizuj do zasobnika przy zamknięciu** |
| Model zmodyfikował niewłaściwe pliki | Użyj **Cofnij te zmiany (Undo these)**, **Przywróć ten plik… (Revert this file…)** albo cofnij się do punktu sprzed jednej z Twoich wiadomości |

---

*Społecznościowa kompilacja dla systemu Windows utrzymywana przez ADADP AI. Brak powiązań z firmą Microsoft.*
