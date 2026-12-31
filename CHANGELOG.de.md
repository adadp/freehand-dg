# Änderungsprotokoll

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

Änderungen im inoffiziellen Windows-Build. Die eigenen Änderungen des Upstream-Projekts stehen im [FreeHand-Changelog](https://github.com/microsoft/FreeHand/blob/main/CHANGELOG.md). Versionen folgen dem Schema `<upstream>-win.<n>` (siehe README).

## [0.2.2-win.4] - 2027-01-01

- Arabisch und Hindi ergänzen Desktop-Oberfläche, Handbücher, Versionsverlauf, Barrierefreiheit und Begrüßungsgrafik auf insgesamt 20 Sprachen.
- Die geführten Delivery Guard-Beispiele wurden mit erkennbaren Beispielkarten, besseren Abständen, Tastaturfokus und themengerechter Gestaltung überarbeitet. Nicht nutzbare native Befehle werden während des modalen Dialogs deaktiviert und beim Schließen wieder aktiviert.
- Über Freehand DG bezeichnet das Produkt als unabhängige Windows-Edition von ADADP AI LTD und wahrt die Microsoft-Zuschreibung sowie den Hinweis auf die fehlende Verbindung.

## [0.2.2-win.3] - 2026-12-31

- Verständlichere Delivery Guard-Belege unterscheiden das Ergebnis, die genaue Herkunft lokaler Entscheidungen und die aktuelle Freigabemöglichkeit. Technische Details bleiben verfügbar; passive Statusabfragen werden weiterhin protokolliert, ohne das Gespräch zu überladen.
- Erhält nach Fehlern die genau ausgewählte Begutachtung und Formulareingaben. Nachweise werden bei Fokus und erkannten Änderungen aktualisiert, der Zeitpunkt der letzten Prüfung wird angezeigt und die Freigabe bei unbekannter Aktualität deaktiviert. Bestehende Schutzmaßnahmen für reviewgebundene Ablehnung und Wiederherstellung bleiben unverändert.
- Git und Evidence teilen sich einen sichtbaren Seitenbereich. Meine Änderungen begutachten öffnet den bestehenden expliziten Diff-Review. Ein nicht blockierender Commit-Hinweis zeigt erfasste Fakten und unverifizierte Abdeckung an; er führt keine neue Prüfung im Bestätigungsdialog durch, belegt keine Abdeckung einzelner Diff-Abschnitte und erzwingt keine Auslieferungsrichtlinien.
- Optionale, deutlich gekennzeichnete geführte Simulationen für geänderten Code und geänderte Testerwartungen ohne Modellaufrufe, Projektänderungen oder gespeicherte Entscheidungen. Alle achtzehn Sprachen, vier Designs und bestehenden lokalen Nachweisbefehle bleiben unterstützt.
- Rückgängig und Zurückspulen mit Dateiwiederherstellung verweigern nun den gesamten Vorgang, wenn eine zuvor erfasste Löschung rückgängig gemacht werden muss, eine Ersatzdatei aber durch die aktuellen Snapshot-Regeln ausgeschlossen ist. Ersatzdatei, andere Dateien, Unterhaltung und Prüfpunktverlauf bleiben erhalten; nach dem Verschieben des Hindernisses ist die Wiederherstellung möglich.

## [0.2.2-win.2] - 2026-12-31

- Die an einen Review gebundene Freigabe wartet nun auf die anfängliche begrenzte Erfassung des Arbeitsbereichs und erfordert vollständige, konsistente Beobachtungen zu Beginn, am Ende und bei der Versiegelung. Modelleingabe, beobachteter Arbeitsbereich und versiegelter Umfang bleiben getrennt; fehlende oder geänderte Nachweise führen zur Verweigerung der Freigabe.
- Lokale Entscheidungen binden das genaue Siegel, den Review, den Nachweisfingerabdruck, die UTC-Zeit, die Herkunft der lokalen Aktion und beratende Prüfeinträge. Die Bedieneridentität wird nicht unabhängig authentifiziert. Die Kenntnisnahme eines Befunds ist weder dessen Behebung noch eine Freigabe.
- Ergänzt optionales natives CheckWash 0.13.2 für einen ausdrücklich ausgewählten, sauberen und committeten Git-Bereich sowie einen aufgabenunabhängigen OffScript-Adapter und -Import. Ergebnisse bleiben beratend und lokal; unvollständige Prüfungen blockieren die Freigabe, und ausbleibende Befunde belegen keine Prüfung des Ziels.
- Der Windows-Updater ordnet die Versionshinweise der tatsächlichen Zielversion zu, stellt die vollständigen Inhalte in der relevanten Sprache und die gemeinsamen Details als inerten, lesbaren Text dar und unterscheidet klar zwischen installierter und heruntergeladener Version. Bestehende Schutzmaßnahmen für Signierung, Rückgängig und Koexistenz bleiben erhalten.

## [0.2.2-win.1] - 2026-12-30

- Umstellung auf Microsoft FreeHand 0.2.2 Preview mit gespeicherten Werkzeugergebnissen, verbesserten Verbindungen und Anmeldungen, Terminalverbesserungen sowie Upstream-Sicherheitskorrekturen. Das unabhängige DG-Profil, seine Identität und das optionale Verhalten von Delivery Guard bleiben erhalten.
- Traditionelles Chinesisch, Indonesisch, Türkisch, Ukrainisch und Vietnamesisch wurden hinzugefügt. Oberfläche, native Windows-Bedienelemente, Handbücher, Versionsverlauf, Barrierefreiheit und handgeschriebene Begrüßungsgrafiken unterstützen achtzehn Sprachen einschließlich Hebräisch und Niederländisch.
- Snapshots überspringen gängige Teildownloads und einzelne Dateien über 10 MiB. Pro Runde gilt ein Budget von 100 MiB für geänderte Inhalte; geringer Speicherplatz kann Kontrollpunkte verhindern. Der Verlauf ist auf 100 Kontrollpunkte pro Sitzung begrenzt und verfällt nach 30 Tagen ohne neu aufgezeichnete Grenze.
- DG behält die Aufnahme über verifizierte Dateihandles, den Schutz ignorierter Pfade und vor Offenlegung, historische Wiederherstellungsprüfungen sowie die Wiederherstellung aus vorbereiteten Inhalten bei. Ein verworfener oder abgelaufener Kontrollpunkt ist kein erfolgreich verbrauchter Kontrollpunkt; unzureichende Abdeckung erfordert eine Ablehnung vor Änderungen an Dateien oder Gesprächsverlauf.
- Reines Zurückspulen des Gesprächs wartet nicht auf einen Dateiscan. Vollständiges Beenden speichert Entwürfe und stoppt einen inaktiven Dienst; laufende Arbeit oder Terminals verhindern dies. Infobereich, Updater und separate Installationsidentität von DG bleiben erhalten.
- Delivery-Guard-Genehmigungsintegrität, Überprüfungsbindung, Zuverlässigkeit beim ersten Versuch, Bestätigung von Hinweisen und experimentelle Integrationen bleiben separate Arbeitsbereiche; diese Version beansprucht keine Behebung.

## [0.2.1-win.1] - 2026-12-30

- Basiert auf Microsoft FreeHand 0.2.1 Preview. Freehand DG behält sein separates Windows-Datenverzeichnis, die nativen Menüs, den Update-Kanal, neun Sprachen und die bestehenden Delivery Guard-Grenzen.
- Ergänzt die bisherigen neun Sprachen um Koreanisch, brasilianisches Portugiesisch, Polnisch und Niederländisch. Oberfläche, native Windows-Menüs und -Dialoge, Barrierefreiheitsbeschriftungen, Handbücher, Versionsverlauf und handschriftliche Begrüßungsslogans unterstützen jetzt dreizehn Sprachen. Die Sprachauswahl zeigt stets den Eigennamen der Sprache gefolgt von ihrer englischen Bezeichnung.
- Rückgängig und Zurückspulen mit Dateiwiederherstellung schützen bereits vorhandene ignorierte Dateien, wenn sich Git-Ignorierregeln oder der Branch ändern. Die standardmäßige Änderungsansicht zeigt deren Inhalte nicht. Historische Prüfpunkte mit unzureichenden Nachweisen bewahren mehrdeutige Dateien oder verweigern die Wiederherstellung; fehlt das aufgezeichnete Ende des Durchgangs, wird sie verweigert. Sichern Sie Ihre Dateien und prüfen Sie vorgeschlagene Änderungen vor der Wiederherstellung.
- Fehlen erforderliche Prüfpunkte oder gespeicherte Inhalte, wird die Dateiwiederherstellung vor Änderungen an Dateien oder am Unterhaltungsverlauf verweigert. Prüfpunkte können von Git-Objekten im Projekt abhängen, die bei der Repository-Bereinigung verschwinden können; sie sind keine Datensicherung.
- Erkennt eine Arbeitsbereichserfassung einen inkonsistenten Git-Zustand oder Dateibestand, bleibt sie unverifiziert. Unvollständige, veraltete oder abweichende Prüfnachweise können weiterhin nicht genehmigt werden. Dieses Sicherheitsrelease verspricht weder bessere Erstgenehmigungsraten noch unabhängig authentifizierte Bedieneridentität.
- Unter Windows beträgt die begrenzte Wartezeit auf einen Prüfpunkt zehn Sekunden. Abgeschlossene Prüfpunkte, die bei einer erfolgreichen Wiederherstellung ordnungsgemäß verbraucht wurden, blockieren ein späteres gültiges Rückgängigmachen nicht mehr. Kann der Wiederherstellungsverlauf nicht abgeschlossen werden, wird eine weitere Dateiwiederherstellung verweigert; Dateien oder der Unterhaltungsverlauf können bereits geändert worden sein. Prüfen Sie Arbeitsbereich und Verlauf vor einem weiteren Rückgängig; wiederholen Sie die Wiederherstellung nicht.
- Ein Push zielt normalerweise auf den Namen des aktuellen Branches auf dem gewählten Remote, selbst wenn dieser einen anders benannten Branch verfolgt. Explizite upstream- oder tracking-Einstellungen werden berücksichtigt. Push- und Pull-Request-Bestätigungen zeigen das genaue Push-Ziel, Pull zeigt den verfolgten Branch.

## [0.2.0-win.2] - 2026-12-28

- Französisch, Deutsch, Italienisch, Japanisch, Russisch und Spanisch kommen zu Englisch, Hebräisch und vereinfachtem Chinesisch hinzu. Wählen Sie Ihre Sprache unter Einstellungen → Darstellung. Hebräisch behält die Leserichtung von rechts nach links; für die anderen Sprachen gilt links nach rechts. Die Sprachauswahl zeigt unabhängig von der aktiven Sprache immer den Eigennamen jeder Sprache gefolgt vom englischen Namen an.
- Die Anwendungsoberfläche, Windows-Menüs, der Infobereich, Dialoge, Aktualisierungen und Delivery Guard-Meldungen sind in allen neun Sprachen lokalisiert, einschließlich dynamischer Meldungen mit Zahlen und Dateinamen. Wörtliche Befehle, Projektdaten, Kennungen und Nachweis-Fingerabdrücke bleiben unverändert; die Sprachwahl ändert weder das ausgewählte Modell noch erteilt sie eine Arbeitsfreigabe.
- Der Willkommensslogan nutzt in allen neun Sprachen und vier Designs handschriftliche oder kalligrafische SVG-Grafiken passend zum jeweiligen Schriftsystem und zur Website. Die Grafiken sind lokal enthalten und benötigen weder eine Schriftinstallation noch einen Online-Schriftabruf.
- Vollständige lokalisierte Handbücher und die Versionshistorie unter „Was ist neu?“ sind in allen neun Sprachen enthalten. Hilfe → Freehand DG-Handbuch (F1) öffnet das Handbuch der gewählten Sprache; fehlt es, weist die Anwendung ausdrücklich auf die englische Ersatzfassung hin. Lokalisierte Markdown-Änderungsprotokolle ergänzen das maßgebliche englische Änderungsprotokoll.
- Weiterhin auf Microsoft FreeHand v0.2.0 Preview aufgebaut. Git for Windows ist erforderlich; das eigenständige Freehand DG-Datenverzeichnis (%USERPROFILE%\.freehand-dg), die Anwendungsidentität, der Produktions-Updater und die Richtlinien von Delivery Guard 0.3.0 bleiben unverändert. Delivery Guard ist optional und standardmäßig deaktiviert. Das Installationsprogramm bleibt unsigniert, bis Azure Artifact Signing validiert und betriebsbereit ist.
- Neue Installationen pro Benutzer verwenden %LOCALAPPDATA%\Programs\freehand-dg getrennt von Microsoft FreeHand. Setup behält gültige separate Upgrade-Pfade bei, verweigert belegte oder gemischte Ziele und aktive DG-Prozesse und kann die verifizierte verwaiste win.1-Registrierung ersetzen, ohne ein Datenprofil zu löschen.
- Das Ribbon-F mit Schild entspricht nun der Höhe des ursprünglichen FreeHand-F in Seitenleiste, Begrüßung und Startanimation; der fließende Übergang bleibt erhalten.
- Stärkt die Namensnennung von ADADP AI LTD für seine ursprünglichen Beiträge zu Delivery Guard, Windows-Erweiterungen, Lokalisierung und Dokumentation. Quellcode und installierte Distributionen enthalten die MIT-Hinweise von Microsoft und ADADP; die empfohlene sichtbare Namensnennung ist freiwillig. Die MIT-Lizenzbedingungen und Rechte Dritter bleiben unverändert.

## [0.2.0-win.1] - 2026-12-27

Basiert auf [Microsoft FreeHand v0.2.0 Preview](https://github.com/microsoft/FreeHand/blob/v0.2.0/CHANGELOG.md).

- Wichtig für Upgrades: Freehand DG 0.2.0-win.1 verwendet `%USERPROFILE%\.freehand-dg`, getrennt von Microsoft FreeHands `%USERPROFILE%\.freehand`. Ein Upgrade von älteren DG-Versionen startet mit einem neuen Datenprofil, sofern das neue Stammverzeichnis noch nicht existiert. Alte Unterhaltungen, Entwürfe, Skills, Einstellungen und Anmeldedaten werden weder verschoben noch gelöscht. Nur Ihre gespeicherte Desktop-Sprache und Ihr Design werden in ein noch nicht vorhandenes DG-Standardverzeichnis übernommen; bestehende Einstellungen im neuen Verzeichnis und explizit überschriebene Profile werden nicht überschrieben. Eine leere Unterhaltungsliste bedeutet keinen Datenverlust. Bewahren Sie Ihren alten Ordner und Ihre Sicherung auf. Ein explizites `FREEHAND_HOME` überschreibt den Standard; lassen Sie beide Editionen nicht auf denselben Datenordner zeigen. Exportieren Sie vor dem Upgrade HTML-Unterhaltungen und versiegelte Nachweisberichte separat als Referenz und sichern Sie das alte Profil. Es gibt keinen automatischen Import. Hinweise zum sicheren Rollback finden Sie im Handbuch.
- Auf Microsoft FreeHand v0.2.0 Preview neu ausgerichtet. Behält die eigenständige DG-Desktop-Identität, den Updater, die englische/hebräische Oberfläche und vier Designs bei. Git for Windows bleibt erforderlich; das Terminal nutzt das native ConPTY aus dem Upstream statt pywinpty.
- Delivery Guard 0.3.0 bleibt optional und standardmäßig deaktiviert – mit begrenztem Review, deterministischem Inline-Work/Verify und lokalen Nachweisen. Persistent reasoning wird für begrenztes Review nicht unterstützt. Das kostenpflichtige Aktualisieren des Anthropic-Caches bleibt standardmäßig deaktiviert und ist von Delivery Guard ausgeschlossen.
- Gleicht die Windows-Unterhaltungserkennung, Arbeitsbereichs-Changes und Undo, Git, Anhänge, die Startbereitschaft, die Lokalisierung, Desktop-Hilfsprogramme und Upstream-Sicherheitsänderungen ab. Korrigiert zwei immer wahre Zusicherungen in den Nachweistests. Die hebräische Willkommensgrafik verwendet Gveret Levin mit AI in Links-nach-rechts-Reihenfolge.
- Unsigniert, bis Azure Artifact Signing validiert und betriebsbereit ist. OffScript bleibt ein separates Pilotprojekt; eine breitere Lokalisierung ist ein eigener Arbeitsstrang.

## [0.1.6-win.4] - 2026-12-24

Basiert auf Microsoft FreeHand v0.1.6.

- Die Willkommensseite einer neuen Unterhaltung zeigt den zweizeiligen Leitspruch „Give your AI agents a free hand.“ / „Keep the final say.“ im bestehenden Farbverlaufs-Schriftzug. Auf Hebräisch zeigt sie „תנו לסוכני ה־AI שלכם יד חופשית.“ / „המילה האחרונה היא שלכם.“, und ein Sprachwechsel schaltet den Schriftzug entsprechend um.
- Die Windows-Setup-Datei heißt jetzt `Freehand-DG-Windows-<version>-x64-Setup.exe`, mit zugehöriger `.blockmap`. Der Updater von 0.1.6-win.3 akzeptiert sowohl diesen Namen als auch das bisherige `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`. Upgrade auf 0.1.6-win.4: 0.1.6-win.3 aktualisiert automatisch auf 0.1.6-win.4. Version 0.1.6-win.2 und älter können aufgrund der Umbenennung der Setup-Datei nicht automatisch aktualisieren: Führen Sie `Freehand-DG-Windows-0.1.6-win.4-x64-Setup.exe` manuell aus (das In-Place-Upgrade behält den bestehenden Installationsordner und die Einstellungen bei) oder aktualisieren Sie zuerst auf 0.1.6-win.3 und lassen Sie anschließend automatisch aktualisieren. Der Windows-Build testet beide manuellen In-Place-Upgrades, 0.1.6-win.3 auf 0.1.6-win.4 und 0.1.6-win.2 auf 0.1.6-win.4, mit einem Entwurf und Desktop-Einstellungen, die vor Setup angelegt und danach überprüft werden. Anwendungs-ID, Profilordner, Namen der ausführbaren Datei und des Deinstallationsprogramms, Installationsordner und Herausgeber (Publisher) bleiben unverändert.
- Delivery Guard ergänzt optionale, explizit aufgerufene lokale Nachweisbefehle (`/adadp-delivery-guard DG/1 evidence=...`). Sie laufen lokal und deterministisch, rufen niemals ein Modell auf und belassen die Abnahme auf HOLD.
- `evidence=seal` zeichnet SHA-256-Fingerabdrücke der Anforderung, der geprüften Revision (Git-Commit, Arbeitsbaum-Änderungen und aufgeführte Dateien), des Umfangs und der Ausschlüsse auf. Mit `"review": "<run>"` bindet es sich an eine Delivery-Guard-Review-Quittung und protokolliert deren ID, die exakte Review-Eingabe sowie das Host-Review-Ergebnis (gebundener Review-Nachweis). Ohne Review-Quittung handelt es sich um eine eigenständige Zustandsaufnahme, und das Host-Ergebnis lautet `CAPTURED`, niemals `FINISHED`. Host-Ergebnis und menschliche Entscheidung werden getrennt protokolliert; `evidence=approve` speichert Ihre Entscheidung und verweigert die Freigabe veralteter Nachweise.
- `evidence=status` und spätere Nachweisquittungen markieren Nachweise als veraltet (stale), sobald sich Commit, Arbeitsbaum-Änderungen, eine geprüfte Datei oder die Anforderung von dem versiegelten Stand unterscheiden.
- `evidence=export` schreibt einen **lokalen PR-fertigen Bericht** (Markdown), der an den versiegelten Commit gebunden ist und für einen Pull Request beschriftet wird, wenn Sie dessen Nummer angeben. Dies ist keine GitHub-PR-Artifacts-Integration: Es wird nichts zu GitHub hochgeladen oder dort geschrieben. Die Schwärzung von Geheimnissen und lokalen Pfaden erfolgt nach bestem Bemühen (best-effort); prüfen Sie daher die Vorschau des Berichts (`{"preview": true}` oder **Export...** in der Schublade) vor dem Teilen.
- `evidence=checkwash` führt die optionalen **lokalen Testintegritätsprüfungen (experimentell)** aus: übersprungene Tests, tautologische oder immer wahre Zusicherungen, entfernte oder abgeschwächte Zusicherungen, geänderte Erwartungswerte in Zusicherungen (z. B. `0042` geändert zu `42`) und Tests ohne Zusicherungen. Die Ergebnisse lauten `NO_FINDINGS`, `FINDINGS`, `NOT_RUN` oder `INCOMPLETE`; null Befunde beweisen nicht, dass Tests korrekt sind, und die echte CheckWash-Integration ist noch nicht bewertet.
- `evidence=offscript` hängt einen optionalen, vom Bediener bereitgestellten OffScript-Eintrag samt SHA-256, Commit-Bindung und Bestanden-/Fehlgeschlagen-Ergebnis an und markiert ihn als veraltet, wenn er zu einem anderen Commit gehört. Es handelt sich um einen optionalen, vom Bediener bereitgestellten Eintrag; die Herkunft wird nicht unabhängig überprüft. OffScript selbst wird nicht ausgeführt; ein Adapter ist auf win.5 verschoben. Es wird kein externer Korpus mitgeliefert.
- Der Host beobachtet den Arbeitsbereichszustand (Git-`HEAD`, Prüfsumme der Arbeitsbaum-Änderungen und Prüfsumme der Projektdateien) rund um den Beginn eines Delivery-Guard-Reviews und erneut an dessen Ende. Diese Aufnahmen laufen im Hintergrund außerhalb der Delivery-Guard-Frist: Sie verzögern niemals das Scharfschalten des Timers, das Abbrechen des Reviews oder das Anzeigen der Timeout-Quittung. Sie stellen den vom Host beobachteten Arbeitsbereichszustand dar, getrennt vom tatsächlich geprüften Text (der exakten, an das Modell übermittelten Review-Eingabe, die auf der Review-Quittung festgehalten ist). Wenn `evidence=seal` an diese Quittung bindet, vergleicht es den Projektzustand zum Zeitpunkt der Versiegelung mit diesem Snapshot aus der Review-Zeit. Hat sich das Projekt zwischen Review und Versiegelung geändert (etwa Revision A wurde geprüft und die Datei vor dem Versiegeln auf B geändert), wird das Siegel als **vom Review abgewichen (diverged from the review)** markiert: Es bleibt veraltet, wird für dieses Review nicht als aktuell angezeigt und kann nicht als abgeschlossenes Review dafür freigegeben werden. Fehlt der vom Host beobachtete Arbeitsbereichszustand vom Beginn oder Ende des Reviews, ist er nicht verfügbar oder beim Versiegeln der Nachweise noch nicht abgeschlossen, ist die Bindung nicht verifiziert und der Nachweis unvollständig. Eine Aufnahme zu Beginn des Reviews zählt nur dann als Zustand zur Review-Zeit, wenn sie vor dem Versand des Reviews an das Modell abgeschlossen wurde: Der Host protokolliert den Aufnahmezeitpunkt relativ zu Versand und Abschluss, und eine später abgeschlossene Aufnahme (z. B. nachdem das Review bereits beendet war) ist eine verzögerte Beobachtung, niemals ein verifizierter Zustand zur Review-Zeit; die Bindung bleibt daher unverifiziert und eine Freigabe als abgeschlossenes Review dieser Revision wird verweigert. Der exakt übermittelte Text bleibt unabhängig gebunden. Schublade und Bericht trennen den **tatsächlich geprüften Text** (an das Modell übermittelt), den **vom Host beobachteten Arbeitsbereichszustand** rund um das Review und den **Projektzustand zum Zeitpunkt der Versiegelung** (später erfasst, beim Versiegeln der Nachweise).
- Freigaberichtlinie (fail closed): Eine Freigabe wird verweigert, solange das Siegel veraltet, von seinem Review abgewichen oder unvollständig ist, sowie solange die zuletzt protokollierte beratende Prüfung (die lokalen Testintegritätsprüfungen) unvollständig ist, bis diese Prüfung erneut ohne Unvollständigkeit ausgeführt wurde. Eine nie ausgeführte beratende Prüfung blockiert die Freigabe nicht. Eine unvollständige beratende Prüfung bleibt auch über Statusaktualisierungen hinweg als unvollständig markiert. Die Freigabe ist immer eine menschliche Entscheidung.
- Das Speichern eines Berichts erfordert `expected_digest`, die SHA-256-Prüfsumme des in der Vorschau angezeigten Berichts. Haben sich die Nachweise seit der Vorschau geändert, wird das Speichern verweigert, nichts wird geschrieben und der Bericht muss erneut in der Vorschau geprüft werden; die gespeicherte Datei entspricht exakt den vorgeschauten Bytes.
- **View evidence** auf einer Quittung öffnet das eigene Siegel dieser Quittung; auf einer Review-Quittung öffnet es das neueste an dieses Review gebundene Siegel. Jede Anfrage und Bestätigung in der Schublade ist an ihre Unterhaltung und an das gewählte Siegel bzw. Review gebunden, sodass eine verzögerte Antwort oder Bestätigung nach dem Wechsel von Unterhaltung, Siegel oder Review niemals Nachweise einer anderen Unterhaltung oder Auswahl anzeigt oder verändert. Auf einer Review-Quittung ohne bisheriges Siegel zeigt **View evidence** **No seal for this review** und wählt dieses Review im Siegelformular vor, statt ein späteres, nicht zugehöriges Siegel anzuzeigen. Vor dem ersten Siegel listet die Schublade die Review-Quittungen auf, an die ein erstes Siegel gebunden werden kann.
- Nachweise schlagen sicher geschlossen fehl (fail closed): Ein fehlgeschlagener Git-Lesevorgang oder eine fehlende, unlesbare oder nicht UTF-8-kodierte Testdatei wird als **unvollständig (incomplete)** statt als leerer Diff oder übersprungene Datei protokolliert, und unvollständige Nachweise können nicht freigegeben werden. Die Veraltensprüfung eines Testintegritätsergebnisses vergleicht sowohl die protokollierte Arbeitsbaum-Prüfsumme als auch den Commit.
- Eine einklappbare Schublade **Delivery evidence** öffnet sich über die Schaltfläche **Evidence** in der Unterhaltungskopfzeile oder über **View evidence** auf einer Delivery-Guard-Quittung. Sie lässt die Unterhaltung daneben sichtbar, auf Englisch und Hebräisch sowie in allen vier Designs. Sie zeigt, ob die Nachweise aktuell, veraltet oder unvollständig sind, stellt das Host-Ergebnis getrennt von Ihrer Entscheidung (ausstehend, freigegeben oder abgelehnt) dar, bündelt Fingerabdrücke und Umfangsdetails unter **Fingerprints & scope details** und bietet die beratenden Prüfungen, **Check current state**, **New seal...**, **Record approval...**, **Reject...** und **Export...**. Normaler Chat und eingetippte Nachweisbefehle funktionieren wie bisher; die Freigabe ist immer eine menschliche Entscheidung.

## [0.1.6-win.3] - 2026-12-24

Basiert auf Microsoft FreeHand v0.1.6.

- Setup zeigt jetzt die Freehand-DG-Ribbon-Grafik: Willkommens- und Abschlussseite nutzen eine Freehand-DG-Seitenleiste, die übrigen Assistentenseiten eine Freehand-DG-Kopfzeile, und Setup sowie Deinstallationsprogramm tragen das Ribbon-Symbol. Assistententitel, Seiten und der installierte Anzeigename lauten Freehand DG.
- Eine neue benutzerbezogene Installation nutzt nun standardmäßig `%LOCALAPPDATA%\Programs\Adadp\Freehand-DG`. Eine bestehende Installation behält ihren gespeicherten Ordner bei (z. B. `%LOCALAPPDATA%\Programs\Freehand (Unofficial Windows)` aus 0.1.6-win.2) und aktualisiert direkt an Ort und Stelle.
- Anwendungs-ID, Profilordner, Name der ausführbaren Datei, Name der Deinstallationsdatei, Name der Setup-Datei und Update-Feed bleiben unverändert, sodass eine bestehende Installation ihre Daten und Verknüpfungen behält.
- Der Updater akzeptiert den Installer sowohl unter dem veröffentlichten Namen `Freehand-Unofficial-Windows-<version>-x64-Setup.exe` als auch unter `Freehand-DG-Windows-<version>-x64-Setup.exe` und lehnt jeden anderen Dateinamen ab. Diese Version veröffentlicht noch den bestehenden Namen.
- Delivery Guard Review akzeptiert in seiner Offline-Vorschau eine gespeicherte, erneuerbare ChatGPT-Anmeldung, passend zu den Einstellungen. Ein explizites Send erneuert ein abgelaufenes oder fehlendes Zugriffstoken; schlägt die Erneuerung fehl, stoppt das Review mit HOLD und fordert Sie auf, es erneut zu versuchen oder sich neu anzumelden.
- Ein Review behält die in seiner Vorschau angezeigte Verbindung und das Konto bei. Abmelden, Kontowechsel oder Änderungen an den Verbindungseinstellungen zwischen Vorschau und Send stoppen mit HOLD, statt auf andere Zugangsdaten zurückzufallen.
- ChatGPT-Anmeldeänderungen und Tokenerneuerungen aus normalem Chat und aus Delivery Guard werden serialisiert, sodass eine Erneuerung niemals ein abgemeldetes Konto wiederherstellt oder dasselbe Refresh-Token zweimal verbraucht.
- Der Windows-Installer bleibt unsigniert, bis Microsoft Azure Artifact Signing validiert und überprüft ist.

## [0.1.6-win.2] - 2026-12-22

Basiert auf Microsoft FreeHand v0.1.6. Freehand DG ist die eigenständig gepflegte Windows-Edition.

- Das Repository und der Produktions-Updater ziehen zu `adadp/freehand-dg` um. Installationsidentität, Profilpfade und Benennung der Setup-Datei bleiben für Upgrades unverändert.
- Neuinstallationen bieten eine optionale, standardmäßig nicht angehakte Aktion zur Einrichtung von Git for Windows an. Git und Git Bash sind erforderlich; Updates und stille Installationen starten niemals Git-Downloads.
- Das englische und das hebräische Handbuch erläutern die empfohlenen Optionen bei Git Setup.
- Stellt den ursprünglichen Schriftzug und die Federzug-Animation von Microsoft FreeHand wieder her, mit Übergang zur Ribbon-Grafik und der Wortmarke Freehand DG.
- Die Eingabe des Delivery-Guard-Slash-Befehls öffnet die Befehlshilfe, ohne etwas zu senden; eine neue Unterhaltung kann vor dem Senden benannt und gespeichert werden.
- Das Delivery-Guard-Schild öffnet den inferenzfreien Probe. Der Composer zeigt die tatsächliche Route sowie eine ausdrückliche Vorschau dessen, was gesendet wird.
- Strukturierte Host-Quittungen und eine ausdrückliche Aktion Review selected diff unterscheiden lokale Nachweise klar von Modellausgaben.
- Git behält ausgewählte Dateien über Aktualisierungen hinweg bei; Checkpoint-Changes werden klar von Git-Änderungen unterschieden, einschließlich der Zustände „nicht verfügbar“ und „leer“.
- Klarere Beschriftungen für Kopieren und Verschieben bei unveränderter Projekt- und Dateisemantik.
- Freehand DG erhält ein neues Ribbon-Symbol und eine neue Anzeigeidentität, behält die bestehende Installationsidentität bei und migriert geeignete verwaltete Verknüpfungen, ohne fremde Links zu überschreiben.

## [0.1.6-win.1] - 2026-12-20

Basiert auf [Microsoft FreeHand v0.1.6](https://github.com/microsoft/FreeHand/releases/tag/v0.1.6). Dies ist die inoffizielle Windows-Portierung; eine separate Version v0.1.5-win.9 wurde nicht veröffentlicht.

- Behält die Upstream-Härtung von v0.1.6 für Zugangsdaten, Weiterleitungen, Git und Abhängigkeiten bei und wahrt zugleich die Windows-Snapshot-Isolation.
- Delivery Guard 0.3.0 bleibt standardmäßig deaktiviert, mit explizitem Probe, begrenztem Review sowie deterministischem Inline-Work und -Verify.
- Das kostenpflichtige Aktualisieren des Anthropic-Caches ist unter Windows standardmäßig deaktiviert. Normale Sitzungen können es über die Konfiguration ausdrücklich aktivieren; geschützte Durchläufe verwenden es niemals.
- Changes, das Zurücksetzen einzelner Dateien (Revert) und Undo erhalten die aktive Unterhaltung und unterscheiden Aktualisierungsfehler von einer leeren Liste.
- Verbindungsbereitschaft und Hintergrundaktualisierung erhalten ausstehende Projektnavigation; „Darstellung“ (Appearance) aktualisiert sich beim Wechsel zwischen Englisch und Hebräisch.
- Enthält Windows-Kontextmenüs, einheitlich schmale Bildlaufleisten sowie aktualisierte Handbücher auf Englisch und Hebräisch.

### Behoben
- **Software-Update.** Der Bereich für Versionshinweise nutzt die gemeinsame schmale Bildlaufleiste mit sauberem Abstand zur abgerundeten Kartenkante und behält seine Scrollposition während des Downloads bei.
- Das Delivery-Guard-Schild neben Attach öffnet ein Feld mit Beispielen, Grenzen und entwurfssicherem Copy oder Insert. Es sendet niemals eine Nachricht.
- Korrigiert die Platzierung von Guard-Quittungen über Verlaufsseiten hinweg sowie gespiegelte Bild- und Git-Steuerelemente auf Hebräisch.
- Open working folder öffnet den Arbeitsordner der aktuellen Unterhaltung im Windows-Datei-Explorer.
- Unterhaltungen, die Sie benennen oder anheften, bleiben im Verlauf erhalten und lassen sich auch ohne das Senden einer Nachricht wiederfinden. Dies gilt ebenso für bereits gespeicherte Namen.
- Git Changes zeigt nicht verfolgte Textdateien inline an und behält die zuletzt gewählte Datei- und Diff-Auswahl bei.
- Save a Copy, Projekt-Copy und bestätigtes Move akzeptieren absolute Windows-Laufwerkspfade, einschließlich Leerzeichen und hebräischer Zeichen.

## [0.1.5-win.8] - 2026-12-15

Basiert weiterhin auf FreeHand v0.1.5. Diese Version behebt Darstellung und Layout der Bildlaufleisten.

### Behoben
- **Bildlaufleisten.** Schmale Bildlaufleisten ohne Pfeiltasten werden nun in der gesamten App und ihren eigenen Fenstern dargestellt, nicht nur in den Einstellungen. Windows-Kontrastdesigns behalten ihre nativen Bildlaufleisten bei.
- **Neuigkeiten (What's new).** Die Bildlaufleiste der Details liegt direkt am Fensterrand, mit mehr Abstand zwischen der Versionsliste und ihrer Bildlaufleiste.

## [0.1.5-win.7] - 2026-12-15

Basiert weiterhin auf FreeHand v0.1.5. Ein kleines Angleichungs-Release: Das Repository liegt jetzt in der Organisation `adadp`, das nach einem Update geöffnete Fenster „Neuigkeiten“ ist das vollständige Fenster, und Bildlaufleisten sehen überall gleich aus.

### Geändert
- **Neues Zuhause.** Das Repository zog von `saharben/freehand-windows` nach [`adadp/freehand-windows`](https://github.com/adadp/freehand-windows) um. README, Handbücher, „Über“, der Hinweis im Installer und die Update-Adresse verweisen dorthin; bestehende Installationen finden weiterhin Updates, da GitHub die alte Adresse weiterleitet und die App-ID (`io.github.saharben.freehand-windows`) bewusst unverändert bleibt, sodass Windows das Update weiterhin als dieselbe App erkennt.
- **Neuigkeiten nach einem Update.** Dies ist nun dasselbe Fenster wie **Hilfe → Neuigkeiten**: links alle Versionen, die neueste ausgewählt, im selben Design. Zuvor zeigte es nur die Versionen seit Ihrer alten Version ohne Liste.
- **Bildlaufleisten.** Jede Bildlaufleiste in der App und in ihren eigenen Fenstern (Neuigkeiten, Handbuch, Über, Update-Fenster) ist nun die schmale, dezente Leiste der Einstellungsnavigation – ohne Pfeiltasten, in jedem Design.
- Tests: Die Fenster-Tests für Über, Handbuch, Updates, Sprache und Neuigkeiten folgen dem neuen Eigentümer und dem vereinheitlichten Fenster.

## [0.1.5-win.6] - 2026-12-12

Basiert weiterhin auf FreeHand v0.1.5. Ein Sicherheitshärtungs-Release: Es verschärft die Stellen, an denen Freehand nicht vertrauenswürdige Eingaben verarbeitet, und korrigiert die Sicherheits- und Update-Dokumentation. Neue Funktionen werden nicht hinzugefügt.

### Sicherheit
- **MCP-Server (entfernt).** Ein entfernter MCP-Server kann Ihre Zugangsdaten nicht mehr an eine andere Adresse senden. Seine Nachrichtenadresse und jede Weiterleitung müssen auf demselben Ursprung (Schema, Host und Port) bleiben, den Sie konfiguriert haben; Adressen mit eingebetteten Benutzernamen oder Passwörtern werden abgelehnt, und eine Verbindung mit Zugangsdaten muss HTTPS verwenden (einfaches HTTP wird nur für lokale Adressen wie `localhost` akzeptiert). Dies gilt sowohl für den Streamable-HTTP- als auch für den älteren SSE-Transport. Fehlermeldungen und das Installationsprotokoll wiederholen keine Adressen, Header oder geheimen Werte mehr.
- **Das Hinzufügen eines MCP-Servers fragt einmal und meint es ernst.** Installiert wird exakt das, was in der Bestätigung angezeigt wurde: Ändern sich die Details nach Ihrer Prüfung, wird die Installation abgelehnt und Sie prüfen erneut. Verwendet wird genau die angezeigte Version des Registry-Eintrags.
- **Skill-Archive.** Der Import eines Skills ist strenger: Namen, die Windows besonders behandelt (reservierte Gerätenamen, nachgestellte Punkte oder Leerzeichen, alternative Datenströme, kurze `~1`-Namen, `.git`), Einträge, die sich nur in Groß-/Kleinschreibung oder Unicode-Form unterscheiden, Namenskonflikte zwischen Dateien und Ordnern, Links und Spezialeinträge sowie ein installierter Skill-Ordner, der ein Link oder Reparse Point ist, werden alle vor dem Entpacken abgelehnt. Eine Vorschau läuft ab, und wenn das Ersetzen eines installierten Skills fehlschlägt, bleibt der ursprüngliche Skill erhalten.
- **Windows-Geheimnisse.** Geheimnisse bleiben in der Windows-Anmeldeinformationsverwaltung. Der Klartext-Dateispeicher unter Windows funktioniert nur noch, wenn ein Test ihn ausdrücklich anfordert (`FREEHAND_SECRET_STORE=file` zusammen mit `FREEHAND_TEST_FILE_SECRETS=1`); andernfalls weist Freehand darauf hin, erklärt den Wechsel und ändert oder löscht niemals eine vorhandene `secrets.json`.
- **Updates.** Die Update-Metadaten müssen genau einen Installer mit dem erwarteten Namen, einer gültigen Größe und SHA-512 beschreiben; alles andere wird nicht angeboten. Schlägt eine spätere Prüfung fehl, lässt sich ein zuvor angebotenes Update nicht mehr aus den ungeprüften Daten herunterladen.

### Geändert
- **Release-Prüfungen.** Der Build lehnt eine `latest.yml` oder `SHA256SUMS.txt` ab, die nicht exakt dem entspricht, was wir veröffentlichen, und ein Produktions-Release darf nur vom Standard-Branch laufen (der tägliche Upstream-Watcher funktioniert weiterhin).
- **Dokumentation.** README, Freehand-Handbuch (Englisch und Hebräisch), SECURITY.md, der Hinweis auf den inoffiziellen Build im Installer und die Versionshinweise erklären nun deutlich, dass Installer und Updates unsigniert sind (Prüfsummen belegen die Integrität, nicht den Herausgeber), dass Agentenbefehle ohne Sandbox mit den Rechten Ihres Kontos laufen, wie automatische Updates funktionieren und dass private Schwachstellenmeldungen offenstehen.
- Tests: MCP-Ursprungs-, Weiterleitungs- und Zugangsdatentests gegen lokale Server, MCP-Vorschaubindung und Schwärzung, Skill-Archiv- und Austauschtests, Updater-Metadaten- und Zustandstests sowie `scripts/verify-release.test.js` (jetzt Teil der Build-Skripttests).

## [0.1.5-win.5] - 2026-12-12

Basiert weiterhin auf FreeHand v0.1.5. Eine kleine Änderung an der App (die Update-Prüfung läuft nun stündlich) und im Übrigen ein Hintergrund-Release rund um Vorbereitung, Prüfung und Veröffentlichung des Windows-Builds.

### Geändert
- **Updates werden stündlich gesucht, solange Freehand geöffnet ist** (zuvor alle vier Stunden), sodass neue Versionen ohne Neustart der App erscheinen. Die erste stille Prüfung findet weiterhin 15 Sekunden nach dem Start statt, und das Aufwachen aus dem Energiesparmodus prüft ebenfalls, wenn die letzte Prüfung eine Stunde alt ist. Die Prüfungen folgen dem Schalter **Automatische Prüfungen**, überlappen sich niemals mit einer Prüfung oder einem Download, stoppen endgültig, sobald ein Update heruntergeladen bereitliegt (der Hinweis **Zum Aktualisieren neu starten** wird einmalig angezeigt, nicht wiederholt), bleiben offline still und versuchen es zur nächsten Stunde erneut, und ihre Timer halten die App nicht am Laufen. Ein bereits angebotenes Update (bei deaktivierten automatischen Downloads) bleibt über spätere Prüfungen hinweg sichtbar. Das Intervall ist eine Konstante in `overlay/desktop/windows/updater.js` (`EVERY_MS`), die Tests überschreiben.
- **Quellcode-Vorbereitung.** Die vom Port hinzugefügten Dateien liegen nun in `overlay/`, und ein einzelner, kleinerer Integrations-Patch ändert die eigenen Dateien des Upstreams. `scripts/prepare-source.js` wendet beides strikt an und lehnt unsichere Overlay-Pfade vor jedem Kopieren ab: Pfade außerhalb des Checkouts, Symlinks, `.git` und 8.3-Kurznamen wie `GIT~1`, Windows-Gerätenamen (`CON`, `NUL`, `CONIN$`, `COM¹` usw., auch mit Leerzeichen vor der Erweiterung) sowie Namen, die sich nur durch Groß-/Kleinschreibung unterscheiden. Abgesehen von der obigen Update-Prüfung ist der vorbereitete Quellcode identisch mit dem des vorherigen Builds (der Baum von win.4 war `888b1e1b2cf321c2d4785a171c6393a429a54b44` für Upstream v0.1.5; der dieses Releases ist `224c7233e83fccd2e5c8cba729d4aeeca6dc6895`).
- **Prüfungen vor und während des Builds.** Zunächst läuft ein schneller Linux-Preflight (Versionshinweise, Quellcode-Vorbereitung, Syntaxprüfungen, unsere eigenen Skripttests). Der Windows-Build bricht anschließend ab, falls sein eigener Klon des Upstream-Tags und sein vorbereiteter Baum nicht exakt dem entsprechen, was der Preflight gesehen hat.
- **Festgepinnte Build-Werkzeuge.** Windows-Runner-Image, Node.js, uv, Python und PyInstaller sind auf exakte Versionen gepinnt, und ihre Versionen werden im Protokoll ausgegeben.
- **Veröffentlichung.** Ein Release wird zunächst als Entwurf angelegt; Name, Größe und SHA-256 jeder hochgeladenen Datei werden gegen die gebauten Dateien geprüft, und erst dann wird es veröffentlicht und als Latest markiert. Ein fehlgeschlagener Lauf meldet, was GitHub über das Release bestätigt, statt zu raten, und ein bestehendes Release oder Git-Tag wird niemals überschrieben.
- **Upstream-Watcher.** Eine fehlgeschlagene Release-Abfrage stoppt den Lauf jetzt, statt als „keine Releases“ gewertet zu werden; ein zurückgebliebenes Entwurfs-Release stoppt die tägliche Prüfung und öffnet (oder aktualisiert) ein einzelnes Tracking-Issue, statt still fehlzuschlagen.
- Tests: die stündliche Prüfung in `tests/desktop_update_window_windows.js` (Fake-Timer: Intervall, Schalter, keine Überlappung, Stopp nach Download, stille Fehler, Energiesparmodus), `scripts/prepare-source.test.js`, `source-identity.test.js`, `publish-release.test.js` und `report-draft-issue.test.js` (mit einem Fake-`gh`) sowie weitere Fälle in `next-version.test.js`.

## [0.1.5-win.4] - 2026-12-11

Basiert weiterhin auf FreeHand v0.1.5.

### Hinzugefügt
- **Startoptionen.** Unter **Einstellungen → Allgemein → Start** gibt es zwei Schalter, beide standardmäßig aus und für den nächsten Start gespeichert: **Freehand maximiert starten** und **Freehand im Vollbild starten**. Beide können nicht zugleich aktiv sein: Das Einschalten der einen Option schaltet die andere aus, und enthält eine manuell bearbeitete `state.json` beide, gewinnt Vollbild. Das Fenster wird weiterhin unsichtbar in der Designfarbe erstellt und erst angezeigt, nachdem die Seite gezeichnet wurde – bereits maximiert oder im Vollbild, sodass nichts aufblitzt. F11 beendet den Vollbildmodus.
- **Fenster „Neuigkeiten“ (What's new)**, nach dem Vorbild des Neuigkeiten-Dialogs von ADADP CAB. Es öffnet sich beim ersten Start nach einem Update automatisch (einen Moment nach dem Erscheinen des Fensters) sowie über **Hilfe → Neuigkeiten** (und Einstellungen → Über → Neuigkeiten). Es ist wie „Über“ und das Update-Fenster gestaltet: im aktuellen Design, auf Hebräisch von rechts nach links, ohne Aufblitzen, ohne Schließen-Schaltfläche (Esc und die Titelleiste schließen es).
  - Für jede Version seit Ihrer bisherigen Version zeigt es zwei Abschnitte: **Änderungen des ursprünglichen Freehand** (die Versionshinweise von microsoft/FreeHand, angezeigt bei der ersten Version auf Basis der jeweiligen Upstream-Version) und **Änderungen dieses Windows-Builds**: hinzugefügt, geändert, behoben. Über das Menü listet es alle Versionen auf. Die Versionen stehen wie in CAB in einer Spalte neben den Hinweisen.
  - Die Hinweise liegen in `whatsnew/releases.json` in diesem Repository, auf Englisch und Hebräisch, und werden beim Build in die App kopiert; `scripts/check-whatsnew.js` lässt den Build fehlschlagen, wenn die Datei nicht zu diesem Änderungsprotokoll passt.
  - Das Kontrollkästchen in der Fußzeile **Beim nächsten Start wieder anzeigen** ist wie in CAB bei jedem Öffnen deaktiviert. Jedes Schließen des Fensters merkt sich, dass die Hinweise dieser Version gesehen wurden, sodass sie nur einmal erscheinen; wird das Kästchen vorher angehakt, erscheinen sie beim nächsten Start erneut.
  - Eine Installation ohne Aufzeichnung der Vorgängerversion (0.1.5-win.3 speicherte keine) gilt als von 0.1.5-win.3 kommend; eine Neuinstallation zeigt nichts an.

### Geändert
- **Die Fensterposition wird besser gemerkt.** Die gespeicherte Position wird gegen die angeschlossenen Bildschirme geprüft (ein auf einem getrennten Bildschirm verbliebenes Fenster öffnet auf dem Hauptbildschirm, und eine Größe größer als der Bildschirm wird verkleinert), und beim Schließen wird die Position als normales Fenster gespeichert, sodass beim Verlassen von Maximieren oder Vollbild wieder der frühere Platz eingenommen wird.
- **Das Freehand-Handbuch** (Englisch und Hebräisch) behandelt jetzt die Update-Einstellungen, das Update-Fenster und den Hinweis, die Modellauswahl, „Über“, die Startoptionen und „Neuigkeiten“.
- Tests: `tests/desktop_startup_windows.js` und `tests/desktop_whatsnew_windows.js` (beide Optionen und ihr gegenseitiger Ausschluss, gespeicherte Position, wann „Neuigkeiten“ erscheint und was das Kontrollkästchen bewirkt, das Fenster, die Hinweise in beiden Sprachen) sowie `scripts/check-whatsnew.test.js`. Der Installer-Smoke-Test fotografiert die beiden neuen Schalter, „Neuigkeiten“ auf Hebräisch und Englisch, und startet die App maximiert und im Vollbild (mit gespeicherter Vorgängerversion, sodass „Neuigkeiten“ automatisch öffnet).

## [0.1.5-win.3] - 2026-12-11

Basiert weiterhin auf FreeHand v0.1.5.

### Hinzugefügt
- **Updates, wie man sie von Desktop-Apps kennt.** Freehand sucht beim Start und alle vier Stunden leise nach einer neuen Version, lädt sie im Hintergrund herunter und zeigt dann einen kleinen Hinweis über dem unteren Rand der Seitenleiste: **Update bereit** mit **Zum Aktualisieren neu starten**. Das Update wird beim Klick darauf oder beim Beenden von Freehand (still) installiert. Nichts unterbricht Sie mit einem Meldungsfenster.
  - **Einstellungen → Allgemein → Updates** bietet zwei Schalter, beide standardmäßig aktiv und für den nächsten Start gespeichert: **Automatisch nach Updates suchen** und **Updates automatisch im Hintergrund herunterladen**. Bei deaktivierten Downloads meldet der Hinweis **Update verfügbar** und bietet **Herunterladen** an.
  - **Das Update-Fenster.** **Hilfe → Nach Updates suchen…**, **Nach Updates suchen…** im Infobereich und **Nach Updates suchen…** in den Einstellungen öffnen ein im Stil von „Über“ gestaltetes Fenster, im aktuellen Design und auf Hebräisch von rechts nach links, ohne Aufblitzen. Es zeigt Prüfung, aktuell, ein Update mit Version und Hinweisen (**Herunterladen**, **Später**, **Versionshinweise**), Download-Fortschritt, **Zum Aktualisieren neu starten** oder die Fehlerursache mit **Erneut versuchen** und **Download-Seite öffnen**. Es ersetzt die System-Meldungsfenster des alten Ablaufs einschließlich des Hinweises „manuell installieren“.
  - Der Installer läuft nur, wenn der lokale Dienst im Leerlauf ist: Er wird zuerst gestoppt (Entwürfe werden gespeichert), da der Installer ihn ersetzen muss. Laufen noch Aufgaben, weist **Zum Aktualisieren neu starten** darauf hin und das Update bleibt erhalten; ein anschließendes Beenden hebt es für das nächste Mal auf.
  - Releases werden genau wie zuvor gefunden (GitHub-Releases dieses Repositorys, `latest.yml`, SHA-512 des Installers), sodass 0.1.5-win.2 und ältere Builds dieses Release über ihren bisherigen Ablauf erhalten.
- Tests: `tests/desktop_update_window_windows.js` (Schalter und Standardwerte, Zeitplan, alle Zustände, Installation beim Neustart oder Beenden nur im Leerlauf, Update-Fenster sowie dass ein win.2-Build dieses Release findet). Der hebräische Smoke-Test fotografiert das Update-Fenster in jedem Zustand auf Englisch und Hebräisch, den Seitenhinweis und die Schalter und prüft, dass das Abschalten eines Schalters in `state.json` gespeichert wird.

### Behoben
- **Hebräisch: In der Modellauswahl fehlte der Abstand zwischen dem Symbol eines Modells und seinem Namen** (in der Modellliste und im Chip des Composers). Das Symbol wurde von einer Links-nach-rechts-Regel für Code erfasst, sodass sein Außenabstand auf der falschen Seite lag. Jetzt bleibt der Abstand in beiden Richtungen erhalten; Englisch ist unverändert.

### Geändert
- **„Über“ ist breiter (740 px) und hat keine Schaltfläche „Schließen“.** Jede Zeile passt ohne einsame ein, zwei umgebrochene Wörter (der Haftungsausschluss steht mit einem Satz pro Zeile), auf Englisch und Hebräisch; das Fenster richtet seine Höhe nach dem Inhalt aus. `Esc` und die Schließen-Schaltfläche der Titelleiste schließen es.
- Der hebräische Haftungsausschluss wurde umformuliert, sodass die beiden lateinischen Namen in der Zeile nicht mehr ineinanderlaufen.

## [0.1.5-win.2] - 2026-12-11

Basiert weiterhin auf FreeHand v0.1.5. Dieses Release dreht sich um die Oberfläche.

### Behoben
- **Das Freehand-Handbuch blitzt im Dunkelmodus nicht mehr weiß auf.** Das Handbuchfenster öffnete sich früher weiß und wurde eine Sekunde später dunkel. Jetzt öffnet es sich unsichtbar in der Hintergrundfarbe des Designs, erhält Design, Palette, Sprache und Richtung über seine Adresse, sodass sie vor dem ersten Zeichnen in `<head>` gesetzt werden (`desktop/windows/shared/boot.js`), und erscheint bei `ready-to-show`. Das Hauptfenster und das neue „Über“-Fenster öffnen ebenso in der Hintergrundfarbe des Designs.

### Hinzugefügt
- **Rechts-nach-links-Layout auf Hebräisch.** Ist Hebräisch gewählt, wird die gesamte Seite von rechts nach links ausgerichtet (`<html dir="rtl" lang="he">`), und der Wechsel erfolgt sofort ohne Neuladen. Englisch bleibt unverändert.
  - Die Stylesheets verwenden logische Eigenschaften (`margin-inline-start`, `inset-inline-end`, `border-inline-start`, `text-align: start`, …) statt links und rechts, sodass ein einziges Stylesheet beide Richtungen abdeckt. Eine kleine `rtl.css` kümmert sich um den Rest: Sie spiegelt die Seitenleiste und richtungsabhängige Symbole (Pfeile, Zurück, Panel), die Schalter, Dropdown-Pfeile und die Seitenleiste auf schmalen Bildschirmen.
  - Code, Pfade, Terminals, Diffs, Mermaid-Diagramme, Tasten und Modellnamen bleiben links-nach-rechts. Chatnachrichten und Eingabefelder folgen ihrem eigenen Text (`unicode-bidi: plaintext`), sodass eine englische Antwort weiterhin von links nach rechts läuft.
  - `direction.js` setzt Sprache und Richtung vor dem ersten Zeichnen, damit die Seite nicht springt.
- **Hebräisch überall.** Jede sichtbare Zeichenkette der Weboberfläche und der Desktop-Shell liegt nun auf Hebräisch vor, einschließlich der langen Erläuterungen. Das sind 60 neue Wörterbucheinträge (8 weitere überarbeitet), 102 hebräische Muster für zusammengesetzte Meldungen (Zahlen, Namen, Pfade) und 32 neue Desktop-Shell-Zeichenketten (Über-Fenster, Updater-Fehler, Klangnamen). Namen wie Freehand, MCP, GitHub, Git, gh, `SKILL.md` und Modellnamen bleiben auf Englisch, und Pfade sowie Namen innerhalb eines hebräischen Satzes sind isoliert, damit sie nicht umgekehrt werden. Neuer Test: `tests/web_hebrew_complete.js` schlägt fehl, wenn irgendeiner Zeichenkette der Oberfläche oder der Shell eine hebräische Übersetzung fehlt.
- **Zwei Designs: CAB Parchment und Omarchy (Tokyo Night)** in den Farben der ADADP-CAB-Anwendung. Sie befinden sich unter Einstellungen → **Darstellung** → **Design** (auf Hebräisch: קלף CAB, Omarchy (לילה בטוקיו)) und färben Seite, Dropdowns samt Optionen, Einstellungen, Handbuch mit Mermaid-Diagrammen sowie „Über“. Jedes Fenster öffnet mit der Hintergrundfarbe seines Designs.
- **„Über Freehand“ ist ein eigenes Fenster**, gestaltet wie das Handbuch statt eines nativen Meldungsfensters: Version, Upstream-Version und Commit, Hinweis auf den inoffiziellen Build, Copyright (ADADP AI LTD) sowie Links zu Repository, Lizenz und Hinweisen zu Drittanbietersoftware. Es folgt dem Design, öffnet ohne Aufblitzen, erscheint bei Hebräisch auf Hebräisch und von rechts nach links und schließt mit `Esc` oder **Schließen**.

### Geändert
- Einstellungen → **Darstellung** → **Design** ist ein Dropdown-Menü (System, Hell, Dunkel, CAB Parchment, Omarchy).
- CI: Der hebräische Smoke-Test prüft außerdem, dass die Seite rechts-nach-links mit links-nach-rechts-Code dargestellt wird, das Handbuch dunkel öffnet und „Über“ auf Hebräisch öffnet und sich mit Esc und Close schließen lässt; zudem fotografiert er Einstellungen, beide neuen Designs und „Über“ auf Hebräisch und Englisch. `tests/desktop_themes_windows.js` prüft die Designs, die flackerfreien Fensteroptionen und dass keine physischen left/right-Angaben mehr in den Stylesheets stehen.

## [0.1.5-win.1] - 2026-12-10

### Geändert
- **Basiert auf FreeHand v0.1.5** (microsoft/FreeHand, Vorabversion): Notfall-Kontextkomprimierung, wenn automatische Zusammenfassungen deaktiviert sind, Entfernung von Terminal-Steuersequenzen aus der Terminal-Ausgabe, Mauskopieren im Terminal behält den Text exakt wie geschrieben bei, `~/.freehand` (`FREEHAND_HOME`) bleibt privat (0700), persistente MCP-Server werden nach einem Absturz neu gestartet und melden Socket-Fehler als Nachrichten, Rückgängigmachen einer reinen Groß-/Kleinschreibungs-Umbenennung und eine veraltete Snapshot-`index.lock` wurden behoben.
- Der Windows-Patch wurde darauf portiert. Zwei Konflikte, beide manuell aufgelöst:
  - `mcp.py`: Die TCP-Loopback-Broker-Adresse (`tcp:127.0.0.1:<port>:<secret>`) bleibt in der neu geschriebenen Upstream-Funktion `_sock_call` erhalten, samt Upstream-Timeout-Prüfung und Verpackung von Timeouts und Socket-Fehlern als `McpError`. Der versteckte Start, die `npx.cmd`-Suche und die Verarbeitung von `${secret:}`/`${gh:token}` sind unverändert; der neu gestartete persistente Server startet auf demselben versteckten Weg. (Der persistente Proxy selbst bleibt POSIX-only: Er benötigt einen Unix-Socket.)
  - `snapshots.py`: Der Lock-Shim (`fcntl` unter POSIX, `msvcrt` unter Windows) und der versteckte `git`-Start bleiben im neuen `_git`/`_locked` erhalten, die nun bei gehaltener Sperre auch eine veraltete `index.lock` bereinigen.
- `~/.freehand` 0700 (#412): Upstream fragt `os.getuid()` ab, was unter Windows nicht existiert, sodass jeder Start fehlgeschlagen wäre. Unter Windows wird die Prüfung übersprungen (der Ordner ist über seine ACL privat).
- Hebräisch: Der neue Komprimierungshinweis („Context compacted: … → ~… tokens“ und „Context nearly full, compacted as a fallback: …“) verfügt über hebräische (und chinesische) Muster.

## [0.1.4-win.3] - 2026-12-09

### Behoben
- **ACP, der Rest davon.** Beim Ausführen der eigenen ACP-Tests von Upstream unter Windows wurden drei echte Fehler entdeckt und behoben sowie vier Annahmen in den Tests korrigiert:
  - Ein Client, der aufhört stdout zu lesen, hielt den Agenten offen: Der blockierende Schreibvorgang konnte nicht ablaufen. Ein Hilfs-Thread übernimmt nun das Schreiben, und der Schreiber gibt wie unter POSIX nach `STALL_S` auf, sodass der Agent endet und nichts auf Pufferplatz wartet.
  - Die Prozessprüfungen der Tests nutzten `os.kill(pid, 0)`, was unter Windows den Prozess beendet (oder mit WinError 87 fehlschlägt), und `$$` in Git Bash ist keine Windows-PID. Sie nutzen nun `tests/pidutil.py` und `/proc/$$/winpid`.
  - Die Tests verglichen `pwd` (einen MSYS-Pfad, `/c/Users/...`) mit einem Windows-Pfad; sie nutzen jetzt `pwd -W`. Der Test „prompt taken first“ importierte `fcntl` direkt; er nutzt nun denselben Lock-Shim wie das Produkt. Der Broker hat unter Windows keinen privaten Socket-Ordner (er lauscht auf 127.0.0.1 mit einem Geheimnis), und die Marker-Pfad-Prüfung nutzte `/`, wo Windows `\` verwendet.
- CI führt `test_acp.py` und `test_acp_mcp.py` von Upstream als Pflicht-Tests auf dem Windows-Runner aus.

## [0.1.4-win.2] - 2026-12-09

### Hinzugefügt
- **ACP unter Windows.** `freehand acp` läuft: Ein Daemon-Thread liest stdin (Windows-Pipes lassen sich nicht mit `select()` abfragen), Schreibvorgänge blockieren, und der POSIX-Pfad bleibt unverändert. Der Sitzungs-MCP-Broker (`acp_mcp.py`) nutzt einen Loopback-Port mit sitzungsspezifischem Geheimnis statt eines Unix-Sockets, da Python unter Windows kein `AF_UNIX` kennt. Die „nicht verfügbar“-Meldung aus 0.1.4-win.1 ist verschwunden.
  - Tests: `tests/test_windows_acp.py` startet `freehand acp` über echte Pipes ohne Konsolenfenster, führt initialize, eine neue Sitzung und einen Prompt aus; CI führt zudem `scripts/smoke-acp.js` gegen die installierte `freehand.exe` sowie `test_acp.py` und `test_acp_mcp.py` von Upstream zur Information aus.
- **Hebräisch, vollständiger.**
  - Das Anwendungsmenü (File, Edit, View, Window, Help, mit Freehand Manual, Check for Updates… und About Freehand), das Infobereichsmenü, die Update- und Wiederherstellungsdialoge sowie das „Über“-Fenster folgen der Seitensprache und werden bei einem Wechsel neu aufgebaut (`desktop/windows/language.js`; die Seite meldet ihre Sprache per `freehandDesktop.setLanguage`).
  - 138 weitere Oberflächen-Zeichenketten ohne bisherigen hebräischen Eintrag (Meldungen, Git- und Projektdialoge, Einstellungshinweise) sowie die eigenen Texte der Desktop-Shell.
  - **Hebräisches Handbuch:** `docs/FREEHAND-MANUAL.he.md`. Der Viewer öffnet es, wenn die Sprache Hebräisch ist (sonst oder bei fehlender Datei Englisch), und richtet es nur in seinem eigenen Fenster rechts-nach-links aus, wobei Codeblöcke und Diagramme links-nach-rechts bleiben.
  - Das „Über“-Fenster ist übersetzt; als nativer Dialog ist es nicht rechts-nach-links ausgerichtet.
- Das Handbuch (Englisch und Hebräisch) und dieses Änderungsprotokoll decken ACP und die hebräischen Ergänzungen ab.

## [0.1.4-win.1] - 2026-12-09

### Geändert
- **Basiert auf FreeHand v0.1.4** (microsoft/FreeHand). Upstream-Änderungen: Die Browser-Oberfläche speichert ihr Token nicht mehr in einem Cookie (#289), ACP-Sitzungen (#228), MCP-Worker werden aus der mitgelieferten CLI der Desktop-App gestartet (#348), bessere Mathematikdarstellung im Chat, Blättern zwischen Bildern in der Vorschau, Rückgängigmachen und Zurückspulen unter Beibehaltung eigener Bearbeitungen sowie Modellkorrekturen.
- Der Windows-Patch wurde auf v0.1.4 portiert: Der MCP-stdio-Launcher löst weiterhin `npx` auf und startet versteckt, `${secret:...}` und `${gh:token}` funktionieren weiterhin in Argumenten, und die Sitzungs-MCP-Worker (`acp_mcp.py`) starten versteckt in einer eigenen Prozessgruppe und werden mit `taskkill /T` beendet.
- `freehand acp` lief in dieser Version unter Windows nicht (es wartet mit `select()` auf die stdin-Pipe); es meldete dies und beendete sich. Behoben in 0.1.4-win.2.
- Das neue Undo/Rewind-Merge und die Blob-Lesevorgänge starten `git` ohne Konsolenfenster; der Test für versteckte Konsolen hat beides abgesichert.
- Hebräische Zeichenketten für die neuen Bildvorschau-Schaltflächen. Das Handbuch beschreibt jetzt v0.1.4.

## [0.1.3-win.4] - 2026-12-09

### Hinzugefügt
- **Hilfe → Freehand-Handbuch** (`F1`) und **Einstellungen → Freehand-Handbuch** (nach „Über“): das Handbuch, [`docs/FREEHAND-MANUAL.md`](docs/FREEHAND-MANUAL.md), in einem eigenen Fenster.
  - Funktioniert offline: marked, DOMPurify und Mermaid sind gebündelt (`vendor/manual/`, beim Build gegen `SHA256SUMS` geprüft, Lizenzen enthalten). Nichts wird aus dem Netzwerk geladen.
  - Bereinigt HTML, öffnet Weblinks im Standardbrowser, scrollt zu `#`-Links und zum Inhaltsverzeichnis, zeichnet Tabellen, Code und Mermaid-Diagramme und folgt dem hellen oder dunklen Design der App.
  - Die Markdown-Pipeline folgt dem Viewer von `saharben/adadp-kanban-roadmap` (Copyright (c) 2026 ADADP AI LTD).
- **Hebräisch (עברית)** unter Einstellungen → Darstellung → Sprache, über eine nach englischem Text geschlüsselte Tabelle (`i18n-he.js`), wie beim Chinesischen. Kein Rechts-nach-links-Layout, und die Desktop-Menüleiste bleibt auf Englisch.
- Tests: `tests/desktop_manual_windows.js` (Menüpunkt, Einstellungseintrag, Links, Offline-Viewer sowie das Handbuch gerendert in Electron mit allen Diagrammen) und `tests/web_hebrew.js` (Tabellenabdeckung, englisch belassene Namen, Sprachwechsel). CI: Der Installer-Smoke-Test öffnet das Handbuch über die Einstellungen.

## [0.1.3-win.3] - 2026-12-09

### Behoben
- **Einstellungen → Skills → Importieren… lud eine .zip-Datei als Text.**
  - Ursache: Importieren… las jede gewählte Datei mit `file.text()` und legte sie im Editor „Skill schreiben“ ab. Der Name entstand aus dem Dateinamen, wobei nur `.md` entfernt wurde, sodass eine .zip als `PK…`-Zeichensalat namens `android-kotlin-skill.zip` erschien.
  - Eine .zip-Datei, erkannt am Namen oder am `PK`-Beginn, geht nun an den Skill-Installer, der vor jeder Installation die Vorschau zeigt.
  - Jede andere Datei, die kein UTF-8-Text ist, wird mit einer Meldung abgelehnt.
  - Der Name stammt aus dem Front Matter von SKILL.md; andernfalls wird ein Slug aus dem Dateinamen ohne Erweiterungen gebildet.
  - Der Dateiauswahldialog bietet nur Markdown-Dateien an.
- Der Text im leeren Zustand erwähnt jetzt **Installieren…** für eine .zip-Datei oder ein GitHub-Repository.

### Hinzugefügt
- **CI:** Der Installer-Smoke-Test steuert Einstellungen → Skills in der installierten App über das DevTools-Protokoll. Er klickt auf **Importieren…** und **Installieren… → .zip auswählen…**, antwortet dem Dateiauswahldialog mit `tests/fixtures/android-kotlin-skill.zip` und prüft, dass der Skill vollständig installiert wird.

## [0.1.3-win.2] - 2026-12-09

### Hinzugefügt
- **Beim Schließen in den Infobereich minimieren**, standardmäßig aktiv (Einstellungen → Allgemein):
  - Das Schließen des Fensters blendet Freehand als Symbol im Infobereich aus, mit dem Tooltip „Freehand (Unofficial Windows)“.
  - Ein Klick auf das Symbol zeigt das Fenster an. Sein Menü enthält Show Freehand, Check for Updates… und Quit.
  - Beim ersten Ausblenden des Fensters informiert eine einmalige Benachrichtigung darüber, dass Freehand weiterhin im Infobereich läuft.
  - Folgendes beendet weiterhin wirklich: Quit, File → Quit, Ctrl+Q, das Herunterfahren von Windows sowie Neustart und Installation eines Updates.
  - Ein erneutes Starten von Freehand zeigt das ausgeblendete Fenster an.
- **Hilfe → Über Freehand:**
  - Build-Version sowie Upstream-Version, Tag und Commit
  - Hinweis auf den inoffiziellen Build
  - Link zum Repository
  - Lizenz und Hinweise zu Drittanbietersoftware
- **Einstellungen → GitHub:**
  - erkennt gh und Git for Windows samt Versionen und installiert beides nach Bestätigung per winget
  - meldet sich mit `gh auth login --web` an (der Einmalcode wird angezeigt und der Browser geöffnet)
  - zeigt das Konto an und bietet `gh auth setup-git` sowie Abmelden
  - ein Schalter fügt den MCP-Server von GitHub hinzu, dessen Token bei jedem Aufruf über `gh auth token` bezogen und niemals von Freehand gespeichert wird
- **Einstellungen → MCP-Server → Aus Registry / Repo hinzufügen:**
  - durchsucht die offizielle MCP Registry oder akzeptiert eine GitHub-Repository-URL (zuerst Registry-Treffer, sonst Ableitung aus den Dateien)
  - fügt npm- (`npx`), PyPI- (`uvx`), OCI- (`docker`) und entfernte Server (`streamable-http`, `sse`) hinzu
  - zeigt vor dem Ausführen den exakten Befehl und jede Einstellung an
  - speichert Geheimnisse in der Windows-Anmeldeinformationsverwaltung
  - testet die Serververbindung durch Auflisten seiner Werkzeuge
  - bietet winget-Installationen von Node.js, uv und Docker an
- **Einstellungen → Skills → Installieren…:**
  - installiert Skills aus einem GitHub-Repository, einem Ordner darin oder einer .zip-Datei
  - zeigt eine Vorschau der Skills und prüft ihr Front Matter
  - installiert den gesamten Ordner jedes Skills
  - lehnt Archive mit Path Traversal oder Links ab
- **MCP-Konfigurationsverweise:**
  - `${secret:NAME}` (Anmeldeinformationsverwaltung) und `${gh:token}` werden beim Start eines Servers aufgelöst und niemals in `config.json` geschrieben
  - der MCP-Client spricht auch den älteren HTTP+SSE-Transport (`"transport": "sse"`)
- **CI:** Der Installer-Smoke-Test überwacht zwei normale App-Starts und schlägt fehl, falls ein Konsolenfenster erscheint.

### Behoben
- **Beim Start der App konnte ein cmd-Fenster kurz aufblitzen.**
  - Der Server-Launcher startet nun ganz ohne Konsole (`DETACHED_PROCESS`).
  - Der Hintergrundserver blendet jede ihm zugewiesene Konsole aus.
- **Die Modellauswahl einer neuen Sitzung listete dieselben Modelle doppelt auf** („ChatGPT“ und „OpenAI“).
  - Ursache: Eine schlüssellose ältere OpenAI-Verbindung fällt auf die ChatGPT-Anmeldung zurück.
  - Eine Verbindung, die in Dienst, Zugangsdaten und Modellen der Standardverbindung entspricht, wird nicht mehr als eigene Gruppe angezeigt.
- **Dropdown-Listen in den Einstellungen waren im dunklen Design unlesbar** (heller Text auf weißer Windows-Liste). Ihre Optionen erhalten nun die Farben des Designs.
- **Das Entfernen eines Skills** löscht nun (nach Bestätigung) dessen gesamten Ordner, nicht nur `SKILL.md`.

## [0.1.3-win.1] - 2026-12-09

### Hinzugefügt
- Erster nativer Windows-x64-Build von FreeHand v0.1.3: CLI, Hintergrundserver und Desktop-App ohne WSL, mit Updates aus den Releases dieses Repositorys.
