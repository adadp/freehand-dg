# Freehand DG: Überblick und Handbuch

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

Dieses Handbuch besteht aus vier Teilen: was Freehand DG ist, was die Windows-Edition hinzufügt, einige empfohlene Arbeitsabläufe sowie kurze Hinweise zur Fehlerbehebung. Es beschreibt Upstream-FreeHand v0.2.2 und Freehand DG 0.2.2-win.4. Um die Handbuchsprache zu ändern, öffnen Sie **Einstellungen → Darstellung → Sprache**, wählen Sie eine der zwanzig Sprachen und öffnen Sie **Hilfe → Freehand DG-Handbuch** (F1) erneut.


> Rückgängig und Zurückspulen mit Dateiwiederherstellung schützen bereits vorhandene ignorierte Dateien, wenn sich Git-Ignorierregeln oder der Branch ändern. Die standardmäßige Änderungsansicht zeigt deren Inhalte nicht. Historische Prüfpunkte mit unzureichenden Nachweisen bewahren mehrdeutige Dateien oder verweigern die Wiederherstellung; fehlt das aufgezeichnete Ende des Durchgangs, wird sie verweigert. Sichern Sie Ihre Dateien und prüfen Sie vorgeschlagene Änderungen vor der Wiederherstellung. Fehlen erforderliche Prüfpunkte oder gespeicherte Inhalte, wird die Dateiwiederherstellung vor Änderungen an Dateien oder am Unterhaltungsverlauf verweigert. Prüfpunkte können von Git-Objekten im Projekt abhängen, die bei der Repository-Bereinigung verschwinden können; sie sind keine Datensicherung. Unter Windows beträgt die begrenzte Wartezeit auf einen Prüfpunkt zehn Sekunden. Abgeschlossene Prüfpunkte, die bei einer erfolgreichen Wiederherstellung ordnungsgemäß verbraucht wurden, blockieren ein späteres gültiges Rückgängigmachen nicht mehr. Kann der Wiederherstellungsverlauf nicht abgeschlossen werden, wird eine weitere Dateiwiederherstellung verweigert; Dateien oder der Unterhaltungsverlauf können bereits geändert worden sein. Prüfen Sie Arbeitsbereich und Verlauf vor einem weiteren Rückgängig; wiederholen Sie die Wiederherstellung nicht. Ein Push zielt normalerweise auf den Namen des aktuellen Branches auf dem gewählten Remote, selbst wenn dieser einen anders benannten Branch verfolgt. Explizite upstream- oder tracking-Einstellungen werden berücksichtigt. Push- und Pull-Request-Bestätigungen zeigen das genaue Push-Ziel, Pull zeigt den verfolgten Branch. Snapshots überspringen gängige Teildownloads und einzelne Dateien über 10 MiB. Pro Runde gilt ein Budget von 100 MiB für geänderte Inhalte; geringer Speicherplatz kann Kontrollpunkte verhindern. Der Verlauf ist auf 100 Kontrollpunkte pro Sitzung begrenzt und verfällt nach 30 Tagen ohne neu aufgezeichnete Grenze. DG behält die Aufnahme über verifizierte Dateihandles, den Schutz ignorierter Pfade und vor Offenlegung, historische Wiederherstellungsprüfungen sowie die Wiederherstellung aus vorbereiteten Inhalten bei. Ein verworfener oder abgelaufener Kontrollpunkt ist kein erfolgreich verbrauchter Kontrollpunkt; unzureichende Abdeckung erfordert eine Ablehnung vor Änderungen an Dateien oder Gesprächsverlauf.

## Inhalt

1. [Was Freehand DG ist](#1-was-freehand-dg-ist)
2. [Freehand DG für Windows](#2-freehand-dg-für-windows-adadpfreehand-dg)
3. [Empfohlene Arbeitsabläufe](#3-empfohlene-arbeitsabläufe)
4. [Fehlerbehebung](#4-fehlerbehebung)

---

## 1. Was Freehand DG ist

Das Logo wird beim Öffnen des Fensters und beim Starten einer neuen Unterhaltung animiert. Wenn Windows reduzierte Bewegung anfordert, wird stattdessen das statische Logo angezeigt. Sie können diese Einstellung unter Windows-Einstellungen → Barrierefreiheit → Visuelle Effekte → Animationseffekte prüfen.

Freehand DG ist ADADPs Windows-Community-Build von FreeHand, einem Agenten-Harness von Microsoft Research. Es stellt einem Frontier-Modell eine kurze Beschreibung seiner Umgebung (etwa 200 Wörter), ein einziges Werkzeug (`bash`) sowie die Kontrolle über seinen eigenen Kontext zur Verfügung. Sie formulieren eine Aufgabe, und das Modell entscheidet selbst, wie es vorgeht: welche Dateien es liest, welche Befehle es ausführt und was es in seinem Speicher behält.

Sie können die DG-Desktop-App, die Browser-Oberfläche und die gebündelte CLI auf drei Arten nutzen. Sie teilen sich Sitzungen und Einstellungen, sobald sie mit demselben DG-Datenverzeichnis gestartet werden. Verwenden Sie das gebündelte `freehand.exe` von DG, falls Microsoft FreeHand ebenfalls im PATH liegt:

- **Desktop-App:** ein Fenster mit der Unterhaltung neben den Bereichen **Dateien**, **Änderungen (Changes)**, **Git** und **Vorschau (Preview)** sowie einer Terminal-Schublade.
- **Browser-Oberfläche:** Führen Sie `freehand web` aus, um dieselbe Oberfläche im Browser unter `127.0.0.1` zu öffnen.
- **Terminal-Oberfläche:** Führen Sie `freehand` in einem Projektordner aus. `freehand -p "task"` erledigt eine einzelne Aufgabe ohne Interaktion.

### Wie eine Unterhaltung funktioniert

```mermaid
flowchart TD
    U["Sie: eine Anfrage in der Unterhaltung"] --> C["Freehand DG ergänzt Kontext: Ordner, OS,<br/>AGENTS.md, Skill-Liste, MCP-Servernamen"]
    C --> M["Modell"]
    M -- "führt einen bash-Befehl aus" --> B["Shell: Dateien, git, Tests, Builds"]
    B -- "freehand mcp call" --> X["MCP-Server"]
    B -- "liest SKILL.md" --> S["Skills"]
    X --> B
    S --> B
    B -- "Ausgabe" --> M
    M -- "Antwort" --> R["Ergebnis: Antwort, geänderte Dateien, Diff"]
    R --> U
```

- **Ordner und Projekte.** Die Seitenleiste listet **Projekte** auf – die Ordner, in denen Sie gearbeitet haben, jeweils mit ihren Sitzungen. **Unterhaltungen** enthält Sitzungen ohne Projekt, die in einem von Freehand DG unter `~/.freehand-dg/workspaces/` angelegten Ordner arbeiten. Wenn Sie erstmals in einem Ordner arbeiten, fragt Freehand DG *„Vertrauen Sie den Dateien in diesem Ordner?“*. Die Antwort bestimmt lediglich, ob die `AGENTS.md` und die Projekt-Skills dieses Ordners an das Modell übergeben werden.
- **Modelle und Dienste.** Sie können sich mit einem ChatGPT-Tarif anmelden oder einen API-Schlüssel verwenden. Zu den Diensten gehören OpenAI, Anthropic, GitHub Copilot (experimentell), Amazon Bedrock, Azure, Google Vertex AI, OpenAI-kompatible Endpunkte und Gateways. Mit `/model` oder dem Modell-Chip neben der Senden-Schaltfläche wechseln Sie das Modell. Einstellungen → **Modelle** verwaltet gespeicherte Verbindungen.
- **Werkzeuge.** Das Modell hat genau ein Werkzeug, `bash`, und baut darauf alles Weitere auf. MCP-Server erreicht es über `freehand mcp tools` und `freehand mcp call`.
- **Skills.** Ein Skill ist ein Ordner mit einer `SKILL.md`. Das Modell sieht Name, Beschreibung und Pfad jedes Skills und liest die Datei, sobald eine Aufgabe passt. Mit `/NAME` bitten Sie das Modell, diesen Skill zu verwenden.
- **AGENTS.md.** Ihre eigene `~/.freehand-dg/AGENTS.md` sowie die `AGENTS.md`-Dateien eines vertrauenswürdigen Ordners werden der ersten Nachricht beigefügt.
- **Keine Bestätigungsabfrage.** Freehand DG hat keine Sandbox, und nichts fragt Sie vor dem Ausführen eines Befehls um Erlaubnis. Befehle laufen mit den Rechten Ihres Kontos. Ziehen Sie bei nicht vertrauenswürdigem Code eine Grenze um Freehand DG, etwa einen Container oder eine VM. Ein `pre_bash`-Hook in `config.json` kann Befehle ablehnen, und Undo kann Dateien wiederherstellen.

### Wichtigste Funktionen

- Streaming-Antworten, Unterbrechen mit **Esc** und Senden einer Nachricht, während das Modell arbeitet. Diese Nachricht fließt in den nächsten Schritt ein oder lenkt die laufende Antwort bei GPT-6-Modellen von OpenAI.
- Rückgängigmachen (Undo) und Zurückspulen (rewind). Vor jeder Ihrer Nachrichten werden Snapshots der Dateien erstellt, und **Diese rückgängig machen (Undo these)** oder `/undo` stellt sie wieder her. Die Wiederherstellung setzt einen verfügbaren, gültigen Prüfpunkt und gespeicherte Inhalte voraus.
- Ein Diff dessen, was sich seit Ihrer letzten Nachricht geändert hat, mit **Kommentar / Feedback (Comment / feedback)** zu einer Datei. Der Kommentar wandert in Ihren Entwurf, nicht direkt an das Modell.
- Git in der App: Status, Diffs, Stage, Commit, Branches, Fetch, Pull, Push und Pull Requests über `gh`.
- Worktrees, ein integriertes Terminal sowie Vorschauen von Dateien und lokalen Websites.
- Sitzungen: Suchen, Umbenennen, Anheften, Archivieren, Export als Webseite und ein Papierkorb zum Wiederherstellen.
- Neu in v0.1.4: Mathematik in Antworten wird besser gerendert, Sie können in der Vorschau zwischen Bildern blättern und wischen, und Undo sowie Rewind behalten Ihre eigenen Bearbeitungen bei. ACP-Sitzungen (`freehand acp`) ermöglichen Editoren und anderen Werkzeugen, Freehand DG mit sitzungsspezifischen MCP-Servern zu steuern; sie funktionieren seit win.2 auch im Windows-Build. Die Browser-Oberfläche speichert ihr Anmelde-Token nicht mehr in einem Cookie: Die Seite entfernt es aus der Adresse und sendet es in einem Header (Upstream #289).

### Eine Unterhaltung vor dem Senden einer Nachricht behalten

Klicken Sie auf den Titel einer neuen Unterhaltung, drücken Sie **F2** oder verwenden Sie `/rename`, um ihr vor dem Senden einen Namen zu geben. Dadurch wird sie lokal gespeichert, ohne eine Nachricht zu senden. Falls ein neuer Git-Worktree vorgemerkt ist, heben Sie diese Auswahl auf, bevor Sie die Unterhaltung ohne Senden benennen.

Geben Sie einer Unterhaltung einen Titel oder heften Sie sie an. Sie erscheint in ihrem gewohnten Bereich in der Seitenleiste und lässt sich über **Suchen (Search)** oder **Überall hin (Go anywhere)** wiederfinden. Eine unberührte leere Unterhaltung bleibt außerhalb des Verlaufs. Archivierte Unterhaltungen erscheinen weiterhin in der Suche. Eine Unterhaltung **Ohne Projekt (No project)** behält ihren ursprünglichen Arbeitsordner, wenn Sie deren Inhalt in ein Projekt kopieren oder verschieben; zum Öffnen dieses Ordners verwenden Sie **Dateien → Ordneraktionen → Arbeitsordner öffnen (Open working folder)**.

### Bereiche der Einstellungen

| Bereich | Zweck |
|---|---|
| Allgemein | Verhalten von Unterhaltungen, Editor zum Öffnen von Dateien, Benachrichtigungen sowie im Windows-Build: beim Schließen in den Infobereich minimieren, **Start (Startup)** (maximiert oder im Vollbild starten) und **Updates** (automatische Prüfungen und Downloads) |
| Darstellung | Design (System, Hell, Dunkel sowie im Windows-Build CAB Parchment und Omarchy), Schrift, Dichte, Sprache (zwanzig Sprachen) |
| Tastenkürzel | Tasten für häufige Aktionen anpassen |
| Modelle | Standardmodell, Verbindungen und Anmeldung |
| Kontext | Optionale automatische Zusammenfassung langer Unterhaltungen (standardmäßig aus) |
| MCP-Server | MCP-Server hinzufügen, prüfen und entfernen |
| Skills | Ihre Skills: installieren, importieren, schreiben, bearbeiten, entfernen |
| GitHub | Windows-Build: gh, Git for Windows, GitHub-Anmeldung, GitHub-MCP-Server |
| Nutzung | Geschätzte Kosten anhand des Token-Verbrauchs |
| Arbeitsbereiche (Workspaces) | Von Freehand DG angelegte Ordner für Unterhaltungen ohne Projekt |
| Papierkorb | Gelöschte Unterhaltungen |
| Über | Version und Dienststatus sowie (Windows-Build) **Neuigkeiten (What's new)** |
| Freehand-DG-Handbuch | Windows-Build: öffnet dieses Handbuch in einem eigenen Fenster |

### Tastenkürzel und Slash-Befehle

| Taste (Desktop-App / Browser) | Aktion |
|---|---|
| `Ctrl+N` | Neue Sitzung |
| `Ctrl+O` (Desktop-App) | Ordner öffnen |
| `Ctrl+K` | Überall hin / Sitzungen durchsuchen |
| `Ctrl+B` | Seitenleiste ein- oder ausblenden |
| `Ctrl+,` | Einstellungen |
| `Ctrl+F`, `Ctrl+G` | In der Unterhaltung suchen, nächster Treffer |
| `Alt+1` … `Alt+3` (Desktop-App) | Bereiche Dateien, Git, Terminal |
| `Enter` / `Shift+Enter` / `Ctrl+Enter` | Senden / neue Zeile / Folgeanfrage einreihen |
| `Esc` | Modell anhalten |

| Slash-Befehl | Aktion |
|---|---|
| `/new`, `/resume`, `/rename` | Sitzung starten, fortsetzen oder benennen |
| `/model`, `/effort` | Modell oder Denkaufwand wechseln |
| `/diff`, `/undo` | Änderungen ansehen, Dateien zurücksetzen |
| `/mcp`, `/skills` | Einstellungen für MCP-Server oder Skills öffnen |
| `/login`, `/settings`, `/help` | Anmelden, Einstellungen öffnen, Befehle auflisten |
| `/NAME` | Das Modell bitten, den Skill NAME zu verwenden |

Die Terminal-Oberfläche kennt weitere Tasten und Befehle wie `/init`, `/review` und `/export`. Sie werden mit `?` und `/help` aufgelistet.

---


## 2. Freehand DG für Windows (adadp/freehand-dg)

> Freehand DG ist eine Windows-Edition von Microsofts FreeHand-Projekt, unabhängig gepflegt von ADADP AI LTD. ADADP steht in keiner Verbindung zu Microsoft. Microsoft sponsert oder empfiehlt diese Edition nicht.

Microsoft FreeHand unterstützt macOS und Linux. Seine [v0.2.0-Vorschau](https://github.com/microsoft/FreeHand/releases/tag/v0.2.0) bietet zudem einen offiziellen nativen Windows-x64-Desktop-Installer, eine CLI und eine Browser-Oberfläche. Siehe den [Windows-Leitfaden](https://github.com/microsoft/FreeHand/blob/v0.2.0/docs/windows.md). Das Kompilieren aus dem Quellcode ist optional.

Freehand DG 0.2.2-win.4 ist eine eigenständige Windows-Edition auf Basis von Upstream v0.2.2. Beide nativen Editionen nutzen Git for Windows ohne WSL. DG ergänzt optionales Delivery Guard, überprüfbare Liefernachweise und menschliche Freigabeprotokolle, eine Oberfläche in zwanzig Sprachen mit Rechts-nach-links-Darstellung für Hebräisch und Arabisch, zusätzliche Designs, lokalisierte Handbücher sowie eigene Windows-Desktop- und Updater-Erweiterungen. Melden Sie DG-Probleme unter [adadp/freehand-dg](https://github.com/adadp/freehand-dg/issues); melden Sie Probleme mit Microsoft FreeHand dem Upstream-Projekt.

**Wichtig für Upgrades:** Freehand DG 0.2.2-win.4 verwendet `%USERPROFILE%\.freehand-dg`, getrennt von Microsoft FreeHands `%USERPROFILE%\.freehand`. Ein Upgrade von älteren DG-Versionen startet mit einem neuen Datenprofil, sofern das neue Stammverzeichnis noch nicht existiert. Alte Unterhaltungen, Entwürfe, Skills, Einstellungen und Anmeldedaten werden weder verschoben noch gelöscht. Nur Ihre gespeicherte Desktop-Sprache und Ihr Design werden in ein noch nicht vorhandenes DG-Standardverzeichnis übernommen; bestehende Einstellungen im neuen Verzeichnis und explizit überschriebene Profile werden nicht überschrieben. Eine leere Unterhaltungsliste bedeutet keinen Datenverlust. Bewahren Sie Ihren alten Ordner und Ihre Sicherung auf. Ein explizites `FREEHAND_HOME` überschreibt den Standard; lassen Sie beide Editionen nicht auf denselben Datenordner zeigen. Der gemeinsame Katalog `~/.agents/skills`, die Windows-Anmeldeinformationsverwaltung und externe Git-/GitHub-Zugangsdaten werden durch diesen Ordner nicht isoliert; explizite Nicht-Standard-Profile erkennen keine geteilten Skills.

**Vor dem Upgrade von 0.1.6-win.4:** Exportieren Sie noch in der ursprünglichen DG-Installation mit ihrem ursprünglichen Datenprofil die Unterhaltungen, die Sie später nachlesen möchten, als HTML (einschließlich Host-Quittungszusammenfassungen). Für versiegelte Delivery-Guard-Nachweise verwenden Sie separat Evidence → Export, um deren Markdown-Bericht zu speichern. Dies sind Referenzkopien, keine importierbaren Profile und keine vollständigen Quittungsjournale. Prüfen Sie sie vor dem Teilen. Beenden Sie beide Editionen und bewahren Sie eine private Sicherung des alten Datenordners sowie der DG-Desktop-Einstellungen auf. Kopieren Sie weder `auth.json`, noch Zugangsdaten oder den gesamten alten Ordner in das neue Profil und lassen Sie beide Editionen nicht auf dasselbe Stammverzeichnis zeigen. Für ein Rollback beenden Sie DG und stellen den verifizierten älteren Installer an seinem ursprünglichen Speicherort wieder her; behalten Sie beide Datenordner und nutzen Sie das alte Stammverzeichnis erst, nachdem Sie bestätigt haben, dass Microsoft FreeHand es nicht verwendet. Wird nach dem Upgrade Zugriff auf alte Daten benötigt, bewahren Sie das Original auf und prüfen Sie die Wiederherstellung zuerst an einer separaten Kopie. Siehe die [Koexistenz- und Wiederherstellungsprüfungen](https://github.com/adadp/freehand-dg/blob/main/docs/EDITION-ACCEPTANCE.md) für die getesteten Szenarien.

### Installation

1. **Git for Windows ist erforderlich.** Installieren Sie es über die optionale Setup-Auswahl oder folgen Sie [Git for Windows einrichten](#git-for-windows-einrichten-erforderlich) weiter unten.
2. **Laden Sie herunter:** `Freehand-DG-Windows-<version>-x64-Setup.exe` (Versionen vor 0.1.6-win.4 hießen `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`) und `SHA256SUMS.txt` aus dem [neuesten Release](https://github.com/adadp/freehand-dg/releases/latest).
3. **Prüfen Sie den Download:** Führen Sie in PowerShell `Get-FileHash .\Freehand-*-Windows-*.exe` aus und vergleichen Sie den Hash mit der Zeile für diese Datei in `SHA256SUMS.txt`.
4. **Führen Sie den Installer nach der Prüfung aus.** Auch ein digital signierter Installer kann SmartScreen auslösen. Prüfen Sie Herausgeber, erwarteten Signaturstatus und Prüfsumme auf der GitHub-Releaseseite. Setup bietet eine benutzerbezogene Installation mit freier Ordnerwahl. In 0.2.2-win.4 lautet der Standardordner für eine neue Installation pro Benutzer `%LOCALAPPDATA%\Programs\freehand-dg`. Ein Upgrade behält einen gültigen separaten DG-Installationsordner bei. Wählen Sie nie den Microsoft-Ordner `freehand-desktop`. Meldet Setup eine gemischte Installation oder eine nicht auflösbare alte Registrierung, brechen Sie ab und holen Sie Wiederherstellungshinweise ein; löschen Sie kein Profil. Beenden Sie aktive Arbeiten und Freehand DG; der Hintergrunddienst kann bis zum Leerlauf weiterlaufen. Setup und Deinstallation verweigern den Vorgang bei laufender DG-App oder laufendem DG-Dienst, statt den Prozess zwangsweise zu beenden.
5. **Starten Sie Freehand DG** über das Startmenü, sobald Git for Windows bereit ist, und melden Sie sich an. (Eine aktualisierte Installation kann ihre bisherige verwaltete Verknüpfung behalten, falls der neue Name belegt ist.)

### Git for Windows einrichten (erforderlich)

Freehand DG verwendet sowohl **Git** als auch **Git Bash** für Repositories, die Verfolgung von Dateiänderungen und Shell-Befehle. Git for Windows ist erforderlich, damit Freehand DG korrekt funktioniert. Die optionale, nicht angehakte Git-Installationsoption auf der letzten Setup-Seite erscheint bei einer Neuinstallation, wenn Git fehlt. Erscheint sie, schließen Sie Freehand DG Setup ab, führen Sie den eigenen Git-Installer zu Ende und starten Sie Freehand DG anschließend über das Startmenü. Dabei wird WinGets Eintrag `Git.Git` aus der offiziellen Quelle `winget` mit interaktiven Optionen und ohne automatisches Upgrade genutzt. WinGet ist ein von Microsoft gepflegter Katalog, nicht vom Git-for-Windows-Projekt. Fehlt WinGet, nutzen Sie den [offiziellen Download von Git for Windows](https://git-scm.com/download/win). Abbruch, Offline-Modus oder Überspringen machen die Installation von Freehand DG nicht rückgängig. Installieren Sie Git, bevor Sie Freehand DG verwenden. Ist Git teilweise konfiguriert, folgen Sie den Empfehlungen unten, statt blind neu zu installieren.

Wenn Git Setup viele Auswahlmöglichkeiten zeigt, nutzen Sie diese Empfehlungen. Die Optionen können je nach Installer-Version leicht variieren; siehe die [offizielle Referenz der GUI-Einstellungen](https://gitforwindows.org/mapping-between-git-installer-gui-settings-and-command-line-arguments.html).

| Setup-Seite | Empfohlene Auswahl | Warum |
|---|---|---|
| Zielort / Komponenten | Standardpfad von Git for Windows und Standardkomponenten samt Git Bash beibehalten. Verknüpfungen, Git GUI, Dateizuordnungen und Git LFS sind persönliche Wahl. | Die Standarderkennung funktioniert; WSL-bash ist kein Ersatz. |
| Standardeditor | Nano oder Visual Studio Code / Ihr bevorzugter Editor, sofern bereits installiert. | Wählen Sie einen Editor, den Sie für Commit-Nachrichten bedienen können; Vim ist nicht erforderlich. |
| Name des initialen Branches | Mit `main` überschreiben. | Wirkt sich nur auf neue Repositories aus; bestehende Branches bleiben unverändert. |
| PATH | **Git from the command line and also from 3rd-party software** (mittlere Option, erforderlich für zuverlässigen Betrieb von Freehand DG). | Freehand DG benötigt `git.exe` im PATH; vermeiden Sie das globale Ersetzen von Windows-Systembefehlen durch Unix-Werkzeuge. |
| SSH-Programm | Gebündeltes OpenSSH (Bundled OpenSSH). | Funktioniert ohne separate SSH-Einrichtung. Eine bestehende verwaltete SSH-Konfiguration kann stattdessen externes OpenSSH nutzen. |
| HTTPS-Transport | Native Windows Secure Channel Library (Schannel); OpenSSL wird ebenfalls unterstützt. | Nutzt das Windows-Zertifikatsvertrauen, besonders hilfreich auf verwalteten PCs. Deaktivieren Sie niemals die TLS-Prüfung. |
| Zeilenenden | Checkout as-is, commit Unix-style line endings (empfohlen für plattformübergreifenden Code). | Vermeidet unbeabsichtigte Umwandlungen; respektieren Sie stets die `.gitattributes` des Repositorys und die Projektrichtlinie. |
| Git-Bash-Terminal | MinTTY (Standard) oder Windows-Konsole nach Vorliebe. | Betrifft nur Ihr interaktives Git-Bash-Fenster, nicht das interne Terminal von Freehand DG. |
| Standardverhalten von `git pull` | Only ever fast-forward (empfohlen). | Wenn Branches auseinanderlaufen, stoppt Git und fragt Sie; es führt keinen stillen Merge oder Rebase durch. |
| Credential Helper | Git Credential Manager. | Sichere browserbasierte Anmeldung bei Bedarf. GitHub CLI ist separat und optional; fügen Sie niemals Geheimnisse in Chats ein. |
| Zusatz- / experimentelle Optionen | Dateisystem-Caching aktivieren; symbolische Links deaktiviert lassen, sofern Ihr Projekt sie nicht ausdrücklich benötigt und der Host sie unterstützt. Experimentelle Optionen auf Standard belassen. | Vermeidet zusätzliche Windows-Änderungen und Berechtigungsanforderungen. |

Schließen und öffnen Sie Ihr Terminal nach Git Setup neu. Prüfen Sie in einer **neuen PowerShell**:

```powershell
git --version
where.exe git
```

Öffnen Sie anschließend **Git Bash** über das Startmenü und führen Sie aus:

```bash
bash --version
git --version
```

Beide müssen Versionen ausgeben. Findet PowerShell Git nicht, öffnen Sie den Git-Installer erneut und wählen Sie die mittlere PATH-Option oder wenden Sie sich an Ihre Administration. Ist Git Bash nicht verfügbar, installieren Sie die reguläre Distribution von Git for Windows. Starten Sie Freehand DG neu und prüfen Sie **Einstellungen → GitHub → Werkzeuge**. Befolgen Sie die genehmigten Installations- und Sicherheitsrichtlinien Ihrer Organisation. Bestehende Git-Einstellungen, Repositories, Zugangsdaten und Git-Installationen werden durch Freehand DG Setup oder dessen Deinstallationsprogramm weder verändert noch entfernt.

### Wie Updates Sie erreichen

Die automatische Prüfung auf neue Microsoft-Releases (`watch-upstream`) ist derzeit deaktiviert. Sobald ADADP ein DG-Release auf GitHub veröffentlicht, kann die Desktop-App entsprechend Ihren Einstellungen danach suchen und es herunterladen.

```mermaid
flowchart TD
    RL["ADADP veröffentlicht ein Freehand-DG-Release auf GitHub"]
    RL --> A["App prüft leise 15 s nach dem Start<br/>und jede Stunde (wenn der Schalter aktiv ist),<br/>oder über Hilfe → Nach Updates suchen…"]
    A --> Q{"Neueres<br/>Release?"}
    Q -- "nein" --> Z["Keine Anzeige<br/>(Update-Fenster meldet: Auf dem neuesten Stand)"]
    Q -- "ja" --> D{"Download im<br/>Hintergrund aktiv?"}
    D -- "nein" --> AV["Hinweis: Update verfügbar.<br/>Herunterladen"]
    AV --> V
    D -- "ja" --> V["Leise herunterladen, SHA-512<br/>aus latest.yml prüfen"]
    V --> RS["Hinweis: Update bereit.<br/>Zum Aktualisieren neu starten"]
    RS --> IN["Installation beim Neustart oder Beenden,<br/>sobald der Hintergrunddienst anhalten kann"]
    IN --> WN["Erster Start der neuen Version:<br/>Neuigkeiten öffnet sich einmal"]
```

Die App liest ausschließlich Releases von adadp/freehand-dg, niemals Microsofts Release-Feeds. Seit 0.1.5-win.3 aktualisiert sie sich wie andere Desktop-Apps: Sie prüft und lädt leise herunter und zeigt über dem unteren Rand der Seitenleiste einen kleinen Hinweis, sobald ein Update bereitsteht; **Zum Aktualisieren neu starten** installiert es, und es kann auch beim Beenden von Freehand DG installiert werden. Unter Einstellungen → **Allgemein** → **Updates** gibt es zwei Schalter (**Automatisch nach Updates suchen**, **Updates automatisch im Hintergrund herunterladen**), beide standardmäßig aktiv. Hilfe → **Nach Updates suchen…** öffnet das Update-Fenster mit Prüfung, neuer Version samt Hinweisen, Download-Fortschritt und **Zum Aktualisieren neu starten**.

Bei deaktivierten automatischen Downloads zeigt der Hinweis **Update verfügbar** mit **Herunterladen**. Im Update-Fenster bewahrt **Später** ein heruntergeladenes Update für den nächsten Start oder das Beenden auf. Nach einem Update öffnet sich das Fenster **Neuigkeiten (What's new)** einmal automatisch: dasselbe Fenster wie **Hilfe → Neuigkeiten**, mit allen Releases links und dem neuesten ausgewählt (siehe Tabelle unten).

### Freehand DG sicher schließen und aktualisieren

- **Minimieren** (`–`) belässt Freehand DG in der Taskleiste. **Schließen** (`X`) blendet das Fenster standardmäßig in den Infobereich aus. Klicken Sie auf das Symbol im Infobereich, um es wieder anzuzeigen. Schalten Sie **Beim Schließen in den Infobereich minimieren** unter Einstellungen → **Allgemein** aus, beendet das Schließen des letzten Fensters die Desktop-App.
- **Datei → Freehand vollständig beenden** (Ctrl+Q) oder derselbe Befehl im Infobereich speichert Entwürfe und stoppt den inaktiven Dienst. Schließen Sie zuerst laufende Aufgaben und integrierte Terminals ab; sie verhindern das vollständige Beenden.
- Standardmäßig stoppt der Dienst nach **10 Minuten Inaktivität**. Der Countdown läuft nicht, solange eine Unterhaltungsaufgabe oder ein Terminal aktiv ist oder eine Freehand-DG-Seite noch auf Updates wartet – auch in einem anderen Browser-Tab. Das Schließen des Desktop-Fensters startet also keinen festen Zehn-Minuten-Countdown.
- Beenden Sie vor einem Upgrade laufende Aufgaben, sichern Sie Entwürfe und Terminal-Arbeiten, stoppen Sie beendete Terminals und schließen Sie weitere Freehand-DG-Seiten. Für ein In-App-Update wählen Sie **Zum Aktualisieren neu starten**. Ein heruntergeladenes Update kann auch beim Beenden installiert werden. Freehand DG verschiebt die Installation, wenn der Dienst beschäftigt ist oder nicht sicher gestoppt werden kann.
- Für ein manuelles Upgrade verwenden Sie **Datei → Freehand vollständig beenden** oder denselben Befehl im Infobereich, bevor Sie den Installer starten. Verschieben Sie das Upgrade, falls der Dienst noch aktiv ist; erzwingen Sie kein Beenden, um die Warnung zu umgehen.
- **Upgrade auf die 0.2.0-basierte Edition:** Lesen Sie vor dem Upgrade den Hinweis zum separaten Stammverzeichnis am Anfang dieses Abschnitts. Das alte Datenprofil wird nicht automatisch migriert.
- **Ältere Installationen.** Der Installer wurde in 0.1.6-win.4 umbenannt. Wenn Sie 0.1.6-win.2 oder älter nutzen, sichern Sie zuerst das alte Profil und laden, prüfen und starten Sie den neuesten DG-Installer anschließend manuell.

### Besonderheiten der nativen Portierung

- **Git Bash.** Die Befehle des Modells, `!commands` und Hooks laufen in `bash.exe` von Git for Windows. Das `bash.exe` von WSL wird niemals verwendet. Windows-Pfade sehen in dieser Shell wie `/c/...` aus.
- **ConPTY.** Das integrierte Terminal nutzt das native Windows-ConPTY aus dem Upstream, ohne pywinpty. Es berücksichtigt `FREEHAND_TERMINAL_SHELL`, danach eine unterstützte `SHELL`, Git Bash, PowerShell und schließlich cmd. Dieses vom Benutzer bediente Terminal ist vom Git-Bash-Werkzeug des Agenten getrennt.
- **ACP.** `freehand acp` läuft unter Windows wie unter Linux und macOS: JSON-RPC über stdin und stdout. Da Windows-Pipes nicht abgefragt (polled) werden können, liest ein Hintergrund-Thread stdin, und Schreibvorgänge blockieren. Da Python unter Windows keine Unix-Sockets kennt, lauscht der Broker, über den die `freehand mcp`-Befehle des Modells die MCP-Server der Sitzung erreichen, auf einem Loopback-Port, und jede Anfrage trägt ein Geheimnis aus dem Ordner der Sitzung. Diese Server starten versteckt in einer eigenen Prozessgruppe und werden mit `taskkill /T` beendet.
- **Versteckte Konsolen.** Hintergrundprozesse (git, bash, Hooks, MCP-Server) starten ohne Konsole, sodass kein Fenster aufblitzt. Seit win.2 hat auch der von der Desktop-App gestartete Launcher keinerlei Konsole mehr.

### Durch den Windows-Build ergänzte Funktionen

| Funktion | Klickpfad | Was sie tut |
|---|---|---|
| GitHub | Einstellungen → **GitHub** | **Werkzeuge:** zeigt an, ob gh und Git for Windows samt Versionen installiert sind, und bietet **Mit winget installieren…** an, nachdem der Befehl angezeigt und bestätigt wurde.<br/>**Konto:** **Mit GitHub anmelden** führt `gh auth login --web --git-protocol https` aus. Der Einmalcode erscheint mit **Code kopieren**, und github.com/login/device öffnet sich. Nach der Anmeldung stehen **Git-Zugangsdaten einrichten** (`gh auth setup-git`) und **Abmelden…** bereit.<br/>**MCP:** Der Schalter **GitHub-MCP-Server hinzufügen** fügt `https://api.githubcopilot.com/mcp/` hinzu. Sein Header lautet `Bearer ${gh:token}`, sodass Freehand DG das Token jedes Mal bei gh abruft und niemals speichert. |
| MCP-Installer | Einstellungen → **MCP-Server** → **Aus Registry / Repo hinzufügen** | Durchsucht die offizielle MCP Registry oder akzeptiert eine GitHub-Repository-URL. Unterstützt npm (`npx`), PyPI (`uvx`), Docker-Images und entfernte Server (Streamable HTTP, SSE). Nichts läuft ohne Ihre Bestätigung. |
| Skill-Installer | Einstellungen → **Skills** → **Installieren…** | Liest ein GitHub-Repository, einen Ordner `tree/<branch>/<path>` oder eine `.zip`-Datei. Er listet gefundene Skills auf, prüft ihr Front Matter und installiert nach Auswahl von **Installieren** jeden Skill vollständig im Skills-Ordner. |
| Importieren… | Einstellungen → **Skills** → **Importieren…** | Für eine einzelne `SKILL.md`. Seit win.3 öffnet eine hier gewählte `.zip`-Datei die Vorschau von Installieren…. Andere Nicht-Textdateien werden mit einer Meldung abgelehnt. Der Name stammt aus dem Front Matter oder ist ein Slug des Dateinamens. |
| Beim Schließen in den Infobereich minimieren  |  Einstellungen → **Allgemein** | Standardmäßig wird das Fenster beim Schließen im Infobereich ausgeblendet. Ein Klick auf das Symbol stellt es wieder her; das Menü bietet Anzeigen und vollständiges Beenden, wobei Entwürfe gespeichert und der inaktive Dienst gestoppt werden. |
| Über | **Hilfe → Über Freehand DG** | Ein eigenes Fenster mit Build-Version, Upstream-Version und Commit, Hinweis auf den inoffiziellen Build, Copyright sowie Links zu Repository, Lizenz und Hinweisen zu Drittanbietersoftware. Es folgt Design und Sprache und schließt mit `Esc` oder der Schließen-Schaltfläche der Titelleiste. |
| Updates | Automatisch; **Hilfe → Nach Updates suchen…**; Einstellungen → **Allgemein** → **Updates** | Prüft leise 15 Sekunden nach dem Start und anschließend stündlich bei geöffneter App (sowie nach dem Aufwachen aus dem Energiesparmodus), lädt im Hintergrund herunter und zeigt **Update bereit → Zum Aktualisieren neu starten** in der Seitenleiste; das Update kann auch beim Beenden installiert werden. **Nach Updates suchen…** öffnet das Update-Fenster (Prüfung, aktuell, neue Version samt Hinweisen, Fortschritt, Neustart oder Fehler). Zwei Schalter, beide standardmäßig aktiv: automatische Prüfungen und automatische Downloads. |
| Startoptionen | Einstellungen → **Allgemein** → **Start** | Zwei Schalter, beide **standardmäßig aus**: **Freehand DG maximiert starten** und **Freehand DG im Vollbild starten**. Sie greifen beim nächsten Start; das Fenster öffnet weiterhin unsichtbar in der Designfarbe und erscheint nach dem Zeichnen der Seite direkt maximiert oder im Vollbild. Beide schließen sich aus: Aktivieren des einen deaktiviert den anderen (enthält eine Einstellungsdatei beide, gewinnt Vollbild). `F11` verlässt den Vollbildmodus. Die letzte normale Fensterposition bleibt gespeichert, sodass beim Verlassen von Maximieren oder Vollbild der frühere Platz wiederhergestellt wird; Positionen auf getrennten Bildschirmen werden verworfen. |
| Neuigkeiten (What's new) | Öffnet automatisch beim ersten Start nach einem Update; **Hilfe → Neuigkeiten**; Einstellungen → **Über** → **Neuigkeiten** | Ein Fenster wie „Über“ und das Update-Fenster (im aktuellen Design, auf Hebräisch rechts-nach-links, ohne Aufblitzen, schließt mit `Esc` oder über die Titelleiste). Es listet links alle Releases auf, das neueste oben und ausgewählt, und zeigt für das gewählte Release zwei Abschnitte: **Änderungen des ursprünglichen FreeHand** (beim ersten Release auf Basis der jeweiligen Upstream-Version) und **Änderungen dieses Windows-Builds** (hinzugefügt, geändert, behoben). Aussehen und Bedienung sind identisch, ob automatisch nach einem Update oder über das Menü geöffnet. Das Kontrollkästchen in der Fußzeile **Beim nächsten Start wieder anzeigen** ist bei jedem Öffnen deaktiviert; jedes Schließen markiert diese Hinweise als gesehen, und nur bei gesetztem Haken erscheinen sie beim nächsten Start erneut. Eine Neuinstallation zeigt nichts an. |
| Freehand-DG-Handbuch | **Hilfe → Freehand-DG-Handbuch** (`F1`) oder Einstellungen → **Freehand-DG-Handbuch** → **Handbuch öffnen** | Öffnet dieses Handbuch in einem eigenen Fenster. Es funktioniert offline: Markdown-Viewer und Mermaid-Diagramme sind mit der App gebündelt, nichts wird aus dem Internet geladen. Das Inhaltsverzeichnis links und `#`-Links springen innerhalb der Seite, Weblinks öffnen sich im Standardbrowser, und die Farben folgen dem App-Design (das Fenster öffnet direkt darin ohne weißes Aufblitzen). |
| Hebräisch | Einstellungen → **Darstellung** → **Sprache** → **עברית** | Übersetzt die Oberflächentexte (Seitenleiste, Einstellungen, Bereiche, Schaltflächen, Tooltips). Namen wie Freehand DG, MCP, GitHub, Git, gh, `SKILL.md` und `AGENTS.md` bleiben auf Englisch. Auch die Desktop-Menüs (File, Edit, View, Window, Help), das Infobereichsmenü, Update- und Wiederherstellungsdialoge sowie **Über Freehand DG** folgen der Sprache, und die Menüs wechseln sofort. Seit 0.1.5-win.2 ist die gesamte Seite rechts-nach-links ausgerichtet, mit Seitenleiste rechts, und wechselt sofort. Code, Pfade, Terminals und Diagramme bleiben links-nach-rechts, und jede Chatnachricht folgt ihrem eigenen Text, sodass eine englische Antwort links-nach-rechts läuft. Das Handbuch öffnet auf Hebräisch (`FREEHAND-MANUAL.he.md`), rechts-nach-links; fehlt die Datei, wird auf Englisch zurückgegriffen. In der Modellliste und im Modell-Chip neben der Senden-Schaltfläche behält das Markensymbol eines Modells auf Hebräisch wie auf Englisch einen Abstand vor dem Namen. |
| Designs | Einstellungen → **Darstellung** → **Design** | Neben System, Hell und Dunkel: **CAB Parchment**, ein warmes Papierdesign, und **Omarchy (Tokyo Night)**, ein dunkelblaues Design – beide in den Farben der ADADP-CAB-Anwendung. Sie färben Seite, Einstellungen, Dropdowns, das Handbuch samt Diagrammen sowie „Über“. |

```mermaid
flowchart TD
    S["Einstellungen → MCP-Server →<br/>Aus Registry / Repo hinzufügen"] --> Q["MCP Registry durchsuchen<br/>oder GitHub-Repo-URL einfügen"]
    Q --> C["Server auswählen"]
    C --> W["Ausführungsart wählen:<br/>npx, uvx, docker oder entfernt"]
    W --> F["Einstellungen ausfüllen; Geheimnisse<br/>kommen in Passwortfelder"]
    F --> P{"Laufzeit installiert?<br/>Node.js, uv, Docker"}
    P -- "nein" --> WI["Mit winget installieren…<br/>(nach Bestätigung)"]
    WI --> RV
    P -- "ja" --> RV["Prüfen und hinzufügen…: exakter Befehl,<br/>Quelle, Speicherort der Geheimnisse"]
    RV -- "abbrechen" --> S
    RV -- "Hinzufügen und testen" --> ST["Geheimnisse in der Windows-<br/>Anmeldeinformationsverwaltung als Freehand/NAME gespeichert"]
    ST --> CF["Server in config.json eingetragen;<br/>enthält nur Namen der Geheimnisse"]
    CF --> TT["Test: Werkzeuge des Servers auflisten"]
```

### Optionales Aktualisieren des Anthropic-Caches

Unter Windows bleibt das kostenpflichtige Aktualisieren des Caches standardmäßig ausgeschaltet. In einer normalen Anthropic-Sitzung kann das Auffrischen eines zwischengespeicherten Prompts während eines langen Befehls Anbieterkosten verursachen, selbst wenn keine Antwort erscheint. Die Sitzungssumme umfasst diese Kosten und weist sie separat aus. Delivery Guard deaktiviert diese Aktualisierungen immer.

Zum ausdrücklichen Aktivieren ergänzen Sie das Feld `"cache_keepalive_s": 240` im vorhandenen JSON-Objekt in `config.json`. Wählen Sie ein Intervall größer als null und unter 300 Sekunden. Setzen Sie es zum Deaktivieren auf `0` oder `null`. Eine gespeicherte Sitzung kann ein explizit konfiguriertes Intervall beibehalten.

Beispielkonfiguration mit deaktiviertem Cache-Refresh:

```json
{"cache_keepalive_s": 0}
```

### Delivery Guard 0.3.0

**Hier beginnen.** Wählen Sie **Delivery Guard ausprobieren** für geführte, deutlich gekennzeichnete Simulationen von geändertem Code und einer geänderten Testerwartung. Diese Beispiele erzeugen keine Modellaufrufe, Dateien oder Auslieferungsentscheidungen. Für eine echte Begutachtung wählen Sie **Meine Änderungen begutachten** und einen verfügbaren Text-Diff in Git. Prüfen Sie die Anforderung, den zu übermittelnden Text und den Verarbeitungsweg, bevor Sie bewusst senden. Nehmen Sie die beabsichtigten Änderungen vor der Begutachtung eines gestagten Diffs in den Index auf.

Wählen Sie nach einer abgeschlossenen Begutachtung **Nachweise anzeigen** und erstellen Sie eine Versiegelung für genau diesen Begutachtungsbeleg. Formularfehler erhalten die ausgewählte Begutachtung und die Eingaben. Reviewgebundene Freigabe, manuelle Freigabe ohne Begutachtung und historische Entscheidungen haben unterschiedliche Bezeichnungen; eine erfolgreiche Prüfung ist keine Abnahme. Wenn sich gebundene Nachweise ändern, führen Sie eine neue Begutachtung aus und versiegeln Sie ihren neuen Beleg. Der Zeitpunkt der letzten Prüfung bezeichnet eine Beobachtung, keine kontinuierliche Überwachung. Prüfen Sie den aktuellen Zustand vor einer Entscheidung. Die Bestätigung akzeptiert einen konkreten Befund, ohne ihn zu beheben oder die Auslieferung freizugeben. Der optionale Commit-Hinweis zeigt zuletzt erfasste Nachweise und unverifizierte Abdeckung an, ohne eine neue Prüfung im Bestätigungsdialog auszulösen oder Git zu blockieren.

[Review-Demo ansehen](https://freehand.adadp.com/#demo) (35 Sekunden) · [Abrechnungsbeispiel ansehen](https://freehand.adadp.com/#evidence) (42 Sekunden)

Im Abrechnungsbeispiel deckt das Review `return subtotal + tax` ab. Jemand entfernt `+ tax`, bevor Sie die Nachweise versiegeln. Delivery Guard erkennt die Änderung und deaktiviert **Freigabe protokollieren (Record approval)**. Prüfen Sie den aktualisierten Diff und versiegeln Sie die neue Quittung, bevor Sie entscheiden. Die Modellantwort ist geskriptet. Die lokale Nachweisprüfung läuft in einem Test-Git-Projekt.

**Route und Quittung.** Die Anzeige neben Senden (Send) zeigt Normaler Chat (Regular chat), geschütztes Review (guarded Review) oder lokales Probe, Work bzw. Verify. Die Vorschau des ausgehenden Textes benennt die gewählte Verbindung, das Zeitlimit und das Versuchslimit; die Kopfzeile gehört nicht zum Review-Text. Der Host prüft beim Senden erneut. Ein blockierter oder ungültiger Befehl lässt den Entwurf unverändert. Eine Quittung unterscheidet erlaubte, reservierte und abgesandte Versuche, lokale Bereinigung, beobachtete Nutzung und Abnahmestatus HOLD. Fehlende Nutzung wird als Unknown angezeigt. Gits Aktion Review selected diff öffnet eine ausdrückliche Review-Vorschau; ergänzen Sie eine Anforderung und prüfen Sie ausgewählten Text und Seite vor dem Senden. Ändert sich der Diff, aktualisieren Sie und wählen Sie neu aus. Kopieren (Copy) bewahrt einen bereits belegten Entwurf. Der Bereich Änderungen seit dem letzten Checkpoint (Changes since last checkpoint) vergleicht mit dem Unterhaltungs-Checkpoint, nicht mit Git-Status; manuelle Bearbeitungen sind enthalten. Nutzen Sie Git-Änderungen anzeigen (View Git changes), um Repository-Änderungen zu sehen. Der Anzeigename Freehand DG verändert weder die bestehende Produkt- noch die Profilidentität.

Wählen Sie das **Delivery Guard**-Schild neben **Anhängen (Attach)**. Das Feld listet **Probe**, **Review**, **Work** und **Verify** auf. Das Schild öffnet sich auf Probe, einer lokalen Fähigkeitsprüfung. Die Auswahl von `/adadp-delivery-guard` im Slash-Menü öffnet dasselbe Feld, ohne etwas zu senden. Klappen Sie **Parameter und Grenzen (Parameters and limits)** für beide Probe-Formen auf. **Beispiel einfügen (Insert example)** füllt einen geeigneten leeren Composer, ohne etwas zu senden; bearbeiten Sie das Beispiel und wählen Sie dann ausdrücklich **Senden (Send)**. Enthält der Composer Text (auch Leerzeichen), einen Anhang oder ist beschäftigt, verwenden Sie stattdessen **Kopieren (Copy)**. Das Öffnen oder Schließen des Felds aktiviert Guard nicht und ändert den Entwurf nicht.

Nutzen Sie Delivery Guard, um einen Plan zu prüfen, eine fehlende Anforderung zu erkennen oder eine kleine Textänderung auszuprobieren und zu verifizieren, ohne Ihre Dateien anzutasten. Es ist gebündelt und standardmäßig deaktiviert. Nur ein Befehl, den Sie direkt aus dem Chatfeld senden, startet es. Normaler Chat bleibt unverändert; jeder Befehl gilt für genau einen Durchlauf.

**Mit Probe beginnen.** Fügen Sie eine dieser Zeilen auf einer eigenen Zeile ein. Sie prüft lokale Fähigkeiten, ohne ein Modell aufzurufen. Die zweite Form funktioniert auch dann, wenn Slash-Vorschläge nicht verfügbar sind.

~~~text
/adadp-delivery-guard DG/1 probe
~~~

~~~text
DG/1 invoke=adadp-delivery-guard probe
~~~

**Text prüfen (Review).** Beginnen Sie den Befehl am allerersten Zeichen, trennen Sie Optionen mit Leerzeichen und setzen Sie die Anfrage in die nächste Zeile. Der Host sendet Ihren Prüfungstext zusammen mit festen Anweisungen. Früherer Chat, Projektanweisungen und Anhänge werden ausgeschlossen. Verwenden Sie Ihre normale Freehand-DG-Modellverbindung. Es findet höchstens ein Modellversuch statt – ohne Werkzeuge, Unteragenten, Fallback oder automatische Wiederholung. Nehmen Sie alle relevanten Anforderungen oder Checkpoints in den Text auf.

~~~text
/adadp-delivery-guard DG/1 mode=review wall=30s calls=1 tools=0 agents=0 require=timer,calls,tools,agents
Ticket IDs must remain exact and distinct. Does this diff meet that requirement?
-Maya=0042
+Maya=42
 Leo=42
~~~

**Work und Verify inline.** Senden Sie in einer neuen Unterhaltung zuerst Work und dann Verify als separate Nachricht in derselben Unterhaltung. Work ersetzt genau einen wörtlichen Treffer in dem von Ihnen gelieferten Text und speichert einen privaten Kandidaten lokal in der Unterhaltung. Verify prüft exakt den gespeicherten Kandidaten gegen Ihren erwarteten Text. Das Verify-Beispiel enthält bereits die Prüfsumme dieses Musters; für Ihren eigenen Text kopieren Sie die Kandidaten-Prüfsumme aus der Work-Quittung. Keiner der beiden Befehle ruft ein Modell auf oder öffnet eine Projektdatei. Fügen Sie keine Geheimnisse in diese Beispiele ein.

~~~text
/adadp-delivery-guard DG/1 mode=work order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"baseline":"state=draft","find":"draft","replace":"ready","expected":"state=ready"}
~~~

~~~text
/adadp-delivery-guard DG/1 mode=verify order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"candidate":"444cd35535a17281c7002994c0df5f1d131a95415fe9073ddc6a45be050f8828"}
~~~

| Option | Bedeutung |
|---|---|
| `mode` | `review` für eine Textprüfung, `work` für eine einzelne wörtliche Ersetzung, `verify` zum Prüfen des gespeicherten Ergebnisses. |
| `wall` | Zeitlimit für diesen Durchlauf: eine positive ganze Zahl gefolgt von `s` (Sekunden) oder `m` (Minuten). |
| `calls`, `tools`, `agents` | Alle drei angeben. Verwenden Sie `1/0/0` für Review, `0/1/0` für Work oder Verify. Die eine Inline-Operation ist eine lokale Textaktion, keine Erlaubnis zum Ausführen von Werkzeugen. |
| `order`, `batch` | Nur für Work und Verify erforderlich. Jeder Name beginnt mit einem ASCII-Buchstaben oder einer Ziffer und darf nur Buchstaben, Ziffern, Unterstriche oder Bindestriche enthalten (bis zu 64 Zeichen). Verwenden Sie beim Verifizieren dieses Kandidaten dieselben Werte für order, batch und allocation. |
| `allocation` | Für Work/Verify erforderlich und für den Auftrag (order) fest. Drei positive ganze Zahlen: Millisekunden kumulierter Operationszeit, gesamte Host-Operationen und maximale Work-Batches. `30000:10:5` bedeutet 30 Sekunden, 10 Operationen und 5 Batches. Work und ein neues Verify kosten je eine Operation. Die Wiederverwendung einer exakt gespeicherten Prüfung kostet keine. |
| `require`, `tokens` | Optionales `require` bei Review listet kommagetrennt Kontrollen auf, die der Host erzwingen muss (z. B. `timer,calls,tools,agents`). Lassen Sie `tokens` weg: harte Token-Obergrenzen werden nicht unterstützt. Eine nicht verfügbare geforderte Kontrolle liefert HOLD. |

**Stopps und Budgets.** Diese Regeln gelten für einen einzelnen Auftrag in einer einzelnen Unterhaltung, nicht für das gesamte Projekt. Nach zwei verschiedenen Reparaturen, die die Prüfung nicht bestehen, oder zwei noch ungeprüften Batches wird neues Work zurückgehalten (held). Bestehende Kandidaten lassen sich weiterhin verifizieren, sofern das Budget reicht. Die am stärksten ausgelastete Budgetdimension löst bei **70 %** eine Warnung aus und blockiert bei **85 %** neues Work. Bei der kumulierten Zeitgrenze (**100 %**) kann die aktive Aktion nicht mehr erfolgreich sein. Ein ausgeschöpftes Operationskontingent blockiert neue kostenpflichtige Operationen; ein ausgeschöpftes Batch-Kontingent blockiert neue Batches, aber kein anderweitig zulässiges Verify. Eine exakt gespeicherte Prüfung bleibt wiederverwendbar. Allgemeines Projekt-Work/Verify und projektweite Budgets werden nicht unterstützt.

**Quittung lesen.** `FINISHED` bedeutet, dass der Host den Schritt abgeschlossen hat; Verify kann dennoch eine Abweichung melden, und selbst eine exakte Übereinstimmung ist keine Release-Freigabe. `HOLD` bedeutet, dass eine Voraussetzung fehlt oder der Host den Schritt abgelehnt hat. Prüfen Sie die erste Zeile, entfernen Sie Anhänge und verwenden Sie für Verify dieselben order, batch und Prüfsumme. Trägt ein persönlicher Skill denselben Namen, wird keine der beiden Kopien ausgeführt; lösen Sie den Namenskonflikt vor einem neuen Versuch. `TIMEOUT` oder `CANCELLED`: Warten Sie vor dem nächsten Senden die lokale Bereinigung ab; der Host kann nicht bestätigen, wann der Anbieter gestoppt hat. `BUDGET_STOP`: Prüfen Sie nach Möglichkeit ein bereits gespeichertes Ergebnis, statt einen blockierten Batch zu wiederholen. `INCOMPLETE` oder `ERROR`: Prüfen Sie die Quittung; eine gespeicherte, unterbrochene Reservierung wird beim erneuten Öffnen nicht zurückgesetzt. Wiederholen Sie keine unveränderte Arbeit und starten Sie keinen neuen Auftrag nur, um ein Limit zurückzusetzen.

**Überprüfbare Liefernachweise (optional, seit 0.1.6-win.4).** Diese lokalen Befehle protokollieren, was angefordert, was geprüft und wer entschieden hat. Sie rufen niemals ein Modell oder das Netzwerk auf, und ohne das Senden des Befehls wird nichts gespeichert. Jeder Befehl schreibt eine Host-Quittung, deren Abschnitt **Evidence** die Fingerabdrücke zeigt; die Abnahme bleibt auf HOLD.

```text
/adadp-delivery-guard DG/1 evidence=seal
{"requirement":"Ticket IDs stay distinct.","scope":"src/","exclusions":"docs/","files":["src/billing.py"]}
```

- `evidence=seal` erfasst SHA-256-Fingerabdrücke der Anforderung, des deklarierten Umfangs, der Ausschlüsse und des Projektzustands (Git HEAD, Änderungen und ausgewählte Dateien). Fügen Sie `"review":"<run>"` hinzu, um einen abgeschlossenen Review-Beleg zu binden. Der Host schließt vor der Übermittlung an das Modell eine zeitlich begrenzte anfängliche Beobachtung des Arbeitsbereichs ab und erfasst eine separate abschließende Beobachtung. Die Modellfrist wird nicht verlängert. Die Versiegelung erfordert konsistente und vollständige Beobachtungen zu Beginn, am Ende und bei der Versiegelung; Änderungen während des Reviews oder vor der Versiegelung führen zu Abweichungen, nicht verfügbare, inkonsistente oder unvollendete Beobachtungen zu unvollständigen Nachweisen. Die Freigabe unvollendeter, veralteter, abweichender oder unvollständiger gebundener Nachweise wird verweigert. Die übermittelte Modelleingabe, der beobachtete Arbeitsbereichszustand und der versiegelte Umfang sind voneinander getrennt; eine Datei in einem Siegel ist kein Beweis dafür, dass das Modell diese Datei geprüft hat. Ein eigenständiges Siegel ist `CAPTURED`, kein Modell-Review.
- `evidence=status` vergleicht das neueste Siegel (oder `{"seal":"<run>"}`) mit dem aktuellen Projektstand und markiert den Nachweis als **veraltet (stale)**, wenn sich Commit, Arbeitsbaum-Änderungen oder eine geprüfte Datei geändert haben. Ergänzen Sie `{"requirement":"..."}`, um zu prüfen, ob die Anforderung weiterhin dem versiegelten Stand entspricht.
- `evidence=approve` mit `{"decision":"approved"}` oder `{"decision":"rejected"}` erfasst eine lokale Bedienerentscheidung getrennt vom Host-Ergebnis. Der Beleg bindet die UTC-Zeit, die Herkunft der lokalen Aktion, das exakte Siegel, den gebundenen Review (falls vorhanden), den Nachweisfingerabdruck und die aktuellen beratenden Prüfeinträge. Die Identität wird nicht unabhängig authentifiziert; ältere Einträge behalten ihre ursprüngliche Zuordnung. Veraltete, abweichende, unvollständige oder unvollendete gebundene Reviews sowie unvollständige jüngste beratende Prüfungen können nicht freigegeben werden. Nie ausgeführte beratende Prüfungen sind optional. Die Entscheidung autorisiert keine GitHub-Merges.
- Verwenden Sie `evidence=acknowledge` mit dem exakten `seal`, dem `check`-Beleg und der `finding`-ID aus `evidence=status`, optional ergänzt um `note`. Die Kenntnisnahme akzeptiert genau diesen erfassten Befund, nicht dessen Behebung oder die Freigabe der Lieferung. Ein neuer Check oder ein neues Siegel erbt sie nicht. Die Kenntnisnahme ist optional; unvollständige Prüfungen blockieren weiterhin die Freigabe.
- `evidence=checkwash` führt die bestehenden experimentellen lokalen Testintegritätsprüfungen aus, nicht die native CheckWash-Engine. `evidence=checkwashrun` ruft das mitgelieferte CheckWash 0.13.2 ausdrücklich auf; geben Sie `{"seal":"<run>","base":"<full base commit>","head":"<full head commit>"}` an oder wählen Sie CheckWash ausführen im Nachweisbereich. Erforderlich sind ein aktuelles, sauberes Git-Siegel, die exakten unverarbeiteten Commit-Bytes, ein nicht leerer Vorfahrenbereich und ein unterstützter normaler Git for Windows-Objektspeicher. Beide Commit-IDs müssen vollständig und kleingeschrieben sein. Die lokale Wegwerfkopie schließt ignorierte und nicht verfolgte Inhalte aus, verwendet eine bereinigte Umgebung und einen festen Git-Pfad und lädt niemals Befunde hoch. Es gelten eine gemeinsame Frist von 30 Sekunden, ein Limit von 6.000 Objekten/Pfaden, Objekt-/Pack-Limits von 32 MiB, ein Ausgabelimit von 256 KiB und ein Limit von 200 Befunden. Shallow-/Alternate-/Promisor-Speicher, verknüpfte Worktrees, Reparse Points, Submodule, nicht verifizierte Filter oder Kodierungen, unlesbare Eingaben und nicht unterstützte oder leere Bereiche werden verweigert oder ausdrücklich als unvollständig/nicht anwendbar eingestuft. Ein zugelassenes, aber unvollständiges Ergebnis blockiert die Freigabe bis zu einer vollständigen Wiederholung. Ein nativer PASS kann beratende Befunde enthalten; das Ausbleiben von Befunden beweist weder Korrektheit noch die Prüfung des Ziels.
- `evidence=offscript` importiert einen vom Bediener bereitgestellten Eintrag, der an das exakte Siegel gebunden ist. Das bisherige Format mit `commit` und `result` (`PASS` oder `FAIL`) wird weiterhin unterstützt. Der erweiterte `record` enthält `base`, `head`, `exit_code`, optional `contract_sha256` und `adapter` (schema_version, gate, version, verdict und findings). Die tatsächlichen Hashwerte von Eintrag und Adapter werden von behaupteten externen Hashwerten unterschieden. Der aufgabenunabhängige Quelladapter `scripts/offscript-checkwash-adapter.py --repo CHECKOUT --base BASE --head HEAD` gibt das OffScript-Protokoll v1 aus (allow/0, flag/1, error/2); Aufgabenverträge werden nicht unterstützt. Ein Gate-Ergebnis ist keine Freigabe; die importierte Herkunft wird vom Bediener angegeben und nicht unabhängig verifiziert. Ein Blindkorpus oder eine Bewertung sind nicht enthalten.
- Der Nachweisbereich bietet dieselben lokalen Aktionen, einschließlich des nativen CheckWash und der Kenntnisnahme von Befunden. Das Öffnen des Bereichs, gewöhnliche Chats, Wiederholungen oder der Import von Nachweisen starten die Engine niemals. Eine laufende Prüfung kann abgebrochen werden, ohne unabhängige Gesprächsarbeit zu unterbrechen.
- `evidence=export` schreibt einen **lokalen PR-fertigen Bericht** (Markdown), gebunden an den versiegelten Commit, in den Unterhaltungsordner unter `delivery-guard-evidence/`. Ergänzen Sie `{"preview": true}`, um den Bericht ohne Schreiben anzuzeigen. Zum Speichern ist `"expected_digest"` erforderlich, die SHA-256-Prüfsumme des vorgeschauten Berichts; haben sich die Nachweise seit der Vorschau geändert, wird das Speichern verweigert, nichts geschrieben und Sie müssen den geänderten Bericht erneut in der Vorschau prüfen, sodass die gespeicherte Datei exakt Ihrer Vorschau entspricht. Ergänzen Sie `{"pull_request":12}`, um ihn für einen Pull Request zu beschriften; ohne diese Angabe entsteht die lokale, commit-gebundene Standarddatei. Tokens, Geheimnisse und lokale absolute Pfade werden entfernt, die Schwärzung erfolgt jedoch nach bestem Bemühen (best-effort): Prüfen Sie die Vorschau vor dem Teilen. Es wird nichts zu GitHub hochgeladen oder dort geschrieben.

**Schublade „Liefernachweise“ (Delivery evidence).** Öffnen Sie sie über die Schaltfläche **Evidence** in der Unterhaltungskopfzeile oder über **View evidence** auf einer Delivery-Guard-Quittung. Sie steht neben der weiterhin sichtbaren Unterhaltung – in allen zwanzig Sprachen und in allen vier Designs. Sie zeigt an, ob die Nachweise aktuell, veraltet oder unvollständig sind, stellt das Host-Ergebnis (Captured oder das gebundene Review-Ergebnis) getrennt von Ihrer Entscheidung (Ausstehend, Freigegeben oder Abgelehnt) dar und listet die versiegelten Eingaben samt Fingerabdrücken und Umfang unter **Fingerprints & scope details** auf. Unter **Advisory checks** (gekennzeichnet mit **Not approval**) können Sie die Testintegritätsprüfung ausführen und einen OffScript-Eintrag anhängen. Die Schaltflächen **Check current state**, **New seal...**, **Record approval...**, **Reject...** und **Export...** führen dieselben lokalen Aktionen aus wie die eingetippten Befehle; **Export...** zeigt vor dem Speichern oder Kopieren eine Vorschau des lokalen PR-fertigen Berichts. Freigabe und Ablehnung erfolgen erst nach Ihrer Bestätigung. **View evidence** auf einer Quittung öffnet das eigene Siegel dieser Quittung; auf einer Review-Quittung öffnet es das neueste an dieses Review gebundene Siegel. Anfragen und Bestätigungen der Schublade sind an ihre Unterhaltung und das gewählte Siegel bzw. Review gebunden, sodass ein Wechsel niemals Nachweise einer anderen Unterhaltung oder Auswahl anzeigt oder ändert. Auf einer Review-Quittung ohne bisheriges Siegel zeigt **View evidence** **No seal for this review** und wählt dieses Review im Siegelformular vor, statt ein späteres, nicht zugehöriges Siegel anzuzeigen. Vor dem ersten Siegel listet die Schublade die Review-Quittungen auf, an die ein erstes Siegel gebunden werden kann.

Nachweise bleiben in der Unterhaltung, in der sie versiegelt wurden. Ein Fingerabdruck beweist, dass sich Inhalte nicht geändert haben; er ist keine Freigabe.

### Versionen und Release-Verlauf

Ein Release heißt `<upstream version>-win.<n>` und trägt das Tag `v<version>`. Beispielsweise ist `0.1.3-win.3` der dritte Windows-Build von FreeHand v0.1.3.

| Version | Datum | Wichtigste Änderungen |
|---|---|---|
| 0.1.3-win.1 | 9. Dez. 2026 | Erster nativer Windows-Build von FreeHand v0.1.3, mit Updates aus diesem Repository |
| 0.1.3-win.2 | 9. Dez. 2026 | Infobereich beim Schließen, Über Freehand DG, Einstellungen → GitHub, MCP-Installer, Skill-Installer. Korrekturen: cmd-Fenster beim Start, doppelte Modellgruppen, unlesbare Dropdowns, Skill-Entfernung |
| 0.1.3-win.3 | 9. Dez. 2026 | Importieren… leitet `.zip` an den Skill-Installer weiter und lehnt Binärdateien ab. CI steuert die Skills-Seite |
| 0.1.3-win.4 | 9. Dez. 2026 | **Hilfe → Freehand-DG-Handbuch** (`F1`) und Einstellungen → **Freehand-DG-Handbuch**: dieses Handbuch im Offline-Viewer mit Diagrammen. Hebräisch (עברית) unter Einstellungen → Darstellung → Sprache |
| 0.1.4-win.1 | 9. Dez. 2026 | Basiert auf FreeHand v0.1.4: Sicherheitskorrektur für Token im Cookie, Mathematik und Bildvorschau, Undo mit Erhalt eigener Bearbeitungen. Windows-Patch auf gebündelte CLI-MCP-Worker portiert; `freehand acp` noch nicht verfügbar |
| 0.1.4-win.2 | 9. Dez. 2026 | `freehand acp` (ACP-Sitzungen) läuft unter Windows. Hebräisch deckt nun Desktop-Menüs, Infobereich, Dialoge und das Über-Fenster ab, plus 138 weitere Oberflächentexte und ein hebräisches Handbuch (rechts-nach-links im Viewer) |
| 0.1.4-win.3 | 9. Dez. 2026 | ACP: Korrekturen für blockierende Schreib-Timeouts und Prozess-, Pfad- und Sperrtests unter Windows; beide Upstream-ACP-Testsuiten sind in der Windows-CI verpflichtend. |
| 0.1.5-win.1 | 10. Dez. 2026 | Basiert auf FreeHand v0.1.5: Notfall-Komprimierung, Schutz vor Escape-Sequenzen und besseres Mauskopieren im Terminal, privates `~/.freehand`, MCP- und Undo-Korrekturen. Windows-Patch portiert; Prüfung des privaten Home-Ordners blockiert Windows nicht mehr; Hebräisch für neuen Komprimierungshinweis |
| 0.1.5-win.2 | 11. Dez. 2026 | Oberflächen-Release: Handbuch öffnet dunkel ohne weißes Aufblitzen, Hebräisch für jede Zeichenkette, Rechts-nach-links-Seite auf Hebräisch, Designs CAB Parchment und Omarchy (Tokyo Night) sowie gestaltetes Über-Fenster |
| 0.1.5-win.3 | 11. Dez. 2026 | Leise automatische Updates (Prüfung, Hintergrund-Download, Zum Aktualisieren neu starten, Installation beim Beenden) mit zwei Schaltern in den Einstellungen und eigenem Update-Fenster statt Meldungsfenstern. Hebräische Modellauswahl behält Abstand nach Symbol; Über-Fenster breiter ohne Schließen-Schaltfläche |
| 0.1.5-win.4 | 11. Dez. 2026 | **Einstellungen → Allgemein → Start** (maximiert starten, im Vollbild starten) und zuverlässigere Fensterposition; **Neuigkeiten**-Fenster nach Update und über **Hilfe → Neuigkeiten** mit Änderungen des ursprünglichen FreeHand und dieses Builds für jedes Release seit Ihrer Version; Handbuch aktualisiert |
| 0.1.5-win.5 | 12. Dez. 2026 | Stündliche Update-Prüfung bei geöffneter App (zuvor alle vier Stunden) sowie nach dem Energiesparmodus. Im Hintergrund: Overlay-basierte Quellcode-Vorbereitung, Quellidentitätsprüfungen, festgepinnte Build-Werkzeuge, Entwurf-zuerst-Veröffentlichung. Keine funktionale Änderung an der App |
| 0.1.5-win.6 | 12. Dez. 2026 | Sicherheitshärtung: entfernte MCP-Server erhalten Zugangsdaten nicht mehr an anderer Adresse oder über Klartext-HTTP, Hinzufügen eines MCP-Servers installiert exakt das Bestätigte, strengerer Skill-Import, Windows-Geheimnisse nur in der Anmeldeinformationsverwaltung, strengere Prüfungen der Update-Metadaten sowie klarere Hinweise auf unsignierte Installer. Keine neuen Funktionen |
| 0.1.5-win.7 | 15. Dez. 2026 | Umzug des Repositorys zu **adadp/freehand-windows** (Links, Über und Update-Adresse zeigen dorthin; bestehende Installationen aktualisieren weiter). **Neuigkeiten** nach einem Update ist nun dasselbe vollständige Fenster wie **Hilfe → Neuigkeiten** mit allen Releases links. Alle Bildlaufleisten der App und ihrer Fenster nutzen den schmalen Stil der Einstellungsnavigation. Keine weiteren Änderungen |
| 0.1.5-win.8 | 15. Dez. 2026 | Schmale Bildlaufleisten ohne Pfeiltasten in der gesamten App. In **Neuigkeiten** liegt die Detail-Bildlaufleiste am Fensterrand und die Versionsliste hat mehr Abstand zu ihrer Bildlaufleiste. Windows-Kontrastdesigns behalten ihre nativen Bildlaufleisten. |
| 0.1.6-win.1 | 20. Dez. 2026 | Basiert auf FreeHand v0.1.6. Ergänzt Delivery Guard 0.3.0, Windows-Kontextmenüs und optionales Anthropic-Cache-Refresh. Behebt Windows-Ordneraktionen sowie das Auffinden benannter oder angehefteter Unterhaltungen. |
| 0.1.6-win.2 | 22. Dez. 2026 | Freehand-DG-Branding, Ribbon-Symbol, Delivery-Guard-Vorschau und Prüfung ausgewählter Git-Diffs, verbesserte Dateiauswahl und Checkpoint-Changes, benannte Entwurfsunterhaltungen sowie optionale Einrichtung von Git for Windows. |
| 0.1.6-win.3 | 24. Dez. 2026 | Freehand-DG-Ribbon-Grafik auf Willkommens-, Abschluss- und Kopfseiten von Setup sowie auf Setup und Deinstallationsprogramm. Delivery Guard Review akzeptiert gespeicherte, erneuerbare ChatGPT-Anmeldung in der Offline-Vorschau und erneuert abgelaufenes Zugriffstoken bei explizitem Send. Ein Review behält die vorgeschaute Verbindung und das Konto; Abmelden oder Verbindungswechsel vor Send stoppt es, statt andere Zugangsdaten zu nutzen. Installationsidentität, Ordner, Verknüpfungen und Setup-Dateiname bleiben unverändert. |
| 0.1.6-win.4 | 24. Dez. 2026 | Willkommensseite zeigt zweizeiligen Leitspruch „Give your AI agents a free hand.“ / „Keep the final say.“ mit passendem hebräischen Schriftzug auf Hebräisch. Setup-Datei heißt `Freehand-DG-Windows-<version>-x64-Setup.exe`; Updater akzeptiert weiterhin den alten Namen. Delivery Guard ergänzt optionale lokale Nachweisbefehle: SHA-256-Quittungs-Fingerabdrücke, Trennung von Host-Ergebnis und menschlicher Freigabe, Kennzeichnung veralteter Nachweise, lokaler PR-fertiger Bericht mit Vorschau, lokale Testintegritätsprüfungen (experimentell) und optionale vom Bediener bereitgestellte OffScript-Einträge. Ein Siegel kann an eine Delivery-Guard-Review-Quittung binden; andernfalls ist es eine Zustandsaufnahme (`CAPTURED`). Unvollständige Nachweise schlagen fail closed fehl. Eine einklappbare Schublade „Delivery evidence“ zeigt Nachweise neben der Unterhaltung. |
| [0.2.0-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.1) | 27. Dez. 2026 | Basiert auf Microsoft FreeHand v0.2.0 Preview mit nativem ConPTY. DG nutzt ein separates `.freehand-dg`-Profil. Ältere Unterhaltungen bleiben ohne automatischen Import erhalten. |
| [0.2.0-win.2](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.2) | 28. Dez. 2026 | Oberfläche, Handbücher und Versionshinweise sind in neun Sprachen verfügbar. Neuinstallationen verwenden standardmäßig einen eigenen DG-Ordner. Das Installationsprogramm prüft, ob noch DG-Prozesse laufen. |
| [0.2.1-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.1-win.1) | 2026-12-30 | Undo-Sicherheit, 13 Sprachen, digital signierter Installer und unabhängiger Abnahmenachweis. |
| 0.2.2-win.1 | 2026-12-30 | Migration auf Microsoft v0.2.2, 18 Sprachen und begrenzter Kontrollpunktspeicher; DG-Schutz bleibt erhalten. |
| 0.2.2-win.2 | 2026-12-31 | Delivery Guard: Review-Bindung und Zuordnung lokaler Entscheidungen, Kenntnisnahme von Befunden, optionale CheckWash- und OffScript-Nachweise, Korrektur der Updater-Versionshinweise. |
| 0.2.2-win.3 | 2026-12-31 | Verständlichere Delivery Guard-Belege unterscheiden das Ergebnis, die genaue Herkunft lokaler Entscheidungen und die aktuelle Freigabemöglichkeit. Technische Details bleiben verfügbar; passive Statusabfragen werden weiterhin protokolliert, ohne das Gespräch zu überladen. |
| 0.2.2-win.4 | 2027-01-01 | Arabisch und Hindi ergänzen Desktop-Oberfläche, Handbücher, Versionsverlauf, Barrierefreiheit und Begrüßungsgrafik auf insgesamt 20 Sprachen. Die geführten Delivery Guard-Beispiele wurden mit erkennbaren Beispielkarten, besseren Abständen, Tastaturfokus und themengerechter Gestaltung überarbeitet. Nicht nutzbare native Befehle werden während des modalen Dialogs deaktiviert und beim Schließen wieder aktiviert. |

### Wo Daten und Geheimnisse liegen

| Speicherort | Inhalt |
|---|---|
| `%USERPROFILE%\.freehand-dg\` (oder `%FREEHAND_HOME%`) | Sitzungen, `config.json` (Einstellungen und MCP-Server), `auth.json` (Modellanmeldung und Schlüssel), `skills\`, `AGENTS.md`, Snapshots |
| Windows-Anmeldeinformationsverwaltung, `Freehand/<NAME>` | Vom MCP-Installer gespeicherte Geheimnisse. `config.json` enthält nur `${secret:NAME}` |
| Eigener Speicher von gh | Das GitHub-Token. Freehand DG liest es bei Bedarf über `gh auth token` |
| `%APPDATA%\Freehand (Unofficial Windows)\state.json` | Desktop-Einstellungen: Fensterposition, Tastenkürzel, `minimizeToTray` |

### Bekannte Grenzen

- Die Shell des Modells ist Git Bash, in der Pfade wie `/c/...` aussehen.
- Persistente MCP-Server starten bei jedem Aufruf neu.
- ACP unter Windows schreibt blockierend an seinen Client, sodass ein Client, der das Lesen einstellt, ihn blockieren kann; unter Linux und macOS wird dies erkannt und beendet.
- In Terminals, die Zwischenablagebilder unterstützen, kann Ctrl+V ein Bild anhängen, wenn kein Text eingefügt wird. True-Color-Terminals verwenden ihre unterstützten Farben.
- Der MCP-Installer führt den Code des Servers aus; fügen Sie daher nur vertrauenswürdige Server hinzu. Unterstützt werden nur stdio-Pakete und entfernte Server, und ein aus einem Repository geschätzter Befehl muss möglicherweise angepasst werden.
- winget-Installationen können Windows-Berechtigungen anfordern, und Freehand DG muss möglicherweise neu gestartet werden, um ein neu installiertes Werkzeug zu erkennen.
- Prüfen Sie die GitHub-Versionshinweise für den Signaturstatus Ihrer Version.
- Native Wiederherstellungs-Meldungsfenster sind übersetzt, jedoch links-nach-rechts ausgerichtet (Updates haben ein eigenes Fenster). Datumsangaben folgen dem englischen Format, und das Modell antwortet in der Sprache, in der es schreibt.

---


**Vertrauen in die Distribution:** Prüfen Sie in den GitHub-Versionshinweisen den Signaturstatus des Installers; gehen Sie nicht davon aus, dass er signiert ist. SHA-256- und SHA-512-Prüfungen verifizieren die Integrität anhand vertrauenswürdiger Release-Metadaten, nicht eine unabhängige Herausgeberidentität. Windows-Zugangsdaten nutzen die Anmeldeinformationsverwaltung; Klartextspeicherung dient ausschließlich expliziten Tests. Entfernte MCP-Verbindungen mit Zugangsdaten erfordern HTTPS, außer für lokales Loopback.

## 3. Empfohlene Arbeitsabläufe

### 3.1 An einem GitHub-Repository arbeiten

1. Einmalig anmelden: Einstellungen → **GitHub** → **Mit GitHub anmelden**. Geben Sie den angezeigten Code ein und wählen Sie anschließend **Git-Zugangsdaten einrichten**.
2. Klonen Sie das Repository im Terminal, z. B. `git clone https://github.com/<owner>/<repo>`.
3. Wählen Sie in der App **Datei → Ordner öffnen…** (`Ctrl+O`) und öffnen Sie den Klon. Beantworten Sie die Vertrauensfrage.
4. Starten Sie eine **Neue Unterhaltung** in diesem Projekt und beschreiben Sie die Aufgabe. Prüfen Sie das Ergebnis unter **Changes**.
5. Nutzen Sie das Menü **Git-Aktionen…** in der Arbeitsbereichsübersicht zum Committen und Pushen oder **Commit, push & PR**, um mit `gh` einen Pull Request zu eröffnen.

```mermaid
flowchart LR
    A["Einstellungen → GitHub:<br/>anmelden, Git-Zugangsdaten einrichten"] --> B["git clone"]
    B --> C["Datei → Ordner öffnen…"]
    C --> D["Neue Unterhaltung:<br/>Aufgabe beschreiben"]
    D --> E["Changes prüfen"]
    E --> F["Git-Aktionen…:<br/>Commit, push & PR"]
```

### 3.2 Einen MCP-Server aus der Registry hinzufügen

1. Öffnen Sie Einstellungen → **MCP-Server** und scrollen Sie zu **Aus Registry / Repo hinzufügen**.
2. Geben Sie einen Namen ein oder fügen Sie eine GitHub-Repository-URL ein, wählen Sie **Suchen** und dann **Auswählen** bei einem Treffer.
3. Wählen Sie unter **Ausführen mit (Run with)** die Ausführungsart und füllen Sie die aufgeführten Einstellungen aus.
4. Wählen Sie **Prüfen und hinzufügen…**. Kontrollieren Sie den exakten Befehl und die Quelle und klicken Sie dann auf **Hinzufügen und testen**.
5. Bitten Sie das Modell in einer neuen Unterhaltung, den Server zu nutzen. Es listet die Werkzeuge des Servers selbst auf.

### 3.3 Einen Skill installieren und verwenden

1. Öffnen Sie Einstellungen → **Skills** → **Installieren…**.
2. Wählen Sie **.zip auswählen…** und wählen Sie die `.zip`-Datei des Skills, oder fügen Sie eine GitHub-URL ein und wählen Sie **Lesen (Read)**.
3. Haken Sie in der Vorschau die gewünschten Skills an und wählen Sie **Installieren**. Wenn Sie **Importieren…** mit einer `.zip`-Datei verwendet haben, erscheint dieselbe Vorschau.
4. Tippen Sie in einer Unterhaltung `/android-kotlin`, um das Modell um diesen Skill zu bitten. Oder beschreiben Sie einfach eine Android-Aufgabe – das Modell liest den Skill, wenn er passt.
5. Zum späteren Entfernen klicken Sie auf **Entfernen…** neben dem Skill. Nach Bestätigung wird dessen gesamter Ordner gelöscht.

```mermaid
flowchart TD
    A["Einstellungen → Skills"] --> B{"Quelle"}
    B -- "zip" --> C["Installieren… → .zip auswählen…"]
    B -- "GitHub-URL" --> D["Installieren… → URL einfügen → Lesen"]
    C --> E["Vorschau: Skills anhaken"]
    D --> E
    E --> F["Installieren"]
    F --> G["Unterhaltung: /android-kotlin<br/>oder Aufgabe beschreiben"]
```

### 3.4 Prüf- und Korrekturschleife

Freehand DG fragt vor dem Ausführen von Befehlen nicht nach. Sie behalten die Kontrolle, indem Sie den Diff prüfen und Durchläufe rückgängig machen.

1. Bitten Sie um eine Änderung, z. B. „Ergänze Tests für den Parser“.
2. Öffnen Sie nach Abschluss des Durchlaufs **Changes** (den Chip in der Kopfzeile), um zu sehen, was sich geändert hat.
3. Wählen Sie bei einer Datei **Kommentar / Feedback** und beschreiben Sie, was anders sein soll. Der Kommentar landet in Ihrem Entwurf. Ergänzen Sie weitere Kommentare und senden Sie dann.
4. Ist ein Durchlauf schiefgelaufen, nutzen Sie **Diese rückgängig machen (Undo these)** oder **Diese Datei zurücksetzen… (Revert this file…)**.
5. Wiederholen Sie dies, bis der Diff stimmt, und committen Sie dann.

### 3.5 Aktuell bleiben

1. Tun Sie nichts: Die App prüft leise 15 Sekunden nach dem Start und danach stündlich bei geöffneter App und lädt neue Releases im Hintergrund herunter (beide Schalter unter Einstellungen → **Allgemein** → **Updates**). Zum sofortigen Prüfen wählen Sie **Hilfe → Nach Updates suchen…**.
2. Sobald der Download fertig ist, erscheint über dem unteren Rand der Seitenleiste **Update bereit**. Wählen Sie **Zum Aktualisieren neu starten** oder beenden Sie Freehand DG nach Abschluss Ihrer Arbeit: Das Update wird installiert, sofern der Hintergrunddienst sicher anhalten kann. Speichern Sie zuvor Entwürfe und Arbeit. Bei deaktivierten automatischen Downloads zeigt der Hinweis **Update verfügbar** mit **Herunterladen**.
3. Nach dem Update öffnet sich **Neuigkeiten (What's new)** einmal und listet alle Releases auf, mit dem neuesten ausgewählt. Über **Hilfe → Neuigkeiten** lässt es sich jederzeit wieder öffnen.
4. Prüfen Sie die Version unter **Hilfe → Über Freehand DG**.

---

## 4. Fehlerbehebung

| Problem | Was Sie versuchen können |
|---|---|
| SmartScreen warnt vor dem Installer | Prüfen Sie Signaturstatus und SHA-256 des Releases. Brechen Sie ab, falls sie nicht übereinstimmen oder Ihre Organisation den Installer blockiert. |
| „Git for Windows' bash.exe was not installed“ | Installieren Sie Git for Windows oder setzen Sie `FREEHAND_BASH` auf den vollständigen Pfad seiner `bash.exe` |
| Ein neu mit winget installiertes Werkzeug wird nicht gefunden | Starten Sie Freehand DG neu, damit es den aktualisierten PATH übernimmt |
| Ein MCP-Server wurde hinzugefügt, antwortet aber nicht | Prüfen Sie seine Einstellungen im Prüfschritt und ob Node.js, uv oder Docker installiert ist. Entfernen Sie ihn unter Einstellungen → **MCP-Server** und fügen Sie ihn erneut hinzu |
| Der GitHub-MCP-Server lässt sich nicht einschalten | Melden Sie sich zuerst unter Einstellungen → **GitHub** an. Falls bereits ein anderer Server `github` heißt, entfernen Sie ihn |
| Freehand DG öffnet maximiert oder im Vollbild, obwohl Sie das nicht möchten | Deaktivieren Sie Einstellungen → **Allgemein** → **Start**. `F11` verlässt den Vollbildmodus, und beim Entmaximieren kehrt das Fenster zur vorherigen Größe zurück |
| Das Fenster „Neuigkeiten“ erscheint erneut oder Sie möchten es wieder öffnen | Es erscheint einmal nach einem Update oder erneut, wenn Sie vor dem Schließen **Beim nächsten Start wieder anzeigen** angehakt haben. Öffnen Sie es jederzeit über **Hilfe → Neuigkeiten** |
| Das Fenster ist beim Schließen verschwunden | Es befindet sich im Infobereich (standardmäßig aktiv). Klicken Sie auf das Infobereichssymbol oder deaktivieren Sie Einstellungen → **Allgemein** → **Beim Schließen in den Infobereich minimieren** |
| Das Modell hat Dateien geändert, die Sie nicht ändern wollten | Nutzen Sie **Diese rückgängig machen (Undo these)**, **Diese Datei zurücksetzen… (Revert this file…)** oder spulen Sie vor eine Ihrer Nachrichten zurück |

---

*Community-Windows-Build, gepflegt von ADADP AI. Nicht mit Microsoft verbunden.*
