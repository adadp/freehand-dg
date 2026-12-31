# Registro delle modifiche

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

Modifiche nella build Windows non ufficiale. Le modifiche proprie del progetto upstream sono nel [changelog di FreeHand](https://github.com/microsoft/FreeHand/blob/main/CHANGELOG.md). Le versioni seguono lo schema `<upstream>-win.<n>` (vedi il README).

## [0.2.2-win.4] - 2027-01-01

- Aggiunti arabo e hindi: interfaccia desktop, manuali, cronologia delle versioni, accessibilità e grafica di benvenuto supportano ora 20 lingue.
- Riprogettato Prova Delivery Guard con schede di esempio riconoscibili, spaziatura migliore, focus da tastiera e stile coerente con il tema. I comandi nativi non utilizzabili durante una finestra modale vengono disattivati e ripristinati alla chiusura.
- La finestra Informazioni presenta Freehand DG come edizione Windows indipendente mantenuta da ADADP AI LTD, mantenendo l’attribuzione e la dichiarazione di non affiliazione a Microsoft.

## [0.2.2-win.3] - 2026-12-31

- Le ricevute di Delivery Guard più chiare separano il risultato, la provenienza esatta della decisione locale e l’attuale possibilità di approvare. I dettagli tecnici restano disponibili e le letture passive dello stato vengono registrate senza affollare la conversazione.
- Conserva la revisione esatta selezionata e i campi del modulo dopo gli errori. Le evidenze si aggiornano al ritorno del focus e ai cambiamenti rilevati, mostrano quando sono state controllate l’ultima volta e disabilitano l’approvazione quando l’attualità è sconosciuta. Le protezioni esistenti per il rifiuto dell’approvazione collegata e il ripristino restano invariate.
- Git ed Evidence condividono un unico spazio laterale visibile. Rivedi le mie modifiche apre il percorso esistente di revisione esplicita dei diff. Un avviso non bloccante di Commit presenta fatti registrati e copertura non verificata; non esegue una nuova scansione nella conferma, non dimostra la copertura dei singoli segmenti del diff né impone regole di consegna.
- Aggiunge simulazioni guidate opzionali e chiaramente identificate di codice modificato e aspettative di test modificate, senza chiamate al modello, modifiche al progetto o decisioni salvate. Restano supportati tutte le diciotto lingue, quattro temi e i comandi locali di evidenza esistenti.
- Annulla e Riavvolgi con ripristino dei file ora rifiutano l’intera operazione quando occorre ripristinare un file la cui eliminazione era stata registrata, ma un file sostitutivo è escluso dalle regole attuali delle istantanee. Il sostituto, gli altri file, la conversazione e la cronologia dei punti di controllo restano intatti; spostare l’ostacolo consente il ripristino.

## [0.2.2-win.2] - 2026-12-31

- L’approvazione legata a una revisione ora attende l’acquisizione iniziale delimitata dell’area di lavoro e richiede osservazioni iniziali, finali e al momento della sigillatura complete e coerenti. L’input del modello, l’area di lavoro osservata e l’ambito sigillato restano distinti; evidenze mancanti o modificate causano il rifiuto dell’approvazione.
- Le decisioni locali vincolano il sigillo esatto, la revisione, l’impronta delle evidenze, l’ora UTC, l’origine dell’azione locale e i record consultivi. L’identità dell’operatore non viene autenticata in modo indipendente. Prendere atto di una segnalazione non equivale né a risolverla né ad approvare.
- Aggiunge CheckWash 0.13.2 nativo facoltativo per un intervallo Git pulito, già sottoposto a commit ed esplicitamente selezionato, e un adattatore/import OffScript indipendente dall’attività. I risultati rimangono consultivi e locali; i controlli incompleti bloccano l’approvazione e il silenzio non dimostra che l’obiettivo sia stato esaminato.
- Il programma di aggiornamento Windows associa le note di rilascio alla versione di destinazione effettiva, visualizza l’intero contenuto nella lingua pertinente e i dettagli condivisi come testo inerte e leggibile, distinguendo chiaramente le versioni installata e scaricata. Le protezioni esistenti di firma, Undo e coesistenza rimangono invariate.

## [0.2.2-win.1] - 2026-12-30

- Passaggio a Microsoft FreeHand 0.2.2 Preview, con risultati degli strumenti salvati, connessioni e accesso migliorati, miglioramenti del terminale e correzioni di sicurezza upstream. Restano invariati il profilo e l’identità indipendenti di DG e il comportamento facoltativo di Delivery Guard.
- Aggiunge cinese tradizionale, indonesiano, turco, ucraino e vietnamita. Interfaccia, controlli Windows nativi, manuali, cronologia delle versioni, accessibilità e scritte di benvenuto a mano supportano diciotto lingue, tra cui ebraico e olandese.
- Le istantanee saltano i download parziali comuni e i singoli file oltre 10 MiB. Il budget del contenuto modificato è di 100 MiB per turno; spazio insufficiente può impedire un punto di ripristino. Cronologia limitata a 100 punti per sessione e scadenza dopo 30 giorni senza un nuovo limite registrato.
- DG mantiene l’ammissione tramite handle di file verificati, la protezione dei percorsi ignorati e dalla divulgazione, i controlli storici e il ripristino dal contenuto preparato. Un punto scartato o scaduto non è un punto consumato con successo; una copertura insufficiente impone il rifiuto prima di modificare file o cronologia della conversazione.
- Il riavvolgimento della sola conversazione non attende la scansione dei file. L’uscita completa esplicita salva le bozze e arresta un servizio inattivo; attività o terminali in corso la impediscono. Restano l’area di notifica DG, l’aggiornamento e l’identità d’installazione separata.
- Integrità delle approvazioni Delivery Guard, associazione alla revisione, affidabilità al primo tentativo, presa d’atto degli avvisi e integrazioni sperimentali restano attività separate; questa versione non dichiara di risolverle.

## [0.2.1-win.1] - 2026-12-30

- Basato su Microsoft FreeHand 0.2.1 Preview. Freehand DG mantiene la propria cartella dati Windows separata, i menu nativi, il canale di aggiornamento, nove lingue e i limiti esistenti di Delivery Guard.
- Aggiunge coreano, portoghese brasiliano, polacco e neerlandese alle nove lingue esistenti. Interfaccia, menu e finestre di dialogo nativi di Windows, etichette di accessibilità, manuali, cronologia delle versioni e slogan di benvenuto scritti a mano supportano ora tredici lingue. Il selettore mostra sempre il nome della lingua nella lingua stessa, seguito dal nome inglese.
- Annulla e il riavvolgimento con ripristino dei file proteggono i file ignorati preesistenti quando cambiano le regole di esclusione Git o il ramo. La vista Modifiche predefinita non ne espone il contenuto. I checkpoint storici con prove insufficienti preservano i file ambigui o rifiutano il ripristino; se manca la fine del turno, il ripristino viene rifiutato. Esegui un backup e verifica le modifiche proposte prima di ripristinare.
- Se mancano checkpoint necessari o contenuti salvati, il ripristino dei file viene rifiutato prima di modificare file o cronologia della conversazione. I checkpoint possono dipendere da oggetti Git del progetto che possono scomparire durante la pulizia del repository; non sostituiscono un backup.
- Una cattura dell'area di lavoro che rileva uno stato Git o un inventario incoerente resta non verificata. Le prove di revisione incomplete, obsolete o divergenti non possono essere approvate. Questa versione di sicurezza non promette migliori tassi di approvazione al primo tentativo né un'identità dell'operatore autenticata in modo indipendente.
- Su Windows l’attesa del checkpoint è limitata a dieci secondi. I checkpoint completati e legittimamente consumati da un ripristino riuscito non impediscono più un successivo annullamento valido. Se non è possibile finalizzare la cronologia di ripristino, ulteriori ripristini di file vengono rifiutati; i file o la cronologia della conversazione potrebbero essere già cambiati. Controlla l’area di lavoro e la cronologia prima di ulteriori annullamenti; non ripetere il ripristino.
- Un push normalmente punta al nome del ramo corrente sul remoto selezionato, anche se il ramo segue un ramo con un nome diverso. Le impostazioni esplicite upstream o tracking sono rispettate. Le conferme di push e pull request mostrano la destinazione precisa del push, mentre Pull mostra il ramo seguito.

## [0.2.0-win.2] - 2026-12-28

- Aggiunge francese, tedesco, italiano, giapponese, russo e spagnolo oltre a inglese, ebraico e cinese semplificato. Scegli la lingua in Impostazioni → Aspetto. L’ebraico mantiene il layout da destra a sinistra; le altre lingue usano quello da sinistra a destra. Il selettore della lingua mostra sempre il nome nativo di ogni lingua seguito dal nome inglese, indipendentemente dalla lingua attiva.
- Localizza l’interfaccia, i menu di Windows, l’area di notifica, le finestre di dialogo, gli aggiornamenti e i messaggi di Delivery Guard in tutte e nove le lingue, compresi i messaggi dinamici con conteggi e nomi di file. Comandi letterali, dati del progetto, identificatori e impronte delle prove restano invariati; la scelta della lingua non cambia il modello selezionato né autorizza attività.
- Lo slogan di benvenuto usa illustrazioni SVG in stile manoscritto o calligrafico adatte a ciascuna scrittura, con il testo del sito, in tutte e nove le lingue e i quattro temi. Le illustrazioni sono incluse localmente e non richiedono l’installazione o il caricamento remoto di font.
- Sono inclusi manuali completi e la cronologia delle versioni in Novità in tutte e nove le lingue. Aiuto → Manuale di Freehand DG (F1) apre la guida nella lingua selezionata; se manca, l’app indica esplicitamente che mostra la versione inglese. I changelog Markdown localizzati completano il changelog inglese di riferimento.
- Rimane basato su Microsoft FreeHand v0.2.0 Preview. È richiesto Git for Windows; la cartella dati indipendente di Freehand DG (%USERPROFILE%\.freehand-dg), l’identità dell’applicazione, il sistema di aggiornamento di produzione e le regole di Delivery Guard 0.3.0 restano invariati. Delivery Guard è facoltativo e disattivato per impostazione predefinita. Il programma di installazione resta senza firma finché Azure Artifact Signing non sarà convalidato e operativo.
- Le nuove installazioni per utente usano %LOCALAPPDATA%\Programs\freehand-dg, separato da Microsoft FreeHand. Setup conserva i percorsi di aggiornamento DG dedicati validi, rifiuta destinazioni occupate o miste e processi DG attivi, e può sostituire la registrazione win.1 mancante verificata senza eliminare i profili dati.
- La F del Ribbon con scudo è ingrandita per corrispondere all'altezza della F originale di FreeHand nella barra laterale, nel benvenuto e nell'animazione di avvio, mantenendo fluida la transizione.
- Rafforza l’attribuzione ad ADADP AI LTD per i contributi originali a Delivery Guard, ai miglioramenti Windows, alla localizzazione e alla documentazione. Le distribuzioni sorgente e installate conservano gli avvisi MIT di Microsoft e ADADP; il credito visibile consigliato è volontario. I termini della licenza MIT e i diritti di terzi restano invariati.

## [0.2.0-win.1] - 2026-12-27

Basato su [Microsoft FreeHand v0.2.0 Preview](https://github.com/microsoft/FreeHand/blob/v0.2.0/CHANGELOG.md).

- Importante per gli aggiornamenti: Freehand DG 0.2.0-win.1 utilizza `%USERPROFILE%\.freehand-dg`, separato da `%USERPROFILE%\.freehand` di Microsoft FreeHand. L'aggiornamento da versioni DG precedenti avvia un nuovo profilo dati, a meno che la nuova directory home non esista già. Le vecchie conversazioni, le bozze, le skill, le impostazioni e i dati di accesso non vengono spostati né eliminati. Solo la lingua e il tema desktop salvati vengono riportati in una home DG predefinita assente; le impostazioni esistenti della nuova home e i profili con override esplicito non vengono sovrascritti. Un elenco conversazioni vuoto non indica una perdita di dati. Conserva la cartella precedente e il backup. Un `FREEHAND_HOME` esplicito sostituisce il valore predefinito; non far puntare le due edizioni alla stessa cartella dati. Prima di aggiornare, esporta separatamente le conversazioni HTML e i report di evidenza sigillati come riferimento e fai il backup del vecchio profilo. Non esiste un'importazione automatica. Consulta il manuale per le indicazioni di rollback sicuro.
- Ribasato su Microsoft FreeHand v0.2.0 Preview. Mantiene l'identità desktop indipendente di DG, il sistema di aggiornamento, l'interfaccia inglese/ebraico e i quattro temi. Git for Windows resta obbligatorio; il terminale utilizza il ConPTY nativo di upstream al posto di pywinpty.
- Delivery Guard 0.3.0 resta opzionale e disattivato per impostazione predefinita, con Review delimitato, Work/Verify inline deterministici ed evidenze locali. Persistent reasoning non è supportato per il Review delimitato. Il rinnovo a pagamento della cache Anthropic resta disattivato per impostazione predefinita ed è escluso da Delivery Guard.
- Allinea il rilevamento delle conversazioni su Windows, le viste Changes e Undo dell'area di lavoro, Git, gli allegati, la prontezza della pagina di benvenuto, la localizzazione, gli helper desktop e le modifiche di sicurezza di upstream. Corregge due asserzioni sempre vere nei test sulle evidenze. La grafica di benvenuto in ebraico utilizza Gveret Levin con AI nell'ordine da sinistra a destra.
- Non firmato finché Azure Artifact Signing non sarà convalidato e operativo. OffScript resta un progetto pilota separato; una localizzazione più ampia è un filone di lavoro distinto.

## [0.1.6-win.4] - 2026-12-24

Basato su Microsoft FreeHand v0.1.6.

- La pagina di benvenuto di una nuova conversazione mostra lo slogan su due righe «Give your AI agents a free hand.» / «Keep the final say.» nel lettering sfumato esistente. In ebraico mostra «תנו לסוכני ה־AI שלכם יד חופשית.» / «המילה האחרונה היא שלכם.», e il cambio di lingua cambia il lettering.
- Il file di installazione di Windows è ora `Freehand-DG-Windows-<version>-x64-Setup.exe`, con il relativo `.blockmap`. Il sistema di aggiornamento di 0.1.6-win.3 accetta sia questo nome sia il precedente `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`. Aggiornamento a 0.1.6-win.4: 0.1.6-win.3 si aggiorna automaticamente a 0.1.6-win.4. Le versioni 0.1.6-win.2 e precedenti non possono aggiornarsi automaticamente dopo la rinomina del file Setup: esegui manualmente `Freehand-DG-Windows-0.1.6-win.4-x64-Setup.exe` (l'aggiornamento sul posto conserva la cartella di installazione e le impostazioni esistenti), oppure aggiorna prima a 0.1.6-win.3 e poi lascia che si aggiorni automaticamente. La build Windows testa entrambi gli aggiornamenti manuali sul posto, da 0.1.6-win.3 a 0.1.6-win.4 e da 0.1.6-win.2 a 0.1.6-win.4, con una bozza e preferenze desktop preparate prima di Setup e verificate dopo. Identificatore dell'applicazione, cartelle del profilo, nomi dell'eseguibile e del programma di disinstallazione, cartella di installazione ed editore (Publisher) restano invariati.
- Delivery Guard aggiunge comandi opzionali per le evidenze locali invocati esplicitamente (`/adadp-delivery-guard DG/1 evidence=...`). Sono locali e deterministici, non chiamano mai un modello e lasciano l'accettazione su HOLD.
- `evidence=seal` registra le impronte SHA-256 del requisito, della revisione esaminata (commit Git, modifiche dell'albero di lavoro e file elencati), dell'ambito e delle esclusioni. Con `"review": "<run>"` si lega a una ricevuta di review di Delivery Guard e registra l'ID di tale ricevuta, l'input esatto della review e l'esito della review dell'host (evidenza di review vincolata). Senza una ricevuta di review si tratta di una cattura di stato autonoma e il suo esito dell'host è `CAPTURED`, mai `FINISHED`. L'esito dell'host e la decisione umana sono registrati separatamente; `evidence=approve` registra la tua decisione e rifiuta di approvare evidenze obsolete.
- `evidence=status` e le ricevute di evidenza successive contrassegnano le evidenze come obsolete quando il commit, le modifiche dell'albero di lavoro, un file esaminato o il requisito differiscono da quanto sigillato.
- `evidence=export` scrive un **report locale pronto per PR** (Markdown) vincolato al commit sigillato, etichettato per una pull request quando ne fornisci il numero. Non è un'integrazione GitHub PR Artifacts: nulla viene caricato o scritto su GitHub. L'oscuramento di segreti e percorsi locali è best-effort, quindi visualizza l'anteprima del report (`{"preview": true}`, oppure **Export...** nel pannello) e controllalo prima di condividerlo.
- `evidence=checkwash` esegue le **verifiche locali sull'integrità dei test (sperimentale)** opzionali: test saltati, asserzioni tautologiche o sempre vere, asserzioni rimosse o indebolite, valori attesi modificati nelle asserzioni (ad esempio `0042` cambiato in `42`) e test senza asserzioni. I risultati sono `NO_FINDINGS`, `FINDINGS`, `NOT_RUN` o `INCOMPLETE`; zero riscontri non dimostra che i test siano corretti e la reale integrazione CheckWash non è ancora stata valutata.
- `evidence=offscript` allega un record OffScript opzionale fornito dall'operatore con il suo SHA-256, il vincolo al commit e il risultato superato/fallito, e lo contrassegna come obsoleto quando appartiene a un altro commit. È un record opzionale fornito dall'operatore; la provenienza non è verificata in modo indipendente. OffScript stesso non viene eseguito; un adattatore è rinviato a win.5. Non viene incluso alcun corpus esterno.
- L'host osserva lo stato dell'area di lavoro (Git `HEAD`, digest delle modifiche dell'albero di lavoro e digest dei file del progetto) attorno all'inizio di una review di Delivery Guard e nuovamente alla sua fine. Queste catture vengono eseguite in background, al di fuori della scadenza di Delivery Guard: non ritardano mai l'attivazione del timer, l'annullamento della review o la visualizzazione della ricevuta di timeout. Rappresentano lo stato dell'area di lavoro osservato dall'host, mantenuto separato dal testo effettivamente esaminato (l'input esatto della review inviato al modello, registrato sulla ricevuta di review). Quando `evidence=seal` si lega a tale ricevuta, confronta lo stato del progetto al momento del sigillo con quell'istantanea presa al momento della review. Se il progetto è cambiato tra la review e il sigillo (ad esempio è stata esaminata la revisione A e il file è stato modificato in B prima del sigillo), il sigillo viene contrassegnato come **divergente dalla review (diverged from the review)**: resta obsoleto, non viene mostrato come aggiornato per quella review e non può essere approvato come review completata della stessa. Se lo stato dell'area di lavoro osservato dall'host all'inizio o alla fine della review manca, non è disponibile o non era terminato quando l'evidenza viene sigillata, il vincolo non è verificato e l'evidenza è incompleta. Una cattura di inizio review conta come stato al momento della review solo se è terminata prima che la review venisse inviata al modello: l'host registra la tempistica della cattura rispetto all'invio e al completamento, e una cattura terminata più tardi (ad esempio dopo che la review era già terminata) è un'osservazione ritardata, mai uno stato verificato al momento della review, quindi il vincolo non è verificato e l'approvazione come review completata di quella revisione viene rifiutata. Il testo esatto inviato rimane vincolato in modo indipendente. Il pannello e il report separano il **testo effettivamente esaminato** (inviato al modello), lo **stato dell'area di lavoro osservato dall'host** attorno alla review e lo **stato del progetto al momento del sigillo** (catturato successivamente, quando l'evidenza è stata sigillata).
- Politica di approvazione (fail closed): l'approvazione è rifiutata finché il sigillo è obsoleto, divergente dalla propria review o incompleto, e finché l'ultima verifica consultiva registrata (le verifiche locali sull'integrità dei test) è incompleta, finché tale verifica non viene rieseguita senza risultare incompleta. Una verifica consultiva mai eseguita non blocca l'approvazione. Una verifica consultiva incompleta resta contrassegnata come incompleta anche tra gli aggiornamenti di stato. L'approvazione è sempre una decisione umana.
- Il salvataggio di un report richiede `expected_digest`, lo SHA-256 del report visualizzato in anteprima. Se le evidenze sono cambiate dall'anteprima, il salvataggio viene rifiutato, non viene scritto nulla e il report deve essere visualizzato nuovamente in anteprima; il file salvato corrisponde esattamente ai byte dell'anteprima.
- **View evidence** su una ricevuta apre il sigillo di quella ricevuta; su una ricevuta di review apre il sigillo più recente vincolato a quella review. Ogni richiesta e conferma nel pannello è legata alla propria conversazione e al sigillo o alla review selezionati, così una risposta ritardata o una conferma dopo il cambio di conversazione, sigillo o review non mostra né modifica mai le evidenze di un'altra conversazione o selezione. Su una ricevuta di review che non ha ancora un sigillo, **View evidence** mostra **No seal for this review** e preseleziona quella review nel modulo del sigillo, invece di mostrare un sigillo successivo non correlato. Prima del primo sigillo, il pannello elenca le ricevute di review a cui un primo sigillo può legarsi.
- Le evidenze adottano la politica fail closed: una lettura Git fallita, o un file di test mancante, illeggibile o non UTF-8, viene registrato come **incompleto (incomplete)** anziché come diff vuoto o file saltato, e le evidenze incomplete non possono essere approvate. L'obsolescenza di un risultato di integrità dei test confronta sia il digest registrato dell'albero di lavoro sia il commit.
- Un pannello richiudibile **Delivery evidence** si apre dal pulsante **Evidence** nell'intestazione della conversazione o da **View evidence** su una ricevuta di Delivery Guard. Mantiene visibile la conversazione accanto, in inglese ed ebraico e in tutti e quattro i temi. Mostra se le evidenze sono aggiornate, obsolete o incomplete, mostra l'esito dell'host separatamente dalla tua decisione (in attesa, approvato o rifiutato), raccoglie impronte e dettagli dell'ambito sotto **Fingerprints & scope details**, e offre le verifiche consultive, **Check current state**, **New seal...**, **Record approval...**, **Reject...** ed **Export...**. La chat ordinaria e i comandi di evidenza digitati funzionano come prima; l'approvazione è sempre una decisione umana.

## [0.1.6-win.3] - 2026-12-24

Basato su Microsoft FreeHand v0.1.6.

- Setup mostra ora la grafica Ribbon di Freehand DG: le pagine di benvenuto e completamento usano una barra laterale Freehand DG, le altre pagine della procedura guidata usano un'intestazione Freehand DG e i programmi Setup e di disinstallazione usano l'icona Ribbon. Titoli della procedura guidata, pagine e nome visualizzato dell'installazione indicano Freehand DG.
- Una nuova installazione per singolo utente usa ora per impostazione predefinita `%LOCALAPPDATA%\Programs\Adadp\Freehand-DG`. Un'installazione esistente mantiene la propria cartella registrata (ad esempio `%LOCALAPPDATA%\Programs\Freehand (Unofficial Windows)` da 0.1.6-win.2) e si aggiorna sul posto.
- Identificatore dell'applicazione, cartelle del profilo, nome dell'eseguibile, nome del file di disinstallazione, nome del file Setup e feed degli aggiornamenti restano invariati, così un'installazione esistente conserva dati e collegamenti.
- Il sistema di aggiornamento accetta l'installer sia con il nome pubblicato `Freehand-Unofficial-Windows-<version>-x64-Setup.exe` sia con `Freehand-DG-Windows-<version>-x64-Setup.exe`, e rifiuta qualsiasi altro nome di file. Questa versione pubblica ancora il nome precedente.
- Delivery Guard Review accetta un accesso ChatGPT salvato e rinnovabile nella propria anteprima offline, in linea con Impostazioni. Un Send esplicito rinnova un token di accesso scaduto o mancante; se il rinnovo non riesce, la review si arresta con HOLD e chiede di riprovare o accedere nuovamente.
- Una review mantiene la connessione e l'account mostrati nella propria anteprima. Disconnettersi, cambiare account o modificare le impostazioni di connessione tra l'anteprima e Send arresta la review con HOLD invece di ripiegare su altre credenziali.
- Le modifiche di accesso ChatGPT e i rinnovi dei token dalla chat ordinaria e da Delivery Guard sono serializzati, così un rinnovo non ripristina mai un account disconnesso e non spende mai due volte lo stesso refresh token.
- Il programma di installazione Windows resta non firmato finché Microsoft Azure Artifact Signing non sarà convalidato e verificato.

## [0.1.6-win.2] - 2026-12-22

Basato su Microsoft FreeHand v0.1.6. Freehand DG è l'edizione Windows mantenuta in modo indipendente.

- Il repository e il sistema di aggiornamento in produzione si spostano su `adadp/freehand-dg`. Identità di installazione, percorsi del profilo e denominazione del file Setup restano invariati per gli aggiornamenti.
- Le nuove installazioni offrono un'azione opzionale e deselezionata per impostazione predefinita di configurazione di Git for Windows. Git e Git Bash sono obbligatori; gli aggiornamenti e le installazioni silenziose non avviano mai download di Git.
- I manuali in inglese ed ebraico illustrano le scelte consigliate durante Git Setup.
- Ripristina il lettering originale di Microsoft FreeHand e l'animazione del tratto di penna, con una transizione verso la grafica Ribbon e il marchio verbale Freehand DG.
- Digitare il comando slash di Delivery Guard apre la guida del comando senza inviare nulla; una nuova conversazione può essere rinominata e salvata prima dell'invio.
- Lo scudo di Delivery Guard si apre sul Probe senza inferenza. Il compositore mostra il percorso effettivo e un'anteprima esplicita di ciò che verrà inviato.
- Ricevute strutturate dell'host e un'azione esplicita Review selected diff distinguono le evidenze locali dall'output del modello.
- Git mantiene i file selezionati tra un aggiornamento e l'altro; le Changes dei checkpoint sono distinte dalle modifiche Git, inclusi gli stati non disponibile e vuoto.
- Etichette più chiare per copia e spostamento, mantenendo la stessa semantica per progetti e file.
- Freehand DG adotta una nuova icona Ribbon e una nuova identità visiva, mantiene l'identità di installazione esistente e migra i collegamenti gestiti idonei senza sovrascrivere quelli non correlati.

## [0.1.6-win.1] - 2026-12-20

Basato su [Microsoft FreeHand v0.1.6](https://github.com/microsoft/FreeHand/releases/tag/v0.1.6). Questo è il porting Windows non ufficiale; non è stata pubblicata una versione v0.1.5-win.9 separata.

- Mantiene l'irrobustimento di upstream v0.1.6 su credenziali, reindirizzamenti, Git e dipendenze, preservando al contempo l'isolamento degli snapshot su Windows.
- Delivery Guard 0.3.0 resta disattivato per impostazione predefinita, con Probe esplicito, Review delimitato e Work e Verify inline deterministici.
- Il rinnovo a pagamento della cache Anthropic è disattivato per impostazione predefinita su Windows. Le sessioni ordinarie possono attivarlo tramite configurazione; i turni protetti non lo usano mai.
- Changes, il ripristino del singolo file (Revert) e Undo preservano la conversazione attiva e distinguono gli errori di aggiornamento da un elenco vuoto.
- La prontezza delle connessioni e l'aggiornamento in background preservano la navigazione di progetto in sospeso; Aspetto (Appearance) si aggiorna passando tra inglese ed ebraico.
- Include i menu contestuali di Windows, barre di scorrimento sottili uniformi e le guide aggiornate in inglese ed ebraico.

### Risolto
- **Aggiornamento software.** Il riquadro delle note di rilascio usa la barra di scorrimento sottile condivisa, staccata dal bordo arrotondato della scheda, e mantiene la posizione di scorrimento durante il download.
- Lo scudo Delivery Guard accanto ad Attach apre un pannello con esempi, limiti e le azioni Copy o Insert sicure per la bozza. Non invia mai alcun messaggio.
- Corretto il posizionamento delle ricevute Guard nelle pagine della cronologia e i controlli speculari di immagini e Git in ebraico.
- Open working folder mostra la cartella di lavoro della conversazione corrente in Esplora file di Windows.
- Le conversazioni che rinomini o fissi vengono conservate nella cronologia e possono essere trovate anche senza inviare un messaggio. Questo vale anche per i nomi già salvati.
- Git Changes visualizza inline il testo dei file non tracciati e mantiene la selezione più recente di file e diff.
- Save a Copy, Copy di progetto e Move confermato accettano percorsi assoluti di unità Windows, inclusi spazi e caratteri ebraici.

## [0.1.5-win.8] - 2026-12-15

Ancora basato su FreeHand v0.1.5. Questa versione corregge lo stile e il layout delle barre di scorrimento.

### Risolto
- **Barre di scorrimento.** Le barre di scorrimento sottili e senza pulsanti freccia vengono ora renderizzate in tutta l'app e nelle sue finestre, non solo in Impostazioni. I temi a contrasto di Windows mantengono le barre di scorrimento native.
- **Novità (What's new).** La barra di scorrimento dei dettagli è posizionata lungo il bordo della finestra, con più spazio tra l'elenco delle versioni e la relativa barra di scorrimento.

## [0.1.5-win.7] - 2026-12-15

Ancora basato su FreeHand v0.1.5. Un piccolo rilascio di allineamento: il repository ora risiede nell'organizzazione `adadp`, la finestra Novità aperta da un aggiornamento è quella completa e le barre di scorrimento hanno lo stesso aspetto ovunque.

### Modificato
- **Nuova sede.** Il repository si è spostato da `saharben/freehand-windows` a [`adadp/freehand-windows`](https://github.com/adadp/freehand-windows). Il README, i manuali, Informazioni, l'avviso del programma di installazione e l'indirizzo di aggiornamento puntano lì; le copie già installate continuano a trovare gli aggiornamenti perché GitHub reindirizza il vecchio indirizzo e l'ID dell'app (`io.github.saharben.freehand-windows`) è rimasto intenzionalmente invariato, così Windows continua a riconoscere l'aggiornamento come la stessa app.
- **Novità dopo un aggiornamento.** Ora è la stessa finestra di **Aiuto → Novità**: ogni versione elencata a sinistra, la più recente selezionata, lo stesso aspetto. Prima mostrava solo le versioni successive alla tua vecchia versione e senza elenco.
- **Barre di scorrimento.** Ogni barra di scorrimento dell'app e delle sue finestre (Novità, il manuale, Informazioni, la finestra di aggiornamento) ha ora lo stile sottile e discreto della navigazione delle Impostazioni, senza pulsanti freccia, in ogni tema.
- Test: i test delle finestre Informazioni, manuale, aggiornamenti, lingua e Novità seguono il nuovo proprietario e la finestra unificata.

## [0.1.5-win.6] - 2026-12-12

Ancora basato su FreeHand v0.1.5. Un rilascio di irrobustimento della sicurezza: rende più rigorosi i punti in cui Freehand gestisce input non attendibili e corregge la documentazione su sicurezza e aggiornamenti. Non aggiunge funzionalità.

### Sicurezza
- **Server MCP (remoti).** Un server MCP remoto non può più inviare le tue credenziali altrove. Il suo indirizzo per i messaggi e qualsiasi reindirizzamento devono restare sull'origine (schema, host e porta) che hai configurato, gli indirizzi con nomi utente o password incorporati vengono rifiutati e una connessione che trasporta credenziali deve usare HTTPS (HTTP semplice è accettato solo per un indirizzo locale come `localhost`). Ciò vale sia per il trasporto HTTP in streaming (streamable HTTP) sia per il vecchio trasporto SSE. I messaggi di errore e il log di installazione non ripetono più indirizzi, intestazioni o valori segreti.
- **L'aggiunta di un server MCP chiede una volta e fa sul serio.** Ciò che viene installato è esattamente quanto mostrato nella conferma: se i dettagli cambiano dopo che li hai esaminati, l'installazione viene rifiutata e devi riesaminarli. La voce del registro utilizzata è la versione che è stata mostrata.
- **Archivi di skill.** L'importazione di una skill è più rigorosa: nomi trattati in modo speciale da Windows (nomi di dispositivi riservati, punti o spazi finali, flussi di dati alternativi, nomi brevi `~1`, `.git`), voci che differiscono solo per maiuscole/minuscole o forma Unicode, conflitti di nome tra file e cartelle, collegamenti e voci speciali, e una cartella di skill installata che sia un collegamento o un reparse point vengono tutti rifiutati prima di qualsiasi estrazione. Un'anteprima scade e, se la sostituzione di una skill installata fallisce, viene conservata la skill originale.
- **Segreti di Windows.** I segreti restano in Gestione credenziali di Windows. L'archiviazione su file in testo semplice su Windows funziona ora solo quando un test la richiede esplicitamente (`FREEHAND_SECRET_STORE=file` insieme a `FREEHAND_TEST_FILE_SECRETS=1`); altrimenti Freehand lo segnala, spiega come passare all'altra modalità e non modifica né elimina mai un file `secrets.json` esistente.
- **Aggiornamenti.** I metadati dell'aggiornamento devono descrivere esattamente un programma di installazione con il nome atteso, dimensione valida e SHA-512; qualsiasi altro caso non viene proposto. Se un controllo successivo fallisce, un aggiornamento proposto in precedenza non è più scaricabile dai dati non verificati.

### Modificato
- **Controlli di rilascio.** La build rifiuta un `latest.yml` o `SHA256SUMS.txt` che non corrisponda esattamente a ciò che pubblichiamo, e un rilascio di produzione può essere eseguito solo dal branch predefinito (il watcher quotidiano di upstream continua a funzionare).
- **Documentazione.** Il README, la Guida Freehand (inglese ed ebraico), SECURITY.md, l'avviso di build non ufficiale del programma di installazione e le note di rilascio dichiarano ora chiaramente che i programmi di installazione e gli aggiornamenti non sono firmati (i checksum dimostrano l'integrità, non chi li ha pubblicati), che i comandi dell'agente vengono eseguiti con i privilegi del tuo account senza sandbox, come funzionano gli aggiornamenti automatici e che la segnalazione privata delle vulnerabilità è attiva.
- Test: test su origine, reindirizzamento e credenziali MCP contro server locali, vincolo dell'anteprima e oscuramento MCP, test su archivi e sostituzione di skill, test su metadati e stato del sistema di aggiornamento e `scripts/verify-release.test.js` (ora parte dei test sugli script della build).

## [0.1.5-win.5] - 2026-12-12

Ancora basato su FreeHand v0.1.5. Una piccola modifica nell'app (il controllo degli aggiornamenti ora gira ogni ora) e per il resto un rilascio dietro le quinte sul modo in cui la build Windows viene preparata, verificata e pubblicata.

### Modificato
- **Gli aggiornamenti vengono cercati ogni ora mentre Freehand è aperto** (prima ogni quattro ore), così una nuova versione appare senza riavviare l'app. Il primo controllo silenzioso resta a 15 secondi dall'avvio, e anche il risveglio del computer dalla sospensione avvia un controllo se l'ultimo risale a un'ora prima. I controlli seguono l'interruttore **controlli automatici**, non si sovrappongono mai a un altro controllo o a un download, si fermano definitivamente quando un aggiornamento è stato scaricato ed è in attesa (l'avviso **Riavvia per aggiornare** viene mostrato una sola volta, non ripetutamente), non dicono nulla offline riprovando all'ora successiva e i loro timer non tengono aperta l'app. Un aggiornamento già proposto (con download automatici spenti) resta sullo schermo nei controlli successivi. L'intervallo è una costante in `overlay/desktop/windows/updater.js` (`EVERY_MS`) che i test sostituiscono.
- **Preparazione dei sorgenti.** I file aggiunti dal porting risiedono ora in `overlay/` e un'unica patch di integrazione più piccola modifica i file di upstream. `scripts/prepare-source.js` applica entrambi rigorosamente e rifiuta percorsi di overlay non sicuri prima di copiare qualsiasi file: percorsi esterni al checkout, collegamenti simbolici, `.git` e nomi brevi 8.3 come `GIT~1`, nomi di dispositivi Windows (`CON`, `NUL`, `CONIN$`, `COM¹` e gli altri, anche con spazi prima dell'estensione) e nomi che differiscono da un altro solo per maiuscole/minuscole. A parte il controllo aggiornamenti sopra, il sorgente preparato è identico a quello della build precedente (l'albero di win.4 era `888b1e1b2cf321c2d4785a171c6393a429a54b44` per upstream v0.1.5; quello di questo rilascio è `224c7233e83fccd2e5c8cba729d4aeeca6dc6895`).
- **Controlli prima e durante la build.** Per primo viene eseguito un rapido preflight su Linux (note di rilascio, preparazione dei sorgenti, controlli sintattici, test dei nostri script). La build Windows si interrompe se il proprio clone del tag upstream e il proprio albero preparato non coincidono esattamente con quanto visto dal preflight.
- **Strumenti di build fissati.** L'immagine del runner Windows, Node.js, uv, Python e PyInstaller sono fissati a versioni esatte e le loro versioni vengono stampate nel log.
- **Pubblicazione.** Un rilascio viene creato come bozza, il nome, la dimensione e lo SHA-256 di ogni file caricato vengono confrontati con i file compilati e solo allora viene pubblicato e contrassegnato come Latest. Un'esecuzione fallita riporta ciò che GitHub conferma riguardo al rilascio invece di tirare a indovinare, e un rilascio o tag Git esistente non viene mai sovrascritto.
- **Watcher di upstream.** Un controllo dei rilasci fallito ora interrompe l'esecuzione invece di essere interpretato come «nessun rilascio»; una bozza di rilascio rimasta in sospeso ferma il controllo quotidiano e apre (o aggiorna) una singola issue di tracciamento invece di fallire silenziosamente.
- Test: il controllo orario in `tests/desktop_update_window_windows.js` (timer simulati: intervallo, interruttore, nessuna sovrapposizione, arresto dei controlli dopo il download, errori silenziosi, sospensione), `scripts/prepare-source.test.js`, `source-identity.test.js`, `publish-release.test.js` e `report-draft-issue.test.js` (con un `gh` simulato), oltre a nuovi casi in `next-version.test.js`.

## [0.1.5-win.4] - 2026-12-11

Ancora basato su FreeHand v0.1.5.

### Aggiunto
- **Opzioni di avvio.** **Impostazioni → Generali → Avvio** offre due interruttori, entrambi disattivati per impostazione predefinita e salvati per il prossimo avvio: **Avvia Freehand ingrandito** e **Avvia Freehand a schermo intero**. Non possono applicarsi entrambi: attivandone uno si disattiva l'altro, e se un `state.json` modificato a mano li contiene entrambi, prevale lo schermo intero. La finestra viene comunque creata nascosta nel colore del tema e mostrata una volta disegnata la pagina, già ingrandita o a schermo intero, così nulla lampeggia. F11 esce dallo schermo intero.
- **Finestra Novità (What's new)**, modellata sulla finestra di dialogo Novità di ADADP CAB. Si apre da sola al primo avvio dopo un aggiornamento (un attimo dopo la comparsa della finestra) e da **Aiuto → Novità** (e Impostazioni → Informazioni → Novità). È progettata come Informazioni e la finestra di aggiornamento: con tema, da destra a sinistra in ebraico, senza lampo, senza pulsante Chiudi (Esc e la barra del titolo la chiudono).
  - Per ogni versione successiva a quella da cui provenivi elenca due sezioni: **le modifiche del Freehand originale** (le note di rilascio di microsoft/FreeHand, mostrate con la prima versione basata su ciascuna versione upstream) e **le modifiche di questa build Windows**: aggiunto, modificato, risolto. Dal menu elenca tutte le versioni. Le versioni stanno in una colonna accanto alle note, come in CAB.
  - Le note risiedono in `whatsnew/releases.json` in questo repository, in inglese ed ebraico, copiate nell'app durante la build; `scripts/check-whatsnew.js` fa fallire la build se non corrispondono a questo registro delle modifiche.
  - La casella a piè di pagina **Mostra di nuovo al prossimo avvio** è deselezionata a ogni apertura della finestra, come in CAB. Chiudere la finestra in qualsiasi modo registra che le note di questa versione sono state viste, così compaiono una sola volta; spuntare prima la casella le fa ricomparire al prossimo avvio.
  - Un'installazione priva di registrazione della versione precedente (0.1.5-win.3 non ne salvava alcuna) viene considerata proveniente da 0.1.5-win.3; una nuova installazione non mostra nulla.

### Modificato
- **La posizione della finestra è conservata meglio.** La posizione salvata viene verificata rispetto agli schermi collegati (una finestra lasciata su uno schermo scollegato si apre sullo schermo principale e una dimensione maggiore dello schermo viene ridotta), e ciò che viene ricordato alla chiusura è la posizione da finestra ordinaria, così ripristinare la finestra o uscire dallo schermo intero la riporta dov'era.
- **La Guida Freehand** (inglese ed ebraico) tratta ora le impostazioni, la finestra e l'avviso di aggiornamento, il selettore di modelli, Informazioni, le opzioni di avvio e Novità.
- Test: `tests/desktop_startup_windows.js` e `tests/desktop_whatsnew_windows.js` (le due opzioni e la loro mutua esclusione, la posizione salvata, quando appare Novità e cosa fa la casella, la finestra, le note in entrambe le lingue) e `scripts/check-whatsnew.test.js`. Lo smoke test del programma di installazione acquisisce schermate dei due nuovi interruttori e di Novità in ebraico e inglese, e avvia l'app ingrandita e a schermo intero (con una versione precedente registrata, così Novità si apre da sola).

## [0.1.5-win.3] - 2026-12-11

Ancora basato su FreeHand v0.1.5.

### Aggiunto
- **Aggiornamenti come nelle normali app desktop.** Freehand controlla silenziosamente una nuova versione all'avvio e ogni quattro ore, la scarica in background e poi mostra un piccolo avviso sopra il piè di pagina della barra laterale: **Aggiornamento pronto** con **Riavvia per aggiornare**. L'aggiornamento viene installato (silenziosamente) quando fai clic oppure quando esci da Freehand. Nulla ti interrompe con una finestra di messaggio.
  - **Impostazioni → Generali → Aggiornamenti** ha due interruttori, entrambi attivi per impostazione predefinita e salvati per il prossimo avvio: **Controlla automaticamente gli aggiornamenti** e **Scarica automaticamente gli aggiornamenti in background**. Con i download spenti, l'avviso mostra **Aggiornamento disponibile** e offre **Scarica**.
  - **La finestra di aggiornamento.** **Aiuto → Controlla aggiornamenti…**, **Controlla aggiornamenti…** nella barra di sistema e **Controlla aggiornamenti…** in Impostazioni aprono una finestra progettata come Informazioni, nel tema corrente e in ebraico da destra a sinistra, senza lampo. Mostra controllo, aggiornato, un aggiornamento con versione e note (**Scarica**, **Più tardi**, **Note di rilascio**), avanzamento del download, **Riavvia per aggiornare**, oppure l'errore con **Riprova** e **Apri pagina di download**. Sostituisce le finestre di messaggio di sistema del vecchio flusso, incluso il ripiego «installalo manualmente».
  - L'installer viene eseguito solo quando il servizio locale è inattivo: viene fermato prima (le bozze vengono salvate), perché l'installer deve sostituirlo. Se ci sono attività in corso, **Riavvia per aggiornare** lo segnala e l'aggiornamento viene conservato; uscire poi lo lascia per la volta successiva.
  - I rilasci vengono trovati esattamente come prima (i rilasci GitHub di questo repository, `latest.yml`, lo SHA-512 dell'installer), così le build 0.1.5-win.2 e precedenti ricevono questo rilascio tramite il loro vecchio flusso.
- Test: `tests/desktop_update_window_windows.js` (gli interruttori e i loro valori predefiniti, la pianificazione, ogni stato, installazione al riavvio o all'uscita solo a servizio inattivo, la finestra di aggiornamento e il fatto che una build win.2 trovi questo rilascio). Lo smoke test in ebraico fotografa la finestra di aggiornamento in ogni stato in inglese ed ebraico, l'avviso della pagina e gli interruttori, e verifica che spegnere un interruttore venga salvato in `state.json`.

### Risolto
- **Ebraico: il selettore di modelli non aveva spazio tra l'icona di un modello e il suo nome** (nell'elenco dei modelli e nel chip del compositore). L'icona era intercettata da una regola da sinistra a destra pensata per il codice, quindi il margine cadeva sul lato sbagliato. Ora mantiene lo spazio in entrambe le direzioni; l'inglese resta invariato.

### Modificato
- **Informazioni è più ampia (740 px) e non ha pulsante Chiudi.** Ogni riga entra senza mandare a capo una parola o due (la dichiarazione di esclusione di responsabilità ha una frase per riga), in inglese ed ebraico; la finestra adatta l'altezza al contenuto. `Esc` e il pulsante di chiusura nella barra del titolo la chiudono.
- La dichiarazione in ebraico è stata riformulata affinché i due nomi in caratteri latini non si scontrino più sulla riga.

## [0.1.5-win.2] - 2026-12-11

Ancora basato su FreeHand v0.1.5. Questo rilascio riguarda l'interfaccia.

### Risolto
- **La Guida Freehand non lampeggia più di bianco in modalità scura.** La finestra del manuale si apriva bianca e diventava scura un secondo dopo. Ora si apre nascosta, con il colore di sfondo del tema, riceve tema, tavolozza, lingua e direzione nel proprio indirizzo affinché vengano impostati in `<head>` prima del primo disegno (`desktop/windows/shared/boot.js`), e viene mostrata su `ready-to-show`. La finestra principale e la nuova finestra Informazioni si aprono allo stesso modo, con il colore di sfondo del tema.

### Aggiunto
- **Layout da destra a sinistra in ebraico.** Quando è scelto l'ebraico, l'intera pagina è disposta da destra a sinistra (`<html dir="rtl" lang="he">`) e cambia subito al cambio di lingua, senza ricaricamento. L'inglese resta invariato.
  - I fogli di stile usano proprietà logiche (`margin-inline-start`, `inset-inline-end`, `border-inline-start`, `text-align: start`, …) anziché sinistra e destra, così un solo foglio di stile serve entrambe le direzioni. Un piccolo `rtl.css` gestisce il resto: riflette la barra laterale e le icone direzionali (frecce, indietro, pannello), gli interruttori, le frecce dei menu a discesa e la barra laterale su schermi stretti.
  - Codice, percorsi, terminali, diff, diagrammi Mermaid, tasti e nomi dei modelli restano da sinistra a destra. I messaggi di chat e i campi di input seguono il proprio testo (`unicode-bidi: plaintext`), così una risposta in inglese resta disposta da sinistra a destra.
  - `direction.js` imposta lingua e direzione prima del primo disegno, così la pagina non salta.
- **Ebraico ovunque.** Ogni stringa visibile dell'interfaccia web e della shell desktop ha ora la traduzione in ebraico, comprese le spiegazioni estese. Sono 60 nuove voci di dizionario (altre 8 riviste), 102 modelli in ebraico per messaggi composti da parti (conteggi, nomi, percorsi) e 32 nuove stringhe della shell desktop (finestra Informazioni, errori di aggiornamento, nomi dei suoni). Nomi come Freehand, MCP, GitHub, Git, gh, `SKILL.md` e i nomi dei modelli restano in inglese, e percorsi e nomi dentro una frase ebraica sono isolati per non invertirsi. Nuovo test: `tests/web_hebrew_complete.js` fallisce se una qualsiasi stringa dell'interfaccia o della shell manca di traduzione in ebraico.
- **Due temi: CAB Parchment e Omarchy (Tokyo Night)**, con i colori dell'applicazione ADADP CAB. Si trovano in Impostazioni → **Aspetto** → **Tema** (in ebraico: קלף CAB, Omarchy (לילה בטוקיו)) e colorano la pagina, i menu a discesa e le loro opzioni, Impostazioni, la Guida con i suoi diagrammi Mermaid e Informazioni. Ogni finestra si apre con il colore di sfondo del proprio tema.
- **Informazioni su Freehand è ora una finestra dedicata**, progettata come la Guida invece di una finestra di messaggio nativa: versione, versione e commit upstream, nota sulla build non ufficiale, copyright (ADADP AI LTD) e collegamenti a repository, licenza e avvisi di terze parti. Segue il tema, si apre senza lampo, è in ebraico e da destra a sinistra quando la lingua è l'ebraico e si chiude con `Esc` o **Chiudi**.

### Modificato
- Impostazioni → **Aspetto** → **Tema** è un menu a discesa (Sistema, Chiaro, Scuro, CAB Parchment, Omarchy).
- CI: lo smoke test in ebraico verifica anche che la pagina sia da destra a sinistra con il codice da sinistra a destra, che la Guida si apra scura e che Informazioni si apra in ebraico e si chiuda con Esc e Close, e fotografa Impostazioni, entrambi i nuovi temi e Informazioni in ebraico e inglese. `tests/desktop_themes_windows.js` verifica i temi, le opzioni finestra senza lampo e che non restino proprietà fisiche left/right nei fogli di stile.

## [0.1.5-win.1] - 2026-12-10

### Modificato
- **Basato su FreeHand v0.1.5** (microsoft/FreeHand, pre-release): compattazione del contesto di ultima istanza quando i riepiloghi automatici sono disattivati, rimozione delle sequenze di controllo del terminale da ciò che mostra l'interfaccia terminale, copia con il mouse nel terminale che conserva il testo così com'è scritto, `~/.freehand` (`FREEHAND_HOME`) mantenuto privato (0700), riavvio dei server MCP persistenti dopo un crash con segnalazione degli errori di socket come messaggi, correzione dell'annullamento di una rinomina di sole maiuscole/minuscole e di un file `index.lock` residuo negli snapshot.
- La patch Windows è stata portata su questa versione. Due conflitti, entrambi risolti a mano:
  - `mcp.py`: l'indirizzo del broker TCP di loopback (`tcp:127.0.0.1:<port>:<secret>`) viene mantenuto nella funzione `_sock_call` riscritta da upstream, con il controllo timeout di upstream e il wrapping di timeout ed errori di socket come `McpError`. Avvio nascosto, ricerca di `npx.cmd` e gestione di `${secret:}`/`${gh:token}` restano invariati; il server persistente riavviato utilizza lo stesso avvio nascosto. (Il proxy persistente stesso resta solo POSIX: richiede un socket Unix.)
  - `snapshots.py`: lo shim di blocco (`fcntl` su POSIX, `msvcrt` su Windows) e l'avvio nascosto di `git` vengono mantenuti nei nuovi `_git`/`_locked`, che ora ripuliscono anche un `index.lock` residuo quando il blocco è detenuto.
- `~/.freehand` 0700 (#412): upstream chiama `os.getuid()`, che su Windows non esiste, quindi ogni avvio sarebbe fallito. Su Windows il controllo viene saltato (la cartella è privata tramite la propria ACL).
- Ebraico: la nuova nota di compattazione («Context compacted: … → ~… tokens» e «Context nearly full, compacted as a fallback: …») dispone di modelli in ebraico (e cinese).

## [0.1.4-win.3] - 2026-12-09

### Risolto
- **ACP, tutto il resto.** L'esecuzione dei test ACP di upstream su Windows ha individuato tre bug reali, ora corretti, e quattro assunzioni nei test:
  - Un client che smette di leggere stdout manteneva aperto l'agente: la scrittura bloccante non poteva scadere. Un thread ausiliario esegue ora la scrittura e lo scrittore rinuncia dopo `STALL_S`, come su POSIX, così l'agente termina e nulla resta in attesa di spazio.
  - I controlli sui processi nei test usavano `os.kill(pid, 0)`, che su Windows termina il processo (o fallisce con WinError 87), e il `$$` di Git Bash non è un pid Windows. Usano ora `tests/pidutil.py` e `/proc/$$/winpid`.
  - I test confrontavano `pwd` (un percorso MSYS, `/c/Users/...`) con un percorso Windows; usano ora `pwd -W`. Il test «prompt taken first» importava direttamente `fcntl`; usa ora lo stesso shim di blocco del prodotto. Il broker non ha una cartella socket privata su Windows (ascolta su 127.0.0.1 con un segreto) e il controllo del percorso marcatore usava `/` dove Windows usa `\`.
- La CI esegue `test_acp.py` e `test_acp_mcp.py` di upstream come test obbligatori sul runner Windows.

## [0.1.4-win.2] - 2026-12-09

### Aggiunto
- **ACP su Windows.** `freehand acp` funziona: un thread daemon legge stdin (le pipe Windows non possono essere interrogate con `select()`), le scritture sono bloccanti e il percorso POSIX resta invariato. Il broker MCP di sessione (`acp_mcp.py`) usa una porta di loopback con un segreto per sessione anziché un socket Unix, perché Python su Windows non ha `AF_UNIX`. Il messaggio «non disponibile» di 0.1.4-win.1 è scomparso.
  - Test: `tests/test_windows_acp.py` avvia `freehand acp` attraverso pipe reali senza finestra di console, esegue initialize, una nuova sessione e un prompt; la CI esegue inoltre `scripts/smoke-acp.js` contro `freehand.exe` installato, nonché `test_acp.py` e `test_acp_mcp.py` di upstream a titolo informativo.
- **Ebraico, più completo.**
  - Il menu dell'applicazione (File, Edit, View, Window, Help, con Freehand Manual, Check for Updates… e About Freehand), il menu della barra di sistema, le finestre di dialogo di aggiornamento e ripristino e la finestra Informazioni seguono la lingua della pagina e vengono ricostruiti quando cambia (`desktop/windows/language.js`; la pagina comunica la propria lingua con `freehandDesktop.setLanguage`).
  - Altre 138 stringhe dell'interfaccia che non avevano una voce in ebraico (messaggi, finestre di dialogo Git e progetto, suggerimenti delle impostazioni) e le parole della shell desktop.
  - **Manuale in ebraico:** `docs/FREEHAND-MANUAL.he.md`. Il visualizzatore lo apre quando la lingua è l'ebraico (inglese altrimenti o se il file manca) e lo dispone da destra a sinistra solo nella propria finestra, mantenendo blocchi di codice e diagrammi da sinistra a destra.
  - La finestra Informazioni è tradotta; trattandosi di un dialogo nativo, non è disposta da destra a sinistra.
- Il manuale (inglese ed ebraico) e questo changelog coprono ACP e le aggiunte in ebraico.

## [0.1.4-win.1] - 2026-12-09

### Modificato
- **Basato su FreeHand v0.1.4** (microsoft/FreeHand). Modifiche di upstream: l'interfaccia browser non conserva più il proprio token in un cookie (#289), sessioni ACP (#228), worker MCP avviati dalla CLI inclusa nell'app desktop (#348), migliore matematica in chat, scorrimento tra le immagini nell'anteprima, undo e rewind che conservano le tue modifiche e correzioni sui modelli.
- La patch Windows è stata portata su v0.1.4: il launcher stdio MCP risolve ancora `npx` e si avvia nascosto, `${secret:...}` e `${gh:token}` funzionano ancora negli argomenti, e i worker MCP di sessione (`acp_mcp.py`) si avviano nascosti nel proprio gruppo di processi e vengono terminati con `taskkill /T`.
- `freehand acp` non funzionava su Windows in questa versione (attende sulla pipe stdin con `select()`); lo segnalava e usciva. Risolto in 0.1.4-win.2.
- Il nuovo merge di undo/rewind e le letture dei blob avviano `git` senza finestra di console; il test della console nascosta li ha verificati entrambi.
- Stringhe in ebraico per i nuovi pulsanti dell'anteprima immagini. Il manuale descrive ora la v0.1.4.

## [0.1.3-win.4] - 2026-12-09

### Aggiunto
- **Aiuto → Manuale Freehand** (`F1`) e **Impostazioni → Manuale Freehand** (dopo Informazioni): il manuale, [`docs/FREEHAND-MANUAL.md`](docs/FREEHAND-MANUAL.md), in una finestra dedicata.
  - Funziona offline: marked, DOMPurify e Mermaid sono inclusi (`vendor/manual/`, verificati durante la build rispetto a `SHA256SUMS`, licenze incluse). Nulla viene caricato dalla rete.
  - Sanifica l'HTML, apre i collegamenti web nel browser predefinito, scorre ai collegamenti `#` e all'indice, disegna tabelle, codice e diagrammi Mermaid e segue il tema chiaro o scuro dell'app.
  - La pipeline Markdown segue il visualizzatore di `saharben/adadp-kanban-roadmap` (Copyright (c) 2026 ADADP AI LTD).
- **Ebraico (עברית)** in Impostazioni → Aspetto → Lingua, tramite una tabella con chiavi in inglese (`i18n-he.js`), come quella cinese. Nessun layout da destra a sinistra, e la barra dei menu desktop resta in inglese.
- Test: `tests/desktop_manual_windows.js` (voce di menu, voce Impostazioni, collegamenti, visualizzatore offline e il manuale renderizzato in Electron con tutti i suoi diagrammi) e `tests/web_hebrew.js` (copertura della tabella, nomi lasciati in inglese, cambio lingua). CI: lo smoke test del programma di installazione apre il manuale da Impostazioni.

## [0.1.3-win.3] - 2026-12-09

### Risolto
- **Impostazioni → Skill → Importa… caricava un file .zip come testo.**
  - Causa: Importa… leggeva qualsiasi file scelto con `file.text()` e lo inseriva nell'editor «Scrivi una skill». Il nome veniva ricavato dal nome del file rimuovendo solo `.md`, così un .zip appariva come testo illeggibile `PK…` chiamato `android-kotlin-skill.zip`.
  - Un file .zip, riconosciuto dal nome o dall'inizio `PK`, va ora all'installer delle skill, che mostra l'anteprima prima di installare qualsiasi cosa.
  - Qualsiasi altro file che non sia testo UTF-8 viene rifiutato con un messaggio.
  - Il nome proviene dal front matter di SKILL.md; altrimenti è uno slug del nome file senza estensioni.
  - Il selettore propone solo file Markdown.
- Il testo dello stato vuoto menziona ora **Installa…** per un file .zip o un repository GitHub.

### Aggiunto
- **CI:** lo smoke test del programma di installazione pilota Impostazioni → Skill nell'app installata tramite il protocollo DevTools. Fa clic su **Importa…** e **Installa… → Scegli un .zip…**, risponde al selettore file con `tests/fixtures/android-kotlin-skill.zip` e verifica che la skill venga installata per intero.

## [0.1.3-win.2] - 2026-12-09

### Aggiunto
- **Riduzione a icona nella barra di sistema alla chiusura**, attiva per impostazione predefinita (Impostazioni → Generali):
  - Chiudere la finestra nasconde Freehand in un'icona nell'area di notifica, con il suggerimento «Freehand (Unofficial Windows)».
  - Fai clic sull'icona per mostrare la finestra. Il suo menu include Show Freehand, Check for Updates… e Quit.
  - La prima volta che la finestra viene nascosta, una notifica una tantum segnala che Freehand è ancora in esecuzione nella barra di sistema.
  - Questi continuano a uscire davvero: Quit, File → Quit, Ctrl+Q, l'arresto di Windows e il riavvio con installazione di un aggiornamento.
  - Riavviare Freehand mostra la finestra nascosta.
- **Aiuto → Informazioni su Freehand:**
  - la versione della build e la versione, il tag e il commit di upstream
  - l'avviso sulla build non ufficiale
  - il collegamento al repository
  - la licenza e gli avvisi di terze parti
- **Impostazioni → GitHub:**
  - rileva gh e Git for Windows, con le rispettive versioni, e installa entrambi con winget dopo conferma
  - effettua l'accesso con `gh auth login --web` (viene mostrato il codice monouso e si apre il browser)
  - mostra l'account e offre `gh auth setup-git` e disconnessione
  - un interruttore aggiunge il server MCP di GitHub, il cui token viene ottenuto da `gh auth token` a ogni chiamata e non viene mai salvato da Freehand
- **Impostazioni → Server MCP → Aggiungi da registro / repo:**
  - cerca nel registro ufficiale MCP oppure accetta un URL di repository GitHub (prima una corrispondenza nel registro, altrimenti un'ipotesi dai suoi file)
  - aggiunge server npm (`npx`), PyPI (`uvx`), OCI (`docker`) e remoti (`streamable-http`, `sse`)
  - mostra il comando esatto e ogni impostazione prima che qualcosa venga eseguito
  - salva i segreti in Gestione credenziali di Windows
  - verifica la connessione al server elencandone gli strumenti
  - propone installazioni tramite winget di Node.js, uv e Docker
- **Impostazioni → Skill → Installa…:**
  - installa skill da un repository GitHub, da una cartella al suo interno o da un file .zip
  - mostra l'anteprima delle skill e ne controlla il front matter
  - installa l'intera cartella di ciascuna skill
  - rifiuta archivi con path traversal o collegamenti
- **Riferimenti di configurazione MCP:**
  - `${secret:NAME}` (Gestione credenziali) e `${gh:token}` vengono risolti all'avvio del server e non vengono mai scritti in `config.json`
  - il client MCP supporta il vecchio trasporto HTTP+SSE (`"transport": "sse"`)
- **CI:** lo smoke test del programma di installazione osserva due avvii ordinari dell'app e fallisce se appare una finestra di console.

### Risolto
- **Una finestra cmd poteva apparire brevemente all'avvio dell'app.**
  - Il launcher del server si avvia ora senza alcuna console (`DETACHED_PROCESS`).
  - Il server in background nasconde qualsiasi console ricevuta.
- **Il selettore di modelli di una nuova sessione elencava gli stessi modelli due volte** («ChatGPT» e «OpenAI»).
  - Causa: una vecchia connessione OpenAI senza chiave ripiega sull'accesso ChatGPT.
  - Una connessione che corrisponde a servizio, credenziali e modelli di quella predefinita non viene più mostrata come gruppo.
- **Gli elenchi a discesa in Impostazioni erano illeggibili nel tema scuro** (testo chiaro sull'elenco bianco di Windows). Le loro opzioni ricevono ora i colori del tema.
- **Rimuovere una skill** elimina ora l'intera cartella (dopo conferma), non solo `SKILL.md`.

## [0.1.3-win.1] - 2026-12-09

### Aggiunto
- Prima build Windows x64 nativa di FreeHand v0.1.3: CLI, server in background e app desktop, senza WSL, con aggiornamenti dai rilasci di questo repository.
