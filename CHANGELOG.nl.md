# Wijzigingslogboek

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

Wijzigingen in de onofficiële Windows-build. De eigen wijzigingen van upstream staan in de [changelog van FreeHand](https://github.com/microsoft/FreeHand/blob/main/CHANGELOG.md). Versies hebben het formaat `<upstream>-win.<n>` (zie de README).

## [0.2.2-win.4] - 2027-01-01

- Arabisch en Hindi toegevoegd: de desktopinterface, handleidingen, releasegeschiedenis, toegankelijkheid en welkomstvormgeving ondersteunen nu 20 talen.
- De Try Delivery Guard-dialoog is vernieuwd met herkenbare voorbeeldkaarten, betere tussenruimte, toetsenbordfocus en thema-afhankelijke styling. Niet-beschikbare native opdrachten worden uitgeschakeld zolang de modale dialoog open is en daarna hersteld.
- Het venster Over identificeert Freehand DG als een onafhankelijke Windows-editie onderhouden door ADADP AI LTD, met behoud van Microsoft-vermelding en de verklaring van niet-verbondenheid.

## [0.2.2-win.3] - 2026-12-31

- Duidelijkere Delivery Guard-ontvangstbewijzen scheiden het resultaat, de exacte herkomst van de lokale beslissing en de actuele mogelijkheid tot goedkeuring. Technische details blijven beschikbaar en passieve statuslezingen blijven geaudit zonder het gesprek te overspoelen.
- Behoudt de exact geselecteerde review en formulierinvoer na fouten. Bewijs wordt vernieuwd bij focus en gedetecteerde wijzigingen, toont wanneer het laatst is gecontroleerd en schakelt goedkeuring uit als actualiteit onbekend is. Bestaande beveiligingen voor weigering van reviewgebonden goedkeuring en herstel blijven ongewijzigd.
- Git en Evidence delen één zichtbare zijpaneelruimte. Mijn wijzigingen reviewen opent de bestaande expliciete diff-reviewroute. Een niet-blokkerend commitadvies meldt vastgelegde feiten en ongeverifieerde dekking; het voert geen nieuwe scan in de bevestiging uit, bewijst geen dekking per diff-hunk en handhaaft geen leveringsbeleid.
- Voegt optionele, duidelijk gelabelde begeleide simulaties toe voor gewijzigde code en gewijzigde testverwachtingen, zonder modelaanroepen, projectwijzigingen of opgeslagen beslissingen. Alle achttien talen, vier thema’s en bestaande lokale bewijscommando’s blijven ondersteund.
- Ongedaan maken en terugspoelen met bestandsherstel weigeren nu de hele bewerking wanneer een eerder vastgelegde verwijdering moet worden hersteld, maar een vervangend bestand door de huidige snapshotregels is uitgesloten. Het vervangende bestand, andere bestanden, het gesprek en de checkpointgeschiedenis blijven intact; verplaats het obstakel om herstel mogelijk te maken.

## [0.2.2-win.2] - 2026-12-31

- Goedkeuring gekoppeld aan een beoordeling wacht nu op de eerste begrensde vastlegging van de werkruimte en vereist volledige, consistente observaties aan het begin, aan het einde en bij verzegeling. De modelinvoer, de geobserveerde werkruimte en het verzegelde bereik blijven afzonderlijk; bij ontbrekend of gewijzigd bewijs wordt goedkeuring geweigerd.
- Lokale beslissingen koppelen de exacte verzegeling, beoordeling, bewijsvingerafdruk, UTC-tijd, lokale herkomst van de actie en adviesrecords. De identiteit van de operator wordt niet onafhankelijk geauthenticeerd. Het erkennen van een bevinding is geen oplossing of goedkeuring.
- Voegt optionele native CheckWash 0.13.2 toe voor een uitdrukkelijk geselecteerd schoon bereik van Git-commits en een taakonafhankelijke OffScript-adapter/-import. Resultaten blijven adviserend en lokaal; onvolledige controles blokkeren goedkeuring en het uitblijven van bevindingen toont niet aan dat het doel is onderzocht.
- De Windows-updater koppelt releaseopmerkingen aan de werkelijke doelversie, toont de volledige relevante taalversie en gedeelde details als inerte, leesbare tekst en maakt duidelijk onderscheid tussen de geïnstalleerde en gedownloade versies. De bestaande waarborgen voor ondertekening, Undo en co-existentie blijven behouden.

## [0.2.2-win.1] - 2026-12-30

- Gebaseerd op Microsoft FreeHand 0.2.2 Preview, met opgeslagen toolresultaten, verbeterde verbindingen en aanmelding, terminalverbeteringen en upstream-beveiligingsfixes. Het onafhankelijke DG-profiel, de identiteit en het optionele Delivery Guard-gedrag blijven behouden.
- Voegt Traditioneel Chinees, Indonesisch, Turks, Oekraïens en Vietnamees toe. Interface, native Windows-bediening, handleidingen, releasegeschiedenis, toegankelijkheid en handgeschreven welkomstillustraties ondersteunen achttien talen, waaronder Hebreeuws en Nederlands.
- Snapshots slaan gangbare gedeeltelijke downloads en afzonderlijke bestanden boven 10 MiB over. Het budget voor gewijzigde inhoud is 100 MiB per beurt; weinig schijfruimte kan toelating van een herstelpunt verhinderen. Per sessie maximaal 100 herstelpunten; geschiedenis verloopt na 30 dagen zonder een nieuwe vastgelegde grens.
- DG behoudt toelating via geverifieerde bestandshandles, bescherming van genegeerde paden en tegen openbaarmaking, historische herstelcontroles en herstel vanuit voorbereide inhoud. Een verwijderd of verlopen herstelpunt is niet succesvol verbruikt; bij onvoldoende dekking wordt bestandsherstel geweigerd voordat bestanden of gespreksgeschiedenis veranderen.
- Alleen het gesprek terugspoelen wacht niet op een bestandsscan. Volledig afsluiten bewaart concepten en stopt een inactieve service; lopend werk of terminals verhinderen dit. Het bestaande DG-systeemvak, de updater en aparte installatie-identiteit blijven behouden.
- Integriteit van Delivery Guard-goedkeuring, reviewbinding, betrouwbaarheid bij de eerste poging, erkenning van bevindingen en experimentele integraties blijven afzonderlijke werkstromen; deze release claimt geen oplossing.

## [0.2.1-win.1] - 2026-12-30

- Gebaseerd op Microsoft FreeHand 0.2.1 Preview. Freehand DG behoudt zijn afzonderlijke Windows-gegevensmap, native menu's, updatefeed, negen talen en bestaande Delivery Guard-limieten.
- Voegt Koreaans, Braziliaans-Portugees, Pools en Nederlands toe aan de bestaande negen talen. De interface, native Windows-menu’s en dialoogvensters, toegankelijkheidslabels, handleidingen, versiegeschiedenis en handgeschreven welkomstleuzen ondersteunen nu dertien talen. De taalkeuze toont altijd de naam van de taal in die taal, gevolgd door de Engelse naam.
- Ongedaan maken en teruggaan met bestandsherstel beschermen al bestaande genegeerde bestanden wanneer Git-negeerregels of branches veranderen. De standaardweergave Wijzigingen toont de inhoud ervan niet. Historische herstelpunten zonder voldoende bewijs behouden onduidelijke bestanden of weigeren herstel; ontbreekt het einde van de beurt, dan wordt herstel geweigerd. Maak een back-up en controleer de voorgestelde wijzigingen voordat je bestanden herstelt.
- Als vereiste herstelpunten of opgeslagen inhoud niet beschikbaar zijn, wordt bestandsherstel geweigerd voordat bestanden of de gespreksgeschiedenis worden gewijzigd. Herstelpunten kunnen afhankelijk zijn van Git-objecten in het project die bij het opschonen van de repository kunnen verdwijnen; ze zijn geen back-up.
- Een opname van de werkruimte waarin een inconsistente Git-status of bestandsinventaris wordt vastgesteld, blijft ongeverifieerd. Onvolledig, verouderd of afwijkend reviewbewijs kan nog steeds niet worden goedgekeurd. Deze veiligheidsrelease belooft geen betere goedkeuringspercentages bij de eerste poging of een onafhankelijk geauthenticeerde identiteit van de operator.
- In Windows is de wachttijd voor een herstelpunt begrensd op tien seconden. Voltooide herstelpunten die terecht door een geslaagde herstelactie zijn verbruikt, blokkeren een volgende geldige actie Ongedaan maken niet meer. Als de herstelgeschiedenis niet kan worden voltooid, wordt verder bestandsherstel geweigerd; bestanden of de gespreksgeschiedenis kunnen al gewijzigd zijn. Controleer de werkruimte en de geschiedenis voordat je opnieuw iets ongedaan maakt; herhaal het herstel niet.
- Een push heeft normaal de naam van de huidige branch bij de gekozen remote als bestemming, ook als deze een branch met een andere naam volgt. Expliciete instellingen upstream of tracking worden gerespecteerd. Push- en pull-requestbevestigingen tonen de exacte pushbestemming, en Pull toont de gevolgde branch.

## [0.2.0-win.2] - 2026-12-28

- Voegt Frans, Duits, Italiaans, Japans, Russisch en Spaans toe naast Engels, Hebreeuws en vereenvoudigd Chinees. Kies de taal via Instellingen → Uiterlijk. Hebreeuws behoudt een indeling van rechts naar links; de andere talen worden van links naar rechts weergegeven. De taalkeuze toont altijd de eigen naam van elke taal, gevolgd door de Engelse naam, ongeacht de actieve taal.
- Lokaliseert de interface, Windows-menu's, het systeemvak, dialoogvensters, het updateprogramma en Delivery Guard-berichten in alle negen talen, inclusief dynamische berichten met aantallen en bestandsnamen. Letterlijke opdrachten, projectgegevens, identificatoren en bewijsvingerafdrukken blijven ongewijzigd; taalkeuze wijzigt het geselecteerde model niet en autoriseert geen werk.
- De welkomstslogan gebruikt bij het schrift passende handgeschreven of kalligrafische SVG-afbeeldingen, afgestemd op de websitetekst in alle negen talen en vier thema's. De afbeeldingen worden lokaal meegeleverd; installatie van lettertypen of externe fontaanvragen zijn niet nodig.
- Bevat volledig gelokaliseerde handleidingen en versiegeschiedenis in Wat is nieuw in alle negen talen. Help → Freehand DG-handleiding (F1) opent de handleiding in de gekozen taal; ontbreekt die, dan geeft de app aan dat de Engelse versie wordt getoond in plaats van te doen alsof er een vertaling is. Gelokaliseerde Markdown-changelogs vullen het canonieke Engelse changelog aan.
- Blijft gebaseerd op Microsoft FreeHand v0.2.0 Preview. Git for Windows is vereist; de onafhankelijke Freehand DG-gegevensmap (%USERPROFILE%\.freehand-dg), toepassingsidentiteit, productie-updater en Delivery Guard 0.3.0-beleid blijven ongewijzigd. Delivery Guard is optioneel en standaard uitgeschakeld. Het installatieprogramma blijft onondertekend totdat Azure Artifact Signing is gevalideerd en operationeel is.
- Nieuwe installaties per gebruiker gebruiken %LOCALAPPDATA%\Programs\freehand-dg, afzonderlijk van Microsoft FreeHand. Setup behoudt geldige specifieke upgradepaden, weigert bezette of gemengde locaties en actieve DG-processen, en kan de geverifieerde ontbrekende win.1-registratie vervangen zonder een van beide gegevensprofielen te verwijderen.
- De lintvormige F met schild is vergroot tot de hoogte van de originele FreeHand-F in de zijbalk, het welkomstscherm en de opstartanimatie, met behoud van de vloeiende overgang.
- Versterkt de naamsvermelding van ADADP AI LTD voor de oorspronkelijke Delivery Guard, Windows-verbeteringen, lokalisatie en documentatie. Bron- en geïnstalleerde distributies behouden zowel de MIT-vermeldingen van Microsoft als die van ADADP; de aanbevolen zichtbare naamsvermelding is vrijwillig. De MIT-licentievoorwaarden en rechten van derden blijven ongewijzigd.

## [0.2.0-win.1] - 2026-12-27

Gebaseerd op [Microsoft FreeHand v0.2.0 Preview](https://github.com/microsoft/FreeHand/blob/v0.2.0/CHANGELOG.md).

- Belangrijk voor upgrades: Freehand DG 0.2.0-win.1 gebruikt `%USERPROFILE%\.freehand-dg`, gescheiden van `%USERPROFILE%\.freehand` van Microsoft FreeHand. Upgraden vanaf oudere DG-versies start met een nieuw gegevensprofiel, tenzij de nieuwe thuismap al bestaat. Oude gesprekken, concepten, skills, instellingen en inloggegevens worden niet verplaatst of verwijderd. Alleen je opgeslagen desktoptaal en -thema worden meegenomen naar een nog ontbrekende standaard DG-thuismap; bestaande instellingen in de nieuwe map en expliciet overschreven profielen worden niet overschreven. Een lege gesprekkenlijst betekent geen gegevensverlies. Bewaar je oude map en back-up. Een expliciete `FREEHAND_HOME` overschrijft de standaard; laat de twee edities niet naar dezelfde gegevensmap wijzen. Exporteer vóór het upgraden HTML-gesprekken en verzegelde bewijsrapporten afzonderlijk ter referentie en maak een back-up van het oude profiel. Er is geen automatische import. Zie de handleiding voor veilige terugrolinstructies.
- Gebaseerd op Microsoft FreeHand v0.2.0 Preview. Behoudt de onafhankelijke DG-desktopidentiteit, updater, Engels/Hebreeuwse interface en vier thema's. Git for Windows blijft vereist; de terminal gebruikt native upstream ConPTY in plaats van pywinpty.
- Delivery Guard 0.3.0 blijft optioneel en staat standaard uit, met begrensde Review, deterministische inline Work/Verify en lokaal bewijs. Persistent reasoning wordt niet ondersteund voor begrensde Review. Betaalde Anthropic-cacheverversing blijft standaard uitgeschakeld en is uitgesloten van Delivery Guard.
- Brengt Windows-gespreksdetectie, werkruimte-Changes en Undo, Git, bijlagen, welkomstgereedheid, lokalisatie, desktophelpers en upstream-beveiligingswijzigingen op één lijn. Corrigeert twee altijd-ware asserties in bewijstests. De Hebreeuwse welkomstafbeelding gebruikt Gveret Levin met AI in links-naar-rechtsvolgorde.
- Ongesigneerd totdat Azure Artifact Signing is gevalideerd en operationeel is. OffScript blijft een afzonderlijke pilot; bredere lokalisatie is een aparte werkstroom.

## [0.1.6-win.4] - 2026-12-24

Gebaseerd op Microsoft FreeHand v0.1.6.

- De welkomstpagina van een nieuw gesprek toont de tweeregelige slogan "Give your AI agents a free hand." / "Keep the final say." in het bestaande kleurverloop-lettertype. In het Hebreeuws staat er "תנו לסוכני ה־AI שלכם יד חופשית." / "המילה האחרונה היא שלכם.", en het wisselen van taal schakelt de belettering om.
- Het Windows-installatiebestand heet nu `Freehand-DG-Windows-<version>-x64-Setup.exe`, met het bijbehorende `.blockmap`-bestand. De updater van 0.1.6-win.3 accepteert zowel deze naam als het eerdere `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`. Upgraden naar 0.1.6-win.4: 0.1.6-win.3 werkt automatisch bij naar 0.1.6-win.4. Versies 0.1.6-win.2 en eerder kunnen niet automatisch bijwerken over de hernoeming van het Setup-bestand heen: voer `Freehand-DG-Windows-0.1.6-win.4-x64-Setup.exe` handmatig uit (een upgrade ter plaatse behoudt de bestaande installatiemap en instellingen), of werk eerst bij naar 0.1.6-win.3 en laat daarna automatisch bijwerken. De Windows-build test beide handmatige upgrades ter plaatse — 0.1.6-win.3 naar 0.1.6-win.4 en 0.1.6-win.2 naar 0.1.6-win.4 — met een concept en desktopvoorkeuren die vóór Setup worden klaargezet en erna gecontroleerd. De applicatie-identificatie, profielmappen, uitvoerbare en verwijderbestandsnamen, installatiemap en Publisher blijven ongewijzigd.
- Delivery Guard voegt optionele, expliciet aangeroepen bewijsopdrachten toe (`/adadp-delivery-guard DG/1 evidence=...`). Ze zijn lokaal en deterministisch, roepen nooit een model aan en laten acceptatie op HOLD staan.
- `evidence=seal` legt SHA-256-vingerafdrukken vast van de eis, de beoordeelde revisie (Git-commit, wijzigingen in de werkboom en vermelde bestanden), de scope en de uitsluitingen. Met `"review": "<run>"` bindt het zegel aan een Delivery Guard-reviewontvangstbewijs en legt het dat ontvangstbewijs-ID, de exacte reviewinvoer en het hostreviewresultaat vast (gebonden reviewbewijs). Zonder reviewontvangstbewijs is het een op zichzelf staande statusvastlegging met als hostresultaat `CAPTURED`, nooit `FINISHED`. Het hostresultaat en de menselijke beslissing worden afzonderlijk vastgelegd; `evidence=approve` legt jouw beslissing vast en weigert verouderd bewijs goed te keuren.
- `evidence=status` en latere bewijsontvangstbewijzen markeren bewijs als verouderd (stale) wanneer de commit, de werkboomwijzigingen, een beoordeeld bestand of de eis afwijkt van wat is verzegeld.
- `evidence=export` schrijft een **lokaal PR-klaar rapport** (Markdown) gebonden aan de verzegelde commit, gelabeld voor een pull request wanneer je het nummer opgeeft. Dit is geen GitHub PR Artifacts-integratie: niets wordt geüpload of naar GitHub geschreven. Redactie van geheimen en lokale paden is best-effort, dus bekijk het voorbeeld (`{"preview": true}` of **Export...** in het paneel) en controleer het vóór delen.
- `evidence=checkwash` voert de optionele **lokale testintegriteitscontroles (experimenteel)** uit: overgeslagen tests, tautologische of altijd-ware asserties, verwijderde of verzwakte asserties, gewijzigde verwachte waarden in asserties (bijvoorbeeld `0042` gewijzigd in `42`) en tests zonder asserties. Resultaten zijn `NO_FINDINGS`, `FINDINGS`, `NOT_RUN` of `INCOMPLETE`; nul bevindingen bewijst niet dat tests correct zijn en de echte CheckWash-integratie is nog niet geëvalueerd.
- `evidence=offscript` koppelt een optioneel door de operator aangeleverd OffScript-record met zijn SHA-256, commit-binding en geslaagd/mislukt-resultaat, en markeert het als verouderd wanneer het bij een andere commit hoort. Het is een optioneel door de operator aangeleverd record; herkomst wordt niet onafhankelijk geverifieerd. OffScript zelf wordt niet uitgevoerd; een adapter is uitgesteld tot win.5. Er wordt geen extern corpus meegeleverd.
- De host observeert de werkruimtestatus (Git `HEAD`, de digest van werkboomwijzigingen en een digest van de projectbestanden) rond de start van een Delivery Guard-review en opnieuw wanneer deze eindigt. Deze vastleggingen draaien op de achtergrond, buiten de Delivery Guard-deadline: ze vertragen nooit het starten van de timer, het annuleren van de review of het tonen van het time-outontvangstbewijs. Ze vormen de door de host geobserveerde werkruimtestatus, gescheiden gehouden van de daadwerkelijk beoordeelde tekst (de exacte reviewinvoer die naar het model is gestuurd, vastgelegd op het reviewontvangstbewijs). Wanneer `evidence=seal` aan dat ontvangstbewijs bindt, vergelijkt het de projectstatus op het moment van verzegelen met die review-momentopname. Als het project tussen de review en het verzegelen is gewijzigd (bijvoorbeeld revisie A werd beoordeeld en het bestand werd gewijzigd naar B vóór verzegeling), wordt het zegel gemarkeerd als **afgeweken van de review (diverged from the review)**: het blijft verouderd, wordt niet als actueel voor die review getoond en kan niet worden goedgekeurd als voltooide review ervan. Als de door de host geobserveerde werkruimtestatus bij de start of het einde van de review ontbreekt, niet beschikbaar is of nog niet klaar was bij het verzegelen, is de binding ongeverifieerd en het bewijs onvolledig. Een start-van-review-vastlegging telt alleen als review-tijdstatus als deze was voltooid voordat de review naar het model werd verzonden: de host registreert het tijdstip van vastlegging ten opzichte van verzending en voltooiing, en een vastlegging die later eindigde (bijvoorbeeld nadat de review al was afgerond) is een vertraagde observatie, nooit geverifieerde review-tijdstatus, zodat de binding ongeverifieerd blijft en goedkeuring als voltooide review van die revisie wordt geweigerd. De exacte verzonden tekst blijft onafhankelijk gebonden. Het paneel en het rapport scheiden de **daadwerkelijk beoordeelde tekst** (verzonden naar het model), de **door de host geobserveerde werkruimtestatus** rond de review en de **projectstatus bij verzegeling** (later vastgelegd bij het verzegelen van het bewijs).
- Goedkeuringsbeleid (fail closed): goedkeuring wordt geweigerd zolang het zegel verouderd, afgeweken van de review of onvolledig is, en zolang de meest recent vastgelegde adviescontrole (de lokale testintegriteitscontroles) onvolledig is, totdat die controle opnieuw wordt uitgevoerd zonder onvolledig te zijn. Een adviescontrole die nooit is uitgevoerd blokkeert geen goedkeuring. Een onvolledige adviescontrole blijft als onvolledig gemarkeerd bij statusvernieuwingen. Goedkeuring is altijd een menselijke beslissing.
- Een rapport opslaan vereist `expected_digest`, de SHA-256 van het weergegeven voorbeeldrapport. Als het bewijs sinds het voorbeeld is gewijzigd, wordt opslaan geweigerd, niets weggeschreven en moet het rapport opnieuw worden bekeken; het opgeslagen bestand bestaat exact uit de bekeken bytes.
- **View evidence** op een ontvangstbewijs opent het eigen zegel van dat ontvangstbewijs; op een reviewontvangstbewijs opent het het nieuwste zegel dat aan die review is gebonden. Elk paneelverzoek en elke bevestiging is gekoppeld aan het eigen gesprek en het geselecteerde zegel of de review, zodat een vertraagd antwoord of een bevestiging na het wisselen van gesprek, zegel of review nooit bewijs van een ander gesprek of een andere selectie toont of wijzigt. Op een reviewontvangstbewijs zonder zegel toont **View evidence** **No seal for this review** en selecteert die review vooraf in het zegelformulier, in plaats van een later niet-gerelateerd zegel te tonen. Vóór het eerste zegel toont het paneel de reviewontvangstbewijzen waaraan een eerste zegel kan binden.
- Bewijs faalt veilig (fail closed): een mislukte Git-lezing of een ontbrekend, onleesbaar of niet-UTF-8-testbestand wordt vastgelegd als **onvolledig (incomplete)** in plaats van een lege diff of overgeslagen bestand, en onvolledig bewijs kan niet worden goedgekeurd. Veroudering van een testintegriteitsresultaat vergelijkt zowel de vastgelegde werkboomdigest als de commit.
- Een inklapbaar paneel **Delivery evidence** opent via de knop **Evidence** in de gesprekskop of via **View evidence** op een Delivery Guard-ontvangstbewijs. Het houdt het gesprek ernaast zichtbaar, in het Engels en Hebreeuws en in alle vier de thema's. Het toont of het bewijs actueel, verouderd of onvolledig is, toont het hostresultaat apart van jouw beslissing (in afwachting, goedgekeurd of afgewezen), groepeert vingerafdrukken en scope onder **Fingerprints & scope details**, en biedt de adviescontroles, **Check current state**, **New seal...**, **Record approval...**, **Reject...** en **Export...**. Gewone chat en getypte bewijsopdrachten werken zoals voorheen; goedkeuring is altijd een menselijke beslissing.

## [0.1.6-win.3] - 2026-12-24

Gebaseerd op Microsoft FreeHand v0.1.6.

- Setup toont nu de Freehand DG Ribbon-afbeelding: de welkomst- en voltooiingspagina's gebruiken een Freehand DG-zijbalk, de overige wizardpagina's een Freehand DG-koptekst, en Setup en het verwijderprogramma dragen het Ribbon-pictogram. Wizardtitels, pagina's en de geïnstalleerde weergavenaam luiden Freehand DG.
- Een nieuwe installatie per gebruiker gebruikt nu standaard `%LOCALAPPDATA%\Programs\Adadp\Freehand-DG`. Een bestaande installatie behoudt de vastgelegde map (bijvoorbeeld `%LOCALAPPDATA%\Programs\Freehand (Unofficial Windows)` uit 0.1.6-win.2) en werkt ter plaatse bij.
- De applicatie-identificatie, profielmappen, uitvoerbare bestandsnaam, verwijderbestandsnaam, Setup-bestandsnaam en updatefeed blijven ongewijzigd, zodat een bestaande installatie zijn gegevens en snelkoppelingen behoudt.
- De updater accepteert het installatieprogramma onder zowel de gepubliceerde naam `Freehand-Unofficial-Windows-<version>-x64-Setup.exe` als `Freehand-DG-Windows-<version>-x64-Setup.exe` en weigert elke andere bestandsnaam. Deze release publiceert nog de bestaande naam.
- Delivery Guard Review accepteert een opgeslagen, vernieuwbare ChatGPT-aanmelding in de offline voorvertoning, overeenkomstig Instellingen. Een expliciete Send vernieuwt een verlopen of ontbrekend toegangstoken; als vernieuwen mislukt, stopt de review met HOLD en vraagt om opnieuw te proberen of opnieuw aan te melden.
- Een review behoudt de verbinding en het account uit de voorvertoning. Uitloggen, van account wisselen of verbindingsinstellingen wijzigen tussen voorvertoning en Send stopt met HOLD in plaats van terug te vallen op andere inloggegevens.
- Wijzigingen in ChatGPT-aanmelding en tokenvernieuwingen vanuit gewone chat en Delivery Guard worden geserialiseerd, zodat een vernieuwing nooit een afgemeld account herstelt of hetzelfde refresh token tweemaal verbruikt.
- Het Windows-installatieprogramma blijft ongesigneerd totdat Microsoft Azure Artifact Signing is gevalideerd en geverifieerd.

## [0.1.6-win.2] - 2026-12-22

Gebaseerd op Microsoft FreeHand v0.1.6. Freehand DG is de onafhankelijk onderhouden Windows-editie.

- De repository en productie-updater verhuizen naar `adadp/freehand-dg`. Installatie-identiteit, profielpaden en Setup-bestandsnamen blijven ongewijzigd voor upgrades.
- Nieuwe installaties bieden een optionele, niet-aangevinkte actie om Git for Windows te installeren. Git en Git Bash zijn vereist; updates en stille installaties starten nooit een Git-download.
- Engelse en Hebreeuwse handleidingen leggen aanbevolen keuzes voor Git Setup uit.
- Herstelt de oorspronkelijke Microsoft FreeHand-belettering en penstreekanimatie, met overgang naar de Ribbon-afbeelding en het Freehand DG-woordmerk.
- Het typen van het Delivery Guard-slashcommando opent opdrachthulp zonder te verzenden; een nieuw gesprek kan vóór verzending worden benoemd en opgeslagen.
- Het Delivery Guard-schild opent op de Probe zonder modelaanroep. Het invoerveld toont de werkelijke route en een expliciete controle van wat wordt verzonden.
- Gestructureerde hostontvangstbewijzen en een expliciete actie Review selected diff onderscheiden lokaal bewijs van modeluitvoer.
- Git behoudt geselecteerde bestanden bij vernieuwen; controlepunt-Changes worden onderscheiden van Git-wijzigingen, inclusief niet-beschikbare en lege statussen.
- Duidelijkere kopieer- en verplaatslabels met dezelfde project- en bestandssemantiek.
- Freehand DG krijgt een nieuw Ribbon-pictogram en weergave-identiteit, behoudt de bestaande installatie-identiteit en migreert geschikte beheerde snelkoppelingen zonder niet-gerelateerde koppelingen te overschrijven.

## [0.1.6-win.1] - 2026-12-20

Gebaseerd op [Microsoft FreeHand v0.1.6](https://github.com/microsoft/FreeHand/releases/tag/v0.1.6). Dit is de onofficiële Windows-port; er is geen aparte v0.1.5-win.9 uitgebracht.

- Behoudt de upstream v0.1.6-verharding voor inloggegevens, omleidingen, Git en afhankelijkheden met behoud van Windows-snapshotisolatie.
- Delivery Guard 0.3.0 blijft standaard uitgeschakeld, met expliciete Probe, begrensde Review en deterministische inline Work en Verify.
- Betaalde Anthropic-cacheverversing staat standaard uit op Windows. Gewone sessies kunnen deze via configuratie inschakelen; beveiligde beurten gebruiken haar nooit.
- Changes, individueel bestand herstellen (Revert) en Undo behouden het actieve gesprek en onderscheiden vernieuwingsfouten van een lege lijst.
- Verbindingsgereedheid en achtergrondvernieuwing behouden openstaande projectnavigatie; Weergave wordt bijgewerkt bij wisselen tussen Engels en Hebreeuws.
- Bevat Windows-contextmenu's, consistente slanke schuifbalken en bijgewerkte Engelse en Hebreeuwse gidsen.

### Opgelost
- **Software-update.** Het paneel met releasenotities gebruikt de gedeelde slanke schuifbalk, vrij van de afgeronde kaartrand, en behoudt zijn schuifpositie terwijl de download vordert.
- Het Delivery Guard-schild naast Bijvoegen opent een paneel met voorbeelden, limieten en conceptveilig Kopiëren of Invoegen. Het verstuurt nooit een bericht.
- Plaatsing van Guard-ontvangstbewijzen over geschiedenispagina's en gespiegelde afbeeldings- en Git-bedieningselementen in het Hebreeuws opgelost.
- Werkmap openen (Open working folder) toont de werkmap van het huidige gesprek in Windows Verkenner.
- Gesprekken die je een naam geeft of vastmaakt blijven in de geschiedenis bewaard en zijn vindbaar zonder een bericht te sturen. Dit geldt ook voor eerder opgeslagen namen.
- Git Changes toont niet-gevolgde tekst inline en behoudt de meest recente bestands- en diff-selectie.
- Kopie opslaan (Save a Copy), project kopiëren (Copy) en bevestigd verplaatsen (Move) accepteren absolute Windows-schijfpaden, inclusief spaties en Hebreeuws.

## [0.1.5-win.8] - 2026-12-15

Nog steeds gebaseerd op FreeHand v0.1.5. Deze release verhelpt de stijl en indeling van schuifbalken.

### Opgelost
- **Schuifbalken.** Slanke schuifbalken zonder pijltjes worden nu in de hele app en haar eigen vensters weergegeven, niet alleen in Instellingen. Windows-contrastthema's behouden hun eigen schuifbalken.
- **Wat is nieuw (What's new).** De detailschuifbalk sluit aan tegen de vensterrand, met meer ruimte tussen de releasenlijst en de schuifbalk.

## [0.1.5-win.7] - 2026-12-15

Nog steeds gebaseerd op FreeHand v0.1.5. Een kleine afstemmingsrelease: de repository woont nu in de organisatie `adadp`, het venster Wat is nieuw na een update is het volledige venster en schuifbalken zien er overal hetzelfde uit.

### Gewijzigd
- **Nieuw thuis.** De repository verhuisde van `saharben/freehand-windows` naar [`adadp/freehand-windows`](https://github.com/adadp/freehand-windows). De README, handleidingen, Over, de installatiemelding en het updateadres wijzen daarheen; geïnstalleerde kopieën blijven updates vinden omdat GitHub het oude adres doorverwijst en het app-ID (`io.github.saharben.freehand-windows`) bewust ongewijzigd is, zodat Windows de update nog steeds als dezelfde app herkent.
- **Wat is nieuw na een update.** Dit is nu hetzelfde venster als **Help → Wat is nieuw**: alle releases links, de nieuwste geselecteerd, hetzelfde uiterlijk. Voorheen toonde het alleen releases sinds je vorige versie en zonder lijst.
- **Schuifbalken.** Elke schuifbalk in de app en in haar eigen vensters (Wat is nieuw, de handleiding, Over, het updatevenster) heeft nu de dunne, subtiele stijl uit de Instellingen-navigatie, zonder pijltjesknoppen, in elk thema.
- Tests: de tests voor Over, handleiding, updates, taal en het venster Wat is nieuw volgen de nieuwe eigenaar en het ene venster.

## [0.1.5-win.6] - 2026-12-12

Nog steeds gebaseerd op FreeHand v0.1.5. Een beveiligingsverhardende release: de plekken waar Freehand niet-vertrouwde invoer verwerkt worden strenger gemaakt en de beveiligings- en updatedocumentatie wordt gecorrigeerd. Voegt geen functies toe.

### Beveiliging
- **MCP-servers (extern).** Een externe MCP-server kan je inloggegevens niet meer naar een ander adres sturen. Het berichtadres en eventuele omleidingen moeten op de geconfigureerde oorsprong (schema, host en poort) blijven, adressen met ingesloten gebruikersnamen of wachtwoorden worden geweigerd en verbindingen met inloggegevens vereisen HTTPS (gewoon HTTP wordt alleen geaccepteerd voor een lokaal adres zoals `localhost`). Dit geldt voor zowel streamable HTTP als het oudere SSE-transport. Foutmeldingen en het installatielogboek herhalen geen adressen, headers of geheime waarden meer.
- **Een MCP-server toevoegen vraagt één keer en houdt woord.** Wat geïnstalleerd wordt is exact wat de bevestiging toonde: als details na je controle veranderen, wordt de installatie geweigerd en controleer je opnieuw. De gebruikte registervermelding is de getoonde versie.
- **Skill-archieven.** Het importeren van een skill is strenger: namen die Windows speciaal behandelt (gereserveerde apparaatnamen, afsluitende punten of spaties, alternatieve gegevensstromen, korte `~1`-namen, `.git`), vermeldingen die alleen verschillen in hoofd-/kleine letters of Unicode-vorm, conflicten tussen bestands- en mapnamen, koppelingen en speciale vermeldingen, en een geïnstalleerde skill-map die een koppeling of reparse point is, worden allemaal geweigerd voordat iets wordt uitgepakt. Een voorbeeld verloopt en bij een mislukte vervanging blijft de oorspronkelijke skill behouden.
- **Windows-geheimen.** Geheimen blijven in Windows Referentiebeheer. De platte-tekstopslag op Windows werkt nu alleen wanneer een test er expliciet om vraagt (`FREEHAND_SECRET_STORE=file` samen met `FREEHAND_TEST_FILE_SECRETS=1`); anders meldt Freehand dit, legt uit hoe je overschakelt en wijzigt of verwijdert nooit een bestaand `secrets.json`.
- **Updates.** De updatemetadata moeten exact één installatieprogramma met de verwachte naam, geldige grootte en SHA-512 beschrijven; al het andere wordt niet aangeboden. Als een latere controle mislukt, kan een eerder aangeboden update niet meer worden gedownload uit ongecontroleerde gegevens.

### Gewijzigd
- **Releasecontroles.** De build weigert een `latest.yml` of `SHA256SUMS.txt` die niet exact overeenkomt met wat we publiceren, en een productierelease kan alleen vanaf de standaardbranch draaien (de dagelijkse upstream-watcher blijft werken).
- **Documentatie.** De README, de handleidingen (Engels en Hebreeuws), SECURITY.md en de installatiemelding vermelden nu duidelijk dat installatieprogramma's nog niet digitaal ondertekend zijn, dat agentopdrachten met de rechten van je account zonder sandbox draaien, hoe automatische updates werken en hoe je een kwetsbaarheid privé meldt.
- Tests: unit-tests voor oorsprong, omleidingen, HTTPS en geheimredactie bij externe MCP, verificatie van MCP-bevestigingssnapshot, paden, apparaatnamen, conflicten en verloop bij skill-archieven, bescherming van de Windows-geheimenopslag en validatie van updatemetadata.

## [0.1.5-win.5] - 2026-12-12

Nog steeds gebaseerd op FreeHand v0.1.5. Eén kleine wijziging in de app (de updatecontrole draait nu elk uur) en verder een release achter de schermen rond het voorbereiden, controleren en publiceren van de Windows-build.

### Gewijzigd
- **Updates worden elk uur gecontroleerd terwijl Freehand openstaat** (voorheen elke vier uur), zodat een nieuwe versie verschijnt zonder de app opnieuw te starten. De eerste stille controle blijft 15 seconden na opstarten en ook na ontwaken uit de slaapstand wordt gecontroleerd als de laatste controle een uur geleden was. De controles volgen de schakelaar **automatisch controleren**, overlappen nooit een controle of download, stoppen definitief zodra een update is gedownload en klaarstaat (de melding **Opnieuw opstarten om bij te werken** verschijnt eenmaal, niet herhaaldelijk), melden niets wanneer offline en proberen het volgende uur opnieuw, en hun timers houden de app niet actief. Een reeds aangeboden update (met automatisch downloaden uit) blijft zichtbaar bij latere controles. Het interval is een constante in `overlay/desktop/windows/updater.js` (`EVERY_MS`) die tests kunnen overschrijven.
- **Bronvoorbereiding.** Bestanden die de port toevoegt staan nu in `overlay/` en één kleinere integratiepatch wijzigt de bestanden van upstream. `scripts/prepare-source.js` past beide strikt toe en weigert onveilige overlay-paden voordat iets wordt gekopieerd: paden buiten de checkout, symbolische koppelingen, `.git` en 8.3-korte namen zoals `GIT~1`, Windows-apparaatnamen (`CON`, `NUL`, `CONIN$`, `COM¹` en de rest, ook met spaties vóór de extensie) en namen die alleen in hoofd-/kleine letters verschillen. Behalve de updatecontrole hierboven is de voorbereide broncode identiek aan de vorige build (de boom van win.4 was `888b1e1b2cf321c2d4785a171c6393a429a54b44` voor upstream v0.1.5; die van deze release is `224c7233e83fccd2e5c8cba729d4aeeca6dc6895`).
- **Controles vóór en tijdens de build.** Een snelle Linux-preflight draait eerst (releasenotities, bronvoorbereiding, syntaxiscontroles, tests van onze eigen scripts). De Windows-build stopt tenzij zijn eigen kloon van de upstream-tag en zijn voorbereide boom exact overeenkomen met wat de preflight zag.
- **Vastgezette buildtools.** De Windows-runnerimage, Node.js, uv, Python en PyInstaller zijn vastgezet op exacte versies en die versies worden gelogd.
- **Publiceren.** Een release wordt aangemaakt als concept (draft), van elk geüpload bestand worden naam, grootte en SHA-256 gecontroleerd tegen de gebouwde bestanden en pas daarna wordt gepubliceerd en als Latest gemarkeerd. Een mislukte run meldt wat GitHub over de release bevestigt in plaats van te gissen, en een bestaande release of Git-tag wordt nooit overschreven.
- **Upstream-watcher.** Een mislukte releaselookup stopt nu de run in plaats van te worden gelezen als "geen releases"; een achtergebleven conceptrelease stopt de dagelijkse controle en opent (of werkt bij) één tracking-issue in plaats van stil te falen.
- Tests: de uurlijkse controle in `tests/desktop_update_window_windows.js` (gesimuleerde timers: interval, schakelaar, geen overlap, stoppen na download, stille fouten, slaapstand), `scripts/prepare-source.test.js`, `source-identity.test.js`, `publish-release.test.js`, `report-draft-issue.test.js` (met een nep-`gh`) en extra gevallen in `next-version.test.js`.

## [0.1.5-win.4] - 2026-12-11

Nog steeds gebaseerd op FreeHand v0.1.5.

### Toegevoegd
- **Opstartopties.** **Instellingen → Algemeen → Opstarten** heeft twee schakelaars, beide standaard uit en bewaard voor de volgende start: **Freehand gemaximaliseerd starten** en **Freehand op volledig scherm starten**. Ze kunnen niet allebei tegelijk gelden: één inschakelen schakelt de andere uit, en als een handmatig bewerkt `state.json` beide aan heeft, wint volledig scherm. Het venster wordt nog steeds verborgen aangemaakt in de themakleur en pas getoond zodra de pagina is getekend, al gemaximaliseerd of op volledig scherm, zonder flits. F11 verlaat volledig scherm.
- **Venster Wat is nieuw (What's new)**, gemodelleerd naar het dialoogvenster Wat is nieuw van ADADP CAB. Opent automatisch bij de eerste start na een update (even nadat het venster verschijnt) en via **Help → Wat is nieuw** (en Instellingen → Over → Wat is nieuw). Vormgegeven zoals Over en het updatevenster: met thema, rechts-naar-links in het Hebreeuws, zonder flits, zonder knop Sluiten (Esc en de titelbalk sluiten het).
  - Voor elke release sinds je vorige versie toont het twee secties: **wijzigingen van het oorspronkelijke FreeHand** (releasenotities van microsoft/FreeHand, getoond bij de eerste release gebaseerd op elke upstream-versie) en **wijzigingen van deze Windows-build**: toegevoegd, gewijzigd, opgelost. Via het menu worden alle releases getoond. De versies staan in een kolom naast de notities, net als in CAB.
  - De notities staan in `whatsnew/releases.json` in deze repository, in het Engels en Hebreeuws, en worden tijdens de build in de app gekopieerd; `scripts/check-whatsnew.js` laat de build falen als het bestand niet overeenkomt met dit wijzigingslogboek.
  - Het selectievakje onderaan **Opnieuw tonen bij volgende start** staat elke keer dat het venster opent uit, zoals in CAB. Het venster op welke manier dan ook sluiten registreert dat de notities van deze versie zijn gezien, zodat ze eenmaal verschijnen; eerst het vakje aanvinken laat ze bij de volgende start opnieuw verschijnen.
  - Een installatie zonder vastgelegde vorige versie (0.1.5-win.3 hield die niet bij) wordt beschouwd als afkomstig van 0.1.5-win.3; een nieuwe installatie toont niets.

### Gewijzigd
- **De vensterpositie wordt beter onthouden.** De opgeslagen positie wordt gecontroleerd tegen aangesloten beeldschermen (een venster op een losgekoppeld scherm opent op het hoofdscherm en een venster groter dan het scherm wordt verkleind), en bij sluiten wordt de positie als normaal venster onthouden zodat uit maximalisatie of volledig scherm gaan het venster op zijn vorige plek terugbrengt.
- **De Freehand-gids** (Engels en Hebreeuws) behandelt nu de update-instellingen, het updatevenster en de melding, de modelkiezer, Over, de opstartopties en Wat is nieuw.
- Tests: `tests/desktop_startup_windows.js` en `tests/desktop_whatsnew_windows.js` (de twee opties en hun uitsluiting, opgeslagen positie, wanneer Wat is nieuw verschijnt en wat het vakje doet, het venster, de notities in beide talen) en `scripts/check-whatsnew.test.js`. De installer-smoketest maakt opnamen van de twee nieuwe schakelaars, Wat is nieuw in het Hebreeuws en Engels, en start de app gemaximaliseerd en op volledig scherm (met een vastgelegde eerdere versie zodat Wat is nieuw automatisch opent).

## [0.1.5-win.3] - 2026-12-11

Nog steeds gebaseerd op FreeHand v0.1.5.

### Toegevoegd
- **Updates zoals desktopapps dat doen.** Freehand controleert stilletjes bij opstarten en elke vier uur op een nieuwe release, downloadt die op de achtergrond en toont vervolgens een kleine melding boven de voettekst van de zijbalk: **Update gereed** met **Opnieuw opstarten om bij te werken**. De update wordt (stilletjes) geïnstalleerd wanneer je erop klikt of wanneer je Freehand afsluit. Geen berichtvenster onderbreekt je werk.
  - **Instellingen → Algemeen → Updates** bevat twee schakelaars, beide standaard aan en bewaard voor de volgende start: **Automatisch op updates controleren** en **Updates automatisch op de achtergrond downloaden**. Met downloads uit toont de melding **Update beschikbaar** met **Downloaden**.
  - **Het updatevenster.** **Help → Controleren op updates…**, **Controleren op updates…** in het systeemvak en **Controleren op updates…** in Instellingen openen een venster vormgegeven als Over, in het thema en in het Hebreeuws rechts-naar-links, zonder flits. Het toont controleren, up-to-date, een update met versie en notities (**Downloaden**, **Later**, **Releasenotities**), de downloadvoortgang, **Opnieuw opstarten om bij te werken**, of wat misging met **Opnieuw proberen** en **Downloadpagina openen**. Het vervangt de systeemberichtvensters uit de oude flow, inclusief de terugval "handmatig installeren".
  - Het installatieprogramma draait pas wanneer de lokale service inactief is: deze wordt eerst gestopt (concepten worden opgeslagen), omdat het installatieprogramma hem moet vervangen. Als er taken draaien, meldt **Opnieuw opstarten om bij te werken** dit en blijft de update bewaard; afsluiten laat hem dan voor de volgende keer liggen.
  - Releases worden precies zoals voorheen gevonden (de GitHub-releases van deze repository, `latest.yml`, SHA-512 van het installatieprogramma), zodat 0.1.5-win.2 en oudere builds deze release via hun oude flow ontvangen.
- Tests: `tests/desktop_update_window_windows.js` (de schakelaars en hun standaardwaarden, het schema, elke status, installeren bij herstart of afsluiten alleen wanneer de service inactief is, het updatevenster en dat een win.2-build deze release vindt). De Hebreeuwse smoketest legt het updatevenster in elke status in het Engels en Hebreeuws, de paginamelding en de schakelaars vast, en controleert of het uitschakelen van een schakelaar in `state.json` bewaard blijft.

### Opgelost
- **Hebreeuws: de modelkiezer had geen spatie tussen het pictogram en de naam van een model** (in de modellijst en op de chip in het invoerveld). Het pictogram werd geraakt door een links-naar-rechtsregel bedoeld voor code, waardoor de marge aan de verkeerde kant viel. Nu blijft de spatie in beide richtingen behouden; Engels blijft ongewijzigd.

### Gewijzigd
- **Over is breder (740 px) en heeft geen knop Sluiten.** Elke regel past zonder één of twee woorden naar een volgende regel af te breken (de disclaimer heeft één zin per regel), in het Engels en Hebreeuws; het venster past zijn hoogte aan de inhoud aan. `Esc` en de sluitknop van de titelbalk sluiten het.
- Hebreeuwse disclaimer herschreven zodat de twee Latijnse namen niet meer over de regelgrens in elkaar overlopen.

## [0.1.5-win.2] - 2026-12-11

Nog steeds gebaseerd op FreeHand v0.1.5. Deze release draait om de interface.

### Opgelost
- **De Freehand-gids flitst niet langer wit in de donkere modus.** Het handleidingvenster opende eerder wit en werd een seconde later donker. Nu opent het verborgen in de achtergrondkleur van het thema, ontvangt het thema, palet, taal en richting via zijn adres zodat ze vóór de eerste weergave in `<head>` staan (`desktop/windows/shared/boot.js`), en verschijnt het bij `ready-to-show`. Het hoofdvenster en het nieuwe venster Over openen op dezelfde manier in de achtergrondkleur van het thema.

### Toegevoegd
- **Rechts-naar-links-indeling in het Hebreeuws.** Met Hebreeuws gekozen wordt de hele pagina rechts-naar-links opgemaakt (`<html dir="rtl" lang="he">`) en schakelt direct om bij taalwissel zonder herladen. Engels blijft ongewijzigd.
  - De stylesheets gebruiken logische eigenschappen (`margin-inline-start`, `inset-inline-end`, `border-inline-start`, `text-align: start`, …) in plaats van links en rechts, zodat één stylesheet beide richtingen bedient. Een klein `rtl.css` regelt de rest: het spiegelt de zijbalk en richtingspictogrammen (chevrons, terug, paneel), schakelaars, uitklappijlen en de smalle-schermzijbalk.
  - Code, paden, terminals, diffs, Mermaid-diagrammen, toetsen en modelnamen blijven links-naar-rechts. Chatberichten en invoervelden volgen hun eigen tekst (`unicode-bidi: plaintext`), zodat een Engels antwoord links-naar-rechts blijft.
  - `direction.js` stelt taal en richting vóór de eerste weergave in zodat de pagina niet verspringt.
- **Overal Hebreeuws.** Elke zichtbare tekst van de webinterface en desktopshell heeft nu Hebreeuws, inclusief lange uitleg. Dat zijn 60 nieuwe woordenboekitems (plus 8 herzien), 102 Hebreeuwse patronen voor samengestelde berichten (aantallen, namen, paden) en 32 nieuwe desktopshell-teksten (venster Over, updaterfouten, geluidsnamen). Namen zoals Freehand, MCP, GitHub, Git, gh, `SKILL.md` en modelnamen blijven in het Engels, en paden en namen binnen een Hebreeuwse zin worden geïsoleerd zodat ze niet omdraaien. Nieuwe test: `tests/web_hebrew_complete.js` faalt als enige tekst van de interface of shell geen Hebreeuws heeft.
- **Twee thema's: CAB Parchment en Omarchy (Tokyo Night)**, in de kleuren van de ADADP CAB-applicatie. Ze staan onder Instellingen → **Weergave** → **Thema** (in het Hebreeuws: קלף CAB, Omarchy (לילה בטוקיו)) en stylen de pagina, uitklapmenu's en hun opties, Instellingen, de Gids met Mermaid-diagrammen en Over. Elk venster opent met de eigen achtergrondkleur van het thema.
- **Over Freehand is een eigen venster**, vormgegeven als de Gids in plaats van een native berichtvenster: versie, upstream-versie en -commit, melding van onofficiële build, auteursrecht (ADADP AI LTD) en koppelingen naar de repository, licentie en meldingen van derden. Het volgt het thema, opent zonder flits, staat in het Hebreeuws rechts-naar-links bij Hebreeuws als taal en sluit met `Esc` of **Sluiten**.

### Gewijzigd
- Instellingen → **Weergave** → **Thema** is een uitklapmenu (Systeem, Licht, Donker, CAB Parchment, Omarchy).
- CI: de Hebreeuwse smoketest controleert ook of de pagina rechts-naar-links is met code links-naar-rechts, of de Gids donker opent en of Over in het Hebreeuws opent en met Esc en Sluiten sluit, en legt Instellingen, beide nieuwe thema's en Over in het Hebreeuws en Engels vast. `tests/desktop_themes_windows.js` controleert de thema's, de flitsvrije vensteropties en dat er geen fysieke left/right meer in de stylesheets staat.

## [0.1.5-win.1] - 2026-12-10

### Gewijzigd
- **Gebaseerd op FreeHand v0.1.5** (microsoft/FreeHand, een pre-release): een laatste-redmiddel-contextcompressie wanneer automatische samenvattingen uit staan, verwijdering van terminalbesturingstekens uit wat de terminalinterface toont, kopiëren met de muis in de terminal met behoud van de geschreven tekst, `~/.freehand` (`FREEHAND_HOME`) privé gehouden (0700), herstart van persistente MCP-servers na een crash met melding van socketfouten als berichten, undo van een hoofd-/kleine-letter-hernoeming en opgeloste verouderde snapshot-`index.lock`.
- De Windows-patch is hiernaar geporteerd. Twee conflicten, beide handmatig opgelost:
  - `mcp.py`: het TCP-loopback-brokeradres (`tcp:127.0.0.1:<port>:<secret>`) blijft behouden in het herschreven `_sock_call` van upstream, met de time-outcontrole en het verpakken van time-outs en socketfouten als `McpError`. De verborgen start, de `npx.cmd`-zoekopdracht en `${secret:}`/`${gh:token}`-afhandeling blijven ongewijzigd; de herstarte persistente server start met dezelfde verborgen start. (De persistente proxy zelf blijft POSIX-only: die vereist een Unix-socket.)
  - `snapshots.py`: de lock-shim (`fcntl` op POSIX, `msvcrt` op Windows) en de verborgen `git`-start blijven behouden in de nieuwe `_git`/`_locked`, die nu ook een verouderde `index.lock` opruimen zolang het slot wordt vastgehouden.
- `~/.freehand` 0700 (#412): upstream roept `os.getuid()` aan, wat op Windows ontbreekt waardoor elke start zou mislukken. Op Windows wordt de controle overgeslagen (de map is privé via de ACL).
- Hebreeuws: de nieuwe compressiemelding ("Context compacted: … → ~… tokens" en "Context nearly full, compacted as a fallback: …") heeft Hebreeuwse (en Chinese) patronen gekregen.

## [0.1.4-win.3] - 2026-12-09

### Opgelost
- **ACP, de resterende punten.** Het draaien van upstreams eigen ACP-tests op Windows bracht drie echte bugs (nu opgelost) en vier aannames in de tests aan het licht:
  - Een client die stopt met lezen van stdout hield de agent open: de blokkerende schrijfactie kreeg geen time-out. Een hulpthread voert nu het schrijven uit en de schrijver geeft na `STALL_S` op, net als op POSIX, zodat de agent stopt en niets op ruimte blijft wachten.
  - De procescontroles in de tests gebruikten `os.kill(pid, 0)`, wat op Windows het proces beëindigt (of faalt met WinError 87), en `$$` in Git Bash is geen Windows-PID. Ze gebruiken nu `tests/pidutil.py` en `/proc/$$/winpid`.
  - De tests vergeleken `pwd` (een MSYS-pad `/c/Users/...`) met een Windows-pad; ze gebruiken nu `pwd -W`. De test "prompt taken first" importeerde `fcntl` direct en gebruikt nu dezelfde lock-shim als het product. De broker heeft geen privé-socketmap op Windows (luistert op 127.0.0.1 met een geheim) en de markerpadcontrole gebruikte `/` waar Windows `\` heeft.
- CI draait upstreams `test_acp.py` en `test_acp_mcp.py` als verplichte tests op de Windows-runner.

## [0.1.4-win.2] - 2026-12-09

### Toegevoegd
- **ACP op Windows.** `freehand acp` werkt: een daemon-thread leest stdin (Windows-pipes kunnen niet met `select()` worden gepolld), schrijfacties zijn blokkerend en het POSIX-pad blijft ongewijzigd. De sessie-MCP-broker (`acp_mcp.py`) gebruikt een loopback-poort met een geheim per sessie in plaats van een Unix-socket, omdat Python op Windows geen `AF_UNIX` heeft. De melding "niet beschikbaar" uit 0.1.4-win.1 is verdwenen.
  - Tests: `tests/test_windows_acp.py` start `freehand acp` via echte pipes zonder consolevenster en voert initialize, een nieuwe sessie en één prompt uit; CI draait ook `scripts/smoke-acp.js` tegen de geïnstalleerde `freehand.exe` en informatief upstreams `test_acp.py` en `test_acp_mcp.py`.
- **Hebreeuws, completer.**
  - Het applicatiemenu (File, Edit, View, Window, Help, met Freehand-handleiding, Controleren op updates… en Over Freehand), het systeemvakmenu, de update- en hersteldialogen en het venster Over volgen de taal van de pagina en worden bij wijziging opnieuw opgebouwd (`desktop/windows/language.js`; de pagina meldt haar taal met `freehandDesktop.setLanguage`).
  - 138 extra interfaceteksten die geen Hebreeuws hadden (meldingen, Git- en projectdialogen, instellingenhints) plus de eigen teksten van de desktopshell.
  - **Hebreeuwse handleiding:** `docs/FREEHAND-MANUAL.he.md`. De viewer opent deze wanneer de taal Hebreeuws is (anders Engels of bij ontbrekend bestand) en geeft haar alleen in het eigen venster rechts-naar-links weer, met codeblokken en diagrammen links-naar-rechts.
  - Het venster Over is vertaald; omdat het een native dialoog is, staat het niet rechts-naar-links.
- De handleiding (Engels en Hebreeuws) en dit wijzigingslogboek beschrijven ACP en de Hebreeuwse toevoegingen.

## [0.1.4-win.1] - 2026-12-09

### Gewijzigd
- **Gebaseerd op FreeHand v0.1.4** (microsoft/FreeHand). Wijzigingen van upstream: de browserinterface bewaart zijn token niet langer in een cookie (#289), ACP-sessies (#228), MCP-workers gestart vanuit de meegeleverde CLI van de desktopapp (#348), betere wiskunde in de chat, bladeren tussen afbeeldingen in de voorvertoning, undo en rewind die je eigen bewerkingen behouden en modeloplossingen.
- De Windows-patch is geporteerd naar v0.1.4: de MCP stdio-launcher lost nog steeds `npx` op en start verborgen, `${secret:...}` en `${gh:token}` blijven werken in argumenten en de sessie-MCP-workers (`acp_mcp.py`) starten verborgen in hun eigen procesgroep en worden gestopt met `taskkill /T`.
- `freehand acp` werkte in deze release nog niet op Windows (wacht op de stdin-pipe met `select()`); het gaf een melding en sloot af. Opgelost in 0.1.4-win.2.
- De nieuwe merge- en blob-leesbewerkingen voor undo/rewind starten `git` zonder consolevenster; de verborgen-consoletest controleerde beide.
- Hebreeuwse teksten voor de nieuwe knoppen in de afbeeldingsvoorvertoning. De handleiding beschrijft nu v0.1.4.

## [0.1.3-win.4] - 2026-12-09

### Toegevoegd
- **Help → Freehand-handleiding** (`F1`) en **Instellingen → Freehand-handleiding** (na Over): de handleiding, [`docs/FREEHAND-MANUAL.md`](docs/FREEHAND-MANUAL.md), in een eigen venster.
  - Werkt offline: marked, DOMPurify en Mermaid zijn meegeleverd (`vendor/manual/`, tijdens de build gecontroleerd met `SHA256SUMS`, inclusief licenties). Niets wordt van het netwerk geladen.
  - Schoont HTML op, opent weblinks in de standaardbrowser, scrolt `#`-links en de inhoudsopgave, tekent tabellen, code en Mermaid-diagrammen en volgt het lichte of donkere thema van de app.
  - De Markdown-pijplijn volgt de viewer van `saharben/adadp-kanban-roadmap` (Copyright (c) 2026 ADADP AI LTD).
- **Hebreeuws (עברית)** onder Instellingen → Weergave → Taal, via een tabel met Engelse sleutelteksten (`i18n-he.js`), zoals de Chinese. Geen rechts-naar-links-indeling en de desktop-menubalk bleef in het Engels.
- Tests: `tests/desktop_manual_windows.js` (menu-item, Instellingen-vermelding, links, offline viewer en de handleiding getekend in Electron met alle diagrammen) en `tests/web_hebrew.js` (dekking van de tabel, namen in het Engels behouden, taal wisselen). CI: de installer-smoketest opent de handleiding via Instellingen.

## [0.1.3-win.3] - 2026-12-09

### Opgelost
- **Instellingen → Skills → Importeren… laadde een .zip als tekst.**
  - Oorzaak: Importeren… las elk gekozen bestand met `file.text()` en zette het in de editor "Een skill schrijven". De naam kwam van de bestandsnaam met alleen `.md` verwijderd, waardoor een `.zip` verscheen als `PK…`-rommel met de naam `android-kotlin-skill.zip`.
  - Een `.zip`, herkend aan de naam of de `PK`-aanhef, gaat nu naar de skill-installer, die het voorbeeld toont voordat iets wordt geïnstalleerd.
  - Elk ander bestand dat geen UTF-8-tekst is wordt geweigerd met een melding.
  - De naam komt uit de SKILL.md front matter; anders wordt een slug van de bestandsnaam zonder extensies gebruikt.
  - De bestandskiezer biedt alleen Markdown-bestanden aan.
- De lege-statustekst noemt nu **Installeren…** voor een `.zip` of een GitHub-repository.

### Toegevoegd
- **CI:** de installer-smoketest bestuurt Instellingen → Skills in de geïnstalleerde app via het DevTools-protocol. Hij klikt op **Importeren…** en **Installeren… → Kies een .zip…**, beantwoordt de bestandskiezer met `tests/fixtures/android-kotlin-skill.zip` en controleert dat de skill volledig is geïnstalleerd.

## [0.1.3-win.2] - 2026-12-09

### Toegevoegd
- **Minimaliseren naar systeemvak bij sluiten**, standaard aan (Instellingen → Algemeen):
  - Het sluiten van het venster verbergt Freehand naar een pictogram in het systeemvak met de tooltip "Freehand (Unofficial Windows)".
  - Klik op het pictogram om het venster te tonen. Het menu bevat Freehand tonen, Controleren op updates… en Afsluiten.
  - De eerste keer dat het venster wordt verborgen meldt een eenmalige melding dat Freehand nog in het systeemvak draait.
  - Deze sluiten nog steeds echt af: Afsluiten, Bestand → Afsluiten, Ctrl+Q, Windows afsluiten en opnieuw opstarten voor een update.
  - Freehand opnieuw starten toont het verborgen venster.
- **Help → Over Freehand:**
  - de buildversie en de upstream-versie, -tag en -commit
  - de melding van onofficiële build
  - de repositorylink
  - de licentie en meldingen van derden
- **Instellingen → GitHub:**
  - detecteert gh en Git for Windows met hun versies en installeert elk met winget na bevestiging
  - meldt aan met `gh auth login --web` (de eenmalige code wordt getoond en de browser opent)
  - toont het account en biedt `gh auth setup-git` en afmelden
  - een schakelaar voegt de GitHub MCP-server toe, waarvan het token bij elke aanroep via `gh auth token` wordt opgehaald en nooit door Freehand wordt opgeslagen
- **Instellingen → MCP-servers → Toevoegen uit register / repo:**
  - doorzoekt het officiële MCP Registry of accepteert een GitHub-repository-URL (eerst een registermatch, anders afgeleid uit de bestanden)
  - voegt npm- (`npx`), PyPI- (`uvx`), OCI- (`docker`) en externe (`streamable-http`, `sse`) servers toe
  - toont het exacte commando en elke instelling voordat iets wordt uitgevoerd
  - slaat geheimen op in Windows Referentiebeheer
  - test de verbinding met de server door zijn tools op te halen
  - biedt winget-installaties aan voor Node.js, uv en Docker
- **Instellingen → Skills → Installeren…:**
  - installeert skills uit een GitHub-repository, een map daarin of een .zip
  - toont een voorbeeld van de skills en controleert hun front matter
  - installeert de volledige map van elke skill
  - weigert archieven met path traversal of koppelingen
- **MCP-configuratieverwijzingen:**
  - `${secret:NAME}` (Referentiebeheer) en `${gh:token}` worden opgelost wanneer een server start en nooit naar `config.json` geschreven
  - de MCP-client spreekt het oudere HTTP+SSE-transport (`"transport": "sse"`)
- **CI:** de installer-smoketest bewaakt twee normale app-starts en faalt als er een consolevenster verschijnt.

### Opgelost
- **Een cmd-venster kon flitsen bij het starten van de app.**
  - De serverlauncher start nu helemaal zonder console (`DETACHED_PROCESS`).
  - De achtergrondserver verbergt elke console die hij krijgt.
- **De modelkiezer voor een nieuwe sessie vermeldde dezelfde modellen tweemaal** ("ChatGPT" en "OpenAI").
  - Oorzaak: een verouderde OpenAI-verbinding zonder sleutel viel terug op de ChatGPT-aanmelding.
  - Een verbinding die overeenkomt met de dienst, inloggegevens en modellen van de standaardverbinding wordt niet langer als aparte groep getoond.
- **Uitklapmenu's in Instellingen waren onleesbaar in het donkere thema** (lichte tekst op een witte Windows-lijst). Hun opties krijgen nu de themakleuren.
- **Een skill verwijderen** verwijdert nu de hele map (na bevestiging), niet alleen `SKILL.md`.

## [0.1.3-win.1] - 2026-12-09

### Toegevoegd
- Eerste native Windows x64-build van FreeHand v0.1.3: de CLI, de achtergrondserver en de desktopapp, zonder WSL, met updates vanuit de releases van deze repository.
