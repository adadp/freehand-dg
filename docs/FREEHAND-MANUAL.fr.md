# Freehand DG : présentation et manuel

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

Ce manuel comporte quatre parties : ce qu'est Freehand DG, ce qu'ajoute l'édition Windows, quelques flux de travail recommandés et de brèves notes de dépannage. Il décrit FreeHand v0.2.2 en amont et Freehand DG 0.2.2-win.4. Pour changer la langue du manuel, ouvrez **Paramètres → Apparence → Langue**, sélectionnez l'une des vingt langues, puis rouvrez **Aide → Manuel de Freehand DG** (F1).


> Annuler ou remonter dans l'historique avec restauration des fichiers protège les fichiers ignorés préexistants si les règles Git ou la branche changent. La vue des modifications par défaut n'expose pas leur contenu. Un point de contrôle ancien dépourvu de preuves suffisantes préserve les fichiers ambigus ou refuse la restauration ; sans fin de tour enregistrée, la restauration est refusée. Sauvegardez vos fichiers et examinez les changements proposés avant de restaurer. Si les points de contrôle nécessaires ou le contenu enregistré sont indisponibles, la restauration des fichiers est refusée avant toute modification des fichiers ou de l’historique de conversation. Les points de contrôle peuvent dépendre d’objets Git du projet susceptibles de disparaître lors du nettoyage du dépôt ; ils ne constituent pas une sauvegarde. Sous Windows, l’attente du point de contrôle est limitée à dix secondes. Les points de contrôle terminés et légitimement consommés par une restauration réussie ne bloquent plus une annulation normale ultérieure. Si l’historique de restauration ne peut pas être finalisé, toute nouvelle restauration de fichiers est refusée ; les fichiers ou l’historique de conversation ont peut-être déjà changé. Vérifiez l’espace de travail et l’historique avant une nouvelle annulation ; ne répétez pas la restauration. Un push vise normalement le nom de la branche actuelle sur le dépôt distant sélectionné, même si elle suit une branche de nom différent. Les réglages upstream ou tracking explicites sont respectés. Les confirmations Push et de pull request affichent la destination précise, et Pull affiche la branche suivie. Les instantanés excluent les téléchargements partiels courants et les fichiers de plus de 10 MiB. Le budget de contenu modifié est de 100 MiB pour un tour entier ; un espace disque insuffisant peut empêcher un point de restauration. Historique limité à 100 points par session et expirant après 30 jours sans nouvelle limite enregistrée. DG conserve l’admission par des poignées de fichiers vérifiées, la protection des chemins ignorés et contre leur divulgation, les contrôles de restauration historiques et la restauration depuis le contenu préparé. Un point supprimé ou expiré n’est pas un point consommé avec succès ; une couverture insuffisante impose un refus avant toute modification des fichiers ou de l’historique de conversation.

## Sommaire

1. [Ce qu'est Freehand DG](#1-ce-quest-freehand-dg)
2. [Freehand DG pour Windows](#2-freehand-dg-pour-windows-adadpfreehand-dg)
3. [Flux de travail recommandés](#3-flux-de-travail-recommandés)
4. [Dépannage](#4-dépannage)

---

## 1. Ce qu'est Freehand DG

Le logo s'anime à l'ouverture de la fenêtre et lorsque vous démarrez une nouvelle conversation. Si Windows demande une réduction des animations, le logo statique s'affiche à la place. Pour vérifier ce réglage, ouvrez Paramètres Windows → Accessibilité → Effets visuels → Effets d'animation.

Freehand DG est l'édition communautaire Windows maintenue par ADADP de FreeHand, un environnement d'agent issu de Microsoft Research. Il fournit à un modèle de pointe une courte description de son environnement (environ 200 mots), un seul outil (`bash`) et le contrôle de son propre contexte. Vous formulez une demande, et le modèle décide comment procéder : quels fichiers lire, quelles commandes exécuter et quoi conserver en mémoire.

Vous pouvez utiliser l'application de bureau, l'interface navigateur et la CLI intégrée de DG de trois manières. Elles partagent les sessions et les paramètres lorsqu'elles sont lancées avec le même dossier de données DG. Utilisez le fichier `freehand.exe` intégré à DG si Microsoft FreeHand est également présent dans votre PATH :

- **Application de bureau :** une fenêtre réunissant la conversation à côté des panneaux **Fichiers**, **Modifications (Changes)**, **Git** et **Aperçu (Preview)**, plus un tiroir de terminal.
- **Interface navigateur :** exécutez `freehand web` pour ouvrir la même interface dans un navigateur sur `127.0.0.1`.
- **Interface terminal :** exécutez `freehand` dans un dossier de projet. `freehand -p "task"` exécute une tâche sans interaction.

### Comment fonctionne une conversation

```mermaid
flowchart TD
    U["Vous : une demande dans la conversation"] --> C["Freehand DG ajoute le contexte : dossier, OS,<br/>AGENTS.md, liste des compétences, noms des serveurs MCP"]
    C --> M["Modèle"]
    M -- "exécute une commande bash" --> B["Shell : fichiers, git, tests, builds"]
    B -- "freehand mcp call" --> X["Serveurs MCP"]
    B -- "lit SKILL.md" --> S["Compétences (Skills)"]
    X --> B
    S --> B
    B -- "sortie" --> M
    M -- "réponse" --> R["Résultat : réponse, fichiers modifiés, diff"]
    R --> U
```

- **Dossiers et projets.** La barre latérale répertorie **Projets**, c'est-à-dire les dossiers dans lesquels vous avez travaillé, chacun avec ses sessions. **Conversations** regroupe les sessions sans projet, qui travaillent dans un dossier créé par Freehand DG sous `~/.freehand-dg/workspaces/`. La première fois que vous travaillez dans un dossier, Freehand DG demande *« Faites-vous confiance aux fichiers de ce dossier ? »*. La réponse détermine uniquement si le fichier `AGENTS.md` et les compétences de projet de ce dossier sont transmis au modèle.
- **Modèles et services.** Vous pouvez vous connecter avec un forfait ChatGPT ou utiliser une clé API. Les services pris en charge incluent OpenAI, Anthropic, GitHub Copilot (expérimental), Amazon Bedrock, Azure, Google Vertex AI, les points de terminaison compatibles OpenAI et les passerelles. `/model` ou la puce de modèle à côté du bouton d'envoi permet de changer de modèle. Paramètres → **Modèles** gère les connexions enregistrées.
- **Outils.** Le modèle dispose d'un seul outil, `bash`, et construit à partir de lui ce dont il a besoin. Il accède aux serveurs MCP via `freehand mcp tools` et `freehand mcp call`.
- **Compétences (Skills).** Une compétence est un dossier contenant un fichier `SKILL.md`. Le modèle voit le nom, la description et le chemin de chaque compétence, et lit le fichier lorsqu'une tâche correspond. Saisir `/NAME` demande au modèle d'utiliser cette compétence.
- **AGENTS.md.** Votre propre fichier `~/.freehand-dg/AGENTS.md`, ainsi que les fichiers `AGENTS.md` d'un dossier approuvé, sont ajoutés au premier message.
- **Aucune invite d'approbation.** Freehand DG n'a pas de bac à sable et rien ne vous demande confirmation avant l'exécution d'une commande. Les commandes s'exécutent avec les droits de votre compte. Maintenez une frontière autour de Freehand DG, par exemple un conteneur ou une machine virtuelle pour du code auquel vous ne faites pas confiance. Un hook `pre_bash` dans `config.json` peut refuser des commandes, et l'annulation (undo) peut restaurer les fichiers.

### Principales capacités

- Réponses en flux continu, interruption avec **Échap**, et possibilité d'envoyer un message pendant que le modèle travaille. Ce message passe à son étape suivante ou oriente la réponse en cours de rédaction avec les modèles GPT-6 chez OpenAI.
- Annulation (Undo) et retour en arrière (rewind). Avant chacun de vos messages, un instantané des fichiers est pris, et **Annuler ces changements (Undo these)** ou `/undo` les restaure. La restauration nécessite un point de contrôle valide et un contenu enregistré disponibles.
- Un diff de ce qui a changé depuis votre dernier message, avec **Commentaire / retour (Comment / feedback)** sur un fichier. Le commentaire s'ajoute à votre brouillon, et non directement au modèle.
- Git intégré à l'application : état, diffs, indexation (stage), commit, branches, fetch, pull, push et pull requests via `gh`.
- Worktrees, terminal intégré et aperçus de fichiers et de sites locaux.
- Sessions : recherche, renommage, épinglage, archivage, exportation en page web et corbeille permettant la restauration.
- Nouveautés de la v0.1.4 : les formules mathématiques dans les réponses s'affichent mieux, vous pouvez passer d'une image à l'autre ou balayer dans l'aperçu, et l'annulation comme le retour en arrière conservent vos propres modifications. Les sessions ACP (`freehand acp`) permettent aux éditeurs et autres outils de piloter Freehand DG avec des serveurs MCP par session ; elles fonctionnent aussi dans la version Windows depuis win.2. L'interface navigateur ne conserve plus son jeton de connexion dans un cookie : la page le retire de l'adresse et l'envoie dans un en-tête (upstream #289).

### Conserver une conversation avant d'envoyer un message

Cliquez sur le titre d'une nouvelle conversation, appuyez sur **F2** ou utilisez `/rename` pour la nommer avant d'envoyer quoi que ce soit. Cela l'enregistre localement sans envoyer de message. Si un nouveau worktree Git est en attente, effacez ce choix avant de nommer la conversation sans envoyer.

Donnez un titre à une conversation ou épinglez-la. Elle apparaîtra dans sa section habituelle de la barre latérale et vous pourrez la retrouver dans **Rechercher (Search)** ou **Aller partout (Go anywhere)**. Une conversation vide non modifiée reste hors de l'historique. Les conversations archivées apparaissent toujours dans la recherche. Une conversation **Sans projet (No project)** conserve son dossier de travail d'origine lorsque vous copiez ou déplacez son contenu vers un projet ; pour ouvrir ce dossier, utilisez **Fichiers → Actions sur le dossier → Ouvrir le dossier de travail (Open working folder)**.

### Sections des Paramètres

| Section | Rôle |
|---|---|
| Général | Comportement des conversations, éditeur dans lequel s'ouvrent les fichiers, notifications et, dans la version Windows, réduction dans la zone de notification à la fermeture, **Démarrage (Startup)** (démarrer agrandi ou en plein écran) et **Mises à jour (Updates)** (vérifications et téléchargements automatiques) |
| Apparence | Thème (Système, Clair, Sombre et, dans la version Windows, CAB Parchment et Omarchy), police, densité, langue (vingt langues) |
| Raccourcis | Modifier les raccourcis clavier des actions courantes |
| Modèles | Modèle par défaut, connexions et connexion aux comptes |
| Contexte | Résumé automatique facultatif des longues conversations (désactivé par défaut) |
| Serveurs MCP | Ajouter, vérifier et supprimer des serveurs MCP |
| Compétences (Skills) | Vos compétences : installer, importer, écrire, modifier, supprimer |
| GitHub | Version Windows : gh, Git for Windows, connexion GitHub, serveur MCP de GitHub |
| Utilisation | Coût estimé à partir de la consommation de jetons |
| Espaces de travail (Workspaces) | Dossiers créés par Freehand DG pour les conversations sans projet |
| Corbeille | Conversations supprimées |
| À propos | Version et état du service, ainsi que (version Windows) **Nouveautés (What's new)** |
| Manuel Freehand DG | Version Windows : ouvre ce manuel dans sa propre fenêtre |

### Raccourcis clavier et commandes slash

| Touche (application de bureau / navigateur) | Action |
|---|---|
| `Ctrl+N` | Nouvelle session |
| `Ctrl+O` (application de bureau) | Ouvrir un dossier |
| `Ctrl+K` | Aller partout / rechercher des sessions |
| `Ctrl+B` | Afficher ou masquer la barre latérale |
| `Ctrl+,` | Paramètres |
| `Ctrl+F`, `Ctrl+G` | Rechercher dans la conversation, occurrence suivante |
| `Alt+1` … `Alt+3` (application de bureau) | Panneaux Fichiers, Git, Terminal |
| `Enter` / `Shift+Enter` / `Ctrl+Enter` | Envoyer / nouvelle ligne / mettre une suite en file d'attente |
| `Esc` | Arrêter le modèle |

| Commande slash | Action |
|---|---|
| `/new`, `/resume`, `/rename` | Démarrer, reprendre ou nommer une session |
| `/model`, `/effort` | Changer de modèle ou d'effort de raisonnement |
| `/diff`, `/undo` | Voir les modifications, restaurer les fichiers |
| `/mcp`, `/skills` | Ouvrir les paramètres Serveurs MCP ou Compétences |
| `/login`, `/settings`, `/help` | Se connecter, ouvrir les paramètres, lister les commandes |
| `/NAME` | Demander au modèle d'utiliser la compétence nommée NAME |

L'interface terminal dispose de touches et de commandes supplémentaires, telles que `/init`, `/review` et `/export`. Elles sont listées par `?` et `/help`.

---


## 2. Freehand DG pour Windows (adadp/freehand-dg)

> Freehand DG est une édition Windows du projet FreeHand de Microsoft, maintenue de manière indépendante par ADADP AI LTD. ADADP n'est pas affilié à Microsoft. Microsoft ne sponsorise ni n'approuve cette édition.

Microsoft FreeHand prend en charge macOS et Linux. Sa [version préliminaire v0.2.0](https://github.com/microsoft/FreeHand/releases/tag/v0.2.0) propose également un installateur de bureau natif Windows x64 officiel, une CLI et une interface navigateur. Consultez son [guide Windows](https://github.com/microsoft/FreeHand/blob/v0.2.0/docs/windows.md). La compilation depuis les sources est facultative.

Freehand DG 0.2.2-win.4 est une édition Windows indépendante basée sur la v0.2.2 amont. Les deux éditions natives utilisent Git for Windows sans WSL. DG ajoute Delivery Guard facultatif, des preuves de livraison vérifiables et des enregistrements d'approbation humaine, une interface en vingt langues avec affichage de droite à gauche pour l’hébreu et l’arabe, des thèmes supplémentaires, des manuels localisés ainsi que ses propres améliorations pour le bureau Windows et le programme de mise à jour. Signalez les problèmes propres à DG sur [adadp/freehand-dg](https://github.com/adadp/freehand-dg/issues) ; signalez les problèmes de Microsoft FreeHand au projet amont.

**Important pour les mises à niveau :** Freehand DG 0.2.2-win.4 utilise `%USERPROFILE%\.freehand-dg`, distinct du dossier `%USERPROFILE%\.freehand` de Microsoft FreeHand. La mise à niveau depuis d'anciennes versions de DG démarre avec un profil de données neuf, sauf si le nouveau dossier existe déjà. Les anciennes conversations, brouillons, compétences, paramètres et données de connexion ne sont ni déplacés ni supprimés. Seuls la langue et le thème enregistrés de l'application de bureau sont repris dans un dossier DG par défaut inexistant ; les paramètres existants du nouveau dossier et les profils définis par remplacement explicite ne sont pas écrasés. Une liste de conversations vide ne signifie pas que des données ont été perdues. Conservez votre ancien dossier et votre sauvegarde. Une variable `FREEHAND_HOME` explicite remplace l'emplacement par défaut ; ne faites pas pointer les deux éditions vers le même dossier de données. Le catalogue partagé `~/.agents/skills`, le Gestionnaire d'informations d'identification Windows et les identifiants Git/GitHub externes ne sont pas isolés par ce dossier ; les profils explicites non par défaut ne détectent pas les compétences partagées.

**Avant de mettre à niveau depuis 0.1.6-win.4 :** tant que vous utilisez l'installation DG d'origine et son profil de données d'origine, exportez en HTML les conversations que vous souhaitez relire plus tard (y compris les résumés de reçus de l'hôte). Pour les preuves Delivery Guard scellées, utilisez séparément Evidence → Export pour enregistrer leur rapport Markdown. Il s'agit de copies de référence, et non de profils importables ni de journaux de reçus complets. Vérifiez-les avant de les partager. Quittez les deux éditions et conservez une sauvegarde privée de l'ancien dossier de données ainsi que des préférences de bureau DG. Ne copiez pas `auth.json`, les identifiants ni l'ensemble de l'ancien dossier dans le nouveau profil, et ne faites pas pointer les deux éditions vers le même dossier racine. Pour revenir en arrière (rollback), quittez DG et restaurez l'ancien installateur vérifié à son emplacement d'origine ; conservez les deux dossiers de données et n'utilisez l'ancien dossier d'origine qu'après avoir confirmé que Microsoft FreeHand ne l'utilise pas. Si l'accès aux anciennes données est nécessaire après la mise à niveau, préservez l'original et vérifiez d'abord la restauration sur une copie séparée. Consultez les [vérifications de coexistence et de récupération](https://github.com/adadp/freehand-dg/blob/main/docs/EDITION-ACCEPTANCE.md) pour les scénarios testés.

### Installation

1. **Git for Windows est requis.** Installez-le via l'option facultative de Setup ou suivez [Configurer Git for Windows](#configurer-git-for-windows-requis) ci-dessous.
2. **Téléchargez** `Freehand-DG-Windows-<version>-x64-Setup.exe` (les versions antérieures à 0.1.6-win.4 utilisaient `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`) et `SHA256SUMS.txt` depuis la [dernière version](https://github.com/adadp/freehand-dg/releases/latest).
3. **Vérifiez le téléchargement :** exécutez `Get-FileHash .\Freehand-*-Windows-*.exe` dans PowerShell et comparez l'empreinte avec la ligne correspondante dans `SHA256SUMS.txt`.
4. **Exécutez l'installateur après vérification.** Même un installateur signé numériquement peut déclencher SmartScreen. Vérifiez l’éditeur, l’état de signature attendu et la somme de contrôle sur la page de version GitHub. Setup propose une installation par utilisateur et vous laisse choisir le dossier. Dans la version 0.2.2-win.4, une nouvelle installation par utilisateur utilise par défaut `%LOCALAPPDATA%\Programs\freehand-dg`. Une mise à niveau conserve un dossier DG distinct et valide. Ne choisissez jamais le dossier `freehand-desktop` de Microsoft. Si Setup signale une installation mixte ou un ancien enregistrement non résolu, arrêtez-vous et demandez des instructions de récupération ; ne supprimez aucun profil. Terminez les tâches actives et quittez Freehand DG ; son service d'arrière-plan peut rester actif jusqu'à l'inactivité. L'installation et la désinstallation refusent de continuer tant que l'application ou le service DG est actif, sans l'arrêter de force.
5. **Démarrez Freehand DG** depuis le menu Démarrer une fois Git for Windows prêt, puis connectez-vous. (Une installation mise à niveau peut conserver son raccourci géré existant si le nouveau nom est déjà occupé.)

### Configurer Git for Windows (requis)

Freehand DG utilise à la fois **Git** et **Git Bash** pour les dépôts, le suivi des modifications de fichiers et les commandes shell. Git for Windows est indispensable au bon fonctionnement de Freehand DG. L'option facultative non cochée d'installation de Git sur la dernière page de Setup apparaît lors d'une nouvelle installation lorsque Git est absent. Si elle apparaît, terminez Setup de Freehand DG, terminez l'installateur propre à Git, puis lancez Freehand DG depuis le menu Démarrer. Cette option utilise l'entrée `Git.Git` de WinGet depuis la source officielle `winget`, avec choix interactifs et sans mise à niveau automatique. WinGet est un catalogue maintenu par Microsoft, et non par le projet Git for Windows. Si WinGet est absent, utilisez le [téléchargement officiel de Git for Windows](https://git-scm.com/download/win). L'annulation, le mode hors ligne ou le fait de passer cette étape n'annulent pas l'installation de Freehand DG. Installez Git avant d'utiliser Freehand DG. Si Git est partiellement configuré, suivez les recommandations ci-dessous plutôt que de réinstaller à l'aveugle.

Lorsque Git Setup présente ses nombreux choix, suivez ces recommandations. Les options peuvent varier légèrement selon la version de l'installateur ; consultez la [référence officielle des options graphiques](https://gitforwindows.org/mapping-between-git-installer-gui-settings-and-command-line-arguments.html).

| Page de Setup | Choix recommandé | Pourquoi |
|---|---|---|
| Destination / composants | Conservez l'emplacement habituel de Git for Windows et les composants par défaut, dont Git Bash. Les raccourcis, Git GUI, associations de fichiers et Git LFS relèvent de votre préférence. | La détection standard fonctionne ; le bash de WSL n'est pas un substitut. |
| Éditeur par défaut | Nano, ou Visual Studio Code / votre éditeur préféré s'il est déjà installé. | Choisissez un éditeur que vous savez utiliser pour les messages de commit ; Vim n'est pas requis. |
| Nom de la branche initiale | Remplacer par `main`. | N'affecte que les nouveaux dépôts ; les branches existantes restent inchangées. |
| PATH | **Git from the command line and also from 3rd-party software** (option du milieu, requise pour un fonctionnement fiable de Freehand DG). | Freehand DG a besoin de `git.exe` dans PATH ; évitez de remplacer globalement les commandes système Windows par des outils Unix. |
| Exécutable SSH | OpenSSH intégré (Bundled OpenSSH). | Fonctionne sans configuration SSH séparée. Une configuration SSH gérée existante peut toutefois utiliser un OpenSSH externe. |
| Transport HTTPS | Bibliothèque native Windows Secure Channel (Schannel) ; OpenSSL est également pris en charge. | Utilise le magasin de certificats de confiance de Windows, particulièrement utile sur les postes gérés. Ne désactivez jamais la vérification TLS. |
| Fins de ligne | Checkout as-is, commit Unix-style line endings (recommandé pour le code multiplateforme). | Évite les conversions involontaires ; respectez toujours le `.gitattributes` du dépôt et la politique du projet. |
| Terminal Git Bash | MinTTY (par défaut), ou la console Windows si vous préférez. | Cela n'affecte que votre fenêtre Git Bash interactive, pas le terminal interne de Freehand DG. |
| Comportement par défaut de `git pull` | Only ever fast-forward (recommandé). | Si les branches divergent, Git s'arrête et vous laisse décider ; il ne fusionne ni ne rebase silencieusement. |
| Assistant d'identifiants | Git Credential Manager. | Connexion sécurisée par navigateur lorsque nécessaire. GitHub CLI est séparé et facultatif ; ne collez jamais de secrets dans les chats. |
| Options supplémentaires / expérimentales | Activez la mise en cache du système de fichiers ; laissez les liens symboliques désactivés sauf si votre projet en a explicitement besoin et que l'hôte les prend en charge. Laissez les options expérimentales par défaut. | Évite des modifications supplémentaires de Windows et des exigences d'autorisations. |

Fermez puis rouvrez votre terminal après Git Setup. Dans une **nouvelle fenêtre PowerShell**, vérifiez :

```powershell
git --version
where.exe git
```

Ouvrez ensuite **Git Bash** depuis le menu Démarrer et exécutez :

```bash
bash --version
git --version
```

Les deux doivent renvoyer des numéros de version. Si PowerShell ne trouve pas Git, relancez l'installateur Git et choisissez l'option PATH du milieu ou demandez à votre administrateur. Si Git Bash n'est pas disponible, installez la distribution standard de Git for Windows. Redémarrez Freehand DG et vérifiez **Paramètres → GitHub → Outils**. Respectez les politiques d'installation et de sécurité approuvées de votre organisation. Les paramètres Git, dépôts, identifiants et installations Git existants ne sont ni modifiés ni supprimés par Setup ou le désinstalleur de Freehand DG.

### Comment les mises à jour vous parviennent

La vérification automatique des nouvelles versions de Microsoft (`watch-upstream`) est actuellement désactivée. Dès qu'ADADP publie une version DG sur GitHub, l'application de bureau peut la détecter et la télécharger selon vos paramètres.

```mermaid
flowchart TD
    RL["ADADP publie une version Freehand DG sur GitHub"]
    RL --> A["L'application vérifie discrètement 15 s après le démarrage<br/>puis chaque heure (si le commutateur est activé),<br/>ou via Aide → Rechercher des mises à jour…"]
    A --> Q{"Version plus<br/>récente ?"}
    Q -- "non" --> Z["Rien n'est affiché<br/>(la fenêtre de mise à jour indique À jour)"]
    Q -- "oui" --> D{"Téléchargement en<br/>arrière-plan activé ?"}
    D -- "non" --> AV["Avis : Mise à jour disponible.<br/>Télécharger"]
    AV --> V
    D -- "oui" --> V["Télécharger discrètement, vérifier le SHA-512<br/>dans latest.yml"]
    V --> RS["Avis : Mise à jour prête.<br/>Redémarrer pour mettre à jour"]
    RS --> IN["Installée au redémarrage ou à la fermeture,<br/>dès que le service en arrière-plan peut s'arrêter"]
    IN --> WN["Premier démarrage de la nouvelle version :<br/>Nouveautés s'ouvre une fois"]
```

L'application ne lit que les versions publiées sur adadp/freehand-dg, jamais les flux de publication de Microsoft. Depuis la 0.1.5-win.3, elle se met à jour comme les autres applications de bureau : elle vérifie et télécharge discrètement, puis affiche une petite notification au-dessus du pied de la barre latérale lorsqu'une mise à jour est prête ; **Redémarrer pour mettre à jour** l'installe, et elle peut également s'installer lorsque vous quittez Freehand DG. Paramètres → **Général** → **Mises à jour** comporte deux commutateurs (**Rechercher automatiquement les mises à jour**, **Télécharger automatiquement les mises à jour en arrière-plan**), tous deux activés par défaut. Aide → **Rechercher des mises à jour…** ouvre la fenêtre de mise à jour, qui affiche la vérification, la nouvelle version et ses notes, la progression du téléchargement et **Redémarrer pour mettre à jour**.

Si les téléchargements automatiques sont désactivés, la notification indique **Mise à jour disponible** et propose **Télécharger**. Dans la fenêtre de mise à jour, **Plus tard** conserve une mise à jour téléchargée pour le prochain démarrage ou la prochaine fermeture. Après une mise à jour, la fenêtre **Nouveautés (What's new)** s'ouvre automatiquement une fois : c'est la même fenêtre que **Aide → Nouveautés**, listant toutes les versions à gauche avec la plus récente sélectionnée (voir le tableau ci-dessous).

### Fermer Freehand DG et mettre à niveau en toute sécurité

- **Réduire** (`–`) laisse Freehand DG dans la barre des tâches. **Fermer** (`X`) masque par défaut la fenêtre dans la zone de notification système. Cliquez sur l'icône de la zone de notification pour la faire réapparaître. Si vous désactivez **Réduire dans la zone de notification à la fermeture** dans Paramètres → **Général**, la fermeture de la dernière fenêtre quitte l'application de bureau.
- **Fichier → Quitter complètement Freehand** (Ctrl+Q) ou la même commande dans la zone de notification enregistre les brouillons et arrête le service inactif. Terminez d’abord les tâches actives et fermez les terminaux intégrés, qui empêchent la fermeture complète.
- Par défaut, le service s'arrête après **10 minutes d'inactivité**. Le compte à rebours ne tourne pas tant qu'une tâche de conversation ou un terminal est en cours d'exécution, ou tant qu'une page Freehand DG reste à l'écoute des mises à jour, y compris dans un autre onglet de navigateur. Fermer la fenêtre de bureau ne déclenche donc pas un compte à rebours fixe de dix minutes.
- Avant de mettre à niveau, terminez les tâches actives, enregistrez vos brouillons et travaux de terminal, arrêtez les terminaux actifs une fois terminé et fermez les autres pages Freehand DG. Pour une mise à jour intégrée, choisissez **Redémarrer pour mettre à jour**. Une mise à jour téléchargée peut aussi s'installer à la fermeture. Freehand DG diffère l'installation si le service est occupé ou ne peut pas être arrêté en toute sécurité.
- Pour une mise à niveau manuelle, utilisez **Fichier → Quitter complètement Freehand** ou la même commande de la zone de notification avant de lancer l’installateur. Reportez la mise à niveau si le service reste actif ; ne forcez pas l’arrêt pour contourner l’avertissement.
- **Mise à niveau vers l'édition basée sur 0.2.0 :** lisez l'avis sur le dossier racine distinct au début de cette section avant de mettre à niveau. L'ancien profil de données n'est pas migré automatiquement.
- **Installations plus anciennes.** L'installateur a été renommé dans la 0.1.6-win.4. Si vous utilisez la 0.1.6-win.2 ou une version antérieure, sauvegardez d'abord l'ancien profil, puis téléchargez, vérifiez et exécutez manuellement le dernier installateur DG.

### Spécificités du portage natif

- **Git Bash.** Les commandes du modèle, les `!commands` et les hooks s'exécutent dans le `bash.exe` de Git for Windows. Le `bash.exe` de WSL n'est jamais utilisé. Les chemins Windows apparaissent sous la forme `/c/...` dans ce shell.
- **ConPTY.** Le terminal intégré utilise le ConPTY natif Windows d'amont, sans pywinpty. Il respecte `FREEHAND_TERMINAL_SHELL`, puis un `SHELL` pris en charge, Git Bash, PowerShell et enfin cmd. Ce terminal piloté par l'utilisateur est distinct de l'outil Git Bash utilisé par l'agent.
- **ACP.** `freehand acp` fonctionne sous Windows comme sous Linux et macOS : JSON-RPC sur stdin et stdout. Les tubes Windows ne pouvant pas être scrutés (polled), un thread d'arrière-plan lit stdin et les écritures sont bloquantes. Python sous Windows n'ayant pas de sockets Unix, le courtier qui permet aux commandes `freehand mcp` du modèle d'atteindre les serveurs MCP de la session écoute sur un port de boucle locale et chaque requête porte un secret stocké dans le dossier propre à la session. Ces serveurs démarrent masqués dans leur propre groupe de processus et sont arrêtés avec `taskkill /T`.
- **Consoles masquées.** Les processus d'arrière-plan (git, bash, hooks, serveurs MCP) démarrent sans console afin qu'aucune fenêtre n'apparaisse brièvement. Depuis win.2, le lanceur démarré par l'application de bureau n'a plus aucune console.

### Fonctionnalités ajoutées par la version Windows

| Fonctionnalité | Chemin d'accès | Ce qu'elle fait |
|---|---|---|
| GitHub | Paramètres → **GitHub** | **Outils :** indique si gh et Git for Windows sont installés, avec leurs versions, et propose **Installer avec winget…** après affichage de la commande et confirmation.<br/>**Compte :** **Se connecter avec GitHub** exécute `gh auth login --web --git-protocol https`. Le code à usage unique s'affiche avec **Copier le code**, et github.com/login/device s'ouvre. Une fois connecté, vous disposez de **Configurer les identifiants Git** (`gh auth setup-git`) et **Se déconnecter…**.<br/>**MCP :** le commutateur **Ajouter le serveur MCP GitHub** ajoute `https://api.githubcopilot.com/mcp/`. Son en-tête est `Bearer ${gh:token}`, de sorte que Freehand DG demande le jeton à gh à chaque appel et ne le stocke jamais. |
| Installateur MCP | Paramètres → **Serveurs MCP** → **Ajouter depuis le registre / un dépôt** | Recherche dans le registre officiel MCP ou accepte une URL de dépôt GitHub. Prend en charge npm (`npx`), PyPI (`uvx`), les images Docker et les serveurs distants (HTTP en flux continu, SSE). Rien ne s'exécute avant votre confirmation. |
| Installateur de compétences | Paramètres → **Compétences** → **Installer…** | Lit un dépôt GitHub, un dossier `tree/<branch>/<path>` ou un fichier `.zip`. Il liste les compétences trouvées, vérifie leur front matter et installe chacune en entier dans le dossier des compétences après que vous choisissez **Installer**. |
| Importer… | Paramètres → **Compétences** → **Importer…** | Pour un fichier `SKILL.md` unique. Depuis win.3, un `.zip` sélectionné ici ouvre l'aperçu d'Installer…. Les autres fichiers non textuels sont refusés avec un message. Le nom provient du front matter ou est un slug du nom de fichier. |
| Réduire dans la zone de notification à la fermeture  |  Paramètres → **Général** | Par défaut, fermer masque la fenêtre dans la zone de notification. Cliquez sur l’icône pour la réafficher ; le menu propose l’affichage et la fermeture complète, qui enregistre les brouillons et arrête le service inactif. |
| À propos | **Aide → À propos de Freehand DG** | Une fenêtre dédiée affichant la version de la construction, la version et le commit amont, l'avis de version non officielle, le copyright ainsi que les liens vers le dépôt, la licence et les avis de tiers. Elle suit le thème et la langue, et se ferme avec `Esc` ou le bouton de fermeture de la barre de titre. |
| Mises à jour | Automatique ; **Aide → Rechercher des mises à jour…** ; Paramètres → **Général** → **Mises à jour** | Vérifie discrètement 15 secondes après le démarrage puis toutes les heures tant que l'application est ouverte (et au réveil de l'ordinateur), télécharge en arrière-plan et affiche **Mise à jour prête → Redémarrer pour mettre à jour** dans la barre latérale ; la mise à jour peut aussi s'installer à la fermeture. **Rechercher des mises à jour…** ouvre la fenêtre de mise à jour (vérification, à jour, nouvelle version et ses notes, progression, redémarrage ou erreur). Deux commutateurs, activés par défaut : vérifications automatiques et téléchargements automatiques. |
| Options de démarrage | Paramètres → **Général** → **Démarrage** | Deux commutateurs, tous deux **désactivés par défaut** : **Démarrer Freehand DG agrandi** et **Démarrer Freehand DG en plein écran**. Ils s'appliquent au démarrage suivant ; la fenêtre s'ouvre toujours masquée dans la couleur du thème et apparaît déjà agrandie ou en plein écran une fois sa page dessinée. Ils sont mutuellement exclusifs : activer l'un désactive l'autre (le plein écran prévaut si un fichier de paramètres contient les deux). `F11` quitte le plein écran. La dernière position normale de la fenêtre est mémorisée afin de la restaurer en quittant l'agrandissement ou le plein écran, et toute position sur un écran déconnecté est ignorée. |
| Nouveautés (What's new) | S'ouvre automatiquement au premier lancement après une mise à jour ; **Aide → Nouveautés** ; Paramètres → **À propos** → **Nouveautés** | Une fenêtre similaire à À propos et à la fenêtre de mise à jour (adaptée au thème, de droite à gauche en hébreu, sans flash, fermée avec `Esc` ou la barre de titre). Elle liste chaque version à gauche, la plus récente en haut et sélectionnée, et affiche pour la version choisie deux sections : **les changements du FreeHand d'origine** (affichés avec la première version basée sur chaque version amont) et **les changements de cette construction Windows** (ajouté, modifié, corrigé). Son apparence et son fonctionnement sont identiques qu'elle s'ouvre automatiquement après une mise à jour ou depuis le menu. La case à cocher de pied de page **Afficher à nouveau au prochain lancement** est décochée à chaque ouverture ; fermer la fenêtre de quelque façon que ce soit marque ces notes comme vues, et elles ne réapparaissent au lancement suivant que si la case est cochée. Une nouvelle installation n'affiche rien. |
| Manuel Freehand DG | **Aide → Manuel Freehand DG** (`F1`), ou Paramètres → **Manuel Freehand DG** → **Ouvrir le manuel** | Ouvre ce manuel dans sa propre fenêtre. Il fonctionne hors ligne : la visionneuse Markdown et ses diagrammes Mermaid sont intégrés à l'application, rien n'est chargé depuis Internet. Le sommaire à gauche et les liens `#` naviguent dans la page, les liens web s'ouvrent dans votre navigateur par défaut, et les couleurs suivent le thème de l'application (la fenêtre s'ouvre directement dans cette couleur, sans flash blanc). |
| Hébreu | Paramètres → **Apparence** → **Langue** → **עברית** | Traduit le texte de l'interface (barre latérale, paramètres, panneaux, boutons, infobulles). Les noms tels que Freehand DG, MCP, GitHub, Git, gh, `SKILL.md` et `AGENTS.md` restent en anglais. Les menus de bureau (File, Edit, View, Window, Help), le menu de la zone de notification, les boîtes de dialogue de mise à jour et de récupération ainsi que la fenêtre **À propos de Freehand DG** suivent également la langue, et les menus changent immédiatement. Depuis la 0.1.5-win.2, toute la page est disposée de droite à gauche, barre latérale à droite, et bascule instantanément. Le code, les chemins, les terminaux et les diagrammes restent de gauche à droite, et chaque message de chat suit son propre texte, de sorte qu'une réponse en anglais se lit de gauche à droite. Le manuel s'ouvre en hébreu (`FREEHAND-MANUAL.he.md`), de droite à gauche ; il revient à l'anglais si le fichier est absent. Dans la liste des modèles et dans la puce de modèle à côté du bouton d'envoi, l'icône de marque d'un modèle conserve un espace avant son nom, en hébreu comme en anglais. |
| Thèmes | Paramètres → **Apparence** → **Thème** | Outre Système, Clair et Sombre : **CAB Parchment**, un thème papier chaleureux, et **Omarchy (Tokyo Night)**, un thème bleu foncé, tous deux aux couleurs de l'application ADADP CAB. Ils habillent la page, les Paramètres, les menus déroulants, le manuel et ses diagrammes, ainsi qu'À propos. |

```mermaid
flowchart TD
    S["Paramètres → Serveurs MCP →<br/>Ajouter depuis le registre / un dépôt"] --> Q["Rechercher dans le registre MCP,<br/>ou coller une URL de dépôt GitHub"]
    Q --> C["Choisir un serveur"]
    C --> W["Choisir comment l'exécuter :<br/>npx, uvx, docker ou distant"]
    W --> F["Renseigner les paramètres ; les secrets<br/>vont dans les champs mot de passe"]
    F --> P{"Environnement installé ?<br/>Node.js, uv, Docker"}
    P -- "non" --> WI["Installer avec winget…<br/>(après confirmation)"]
    WI --> RV
    P -- "oui" --> RV["Examiner et ajouter… : commande exacte,<br/>source, emplacement des secrets"]
    RV -- "annuler" --> S
    RV -- "Ajouter et tester" --> ST["Secrets enregistrés dans le Gestionnaire<br/>d'informations d'identification Windows sous Freehand/NAME"]
    ST --> CF["Serveur écrit dans config.json ;<br/>il ne mentionne que le nom des secrets"]
    CF --> TT["Tester : lister les outils du serveur"]
```

### Rafraîchissement facultatif du cache Anthropic

Windows laisse par défaut le rafraîchissement payant du cache désactivé. Dans une session Anthropic ordinaire, le rafraîchissement d'une invite mise en cache pendant une commande longue peut entraîner une facturation du fournisseur même si aucune réponse n'apparaît. Le total de la session inclut ces frais et les enregistre séparément. Delivery Guard désactive toujours ces rafraîchissements.

Pour l'activer volontairement, ajoutez le champ `"cache_keepalive_s": 240` à l'objet JSON existant dans `config.json`. Choisissez un intervalle supérieur à zéro et inférieur à 300 secondes. Définissez-le sur `0` ou `null` pour le désactiver. Une session enregistrée peut conserver un intervalle explicitement configuré.

Exemple de configuration avec le rafraîchissement du cache désactivé :

```json
{"cache_keepalive_s": 0}
```

### Delivery Guard 0.3.0

**Commencez ici.** Choisissez **Essayer Delivery Guard** pour des simulations guidées et clairement identifiées de code modifié et de valeur attendue modifiée dans un test. Ces exemples ne créent aucun appel au modèle, fichier ou décision de livraison. Pour une véritable revue, choisissez **Revoir mes changements**, puis sélectionnez un diff textuel disponible dans Git. Examinez l’exigence, le texte soumis et le parcours avant de décider explicitement de l’envoyer. Mettez en index les changements prévus avant de revoir un diff indexé.

Après une revue terminée, choisissez **Afficher les preuves** et créez un scellement pour ce reçu de revue exact. Les erreurs du formulaire préservent la revue sélectionnée et les champs saisis. L’approbation liée à une revue, l’approbation manuelle sans revue et les décisions historiques ont des libellés distincts ; une vérification réussie n’est pas une acceptation. Si les preuves liées changent, effectuez une nouvelle revue et scellez son nouveau reçu. L’heure de dernière vérification indique une observation, non une surveillance continue. Vérifiez l’état actuel avant de décider. L’acceptation d’un constat précis ne le résout pas et ne vaut pas approbation de la livraison. L’avertissement facultatif de Commit présente les dernières preuves enregistrées et une couverture non vérifiée, sans lancer de nouvelle analyse dans la confirmation ni bloquer Git.

[Regarder la démo d'examen](https://freehand.adadp.com/#demo) (35 secondes) · [Regarder l'exemple de facturation](https://freehand.adadp.com/#evidence) (42 secondes)

Dans l'exemple de facturation, l'examen porte sur `return subtotal + tax`. Quelqu'un supprime `+ tax` avant que vous ne scelliez les preuves. Delivery Guard détecte la modification et désactive **Enregistrer l'approbation (Record approval)**. Examinez le diff mis à jour et scellez le nouveau reçu avant de décider. La réponse du modèle est scénarisée. La vérification locale des preuves s'exécute dans un projet Git de test.

**Itinéraire et reçu.** L'indicateur à côté de Envoyer (Send) affiche Chat ordinaire (Regular chat), Review protégé (guarded Review) ou une commande locale Probe, Work ou Verify. L'aperçu du texte sortant identifie la connexion sélectionnée, la limite de temps et la limite de tentatives ; l'en-tête ne fait pas partie du corps du Review. L'hôte revérifie lors de l'envoi. Une commande bloquée ou invalide laisse le brouillon intact. Un reçu distingue les tentatives autorisées, réservées et expédiées, le nettoyage local, l'utilisation observée et l'acceptation HOLD. Une utilisation manquante s'affiche comme Unknown. L'action Review selected diff de Git ouvre un aperçu d'examen explicite ; ajoutez une exigence et vérifiez le texte sélectionné et le côté avant d'envoyer. Si le diff change, actualisez et sélectionnez à nouveau. Copier (Copy) préserve un brouillon déjà rempli. Le panneau Modifications depuis le dernier point de contrôle (Changes since last checkpoint) compare par rapport au point de contrôle de la conversation, et non à `git status` ; les éditions manuelles sont incluses. Utilisez Voir les modifications Git (View Git changes) pour voir les modifications du dépôt. Le nom d'affichage Freehand DG ne modifie pas l'identité du produit installé ni du profil existant.

Sélectionnez le bouclier **Delivery Guard** à côté de **Joindre (Attach)**. Le panneau liste **Probe**, **Review**, **Work** et **Verify**. Le bouclier s'ouvre sur Probe, une vérification locale des capacités. Sélectionner `/adadp-delivery-guard` dans le menu slash ouvre le même panneau sans rien envoyer. Développez **Paramètres et limites (Parameters and limits)** pour les deux formes de Probe. **Insérer un exemple (Insert example)** remplit un compositeur vide éligible sans rien envoyer ; modifiez l'exemple, puis choisissez explicitement **Envoyer (Send)**. Si le compositeur contient du texte (même des espaces), une pièce jointe ou est occupé, utilisez **Copier (Copy)** à la place. Ouvrir ou fermer le panneau n'active pas Guard et ne modifie pas le brouillon.

Utilisez Delivery Guard pour vérifier un plan, repérer une exigence manquante ou essayer et vérifier une petite modification de texte sans toucher à vos fichiers. Il est intégré et désactivé par défaut. Seule une commande que vous envoyez directement depuis la zone de chat le démarre. Le chat ordinaire reste inchangé ; chaque commande ne s'applique qu'à un seul tour.

**Commencez par Probe.** Collez l'une des commandes suivantes sur sa propre ligne. Elle vérifie les capacités locales sans appeler de modèle. La seconde forme fonctionne même si les suggestions slash ne sont pas disponibles.

~~~text
/adadp-delivery-guard DG/1 probe
~~~

~~~text
DG/1 invoke=adadp-delivery-guard probe
~~~

**Examiner du texte (Review).** Commencez la commande dès le tout premier caractère, séparez les options par des espaces et placez la demande sur la ligne suivante. L'hôte envoie votre texte à examiner accompagné d'instructions fixes. Il exclut le chat précédent, les instructions du projet et les pièces jointes. Utilisez votre connexion de modèle Freehand DG habituelle. Il effectue au plus une tentative de modèle, sans outils, sans agents enfants, sans repli ni nouvelle tentative automatique. Incluez dans le texte toute exigence ou tout point de contrôle pertinent.

~~~text
/adadp-delivery-guard DG/1 mode=review wall=30s calls=1 tools=0 agents=0 require=timer,calls,tools,agents
Ticket IDs must remain exact and distinct. Does this diff meet that requirement?
-Maya=0042
+Maya=42
 Leo=42
~~~

**Work et Verify en ligne.** Dans une nouvelle conversation, envoyez d'abord Work, puis Verify en tant que message distinct dans la même conversation. Work remplace une correspondance littérale dans le texte que vous fournissez et enregistre un candidat privé dans la conversation locale. Verify compare exactement le candidat enregistré avec votre texte attendu. L'exemple Verify contient déjà le condensat pour cet échantillon ; pour votre propre texte, copiez le condensat du candidat depuis le reçu Work. Aucune des deux commandes n'appelle de modèle ni n'ouvre de fichier du projet. Ne collez pas de secrets dans ces exemples.

~~~text
/adadp-delivery-guard DG/1 mode=work order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"baseline":"state=draft","find":"draft","replace":"ready","expected":"state=ready"}
~~~

~~~text
/adadp-delivery-guard DG/1 mode=verify order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"candidate":"444cd35535a17281c7002994c0df5f1d131a95415fe9073ddc6a45be050f8828"}
~~~

| Option | Signification |
|---|---|
| `mode` | `review` pour un examen de texte, `work` pour un remplacement littéral unique, `verify` pour vérifier le résultat enregistré. |
| `wall` | Limite de temps pour ce tour : un entier positif suivi de `s` (secondes) ou `m` (minutes). |
| `calls`, `tools`, `agents` | Incluez les trois. Utilisez `1/0/0` pour Review, `0/1/0` pour Work ou Verify. L'unique opération en ligne est une action locale sur le texte, pas une autorisation d'exécuter des outils. |
| `order`, `batch` | Requis uniquement pour Work et Verify. Commencez chaque nom par une lettre ou un chiffre ASCII ; n'utilisez que des lettres, chiffres, tirets bas ou tirets (jusqu'à 64 caractères). Réutilisez les mêmes order, batch et allocation lors de la vérification de ce candidat. |
| `allocation` | Requis pour Work/Verify et fixe pour l'ordre. Trois entiers positifs : millisecondes de temps d'opération cumulé, nombre total d'opérations hôte et nombre maximal de lots Work. `30000:10:5` signifie 30 secondes, 10 opérations et 5 lots. Work et un nouveau Verify coûtent une opération chacun. Réutiliser une vérification exacte déjà enregistrée ne coûte rien. |
| `require`, `tokens` | L'option facultative `require` sur Review liste, séparés par des virgules, les contrôles que l'hôte doit appliquer (par exemple `timer,calls,tools,agents`). Omettez `tokens` : les plafonds stricts de jetons ne sont pas pris en charge. Un contrôle requis indisponible renvoie HOLD. |

**Blocages et budgets.** Ces règles s'appliquent à un seul ordre dans une seule conversation, pas à l'ensemble du projet. Après deux réparations différentes ayant échoué à la vérification, ou deux lots encore non vérifiés, tout nouveau Work est retenu (held). Vous pouvez toujours vérifier des candidats existants si le budget le permet. La dimension budgétaire la plus consommée déclenche un avertissement à **70 %** et bloque tout nouveau Work à **85 %**. À l'échéance cumulée du temps mural (**100 %**), l'action active ne peut plus réussir. Un quota d'opérations épuisé bloque les nouvelles opérations facturées ; un quota de lots épuisé bloque les nouveaux lots, mais pas un Verify autrement éligible. Une vérification exacte déjà enregistrée peut toujours être réutilisée. Les commandes Work/Verify générales sur un projet et les budgets à l'échelle du projet ne sont pas pris en charge.

**Lire le reçu.** `FINISHED` signifie que l'hôte a terminé l'étape ; Verify peut signaler une divergence, et même une correspondance exacte ne vaut pas approbation de publication. `HOLD` signifie qu'un prérequis manque ou que l'hôte a refusé l'étape. Vérifiez la première ligne, retirez les pièces jointes et utilisez les mêmes order, batch et condensat pour Verify. Si une compétence personnelle porte le même nom, aucune des deux copies ne s'exécute ; résolvez le conflit de nom avant de réessayer. `TIMEOUT` ou `CANCELLED` : attendez le nettoyage local avant d'envoyer à nouveau ; l'hôte ne peut pas confirmer à quel moment le fournisseur s'est arrêté. `BUDGET_STOP` : vérifiez un résultat déjà enregistré lorsque cela est autorisé plutôt que de relancer un lot bloqué. `INCOMPLETE` ou `ERROR` : examinez le reçu ; une réservation enregistrée et interrompue n'est pas réinitialisée à la réouverture. Ne relancez pas un travail inchangé et ne créez pas un nouvel ordre dans le seul but de réinitialiser une limite.

**Preuves de livraison vérifiables (facultatif, depuis 0.1.6-win.4).** Ces commandes locales enregistrent ce qui a été demandé, ce qui a été examiné et qui a décidé. Elles n'appellent jamais de modèle ni le réseau, et rien n'est enregistré tant que vous n'envoyez pas la commande. Chacune écrit un reçu d'hôte dont la section **Evidence** affiche les empreintes ; l'acceptation reste sur HOLD.

```text
/adadp-delivery-guard DG/1 evidence=seal
{"requirement":"Ticket IDs stay distinct.","scope":"src/","exclusions":"docs/","files":["src/billing.py"]}
```

- `evidence=seal` enregistre les empreintes SHA-256 de l’exigence, du périmètre déclaré, des exclusions et de l’état du projet (Git HEAD, modifications et fichiers sélectionnés). Ajoutez `"review":"<run>"` pour lier un reçu Review terminé. L’hôte termine une observation initiale bornée de l’espace de travail avant l’envoi au modèle et enregistre une observation finale distincte. Le délai du modèle n’est pas prolongé. Le scellement exige des observations initiale, finale et au moment du scellement cohérentes et complètes ; les changements pendant la revue ou avant le scellement entraînent une divergence, et les observations indisponibles, incohérentes ou inachevées rendent les preuves incomplètes. L’approbation de preuves liées à une revue inachevées, obsolètes, divergentes ou incomplètes est refusée. L’entrée soumise au modèle, l’état observé de l’espace de travail et le périmètre scellé sont distincts ; la présence d’un fichier dans un sceau ne prouve pas que le modèle l’a examiné. Un sceau autonome est `CAPTURED`, et non une revue par le modèle.
- `evidence=status` compare le dernier sceau (ou `{"seal":"<run>"}`) avec l'état actuel du projet et marque les preuves comme **obsolètes (stale)** si le commit, les modifications de l'arbre de travail ou un fichier examiné a changé. Ajoutez `{"requirement":"..."}` pour vérifier que l'exigence correspond toujours à celle qui a été scellée.
- `evidence=approve` avec `{"decision":"approved"}` ou `{"decision":"rejected"}` enregistre une décision locale de l’opérateur séparément du résultat de l’hôte. Le reçu lie l’heure UTC, l’origine de l’action locale, le sceau exact, la revue liée (le cas échéant), l’empreinte des preuves et les enregistrements consultatifs actuels. L’identité n’est pas authentifiée indépendamment ; les anciens enregistrements conservent leur attribution d’origine. Les revues liées obsolètes, divergentes, incomplètes ou inachevées et les derniers contrôles consultatifs incomplets ne peuvent pas être approuvés. Les contrôles consultatifs jamais exécutés sont facultatifs. La décision n’autorise pas les fusions sur GitHub.
- Utilisez `evidence=acknowledge` avec le `seal`, le reçu `check` et l’identifiant `finding` exacts issus de `evidence=status`, avec éventuellement une `note`. La prise en compte vaut acceptation de cette constatation enregistrée en particulier, et non confirmation de sa résolution ni approbation de la livraison. Un nouveau contrôle ou sceau n’en hérite pas. La prise en compte est facultative ; les contrôles incomplets bloquent toujours l’approbation.
- `evidence=checkwash` exécute les contrôles locaux expérimentaux existants de l’intégrité des tests, et non le moteur natif CheckWash. `evidence=checkwashrun` invoque explicitement CheckWash 0.13.2 fourni avec l’application ; indiquez `{"seal":"<run>","base":"<full base commit>","head":"<full head commit>"}` ou sélectionnez Exécuter CheckWash dans le volet des preuves. Il exige un sceau Git actuel et propre, les octets bruts exacts des commits, une plage d’ancêtres non vide et un magasin d’objets Git for Windows normal pris en charge. Les deux identifiants de commits doivent être complets et en minuscules. La copie locale jetable exclut le contenu ignoré et non suivi, utilise un environnement assaini et un chemin Git fixe, et ne téléverse jamais les constatations. Un délai commun de 30 secondes, une limite de 6 000 objets/chemins, des limites de 32 MiB par objet/pack, une limite de sortie de 256 KiB et une limite de 200 constatations s’appliquent. Les magasins shallow/alternate/promisor, les worktrees liés, les points de réanalyse, les sous-modules, les filtres ou encodages non vérifiés, les entrées illisibles et les plages non prises en charge ou vides sont refusés ou explicitement déclarés incomplets/non applicables. Un résultat admis mais incomplet bloque l’approbation jusqu’à une réexécution complète. Une réussite du moteur natif peut comporter des constatations consultatives ; l’absence de constatations ne prouve ni l’exactitude ni l’examen de la cible.
- `evidence=offscript` importe un enregistrement fourni par l’opérateur et lié au sceau exact. L’ancien format `commit` et `result` (`PASS` ou `FAIL`) reste pris en charge. Le `record` enrichi contient `base`, `head`, `exit_code`, et éventuellement `contract_sha256` et `adapter` (schema_version, gate, version, verdict et findings). Les empreintes réelles de l’enregistrement et de l’adaptateur sont distinguées des empreintes externes déclarées. L’adaptateur source indépendant de la tâche `scripts/offscript-checkwash-adapter.py --repo CHECKOUT --base BASE --head HEAD` émet le protocole OffScript v1 (allow/0, flag/1, error/2) ; les contrats de tâche ne sont pas pris en charge. Le résultat d’un contrôle ne constitue pas une approbation ; la provenance importée est fournie par l’opérateur et n’est pas vérifiée indépendamment. Aucun corpus en aveugle ni système de notation n’est inclus.
- Le volet des preuves propose les mêmes actions locales, dont CheckWash natif et la prise en compte des constatations. L’ouverture du volet, les conversations ordinaires, la relecture ou l’importation de preuves ne lancent jamais le moteur. Un contrôle en cours peut être annulé sans interrompre les travaux de conversation non liés.
- `evidence=export` écrit un **rapport local prêt pour PR** (Markdown) lié au commit scellé dans le dossier de la conversation, sous `delivery-guard-evidence/`. Ajoutez `{"preview": true}` pour consulter le rapport sans l'écrire. L'enregistrement exige `"expected_digest"`, le SHA-256 du rapport prévisualisé ; si les preuves ont changé depuis l'aperçu, l'enregistrement est refusé, rien n'est écrit et vous prévisualisez à nouveau le rapport modifié, de sorte que le fichier enregistré correspond exactement à ce que vous avez prévisualisé. Ajoutez `{"pull_request":12}` pour l'étiqueter pour une pull request ; sans cela, le fichier constitue le repli local épinglé au commit. Les jetons, secrets et chemins locaux absolus sont supprimés, mais le masquage fonctionne au mieux (best-effort) : prévisualisez le rapport et vérifiez-le avant de le partager. Rien n'est téléversé ni écrit sur GitHub.

**Tiroir Preuves de livraison (Delivery evidence).** Ouvrez-le à l'aide du bouton **Evidence** dans l'en-tête de la conversation ou via **View evidence** sur un reçu Delivery Guard. Il s'affiche à côté de la conversation, qui reste visible, dans les vingt langues et dans les quatre thèmes. Il indique si les preuves sont actuelles, obsolètes ou incomplètes, affiche le résultat de l'hôte (Captured ou le résultat d'examen lié) séparément de votre décision (En attente, Approuvé ou Rejeté), ainsi que les entrées scellées, avec les empreintes et le périmètre sous **Fingerprints & scope details**. Sous **Advisory checks** (marqué **Not approval**), vous pouvez exécuter la vérification d'intégrité des tests et joindre un enregistrement OffScript. Les boutons **Check current state**, **New seal...**, **Record approval...**, **Reject...** et **Export...** exécutent les mêmes actions locales que les commandes saisies au clavier ; **Export...** affiche un aperçu du rapport local prêt pour PR avant de l'enregistrer ou de le copier. L'approbation et le rejet n'ont lieu que lorsque vous les confirmez. **View evidence** sur un reçu ouvre le sceau propre à ce reçu ; sur un reçu d'examen, il ouvre le dernier sceau lié à cet examen. Les demandes et confirmations du tiroir sont liées à leur conversation et au sceau ou à l'examen sélectionné, de sorte que changer de conversation, de sceau ou d'examen n'affiche ni ne modifie jamais les preuves d'une autre conversation ou sélection. Sur un reçu d'examen qui n'a pas encore de sceau, **View evidence** affiche **No seal for this review** et présélectionne cet examen dans le formulaire de scellement, au lieu d'afficher un sceau ultérieur sans rapport. Avant le premier sceau, le tiroir liste les reçus d'examen auxquels un premier sceau peut se lier.

Les preuves restent dans la conversation où elles ont été scellées. Une empreinte prouve que le contenu n'a pas changé ; elle ne constitue pas une approbation.

### Versions et historique des publications

Une version est nommée `<upstream version>-win.<n>` et étiquetée `v<version>`. Par exemple, `0.1.3-win.3` est la troisième construction Windows de FreeHand v0.1.3.

| Version | Date | Principaux changements |
|---|---|---|
| 0.1.3-win.1 | 9 déc. 2026 | Première version Windows native de FreeHand v0.1.3, avec mise à jour depuis ce dépôt |
| 0.1.3-win.2 | 9 déc. 2026 | Zone de notification à la fermeture, À propos de Freehand DG, Paramètres → GitHub, installateur MCP, installateur de compétences. Correctifs : fenêtre cmd au démarrage, groupes de modèles en double, listes déroulantes illisibles, suppression de compétence |
| 0.1.3-win.3 | 9 déc. 2026 | Importer… envoie un `.zip` à l'installateur de compétences et refuse les fichiers binaires. La CI pilote la page Compétences |
| 0.1.3-win.4 | 9 déc. 2026 | **Aide → Manuel Freehand DG** (`F1`) et Paramètres → **Manuel Freehand DG** : ce manuel dans une visionneuse hors ligne avec diagrammes. Hébreu (עברית) dans Paramètres → Apparence → Langue |
| 0.1.4-win.1 | 9 déc. 2026 | Basé sur FreeHand v0.1.4 : correctif de sécurité du jeton dans un cookie, mathématiques et aperçu d'images, annulation conservant vos modifications. Le correctif Windows est porté sur les travailleurs MCP de la CLI intégrée ; `freehand acp` n'est pas encore disponible |
| 0.1.4-win.2 | 9 déc. 2026 | `freehand acp` (sessions ACP) fonctionne sous Windows. L'hébreu couvre désormais les menus de bureau, la zone de notification, les boîtes de dialogue et la fenêtre À propos, 138 chaînes d'interface supplémentaires et un manuel en hébreu (de droite à gauche dans la visionneuse) |
| 0.1.4-win.3 | 9 déc. 2026 | ACP : correction du délai d'écriture bloquante et des tests de processus, chemins et verrouillage sous Windows ; les deux suites ACP amont sont obligatoires en CI Windows. |
| 0.1.5-win.1 | 10 déc. 2026 | Basé sur FreeHand v0.1.5 : compaction de secours, sécurité des séquences d'échappement et meilleure copie à la souris dans le terminal, `~/.freehand` privé, correctifs MCP et annulation. Le correctif Windows est porté ; la vérification du dossier privé ne casse plus Windows ; hébreu pour la nouvelle note de compaction |
| 0.1.5-win.2 | 11 déc. 2026 | Version centrée sur l'interface : le Guide s'ouvre en sombre sans flash blanc, hébreu pour chaque chaîne, page de droite à gauche en hébreu, thèmes CAB Parchment et Omarchy (Tokyo Night) et fenêtre À propos repensée |
| 0.1.5-win.3 | 11 déc. 2026 | Mises à jour automatiques discrètes (vérification, téléchargement en arrière-plan, Redémarrer pour mettre à jour, installation à la fermeture) avec deux commutateurs dans Paramètres, et une fenêtre de mise à jour au lieu de boîtes de message. Le sélecteur de modèles en hébreu garde un espace après l'icône ; À propos est plus large sans bouton Fermer |
| 0.1.5-win.4 | 11 déc. 2026 | **Paramètres → Général → Démarrage** (démarrer agrandi, démarrer en plein écran) et meilleure conservation de la position de la fenêtre ; fenêtre **Nouveautés (What's new)** après une mise à jour et depuis **Aide → Nouveautés**, avec les changements du FreeHand d'origine et ceux de cette version pour chaque version depuis la vôtre ; mise à jour de ce manuel |
| 0.1.5-win.5 | 12 déc. 2026 | L'application vérifie désormais les mises à jour toutes les heures tant qu'elle est ouverte (au lieu de toutes les quatre heures) et au réveil. En coulisses : préparation des sources par overlay, vérifications d'identité des sources, outils de construction épinglés, publication d'abord en brouillon. Aucun changement dans le fonctionnement de l'application |
| 0.1.5-win.6 | 12 déc. 2026 | Durcissement de la sécurité : les serveurs MCP distants ne peuvent plus recevoir vos identifiants à une autre adresse ou en HTTP non chiffré, l'ajout d'un serveur MCP installe exactement ce que vous avez confirmé, importation de compétences plus stricte, secrets Windows uniquement dans le Gestionnaire d'informations d'identification, vérifications plus strictes des métadonnées de mise à jour et mentions plus claires indiquant que les installateurs ne sont pas signés. Aucune nouvelle fonctionnalité |
| 0.1.5-win.7 | 15 déc. 2026 | Le dépôt a été déplacé vers **adadp/freehand-windows** (les liens, À propos et l'adresse de mise à jour pointent désormais vers ce dépôt ; les installations existantes continuent de se mettre à jour). La fenêtre **Nouveautés** après une mise à jour est désormais la même fenêtre complète que **Aide → Nouveautés**, avec toutes les versions à gauche. Toutes les barres de défilement de l'application et de ses fenêtres adoptent le style fin et discret de la navigation des Paramètres. Aucun autre changement |
| 0.1.5-win.8 | 15 déc. 2026 | Barres de défilement fines sans flèches dans toute l'application. Dans **Nouveautés**, la barre de défilement des détails est collée au bord de la fenêtre et la liste des versions dispose de plus d'espace à côté de sa barre de défilement. Les thèmes à contraste élevé de Windows conservent leurs barres natives. |
| 0.1.6-win.1 | 20 déc. 2026 | Basé sur FreeHand v0.1.6. Ajoute Delivery Guard 0.3.0, les menus contextuels Windows et le rafraîchissement facultatif du cache Anthropic. Corrige les actions de dossier Windows et la détection des conversations nommées ou épinglées. |
| 0.1.6-win.2 | 22 déc. 2026 | Identité visuelle Freehand DG, icône Ribbon, aperçu Delivery Guard et examen du diff Git sélectionné, amélioration de la sélection de fichiers et des Changes de points de contrôle, brouillons de conversations nommés et installation facultative de Git for Windows. |
| 0.1.6-win.3 | 24 déc. 2026 | Visuel Ribbon de Freehand DG sur les écrans d'accueil, de fin et d'en-tête de Setup ainsi que sur les programmes Setup et de désinstallation. Delivery Guard Review accepte une connexion ChatGPT enregistrée et renouvelable dans son aperçu hors ligne et renouvelle un jeton d'accès expiré lors d'un Send explicite. Un examen conserve la connexion et le compte prévisualisés ; se déconnecter ou changer de connexion avant Send l'arrête au lieu d'utiliser un autre identifiant. L'identité d'installation, les dossiers, les raccourcis et le nom du fichier Setup restent inchangés. |
| 0.1.6-win.4 | 24 déc. 2026 | La page d'accueil affiche le slogan sur deux lignes « Give your AI agents a free hand. » / « Keep the final say. », avec le lettrage hébreu correspondant en hébreu. Le fichier Setup s'appelle `Freehand-DG-Windows-<version>-x64-Setup.exe` ; le programme de mise à jour accepte toujours l'ancien nom. Delivery Guard ajoute des commandes facultatives de preuves locales : empreintes SHA-256 des reçus, séparation du résultat de l'hôte et de l'approbation humaine, marquage des preuves obsolètes, rapport local prêt pour PR avec aperçu, vérifications locales d'intégrité des tests (expérimental) et enregistrements OffScript facultatifs fournis par l'opérateur. Un sceau peut être lié à un reçu d'examen Delivery Guard ; sinon il s'agit d'une capture d'état (`CAPTURED`). Les preuves incomplètes échouent en mode fermé. Un tiroir repliable Delivery evidence affiche les preuves à côté de la conversation. |
| [0.2.0-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.1) | 27 déc. 2026 | Basé sur Microsoft FreeHand v0.2.0 Preview avec ConPTY natif. DG utilise un profil `.freehand-dg` distinct. Les anciennes conversations restent en place sans importation automatique. |
| [0.2.0-win.2](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.2) | 28 déc. 2026 | L’interface, les manuels et les nouveautés sont disponibles en neuf langues. Les nouvelles installations utilisent par défaut un dossier distinct pour DG. Le programme d’installation vérifie si des processus DG sont en cours. |
| [0.2.1-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.1-win.1) | 2026-12-30 | Sécurité d’Undo, 13 langues, installateur signé numériquement et dossier d’acceptation indépendant. |
| 0.2.2-win.1 | 2026-12-30 | Migration vers Microsoft v0.2.2, 18 langues et stockage borné des points de restauration ; protections DG conservées. |
| 0.2.2-win.2 | 2026-12-31 | Liaison des revues Delivery Guard et attribution des décisions locales, prise en compte des constatations, preuves CheckWash et OffScript facultatives, correction des notes de mise à jour. |
| 0.2.2-win.3 | 2026-12-31 | Des reçus Delivery Guard plus clairs distinguent le résultat, la provenance exacte de la décision locale et la possibilité actuelle d’approuver. Les détails techniques restent disponibles et les lectures passives de l’état restent auditées sans encombrer la conversation. |
| 0.2.2-win.4 | 2027-01-01 | Ajout de l’arabe et du hindi : l’interface de bureau, les manuels, l’historique des versions, l’accessibilité et les illustrations d’accueil couvrent désormais 20 langues. Refonte de l’essai de Delivery Guard avec des cartes d’exemples identifiables, un meilleur espacement, le focus clavier et un style adapté au thème. Les commandes natives indisponibles pendant une boîte de dialogue modale sont désactivées puis restaurées à sa fermeture. |

### Où résident les données et les secrets

| Emplacement | Contenu |
|---|---|
| `%USERPROFILE%\.freehand-dg\` (ou `%FREEHAND_HOME%`) | Sessions, `config.json` (paramètres et serveurs MCP), `auth.json` (connexion aux modèles et clés), `skills\`, `AGENTS.md`, instantanés |
| Gestionnaire d'informations d'identification Windows, `Freehand/<NAME>` | Secrets enregistrés par l'installateur MCP. `config.json` ne contient que `${secret:NAME}` |
| Stockage propre à gh | Le jeton GitHub. Freehand DG le lit avec `gh auth token` si nécessaire |
| `%APPDATA%\Freehand (Unofficial Windows)\state.json` | Préférences de bureau : position de la fenêtre, raccourcis, `minimizeToTray` |

### Limites connues

- Le shell du modèle est Git Bash, où les chemins prennent la forme `/c/...`.
- Les serveurs MCP persistants redémarrent à chaque appel.
- ACP sous Windows écrit vers son client avec des écritures bloquantes, de sorte qu'un client qui cesse de lire peut le bloquer ; sous Linux et macOS, cela est détecté et l'agent s'arrête.
- Dans les terminaux compatibles avec les images du presse-papiers, Ctrl+V peut joindre une image lorsqu’aucun texte n’est collé. Les terminaux en couleurs vraies utilisent leurs couleurs prises en charge.
- L'installateur MCP exécute le code du serveur ; n'ajoutez donc que des serveurs auxquels vous faites confiance. Seuls les paquets stdio et les serveurs distants sont pris en charge, et une commande déduite d'un dépôt peut nécessiter des ajustements.
- Les installations winget peuvent demander l'autorisation de Windows, et Freehand DG peut nécessiter un redémarrage pour détecter un outil nouvellement installé.
- Consultez les notes de version GitHub pour connaître le statut de signature de votre version.
- Les boîtes de dialogue natives de récupération sont traduites mais disposées de gauche à droite (les mises à jour disposent de leur propre fenêtre). Les dates sont écrites à l'anglaise, et le modèle répond dans la langue dans laquelle il écrit.

---


**Confiance dans la distribution :** vérifiez les notes de version GitHub pour connaître le statut de signature de l'installateur ; ne supposez pas qu'il est signé. Les vérifications SHA-256 et SHA-512 vérifient l'intégrité par rapport à des métadonnées de version fiables, et non l'identité indépendante de l'éditeur. Les identifiants Windows utilisent le Gestionnaire d'informations d'identification ; le stockage en texte clair est réservé aux tests explicites. Les connexions MCP distantes transportant des identifiants exigent HTTPS, sauf pour la boucle locale.

## 3. Flux de travail recommandés

### 3.1 Travailler sur un dépôt GitHub

1. Connectez-vous une fois : Paramètres → **GitHub** → **Se connecter avec GitHub**. Saisissez le code affiché, puis choisissez **Configurer les identifiants Git**.
2. Clonez le dépôt dans un terminal, par exemple `git clone https://github.com/<owner>/<repo>`.
3. Dans l'application, choisissez **Fichier → Ouvrir un dossier…** (`Ctrl+O`) et sélectionnez le clone. Répondez à la question de confiance.
4. Démarrez une **Nouvelle conversation** dans ce projet et décrivez la tâche. Consultez le résultat dans **Changes**.
5. Utilisez le menu **Actions Git…** dans la vue d'ensemble de l'espace de travail pour commiter et pousser, ou **Commit, push & PR** pour ouvrir une pull request avec `gh`.

```mermaid
flowchart LR
    A["Paramètres → GitHub :<br/>connexion, configurer les identifiants Git"] --> B["git clone"]
    B --> C["Fichier → Ouvrir un dossier…"]
    C --> D["Nouvelle conversation :<br/>décrire la tâche"]
    D --> E["Examiner Changes"]
    E --> F["Actions Git… :<br/>Commit, push & PR"]
```

### 3.2 Ajouter un serveur MCP depuis le registre

1. Ouvrez Paramètres → **Serveurs MCP** et faites défiler jusqu'à **Ajouter depuis le registre / un dépôt**.
2. Tapez un nom ou collez une URL de dépôt GitHub, puis choisissez **Rechercher** et **Choisir** un résultat.
3. Sélectionnez le mode d'exécution sous **Exécuter avec (Run with)** et remplissez les paramètres listés.
4. Choisissez **Examiner et ajouter…**. Vérifiez la commande exacte et la source, puis **Ajouter et tester**.
5. Dans une nouvelle conversation, demandez au modèle d'utiliser le serveur. Il liste lui-même les outils du serveur.

### 3.3 Installer et utiliser une compétence

1. Ouvrez Paramètres → **Compétences** → **Installer…**.
2. Choisissez **Choisir un .zip…** et sélectionnez le `.zip` de la compétence, ou collez une URL GitHub et choisissez **Lire (Read)**.
3. Dans l'aperçu, cochez les compétences souhaitées et choisissez **Installer**. Si vous avez utilisé **Importer…** avec un `.zip`, vous obtenez le même aperçu.
4. Dans une conversation, tapez `/android-kotlin` pour demander au modèle d'utiliser la compétence. Ou décrivez simplement une tâche Android, et le modèle lira la compétence lorsqu'elle correspond.
5. Pour la supprimer plus tard, utilisez **Supprimer…** à côté de la compétence. Cela supprime tout son dossier après confirmation.

```mermaid
flowchart TD
    A["Paramètres → Compétences"] --> B{"Source"}
    B -- "zip" --> C["Installer… → Choisir un .zip…"]
    B -- "URL GitHub" --> D["Installer… → coller l'URL → Lire"]
    C --> E["Aperçu : cocher les compétences"]
    D --> E
    E --> F["Installer"]
    F --> G["Conversation : /android-kotlin<br/>ou décrire la tâche"]
```

### 3.4 Boucle d'examen et de correction

Freehand DG ne demande pas confirmation avant d'exécuter des commandes. Vous gardez le contrôle en examinant le diff et en annulant les tours.

1. Demandez une modification, par exemple « Ajoute des tests pour le parseur ».
2. À la fin du tour, ouvrez **Changes** (la puce dans l'en-tête) pour voir ce qui a changé.
3. Sur un fichier, choisissez **Commentaire / retour** et décrivez ce qui devrait être différent. Cela s'ajoute à votre brouillon. Ajoutez d'autres commentaires, puis envoyez.
4. Si un tour s'est mal passé, utilisez **Annuler ces changements (Undo these)** ou **Rétablir ce fichier… (Revert this file…)**.
5. Répétez jusqu'à ce que le diff vous convienne, puis effectuez un commit.

### 3.5 Rester à jour

1. Ne faites rien : l'application vérifie discrètement 15 secondes après son démarrage puis toutes les heures tant qu'elle est ouverte, et télécharge une nouvelle version en arrière-plan (les deux commutateurs se trouvent dans Paramètres → **Général** → **Mises à jour**). Pour vérifier immédiatement, utilisez **Aide → Rechercher des mises à jour…**.
2. Lorsque le téléchargement est prêt, une notification au-dessus du pied de la barre latérale indique **Mise à jour prête**. Choisissez **Redémarrer pour mettre à jour**, ou quittez Freehand DG après avoir terminé votre travail : la mise à jour s'installe si le service en arrière-plan peut s'arrêter en toute sécurité. Enregistrez d'abord vos brouillons et votre travail. Si les téléchargements automatiques sont désactivés, la notification indique **Mise à jour disponible** et propose **Télécharger**.
3. Après la mise à jour, **Nouveautés (What's new)** s'ouvre une fois, listant chaque version avec la plus récente sélectionnée. Rouvrez-la à tout moment depuis **Aide → Nouveautés**.
4. Vérifiez la version dans **Aide → À propos de Freehand DG**.

---

## 4. Dépannage

| Problème | Que tenter |
|---|---|
| SmartScreen affiche un avertissement à propos de l'installateur | Vérifiez le statut de signature et le SHA-256 de la version. Arrêtez-vous s'ils ne correspondent pas ou si votre organisation bloque l'installateur. |
| « Git for Windows' bash.exe was not installed » | Installez Git for Windows ou définissez `FREEHAND_BASH` sur le chemin complet de son `bash.exe` |
| Un nouvel outil installé avec winget est introuvable | Redémarrez Freehand DG afin qu'il prenne en compte le nouveau PATH |
| Un serveur MCP a été ajouté mais ne répond pas | Vérifiez ses paramètres à l'étape d'examen et assurez-vous que Node.js, uv ou Docker est installé. Supprimez-le dans Paramètres → **Serveurs MCP** puis ajoutez-le à nouveau |
| Le serveur MCP GitHub ne s'active pas | Connectez-vous d'abord dans Paramètres → **GitHub**. Si un autre serveur s'appelle `github`, supprimez-le |
| Freehand DG s'ouvre agrandi ou en plein écran alors que vous ne le souhaitez pas | Désactivez Paramètres → **Général** → **Démarrage**. `F11` quitte le plein écran et quitter l'agrandissement rend à la fenêtre sa taille précédente |
| La fenêtre Nouveautés réapparaît, ou vous souhaitez la rouvrir | Elle apparaît une fois après une mise à jour, ou à nouveau si vous avez coché **Afficher à nouveau au prochain lancement** avant de la fermer. Ouvrez-la à tout moment depuis **Aide → Nouveautés** |
| La fenêtre a disparu lorsque vous l'avez fermée | Elle est dans la zone de notification (activé par défaut). Cliquez sur l'icône de la zone de notification, ou désactivez Paramètres → **Général** → **Réduire dans la zone de notification à la fermeture** |
| Le modèle a modifié des fichiers que vous ne vouliez pas toucher | Utilisez **Annuler ces changements (Undo these)**, **Rétablir ce fichier… (Revert this file…)** ou revenez en arrière avant l'un de vos messages |

---

*Édition communautaire Windows maintenue par ADADP AI. Non affilié à Microsoft.*
