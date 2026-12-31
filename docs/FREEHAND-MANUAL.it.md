# Freehand DG: panoramica e manuale

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

Questo manuale è composto da quattro parti: che cos'è Freehand DG, cosa aggiunge l'edizione Windows, alcuni flussi di lavoro consigliati e brevi note di risoluzione dei problemi. Descrive FreeHand v0.2.2 di upstream e Freehand DG 0.2.2-win.4. Per cambiare la lingua del manuale, apri **Impostazioni → Aspetto → Lingua**, seleziona una delle venti lingue e riapri **Aiuto → Manuale di Freehand DG** (F1).


> Annulla e il riavvolgimento con ripristino dei file proteggono i file ignorati preesistenti quando cambiano le regole di esclusione Git o il ramo. La vista Modifiche predefinita non ne espone il contenuto. I checkpoint storici con prove insufficienti preservano i file ambigui o rifiutano il ripristino; se manca la fine del turno, il ripristino viene rifiutato. Esegui un backup e verifica le modifiche proposte prima di ripristinare. Se mancano checkpoint necessari o contenuti salvati, il ripristino dei file viene rifiutato prima di modificare file o cronologia della conversazione. I checkpoint possono dipendere da oggetti Git del progetto che possono scomparire durante la pulizia del repository; non sostituiscono un backup. Su Windows l’attesa del checkpoint è limitata a dieci secondi. I checkpoint completati e legittimamente consumati da un ripristino riuscito non impediscono più un successivo annullamento valido. Se non è possibile finalizzare la cronologia di ripristino, ulteriori ripristini di file vengono rifiutati; i file o la cronologia della conversazione potrebbero essere già cambiati. Controlla l’area di lavoro e la cronologia prima di ulteriori annullamenti; non ripetere il ripristino. Un push normalmente punta al nome del ramo corrente sul remoto selezionato, anche se il ramo segue un ramo con un nome diverso. Le impostazioni esplicite upstream o tracking sono rispettate. Le conferme di push e pull request mostrano la destinazione precisa del push, mentre Pull mostra il ramo seguito. Le istantanee saltano i download parziali comuni e i singoli file oltre 10 MiB. Il budget del contenuto modificato è di 100 MiB per turno; spazio insufficiente può impedire un punto di ripristino. Cronologia limitata a 100 punti per sessione e scadenza dopo 30 giorni senza un nuovo limite registrato. DG mantiene l’ammissione tramite handle di file verificati, la protezione dei percorsi ignorati e dalla divulgazione, i controlli storici e il ripristino dal contenuto preparato. Un punto scartato o scaduto non è un punto consumato con successo; una copertura insufficiente impone il rifiuto prima di modificare file o cronologia della conversazione.

## Indice

1. [Che cos'è Freehand DG](#1-che-cosè-freehand-dg)
2. [Freehand DG per Windows](#2-freehand-dg-per-windows-adadpfreehand-dg)
3. [Flussi di lavoro consigliati](#3-flussi-di-lavoro-consigliati)
4. [Risoluzione dei problemi](#4-risoluzione-dei-problemi)

---

## 1. Che cos'è Freehand DG

Il logo si anima all'apertura della finestra e quando avvii una nuova conversazione. Se Windows richiede animazioni ridotte, viene mostrato invece il logo statico. Per verificare questa preferenza, apri Impostazioni di Windows → Accessibilità → Effetti visivi → Effetti animazione.

Freehand DG è la build community per Windows di ADADP basata su FreeHand, un harness per agenti di Microsoft Research. Fornisce a un modello di frontiera una breve descrizione del proprio ambiente (circa 200 parole), un unico strumento (`bash`) e il controllo sul proprio contesto. Tu fai una richiesta e il modello decide come procedere: quali file leggere, quali comandi eseguire e cosa tenere in memoria.

Puoi utilizzare l'app desktop DG, l'interfaccia browser e la CLI inclusa in tre modi. Condividono sessioni e impostazioni quando vengono avviate con la stessa directory dati DG. Usa il `freehand.exe` incluso in DG se anche Microsoft FreeHand è presente nel PATH:

- **App desktop:** una finestra con la conversazione accanto ai pannelli **File**, **Modifiche (Changes)**, **Git** e **Anteprima (Preview)**, più un pannello terminale.
- **Interfaccia browser:** esegui `freehand web` per aprire la stessa interfaccia nel browser su `127.0.0.1`.
- **Interfaccia terminale:** esegui `freehand` in una cartella di progetto. `freehand -p "task"` esegue una singola attività senza interazione.

### Come funziona una conversazione

```mermaid
flowchart TD
    U["Tu: una richiesta nella conversazione"] --> C["Freehand DG aggiunge contesto: cartella, SO,<br/>AGENTS.md, elenco skill, nomi dei server MCP"]
    C --> M["Modello"]
    M -- "esegue un comando bash" --> B["Shell: file, git, test, build"]
    B -- "freehand mcp call" --> X["Server MCP"]
    B -- "legge SKILL.md" --> S["Skill"]
    X --> B
    S --> B
    B -- "output" --> M
    M -- "risposta" --> R["Risultato: risposta, file modificati, diff"]
    R --> U
```

- **Cartelle e progetti.** La barra laterale elenca i **Progetti**, cioè le cartelle in cui hai lavorato, ciascuna con le relative sessioni. **Conversazioni** contiene le sessioni senza progetto, che operano in una cartella creata da Freehand DG sotto `~/.freehand-dg/workspaces/`. La prima volta che lavori in una cartella, Freehand DG chiede *«Ti fidi dei file in questa cartella?»*. La risposta decide soltanto se il file `AGENTS.md` e le skill di progetto di quella cartella vengono forniti al modello.
- **Modelli e servizi.** Puoi accedere con un piano ChatGPT oppure usare una chiave API. I servizi includono OpenAI, Anthropic, GitHub Copilot (sperimentale), Amazon Bedrock, Azure, Google Vertex AI, endpoint compatibili con OpenAI e gateway. `/model` o il chip del modello accanto al pulsante di invio permette di cambiare modello. Impostazioni → **Modelli** gestisce le connessioni salvate.
- **Strumenti.** Il modello dispone di un solo strumento, `bash`, e costruisce a partire da esso ciò di cui ha bisogno. Raggiunge i server MCP con `freehand mcp tools` e `freehand mcp call`.
- **Skill.** Una skill è una cartella con un file `SKILL.md`. Il modello vede nome, descrizione e percorso di ciascuna skill e legge il file quando un'attività corrisponde. Digitare `/NAME` chiede al modello di usare quella skill.
- **AGENTS.md.** Il tuo `~/.freehand-dg/AGENTS.md` e i file `AGENTS.md` di una cartella attendibile vengono aggiunti al primo messaggio.
- **Nessuna richiesta di approvazione.** Freehand DG non ha una sandbox e nulla ti chiede conferma prima di eseguire un comando. I comandi vengono eseguiti con i privilegi del tuo account. Mantieni un confine attorno a Freehand DG, ad esempio un container o una VM per il codice di cui non ti fidi. Un hook `pre_bash` in `config.json` può rifiutare comandi e Undo può ripristinare i file.

### Funzionalità principali

- Risposte in streaming, interruzione con **Esc** e invio di un messaggio mentre il modello lavora. Quel messaggio va al passaggio successivo oppure orienta la risposta in corso di scrittura con i modelli GPT-6 su OpenAI.
- Annullamento (Undo) e riavvolgimento (rewind). Prima di ciascuno dei tuoi messaggi viene creato uno snapshot dei file, e **Annulla queste modifiche (Undo these)** o `/undo` li ripristina. Il ripristino richiede un checkpoint valido e contenuti salvati disponibili.
- Un diff di ciò che è cambiato dal tuo ultimo messaggio, con **Commento / feedback (Comment / feedback)** su un file. Il commento finisce nella tua bozza, non direttamente al modello.
- Git nell'app: stato, diff, stage, commit, branch, fetch, pull, push e pull request tramite `gh`.
- Worktree, terminale integrato e anteprime di file e siti locali.
- Sessioni: ricerca, rinomina, fissaggio, archiviazione, esportazione come pagina web e cestino da cui ripristinare.
- Novità della v0.1.4: la matematica nelle risposte viene renderizzata meglio, puoi scorrere tra le immagini nell'anteprima con frecce o swipe e Undo e rewind preservano le tue modifiche. Le sessioni ACP (`freehand acp`) consentono a editor e altri strumenti di pilotare Freehand DG con server MCP per sessione; funzionano anche nella build Windows a partire da win.2. L'interfaccia browser non conserva più il token di accesso in un cookie: la pagina lo rimuove dall'indirizzo e lo invia in un'intestazione (upstream #289).

### Conservare una conversazione prima di inviare un messaggio

Fai clic sul titolo di una nuova conversazione, premi **F2** o usa `/rename` per rinominarla prima di inviare qualsiasi cosa. Questo la salva localmente senza inviare un messaggio. Se è in coda un nuovo worktree Git, annulla quella scelta prima di rinominare la conversazione senza inviare.

Assegna un titolo a una conversazione o fissala. Comparirà nella sua sezione abituale della barra laterale e potrai trovarla in **Cerca (Search)** o **Vai ovunque (Go anywhere)**. Una conversazione vuota mai toccata resta fuori dalla cronologia. Le conversazioni archiviate compaiono comunque nella ricerca. Una conversazione **Senza progetto (No project)** mantiene la propria cartella di lavoro originale quando copi o sposti il suo contenuto in un progetto; per aprire quella cartella, usa **File → Azioni cartella → Apri cartella di lavoro (Open working folder)**.

### Sezioni delle Impostazioni

| Sezione | A cosa serve |
|---|---|
| Generali | Comportamento delle conversazioni, editor in cui aprire i file, notifiche e, nella build Windows, riduzione a icona nella barra di sistema alla chiusura, **Avvio (Startup)** (avvio ingrandito o a schermo intero) e **Aggiornamenti (Updates)** (controlli e download automatici) |
| Aspetto | Tema (Sistema, Chiaro, Scuro e, nella build Windows, CAB Parchment e Omarchy), carattere, densità, lingua (venti lingue) |
| Scorciatoie | Modifica i tasti per le azioni comuni |
| Modelli | Modello predefinito, connessioni e accesso |
| Contesto | Riepilogo automatico opzionale delle conversazioni lunghe (disattivato per impostazione predefinita) |
| Server MCP | Aggiungi, verifica e rimuovi server MCP |
| Skill | Le tue skill: installa, importa, scrivi, modifica, rimuovi |
| GitHub | Build Windows: gh, Git for Windows, accesso GitHub, server MCP di GitHub |
| Utilizzo | Costo stimato in base all'uso dei token |
| Aree di lavoro (Workspaces) | Cartelle create da Freehand DG per le conversazioni senza progetto |
| Cestino | Conversazioni eliminate |
| Informazioni | Versione e stato del servizio e (build Windows) **Novità (What's new)** |
| Manuale Freehand DG | Build Windows: apre questo manuale in una finestra dedicata |

### Scorciatoie da tastiera e comandi slash

| Tasto (app desktop / browser) | Azione |
|---|---|
| `Ctrl+N` | Nuova sessione |
| `Ctrl+O` (app desktop) | Apri cartella |
| `Ctrl+K` | Vai ovunque / cerca sessioni |
| `Ctrl+B` | Mostra o nascondi la barra laterale |
| `Ctrl+,` | Impostazioni |
| `Ctrl+F`, `Ctrl+G` | Trova nella conversazione, corrispondenza successiva |
| `Alt+1` … `Alt+3` (app desktop) | Pannelli File, Git, Terminale |
| `Enter` / `Shift+Enter` / `Ctrl+Enter` | Invia / nuova riga / accoda un messaggio successivo |
| `Esc` | Ferma il modello |

| Comando slash | Azione |
|---|---|
| `/new`, `/resume`, `/rename` | Avvia, riprendi o rinomina una sessione |
| `/model`, `/effort` | Cambia modello o livello di sforzo di ragionamento |
| `/diff`, `/undo` | Visualizza le modifiche, ripristina i file |
| `/mcp`, `/skills` | Apri le impostazioni Server MCP o Skill |
| `/login`, `/settings`, `/help` | Accedi, apri le impostazioni, elenca i comandi |
| `/NAME` | Chiedi al modello di usare la skill chiamata NAME |

L'interfaccia terminale dispone di altri tasti e comandi, come `/init`, `/review` e `/export`, elencati da `?` e `/help`.

---


## 2. Freehand DG per Windows (adadp/freehand-dg)

> Freehand DG è un'edizione Windows del progetto FreeHand di Microsoft, mantenuta in modo indipendente da ADADP AI LTD. ADADP non è affiliata a Microsoft. Microsoft non sponsorizza né approva questa edizione.

Microsoft FreeHand supporta macOS e Linux. La sua [anteprima v0.2.0](https://github.com/microsoft/FreeHand/releases/tag/v0.2.0) offre anche un programma di installazione desktop nativo Windows x64 ufficiale, CLI e interfaccia browser. Vedi la sua [guida Windows](https://github.com/microsoft/FreeHand/blob/v0.2.0/docs/windows.md). La compilazione dai sorgenti è opzionale.

Freehand DG 0.2.2-win.4 è un'edizione Windows indipendente basata su upstream v0.2.2. Entrambe le edizioni native usano Git for Windows senza WSL. DG aggiunge Delivery Guard opzionale, evidenze di consegna verificabili e registrazioni di approvazione umana, un’interfaccia in venti lingue con scrittura da destra a sinistra per l’ebraico e l’arabo, temi aggiuntivi, manuali localizzati e propri miglioramenti per desktop Windows e aggiornamenti. Segnala i problemi di DG su [adadp/freehand-dg](https://github.com/adadp/freehand-dg/issues); segnala i problemi di Microsoft FreeHand al progetto upstream.

**Importante per gli aggiornamenti:** Freehand DG 0.2.2-win.4 utilizza `%USERPROFILE%\.freehand-dg`, separato da `%USERPROFILE%\.freehand` di Microsoft FreeHand. L'aggiornamento da versioni DG precedenti avvia un nuovo profilo dati, a meno che la nuova directory home non esista già. Le vecchie conversazioni, le bozze, le skill, le impostazioni e i dati di accesso non vengono spostati né eliminati. Solo la lingua e il tema desktop salvati vengono riportati in una home DG predefinita assente; le impostazioni esistenti della nuova home e i profili con override esplicito non vengono sovrascritti. Un elenco conversazioni vuoto non indica una perdita di dati. Conserva la cartella precedente e il backup. Un `FREEHAND_HOME` esplicito sostituisce il valore predefinito; non far puntare le due edizioni alla stessa cartella dati. Il catalogo condiviso `~/.agents/skills`, Gestione credenziali di Windows e le credenziali Git/GitHub esterne non sono isolati da questa cartella; i profili espliciti non predefiniti non rilevano le skill condivise.

**Prima di aggiornare da 0.1.6-win.4:** mentre usi ancora l'installazione DG originale con il suo profilo dati originale, esporta come HTML le conversazioni che desideri rileggere in seguito (inclusi i riepiloghi delle ricevute dell'host). Per le evidenze Delivery Guard sigillate, usa separatamente Evidence → Export per salvarne il report Markdown. Si tratta di copie di riferimento, non di profili importabili né di giornali completi delle ricevute. Controllale prima di condividerle. Esci da entrambe le edizioni e conserva un backup privato della vecchia cartella dati e delle preferenze desktop DG. Non copiare `auth.json`, le credenziali o l'intera cartella precedente nel nuovo profilo e non far puntare entrambe le edizioni alla stessa home. Per eseguire il rollback, esci da DG e ripristina il vecchio programma di installazione verificato nella sua posizione originale; mantieni entrambe le cartelle dati e usa la vecchia home originale solo dopo aver confermato che Microsoft FreeHand non la sta utilizzando. Se dopo l'aggiornamento serve accedere ai vecchi dati, conserva l'originale e verifica prima il ripristino su una copia separata. Consulta i [controlli di coesistenza e ripristino](https://github.com/adadp/freehand-dg/blob/main/docs/EDITION-ACCEPTANCE.md) per gli scenari testati.

### Installazione

1. **Git for Windows è obbligatorio.** Installalo tramite l'opzione facoltativa di Setup oppure segui [Configurare Git for Windows](#configurare-git-for-windows-obbligatorio) più sotto.
2. **Scarica** `Freehand-DG-Windows-<version>-x64-Setup.exe` (le versioni precedenti a 0.1.6-win.4 usavano `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`) e `SHA256SUMS.txt` dall'[ultima versione](https://github.com/adadp/freehand-dg/releases/latest).
3. **Verifica il download:** esegui `Get-FileHash .\Freehand-*-Windows-*.exe` in PowerShell e confronta l'hash con la riga corrispondente in `SHA256SUMS.txt`.
4. **Esegui il programma di installazione dopo la verifica.** Anche un installer firmato digitalmente può attivare SmartScreen. Verifica l’editore, lo stato della firma atteso e il checksum nella pagina del rilascio GitHub. Setup offre un'installazione per singolo utente e ti consente di scegliere la cartella. In 0.2.2-win.4, una nuova installazione per utente usa per impostazione predefinita `%LOCALAPPDATA%\Programs\freehand-dg`. Un aggiornamento mantiene una cartella DG valida e separata. Non scegliere la cartella Microsoft `freehand-desktop`. Se Setup segnala un'installazione mista o una vecchia registrazione non risolta, interrompi e chiedi indicazioni per il recupero; non eliminare i profili. Termina le attività in corso ed esci da Freehand DG; il servizio in background può rimanere attivo fino all'inattività. Installazione e disinstallazione si fermano se l'app o il servizio DG è in esecuzione, senza terminarlo forzatamente.
5. **Avvia Freehand DG** dal menu Start quando Git for Windows è pronto, poi accedi. (Un'installazione aggiornata può mantenere il collegamento gestito esistente se il nuovo nome è occupato.)

### Configurare Git for Windows (obbligatorio)

Freehand DG utilizza sia **Git** sia **Git Bash** per i repository, il tracciamento delle modifiche ai file e i comandi shell. Git for Windows è indispensabile affinché Freehand DG funzioni correttamente. L'opzione facoltativa non selezionata per installare Git nell'ultima pagina di Setup appare in una nuova installazione quando Git manca. Se appare, termina Setup di Freehand DG, completa l'installer di Git e poi avvia Freehand DG da Start. Utilizza la voce `Git.Git` di WinGet dalla fonte ufficiale `winget`, con scelte interattive e senza aggiornamento automatico. WinGet è un catalogo gestito da Microsoft, non dal progetto Git for Windows. Se WinGet manca, usa il [download ufficiale di Git for Windows](https://git-scm.com/download/win). Annullamento, modalità offline o salto dell'operazione non annullano l'installazione di Freehand DG. Installa Git prima di usare Freehand DG. Se Git è configurato solo in parte, segui le indicazioni sotto invece di reinstallare alla cieca.

Quando Git Setup mostra numerose opzioni, segui questi consigli. Le opzioni possono variare leggermente a seconda della versione dell'installer; consulta il [riferimento ufficiale delle impostazioni GUI](https://gitforwindows.org/mapping-between-git-installer-gui-settings-and-command-line-arguments.html).

| Pagina di Setup | Scelta consigliata | Perché |
|---|---|---|
| Destinazione / componenti | Mantieni il percorso normale di Git for Windows e i componenti predefiniti, incluso Git Bash. Collegamenti, Git GUI, associazioni file e Git LFS sono a tua scelta. | Il rilevamento standard funziona; bash di WSL non è un sostituto. |
| Editor predefinito | Nano, oppure Visual Studio Code / il tuo editor preferito se già installato. | Scegli un editor che sai usare per i messaggi di commit; Vim non è richiesto. |
| Nome del branch iniziale | Sovrascrivi con `main`. | Influisce solo sui nuovi repository; i branch esistenti restano invariati. |
| PATH | **Git from the command line and also from 3rd-party software** (opzione centrale, necessaria per un uso affidabile di Freehand DG). | Freehand DG richiede `git.exe` nel PATH; evita di sostituire globalmente i comandi di sistema di Windows con strumenti Unix. |
| Eseguibile SSH | OpenSSH integrato (Bundled OpenSSH). | Funziona senza configurazione SSH separata. Una configurazione SSH gestita esistente può usare invece OpenSSH esterno. |
| Trasporto HTTPS | Libreria nativa Windows Secure Channel (Schannel); anche OpenSSL è supportato. | Usa l'archivio certificati attendibili di Windows, particolarmente utile sui PC gestiti. Non disattivare mai la verifica TLS. |
| Fine riga | Checkout as-is, commit Unix-style line endings (consigliato per codice multipiattaforma). | Evita conversioni involontarie; rispetta sempre `.gitattributes` del repository e le regole del progetto. |
| Terminale Git Bash | MinTTY (predefinito), o la console di Windows se preferisci. | Influisce solo sulla tua finestra Git Bash interattiva, non sul terminale interno di Freehand DG. |
| Comportamento predefinito di `git pull` | Only ever fast-forward (consigliato). | Se i branch divergono Git si ferma e ti lascia decidere; non esegue merge o rebase silenziosi. |
| Helper credenziali | Git Credential Manager. | Accesso sicuro tramite browser quando necessario. GitHub CLI è separata e opzionale; non incollare mai segreti nelle chat. |
| Opzioni extra / sperimentali | Abilita la cache del file system; lascia disattivati i collegamenti simbolici salvo esplicita esigenza del progetto e supporto dell'host. Lascia le opzioni sperimentali ai valori predefiniti. | Evita modifiche aggiuntive a Windows e requisiti di autorizzazione. |

Chiudi e riapri il terminale dopo Git Setup. In una **nuova finestra PowerShell** verifica:

```powershell
git --version
where.exe git
```

Poi apri **Git Bash** da Start ed esegui:

```bash
bash --version
git --version
```

Entrambi devono restituire una versione. Se PowerShell non trova Git, riapri l'installer di Git e scegli l'opzione centrale per il PATH oppure chiedi all'amministratore. Se Git Bash non è disponibile, installa la distribuzione standard di Git for Windows. Riavvia Freehand DG e controlla **Impostazioni → GitHub → Strumenti**. Segui le politiche di installazione e sicurezza approvate dalla tua organizzazione. Le impostazioni Git, i repository, le credenziali e le installazioni Git esistenti non vengono modificati né rimossi da Setup di Freehand DG o dal suo programma di disinstallazione.

### Come ti raggiungono gli aggiornamenti

Il controllo automatico di nuovi rilasci Microsoft (`watch-upstream`) è attualmente disattivato. Quando ADADP pubblica una versione DG su GitHub, l'app desktop può verificarla e scaricarla in base alle tue impostazioni.

```mermaid
flowchart TD
    RL["ADADP pubblica una versione Freehand DG su GitHub"]
    RL --> A["L'app controlla silenziosamente 15 s dopo l'avvio<br/>e ogni ora (se l'interruttore è attivo),<br/>oppure da Aiuto → Controlla aggiornamenti…"]
    A --> Q{"Versione più<br/>recente?"}
    Q -- "no" --> Z["Nessun avviso<br/>(la finestra di aggiornamento indica Aggiornato)"]
    Q -- "sì" --> D{"Download in<br/>background attivo?"}
    D -- "no" --> AV["Avviso: Aggiornamento disponibile.<br/>Scarica"]
    AV --> V
    D -- "sì" --> V["Scarica silenziosamente, verifica SHA-512<br/>da latest.yml"]
    V --> RS["Avviso: Aggiornamento pronto.<br/>Riavvia per aggiornare"]
    RS --> IN["Installato al riavvio o all'uscita,<br/>appena il servizio in background può fermarsi"]
    IN --> WN["Primo avvio della nuova versione:<br/>Novità si apre una volta"]
```

L'app legge soltanto i rilasci da adadp/freehand-dg, mai i feed di rilascio di Microsoft. Dalla 0.1.5-win.3 si aggiorna come le altre app desktop: controlla e scarica silenziosamente e mostra un piccolo avviso sopra il piè di pagina della barra laterale quando un aggiornamento è pronto; **Riavvia per aggiornare** lo installa, e può anche installarsi quando esci da Freehand DG. Impostazioni → **Generali** → **Aggiornamenti** contiene i due interruttori (**Controlla automaticamente gli aggiornamenti**, **Scarica automaticamente gli aggiornamenti in background**), entrambi attivi per impostazione predefinita. Aiuto → **Controlla aggiornamenti…** apre la finestra di aggiornamento con controllo, nuova versione e note, avanzamento del download e **Riavvia per aggiornare**.

Con i download automatici spenti, l'avviso indica **Aggiornamento disponibile** e offre **Scarica**. Nella finestra di aggiornamento, **Più tardi** conserva un aggiornamento scaricato per il prossimo avvio o l'uscita. Dopo un aggiornamento, la finestra **Novità (What's new)** si apre una sola volta da sola: è la stessa finestra di **Aiuto → Novità**, con tutte le versioni elencate a sinistra e la più recente selezionata (vedi la tabella sotto).

### Chiudere Freehand DG e aggiornare in sicurezza

- **Riduci a icona** (`–`) lascia Freehand DG nella barra delle applicazioni. **Chiudi** (`X`) nasconde per impostazione predefinita la finestra nella barra di sistema. Fai clic sull'icona nella barra di sistema per riportarla in primo piano. Se disattivi **Riduci a icona nella barra di sistema alla chiusura** in Impostazioni → **Generali**, chiudere l'ultima finestra chiude l'app desktop.
- **File → Chiudi completamente Freehand** (Ctrl+Q) o lo stesso comando nell’area di notifica salva le bozze e arresta il servizio inattivo. Completa prima le attività in corso e chiudi i terminali integrati, che impediscono l’uscita completa.
- Per impostazione predefinita, il servizio si ferma dopo **10 minuti di inattività**. Il conto alla rovescia non scorre mentre è in esecuzione un'attività di conversazione o un terminale, oppure mentre una pagina Freehand DG resta in ascolto di aggiornamenti, anche in un'altra scheda del browser. Chiudere la finestra desktop non avvia un conto alla rovescia fisso di dieci minuti.
- Prima di aggiornare, completa le attività in corso, salva bozze e lavoro del terminale, ferma i terminali in esecuzione quando hai finito e chiudi le altre pagine Freehand DG. Per un aggiornamento interno all'app, scegli **Riavvia per aggiornare**. Un aggiornamento scaricato può installarsi anche all'uscita. Freehand DG rinvia l'installazione se il servizio è occupato o non può essere fermato in sicurezza.
- Per un aggiornamento manuale usa **File → Chiudi completamente Freehand** o lo stesso comando nell’area di notifica prima di avviare l’installer. Rimanda l’aggiornamento se il servizio è ancora attivo; non forzare la chiusura per aggirare l’avviso.
- **Aggiornamento all'edizione basata su 0.2.0:** leggi l'avviso sulla home separata all'inizio di questa sezione prima di aggiornare. Il vecchio profilo dati non viene migrato automaticamente.
- **Installazioni più vecchie.** Il programma di installazione è stato rinominato in 0.1.6-win.4. Se usi 0.1.6-win.2 o precedente, esegui prima il backup del vecchio profilo, poi scarica, verifica ed esegui manualmente l'ultimo installer DG.

### Specificità del porting nativo

- **Git Bash.** I comandi del modello, i `!commands` e gli hook vengono eseguiti nel `bash.exe` di Git for Windows. Il `bash.exe` di WSL non viene mai usato. I percorsi Windows appaiono come `/c/...` dentro questa shell.
- **ConPTY.** Il terminale integrato utilizza il ConPTY nativo Windows di upstream, senza pywinpty. Rispetta `FREEHAND_TERMINAL_SHELL`, poi una `SHELL` supportata, Git Bash, PowerShell e infine cmd. Questo terminale gestito dall'utente è distinto dallo strumento Git Bash dell'agente.
- **ACP.** `freehand acp` funziona su Windows come su Linux e macOS: JSON-RPC su stdin e stdout. Poiché le pipe Windows non supportano il polling, un thread in background legge stdin e le scritture sono bloccanti. Python su Windows non dispone di socket Unix, quindi il broker che consente ai comandi `freehand mcp` del modello di raggiungere i server MCP della sessione ascolta su una porta di loopback e ogni richiesta porta un segreto custodito nella cartella della sessione. Tali server si avviano nascosti nel proprio gruppo di processi e vengono fermati con `taskkill /T`.
- **Console nascoste.** I processi in background (git, bash, hook, server MCP) partono senza console, così non lampeggia alcuna finestra. Da win.2 anche il launcher avviato dall'app desktop non ha alcuna console.

### Funzionalità aggiunte dalla build Windows

| Funzionalità | Percorso clic | Cosa fa |
|---|---|---|
| GitHub | Impostazioni → **GitHub** | **Strumenti:** mostra se gh e Git for Windows sono installati, con le versioni, e offre **Installa con winget…** dopo aver mostrato il comando e chiesto conferma.<br/>**Account:** **Accedi con GitHub** esegue `gh auth login --web --git-protocol https`. Viene mostrato il codice monouso con **Copia codice** e si apre github.com/login/device. Una volta connesso, hai **Configura credenziali Git** (`gh auth setup-git`) e **Disconnetti…**.<br/>**MCP:** l'interruttore **Aggiungi server MCP GitHub** aggiunge `https://api.githubcopilot.com/mcp/`. La sua intestazione è `Bearer ${gh:token}`, così Freehand DG chiede il token a gh ogni volta e non lo salva mai. |
| Installer MCP | Impostazioni → **Server MCP** → **Aggiungi da registro / repo** | Cerca nel registro ufficiale MCP oppure accetta un URL di repository GitHub. Supporta npm (`npx`), PyPI (`uvx`), immagini Docker e server remoti (streamable HTTP, SSE). Nulla viene eseguito prima della tua conferma. |
| Installer Skill | Impostazioni → **Skill** → **Installa…** | Legge un repository GitHub, una cartella `tree/<branch>/<path>` o un `.zip`. Elenca le skill trovate, ne verifica il front matter e installa ciascuna per intero nella cartella delle skill dopo che scegli **Installa**. |
| Importa… | Impostazioni → **Skill** → **Importa…** | Per un singolo `SKILL.md`. Da win.3, uno `.zip` scelto qui apre l'anteprima di Installa…. Altri file non testuali vengono rifiutati con un messaggio. Il nome proviene dal front matter o è uno slug del nome del file. |
| Riduci a icona nella barra di sistema alla chiusura  |  Impostazioni → **Generali** | Per impostazione predefinita, la chiusura nasconde la finestra nell’area di notifica. Fai clic sull’icona per ripristinarla; il menu offre visualizzazione e chiusura completa, che salva le bozze e arresta il servizio inattivo. |
| Informazioni | **Aiuto → Informazioni su Freehand DG** | Una finestra dedicata con versione della build, versione e commit di upstream, avviso non ufficiale, copyright e link a repository, licenza e avvisi di terze parti. Segue tema e lingua e si chiude con `Esc` o il pulsante di chiusura della barra del titolo. |
| Aggiornamenti | Automatici; **Aiuto → Controlla aggiornamenti…**; Impostazioni → **Generali** → **Aggiornamenti** | Controlla silenziosamente 15 secondi dopo l'avvio e poi ogni ora mentre l'app è aperta (e al risveglio dalla sospensione), scarica in background e mostra **Aggiornamento pronto → Riavvia per aggiornare** nella barra laterale; l'aggiornamento può installarsi anche all'uscita. **Controlla aggiornamenti…** apre la finestra di aggiornamento (controllo, aggiornato, nuova versione e note, avanzamento, riavvio o errore). Due interruttori, entrambi attivi per impostazione predefinita: controlli automatici e download automatici. |
| Opzioni di avvio | Impostazioni → **Generali** → **Avvio** | Due interruttori, entrambi **disattivati per impostazione predefinita**: **Avvia Freehand DG ingrandito** e **Avvia Freehand DG a schermo intero**. Si applicano al prossimo avvio; la finestra si apre comunque nascosta nel colore del tema e appare già ingrandita o a schermo intero appena la pagina è disegnata. Sono mutuamente esclusivi: attivandone uno si disattiva l'altro (se un file di impostazioni li contiene entrambi, prevale lo schermo intero). `F11` esce dallo schermo intero. Viene ricordata l'ultima posizione ordinaria della finestra, così il ripristino o l'uscita dallo schermo intero la riportano dov'era, e una posizione su uno schermo non più collegato viene scartata. |
| Novità (What's new) | Si apre da sola al primo avvio dopo un aggiornamento; **Aiuto → Novità**; Impostazioni → **Informazioni** → **Novità** | Una finestra simile a Informazioni e alla finestra di aggiornamento (con tema, da destra a sinistra in ebraico, senza lampo, si chiude con `Esc` o barra del titolo). Elenca tutte le versioni a sinistra, la più recente in cima e selezionata, e per la versione scelta mostra due sezioni: **le modifiche del FreeHand originale** (mostrate con la prima versione basata su ciascuna versione upstream) e **le modifiche di questa build Windows** (aggiunto, modificato, risolto). Ha lo stesso aspetto e comportamento sia all'apertura automatica dopo un aggiornamento sia dal menu. La casella a piè di pagina **Mostra di nuovo al prossimo avvio** è deselezionata a ogni apertura; chiudere la finestra in qualsiasi modo segna le note come viste, e ricompaiono al prossimo avvio solo se la casella è spuntata. Una nuova installazione non mostra nulla. |
| Manuale Freehand DG | **Aiuto → Manuale Freehand DG** (`F1`), oppure Impostazioni → **Manuale Freehand DG** → **Apri il manuale** | Apre questo manuale in una finestra dedicata. Funziona offline: il visualizzatore Markdown e i diagrammi Mermaid sono inclusi nell'app, nulla viene caricato da Internet. L'indice a sinistra e i collegamenti `#` saltano dentro la pagina, i link web si aprono nel browser predefinito e i colori seguono il tema dell'app (la finestra si apre direttamente con quel tema, senza lampo bianco). |
| Ebraico | Impostazioni → **Aspetto** → **Lingua** → **עברית** | Traduce il testo dell'interfaccia (barra laterale, impostazioni, pannelli, pulsanti, suggerimenti). Nomi come Freehand DG, MCP, GitHub, Git, gh, `SKILL.md` e `AGENTS.md` restano in inglese. Anche i menu desktop (File, Edit, View, Window, Help), il menu della barra di sistema, i dialoghi di aggiornamento e ripristino e la finestra **Informazioni su Freehand DG** seguono la lingua e i menu cambiano subito. Dalla 0.1.5-win.2 l'intera pagina è disposta da destra a sinistra, barra laterale a destra, con cambio immediato. Codice, percorsi, terminali e diagrammi restano da sinistra a destra e ogni messaggio di chat segue il proprio testo, così una risposta in inglese si legge da sinistra a destra. Il manuale si apre in ebraico (`FREEHAND-MANUAL.he.md`), da destra a sinistra; ripiega sull'inglese se il file manca. Nell'elenco modelli e nel chip accanto al pulsante di invio, l'icona del marchio di un modello mantiene uno spazio prima del nome sia in ebraico sia in inglese. |
| Temi | Impostazioni → **Aspetto** → **Tema** | Oltre a Sistema, Chiaro e Scuro: **CAB Parchment**, un tema carta caldo, e **Omarchy (Tokyo Night)**, un tema blu scuro, entrambi con i colori dell'applicazione ADADP CAB. Colorano la pagina, Impostazioni, i menu a discesa, il manuale e i suoi diagrammi e Informazioni. |

```mermaid
flowchart TD
    S["Impostazioni → Server MCP →<br/>Aggiungi da registro / repo"] --> Q["Cerca nel registro MCP<br/>o incolla un URL di repo GitHub"]
    Q --> C["Scegli un server"]
    C --> W["Scegli come eseguirlo:<br/>npx, uvx, docker o remoto"]
    W --> F["Compila le impostazioni; i segreti<br/>vanno nei campi password"]
    F --> P{"Runtime installato?<br/>Node.js, uv, Docker"}
    P -- "no" --> WI["Installa con winget…<br/>(dopo conferma)"]
    WI --> RV
    P -- "sì" --> RV["Esamina e aggiungi…: comando esatto,<br/>sorgente, dove finiscono i segreti"]
    RV -- "annulla" --> S
    RV -- "Aggiungi e testa" --> ST["Segreti salvati in Gestione credenziali<br/>di Windows come Freehand/NAME"]
    ST --> CF["Server scritto in config.json;<br/>contiene solo i nomi dei segreti"]
    CF --> TT["Test: elenca gli strumenti del server"]
```

### Rinnovo opzionale della cache Anthropic

Windows mantiene disattivato per impostazione predefinita il rinnovo a pagamento della cache. In una sessione Anthropic ordinaria, rinnovare un prompt in cache durante un comando lungo può generare un addebito del provider anche se non appare alcuna risposta. Il totale della sessione include tali addebiti e li registra separatamente. Delivery Guard disattiva sempre questi rinnovi.

Per attivarlo esplicitamente, aggiungi il campo `"cache_keepalive_s": 240` all'oggetto JSON esistente in `config.json`. Scegli un intervallo maggiore di zero e inferiore a 300 secondi. Impostalo su `0` o `null` per disattivarlo. Una sessione salvata può conservare un intervallo configurato esplicitamente.

Esempio di configurazione con rinnovo cache disattivato:

```json
{"cache_keepalive_s": 0}
```

### Delivery Guard 0.3.0

**Iniziare qui.** Selezionare **Prova Delivery Guard** per simulazioni guidate e chiaramente identificate di codice modificato e di un valore atteso modificato nel test. Questi esempi non creano chiamate al modello, file o decisioni di consegna. Per una vera revisione scegliere **Rivedi le mie modifiche** e selezionare un diff testuale disponibile in Git. Esaminare il requisito, il testo da inviare e il percorso prima di inviarlo deliberatamente. Inserire nell’indice le modifiche previste prima di revisionare un diff già in staging.

Dopo una revisione completata scegliere **Visualizza evidenze** e creare un sigillo per quella ricevuta di revisione esatta. Gli errori nel modulo mantengono la revisione selezionata e i campi inseriti. Approvazione collegata alla revisione, approvazione manuale senza revisione e decisioni storiche hanno etichette diverse; un controllo riuscito non equivale ad accettazione. Se le evidenze collegate cambiano, eseguire una nuova revisione e sigillare la nuova ricevuta. Il momento dell’ultimo controllo indica un’osservazione, non un monitoraggio continuo. Controllare lo stato attuale prima di decidere. L’accettazione di un rilievo specifico non lo risolve né approva la consegna. L’avviso opzionale di Commit presenta le ultime evidenze registrate e una copertura non verificata senza eseguire una nuova scansione nella conferma né bloccare Git.

[Guarda la demo di review](https://freehand.adadp.com/#demo) (35 secondi) · [Guarda l'esempio di fatturazione](https://freehand.adadp.com/#evidence) (42 secondi)

Nell'esempio di fatturazione, la review copre `return subtotal + tax`. Qualcuno rimuove `+ tax` prima che tu sigilli le evidenze. Delivery Guard rileva la modifica e disattiva **Registra approvazione (Record approval)**. Esamina il diff aggiornato e sigilla la nuova ricevuta prima di decidere. La risposta del modello è predisposta. Il controllo locale delle evidenze viene eseguito in un progetto Git di test.

**Percorso e ricevuta.** L'indicatore accanto a Invia (Send) mostra Chat ordinaria (Regular chat), Review protetta (guarded Review) oppure un comando locale Probe, Work o Verify. L'anteprima del testo in uscita identifica la connessione selezionata, il limite di tempo e il limite di tentativi; l'intestazione non fa parte del corpo della Review. L'host ricontrolla al momento dell'invio. Un comando bloccato o non valido lascia intatta la bozza. Una ricevuta distingue tentativi consentiti, riservati e inviati, pulizia locale, utilizzo osservato e accettazione HOLD. L'utilizzo mancante risulta Unknown. L'azione Review selected diff di Git apre un'anteprima di review esplicita; aggiungi un requisito e verifica il testo selezionato e il lato prima di inviare. Se il diff cambia, aggiorna e seleziona nuovamente. Copia (Copy) preserva una bozza già occupata. Il pannello Modifiche dall'ultimo checkpoint (Changes since last checkpoint) confronta con il checkpoint della conversazione, non con lo stato Git; include anche le modifiche manuali. Usa Visualizza modifiche Git (View Git changes) per vedere le modifiche del repository. Il nome visualizzato Freehand DG non modifica l'identità del prodotto installato né del profilo esistente.

Seleziona lo scudo **Delivery Guard** accanto ad **Allega (Attach)**. Il pannello elenca **Probe**, **Review**, **Work** e **Verify**. Lo scudo si apre su Probe, una verifica locale delle capacità. Selezionare `/adadp-delivery-guard` dal menu slash apre lo stesso pannello senza inviare nulla. Espandi **Parametri e limiti (Parameters and limits)** per entrambe le forme di Probe. **Inserisci esempio (Insert example)** compila un compositore vuoto idoneo senza inviare nulla; modifica l'esempio, poi scegli esplicitamente **Invia (Send)**. Se il compositore contiene testo (anche spazi), un allegato o è occupato, usa invece **Copia (Copy)**. Aprire o chiudere il pannello non attiva Guard e non modifica la bozza.

Usa Delivery Guard per verificare un piano, individuare un requisito mancante o provare e verificare una piccola modifica di testo senza toccare i tuoi file. È incluso e disattivato per impostazione predefinita. Solo un comando inviato direttamente dalla casella di chat lo avvia. La chat ordinaria resta invariata; ciascun comando si applica a un solo turno.

**Inizia con Probe.** Incolla una di queste righe su una riga a sé. Verifica le capacità locali senza chiamare un modello. La seconda forma funziona anche se i suggerimenti slash non sono disponibili.

~~~text
/adadp-delivery-guard DG/1 probe
~~~

~~~text
DG/1 invoke=adadp-delivery-guard probe
~~~

**Esamina testo (Review).** Inizia il comando dal primissimo carattere, usa spazi tra le opzioni e inserisci la richiesta nella riga successiva. L'host invia il testo da esaminare insieme a istruzioni fisse. Esclude la chat precedente, le istruzioni del progetto e gli allegati. Usa la tua normale connessione di modello Freehand DG. Effettua al massimo un tentativo di modello, senza strumenti, agenti figli, fallback o ritentativi automatici. Includi nel testo eventuali requisiti o checkpoint rilevanti.

~~~text
/adadp-delivery-guard DG/1 mode=review wall=30s calls=1 tools=0 agents=0 require=timer,calls,tools,agents
Ticket IDs must remain exact and distinct. Does this diff meet that requirement?
-Maya=0042
+Maya=42
 Leo=42
~~~

**Work e Verify inline.** In una nuova conversazione, invia prima Work e poi Verify come messaggio separato nella stessa conversazione. Work sostituisce una corrispondenza letterale nel testo fornito e salva un candidato privato nella conversazione locale. Verify controlla esattamente il candidato salvato rispetto al testo atteso. L'esempio Verify contiene già il digest di questo campione; per il tuo testo, copia il digest del candidato dalla ricevuta Work. Nessuno dei due comandi chiama un modello o apre un file di progetto. Non incollare segreti in questi esempi.

~~~text
/adadp-delivery-guard DG/1 mode=work order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"baseline":"state=draft","find":"draft","replace":"ready","expected":"state=ready"}
~~~

~~~text
/adadp-delivery-guard DG/1 mode=verify order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"candidate":"444cd35535a17281c7002994c0df5f1d131a95415fe9073ddc6a45be050f8828"}
~~~

| Opzione | Significato |
|---|---|
| `mode` | `review` per una revisione di testo, `work` per una singola sostituzione letterale, `verify` per verificare il risultato salvato. |
| `wall` | Limite di tempo per questo turno: un intero positivo seguito da `s` (secondi) o `m` (minuti). |
| `calls`, `tools`, `agents` | Includili tutti e tre. Usa `1/0/0` per Review, `0/1/0` per Work o Verify. L'unica operazione inline è un'azione locale sul testo, non il permesso di eseguire strumenti. |
| `order`, `batch` | Obbligatori solo per Work e Verify. Ogni nome inizia con una lettera o cifra ASCII; usa solo lettere, cifre, underscore o trattini (fino a 64 caratteri). Riutilizza gli stessi order, batch e allocation quando verifichi quel candidato. |
| `allocation` | Obbligatoria per Work/Verify e fissa per l'ordine. Tre interi positivi: millisecondi di tempo operativo cumulativo, operazioni totali dell'host e numero massimo di batch Work. `30000:10:5` significa 30 secondi, 10 operazioni e 5 batch. Work e un nuovo Verify costano un'operazione ciascuno. Riutilizzare una verifica esatta già salvata non costa nulla. |
| `require`, `tokens` | L'opzione facoltativa `require` su Review elenca controlli separati da virgola che l'host deve applicare (ad esempio `timer,calls,tools,agents`). Ometti `tokens`: i limiti rigidi di token non sono supportati. Un controllo richiesto non disponibile restituisce HOLD. |

**Blocchi e budget.** Queste regole si applicano a un singolo ordine in una singola conversazione, non all'intero progetto. Dopo due riparazioni diverse che falliscono la verifica, o due batch ancora non verificati, ogni nuovo Work viene trattenuto (held). Puoi comunque verificare candidati esistenti se il budget lo consente. La dimensione di budget più utilizzata attiva un avviso al **70%** e blocca nuovi Work all'**85%**. Alla scadenza cumulativa del tempo trascorso (**100%**), l'azione attiva non può avere successo. Un tetto di operazioni esaurito blocca nuove operazioni conteggiate; un tetto di batch esaurito blocca nuovi batch, ma non un Verify altrimenti ammissibile. Una verifica esatta già salvata può sempre essere riutilizzata. Work/Verify generali di progetto e budget a livello di progetto non sono supportati.

**Leggere la ricevuta.** `FINISHED` indica che l'host ha completato il passaggio; Verify può segnalare una discrepanza e persino una corrispondenza esatta non equivale a un'approvazione di rilascio. `HOLD` indica che manca un prerequisito o che l'host ha rifiutato il passaggio. Controlla la prima riga, rimuovi eventuali allegati e usa gli stessi order, batch e digest per Verify. Se una skill personale ha lo stesso nome, non viene eseguita nessuna delle due copie; risolvi il conflitto di nomi prima di riprovare. `TIMEOUT` o `CANCELLED`: attendi la pulizia locale prima di inviare di nuovo; l'host non può confermare quando il provider si è fermato. `BUDGET_STOP`: controlla un risultato già salvato dove consentito anziché riprovare un batch bloccato. `INCOMPLETE` o `ERROR`: esamina la ricevuta; una prenotazione salvata e interrotta non viene azzerata alla riapertura. Non ripetere lavoro invariato e non avviare un nuovo ordine solo per azzerare un limite.

**Evidenze di consegna verificabili (opzionali, dalla 0.1.6-win.4).** Questi comandi locali registrano cosa è stato richiesto, cosa è stato esaminato e chi ha deciso. Non chiamano mai un modello o la rete e nulla viene registrato se non invii il comando. Ciascuno scrive una ricevuta dell'host la cui sezione **Evidence** mostra le impronte; l'accettazione resta su HOLD.

```text
/adadp-delivery-guard DG/1 evidence=seal
{"requirement":"Ticket IDs stay distinct.","scope":"src/","exclusions":"docs/","files":["src/billing.py"]}
```

- `evidence=seal` registra le impronte SHA-256 del requisito, dell’ambito dichiarato, delle esclusioni e dello stato del progetto (Git HEAD, modifiche e file selezionati). Aggiungere `"review":"<run>"` per collegare una ricevuta Review completata. L’host completa un’osservazione iniziale delimitata dell’area di lavoro prima dell’invio al modello e registra un’osservazione finale separata. Il limite di tempo del modello non viene esteso. La sigillatura richiede osservazioni iniziali, finali e al momento della sigillatura coerenti e complete; le modifiche durante la revisione o prima della sigillatura causano divergenza, mentre osservazioni non disponibili, incoerenti o non completate rendono le evidenze incomplete. L’approvazione di evidenze collegate a una revisione non completate, obsolete, divergenti o incomplete viene rifiutata. L’input inviato al modello, lo stato osservato dell’area di lavoro e l’ambito sigillato sono distinti; la presenza di un file in un sigillo non prova che il modello abbia revisionato quel file. Un sigillo autonomo è `CAPTURED`, non una revisione del modello.
- `evidence=status` confronta il sigillo più recente (o `{"seal":"<run>"}`) con lo stato attuale del progetto e contrassegna l'evidenza come **obsoleta (stale)** se il commit, le modifiche dell'albero di lavoro o un file esaminato sono cambiati. Aggiungi `{"requirement":"..."}` per verificare che il requisito sia ancora quello sigillato.
- `evidence=approve` con `{"decision":"approved"}` o `{"decision":"rejected"}` registra una decisione locale dell’operatore separatamente dall’esito dell’host. La ricevuta vincola l’ora UTC, l’origine dell’azione locale, il sigillo esatto, la revisione collegata (se presente), l’impronta delle evidenze e i record consultivi correnti. L’identità non viene autenticata in modo indipendente; i record precedenti mantengono l’attribuzione originale. Le revisioni collegate obsolete, divergenti, incomplete o non completate e gli ultimi controlli consultivi incompleti non possono essere approvati. I controlli consultivi mai eseguiti sono facoltativi. La decisione non autorizza merge su GitHub.
- Usare `evidence=acknowledge` con il `seal`, la ricevuta `check` e l’ID `finding` esatti ricavati da `evidence=status`, aggiungendo facoltativamente `note`. La presa d’atto accetta quella specifica segnalazione registrata, non la sua risoluzione né l’approvazione della consegna. Un nuovo controllo o sigillo non la eredita. La presa d’atto è facoltativa; i controlli incompleti continuano a bloccare l’approvazione.
- `evidence=checkwash` esegue i controlli sperimentali locali di integrità dei test già esistenti, non il motore nativo CheckWash. `evidence=checkwashrun` richiama esplicitamente CheckWash 0.13.2 incluso; fornire `{"seal":"<run>","base":"<full base commit>","head":"<full head commit>"}` oppure selezionare Esegui CheckWash nel pannello delle evidenze. Richiede un sigillo Git corrente e pulito, i byte grezzi esatti dei commit, un intervallo di antenati non vuoto e un normale archivio di oggetti Git for Windows supportato. Entrambi gli ID dei commit devono essere completi e in minuscolo. La copia locale usa e getta esclude i contenuti ignorati e non tracciati, usa un ambiente sanificato e un percorso Git fisso e non carica mai i risultati. Si applicano una scadenza condivisa di 30 secondi, un limite di 6.000 oggetti/percorsi, limiti di 32 MiB per oggetti/pack, un limite di output di 256 KiB e un limite di 200 segnalazioni. Archivi shallow/alternate/promisor, worktree collegati, reparse point, sottomoduli, filtri o codifiche non verificati, input illeggibili e intervalli non supportati o vuoti vengono rifiutati o dichiarati esplicitamente incompleti/non applicabili. Un risultato ammesso ma incompleto blocca l’approvazione fino a una nuova esecuzione completa. Un esito nativo positivo può contenere segnalazioni consultive; il silenzio non prova la correttezza né che l’obiettivo sia stato esaminato.
- `evidence=offscript` importa un record fornito dall’operatore e vincolato al sigillo esatto. Il formato precedente `commit` e `result` (`PASS` o `FAIL`) è ancora supportato. Il `record` più ricco contiene `base`, `head`, `exit_code`, e i campi facoltativi `contract_sha256` e `adapter` (schema_version, gate, version, verdict e findings). Le impronte effettive del record e dell’adattatore sono distinte dagli hash esterni dichiarati. L’adattatore sorgente indipendente dall’attività `scripts/offscript-checkwash-adapter.py --repo CHECKOUT --base BASE --head HEAD` produce il protocollo OffScript v1 (allow/0, flag/1, error/2); i contratti di attività non sono supportati. L’esito di un gate non costituisce approvazione; la provenienza importata è fornita dall’operatore e non verificata indipendentemente. Non è incluso alcun corpus in cieco né sistema di punteggio.
- Il pannello delle evidenze offre le stesse azioni locali, compresi CheckWash nativo e la presa d’atto. L’apertura del pannello, la chat ordinaria, la riproduzione o l’importazione di evidenze non avviano mai il motore. Un controllo in corso può essere annullato senza interrompere attività di conversazione non correlate.
- `evidence=export` scrive un **report locale pronto per PR** (Markdown) vincolato al commit sigillato nella cartella della conversazione, sotto `delivery-guard-evidence/`. Aggiungi `{"preview": true}` per vedere il report senza scriverlo. Il salvataggio richiede `"expected_digest"`, lo SHA-256 del report visualizzato in anteprima; se le evidenze sono cambiate dall'anteprima, il salvataggio viene rifiutato, nulla viene scritto e devi visualizzare nuovamente l'anteprima del report aggiornato, così il file salvato corrisponde esattamente all'anteprima. Aggiungi `{"pull_request":12}` per etichettarlo per una pull request; senza, il file è il fallback locale fissato al commit. Token, segreti e percorsi assoluti locali vengono rimossi, ma l'oscuramento è best-effort: controlla l'anteprima prima di condividere. Nulla viene caricato o scritto su GitHub.

**Pannello Evidenze di consegna (Delivery evidence).** Aprilo con il pulsante **Evidence** nell'intestazione della conversazione o con **View evidence** su una ricevuta di Delivery Guard. Rimane accanto alla conversazione, che resta visibile, in tutte e venti le lingue e in tutti e quattro i temi. Mostra se le evidenze sono aggiornate, obsolete o incomplete, l'esito dell'host (Captured o l'esito della review vincolata) separato dalla tua decisione (In attesa, Approvato o Rifiutato) e gli input sigillati, con impronte e ambito sotto **Fingerprints & scope details**. Sotto **Advisory checks** (contrassegnati **Not approval**) puoi eseguire il controllo sull'integrità dei test e allegare un record OffScript. I pulsanti **Check current state**, **New seal...**, **Record approval...**, **Reject...** ed **Export...** eseguono le stesse azioni locali dei comandi digitati; **Export...** mostra un'anteprima del report locale pronto per PR prima di salvarlo o copiarlo. Approvazione e rifiuto avvengono solo quando li confermi. **View evidence** su una ricevuta apre il sigillo di quella ricevuta; su una ricevuta di review apre l'ultimo sigillo vincolato a quella review. Richieste e conferme del pannello sono legate alla loro conversazione e al sigillo o review selezionati, così cambiare conversazione, sigillo o review non mostra né modifica mai evidenze di un'altra conversazione o selezione. Su una ricevuta di review che non ha ancora un sigillo, **View evidence** mostra **No seal for this review** e preseleziona quella review nel modulo di sigillo, invece di mostrare un sigillo successivo non correlato. Prima del primo sigillo, il pannello elenca le ricevute di review a cui un primo sigillo può legarsi.

Le evidenze restano nella conversazione in cui sono state sigillate. Un'impronta dimostra che il contenuto non è cambiato; non è un'approvazione.

### Versioni e cronologia dei rilasci

Un rilascio è denominato `<upstream version>-win.<n>` e contrassegnato dal tag `v<version>`. Ad esempio, `0.1.3-win.3` è la terza build Windows di FreeHand v0.1.3.

| Versione | Data | Modifiche principali |
|---|---|---|
| 0.1.3-win.1 | 9 dic 2026 | Prima build Windows nativa di FreeHand v0.1.3, con aggiornamenti da questo repository |
| 0.1.3-win.2 | 9 dic 2026 | Barra di sistema alla chiusura, Informazioni su Freehand DG, Impostazioni → GitHub, installer MCP, installer skill. Correzioni: finestra cmd all'avvio, gruppi di modelli duplicati, elenchi a discesa illeggibili, rimozione skill |
| 0.1.3-win.3 | 9 dic 2026 | Importa… invia gli `.zip` all'installer delle skill e rifiuta i file binari. La CI testa la pagina Skill |
| 0.1.3-win.4 | 9 dic 2026 | **Aiuto → Manuale Freehand DG** (`F1`) e Impostazioni → **Manuale Freehand DG**: questo manuale in un visualizzatore offline con diagrammi. Ebraico (עברית) in Impostazioni → Aspetto → Lingua |
| 0.1.4-win.1 | 9 dic 2026 | Basato su FreeHand v0.1.4: correzione di sicurezza per token nel cookie, matematica e anteprima immagini, undo che conserva le tue modifiche. Patch Windows portata ai worker MCP della CLI integrata; `freehand acp` non ancora disponibile |
| 0.1.4-win.2 | 9 dic 2026 | `freehand acp` (sessioni ACP) funziona su Windows. L'ebraico copre ora menu desktop, barra di sistema, dialoghi e finestra Informazioni, più 138 stringhe dell'interfaccia e un manuale in ebraico (da destra a sinistra nel visualizzatore) |
| 0.1.4-win.3 | 9 dic 2026 | ACP: correzioni del timeout di scrittura bloccante e dei test di processi, percorsi e lock su Windows; entrambe le suite ACP upstream sono obbligatorie nella CI Windows. |
| 0.1.5-win.1 | 10 dic 2026 | Basato su FreeHand v0.1.5: compattazione di emergenza, sicurezza contro sequenze di escape e copia con mouse migliorata nel terminale, `~/.freehand` privato, correzioni MCP e undo. Patch Windows portata; controllo home privata non interrompe più Windows; ebraico per la nuova nota di compattazione |
| 0.1.5-win.2 | 11 dic 2026 | Rilascio dedicato all'interfaccia: la Guida si apre scura senza lampo bianco, ebraico per ogni stringa, pagina da destra a sinistra in ebraico, temi CAB Parchment e Omarchy (Tokyo Night) e finestra Informazioni ridisegnata |
| 0.1.5-win.3 | 11 dic 2026 | Aggiornamenti automatici silenziosi (controllo, download in background, Riavvia per aggiornare, installazione all'uscita) con due interruttori in Impostazioni e finestra di aggiornamento al posto delle finestre di messaggio. Il selettore modelli in ebraico mantiene uno spazio dopo l'icona; Informazioni più ampia senza pulsante Chiudi |
| 0.1.5-win.4 | 11 dic 2026 | **Impostazioni → Generali → Avvio** (avvia ingrandito, avvia a schermo intero) e posizione finestra ricordata meglio; finestra **Novità (What's new)** dopo un aggiornamento e da **Aiuto → Novità** con modifiche del FreeHand originale e di questa build per ogni versione successiva alla tua; manuale aggiornato |
| 0.1.5-win.5 | 12 dic 2026 | Controllo aggiornamenti ogni ora mentre l'app è aperta (prima ogni quattro ore) e dopo la sospensione. Dietro le quinte: preparazione sorgenti con overlay, verifiche d'identità dei sorgenti, strumenti di build fissati, pubblicazione prima in bozza. Nessun cambiamento al funzionamento dell'app |
| 0.1.5-win.6 | 12 dic 2026 | Irrobustimento sicurezza: i server MCP remoti non ricevono più credenziali a un altro indirizzo o su HTTP semplice, aggiungere un server MCP installa esattamente quanto confermato, importazione skill più rigorosa, segreti Windows solo in Gestione credenziali, controlli più severi sui metadati di aggiornamento e note più chiare sugli installer non firmati. Nessuna nuova funzionalità |
| 0.1.5-win.7 | 15 dic 2026 | Repository spostato su **adadp/freehand-windows** (link, Informazioni e indirizzo aggiornamenti puntano lì; le copie installate continuano ad aggiornarsi). La finestra **Novità** dopo un aggiornamento è ora la stessa finestra completa di **Aiuto → Novità** con tutte le versioni a sinistra. Tutte le barre di scorrimento dell'app e delle sue finestre usano lo stile sottile della navigazione Impostazioni. Nessun'altra modifica |
| 0.1.5-win.8 | 15 dic 2026 | Barre di scorrimento sottili senza frecce in tutta l'app. In **Novità** la barra dei dettagli è sul bordo della finestra e l'elenco versioni ha più spazio accanto alla propria barra. I temi a contrasto di Windows mantengono le barre native. |
| 0.1.6-win.1 | 20 dic 2026 | Basato su FreeHand v0.1.6. Aggiunge Delivery Guard 0.3.0, menu contestuali Windows e rinnovo opzionale cache Anthropic. Corregge le azioni sulle cartelle Windows e il rilevamento delle conversazioni rinominate o fissate. |
| 0.1.6-win.2 | 22 dic 2026 | Identità Freehand DG, icona Ribbon, anteprima Delivery Guard e review del diff Git selezionato, selezione file e Changes dei checkpoint migliorate, bozze di conversazione con nome e configurazione opzionale di Git for Windows. |
| 0.1.6-win.3 | 24 dic 2026 | Grafica Ribbon di Freehand DG sulle pagine di benvenuto, completamento e intestazione di Setup e sui programmi Setup e di disinstallazione. Delivery Guard Review accetta un accesso ChatGPT salvato e rinnovabile nell'anteprima offline e rinnova un token scaduto su Send esplicito. Una review mantiene connessione e account dell'anteprima; disconnettersi o cambiare connessione prima di Send la ferma invece di usare altre credenziali. Identità di installazione, cartelle, collegamenti e nome file Setup restano invariati. |
| 0.1.6-win.4 | 24 dic 2026 | La pagina di benvenuto mostra lo slogan su due righe «Give your AI agents a free hand.» / «Keep the final say.», con lettering ebraico corrispondente in ebraico. Il file Setup si chiama `Freehand-DG-Windows-<version>-x64-Setup.exe`; l'updater accetta ancora il nome precedente. Delivery Guard aggiunge comandi opzionali per le evidenze locali: impronte SHA-256 delle ricevute, separazione tra esito dell'host e approvazione umana, marcatura delle evidenze obsolete, report locale pronto per PR con anteprima, verifiche locali sull'integrità dei test (sperimentale) e record OffScript opzionali forniti dall'operatore. Un sigillo può legarsi a una ricevuta di review Delivery Guard; altrimenti è una cattura di stato (`CAPTURED`). Le evidenze incomplete adottano fail closed. Un pannello richiudibile Delivery evidence mostra le evidenze accanto alla conversazione. |
| [0.2.0-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.1) | 27 dic 2026 | Basato su Microsoft FreeHand v0.2.0 Preview con ConPTY nativo. DG usa un profilo `.freehand-dg` separato. Le conversazioni precedenti restano al loro posto senza importazione automatica. |
| [0.2.0-win.2](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.2) | 28 dic 2026 | L’interfaccia, i manuali e le novità sono disponibili in nove lingue. Le nuove installazioni usano per impostazione predefinita una cartella separata per DG. Il programma di installazione verifica se ci sono processi DG in esecuzione. |
| [0.2.1-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.1-win.1) | 2026-12-30 | Sicurezza di Undo, 13 lingue, installer firmato digitalmente e registro di accettazione indipendente. |
| 0.2.2-win.1 | 2026-12-30 | Migrazione a Microsoft v0.2.2, 18 lingue e archiviazione limitata dei punti di ripristino; protezioni DG mantenute. |
| 0.2.2-win.2 | 2026-12-31 | Collegamento delle revisioni Delivery Guard e attribuzione delle decisioni locali, presa d’atto delle segnalazioni, evidenze CheckWash e OffScript facoltative, correzione delle note del programma di aggiornamento. |
| 0.2.2-win.3 | 2026-12-31 | Le ricevute di Delivery Guard più chiare separano il risultato, la provenienza esatta della decisione locale e l’attuale possibilità di approvare. I dettagli tecnici restano disponibili e le letture passive dello stato vengono registrate senza affollare la conversazione. |
| 0.2.2-win.4 | 2027-01-01 | Aggiunti arabo e hindi: interfaccia desktop, manuali, cronologia delle versioni, accessibilità e grafica di benvenuto supportano ora 20 lingue. Riprogettato Prova Delivery Guard con schede di esempio riconoscibili, spaziatura migliore, focus da tastiera e stile coerente con il tema. I comandi nativi non utilizzabili durante una finestra modale vengono disattivati e ripristinati alla chiusura. |

### Dove risiedono dati e segreti

| Posizione | Contenuto |
|---|---|
| `%USERPROFILE%\.freehand-dg\` (o `%FREEHAND_HOME%`) | Sessioni, `config.json` (impostazioni e server MCP), `auth.json` (accesso ai modelli e chiavi), `skills\`, `AGENTS.md`, snapshot |
| Gestione credenziali di Windows, `Freehand/<NAME>` | Segreti salvati dall'installer MCP. `config.json` contiene solo `${secret:NAME}` |
| Archiviazione propria di gh | Il token GitHub. Freehand DG lo legge con `gh auth token` quando necessario |
| `%APPDATA%\Freehand (Unofficial Windows)\state.json` | Preferenze desktop: posizione finestra, scorciatoie, `minimizeToTray` |

### Limiti noti

- La shell del modello è Git Bash, dove i percorsi hanno la forma `/c/...`.
- I server MCP persistenti si riavviano a ogni chiamata.
- ACP su Windows scrive verso il proprio client con scritture bloccanti, quindi un client che smette di leggere può bloccarlo; su Linux e macOS questo viene rilevato e arrestato.
- Nei terminali che supportano le immagini dagli appunti, Ctrl+V può allegare un’immagine quando non viene incollato testo. I terminali true-color utilizzano i colori supportati.
- L'installer MCP esegue il codice del server, quindi aggiungi solo server di cui ti fidi. Sono supportati solo pacchetti stdio e server remoti, e un comando dedotto da un repository potrebbe richiedere modifiche.
- Le installazioni con winget possono richiedere autorizzazioni Windows e Freehand DG potrebbe dover essere riavviato per rilevare un nuovo strumento installato.
- Controlla le note di rilascio su GitHub per lo stato della firma della tua versione.
- Le finestre di messaggio native di ripristino sono tradotte ma disposte da sinistra a destra (gli aggiornamenti hanno una finestra propria). Le date sono scritte all'inglese e il modello risponde nella lingua in cui scrive.

---


**Attendibilità della distribuzione:** controlla le note di rilascio su GitHub per lo stato della firma dell'installer; non dare per scontato che sia firmato. I controlli SHA-256 e SHA-512 verificano l'integrità rispetto a metadati di rilascio attendibili, non l'identità indipendente dell'editore. Le credenziali Windows usano Gestione credenziali; l'archiviazione in testo semplice è riservata ai test espliciti. Le connessioni MCP remote che trasportano credenziali richiedono HTTPS salvo per il loopback locale.

## 3. Flussi di lavoro consigliati

### 3.1 Lavorare su un repository GitHub

1. Accedi una volta: Impostazioni → **GitHub** → **Accedi con GitHub**. Inserisci il codice mostrato, quindi scegli **Configura credenziali Git**.
2. Clona il repository in un terminale, ad esempio `git clone https://github.com/<owner>/<repo>`.
3. Nell'app, scegli **File → Apri cartella…** (`Ctrl+O`) e seleziona il clone. Rispondi alla domanda di fiducia.
4. Avvia una **Nuova conversazione** in quel progetto e descrivi l'attività. Osserva il risultato in **Changes**.
5. Usa il menu **Azioni Git…** nella panoramica dell'area di lavoro per fare commit e push, oppure **Commit, push & PR** per aprire una pull request con `gh`.

```mermaid
flowchart LR
    A["Impostazioni → GitHub:<br/>accedi, configura credenziali Git"] --> B["git clone"]
    B --> C["File → Apri cartella…"]
    C --> D["Nuova conversazione:<br/>descrivi l'attività"]
    D --> E["Esamina Changes"]
    E --> F["Azioni Git…:<br/>Commit, push & PR"]
```

### 3.2 Aggiungere un server MCP dal registro

1. Apri Impostazioni → **Server MCP** e scorri fino a **Aggiungi da registro / repo**.
2. Digita un nome o incolla un URL di repository GitHub, quindi scegli **Cerca** e **Scegli** un risultato.
3. Scegli come eseguirlo sotto **Esegui con (Run with)** e compila le impostazioni elencate.
4. Scegli **Esamina e aggiungi…**. Controlla il comando esatto e la sorgente, poi **Aggiungi e testa**.
5. In una nuova conversazione, chiedi al modello di usare il server. Elencherà da solo gli strumenti del server.

### 3.3 Installare e usare una skill

1. Apri Impostazioni → **Skill** → **Installa…**.
2. Scegli **Scegli un .zip…** e seleziona lo `.zip` della skill, oppure incolla un URL GitHub e scegli **Leggi (Read)**.
3. Nell'anteprima, spunta le skill desiderate e scegli **Installa**. Se hai usato **Importa…** con uno `.zip`, ottieni la stessa anteprima.
4. In una conversazione, digita `/android-kotlin` per chiedere al modello di usare la skill. Oppure descrivi semplicemente un'attività Android e il modello leggerà la skill quando corrisponde.
5. Per rimuoverla in seguito, usa **Rimuovi…** accanto alla skill. Questo elimina l'intera cartella dopo conferma.

```mermaid
flowchart TD
    A["Impostazioni → Skill"] --> B{"Sorgente"}
    B -- "zip" --> C["Installa… → Scegli un .zip…"]
    B -- "URL GitHub" --> D["Installa… → incolla URL → Leggi"]
    C --> E["Anteprima: spunta le skill"]
    D --> E
    E --> F["Installa"]
    F --> G["Conversazione: /android-kotlin<br/>o descrivi l'attività"]
```

### 3.4 Ciclo di revisione e correzione

Freehand DG non chiede conferma prima di eseguire comandi. Mantieni il controllo esaminando il diff e annullando i turni.

1. Chiedi una modifica, ad esempio «Aggiungi test per il parser».
2. Al termine del turno, apri **Changes** (il chip nell'intestazione) per vedere cosa è cambiato.
3. Su un file, scegli **Commento / feedback** e descrivi cosa dovrebbe cambiare. Finirà nella tua bozza. Aggiungi altri commenti, poi invia.
4. Se un turno è andato storto, usa **Annulla queste modifiche (Undo these)** o **Ripristina questo file… (Revert this file…)**.
5. Ripeti finché il diff è corretto, poi fai commit.

### 3.5 Restare aggiornati

1. Non fare nulla: l'app controlla silenziosamente 15 secondi dopo l'avvio e poi ogni ora mentre è aperta, e scarica in background una nuova versione (entrambi gli interruttori sono in Impostazioni → **Generali** → **Aggiornamenti**). Per controllare subito, usa **Aiuto → Controlla aggiornamenti…**.
2. Quando il download è pronto, un avviso sopra il piè di pagina della barra laterale dice **Aggiornamento pronto**. Scegli **Riavvia per aggiornare** oppure esci da Freehand DG dopo aver finito il lavoro: l'aggiornamento si installa se il servizio in background può fermarsi in sicurezza. Salva prima bozze e lavoro. Con i download automatici spenti, l'avviso indica **Aggiornamento disponibile** e offre **Scarica**.
3. Dopo l'aggiornamento, **Novità (What's new)** si apre una volta, elencando tutte le versioni con la più recente selezionata. Riaprila quando vuoi da **Aiuto → Novità**.
4. Controlla la versione in **Aiuto → Informazioni su Freehand DG**.

---

## 4. Risoluzione dei problemi

| Problema | Cosa provare |
|---|---|
| SmartScreen avvisa sul programma di installazione | Controlla stato della firma e SHA-256 della release. Fermati se non corrispondono o se la tua organizzazione blocca l'installer. |
| «Git for Windows' bash.exe was not installed» | Installa Git for Windows oppure imposta `FREEHAND_BASH` sul percorso completo del suo `bash.exe` |
| Un nuovo strumento installato con winget non viene trovato | Riavvia Freehand DG affinché rilevi il nuovo PATH |
| Un server MCP è stato aggiunto ma non risponde | Controlla le sue impostazioni nel passaggio di revisione e verifica che Node.js, uv o Docker sia installato. Rimuovilo in Impostazioni → **Server MCP** e aggiungilo di nuovo |
| Il server MCP GitHub non si attiva | Accedi prima in Impostazioni → **GitHub**. Se un altro server si chiama `github`, rimuovilo |
| Freehand DG si apre ingrandito o a schermo intero e non lo desideri | Disattiva Impostazioni → **Generali** → **Avvio**. `F11` esce dallo schermo intero e ripristinare la finestra la riporta alle dimensioni precedenti |
| La finestra Novità ricompare, oppure vuoi riaprirla | Compare una volta dopo un aggiornamento, o di nuovo se hai spuntato **Mostra di nuovo al prossimo avvio** prima di chiuderla. Aprila in qualsiasi momento da **Aiuto → Novità** |
| La finestra è scomparsa quando l'hai chiusa | È nella barra di sistema (attivo per impostazione predefinita). Fai clic sull'icona nella barra di sistema oppure disattiva Impostazioni → **Generali** → **Riduci a icona nella barra di sistema alla chiusura** |
| Il modello ha modificato file che non volevi | Usa **Annulla queste modifiche (Undo these)**, **Ripristina questo file… (Revert this file…)** oppure riavvolgi a prima di uno dei tuoi messaggi |

---

*Build community Windows mantenuta da ADADP AI. Non affiliata a Microsoft.*
