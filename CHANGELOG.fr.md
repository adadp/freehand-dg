# Journal des modifications

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

Changements apportés à la version Windows non officielle. Les changements propres au projet amont figurent dans le [journal des modifications de FreeHand](https://github.com/microsoft/FreeHand/blob/main/CHANGELOG.md). Les versions suivent le format `<upstream>-win.<n>` (voir le README).

## [0.2.2-win.4] - 2027-01-01

- Ajout de l’arabe et du hindi : l’interface de bureau, les manuels, l’historique des versions, l’accessibilité et les illustrations d’accueil couvrent désormais 20 langues.
- Refonte de l’essai de Delivery Guard avec des cartes d’exemples identifiables, un meilleur espacement, le focus clavier et un style adapté au thème. Les commandes natives indisponibles pendant une boîte de dialogue modale sont désactivées puis restaurées à sa fermeture.
- La fenêtre À propos présente Freehand DG comme une édition Windows indépendante maintenue par ADADP AI LTD, avec attribution à Microsoft et mention de la non-affiliation.

## [0.2.2-win.3] - 2026-12-31

- Des reçus Delivery Guard plus clairs distinguent le résultat, la provenance exacte de la décision locale et la possibilité actuelle d’approuver. Les détails techniques restent disponibles et les lectures passives de l’état restent auditées sans encombrer la conversation.
- Préserve la revue exacte sélectionnée et les champs du formulaire après une erreur. Les preuves sont actualisées au retour du focus et lors des changements détectés ; la date de dernière vérification est affichée et l’approbation désactivée lorsque l’actualité est inconnue. Les refus d’approbation liée à la revue et les protections de restauration existants restent inchangés.
- Git et Evidence partagent un seul emplacement latéral visible. Revoir mes changements ouvre le parcours existant de revue explicite des diffs. Un avertissement Commit non bloquant présente les faits enregistrés et la couverture non vérifiée ; il ne lance pas de nouvelle analyse dans la confirmation, ne prouve pas la couverture des segments du diff et n’impose pas de politique de livraison.
- Ajoute des simulations guidées facultatives et clairement identifiées pour le code modifié et les attentes de test modifiées, sans appel au modèle, modification de projet ni décision enregistrée. Les dix-huit langues, quatre thèmes et commandes locales de preuve existantes restent pris en charge.
- Annuler et le retour en arrière avec restauration des fichiers refusent désormais toute l’opération lorsqu’une suppression précédemment enregistrée doit être restaurée mais qu’un fichier de remplacement est exclu par les règles de capture actuelles. Le fichier de remplacement, les autres fichiers, la conversation et l’historique des points de contrôle restent intacts ; déplacer l’obstacle permet la restauration.

## [0.2.2-win.2] - 2026-12-31

- L’approbation liée à une revue attend désormais la capture initiale bornée de l’espace de travail et exige des observations initiale, finale et au moment du scellement complètes et cohérentes. L’entrée du modèle, l’espace de travail observé et le périmètre scellé restent distincts ; les preuves absentes ou modifiées entraînent un refus d’approbation.
- Les décisions locales lient le sceau exact, la revue, l’empreinte des preuves, l’heure UTC, l’origine de l’action locale et les enregistrements consultatifs. L’identité de l’opérateur n’est pas authentifiée indépendamment. Prendre en compte une constatation ne constitue ni sa résolution ni une approbation.
- Ajoute CheckWash 0.13.2 natif facultatif pour une plage Git propre, commitée et explicitement sélectionnée, ainsi qu’un adaptateur/import OffScript indépendant de la tâche. Les résultats restent consultatifs et locaux ; les contrôles incomplets bloquent l’approbation, et l’absence de constatations n’établit pas l’examen de la cible.
- Le programme de mise à jour Windows associe les notes de version à la version cible réelle, affiche l’intégralité du contenu dans la langue pertinente et des détails communs sous forme de texte inerte et lisible, et distingue clairement les versions installée et téléchargée. Les protections existantes de signature, d’annulation et de coexistence restent en place.

## [0.2.2-win.1] - 2026-12-30

- Rebasage sur Microsoft FreeHand 0.2.2 Preview : conservation des résultats d’outils, améliorations des connexions, de l’authentification et du terminal, et correctifs de sécurité amont. Le profil et l’identité indépendants de DG et le caractère facultatif de Delivery Guard sont conservés.
- Ajout du chinois traditionnel, de l’indonésien, du turc, de l’ukrainien et du vietnamien. Interface, commandes Windows natives, manuels, historique des versions, accessibilité et lettrages manuscrits d’accueil prennent en charge dix-huit langues, dont l’hébreu et le néerlandais.
- Les instantanés excluent les téléchargements partiels courants et les fichiers de plus de 10 MiB. Le budget de contenu modifié est de 100 MiB pour un tour entier ; un espace disque insuffisant peut empêcher un point de restauration. Historique limité à 100 points par session et expirant après 30 jours sans nouvelle limite enregistrée.
- DG conserve l’admission par des poignées de fichiers vérifiées, la protection des chemins ignorés et contre leur divulgation, les contrôles de restauration historiques et la restauration depuis le contenu préparé. Un point supprimé ou expiré n’est pas un point consommé avec succès ; une couverture insuffisante impose un refus avant toute modification des fichiers ou de l’historique de conversation.
- Le retour en arrière limité à la conversation n’attend pas l’analyse des fichiers. La fermeture complète explicite enregistre les brouillons et arrête un service inactif ; les tâches ou terminaux actifs la bloquent. La zone de notification, le programme de mise à jour et l’identité d’installation distincte de DG sont conservés.
- L’intégrité des approbations Delivery Guard, la liaison aux revues, la fiabilité au premier essai, l’acquittement des avis et les intégrations expérimentales restent des chantiers distincts ; cette version ne prétend pas les résoudre.

## [0.2.1-win.1] - 2026-12-30

- Rebasé sur Microsoft FreeHand 0.2.1 Preview. Freehand DG conserve son dossier de données Windows distinct, ses menus natifs, son flux de mises à jour, ses neuf langues et les limites existantes de Delivery Guard.
- Ajoute le coréen, le portugais brésilien, le polonais et le néerlandais aux neuf langues existantes. L’interface, les menus et boîtes de dialogue natifs de Windows, les libellés d’accessibilité, les manuels, l’historique des versions et les slogans manuscrits de bienvenue prennent désormais en charge treize langues. Le sélecteur affiche toujours le nom de la langue dans celle-ci, suivi de son nom anglais.
- Annuler ou remonter dans l'historique avec restauration des fichiers protège les fichiers ignorés préexistants si les règles Git ou la branche changent. La vue des modifications par défaut n'expose pas leur contenu. Un point de contrôle ancien dépourvu de preuves suffisantes préserve les fichiers ambigus ou refuse la restauration ; sans fin de tour enregistrée, la restauration est refusée. Sauvegardez vos fichiers et examinez les changements proposés avant de restaurer.
- Si les points de contrôle nécessaires ou le contenu enregistré sont indisponibles, la restauration des fichiers est refusée avant toute modification des fichiers ou de l’historique de conversation. Les points de contrôle peuvent dépendre d’objets Git du projet susceptibles de disparaître lors du nettoyage du dépôt ; ils ne constituent pas une sauvegarde.
- Une capture de l'espace de travail qui détecte un état Git ou un inventaire incohérent reste non vérifiée. Des preuves incomplètes, périmées ou divergentes ne peuvent toujours pas être approuvées. Cette version de sécurité ne promet ni une hausse des approbations au premier essai ni une identité d'opérateur authentifiée de façon indépendante.
- Sous Windows, l’attente du point de contrôle est limitée à dix secondes. Les points de contrôle terminés et légitimement consommés par une restauration réussie ne bloquent plus une annulation normale ultérieure. Si l’historique de restauration ne peut pas être finalisé, toute nouvelle restauration de fichiers est refusée ; les fichiers ou l’historique de conversation ont peut-être déjà changé. Vérifiez l’espace de travail et l’historique avant une nouvelle annulation ; ne répétez pas la restauration.
- Un push vise normalement le nom de la branche actuelle sur le dépôt distant sélectionné, même si elle suit une branche de nom différent. Les réglages upstream ou tracking explicites sont respectés. Les confirmations Push et de pull request affichent la destination précise, et Pull affiche la branche suivie.

## [0.2.0-win.2] - 2026-12-28

- Ajout du français, de l’allemand, de l’italien, du japonais, du russe et de l’espagnol, en plus de l’anglais, de l’hébreu et du chinois simplifié. Choisissez votre langue dans Paramètres → Apparence. L’hébreu conserve une disposition de droite à gauche ; les autres langues sont affichées de gauche à droite. Le sélecteur de langue affiche toujours le nom de chaque langue dans sa langue d’origine, suivi de son nom en anglais, quelle que soit la langue active.
- Localisation de l’interface, des menus Windows, de la zone de notification, des boîtes de dialogue, des mises à jour et des messages de Delivery Guard dans les neuf langues, y compris les messages dynamiques avec des nombres et des noms de fichiers. Les commandes littérales, données des projets, identifiants et empreintes des preuves restent inchangés ; choisir une langue ne change pas le modèle sélectionné et n’autorise aucune action.
- Le slogan d’accueil utilise des illustrations SVG manuscrites ou calligraphiques adaptées à chaque écriture, en accord avec le texte du site, dans les neuf langues et les quatre thèmes. Ces illustrations sont fournies localement et ne nécessitent ni installation de police ni chargement de police à distance.
- Les manuels complets et l’historique des versions dans Nouveautés sont disponibles dans les neuf langues. Aide → Manuel de Freehand DG (F1) ouvre le guide de la langue sélectionnée ; si celui-ci est absent, l’application signale explicitement qu’elle affiche la version anglaise. Les journaux des modifications en Markdown localisés complètent le journal de référence en anglais.
- Cette édition reste basée sur Microsoft FreeHand v0.2.0 Preview. Git for Windows est requis ; le dossier de données indépendant de Freehand DG (%USERPROFILE%\.freehand-dg), l’identité de l’application, le système de mise à jour de production et les règles de Delivery Guard 0.3.0 restent inchangés. Delivery Guard est facultatif et désactivé par défaut. L’installateur reste non signé jusqu’à la validation et la mise en service d’Azure Artifact Signing.
- Les nouvelles installations par utilisateur utilisent %LOCALAPPDATA%\Programs\freehand-dg, séparément de Microsoft FreeHand. Setup préserve les chemins DG dédiés valides, refuse les destinations occupées ou mixtes et les processus DG actifs, et peut remplacer l'enregistrement win.1 manquant vérifié sans supprimer de profil.
- Le F du ruban avec son bouclier est agrandi pour correspondre à la hauteur du F original de FreeHand dans la barre latérale, l'accueil et l'animation de démarrage, en conservant la transition fluide.
- Renforce l’attribution à ADADP AI LTD pour ses contributions originales à Delivery Guard, aux améliorations Windows, à la localisation et à la documentation. Les distributions source et installées conservent les mentions MIT de Microsoft et d’ADADP ; le crédit visible recommandé est facultatif. Les conditions de la licence MIT et les droits des tiers restent inchangés.

## [0.2.0-win.1] - 2026-12-27

Basé sur [Microsoft FreeHand v0.2.0 Preview](https://github.com/microsoft/FreeHand/blob/v0.2.0/CHANGELOG.md).

- Important pour les mises à niveau : Freehand DG 0.2.0-win.1 utilise `%USERPROFILE%\.freehand-dg`, distinct du dossier `%USERPROFILE%\.freehand` de Microsoft FreeHand. La mise à niveau depuis d'anciennes versions de DG démarre avec un profil de données neuf, sauf si le nouveau dossier existe déjà. Les anciennes conversations, brouillons, compétences, paramètres et données de connexion ne sont ni déplacés ni supprimés. Seuls la langue et le thème enregistrés de l'application de bureau sont repris dans un dossier DG par défaut inexistant ; les paramètres existants du nouveau dossier et les profils définis par remplacement explicite ne sont pas écrasés. Une liste de conversations vide ne signifie pas que des données ont été perdues. Conservez votre ancien dossier et votre sauvegarde. Une variable `FREEHAND_HOME` explicite remplace l'emplacement par défaut ; ne faites pas pointer les deux éditions vers le même dossier de données. Avant la mise à niveau, exportez séparément les conversations HTML et les rapports de preuves scellés à titre de référence, et sauvegardez l'ancien profil. Il n'existe pas d'importation automatique. Consultez le manuel pour les instructions de retour arrière en toute sécurité.
- Recalé sur Microsoft FreeHand v0.2.0 Preview. Conserve l'identité autonome de l'application de bureau DG, son programme de mise à jour, l'interface anglais/hébreu et les quatre thèmes. Git for Windows reste requis ; le terminal utilise le ConPTY natif en amont au lieu de pywinpty.
- Delivery Guard 0.3.0 reste facultatif et désactivé par défaut, avec un Review borné, des commandes Work/Verify déterministes en ligne et des preuves locales. Le raisonnement persistant (Persistent reasoning) n'est pas pris en charge pour le Review borné. Le rafraîchissement payant du cache Anthropic reste désactivé par défaut et est exclu de Delivery Guard.
- Harmonise la détection des conversations Windows, les vues Changes et Undo de l'espace de travail, Git, les pièces jointes, l'état de préparation de la page d'accueil, la localisation, les utilitaires de bureau et les changements de sécurité en amont. Corrige deux assertions toujours vraies dans les tests de preuves. L'illustration d'accueil en hébreu utilise Gveret Levin avec AI dans l'ordre gauche-droite.
- Non signé tant qu'Azure Artifact Signing n'est pas validé et opérationnel. OffScript reste un pilote distinct ; une localisation plus large fait l'objet d'un chantier distinct.

## [0.1.6-win.4] - 2026-12-24

Basé sur Microsoft FreeHand v0.1.6.

- La page d'accueil d'une nouvelle conversation affiche le slogan sur deux lignes « Give your AI agents a free hand. » / « Keep the final say. » dans le lettrage dégradé existant. En hébreu, elle affiche « תנו לסוכני ה־AI שלכם יד חופשית. » / « המילה האחרונה היא שלכם. », et le changement de langue bascule le lettrage.
- Le fichier d'installation Windows est désormais `Freehand-DG-Windows-<version>-x64-Setup.exe`, accompagné de son `.blockmap` correspondant. Le programme de mise à jour de 0.1.6-win.3 accepte à la fois ce nom et l'ancien nom `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`. Mise à niveau vers 0.1.6-win.4 : 0.1.6-win.3 se met à jour automatiquement vers 0.1.6-win.4. Les versions 0.1.6-win.2 et antérieures ne peuvent pas se mettre à jour automatiquement à travers ce renommage du fichier Setup : exécutez manuellement `Freehand-DG-Windows-0.1.6-win.4-x64-Setup.exe` (la mise à niveau sur place conserve le dossier d'installation et les paramètres existants), ou mettez d'abord à jour vers 0.1.6-win.3 puis laissez-la se mettre à jour automatiquement. La construction Windows teste les deux mises à niveau manuelles sur place, 0.1.6-win.3 vers 0.1.6-win.4 et 0.1.6-win.2 vers 0.1.6-win.4, avec un brouillon et des préférences de bureau préparés avant Setup puis vérifiés ensuite. L'identifiant d'application, les dossiers de profil, les noms de l'exécutable et du désinstalleur, le dossier d'installation et l'éditeur (Publisher) restent inchangés.
- Delivery Guard ajoute des commandes de preuves locales facultatives et explicitement invoquées (`/adadp-delivery-guard DG/1 evidence=...`). Elles sont locales et déterministes, n'appellent jamais de modèle et laissent l'acceptation sur HOLD.
- `evidence=seal` enregistre les empreintes SHA-256 de l'exigence, de la révision examinée (commit Git, modifications de l'arbre de travail et fichiers listés), du périmètre et des exclusions. Avec `"review": "<run>"`, il se lie à un reçu d'examen Delivery Guard et enregistre l'identifiant de ce reçu, l'entrée exacte de l'examen et le résultat d'examen de l'hôte (preuve d'examen liée). Sans reçu d'examen, il s'agit d'une capture d'état autonome, et son résultat hôte est `CAPTURED`, jamais `FINISHED`. Le résultat de l'hôte et la décision humaine sont enregistrés séparément ; `evidence=approve` enregistre votre décision et refuse d'approuver des preuves obsolètes.
- `evidence=status` et les reçus de preuves ultérieurs marquent les preuves comme obsolètes lorsque le commit, les modifications de l'arbre de travail, un fichier examiné ou l'exigence diffère de ce qui a été scellé.
- `evidence=export` écrit un **rapport local prêt pour PR** (Markdown) lié au commit scellé, étiqueté pour une pull request lorsque vous indiquez son numéro. Il ne s'agit pas d'une intégration GitHub PR Artifacts : rien n'est téléversé ni écrit sur GitHub. Le masquage des secrets et des chemins locaux fonctionne au mieux (best-effort) ; prévisualisez donc le rapport (`{"preview": true}` ou **Export...** dans le tiroir) et vérifiez-le avant de le partager.
- `evidence=checkwash` exécute les **vérifications locales d'intégrité des tests (expérimental)** facultatives : tests ignorés, assertions tautologiques ou toujours vraies, assertions supprimées ou affaiblies, valeurs attendues modifiées dans les assertions (par exemple `0042` remplacé par `42`) et tests sans assertions. Les résultats sont `NO_FINDINGS`, `FINDINGS`, `NOT_RUN` ou `INCOMPLETE` ; l'absence de constatations ne prouve pas que les tests sont corrects, et l'intégration réelle de CheckWash n'est pas encore évaluée.
- `evidence=offscript` joint un enregistrement OffScript facultatif fourni par l'opérateur avec son SHA-256, son lien de commit et son résultat réussite/échec, et le marque comme obsolète lorsqu'il appartient à un autre commit. Il s'agit d'un enregistrement facultatif fourni par l'opérateur ; sa provenance n'est pas vérifiée de manière indépendante. OffScript lui-même n'est pas exécuté ; un adaptateur est reporté à win.5. Aucun corpus externe n'est intégré.
- L'hôte observe l'état de l'espace de travail (Git `HEAD`, condensat des modifications de l'arbre de travail et condensat des fichiers du projet) autour du début d'un examen Delivery Guard puis à sa fin. Ces captures s'exécutent en arrière-plan, en dehors du délai imparti de Delivery Guard : elles ne retardent jamais l'armement du minuteur, l'annulation de l'examen ni l'affichage du reçu d'expiration. Elles représentent l'état de l'espace de travail observé par l'hôte, conservé séparément du texte effectivement examiné (l'entrée exacte de l'examen soumise au modèle, enregistrée sur le reçu d'examen). Lorsque `evidence=seal` se lie à ce reçu, il compare l'état du projet au moment du scellement avec cet instantané pris au moment de l'examen. Si le projet a changé entre l'examen et le scellement (par exemple la révision A a été examinée puis le fichier a été modifié en B avant le scellement), le sceau est marqué **divergent par rapport à l'examen (diverged from the review)** : il reste obsolète, n'est pas affiché comme actuel pour cet examen et ne peut pas être approuvé comme un examen achevé de celui-ci. Si l'état de l'espace de travail observé par l'hôte au début ou à la fin de l'examen est manquant, indisponible ou n'était pas terminé lors du scellement des preuves, la liaison n'est pas vérifiée et les preuves sont incomplètes. Une capture de début d'examen ne compte comme état au moment de l'examen que si elle s'est terminée avant l'envoi de l'examen au modèle : l'hôte enregistre la chronologie de la capture par rapport à l'envoi et à l'achèvement, et une capture terminée plus tard (par exemple après la fin de l'examen) constitue une observation retardée, jamais un état vérifié au moment de l'examen ; la liaison n'est donc pas vérifiée et l'approbation en tant qu'examen achevé de cette révision est refusée. Le texte exact soumis reste lié indépendamment. Le tiroir et le rapport séparent le **texte effectivement examiné** (soumis au modèle), l'**état de l'espace de travail observé par l'hôte** autour de l'examen et l'**état du projet au moment du scellement** (capturé plus tard, lors du scellement des preuves).
- Politique d'approbation (échec fermé / fail closed) : l'approbation est refusée tant que le sceau est obsolète, divergent par rapport à son examen ou incomplet, ainsi que tant que la dernière vérification consultative enregistrée (les vérifications locales d'intégrité des tests) est incomplète, jusqu'à ce que cette vérification soit relancée sans être incomplète. Une vérification consultative jamais exécutée ne bloque pas l'approbation. Une vérification consultative incomplète reste marquée incomplète lors des actualisations d'état. L'approbation est toujours une décision humaine.
- L'enregistrement d'un rapport exige `expected_digest`, le SHA-256 du rapport prévisualisé. Si les preuves ont changé depuis l'aperçu, l'enregistrement est refusé, rien n'est écrit et le rapport doit être prévisualisé à nouveau ; le fichier enregistré correspond exactement aux octets prévisualisés.
- **View evidence** sur un reçu ouvre le sceau propre à ce reçu ; sur un reçu d'examen, il ouvre le dernier sceau lié à cet examen. Chaque demande et confirmation du tiroir est liée à sa conversation et au sceau ou à l'examen sélectionné, de sorte qu'une réponse retardée ou une confirmation après un changement de conversation, de sceau ou d'examen n'affiche ni ne modifie jamais les preuves d'une autre conversation ou sélection. Sur un reçu d'examen qui n'a pas encore de sceau, **View evidence** affiche **No seal for this review** et présélectionne cet examen dans le formulaire de scellement au lieu d'afficher un sceau ultérieur sans rapport. Avant le premier sceau, le tiroir liste les reçus d'examen auxquels un premier sceau peut se lier.
- Les preuves échouent en mode fermé (fail closed) : une lecture Git échouée, ou un fichier de test manquant, illisible ou non UTF-8, est enregistré comme **incomplet (incomplete)** au lieu d'un diff vide ou d'un fichier ignoré, et des preuves incomplètes ne peuvent pas être approuvées. L'obsolescence d'un résultat d'intégrité des tests compare le condensat enregistré de l'arbre de travail ainsi que le commit.
- Un tiroir repliable **Delivery evidence** s'ouvre depuis le bouton **Evidence** dans l'en-tête de la conversation ou depuis **View evidence** sur un reçu Delivery Guard. Il laisse la conversation visible à côté, en anglais et en hébreu et dans les quatre thèmes. Il indique si les preuves sont actuelles, obsolètes ou incomplètes, affiche le résultat de l'hôte séparément de votre décision (en attente, approuvé ou rejeté), regroupe les empreintes et les détails de périmètre sous **Fingerprints & scope details**, et propose les vérifications consultatives, **Check current state**, **New seal...**, **Record approval...**, **Reject...** et **Export...**. Le chat ordinaire et les commandes de preuves saisies au clavier fonctionnent comme avant ; l'approbation est toujours une décision humaine.

## [0.1.6-win.3] - 2026-12-24

Basé sur Microsoft FreeHand v0.1.6.

- Setup affiche désormais le visuel Ribbon de Freehand DG : les pages d'accueil et de fin utilisent une barre latérale Freehand DG, les autres pages de l'assistant utilisent un en-tête Freehand DG, et les programmes Setup et de désinstallation portent l'icône Ribbon. Les titres de l'assistant, les pages et le nom d'affichage installé indiquent Freehand DG.
- Une nouvelle installation par utilisateur utilise désormais par défaut `%LOCALAPPDATA%\Programs\Adadp\Freehand-DG`. Une installation existante conserve son dossier enregistré (par exemple `%LOCALAPPDATA%\Programs\Freehand (Unofficial Windows)` depuis 0.1.6-win.2) et se met à niveau sur place.
- L'identifiant d'application, les dossiers de profil, le nom de l'exécutable, le nom du fichier de désinstallation, le nom du fichier Setup et le flux de mise à jour restent inchangés, de sorte qu'une installation existante conserve ses données et ses raccourcis.
- Le programme de mise à jour accepte l'installateur aussi bien sous le nom publié `Freehand-Unofficial-Windows-<version>-x64-Setup.exe` que sous `Freehand-DG-Windows-<version>-x64-Setup.exe`, et rejette tout autre nom de fichier. Cette version publie encore l'ancien nom.
- Delivery Guard Review accepte une connexion ChatGPT enregistrée et renouvelable dans son aperçu hors ligne, en cohérence avec Paramètres. Un envoi explicite (Send) renouvelle un jeton d'accès expiré ou manquant ; si le renouvellement échoue, l'examen s'arrête sur HOLD et vous demande de réessayer ou de vous reconnecter.
- Un examen conserve la connexion et le compte affichés dans son aperçu. Se déconnecter, changer de compte ou modifier les paramètres de connexion entre l'aperçu et Send s'arrête sur HOLD au lieu de basculer sur un autre identifiant.
- Les changements de connexion ChatGPT et les renouvellements de jetons issus du chat ordinaire et de Delivery Guard sont sérialisés, afin qu'un renouvellement ne restaure jamais un compte déconnecté et ne consomme jamais deux fois le même jeton de rafraîchissement.
- Le programme d'installation Windows reste non signé tant que Microsoft Azure Artifact Signing n'est pas validé et vérifié.

## [0.1.6-win.2] - 2026-12-22

Basé sur Microsoft FreeHand v0.1.6. Freehand DG est l'édition Windows maintenue de manière indépendante.

- Le dépôt et le programme de mise à jour en production migrent vers `adadp/freehand-dg`. L'identité d'installation, les chemins de profil et le nommage du fichier Setup restent inchangés pour les mises à niveau.
- Les nouvelles installations proposent une action facultative et décochée par défaut d'installation de Git for Windows. Git et Git Bash sont requis ; les mises à jour et les installations silencieuses ne lancent jamais de téléchargement de Git.
- Les manuels en anglais et en hébreu expliquent les choix recommandés lors de l'installation de Git Setup.
- Restaure le lettrage original de Microsoft FreeHand et l'animation de trait de plume, avec une transition vers le visuel Ribbon et le logotype Freehand DG.
- La saisie de la commande slash Delivery Guard ouvre l'aide de la commande sans rien envoyer ; une nouvelle conversation peut être nommée et enregistrée avant tout envoi.
- Le bouclier Delivery Guard s'ouvre sur le Probe sans inférence. Le compositeur affiche l'itinéraire réel ainsi qu'un aperçu explicite de ce qui sera envoyé.
- Des reçus d'hôte structurés et une action explicite Review selected diff distinguent les preuves locales de la sortie du modèle.
- Git conserve les fichiers sélectionnés lors des actualisations ; les Changes de points de contrôle sont distingués des changements Git, y compris dans les états indisponible et vide.
- Libellés de copie et de déplacement plus clairs, tout en conservant la même sémantique pour les projets et les fichiers.
- Freehand DG adopte une nouvelle icône Ribbon et une nouvelle identité visuelle, conserve l'identité d'installation existante et migre les raccourcis gérés éligibles sans écraser les liens non liés.

## [0.1.6-win.1] - 2026-12-20

Basé sur [Microsoft FreeHand v0.1.6](https://github.com/microsoft/FreeHand/releases/tag/v0.1.6). Il s'agit du portage Windows non officiel ; aucune version v0.1.5-win.9 distincte n'a été publiée.

- Conserve le durcissement en amont de la v0.1.6 sur les identifiants, les redirections, Git et les dépendances tout en préservant l'isolation des instantanés sous Windows.
- Delivery Guard 0.3.0 reste désactivé par défaut, avec un Probe explicite, un Review borné et des commandes Work et Verify déterministes en ligne.
- Le rafraîchissement payant du cache Anthropic est désactivé par défaut sous Windows. Les sessions ordinaires peuvent l'activer volontairement via la configuration ; les tours protégés ne l'utilisent jamais.
- Changes, l'annulation individuelle de fichier (Revert) et Undo préservent la conversation active et distinguent les erreurs d'actualisation d'une liste vide.
- L'état de préparation des connexions et l'actualisation en arrière-plan préservent la navigation de projet en attente ; Apparence se met à jour lors du basculement entre l'anglais et l'hébreu.
- Inclut les menus contextuels Windows, des barres de défilement fines cohérentes et les guides en anglais et en hébreu mis à jour.

### Corrigé
- **Mise à jour logicielle.** Le volet des notes de version utilise la barre de défilement fine partagée, dégagée du bord arrondi de la carte. Il conserve sa position de défilement pendant la progression du téléchargement.
- Le bouclier Delivery Guard à côté de Attach ouvre un panneau avec des exemples, des limites et les actions Copy ou Insert sans risque pour le brouillon. Il n'envoie jamais de message.
- Correction du placement des reçus Guard dans les pages d'historique ainsi que des commandes d'image et Git en miroir en hébreu.
- Open working folder affiche le dossier de travail de la conversation active dans l'Explorateur de fichiers Windows.
- Les conversations que vous nommez ou épinglez sont conservées dans l'historique et peuvent être retrouvées sans envoyer de message. Cela s'applique également aux noms déjà enregistrés.
- Git Changes affiche le texte des fichiers non suivis en ligne et conserve la sélection de fichier et de diff la plus récente.
- Save a Copy, project Copy et confirmed Move acceptent les chemins absolus de lecteurs Windows, y compris avec des espaces et des caractères hébreux.

## [0.1.5-win.8] - 2026-12-15

Toujours basé sur FreeHand v0.1.5. Cette version corrige le style et la mise en page des barres de défilement.

### Corrigé
- **Barres de défilement.** Des barres de défilement fines et sans flèches s'affichent désormais dans toute l'application et dans ses propres fenêtres, et plus seulement dans Paramètres. Les thèmes à contraste élevé de Windows conservent leurs barres de défilement natives.
- **Nouveautés (What's new).** La barre de défilement des détails est collée au bord de la fenêtre, avec davantage d'espace entre la liste des versions et sa barre de défilement.

## [0.1.5-win.7] - 2026-12-15

Toujours basé sur FreeHand v0.1.5. Une petite version d'alignement : le dépôt se trouve désormais dans l'organisation `adadp`, la fenêtre Nouveautés ouverte par une mise à jour est la fenêtre complète, et les barres de défilement ont la même apparence partout.

### Modifié
- **Nouveau foyer.** Le dépôt a été déplacé de `saharben/freehand-windows` vers [`adadp/freehand-windows`](https://github.com/adadp/freehand-windows). Le README, les manuels, À propos, l'avis du programme d'installation et l'adresse de mise à jour pointent désormais vers ce dépôt ; les installations existantes continuent de trouver les mises à jour, car GitHub redirige l'ancienne adresse et l'identifiant d'application (`io.github.saharben.freehand-windows`) est volontairement inchangé, de sorte que Windows continue de reconnaître la mise à jour comme la même application.
- **Nouveautés après une mise à jour.** C'est désormais la même fenêtre que **Aide → Nouveautés** : chaque version est listée à gauche, la plus récente sélectionnée, avec la même apparence. Auparavant, elle n'affichait que les versions depuis votre ancienne version, sans liste.
- **Barres de défilement.** Chaque barre de défilement dans l'application et ses propres fenêtres (Nouveautés, le manuel, À propos, la fenêtre de mise à jour) adopte désormais le style fin et discret de la navigation des Paramètres, sans flèches, dans tous les thèmes.
- Tests : les tests des fenêtres À propos, manuel, mises à jour, langue et Nouveautés suivent le nouveau propriétaire et la fenêtre unifiée.

## [0.1.5-win.6] - 2026-12-12

Toujours basé sur FreeHand v0.1.5. Une version de durcissement de la sécurité : elle renforce les endroits où Freehand traite des entrées non fiables et corrige la documentation sur la sécurité et les mises à jour. Elle n'ajoute aucune fonctionnalité.

### Sécurité
- **Serveurs MCP (distants).** Un serveur MCP distant ne peut plus envoyer vos identifiants vers une autre adresse. Son adresse de message et toute redirection doivent rester sur l'origine (schéma, hôte et port) que vous avez configurée, les adresses contenant un nom d'utilisateur ou un mot de passe intégré sont refusées, et une connexion qui transporte des identifiants doit utiliser HTTPS (HTTP simple n'est accepté que pour une adresse locale telle que `localhost`). Cela s'applique à la fois au transport HTTP en flux continu (streamable HTTP) et à l'ancien transport SSE. Les messages d'erreur et le journal d'installation ne répètent plus d'adresses, d'en-têtes ni de valeurs secrètes.
- **L'ajout d'un serveur MCP ne demande confirmation qu'une fois et s'y tient.** Ce qui est installé correspond exactement à ce que la confirmation a affiché : si les détails changent après votre vérification, l'installation est refusée et vous examinez de nouveau. L'entrée de registre utilisée est la version qui a été affichée.
- **Archives de compétences (skills).** L'importation d'une compétence est plus stricte : les noms traités spécialement par Windows (noms de périphériques réservés, points ou espaces finaux, flux de données alternatifs, noms courts `~1`, `.git`), les entrées qui ne diffèrent que par la casse ou la forme Unicode, les conflits de noms entre fichiers et dossiers, les liens et entrées spéciales, ainsi qu'un dossier de compétence installée qui est un lien ou un point d'analyse (reparse point) sont tous refusés avant toute extraction. Un aperçu expire, et si le remplacement d'une compétence installée échoue, la compétence d'origine est conservée.
- **Secrets Windows.** Les secrets restent dans le Gestionnaire d'informations d'identification Windows. Le stockage dans un fichier en texte clair sous Windows ne fonctionne désormais que lorsqu'un test le demande explicitement (`FREEHAND_SECRET_STORE=file` conjointement avec `FREEHAND_TEST_FILE_SECRETS=1`) ; sinon Freehand le signale, explique comment basculer, et ne modifie ni ne supprime jamais un fichier `secrets.json` existant.
- **Mises à jour.** Les métadonnées de mise à jour doivent décrire exactement un programme d'installation portant le nom attendu, une taille valide et un SHA-512 ; tout autre cas n'est pas proposé. Si une vérification ultérieure échoue, une mise à jour proposée précédemment n'est plus téléchargeable à partir des données non vérifiées.

### Modifié
- **Vérifications de publication.** La construction rejette un fichier `latest.yml` ou `SHA256SUMS.txt` qui ne correspond pas exactement à ce que nous publions, et une version de production ne peut être lancée que depuis la branche par défaut (la surveillance quotidienne en amont continue de fonctionner).
- **Documentation.** Le README, le Guide Freehand (anglais et hébreu), SECURITY.md, l'avis de version non officielle du programme d'installation et les notes de version indiquent désormais clairement que les installateurs et mises à jour ne sont pas signés (les sommes de contrôle prouvent l'intégrité, pas l'identité de l'éditeur), que les commandes d'agent s'exécutent avec les droits de votre compte sans bac à sable, comment fonctionnent les mises à jour automatiques et que le signalement privé des vulnérabilités est ouvert.
- Tests : tests d'origine, de redirection et d'identifiants MCP contre des serveurs locaux, liaison d'aperçu et masquage MCP, tests d'archives et de remplacement de compétences, tests de métadonnées et d'état du programme de mise à jour, et `scripts/verify-release.test.js` (désormais intégré aux tests de scripts de la construction).

## [0.1.5-win.5] - 2026-12-12

Toujours basé sur FreeHand v0.1.5. Un petit changement dans l'application (la vérification des mises à jour s'exécute désormais toutes les heures), et pour le reste une version en coulisses portant sur la manière dont la construction Windows est préparée, vérifiée et publiée.

### Modifié
- **Les mises à jour sont recherchées toutes les heures tant que Freehand est ouvert** (au lieu de toutes les quatre heures), afin qu'une nouvelle version apparaisse sans redémarrer l'application. La première vérification silencieuse a toujours lieu 15 secondes après le démarrage, et le réveil de l'ordinateur déclenche également une vérification si la dernière date d'au moins une heure. Les vérifications respectent le commutateur **vérifications automatiques**, ne se chevauchent jamais avec une autre vérification ou un téléchargement, s'arrêtent définitivement une fois une mise à jour téléchargée et en attente (la notification **Redémarrer pour mettre à jour** est affichée une seule fois, pas de manière répétée), restent silencieuses hors ligne pour réessayer à l'heure suivante, et leurs minuteurs ne maintiennent pas l'application ouverte. Une mise à jour déjà proposée (avec téléchargements automatiques désactivés) reste affichée au fil des vérifications suivantes. L'intervalle est une constante dans `overlay/desktop/windows/updater.js` (`EVERY_MS`) que les tests remplacent.
- **Préparation des sources.** Les fichiers ajoutés par le portage résident désormais dans `overlay/` et un unique correctif d'intégration plus petit modifie les fichiers propres au projet amont. `scripts/prepare-source.js` applique les deux strictement et refuse tout chemin d'overlay non sûr avant de copier quoi que ce soit : chemins hors du dépôt extrait, liens symboliques, `.git` et noms courts 8.3 tels que `GIT~1`, noms de périphériques Windows (`CON`, `NUL`, `CONIN$`, `COM¹` et les autres, y compris avec des espaces avant l'extension), et noms ne différant d'un autre que par la casse. En dehors de la vérification des mises à jour ci-dessus, la source préparée est identique à celle de la construction précédente (l'arbre de win.4 était `888b1e1b2cf321c2d4785a171c6393a429a54b44` pour upstream v0.1.5 ; celui de cette version est `224c7233e83fccd2e5c8cba729d4aeeca6dc6895`).
- **Vérifications avant et pendant la construction.** Un contrôle préalable rapide sous Linux s'exécute en premier (notes de version, préparation des sources, vérifications syntaxiques, tests de nos propres scripts). La construction Windows s'arrête ensuite si son propre clone de l'étiquette amont et son arbre préparé ne correspondent pas exactement à ce que le contrôle préalable a vu.
- **Outils de construction épinglés.** L'image du runner Windows, Node.js, uv, Python et PyInstaller sont épinglés à des versions exactes, et leurs versions sont affichées dans le journal.
- **Publication.** Une version est créée en tant que brouillon, le nom, la taille et le SHA-256 de chaque fichier téléversé sont vérifiés par rapport aux fichiers construits, et ce n'est qu'ensuite qu'elle est publiée et marquée Latest. Une exécution échouée rapporte ce que GitHub confirme au sujet de la version au lieu de deviner, et une version ou étiquette Git existante n'est jamais écrasée.
- **Surveillance en amont.** Un échec de recherche de version arrête désormais l'exécution au lieu d'être interprété comme « aucune version » ; un brouillon de version résiduel arrête la vérification quotidienne et ouvre (ou met à jour) un ticket de suivi unique au lieu d'échouer silencieusement.
- Tests : la vérification horaire dans `tests/desktop_update_window_windows.js` (minuteurs factices : l'intervalle, le commutateur, l'absence de chevauchement, l'arrêt des vérifications après téléchargement, les échecs silencieux, la mise en veille), `scripts/prepare-source.test.js`, `source-identity.test.js`, `publish-release.test.js` et `report-draft-issue.test.js` (avec un faux `gh`), ainsi que davantage de cas dans `next-version.test.js`.

## [0.1.5-win.4] - 2026-12-11

Toujours basé sur FreeHand v0.1.5.

### Ajouté
- **Options de démarrage.** **Paramètres → Général → Démarrage** propose deux commutateurs, tous deux désactivés par défaut et conservés pour le démarrage suivant : **Démarrer Freehand agrandi** et **Démarrer Freehand en plein écran**. Ils ne peuvent pas s'appliquer ensemble : activer l'un désactive l'autre, et si un fichier `state.json` modifié manuellement contient les deux, le plein écran prévaut. La fenêtre est toujours créée masquée dans la couleur du thème et affichée une fois sa page dessinée, déjà agrandie ou en plein écran, afin que rien ne clignote. F11 quitte le plein écran.
- **Fenêtre Nouveautés (What's new)**, inspirée de la boîte de dialogue Nouveautés d'ADADP CAB. Elle s'ouvre d'elle-même au premier lancement après une mise à jour (un instant après l'affichage de la fenêtre) et depuis **Aide → Nouveautés** (ainsi que Paramètres → À propos → Nouveautés). Elle est conçue comme À propos et la fenêtre de mise à jour : adaptée au thème, de droite à gauche en hébreu, sans flash, sans bouton Fermer (Échap et la barre de titre la ferment).
  - Pour chaque version depuis celle que vous utilisiez, elle liste deux sections : **les changements du Freehand d'origine** (les notes de version de microsoft/FreeHand, affichées avec la première version basée sur chaque version amont) et **les changements de cette construction Windows** : ajouté, modifié, corrigé. Depuis le menu, elle liste toutes les versions. Les versions figurent dans une colonne à côté des notes, comme dans CAB.
  - Les notes proviennent de `whatsnew/releases.json` dans ce dépôt, en anglais et en hébreu, copiées dans l'application lors de la construction ; `scripts/check-whatsnew.js` fait échouer la construction si ce fichier ne correspond pas à ce journal des modifications.
  - La case à cocher de pied de page **Afficher à nouveau au prochain lancement** est décochée à chaque ouverture de la fenêtre, comme dans CAB. Fermer la fenêtre de quelque manière que ce soit enregistre que les notes de cette version ont été vues, afin qu'elles n'apparaissent qu'une fois ; cocher la case d'abord les fait réapparaître au lancement suivant.
  - Une installation ne disposant d'aucun enregistrement de la version précédente (0.1.5-win.3 n'en conservait aucun) est considérée comme provenant de 0.1.5-win.3 ; une nouvelle installation n'affiche rien.

### Modifié
- **La position de la fenêtre est mieux conservée.** La position enregistrée est vérifiée par rapport aux écrans connectés (une fenêtre laissée sur un écran débranché s'ouvre sur l'écran principal, et une taille supérieure à l'écran est réduite), et ce qui est mémorisé à la fermeture correspond à sa position en fenêtre ordinaire, de sorte que quitter l'agrandissement ou le plein écran la ramène là où vous l'aviez placée.
- **Le Guide Freehand** (anglais et hébreu) couvre désormais les paramètres, la fenêtre et la notification de mise à jour, le sélecteur de modèles, À propos, les options de démarrage et Nouveautés.
- Tests : `tests/desktop_startup_windows.js` et `tests/desktop_whatsnew_windows.js` (les deux options et leur exclusion mutuelle, la position enregistrée, le moment d'affichage de Nouveautés et le comportement de la case, la fenêtre, les notes dans les deux langues) ainsi que `scripts/check-whatsnew.test.js`. Le test de fumée de l'installateur capture les deux nouveaux commutateurs, Nouveautés en hébreu et en anglais, et lance l'application agrandie et en plein écran (avec une version précédente enregistrée, de sorte que Nouveautés s'ouvre automatiquement).

## [0.1.5-win.3] - 2026-12-11

Toujours basé sur FreeHand v0.1.5.

### Ajouté
- **Des mises à jour à la manière des applications de bureau.** Freehand recherche discrètement une nouvelle version au démarrage puis toutes les quatre heures, la télécharge en arrière-plan, puis affiche une petite notification au-dessus du pied de la barre latérale : **Mise à jour prête** avec **Redémarrer pour mettre à jour**. La mise à jour est installée (silencieusement) lorsque vous cliquez dessus ou lorsque vous quittez Freehand. Rien ne vous interrompt avec une boîte de message.
  - **Paramètres → Général → Mises à jour** propose deux commutateurs, tous deux activés par défaut et conservés pour le démarrage suivant : **Rechercher automatiquement les mises à jour** et **Télécharger automatiquement les mises à jour en arrière-plan**. Lorsque les téléchargements sont désactivés, la notification indique **Mise à jour disponible** et propose **Télécharger**.
  - **La fenêtre de mise à jour.** **Aide → Rechercher des mises à jour…**, **Rechercher des mises à jour…** dans la zone de notification et **Rechercher des mises à jour…** dans Paramètres ouvrent une fenêtre conçue comme À propos, dans le thème et de droite à gauche en hébreu, sans flash. Elle affiche la vérification, l'état à jour, une mise à jour avec sa version et ses notes (**Télécharger**, **Plus tard**, **Notes de version**), la progression du téléchargement, **Redémarrer pour mettre à jour**, ou le problème rencontré avec **Réessayer** et **Ouvrir la page de téléchargement**. Elle remplace les boîtes de message système de l'ancien flux, y compris le repli « installer manuellement ».
  - Le programme d'installation ne s'exécute que lorsque le service local est inactif : celui-ci est d'abord arrêté (les brouillons sont enregistrés), car l'installateur doit le remplacer. Si des tâches sont en cours, **Redémarrer pour mettre à jour** l'indique et la mise à jour est conservée ; quitter alors la laisse pour la prochaine fois.
  - Les versions sont trouvées exactement comme auparavant (les versions GitHub de ce dépôt, `latest.yml`, le SHA-512 de l'installateur), de sorte que les versions 0.1.5-win.2 et antérieures reçoivent cette version via leur ancien flux.
- Tests : `tests/desktop_update_window_windows.js` (les commutateurs et leurs valeurs par défaut, la planification, chaque état, l'installation au redémarrage ou à la fermeture uniquement lorsque le service est inactif, la fenêtre de mise à jour et le fait qu'une version win.2 trouve cette version). Le test de fumée en hébreu capture la fenêtre de mise à jour dans chaque état en anglais et en hébreu, la notification de la page et les commutateurs, et vérifie que la désactivation d'un commutateur est enregistrée dans `state.json`.

### Corrigé
- **Hébreu : le sélecteur de modèles n'avait pas d'espace entre l'icône d'un modèle et son nom** (dans la liste des modèles et dans la puce du compositeur). L'icône était capturée par une règle gauche-droite prévue pour le code, de sorte que sa marge tombait du mauvais côté. Elle conserve désormais son espace dans les deux directions ; l'anglais est inchangé.

### Modifié
- **À propos est plus large (740 px) et sans bouton Fermer.** Chaque ligne tient sans qu'un ou deux mots ne passent à la ligne (l'avertissement tient en une phrase par ligne), en anglais et en hébreu ; la fenêtre s'ajuste à la hauteur de son contenu. `Esc` et le bouton de fermeture de la barre de titre la ferment.
- L'avertissement en hébreu a été reformulé afin que les deux noms latins ne se télescopent plus sur la ligne.

## [0.1.5-win.2] - 2026-12-11

Toujours basé sur FreeHand v0.1.5. Cette version porte sur l'interface.

### Corrigé
- **Le Guide Freehand ne clignote plus en blanc en mode sombre.** La fenêtre du manuel s'ouvrait auparavant en blanc avant de passer en sombre une seconde plus tard. Elle s'ouvre désormais masquée, avec la couleur d'arrière-plan du thème, reçoit le thème, la palette, la langue et la direction dans son adresse afin qu'ils soient définis dans `<head>` avant le premier rendu (`desktop/windows/shared/boot.js`), puis s'affiche sur `ready-to-show`. La fenêtre principale et la nouvelle fenêtre À propos s'ouvrent de la même façon, avec la couleur d'arrière-plan du thème.

### Ajouté
- **Mise en page de droite à gauche en hébreu.** Lorsque l'hébreu est choisi, toute la page est disposée de droite à gauche (`<html dir="rtl" lang="he">`), et le changement s'applique immédiatement lors du changement de langue, sans rechargement. L'anglais reste inchangé.
  - Les feuilles de style utilisent des propriétés logiques (`margin-inline-start`, `inset-inline-end`, `border-inline-start`, `text-align: start`, …) au lieu de gauche et droite, afin qu'une seule feuille de style serve aux deux directions. Un petit fichier `rtl.css` gère le reste : il inverse en miroir la barre latérale et les icônes directionnelles (chevrons, retour, panneau), les commutateurs, les flèches de menus déroulants et la barre latérale sur écran étroit.
  - Le code, les chemins, les terminaux, les diffs, les diagrammes Mermaid, les touches et les noms de modèles restent de gauche à droite. Les messages de chat et les champs de saisie suivent leur propre texte (`unicode-bidi: plaintext`), si bien qu'une réponse en anglais reste disposée de gauche à droite.
  - `direction.js` définit la langue et la direction avant le premier rendu, afin que la page ne saute pas.
- **L'hébreu partout.** Chaque chaîne visible de l'interface web et de l'enveloppe de bureau dispose désormais d'une traduction en hébreu, y compris les explications longues. Cela représente 60 nouvelles entrées de dictionnaire (8 autres révisées), 102 modèles hébreux pour les messages construits à partir d'éléments (compteurs, noms, chemins) et 32 nouvelles chaînes d'enveloppe de bureau (la fenêtre À propos, les erreurs de mise à jour, les noms de sons). Les noms tels que Freehand, MCP, GitHub, Git, gh, `SKILL.md` et les noms de modèles restent en anglais, et les chemins et noms à l'intérieur d'une phrase en hébreu sont isolés afin de ne pas être inversés. Nouveau test : `tests/web_hebrew_complete.js` échoue si une chaîne de l'interface ou de l'enveloppe n'a pas de traduction en hébreu.
- **Deux thèmes : CAB Parchment et Omarchy (Tokyo Night)**, reprenant les couleurs de l'application ADADP CAB. Ils se trouvent dans Paramètres → **Apparence** → **Thème** (en hébreu : קלף CAB, Omarchy (לילה בטוקיו)) et colorent la page, les menus déroulants et leurs options, Paramètres, le Guide avec ses diagrammes Mermaid et À propos. Chaque fenêtre s'ouvre avec la couleur d'arrière-plan de son thème.
- **À propos de Freehand dispose désormais de sa propre fenêtre**, conçue comme le Guide plutôt qu'une boîte de dialogue native : la version, la version et le commit amont, l'avis de version non officielle, le copyright (ADADP AI LTD) et les liens vers le dépôt, la licence et les avis de tiers. Elle suit le thème, s'ouvre sans flash, s'affiche en hébreu et de droite à gauche lorsque la langue est l'hébreu, et se ferme avec `Esc` ou **Fermer**.

### Modifié
- Paramètres → **Apparence** → **Thème** est désormais un menu déroulant (Système, Clair, Sombre, CAB Parchment, Omarchy).
- CI : le test de fumée en hébreu vérifie également que la page est de droite à gauche avec le code de gauche à droite, que le Guide s'ouvre en sombre et qu'À propos s'ouvre en hébreu et se ferme avec Esc et Close, et capture Paramètres, les deux nouveaux thèmes et À propos en hébreu et en anglais. `tests/desktop_themes_windows.js` vérifie les thèmes, les options de fenêtre sans flash et l'absence de propriétés physiques left/right résiduelles dans les feuilles de style.

## [0.1.5-win.1] - 2026-12-10

### Modifié
- **Basé sur FreeHand v0.1.5** (microsoft/FreeHand, une préversion) : compaction de contexte de dernier recours lorsque les résumés automatiques sont désactivés, suppression des séquences de contrôle du terminal dans ce que l'interface terminal affiche, conservation du texte tel qu'il est écrit lors de la copie à la souris dans le terminal, caractère privé de `~/.freehand` (`FREEHAND_HOME`) (0700), redémarrage des serveurs MCP persistants après un plantage avec signalement des erreurs de socket sous forme de messages, correction de l'annulation d'un renommage ne changeant que la casse et d'un fichier `index.lock` résiduel dans les instantanés.
- Le correctif Windows y est porté. Deux conflits, tous deux résolus à la main :
  - `mcp.py` : l'adresse du courtier TCP en boucle locale (`tcp:127.0.0.1:<port>:<secret>`) est conservée dans la fonction `_sock_call` réécrite en amont, avec la vérification de délai d'attente de l'amont et son encapsulation des délais d'attente et erreurs de socket en `McpError`. Le lancement masqué, la recherche de `npx.cmd` et la gestion de `${secret:}`/`${gh:token}` restent inchangés ; le serveur persistant redémarré utilise le même lancement masqué. (Le proxy persistant lui-même reste réservé à POSIX : il nécessite un socket Unix.)
  - `snapshots.py` : la couche de verrouillage (`fcntl` sous POSIX, `msvcrt` sous Windows) et le lancement masqué de `git` sont conservés dans les nouveaux `_git`/`_locked`, qui nettoient désormais aussi un `index.lock` résiduel lorsque le verrou est détenu.
- `~/.freehand` 0700 (#412) : le code amont appelle `os.getuid()`, qui n'existe pas sous Windows, ce qui aurait fait échouer chaque démarrage. Sous Windows, la vérification est ignorée (le dossier est privé grâce à ses ACL).
- Hébreu : la nouvelle note de compaction (« Context compacted: … → ~… tokens » et « Context nearly full, compacted as a fallback: … ») dispose de modèles en hébreu (et en chinois).

## [0.1.4-win.3] - 2026-12-09

### Corrigé
- **ACP, tout le reste.** L'exécution des propres tests ACP de l'amont sous Windows a révélé trois vrais bogues, désormais corrigés, ainsi que quatre hypothèses dans les tests :
  - Un client qui cesse de lire stdout maintenait l'agent ouvert : l'écriture bloquante ne pouvait pas expirer. Un thread auxiliaire effectue désormais l'écriture et l'écrivain abandonne après `STALL_S`, comme sous POSIX, afin que l'agent se termine et que rien ne reste bloqué en attente de place.
  - Les vérifications de processus des tests utilisaient `os.kill(pid, 0)`, ce qui sous Windows met fin au processus (ou échoue avec WinError 87), et le `$$` de Git Bash n'est pas un pid Windows. Ils utilisent désormais `tests/pidutil.py` et `/proc/$$/winpid`.
  - Les tests comparaient `pwd` (un chemin MSYS, `/c/Users/...`) à un chemin Windows ; ils utilisent désormais `pwd -W`. Le test « prompt taken first » importait directement `fcntl` ; il utilise la même couche de verrouillage que le produit. Le courtier n'a pas de dossier de socket privé sous Windows (il écoute sur 127.0.0.1 avec un secret), et la vérification du chemin de marqueur utilisait `/` là où Windows utilise `\`.
- La CI exécute `test_acp.py` et `test_acp_mcp.py` de l'amont comme tests obligatoires sur le runner Windows.

## [0.1.4-win.2] - 2026-12-09

### Ajouté
- **ACP sous Windows.** `freehand acp` fonctionne : un thread démon lit stdin (les tubes Windows ne peuvent pas être interrogés avec `select()`), les écritures sont bloquantes et le chemin POSIX reste inchangé. Le courtier MCP de session (`acp_mcp.py`) utilise un port de boucle locale avec un secret par session au lieu d'un socket Unix, car Python sous Windows ne dispose pas de `AF_UNIX`. Le message « non disponible » de 0.1.4-win.1 a disparu.
  - Tests : `tests/test_windows_acp.py` démarre `freehand acp` via de vrais tubes sans fenêtre de console, effectue initialize, une nouvelle session et un prompt ; la CI exécute également `scripts/smoke-acp.js` contre le `freehand.exe` installé, ainsi que `test_acp.py` et `test_acp_mcp.py` de l'amont à titre informatif.
- **Hébreu, plus complet.**
  - Le menu de l'application (File, Edit, View, Window, Help, avec Freehand Manual, Check for Updates… et About Freehand), le menu de la zone de notification, les boîtes de dialogue de mise à jour et de récupération et la fenêtre À propos suivent la langue de la page et sont reconstruits lorsqu'elle change (`desktop/windows/language.js` ; la page signale sa langue via `freehandDesktop.setLanguage`).
  - 138 chaînes d'interface supplémentaires qui n'avaient pas d'entrée en hébreu (messages, boîtes de dialogue Git et projet, indications des paramètres) ainsi que les propres libellés de l'enveloppe de bureau.
  - **Manuel en hébreu :** `docs/FREEHAND-MANUAL.he.md`. La visionneuse l'ouvre lorsque la langue est l'hébreu (en anglais sinon ou si le fichier est absent) et le dispose de droite à gauche dans sa propre fenêtre uniquement, les blocs de code et les diagrammes restant de gauche à droite.
  - La fenêtre À propos est traduite ; s'agissant d'une boîte de dialogue native, elle n'est pas disposée de droite à gauche.
- Le manuel (en anglais et en hébreu) ainsi que ce journal des modifications couvrent ACP et les ajouts en hébreu.

## [0.1.4-win.1] - 2026-12-09

### Modifié
- **Basé sur FreeHand v0.1.4** (microsoft/FreeHand). Changements amont : l'interface navigateur ne conserve plus son jeton dans un cookie (#289), sessions ACP (#228), travailleurs MCP lancés depuis la CLI intégrée à l'application de bureau (#348), meilleure prise en charge des mathématiques dans le chat, navigation entre les images dans l'aperçu, annulation et retour en arrière qui préservent vos propres modifications, et correctifs sur les modèles.
- Le correctif Windows est porté sur la v0.1.4 : le lanceur stdio MCP résout toujours `npx` et démarre masqué, `${secret:...}` et `${gh:token}` fonctionnent toujours dans les arguments, et les travailleurs MCP de session (`acp_mcp.py`) démarrent masqués dans leur propre groupe de processus et sont arrêtés avec `taskkill /T`.
- `freehand acp` ne s'exécutait pas sous Windows dans cette version (il attend sur le tube stdin avec `select()`) ; il le signalait puis quittait. Corrigé dans la 0.1.4-win.2.
- La nouvelle fusion undo/rewind et les lectures de blobs démarrent `git` sans fenêtre de console ; le test de console masquée a détecté les deux.
- Chaînes en hébreu pour les nouveaux boutons de l'aperçu d'image. Le manuel décrit désormais la v0.1.4.

## [0.1.3-win.4] - 2026-12-09

### Ajouté
- **Aide → Manuel Freehand** (`F1`) et **Paramètres → Manuel Freehand** (après À propos) : le manuel, [`docs/FREEHAND-MANUAL.md`](docs/FREEHAND-MANUAL.md), dans sa propre fenêtre.
  - Fonctionne hors ligne : marked, DOMPurify et Mermaid sont intégrés (`vendor/manual/`, vérifiés lors de la construction par rapport à `SHA256SUMS`, licences incluses). Rien n'est chargé depuis le réseau.
  - Assainit le HTML, ouvre les liens web dans le navigateur par défaut, fait défiler les liens `#` et la table des matières, affiche les tableaux, le code et les diagrammes Mermaid, et suit le thème clair ou sombre de l'application.
  - La chaîne Markdown s'appuie sur la visionneuse de `saharben/adadp-kanban-roadmap` (Copyright (c) 2026 ADADP AI LTD).
- **Hébreu (עברית)** dans Paramètres → Apparence → Langue, via une table indexée sur le texte anglais (`i18n-he.js`), comme pour le chinois. Pas de mise en page de droite à gauche, et la barre de menus de bureau reste en anglais.
- Tests : `tests/desktop_manual_windows.js` (entrée de menu, entrée de Paramètres, liens, visionneuse hors ligne et manuel rendu dans Electron avec tous ses diagrammes) et `tests/web_hebrew.js` (couverture de la table, noms conservés en anglais, changement de langue). CI : le test de fumée de l'installateur ouvre le manuel depuis Paramètres.

## [0.1.3-win.3] - 2026-12-09

### Corrigé
- **Paramètres → Compétences → Importer… chargeait un fichier .zip comme du texte.**
  - Cause : Importer… lisait n'importe quel fichier choisi avec `file.text()` et le plaçait dans l'éditeur « Écrire une compétence ». Son nom venait du nom de fichier en ne retirant que `.md`, de sorte qu'un .zip apparaissait sous forme de caractères illisibles `PK…` nommé `android-kotlin-skill.zip`.
  - Un fichier .zip, détecté par son nom ou son en-tête `PK`, passe désormais par l'installateur de compétences, qui affiche l'aperçu avant toute installation.
  - Tout autre fichier qui n'est pas du texte UTF-8 est refusé avec un message.
  - Le nom provient du front matter de SKILL.md ; sinon il s'agit d'un slug du nom de fichier sans ses extensions.
  - Le sélecteur ne propose plus que des fichiers Markdown.
- Le texte d'état vide mentionne désormais **Installer…** pour un fichier .zip ou un dépôt GitHub.

### Ajouté
- **CI :** le test de fumée de l'installateur pilote Paramètres → Compétences dans l'application installée via le protocole DevTools. Il clique sur **Importer…** et **Installer… → Choisir un .zip…**, répond au sélecteur de fichiers avec `tests/fixtures/android-kotlin-skill.zip`, et vérifie que la compétence est installée dans son intégralité.

## [0.1.3-win.2] - 2026-12-09

### Ajouté
- **Réduction dans la zone de notification à la fermeture**, activée par défaut (Paramètres → Général) :
  - Fermer la fenêtre masque Freehand dans une icône de la zone de notification, avec l'infobulle « Freehand (Unofficial Windows) ».
  - Cliquez sur l'icône pour afficher la fenêtre. Son menu contient Show Freehand, Check for Updates… et Quit.
  - La première fois que la fenêtre est masquée, une notification unique indique que Freehand s'exécute toujours dans la zone de notification.
  - Ces actions ferment toujours l'application : Quit, File → Quit, Ctrl+Q, l'arrêt de Windows et le redémarrage et l'installation d'une mise à jour.
  - Relancer Freehand affiche la fenêtre masquée.
- **Aide → À propos de Freehand :**
  - la version de la construction ainsi que la version, l'étiquette et le commit amont
  - l'avis de version non officielle
  - le lien vers le dépôt
  - la licence et les avis de tiers
- **Paramètres → GitHub :**
  - détecte gh et Git for Windows, avec leurs versions, et installe l'un ou l'autre via winget après confirmation
  - se connecte avec `gh auth login --web` (le code à usage unique s'affiche et le navigateur s'ouvre)
  - affiche le compte et propose `gh auth setup-git` ainsi que la déconnexion
  - un commutateur ajoute le serveur MCP de GitHub, dont le jeton provient de `gh auth token` à chaque appel et n'est jamais stocké par Freehand
- **Paramètres → Serveurs MCP → Ajouter depuis le registre / un dépôt :**
  - recherche dans le registre MCP officiel ou accepte une URL de dépôt GitHub (correspondance dans le registre en priorité, sinon déduction à partir de ses fichiers)
  - ajoute des serveurs npm (`npx`), PyPI (`uvx`), OCI (`docker`) et distants (`streamable-http`, `sse`)
  - affiche la commande exacte et chaque paramètre avant toute exécution
  - enregistre les secrets dans le Gestionnaire d'informations d'identification Windows
  - teste la connexion au serveur en listant ses outils
  - propose l'installation via winget de Node.js, uv et Docker
- **Paramètres → Compétences → Installer… :**
  - installe des compétences depuis un dépôt GitHub, un dossier dans celui-ci ou un fichier .zip
  - prévisualise les compétences et vérifie leur front matter
  - installe tout le dossier de chaque compétence
  - refuse les archives contenant une traversée de chemin ou des liens
- **Références de configuration MCP :**
  - `${secret:NAME}` (Gestionnaire d'informations d'identification) et `${gh:token}` sont résolus au démarrage d'un serveur et jamais écrits dans `config.json`
  - le client MCP prend en charge l'ancien transport HTTP+SSE (`"transport": "sse"`)
- **CI :** le test de fumée de l'installateur observe deux démarrages ordinaires de l'application et échoue si une fenêtre de console apparaît.

### Corrigé
- **Une fenêtre cmd pouvait apparaître brièvement au démarrage de l'application.**
  - Le lanceur du serveur démarre désormais sans aucune console (`DETACHED_PROCESS`).
  - Le serveur en arrière-plan masque toute console qui lui serait fournie.
- **Le sélecteur de modèles d'une nouvelle session listait deux fois les mêmes modèles** (« ChatGPT » et « OpenAI »).
  - Cause : une ancienne connexion OpenAI sans clé bascule sur la connexion ChatGPT.
  - Une connexion qui correspond au service, aux identifiants et aux modèles de la connexion par défaut n'est plus affichée en tant que groupe.
- **Les listes déroulantes dans Paramètres étaient illisibles en thème sombre** (texte clair sur la liste blanche de Windows). Leurs options adoptent désormais les couleurs du thème.
- **La suppression d'une compétence** supprime désormais l'ensemble de son dossier (après confirmation), et plus seulement `SKILL.md`.

## [0.1.3-win.1] - 2026-12-09

### Ajouté
- Première version Windows x64 native de FreeHand v0.1.3 : la CLI, le serveur en arrière-plan et l'application de bureau, sans WSL, avec mise à jour depuis les versions de ce dépôt.
