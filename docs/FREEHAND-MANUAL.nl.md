# Freehand DG: overzicht en handleiding

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

Deze handleiding bestaat uit vier delen: wat Freehand DG is, wat de Windows-editie toevoegt, enkele aanbevolen werkstromen en korte aanwijzingen voor probleemoplossing. De handleiding beschrijft upstream FreeHand v0.2.2 en Freehand DG 0.2.2-win.4. Om de taal te wijzigen, ga je naar **Instellingen → Weergave → Taal**, kies je een van de twintig talen en open je **Help → Freehand DG-handleiding** (F1) opnieuw.


> Ongedaan maken en teruggaan met bestandsherstel beschermen al bestaande genegeerde bestanden wanneer Git-negeerregels of branches veranderen. De standaardweergave Wijzigingen toont de inhoud ervan niet. Historische herstelpunten zonder voldoende bewijs behouden onduidelijke bestanden of weigeren herstel; ontbreekt het einde van de beurt, dan wordt herstel geweigerd. Maak een back-up en controleer de voorgestelde wijzigingen voordat je bestanden herstelt. Als vereiste herstelpunten of opgeslagen inhoud niet beschikbaar zijn, wordt bestandsherstel geweigerd voordat bestanden of de gespreksgeschiedenis worden gewijzigd. Herstelpunten kunnen afhankelijk zijn van Git-objecten in het project die bij het opschonen van de repository kunnen verdwijnen; ze zijn geen back-up. In Windows is de wachttijd voor een herstelpunt begrensd op tien seconden. Voltooide herstelpunten die terecht door een geslaagde herstelactie zijn verbruikt, blokkeren een volgende geldige actie Ongedaan maken niet meer. Als de herstelgeschiedenis niet kan worden voltooid, wordt verder bestandsherstel geweigerd; bestanden of de gespreksgeschiedenis kunnen al gewijzigd zijn. Controleer de werkruimte en de geschiedenis voordat je opnieuw iets ongedaan maakt; herhaal het herstel niet. Een push heeft normaal de naam van de huidige branch bij de gekozen remote als bestemming, ook als deze een branch met een andere naam volgt. Expliciete instellingen upstream of tracking worden gerespecteerd. Push- en pull-requestbevestigingen tonen de exacte pushbestemming, en Pull toont de gevolgde branch. Snapshots slaan gangbare gedeeltelijke downloads en afzonderlijke bestanden boven 10 MiB over. Het budget voor gewijzigde inhoud is 100 MiB per beurt; weinig schijfruimte kan toelating van een herstelpunt verhinderen. Per sessie maximaal 100 herstelpunten; geschiedenis verloopt na 30 dagen zonder een nieuwe vastgelegde grens. DG behoudt toelating via geverifieerde bestandshandles, bescherming van genegeerde paden en tegen openbaarmaking, historische herstelcontroles en herstel vanuit voorbereide inhoud. Een verwijderd of verlopen herstelpunt is niet succesvol verbruikt; bij onvoldoende dekking wordt bestandsherstel geweigerd voordat bestanden of gespreksgeschiedenis veranderen.

## Inhoud

1. [Wat Freehand DG is](#1-wat-freehand-dg-is)
2. [Freehand DG voor Windows](#2-freehand-dg-voor-windows-adadpfreehand-dg)
3. [Aanbevolen werkstromen](#3-aanbevolen-werkstromen)
4. [Probleemoplossing](#4-probleemoplossing)

---

## 1. Wat Freehand DG is

Het logo animeert wanneer het venster opent en wanneer je een nieuw gesprek start. Als Windows om verminderde beweging vraagt, wordt in plaats daarvan het statische logo getoond. Je controleert deze voorkeur via Windows-instellingen → Toegankelijkheid → Visuele effecten → Animatie-effecten.

Freehand DG is de door ADADP onderhouden Windows-communitybuild van FreeHand, een agent harness van Microsoft Research. Het geeft een vooruitstrevend model een korte beschrijving van zijn omgeving (ongeveer 200 woorden), één tool (`bash`) en controle over zijn eigen context. Jij vraagt om iets en het model beslist hoe het dat uitvoert: welke bestanden te lezen, welke opdrachten te draaien en wat in het geheugen te bewaren.

Je kunt de DG-desktopapp, de browserinterface en de meegeleverde CLI op drie manieren gebruiken. Wanneer ze met dezelfde DG-gegevensmap worden gestart, delen ze sessies en instellingen. Gebruik de meegeleverde `freehand.exe` van DG als Microsoft FreeHand ook op PATH staat:

- **Desktopapp:** een venster met het gesprek naast panelen voor **Bestanden (Files)**, **Wijzigingen (Changes)**, **Git** en **Voorvertoning (Preview)**, plus een uitschuifbare terminal.
- **Browserinterface:** voer `freehand web` uit om dezelfde interface in een browser op `127.0.0.1` te openen.
- **Terminalinterface:** voer `freehand` uit in een projectmap. `freehand -p "task"` voert één taak uit zonder interactie.

### Hoe een gesprek werkt

```mermaid
flowchart TD
    U["Jij: een verzoek in het gesprek"] --> C["Freehand DG voegt context toe: map, OS,<br/>AGENTS.md, skill-lijst, MCP-servernamen"]
    C --> M["Model"]
    M -- "voert een bash-opdracht uit" --> B["Shell: bestanden, git, tests, builds"]
    B -- "freehand mcp call" --> X["MCP-servers"]
    B -- "leest SKILL.md" --> S["Skills"]
    X --> B
    S --> B
    B -- "uitvoer" --> M
    M -- "antwoord" --> R["Resultaat: antwoord, gewijzigde bestanden, diff"]
    R --> U
```

- **Mappen en projecten.** De zijbalk toont **Projecten**, de mappen waarin je hebt gewerkt met hun sessies. **Gesprekken** bevat sessies zonder project, die draaien in een map die Freehand DG aanmaakt onder `~/.freehand-dg/workspaces/`. De eerste keer dat je in een map werkt vraagt Freehand DG: *"Vertrouw je de bestanden in deze map?"*. Het antwoord bepaalt alleen of het `AGENTS.md`-bestand en de project-skills van die map aan het model worden gegeven.
- **Modellen en diensten.** Je kunt aanmelden met een ChatGPT-abonnement of een API-sleutel gebruiken. Diensten omvatten OpenAI, Anthropic, GitHub Copilot (experimenteel), Amazon Bedrock, Azure, Google Vertex AI en OpenAI-compatibele endpoints en gateways. `/model` of de modelchip naast de verzendknop wisselt van model. Instellingen → **Modellen** beheert opgeslagen verbindingen.
- **Tools.** Het model heeft één tool, `bash`, en bouwt daar alles op wat het nodig heeft. Het bereikt MCP-servers met `freehand mcp tools` en `freehand mcp call`.
- **Skills.** Een skill is een map met een `SKILL.md`. Het model ziet de naam, beschrijving en het pad van elke skill en leest het bestand zodra een taak aansluit. Door `/NAME` te typen vraag je het model die skill te gebruiken.
- **AGENTS.md.** Je eigen `~/.freehand-dg/AGENTS.md` en de `AGENTS.md`-bestanden van een vertrouwde map worden aan het eerste bericht toegevoegd.
- **Geen goedkeuringsprompt.** Freehand DG heeft geen sandbox en vraagt niet om toestemming voordat een opdracht draait. Opdrachten worden uitgevoerd met de rechten van jouw account. Plaats een grens om Freehand DG heen, zoals een container of VM, voor code die je niet vertrouwt. Een `pre_bash`-hook in `config.json` kan opdrachten weigeren en ongedaan maken (undo) kan bestanden terugzetten.

### Wat het kan

- Streamende antwoorden, onderbreken met **Esc** en een nieuw bericht sturen terwijl het model werkt. Dat bericht komt in de volgende beurt of stuurt het lopende antwoord bij op GPT-6-modellen van OpenAI.
- Ongedaan maken (Undo) en terugspoelen (rewind). Vóór elk bericht van jou wordt een snapshot van bestanden gemaakt, en **Deze wijzigingen ongedaan maken (Undo these)** of `/undo` zet ze terug. Herstel vereist een beschikbaar, geldig herstelpunt en opgeslagen inhoud.
- Diff-weergave van wat sinds het laatste bericht is gewijzigd, met **Opmerking / feedback (Comment / feedback)** op een bestand. De opmerking gaat naar je concept, niet rechtstreeks naar het model.
- Ingebouwde Git: status, diff, staging, commits, branches, fetch, pull, push en pull requests met `gh`.
- Worktrees, ingebouwde terminal en voorvertoning van bestanden en lokale sites.
- Sessies: zoeken, hernoemen, vastmaken, archiveren, exporteren als webpagina en prullenbak met herstel.
- Nieuw in v0.1.4: betere wiskunde in antwoorden, bladeren door afbeeldingen in de voorvertoning en behoud van je eigen bewerkingen bij undo en rewind. Met ACP-sessies (`freehand acp`) kunnen editors en andere tools Freehand DG aansturen met eigen MCP-servers per sessie (werkt in de Windows-build vanaf win.2). De browserinterface bewaart het aanmeldtoken niet langer in een cookie: de pagina verwijdert het uit het adres en stuurt het in een header (upstream #289).

### Een gesprek opslaan voordat je een bericht stuurt

Klik op de titel van een nieuw gesprek, druk op **F2** of typ `/rename` om het een naam te geven voordat je iets verstuurt. Het wordt lokaal opgeslagen zonder te verzenden. Als er een nieuwe Git worktree in de wachtrij staat, wis die selectie dan eerst voordat je een onverzonden gesprek hernoemt.

Geef een gesprek een naam of maak het vast, dan verschijnt het in zijn normale sectie in de zijbalk, bij **Zoeken (Search)** en bij **Ga overal (Go anywhere)**. Een onaangeroerd leeg gesprek blijft niet in je geschiedenis staan. Gearchiveerde gesprekken zijn nog steeds vindbaar via zoeken. Een gesprek **Zonder project (No project)** behoudt zijn oorspronkelijke werkmap wanneer je de inhoud kopieert of verplaatst naar een project; open die via **Bestanden → Mapacties → Werkmap openen (Open working folder)**.

### Secties van Instellingen

| Sectie | Waarvoor het dient |
|---|---|
| Algemeen | Gespreksgedrag, editor om bestanden te openen, meldingen en in de Windows-build: minimaliseren naar systeemvak bij sluiten, **Opstarten (Startup)** (gemaximaliseerd of volledig scherm starten) en **Updates (Updates)** (automatisch controleren en downloaden) |
| Weergave | Thema (Systeem, Licht, Donker en in de Windows-build: CAB Parchment en Omarchy), lettertype, dichtheid, taal (twintig talen) |
| Sneltoetsen | Sneltoetsen aanpassen voor veelgebruikte acties |
| Modellen | Standaardmodel, verbindingen en accountaanmeldingen |
| Context | Optioneel automatisch samenvatten van lange gesprekken (standaard uit) |
| MCP-servers | MCP-servers toevoegen, testen en verwijderen |
| Skills | Je skills: installeren, importeren, maken, bewerken, verwijderen |
| GitHub | Windows-build: gh, Git for Windows, GitHub-aanmelding, GitHub MCP-server |
| Gebruik | Geschatte kosten op basis van tokenverbruik |
| Werkruimtes (Workspaces) | Mappen die Freehand DG aanmaakt voor gesprekken zonder project |
| Prullenbak | Verwijderde gesprekken |
| Over | Versie, servicestatus en (in de Windows-build) **Wat is nieuw (What's new)** |
| Freehand DG-handleiding | Windows-build: opent deze handleiding in een eigen venster |

### Sneltoetsen en slash-opdrachten

| Toets (app / browser) | Actie |
|---|---|
| `Ctrl+N` | Nieuwe sessie |
| `Ctrl+O` (app) | Map openen |
| `Ctrl+K` | Ga overal / sessies zoeken |
| `Ctrl+B` | Zijbalk tonen of verbergen |
| `Ctrl+,` | Instellingen |
| `Ctrl+F`, `Ctrl+G` | Zoeken in gesprek, volgende overeenkomst |
| `Alt+1` … `Alt+3` (app) | Panelen Bestanden, Git, Terminal |
| `Enter` / `Shift+Enter` / `Ctrl+Enter` | Verzenden / nieuwe regel / volgend bericht in wachtrij zetten |
| `Esc` | Model stoppen |

| Slash-opdracht | Actie |
|---|---|
| `/new`, `/resume`, `/rename` | Sessie starten, hervatten of hernoemen |
| `/model`, `/effort` | Model of redeneerinspanning wijzigen |
| `/diff`, `/undo` | Wijzigingen bekijken, bestanden terugzetten |
| `/mcp`, `/skills` | Instellingen voor MCP-servers of Skills openen |
| `/login`, `/settings`, `/help` | Aanmelden, Instellingen openen, opdrachten tonen |
| `/NAME` | Het model vragen skill NAME te gebruiken |

De terminalinterface voegt extra toetsen en opdrachten toe, waaronder `/init`, `/review` en `/export`; `?` en `/help` tonen het overzicht.

---


## 2. Freehand DG voor Windows (adadp/freehand-dg)

> Freehand DG is een Windows-editie van Microsoft FreeHand die onafhankelijk wordt onderhouden door ADADP AI LTD. ADADP is niet gelieerd aan Microsoft. Microsoft sponsort of onderschrijft deze editie niet.

Microsoft FreeHand ondersteunt macOS en Linux. De [v0.2.0-preview](https://github.com/microsoft/FreeHand/releases/tag/v0.2.0) bevat ook een officiële native Windows x64-installer, CLI en browserinterface; zie de [Windows-gids](https://github.com/microsoft/FreeHand/blob/v0.2.0/docs/windows.md). Zelf compileren vanuit broncode is optioneel.

Freehand DG 0.2.2-win.4 is een onafhankelijke Windows-editie gebaseerd op upstream v0.2.2. Beide native edities gebruiken Git for Windows zonder WSL. DG voegt de optionele Delivery Guard, verifieerbaar leveringsbewijs en menselijke goedkeuringsregistraties, een interface in twintig talen met ondersteuning voor rechts-naar-links in het Hebreeuws en Arabisch, extra thema's, gelokaliseerde handleidingen en eigen Windows-desktop- en updateverbeteringen toe. Meld DG-specifieke bugs bij [adadp/freehand-dg](https://github.com/adadp/freehand-dg/issues) en Microsoft FreeHand-bugs bij upstream.

**Belangrijk voor upgrades:** Freehand DG 0.2.2-win.4 gebruikt `%USERPROFILE%\.freehand-dg`, gescheiden van `%USERPROFILE%\.freehand` van Microsoft FreeHand. Upgraden vanaf oudere DG-releases start met een nieuw gegevensprofiel, tenzij de nieuwe thuismap al bestaat. Oude gesprekken, concepten, skills, instellingen en aanmeldgegevens worden niet verplaatst of verwijderd. Alleen je opgeslagen desktoptaal en -thema worden overgenomen naar een nog ontbrekende standaard DG-thuismap; bestaande instellingen in de nieuwe map en expliciet overschreven profielen worden niet overschreven. Een lege gesprekkenlijst betekent geen gegevensverlies. Bewaar je oude map en back-up. Een expliciete `FREEHAND_HOME` overschrijft de standaard; laat de twee edities niet naar dezelfde gegevensmap wijzen. De gedeelde map `~/.agents/skills`, Windows Referentiebeheer en externe Git/GitHub-inloggegevens worden niet door deze thuismap geïsoleerd; expliciete niet-standaardprofielen ontdekken geen gedeelde skills.

**Vóór het upgraden vanaf 0.1.6-win.4:** terwijl je nog op je oorspronkelijke DG-installatie met het oorspronkelijke gegevensprofiel werkt, exporteer je benodigde gesprekken naar HTML (inclusief samenvattingen van hostontvangstbewijzen). Gebruik voor verzegeld Delivery Guard-bewijs daarnaast Evidence → Export om het Markdown-rapport op te slaan. Dit zijn referentiekopieën, geen importeerbare profielen of volledige ontvangstbewijslogs; controleer ze vóór het delen. Sluit beide edities af en maak een privé-back-up van de oude gegevensmap en DG-desktopvoorkeuren. Kopieer `auth.json`, inloggegevens of de hele oude map niet naar het nieuwe profiel en richt beide edities niet op dezelfde thuismap. Om terug te rollen sluit je DG af en installeer je de geverifieerde oudere installer opnieuw op zijn oorspronkelijke locatie; bewaar beide gegevensmappen en gebruik de oude map pas nadat je hebt bevestigd dat Microsoft FreeHand deze niet gebruikt. Als je na het upgraden oude gegevens moet raadplegen, bewaar het origineel en test herstel eerst op een aparte kopie. Geteste stappen voor co-existentie en herstel staan in de [controles voor co-existentie en herstel](https://github.com/adadp/freehand-dg/blob/main/docs/EDITION-ACCEPTANCE.md).

### Installatie

1. **Git for Windows is vereist.** Installeer het via de optionele Setup-stap of volg [Git for Windows-configuratie](#git-for-windows-configuratie-vereist) hieronder.
2. **Download** `Freehand-DG-Windows-<version>-x64-Setup.exe` (releases vóór 0.1.6-win.4 gebruikten `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`) en `SHA256SUMS.txt` uit de [nieuwste release](https://github.com/adadp/freehand-dg/releases/latest).
3. **Controleer je download:** voer in PowerShell `Get-FileHash .\Freehand-*-Windows-*.exe` uit en vergelijk de hash met de regel voor dat bestand in `SHA256SUMS.txt`.
4. **Voer de installer uit na verificatie.** Zelfs een digitaal ondertekende installer kan een SmartScreen-waarschuwing geven. Controleer de uitgever, verwachte ondertekeningsstatus en controlesom op de GitHub-releasepagina. Setup biedt een installatie per gebruiker met mapkeuze. In 0.2.2-win.4 gebruikt een nieuwe installatie per gebruiker standaard `%LOCALAPPDATA%\Programs\freehand-dg`. Upgrades behouden een geldige, afzonderlijke DG-installatiemap. Selecteer nooit de Microsoft-map `freehand-desktop`. Meldt Setup een gemengde installatie of onopgeloste oude registratie, stop dan en vraag om hersteladvies; verwijder geen van beide profielen. Voltooi actief werk en sluit Freehand DG af; de achtergrondservice kan actief blijven totdat deze niet meer bezig is. Setup en de deïnstallatie weigeren zolang het eigen uitvoerbare bestand of de backend van DG actief is, in plaats van het afsluiten te forceren.
5. **Start Freehand DG** vanuit het menu Start zodra Git for Windows klaar is en meld je aan. (Upgrades kunnen een bestaande beheerde snelkoppeling behouden als de nieuwe naam al in gebruik is.)

### Git for Windows-configuratie (vereist)

Freehand DG gebruikt zowel **Git** als **Git Bash** voor repositories, het volgen van bestandswijzigingen en shell-opdrachten. Git for Windows is verplicht voor een goede werking van Freehand DG. Een optioneel, standaard niet-aangevinkt selectievakje om Git te installeren verschijnt op de laatste pagina van Setup bij nieuwe installaties wanneer Git ontbreekt. Als je dit ziet, rond Freehand DG Setup af, voltooi de eigen installer van Git en start daarna Freehand DG via het menu Start. Hierbij wordt het WinGet-pakket `Git.Git` uit de officiële `winget`-bron interactief gebruikt zodat je elke optie kunt nakijken, zonder automatische upgrades. WinGet is een catalogus die wordt onderhouden door Microsoft, niet door het Git for Windows-project. Als WinGet niet beschikbaar is, gebruik je de [officiële download van Git for Windows](https://git-scm.com/download/win). Annuleren, offline zijn of overslaan maakt de installatie van Freehand DG niet ongedaan. Installeer Git voordat je Freehand DG gebruikt. Als Git slechts gedeeltelijk is geconfigureerd, volg dan onderstaande richtlijnen in plaats van blind opnieuw te installeren.

Wanneer Git Setup veel keuzes toont, gebruik dan deze aanbevelingen. Exacte benamingen kunnen per versie licht verschillen; zie de [officiële GUI-instellingenreferentie](https://gitforwindows.org/mapping-between-git-installer-gui-settings-and-command-line-arguments.html).

| Setup-pagina | Aanbevolen keuze | Waarom |
|---|---|---|
| Doellocatie / onderdelen | Behoud de standaardlocatie van Git for Windows en de standaardonderdelen, inclusief Git Bash. Snelkoppelingen, Git GUI, bestandskoppelingen en Git LFS zijn optioneel. | Standaarddetectie werkt; WSL-bash is geen vervanging. |
| Standaardeditor | Nano of Visual Studio Code / je favoriete editor als die al is geïnstalleerd. | Kies een editor waarmee je prettig commitberichten schrijft; Vim is niet vereist. |
| Naam van initiële branch | Overschrijven met `main`. | Geldt alleen voor nieuwe repositories; bestaande branches blijven ongewijzigd. |
| PATH | **Git from the command line and also from 3rd-party software** (middelste optie, vereist voor betrouwbaar gebruik van Freehand DG). | Freehand DG heeft `git.exe` op PATH nodig; vermijd het wereldwijd vervangen van Windows-systeemopdrachten door Unix-tools. |
| SSH-uitvoerbaar bestand | Meegeleverde OpenSSH (Bundled OpenSSH). | Werkt zonder aparte SSH-configuratie. Bestaande beheerde SSH-configuraties kunnen externe OpenSSH gebruiken. |
| HTTPS-transport | Native Windows Secure Channel-bibliotheek (Schannel); OpenSSL wordt ook ondersteund. | Gebruikt het Windows-certificaatvertrouwen, vooral handig op zakelijke pc's. Schakel TLS-verificatie nooit uit. |
| Regeleinden | Checkout as-is, commit Unix-style line endings (aanbevolen voor platformonafhankelijke code). | Voorkomt onbedoelde conversies; respecteer altijd `.gitattributes` en projectbeleid van de repository. |
| Git Bash-terminal | MinTTY (standaard) of Windows-console naar voorkeur. | Beïnvloedt alleen je interactieve Git Bash-venster, niet de interne terminal van Freehand DG. |
| Standaardgedrag van `git pull` | Only ever fast-forward (aanbevolen). | Als branches uiteenlopen stopt Git en laat het jou beslissen in plaats van stilzwijgend te mergen of rebasen. |
| Referentiehelper | Git Credential Manager. | Veilige browseraanmelding wanneer nodig. GitHub CLI is afzonderlijk en optioneel; plak nooit geheimen in chats. |
| Extra / experimentele opties | Schakel bestandssysteemcaching in; laat symbolische koppelingen uitgeschakeld tenzij je project ze expliciet vereist en de host ze ondersteunt. Laat experimentele opties op standaard. | Vermijdt onnodige Windows-wijzigingen en extra machtigingsvereisten. |

Sluit je terminal en open hem opnieuw na Git Setup. Controleer in een **nieuw PowerShell-venster**:

```powershell
git --version
where.exe git
```

Open daarna **Git Bash** vanuit het menu Start en voer uit:

```bash
bash --version
git --version
```

Beide controles moeten versienummers afdrukken. Als PowerShell Git niet vindt, voer de Git-installer opnieuw uit en kies de middelste PATH-optie, of raadpleeg je beheerder. Als Git Bash ontbreekt, installeer dan de standaarddistributie van Git for Windows. Herstart Freehand DG en controleer **Instellingen → GitHub → Hulpprogramma's**. Volg het goedgekeurde installatie- en beveiligingsbeleid van je organisatie. De installer en uninstaller van Freehand DG wijzigen of verwijderen nooit bestaande Git-instellingen, repositories, inloggegevens of Git-installaties.

### Hoe updates aankomen

De automatische controle op nieuwe Microsoft-releases (`watch-upstream`) is momenteel uitgeschakeld. Zodra ADADP een DG-release op GitHub publiceert, kan de desktopapp deze controleren en downloaden volgens je instellingen.

```mermaid
flowchart TD
    RL["ADADP publiceert een Freehand DG-release op GitHub"]
    RL --> A["App controleert stil 15 s na opstarten<br/>en elk uur (als de schakelaar aan staat),<br/>of via Help → Controleren op updates…"]
    A --> Q{"Is er een nieuwere<br/>versie?"}
    Q -- "nee" --> Z["Niets wordt getoond<br/>(updatevenster meldt: Je bent up-to-date)"]
    Q -- "ja" --> D{"Achtergronddownload<br/>ingeschakeld?"}
    D -- "nee" --> AV["Melding: Update beschikbaar.<br/>Downloaden"]
    AV --> V
    D -- "ja" --> V["Stille download, SHA-512-controle<br/>met latest.yml"]
    V --> RS["Melding: Update gereed.<br/>Opnieuw opstarten om bij te werken"]
    RS --> IN["Installeert bij herstart of afsluiten<br/>zodra de achtergrondservice kan stoppen"]
    IN --> WN["Eerste start van nieuwe versie:<br/>Wat is nieuw opent eenmaal"]
```

De app leest alleen releases van adadp/freehand-dg en benadert nooit Microsoft-releasefeeds. Vanaf 0.1.5-win.3 werkt de app bij zoals gewone desktopapps: stil controleren en downloaden, met een kleine melding boven de voettekst van de zijbalk zodra de update klaarstaat; **Opnieuw opstarten om bij te werken** installeert hem, en installatie kan ook bij het afsluiten van Freehand DG plaatsvinden. Instellingen → **Algemeen** → **Updates** bevat twee schakelaars (**Automatisch op updates controleren**, **Updates automatisch op de achtergrond downloaden**), beide standaard aan. **Help → Controleren op updates…** opent een eigen updatevenster met de controle, nieuwe versie en notities, downloadvoortgang en **Opnieuw opstarten om bij te werken**.

Met automatisch downloaden uit toont de melding **Update beschikbaar** met **Downloaden**. In het updatevenster bewaart **Later** de gedownloade update tot de volgende herstart of afsluiting. Na een update opent **Wat is nieuw (What's new)** automatisch één keer — hetzelfde venster als **Help → Wat is nieuw**, met alle releases links en de nieuwste geselecteerd (zie onderstaande tabel).

### Freehand DG veilig afsluiten en bijwerken

- **Minimaliseren** (`–`) houdt Freehand DG op de taakbalk. **Sluiten** (`X`) verbergt het venster standaard naar het systeemvak. Klik op het pictogram in het systeemvak om het terug te halen. Als je **Minimaliseren naar systeemvak bij sluiten** uitschakelt onder Instellingen → **Algemeen**, sluit het sluiten van het laatste venster de desktopapp af.
- **Bestand → Freehand volledig afsluiten** (Ctrl+Q) of dezelfde opdracht in het systeemvak slaat concepten op en stopt de inactieve service. Voltooi eerst actieve taken en sluit geïntegreerde terminals; die blokkeren volledig afsluiten.
- De service stopt standaard na **10 minuten inactiviteit**. Ze is niet inactief zolang een gesprekstaak loopt, een terminal openstaat of een Freehand DG-pagina luistert naar updates (inclusief een ander browsertabblad). Het sluiten van het app-venster start geen vaste timer van 10 minuten.
- Rond vóór het bijwerken actieve taken af, sla concepten en terminalwerk op en sluit onnodige terminals en andere Freehand DG-pagina's. Gebruik voor in-app-updates **Opnieuw opstarten om bij te werken**; een gedownloade update kan ook bij afsluiten worden geïnstalleerd. Freehand DG stelt installatie uit als de service bezet is of niet veilig kan stoppen.
- Gebruik voor een handmatige upgrade **Bestand → Freehand volledig afsluiten** of dezelfde opdracht in het systeemvak voordat je de installer start. Stel de upgrade uit als de service nog actief is; beëindig geen proces geforceerd om de waarschuwing te omzeilen.
- **Upgraden naar de op 0.2.0 gebaseerde editie:** lees eerst de melding over de aparte thuismap bovenaan deze sectie. Je oude gegevensprofiel wordt niet automatisch gemigreerd.
- **Oudere installaties.** De bestandsnaam van de installer veranderde in 0.1.6-win.4. Als je 0.1.6-win.2 of eerder draait, maak dan eerst een back-up van je oude profiel en download, controleer en voer daarna handmatig de nieuwste DG-installer uit.

### Wat deze native port anders maakt

- **Git Bash.** Modelopdrachten, `!commands` en hooks draaien in `bash.exe` van Git for Windows. `bash.exe` van WSL wordt nooit gebruikt. Binnen die shell hebben Windows-paden het formaat `/c/...`.
- **ConPTY.** De ingebouwde terminal gebruikt de native Windows ConPTY van upstream, zonder pywinpty. Deze respecteert `FREEHAND_TERMINAL_SHELL`, daarna een ondersteunde `SHELL`, Git Bash, PowerShell en tot slot cmd. Deze gebruikersterminal staat los van de Git Bash-tool van de agent.
- **ACP.** `freehand acp` werkt op Windows net als op Linux en macOS: JSON-RPC over stdin en stdout. Omdat Windows-pipes niet gepolld kunnen worden, leest een achtergrondthread stdin en zijn schrijfacties blokkerend. Python op Windows heeft geen Unix-sockets, dus luistert de broker waarmee de `freehand mcp`-opdrachten van het model met de MCP-servers van de sessie praten op een loopback-poort en draagt elk verzoek een geheim uit de sessiemap. Deze servers starten verborgen in hun eigen procesgroep en worden gestopt met `taskkill /T`.
- **Verborgen consoles.** Achtergrondprocessen (git, bash, hooks, MCP-servers) starten zonder console zodat er geen vensters flitsen. Vanaf win.2 start de desktoplauncher ook volledig zonder console.

### Functies toegevoegd in de Windows-build

| Functie | Waar te vinden | Wat het doet |
|---|---|---|
| GitHub | Instellingen → **GitHub** | **Hulpprogramma's:** toont of gh en Git for Windows zijn geïnstalleerd met hun versies en biedt **Installeren met winget…** na het tonen van de opdracht en bevestiging.<br/>**Account:** **Aanmelden met GitHub** voert `gh auth login --web --git-protocol https` uit. Toont een eenmalige code met **Code kopiëren** en opent github.com/login/device. Na aanmelden biedt het **Git-inloggegevens configureren** (`gh auth setup-git`) en **Afmelden…**.<br/>**MCP:** een schakelaar **GitHub MCP-server toevoegen** voegt `https://api.githubcopilot.com/mcp/` toe. De header is `Bearer ${gh:token}`, zodat Freehand DG het token elke keer bij gh opvraagt en nooit opslaat. |
| MCP-installer | Instellingen → **MCP-servers** → **Toevoegen uit register / repo** | Doorzoekt het officiële MCP Registry of accepteert een GitHub-repository-URL. Ondersteunt npm (`npx`), PyPI (`uvx`), Docker-images en externe servers (streamable HTTP, SSE). Niets draait voordat je bevestigt. |
| Skill-installer | Instellingen → **Skills** → **Installeren…** | Leest een GitHub-repository, een map `tree/<branch>/<path>` of een `.zip`-bestand. Toont de gevonden skills, controleert hun front matter en installeert elke skill volledig in je skills-map zodra je op **Installeren** klikt. |
| Importeren… | Instellingen → **Skills** → **Importeren…** | Voor één enkel `SKILL.md`-bestand. Vanaf win.3 opent het kiezen van een `.zip` hier het voorbeeld van Installeren…. Andere niet-tekstbestanden worden geweigerd met een melding. De naam komt uit de front matter of een slug van de bestandsnaam. |
| Minimaliseren naar systeemvak bij sluiten  |  Instellingen → **Algemeen** | Standaard wordt het venster verborgen in het systeemvak. Klik op het pictogram om het terug te halen; het menu biedt tonen en volledig afsluiten, waarbij concepten worden bewaard en een inactieve service stopt. |
| Over | **Help → Over Freehand DG** | Een eigen venster met de buildversie, upstream-versie en -commit, melding van onofficiële build, auteursrecht en koppelingen naar repository, licentie en meldingen van derden. Volgt thema en taal en sluit met `Esc` of de sluitknop in de titelbalk. |
| Updates | Automatisch; **Help → Controleren op updates…**; Instellingen → **Algemeen** → **Updates** | Controleert stil 15 seconden na opstarten, daarna elk uur zolang open (en na ontwaken uit slaapstand), downloadt op de achtergrond en toont **Update gereed → Opnieuw opstarten om bij te werken** in de zijbalk; kan ook bij afsluiten installeren. **Controleren op updates…** opent het updatevenster (controleren, up-to-date, nieuwe versie en notities, voortgang, herstart of fout). Twee schakelaars, beide standaard aan: automatisch controleren en automatisch downloaden. |
| Opstarten | Instellingen → **Algemeen** → **Opstarten** | Twee schakelaars, beide **standaard uit**: **Freehand DG gemaximaliseerd starten** en **Freehand DG op volledig scherm starten**. Gelden bij de volgende start; het venster opent verborgen in de themakleur en verschijnt zonder flits gemaximaliseerd of op volledig scherm. Sluiten elkaar uit: één inschakelen zet de ander uit (als het instellingenbestand beide aan heeft, wint volledig scherm). `F11` verlaat volledig scherm. Onthoudt de laatste normale vensterpositie en reset een positie op een losgekoppeld scherm. |
| Wat is nieuw (What's new) | Opent zelf bij de eerste start na een update; **Help → Wat is nieuw**; Instellingen → **Over** → **Wat is nieuw** | Venster vormgegeven als Over en het updatevenster (met thema, RTL in het Hebreeuws, zonder flits, sluit met `Esc` of titelbalk). Toont alle releases links, nieuwste bovenaan en geselecteerd; voor de gekozen release toont het twee secties: **wijzigingen van het oorspronkelijke FreeHand** (bij de eerste release op elke upstream-versie) en **wijzigingen van deze Windows-build** (toegevoegd, gewijzigd, opgelost). Ziet er identiek uit bij automatisch openen na een update en vanuit de menu's. **Opnieuw tonen bij volgende start** staat altijd uit bij openen; op elke manier sluiten markeert de notities als gezien en ze komen alleen terug als je het vakje aanvinkt. Een nieuwe installatie toont niets. |
| Freehand DG-handleiding | **Help → Freehand DG-handleiding** (`F1`) of Instellingen → **Freehand DG-handleiding** → **Handleiding openen** | Opent deze handleiding in een eigen venster. Werkt offline: Markdown-viewer en Mermaid-diagrammen zijn meegeleverd in de app en er wordt niets van internet geladen. De inhoudsopgave links en `#`-links scrollen de pagina, weblinks openen in de standaardbrowser en kleuren volgen het appthema (geen witte flits). |
| Hebreeuws | Instellingen → **Weergave** → **Taal** → **עברית** | Vertaalt de interface (zijbalk, instellingen, panelen, knoppen, helpteksten). Namen zoals Freehand DG, MCP, GitHub, Git, gh, `SKILL.md` en `AGENTS.md` blijven in het Engels. App-menu's (File, Edit, View, Window, Help), het systeemvakmenu, update- en hersteldialogen en het venster **Over Freehand DG** volgen de taal en worden direct opnieuw opgebouwd. Vanaf 0.1.5-win.2 loopt de hele pagina van rechts naar links met de zijbalk rechts, met directe omschakeling. Code, paden, terminals en diagrammen blijven links-naar-rechts en elk chatbericht volgt zijn eigen tekst. De handleiding opent in het Hebreeuws (`FREEHAND-MANUAL.he.md`), rechts-naar-links, met terugval op Engels als het bestand ontbreekt. In de modelkiezer en modelchip naast Verzenden behoudt het merkpictogram ruimte vóór de naam in zowel Hebreeuws als Engels. |
| Thema's | Instellingen → **Weergave** → **Thema** | Naast Systeem, Licht en Donker: **CAB Parchment** (warm papierkleurig thema) en **Omarchy (Tokyo Night)** (donkerblauw thema), beide in de kleuren van de ADADP CAB-applicatie. Ze stylen de pagina, Instellingen, uitklapmenu's, de handleiding met diagrammen en Over. |

```mermaid
flowchart TD
    S["Instellingen → MCP-servers →<br/>Toevoegen uit register / repo"] --> Q["Zoek in MCP Registry<br/>of plak GitHub-repository-URL"]
    Q --> C["Kies een server"]
    C --> W["Kies hoe te draaien:<br/>npx, uvx, docker of extern"]
    W --> F["Vul instellingen in; geheimen<br/>gaan in wachtwoordvelden"]
    F --> P{"Runtime geïnstalleerd?<br/>Node.js, uv, Docker"}
    P -- "nee" --> WI["Installeren met winget…<br/>(na bevestiging)"]
    WI --> RV
    P -- "ja" --> RV["Controleren en toevoegen…: exacte opdracht,<br/>bron en waar geheimen worden bewaard"]
    RV -- "annuleren" --> S
    RV -- "Toevoegen en testen" --> ST["Geheimen opgeslagen in Windows<br/>Referentiebeheer als Freehand/NAME"]
    ST --> CF["Server geschreven naar config.json;<br/>alleen geheime namen vermeld"]
    CF --> TT["Test: haal de toollijst van de server op"]
```

### Optionele Anthropic-cacheverversing

Op Windows is betaalde cacheverversing standaard uitgeschakeld. In een gewone Anthropic-sessie kan het verversen van een promptcache tijdens een lange opdracht kosten bij de provider veroorzaken, zelfs als er geen antwoord verschijnt. Het sessietotaal omvat deze kosten en houdt ze afzonderlijk bij. Delivery Guard schakelt zulke verversingen altijd uit.

Om dit in te schakelen voeg je `"cache_keepalive_s": 240` toe aan het bestaande JSON-object in `config.json`. Kies een interval groter dan nul en kleiner dan 300 seconden. Gebruik `0` of `null` om uit te schakelen. Een opgeslagen sessie kan een expliciet interval behouden.

Voorbeeldconfiguratie met cacheverversing uitgeschakeld:

```json
{"cache_keepalive_s": 0}
```

### Delivery Guard 0.3.0

**Begin hier.** Kies **Delivery Guard proberen** voor begeleide, duidelijk gelabelde simulaties van gewijzigde code en een gewijzigde testverwachting. Deze voorbeelden maken geen modelaanroepen, bestanden of leveringsbeslissingen aan. Kies voor een echte review **Mijn wijzigingen reviewen** en selecteer een beschikbare tekstdiff in Git. Bekijk de vereiste, de in te dienen tekst en de route voordat u deze bewust verzendt. Stage de bedoelde wijzigingen voordat u een gestagede diff reviewt.

Kies na een voltooide review **Bewijs bekijken** en maak een seal voor precies dat reviewontvangstbewijs. Formulierfouten behouden de geselecteerde review en ingevulde velden. Aan review gekoppelde goedkeuring, handmatige goedkeuring zonder review en historische beslissingen hebben verschillende labels; een geslaagde controle is geen acceptatie. Als gekoppeld bewijs wijzigt, voer dan een nieuwe review uit en verzegel het nieuwe ontvangstbewijs. De tijd van de laatste controle duidt op een observatie, niet op continue monitoring. Controleer de actuele toestand voordat u beslist. Erkenning accepteert een specifieke bevinding zonder deze op te lossen of de levering goed te keuren. Het optionele commitadvies toont het laatst vastgelegde bewijs en ongeverifieerde dekking, zonder een nieuwe scan in de bevestiging uit te voeren of Git te blokkeren.

[Bekijk reviewdemo](https://freehand.adadp.com/#demo) (35 seconden) · [Bekijk facturatievoorbeeld](https://freehand.adadp.com/#evidence) (42 seconden)

In het facturatievoorbeeld dekt een review `return subtotal + tax`. Iemand verwijdert `+ tax` voordat je het bewijs verzegelt. Delivery Guard detecteert de wijziging en schakelt **Goedkeuring vastleggen (Record approval)** uit. Controleer de bijgewerkte diff en verzegel een nieuw ontvangstbewijs voordat je beslist. Het modelantwoord is gescript; de lokale bewijscontrole draait op een test-Git-project.

**Route en ontvangstbewijs.** De indicator naast Verzenden (Send) toont Gewone chat (Regular chat), beveiligde Review (guarded Review) of lokale Probe, Work of Verify. De uitgaande voorvertoning vermeldt de gekozen verbinding, tijdslimiet en pogingslimiet; de kopregel maakt geen deel uit van de Review-tekst. De host controleert alles opnieuw bij verzenden. Een geblokkeerde of ongeldige opdracht laat je concept ongemoeid. Het ontvangstbewijs scheidt toegestane, gereserveerde en verzonden pogingen, lokale opschoning, waargenomen verbruik en de acceptatiestatus HOLD. Ontbrekend verbruik wordt getoond als Unknown. De Git-actie "Review selected diff" opent een expliciete reviewvoorvertoning; voeg je eis toe en controleer de geselecteerde tekst en zijde vóór verzenden. Als de diff is gewijzigd, ververs en selecteer opnieuw. Kopiëren (Copy) behoudt een bezet concept. Wijzigingen sinds laatste controlepunt (Changes since last checkpoint) vergelijkt met het gesprekscontrolepunt, niet met Git-status; handmatige bewerkingen tellen mee. Gebruik "Git-wijzigingen bekijken" (View Git changes) voor repositorywijzigingen. De weergavenaam Freehand DG wijzigt de bestaande product- of profielidentiteit niet.

Klik op het schild **Delivery Guard** naast **Bijvoegen (Attach)**. Het paneel legt **Probe**, **Review**, **Work** en **Verify** uit. Het schild opent op Probe, een lokale capaciteitscontrole. Kiezen voor `/adadp-delivery-guard` in het slashmenu opent hetzelfde paneel zonder te verzenden. Vouw **Parameters en limieten (Parameters and limits)** uit om beide Probe-vormen te zien. **Voorbeeld invoegen (Insert example)** vult een geschikt leeg invoerveld zonder te verzenden; bewerk het voorbeeld en klik daarna expliciet op **Verzenden (Send)**. Als het veld tekst (zelfs spaties), een bijlage bevat of bezet is, gebruik dan **Kopiëren (Copy)**. Het paneel openen of sluiten activeert Guard nooit en wijzigt je concept niet.

Gebruik Delivery Guard om een plan te beoordelen, gemiste eisen te vinden of een kleine tekstbewerking te testen en verifiëren zonder bestanden te wijzigen. Het is ingebouwd en staat standaard uit. Alleen een opdracht die jij rechtstreeks vanuit het chatveld verzendt, activeert het. Gewone chat verandert niet; elke opdracht geldt voor één beurt.

**Begin met Probe.** Plak één van deze regels op zichzelf. Dit controleert lokale mogelijkheden zonder modelaanroepen. De tweede vorm werkt ook wanneer slashsuggesties niet beschikbaar zijn.

~~~text
/adadp-delivery-guard DG/1 probe
~~~

~~~text
DG/1 invoke=adadp-delivery-guard probe
~~~

**Tekst beoordelen (Review).** Begin de opdracht op het eerste teken, scheid parameters met spaties en plaats je verzoek op de volgende regel. De host stuurt je reviewtekst met vaste instructies, zonder eerdere chat, projectinstructies of bijlagen. Hij gebruikt je gewone Freehand DG-modelverbinding. Er wordt maximaal één modelaanroep gedaan, zonder tools, subagenten, alternatieven of automatische herpogingen. Neem alle benodigde eisen of controlepunten in de tekst op.

~~~text
/adadp-delivery-guard DG/1 mode=review wall=30s calls=1 tools=0 agents=0 require=timer,calls,tools,agents
Ticket IDs must remain exact and distinct. Does this diff meet that requirement?
-Maya=0042
+Maya=42
 Leo=42
~~~

**Inline Work en Verify.** Stuur in een nieuw gesprek eerst Work en daarna Verify als tweede bericht in hetzelfde gesprek. Work vervangt één letterlijke overeenkomst in de aangeleverde tekst en bewaart lokaal in het gesprek een privékandidaat. Verify vergelijkt de opgeslagen kandidaat met de verwachte tekst. Het Verify-voorbeeld bevat de digest voor dit voorbeeld; kopieer voor je eigen tekst de kandidaat-digest uit het Work-ontvangstbewijs. Geen van beide roept een model aan of opent projectbestanden. Plak geen geheimen in deze voorbeelden.

~~~text
/adadp-delivery-guard DG/1 mode=work order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"baseline":"state=draft","find":"draft","replace":"ready","expected":"state=ready"}
~~~

~~~text
/adadp-delivery-guard DG/1 mode=verify order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"candidate":"444cd35535a17281c7002994c0df5f1d131a95415fe9073ddc6a45be050f8828"}
~~~

| Parameter | Betekenis |
|---|---|
| `mode` | `review` om tekst te beoordelen, `work` voor één letterlijke vervanging, `verify` om een opgeslagen resultaat te controleren. |
| `wall` | Tijdslimiet per beurt: positief geheel getal met `s` (seconden) of `m` (minuten). |
| `calls`, `tools`, `agents` | Vermeld alle drie. Gebruik `1/0/0` voor Review en `0/1/0` voor Work of Verify. De enige ingebouwde operatie is de lokale tekstactie, geen toestemming om tools uit te voeren. |
| `order`, `batch` | Alleen vereist voor Work en Verify. Elke naam begint met een ASCII-letter of -cijfer en gebruikt alleen letters, cijfers, underscores of koppeltekens (maximaal 64 tekens). Gebruik dezelfde order, batch en allocation bij het verifiëren van een kandidaat. |
| `allocation` | Vereist voor Work/Verify en vast voor de hele opdracht (order). Drie positieve gehele getallen: totale operatietijd in milliseconden, totaal aantal hostoperaties en maximaal aantal Work-batches. `30000:10:5` betekent 30 seconden, 10 operaties en 5 batches. Work en een nieuwe Verify kosten elk één operatie; een exacte opgeslagen verificatie hergebruiken is gratis. |
| `require`, `tokens` | Optionele `require` in Review somt door komma's gescheiden garanties op die de host moet afdwingen (zoals `timer,calls,tools,agents`). Laat `tokens` weg: harde tokenlimieten worden niet ondersteund. Een niet-beschikbare vereiste garantie retourneert HOLD. |

**Stops en budgetten.** Deze regels gelden voor één order binnen één gesprek, niet voor het hele project. Na twee verschillende herstelacties die de verificatie niet doorstaan, of met twee niet-geverifieerde batches, wordt nieuw Work vastgehouden (held). Bestaande kandidaten kunnen nog worden geverifieerd zolang het budget dit toelaat. De meest verbruikte budgetdimensie waarschuwt bij **70%** en blokkeert nieuw Work bij **85%**. Op de totale tijdslimiet (**100%**) kan de huidige actie niet succesvol afronden. Een uitgeputte operatielimiet blokkeert nieuwe belaste operaties; een uitgeputte batchlimiet blokkeert nieuwe batches, maar geen toegestane Verify. Een exacte opgeslagen verificatie kan altijd worden hergebruikt. Gedeeld Work/Verify over gesprekken heen en projectbrede budgetten worden niet ondersteund.

**Het ontvangstbewijs lezen.** `FINISHED` betekent dat de host de stap voltooide; Verify kan nog steeds een afwijking melden en zelfs een exacte overeenkomst is geen releasegoedkeuring. `HOLD` betekent een ontbrekende voorwaarde of weigering door de host. Controleer de eerste regel, verwijder bijlagen en gebruik dezelfde order, batch en digest voor Verify. Als een persoonlijke skill dezelfde naam heeft, draait geen van beide kopieën; los het naamconflict op voordat je het opnieuw probeert. `TIMEOUT` of `CANCELLED`: wacht op lokale opschoning voordat je opnieuw verzendt — de host kan niet bevestigen wanneer de provider stopte. `BUDGET_STOP`: verifieer waar toegestaan een reeds opgeslagen resultaat in plaats van een geblokkeerde batch opnieuw te proberen. `INCOMPLETE` of `ERROR`: bekijk het ontvangstbewijs; een opgeslagen onderbroken reservering wordt niet gereset bij heropenen. Herhaal ongewijzigd werk niet en start geen nieuwe order enkel om een limiet te resetten.

**Verifieerbaar leveringsbewijs (optioneel, vanaf 0.1.6-win.4).** Deze lokale opdrachten leggen vast wat werd gevraagd, wat werd gecontroleerd en wie besliste. Ze roepen nooit een model of netwerk aan en er wordt niets geschreven totdat je een opdracht verzendt. Elke opdracht produceert een hostontvangstbewijs met een sectie **Evidence** die vingerafdrukken toont; acceptatie blijft op HOLD.

```text
/adadp-delivery-guard DG/1 evidence=seal
{"requirement":"Ticket IDs stay distinct.","scope":"src/","exclusions":"docs/","files":["src/billing.py"]}
```

- `evidence=seal` registreert SHA-256-vingerafdrukken van de vereiste, het opgegeven bereik, de uitsluitingen en de projectstatus (Git HEAD, wijzigingen en geselecteerde bestanden). Voeg `"review":"<run>"` toe om een voltooid Review-ontvangstbewijs te koppelen. De host voltooit een begrensde eerste observatie van de werkruimte voordat het verzoek naar het model wordt verzonden en registreert een afzonderlijke eindobservatie. De deadline voor het model wordt niet verlengd. Verzegeling vereist consistente en volledige observaties aan het begin, aan het einde en bij de verzegeling; wijzigingen tijdens de beoordeling of vóór de verzegeling veroorzaken divergentie, terwijl niet-beschikbare, inconsistente of onvoltooide observaties tot onvolledig bewijs leiden. Goedkeuring van onvoltooid, verouderd, divergent of onvolledig gekoppeld bewijs wordt geweigerd. De aan het model verzonden invoer, de geobserveerde werkruimtestatus en het verzegelde bereik zijn afzonderlijke zaken; een bestand in een verzegeling bewijst niet dat het model dat bestand heeft beoordeeld. Een zelfstandige verzegeling is `CAPTURED`, geen modelbeoordeling.
- `evidence=status` vergelijkt het nieuwste zegel (of `{"seal":"<run>"}`) met de huidige projectstatus en markeert bewijs als **verouderd (stale)** als de commit, werkboom of een beoordeeld bestand is gewijzigd. Voeg `{"requirement":"..."}` toe om te controleren of een eis overeenkomt met het zegel.
- `evidence=approve` met `{"decision":"approved"}` of `{"decision":"rejected"}` registreert een lokale beslissing van de operator afzonderlijk van de uitkomst van de host. Het ontvangstbewijs koppelt de UTC-tijd, de lokale herkomst van de actie, de exacte verzegeling, de gekoppelde beoordeling (indien aanwezig), de bewijsvingerafdruk en de actuele adviesrecords. De identiteit wordt niet onafhankelijk geauthenticeerd; oudere records behouden hun oorspronkelijke toeschrijving. Verouderde, divergente, onvolledige of onvoltooide gekoppelde beoordelingen en onvolledige laatste adviescontroles kunnen niet worden goedgekeurd. Nooit uitgevoerde adviescontroles zijn optioneel. De beslissing geeft geen toestemming voor merges op GitHub.
- Gebruik `evidence=acknowledge` met de exacte `seal`, het `check`-ontvangstbewijs en de `finding`-ID uit `evidence=status`, eventueel met `note`. Erkenning aanvaardt die specifieke geregistreerde bevinding, niet dat deze is opgelost en evenmin dat de levering is goedgekeurd. Een nieuwe controle of verzegeling erft de erkenning niet. Erkenning is optioneel; onvolledige controles blijven goedkeuring blokkeren.
- `evidence=checkwash` voert de bestaande experimentele lokale testintegriteitscontroles uit, niet de native CheckWash-engine. `evidence=checkwashrun` start uitdrukkelijk de meegeleverde CheckWash 0.13.2; geef `{"seal":"<run>","base":"<full base commit>","head":"<full head commit>"}` op of selecteer CheckWash uitvoeren in het bewijspaneel. Hiervoor zijn een actuele verzegeling van een schone Git-status, de exacte onbewerkte gecommitteerde bytes, een niet-leeg bereik met een vooroudercommit en een ondersteunde normale Git for Windows-objectopslag vereist. Beide commit-ID's moeten volledige ID's in kleine letters zijn. De lokale wegwerpkopie sluit genegeerde en niet-gevolgde inhoud uit, gebruikt een opgeschoonde omgeving en een vast Git-pad en uploadt nooit bevindingen. Er gelden een gedeelde deadline van 30 seconden, een limiet van 6.000 objecten/paden, object- en packlimieten van 32 MiB, een uitvoerlimiet van 256 KiB en een limiet van 200 bevindingen. Shallow-, alternate- en promisor-opslag, gekoppelde werkbomen, reparsepunten, submodules, niet-geverifieerde filters of codering, onleesbare invoer en niet-ondersteunde of lege bereiken worden geweigerd of expliciet als onvolledig/niet van toepassing aangemerkt. Een toegelaten maar onvolledig resultaat blokkeert goedkeuring tot een volledige heruitvoering. Een native PASS kan adviesbevindingen bevatten; het uitblijven van bevindingen bewijst geen correctheid of dat het doel is onderzocht.
- `evidence=offscript` importeert een door de operator aangeleverd record dat aan de exacte verzegeling is gekoppeld. De oudere indeling met `commit` en `result` (`PASS` of `FAIL`) wordt nog ondersteund. Het uitgebreidere `record` bevat `base`, `head`, `exit_code`, optioneel `contract_sha256` en `adapter` (schema_version, gate, version, verdict en findings). De werkelijke vingerafdrukken van het record en de adapter worden onderscheiden van de opgegeven externe hashes. De taakonafhankelijke broncodeadapter `scripts/offscript-checkwash-adapter.py --repo CHECKOUT --base BASE --head HEAD` genereert OffScript-protocol v1 (allow/0, flag/1, error/2); taakcontracten worden niet ondersteund. Een gate-uitkomst is geen goedkeuring; de herkomst van de import wordt opgegeven door de operator, niet onafhankelijk geverifieerd. Er is geen blind corpus of scoringsmechanisme inbegrepen.
- Het bewijspaneel biedt dezelfde lokale acties, waaronder native CheckWash en erkenning van bevindingen. Het openen van het paneel, gewone chat, opnieuw afspelen of het importeren van bewijs start de engine nooit. Een lopende controle kan worden geannuleerd zonder ander werk in gesprekken te onderbreken.
- `evidence=export` schrijft een **lokaal PR-klaar rapport** (Markdown), gebonden aan de verzegelde commit, naar de gespreksmap `delivery-guard-evidence/`. Voeg `{"preview": true}` toe om te bekijken zonder te schrijven. Opslaan vereist `"expected_digest"`, de SHA-256 van het weergegeven voorbeeldrapport; als het bewijs na het voorbeeld is gewijzigd, wordt opslaan geweigerd, niets weggeschreven en moet het voorbeeld opnieuw worden opgevraagd, zodat het opgeslagen bestand exact overeenkomt met wat je controleerde. Voeg `{"pull_request":12}` toe om het voor een pull request te labelen; laat dit weg voor een lokaal bestand gebonden aan de commit. Tokens, geheimen en lokale absolute paden worden verwijderd, maar redactie is best-effort: controleer het voorbeeld vóór het delen. Niets wordt ooit naar GitHub geüpload of geschreven.

**Paneel Leveringsbewijs (Delivery evidence).** Open via **Evidence** in de gesprekskop of via **View evidence** op een Delivery Guard-ontvangstbewijs. Het staat naast het zichtbare gesprek, in twintig talen en in alle vier de thema's. Het toont of bewijs actueel, verouderd of onvolledig is, het hostresultaat (Captured of resultaat van de gebonden review) los van jouw beslissing (In afwachting, Goedgekeurd of Afgewezen) en de verzegelde invoer met vingerafdrukken en scope onder **Fingerprints & scope details**. **Advisory checks** (gelabeld **Not approval**) laat je de testintegriteitscontrole draaien en een OffScript-record koppelen. **Check current state**, **New seal...**, **Record approval...**, **Reject...** en **Export...** voeren dezelfde lokale acties uit als getypte opdrachten; **Export...** toont een voorbeeld van het lokale PR-klare rapport vóór opslaan of kopiëren. Goedkeuring en afwijzing worden pas vastgelegd na jouw bevestiging. **View evidence** op een ontvangstbewijs opent het eigen zegel; op een reviewontvangstbewijs opent het het nieuwste daaraan gebonden zegel. Paneelverzoeken en bevestigingen zijn gekoppeld aan hun eigen gesprek en gekozen zegel of review, zodat wisselen nooit bewijs van een ander gesprek of andere selectie toont of wijzigt. Op een reviewontvangstbewijs zonder zegel toont **View evidence** **No seal for this review** en selecteert die review vooraf in het zegelformulier in plaats van een later niet-gerelateerd zegel te tonen. Vóór het eerste zegel toont het paneel de beschikbare reviewontvangstbewijzen om aan te binden.

Bewijs blijft in het gesprek waarin het is verzegeld. Een vingerafdruk bewijst dat de inhoud ongewijzigd is; het is geen goedkeuring.

### Versies en releasegeschiedenis

Een release heet `<upstream version>-win.<n>` met tag `v<version>`. Bijvoorbeeld `0.1.3-win.3` is de derde Windows-build op basis van FreeHand v0.1.3.

| Versie | Datum | Belangrijkste wijzigingen |
|---|---|---|
| 0.1.3-win.1 | 9 dec 2026 | Eerste native Windows-build van FreeHand v0.1.3, met updates vanuit deze repository |
| 0.1.3-win.2 | 9 dec 2026 | Minimaliseren naar systeemvak, Over Freehand DG, Instellingen → GitHub, MCP-installer, skill-installer. Opgelost: flitsend cmd-venster bij start, dubbele modelgroepen, onleesbare uitklapmenu's, skills verwijderen |
| 0.1.3-win.3 | 9 dec 2026 | Importeren… stuurt `.zip` naar de skill-installer en weigert binaire bestanden. CI test de Skills-pagina |
| 0.1.3-win.4 | 9 dec 2026 | **Help → Freehand DG-handleiding** (`F1`) en Instellingen → **Freehand DG-handleiding**: deze handleiding in een offline viewer met diagrammen. Hebreeuws (עברית) onder Instellingen → Weergave → Taal |
| 0.1.4-win.1 | 9 dec 2026 | Gebaseerd op FreeHand v0.1.4: tokencookie-beveiligingsfix, wiskunde en afbeeldingsvoorvertoning, undo met behoud van eigen bewerkingen. Windows-patch geporteerd naar MCP-workers van meegeleverde CLI; `freehand acp` nog niet beschikbaar |
| 0.1.4-win.2 | 9 dec 2026 | `freehand acp` (ACP-sessies) werkt op Windows. Hebreeuws dekt menu's, systeemvak, dialogen en Over, plus 138 interfaceteksten en een Hebreeuwse handleiding (RTL in viewer) |
| 0.1.4-win.3 | 9 dec 2026 | ACP: correcties voor Windows-time-out bij blokkerend schrijven en tests voor processen, paden en vergrendeling; beide upstream ACP-testsuites zijn verplicht in Windows-CI. |
| 0.1.5-win.1 | 10 dec 2026 | Gebaseerd op FreeHand v0.1.5: terugval-contextcompressie, bescherming tegen escape-sequenties en betere muiskopie in terminal, privé `~/.freehand`, MCP- en undo-fixes. Windows-patch geporteerd; thuismap-rechten controle breekt Windows niet meer; Hebreeuws voor compressiemelding |
| 0.1.5-win.2 | 11 dec 2026 | Interfacerelease: handleiding opent donker zonder witte flits, Hebreeuws voor elke tekst, RTL-indeling in het Hebreeuws, thema's CAB Parchment en Omarchy (Tokyo Night) en een gestileerd venster Over |
| 0.1.5-win.3 | 11 dec 2026 | Stille updates (controleren, achtergronddownload, Opnieuw opstarten om bij te werken, installeren bij afsluiten) met twee schakelaars in Instellingen en een updatevenster dat Windows-berichtvensters vervangt. Spatie na pictogram in modelkiezer in het Hebreeuws; breder venster Over zonder knop Sluiten |
| 0.1.5-win.4 | 11 dec 2026 | **Instellingen → Algemeen → Opstarten** (gemaximaliseerd, volledig scherm) en betere vensterpositie; venster **Wat is nieuw** na update en via **Help → Wat is nieuw** met wijzigingen van het oorspronkelijke FreeHand en deze build; bijgewerkte handleiding |
| 0.1.5-win.5 | 12 dec 2026 | Uurlijkse updatecontrole zolang open (voorheen elke 4 uur) en na slaapstand. Intern: overlay-bronvoorbereiding, bronidentiteitscontroles, vastgezette buildtools, conceptpublicatie. Geen wijzigingen in appgedrag |
| 0.1.5-win.6 | 12 dec 2026 | Beveiligingsverharding: externe MCP-servers ontvangen geen inloggegevens op een ander adres of via gewoon HTTP, MCP-server toevoegen installeert exact het bevestigde, strengere skill-import, Windows-geheimen uitsluitend in Referentiebeheer, strikte validatie van updatemetadata en duidelijke meldingen over ongesigneerde installers. Geen nieuwe functies |
| 0.1.5-win.7 | 15 dec 2026 | Repository verhuisd naar **adadp/freehand-windows** (links, Over en update-URL bijgewerkt; geïnstalleerde kopieën blijven bijwerken). **Wat is nieuw** na een update is nu gelijk aan het volledige venster **Help → Wat is nieuw** met alle releases links. Consistente dunne schuifbalken in de hele app |
| 0.1.5-win.8 | 15 dec 2026 | Dunne schuifbalken zonder pijltjes in de hele app. In **Wat is nieuw** sluit de detailschuifbalk aan tegen de vensterrand en heeft de releasenlijst meer ruimte. Windows-hoogcontrastthema's behouden systeemschuifbalken. |
| 0.1.6-win.1 | 20 dec 2026 | Gebaseerd op FreeHand v0.1.6. Voegt Delivery Guard 0.3.0, Windows-contextmenu's en optionele Anthropic-cacheverversing toe. Verhelpt Windows-mapacties en het vinden van benoemde of vastgemaakte gesprekken. |
| 0.1.6-win.2 | 22 dec 2026 | Freehand DG-merkidentiteit, Ribbon-pictogram, Delivery Guard-voorvertoning en review van geselecteerde Git-diff, betere bestandsselectie en controlepunt-Changes, benoemde gespreksconcepten en optionele installatie van Git for Windows. |
| 0.1.6-win.3 | 24 dec 2026 | Freehand DG Ribbon-afbeeldingen op welkomst-, voltooiings- en koptekstpagina's van Setup en op Setup en uninstaller. Delivery Guard Review accepteert opgeslagen vernieuwbare ChatGPT-aanmelding in offline voorvertoning en vernieuwt verlopen token bij expliciete Send. Review behoudt verbinding en account uit voorvertoning; afmelden of wijzigen vóór Send stopt in plaats van andere inloggegevens te gebruiken. Installatie-ID, mappen, snelkoppelingen en Setup-bestandsnaam ongewijzigd. |
| 0.1.6-win.4 | 24 dec 2026 | Welkomstpagina toont tweeregelige slogan "Give your AI agents a free hand." / "Keep the final say." (in het Hebreeuws overeenkomstige belettering). Setup-bestandsnaam wordt `Freehand-DG-Windows-<version>-x64-Setup.exe`; updater accepteert nog steeds de vorige naam. Delivery Guard voegt optionele lokale bewijsopdrachten toe: SHA-256-ontvangstbewijsvingerafdrukken, hostresultaat gescheiden van menselijke beslissing, markering van verouderd bewijs, lokaal PR-klaar rapport met voorbeeld, lokale testintegriteitscontroles (experimenteel) en optionele door de operator aangeleverde OffScript-records. Een zegel kan binden aan een Delivery Guard-reviewontvangstbewijs; anders is het een statusvastlegging (`CAPTURED`). Onvolledig bewijs faalt veilig (fail closed). Inklapbaar Delivery evidence-paneel toont bewijs naast het gesprek. |
| [0.2.0-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.1) | 27 dec 2026 | Gebaseerd op Microsoft FreeHand v0.2.0 Preview met native ConPTY. DG gebruikt het aparte profiel `.freehand-dg`. Oude gesprekken blijven staan zonder automatische import. |
| [0.2.0-win.2](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.2) | 28 dec 2026 | Interface, handleidingen en Wat is nieuw zijn in negen talen beschikbaar. Nieuwe installaties gebruiken standaard een aparte DG-map. Setup controleert op actieve DG-processen. |
| [0.2.1-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.1-win.1) | 2026-12-30 | Veiligheid van Undo, 13 talen, digitaal ondertekende installer en onafhankelijk acceptatierecord. |
| 0.2.2-win.1 | 2026-12-30 | Migratie naar Microsoft v0.2.2, 18 talen en begrensde herstelpuntopslag; DG-bescherming blijft behouden. |
| 0.2.2-win.2 | 2026-12-31 | Koppeling van Delivery Guard-beoordelingen en toeschrijving van lokale beslissingen, erkenning van bevindingen, optioneel CheckWash- en OffScript-bewijs, correctie van updateopmerkingen. |
| 0.2.2-win.3 | 2026-12-31 | Duidelijkere Delivery Guard-ontvangstbewijzen scheiden het resultaat, de exacte herkomst van de lokale beslissing en de actuele mogelijkheid tot goedkeuring. Technische details blijven beschikbaar en passieve statuslezingen blijven geaudit zonder het gesprek te overspoelen. |
| 0.2.2-win.4 | 2027-01-01 | Arabisch en Hindi toegevoegd: de desktopinterface, handleidingen, releasegeschiedenis, toegankelijkheid en welkomstvormgeving ondersteunen nu 20 talen. De Try Delivery Guard-dialoog is vernieuwd met herkenbare voorbeeldkaarten, betere tussenruimte, toetsenbordfocus en thema-afhankelijke styling. Niet-beschikbare native opdrachten worden uitgeschakeld zolang de modale dialoog open is en daarna hersteld. |

### Waar gegevens en geheimen worden bewaard

| Locatie | Inhoud |
|---|---|
| `%USERPROFILE%\.freehand-dg\` (of `%FREEHAND_HOME%`) | Sessies, `config.json` (instellingen en MCP-servers), `auth.json` (modelaanmeldingen en sleutels), `skills\`, `AGENTS.md`, snapshots |
| Windows Referentiebeheer, `Freehand/<NAME>` | Geheimen opgeslagen door de MCP-installer. `config.json` bewaart alleen `${secret:NAME}` |
| Eigen opslag van gh | GitHub-token. Freehand DG vraagt dit op via `gh auth token` wanneer nodig |
| `%APPDATA%\Freehand (Unofficial Windows)\state.json` | Desktopvoorkeuren: vensterpositie, sneltoetsen, `minimizeToTray` |

### Bekende beperkingen

- De shell van het model is Git Bash, dus paden zien eruit als `/c/...`.
- Persistente MCP-servers starten bij elke aanroep opnieuw.
- ACP op Windows schrijft blokkerend naar de client, waardoor een client die stopt met lezen hem kan blokkeren; op Linux en macOS wordt dit gedetecteerd en beëindigd.
- In terminals met ondersteuning voor klembordafbeeldingen kan Ctrl+V een afbeelding bijvoegen wanneer er geen tekst wordt geplakt. Terminals met volledige kleur gebruiken hun ondersteunde kleuren.
- De MCP-installer draait servercode, dus voeg alleen vertrouwde servers toe. Alleen stdio-pakketten en externe servers worden ondersteund, en een uit een repository afgeleide opdracht moet mogelijk worden aangepast.
- Installaties via winget kunnen om Windows-rechten vragen en een herstart van Freehand DG kan nodig zijn om de nieuwe tool te vinden.
- Raadpleeg de GitHub-releasenotities voor de ondertekeningsstatus van jouw build.
- Systeemhersteldialogen zijn vertaald maar worden links-naar-rechts weergegeven (updates hebben een eigen venster). Datums gebruiken het Engelse formaat en het model antwoordt in de taal waarin het schrijft.

---


**Distributievertrouwen:** controleer de ondertekeningsstatus van de installer in de GitHub-releasenotities; ga er niet van uit dat deze ondertekend is. SHA-256- en SHA-512-controles bewijzen integriteit ten opzichte van vertrouwde releasemetadata, geen onafhankelijke uitgeversidentiteit. Windows-inloggegevens gebruiken Referentiebeheer; opslag in platte tekst is uitsluitend voor expliciete tests. Externe MCP-verbindingen met inloggegevens vereisen HTTPS, behalve op lokale loopback.

## 3. Aanbevolen werkstromen

### 3.1 Werken aan een GitHub-repository

1. Meld je eenmalig aan: Instellingen → **GitHub** → **Aanmelden met GitHub**. Voer de getoonde code in en kies **Git-inloggegevens configureren**.
2. Kloon een repository in je terminal, bijvoorbeeld `git clone https://github.com/<owner>/<repo>`.
3. Kies in de app **Bestand → Map openen…** (`Ctrl+O`) en selecteer de kloon. Beantwoord de vertrouwensvraag.
4. Start een **Nieuw gesprek** in dat project en beschrijf de taak. Bekijk het resultaat in **Changes**.
5. Gebruik **Git-acties…** in het werkruimteoverzicht om te committen en pushen, of **Commit, push & PR** om een pull request te openen met `gh`.

```mermaid
flowchart LR
    A["Instellingen → GitHub:<br/>aanmelden, Git-inloggegevens configureren"] --> B["git clone"]
    B --> C["Bestand → Map openen…"]
    C --> D["Nieuw gesprek:<br/>beschrijf de taak"]
    D --> E["Changes bekijken"]
    E --> F["Git-acties…:<br/>Commit, push & PR"]
```

### 3.2 Een MCP-server toevoegen uit het register

1. Open Instellingen → **MCP-servers** en scrol naar **Toevoegen uit register / repo**.
2. Typ een naam of plak een GitHub-repository-URL, klik op **Zoeken** en klik op **Kiezen** bij de gewenste treffer.
3. Kies hoe je wilt draaien onder **Uitvoeren met (Run with)** en vul de vermelde instellingen in.
4. Klik op **Controleren en toevoegen…**. Controleer de exacte opdracht en bron en klik op **Toevoegen en testen**.
5. Vraag het model in een nieuw gesprek om de server te gebruiken; het haalt zelf de toollijst op.

### 3.3 Een skill installeren en gebruiken

1. Open Instellingen → **Skills** → **Installeren…**.
2. Klik op **.zip kiezen…** om een skill-`.zip` te selecteren, of plak een GitHub-URL en klik op **Lezen (Read)**.
3. Vink in het voorbeeld de gewenste skills aan en klik op **Installeren**. Een `.zip` kiezen via **Importeren…** opent hetzelfde voorbeeld.
4. Typ in een gesprek `/android-kotlin` om het model te vragen de skill te gebruiken, of beschrijf gewoon een Android-taak zodat het model zelf een passende skill leest.
5. Om later te verwijderen klik je naast de skill op **Verwijderen…**. Na bevestiging wordt de hele map verwijderd.

```mermaid
flowchart TD
    A["Instellingen → Skills"] --> B{"Bron"}
    B -- "zip" --> C["Installeren… → .zip kiezen…"]
    B -- "GitHub URL" --> D["Installeren… → URL plakken → Lezen"]
    C --> E["Voorbeeld: skills aanvinken"]
    D --> E
    E --> F["Installeren"]
    F --> G["Gesprek: /android-kotlin<br/>of taak beschrijven"]
```

### 3.4 Beoordelings- en herstelcyclus

Freehand DG vraagt geen toestemming voordat het opdrachten draait. Je houdt controle door de diff te bekijken en mislukte beurten ongedaan te maken.

1. Vraag om een wijziging, bijvoorbeeld "Voeg tests toe voor de parser".
2. Open na afloop van de beurt **Changes** (de chip in de kopbalk) om te zien wat veranderde.
3. Kies bij een bestand **Opmerking / feedback** en beschrijf wat anders moet. Je opmerking gaat naar het concept; voeg zo nodig meer toe en verstuur.
4. Als een beurt mislukte, klik op **Deze wijzigingen ongedaan maken (Undo these)** of **Dit bestand terugzetten… (Revert this file…)**.
5. Herhaal tot de diff klopt en commit daarna.

### 3.5 Up-to-date blijven

1. Je hoeft niets te doen: de app controleert stil op updates 15 seconden na opstarten en elk uur zolang open, en downloadt nieuwe releases op de achtergrond (beide schakelaars staan onder Instellingen → **Algemeen** → **Updates**). Gebruik **Help → Controleren op updates…** om direct te controleren.
2. Zodra een download klaar is verschijnt **Update gereed** boven de voettekst van de zijbalk. Klik op **Opnieuw opstarten om bij te werken**, of sluit Freehand DG af zodra je klaar bent: de update wordt geïnstalleerd zodra de achtergrondservice veilig kan stoppen. Sla eerst je concepten en werk op. Met automatisch downloaden uit toont de melding **Update beschikbaar** met **Downloaden**.
3. Na een update opent **Wat is nieuw (What's new)** één keer met alle releases en de nieuwste geselecteerd. Open het op elk moment opnieuw via **Help → Wat is nieuw**.
4. Bekijk welke versie je hebt via **Help → Over Freehand DG**.

---

## 4. Probleemoplossing

| Probleem | Wat te proberen |
|---|---|
| SmartScreen waarschuwt voor de installer | Controleer de ondertekeningsstatus van de release en SHA-256. Stop als ze niet kloppen of als je organisatie de installer blokkeert. |
| "Git for Windows' bash.exe was not installed" | Installeer Git for Windows of stel `FREEHAND_BASH` in op het volledige pad naar zijn `bash.exe` |
| Een nieuw via winget geïnstalleerde tool wordt niet gevonden | Herstart Freehand DG zodat het bijgewerkte PATH wordt opgepikt |
| Een toegevoegde MCP-server reageert niet | Controleer de instellingen in de teststap en of Node.js, uv of Docker geïnstalleerd is. Verwijder onder Instellingen → **MCP-servers** en voeg opnieuw toe |
| De GitHub MCP-server gaat niet aan | Meld je eerst aan onder Instellingen → **GitHub**. Als een andere server al `github` heet, verwijder die dan |
| Freehand DG opent gemaximaliseerd of op volledig scherm terwijl je dat niet wilt | Zet de opties uit onder Instellingen → **Algemeen** → **Opstarten**. `F11` verlaat volledig scherm en herstel uit gemaximaliseerd brengt je vorige normale grootte terug |
| Het venster Wat is nieuw blijft openen, of je wilt het opnieuw zien | Het verschijnt eenmaal na een update, of opnieuw als je **Opnieuw tonen bij volgende start** aangevinkt liet bij het sluiten. Open het altijd via **Help → Wat is nieuw** |
| Het venster verdween bij het sluiten | Het minimaliseerde naar het systeemvak (standaard aan). Klik op het systeemvakpictogram of schakel Instellingen → **Algemeen** → **Minimaliseren naar systeemvak bij sluiten** uit |
| Het model bewerkte de verkeerde bestanden | Gebruik **Deze wijzigingen ongedaan maken (Undo these)**, **Dit bestand terugzetten… (Revert this file…)** of spoel terug tot vóór een van je berichten |

---

*Windows-communitybuild onderhouden door ADADP AI. Niet gelieerd aan Microsoft.*
