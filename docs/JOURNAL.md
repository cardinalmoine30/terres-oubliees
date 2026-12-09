# Journal de développement

Comptes rendus au format défini par le GDD (section 32).

---

## 0.1.0 — Phase 0 : préparation technique (+ première ressource)

**Travail effectué**
- Choix techniques validés : Java 26.3, NeoForge 26.3.0.115, GeckoLib 5.5.7, Java 25.
- Projet Gradle repris de la configuration éprouvée de Royaumes Mortels, identifiant `terresoubliees`.
- Structure modulaire du GDD : `core`, `config`, `resources`, `blocks`, `items`, `ui` (actifs) et
  `world`, `village`, `citizens`, `production`, `skills`, `technology`, `economy`, `combat`, `entities`,
  `structures`, `factions`, `data` (préparés, documentés).
- Fichier de configuration de type `SYNCED` (NeoForge 26.3 n'a plus que LOCAL, CLIENT, SYNCED et STARTUP).
- Première ressource : **l'étain** (minerai, minerai des abîmes, étain brut, lingot, bloc, bloc brut),
  avec textures originales, recettes (four, haut fourneau, compactage), butins (Toucher de soie, Fortune),
  tags pioche / outil en pierre / `c:`, traductions FR/EN et génération dans l'Overworld.
- Onglet créatif « Terres Oubliées — Ressources » et logo du mod.
- CI : compilation, serveur de test avec vérifications, publication du .jar et du .mrpack.
- GDD ajouté dans `docs/` avec trois corrections (métiers Transporteur et Fondeur ajoutés au tableau,
  « 50 métiers » remplacé, faute « Cabannes »).

**Tests**
- Compilation : deux échecs (`ModConfig.Type.COMMON` puis `SERVER` n'existent plus en 26.3), corrigé avec `SYNCED`.
- Serveur de test 26.3 : blocs posés, objets créés, minerai présent dans un chunk généré naturellement,
  filon placé dans la pierre, aucun avertissement ni erreur lié au mod.

**État du projet**
- Terminé : structure, configuration, étain — compilés et testés sur serveur.
- En cours : test en jeu (client) par le joueur.
- Restant : tout le reste de la phase 1, puis phases 2 à 8.

**Prochaine étape — Phase 1 : fondations**
- Objectif : les ressources communes et intermédiaires, les outils et un premier équipement.
- Dépendances : phase 0 compilée et testée.
- Travail prévu : bronze (étain + cuivre), argent, quartz ; outils en cuivre/bronze ; premières armes
  (épée courte, lance) ; table d'artisanat médiévale ; **prototype de village** (un habitant, un métier,
  un coffre) pour valider tôt le système le plus risqué.
- Note : l'étain apparaît pour l'instant dans tout l'Overworld ; il sera limité aux Hautes Terres en phase 2.

---

## 0.1.1 — Phase 1, lot 1 : métaux et outils

**Travail effectué**
- **Argent** (rareté intermédiaire) : minerai et minerai des abîmes (pioche en fer requise), argent brut, lingot,
  bloc, bloc brut, fonte au four et au haut fourneau, filons profonds (y −64 à 32, 5 par chunk).
  Usages prévus : monnaie (phase 6) et armes contre les créatures spectrales (phase 5).
- **Bronze** (alliage) : 3 lingots de cuivre + 1 lingot d'étain = 4 lingots de bronze ; bloc de bronze.
  Fabriqué à la main pour l'instant, il passera par la fonderie au lot 2.
- **Outils en bronze** : pioche, hache, pelle, houe. Minage du niveau du fer (diamant compris),
  220 utilisations (fer : 250), vitesse 5,5 (fer : 6), enchantabilité 18 (fer : 14). Réparables avec un lingot de bronze.
- Outils ajoutés aux tags `minecraft:pickaxes`, `axes`, `shovels`, `hoes` : ils s'enchantent à la table
  et Minecraft les reconnaît comme de vrais outils.
- Nouvel onglet créatif « Terres Oubliées — Outils ».
- Générateur : gestion des alliages, dessin des outils, niveau d'outil requis par minerai.
- Textures de l'étain assombries pour le distinguer de l'argent.

**Tests**
- Compilation : 3 tentatives. `AxeItem`, `ShovelItem` et `HoeItem` n'existent plus en 26.3 ; les outils sont
  désormais des objets configurés par `Item.Properties.axe/shovel/hoe`, comme ceux de Minecraft.
  Un conflit de nom dans `Metal` (champ `minerai`) a aussi été corrigé.
- Serveur de test : 9 blocs et 18 objets chargés ; blocs d'étain, d'argent et de bronze posés ; outils reconnus
  par les tags Minecraft ; 65 blocs d'étain et 19 d'argent dans un chunk naturel ; aucun avertissement lié au mod.

**État du projet**
- Terminé : lot 1 de la phase 1.
- À vérifier en jeu : écorçage avec la hache, chemins avec la pelle, labour avec la houe, enchantement.
- Restant (phase 1) : lot 2 fonderie, lot 3 armes et armures, lot 4 prototype de village.

**Prochaine étape — lot 2 : la fonderie**
- Objectif : premier bloc avec interface ; alliages à plusieurs étapes (bronze, acier).
- Dépendances : lot 1.
- Travail prévu : bloc fonderie (entité de bloc, menu, écran), combustible, progression, acier (fer + charbon).

---

## 0.1.2 — Phase 1, lot 2 : la fonderie

**Travail effectué**
- **Fonderie** (premier bloc avec interface) : bloc orientable qui s'allume et éclaire (niveau 13) pendant la fonte ;
  entité de bloc à 4 emplacements (2 ingrédients, combustible, résultat), chaleur et progression sauvegardées ;
  le métal refroidit si la chauffe s'arrête. Compatible entonnoirs (c'est un `Container`) et comparateurs.
- **Écran** dessiné en code (aucune texture à maintenir) : flamme de chaleur, flèche de progression, carnet des alliages.
- **Alliages** : bronze 3 cuivre + 1 étain = 4 (contre 2 à la main), acier 1 fer + 1 charbon = 1 (fonderie uniquement).
  Combustible : charbon, charbon de bois (1 600 ticks) ou bloc de charbon (16 000).
- **Acier** : lingot, bloc, outils (650 utilisations, vitesse 7, enchantabilité 12).
- Recette : 3 lingots de fer, un four et 5 briques.

**Tests** : 2 compilations (une méthode non publique). Serveur : deux fonderies réelles, bronze et acier produits,
ingrédients consommés dans les deux ordres, gueule allumée.

---

## 0.1.3 — Phase 1, lot 3 : armes et armures

**Travail effectué**
- Armes en bronze et en acier : **épée courte** (rapide), **épée longue**, **masse** (lourde), **lance**
  (système de lance de Minecraft 26.x ; réglages interpolés entre les lances de cuivre, fer et diamant de Minecraft).
- Armures en bronze (14 points, enchantabilité 18) et en acier (18 points, robustesse 1) : casque, plastron, jambières, bottes.
- Textures d'objets et textures portées sur le corps (couches humanoid et humanoid_leggings), apparences d'équipement.
- Tags `swords`, `spears`, `head_armor`… pour l'enchantement ; onglet créatif « Équipement ».

**Tests** : compilé du premier coup. Serveur : armes reconnues par les tags de Minecraft, armure complète portée
par un support d'armure.

---

## 0.2.0 — Phase 1, lot 4 : prototype de village — **phase 1 terminée**

**Travail effectué**
- **Pierre de fondation** : la poser fonde un campement au nom tiré au sort (« Valombre », « Hautepierre »…).
  Clic droit : fiche du village (niveau, habitants, bois en stock). Clic droit avec 3 pains : recrute un habitant
  bûcheron (5 au maximum pour un campement). Le coffre collé à la pierre sert de stockage.
- **Habitant** : entité GeckoLib avec modèle, animations (repos, marche, coupe) et texture générés ; prénom médiéval,
  métier, village de rattachement, sac de 9 cases ; tout est sauvegardé ; fiche au clic droit ; ne disparaît jamais ;
  lâche son sac à sa mort.
- **Bûcheron** : cherche la bûche d'arbre la plus proche dans le territoire (24 blocs autour de la pierre), y marche,
  la coupe (2 s, avec fissures et animation), recommence, puis rapporte le bois au stockage quand son sac contient
  16 bûches ou qu'il n'y a plus d'arbre. Ne coupe que les bûches entourées de feuilles : jamais les maisons.
  Une bûche inaccessible est ignorée 2 minutes.

**Tests** : 3 compilations (`BlockPos.findClosestMatch` et `swing(main)` n'existent plus en 26.3).
Serveur : un habitant bûcheron rattaché à une pierre de fondation abat un chêne et dépose les bûches dans le coffre ;
ses données (nom, métier, village) sont relues depuis la sauvegarde.

**Bilan de la phase 1** (objectifs du GDD) : identité du mod, objets, minerais, blocs, outils, équipements,
données sauvegardées (entités de bloc, entités, configuration) et première interface : **tout est fait**.

**À vérifier en jeu (le serveur de test n'a pas d'écran)** : l'écran de la fonderie, le rendu de l'habitant,
les armures portées, l'écorçage / les chemins / le labour avec les outils, le recrutement avec du pain.

**Prochaine étape — Phase 2 : le monde**
- Objectif : l'île d'Eldoria et ses 5 premiers biomes (Hautes Terres, Sylve des Anciens, Marches du Givre,
  Profondeurs Luminescentes, Terres Calcinées).
- Dépendances : phase 1.
- Travail prévu : type de monde « île » (génération par données), biomes avec leurs blocs et végétation,
  minerais régionaux (l'étain limité aux Hautes Terres), premières structures et grottes spéciales.

---

## 0.2.1 — Phase 2, lot 1 : le type de monde Eldoria et des textures redessinées

**Choix validés** : Eldoria est un **type de monde à part** (les mondes normaux restent intacts) et l'île est **immense**.

**Travail effectué**
- **Type de monde « Eldoria (Terres Oubliées) »**, à choisir à la création du monde :
  île d'environ 10 000 blocs de large (rayon moyen 5 000), côtes irrégulières (caps et golfes de ±900 blocs),
  îlots secondaires au large, mer profonde au-delà.
- **Climat géographique** : Marches du Givre au nord, Terres Calcinées au sud, Hautes Terres et Sylve des Anciens
  au centre (selon l'humidité), Profondeurs Luminescentes sous les régions froides ; mers, plages et rivières adaptées
  au climat (gelées au nord, chaudes au sud).
- **Surfaces** : neige et glace tassée au nord ; pierre noire, basalte et magma au sud, avec beaucoup de lacs de lave.
- **Minerais régionaux** : l'étain dans les régions tempérées, l'argent en profondeur partout. Les mondes normaux
  gardent les deux minerais partout.
- **Textures redessinées** :
  - sprites dessinés pixel par pixel pour les outils, armes, armures, lingots et minerais bruts
    (contour net, 4 tons, manche sur 2 pixels avec ligature de cuir) ;
  - pierre en bruit lissé à 5 tons ;
  - minerais en pépites ombrées et cernées ;
  - l'étain en cassitérite brune, pour ne plus le confondre avec l'argent ;
  - blocs de métal biseautés et rivetés.

**Tests** : 4 itérations. Le format des surfaces a changé en 26.3, et deux cycles d'ordre des caractéristiques
sont apparus : une caractéristique en double, puis des minerais dans un ordre différent de celui de NeoForge.
Serveur de test **dans un monde Eldoria** : tous les tests précédents passent ; Marches du Givre trouvées au nord
(z = −1 856), Terres Calcinées au sud (z = +1 536), Profondeurs Luminescentes sous terre (y = −17),
centre tempéré, mer profonde à 9 000 blocs.

**Prochaine étape — Phase 2, lot 2 : l'identité des biomes**
- Blocs propres à chaque biome : pierre de givre, cristal de givre, bois ancestral, mycélium luminescent,
  champignons géants, roche calcinée, soufre…
- Végétation : arbres millénaires de la Sylve, champignons et cristaux des Profondeurs.
- Minerais du GDD : fer gelé, cristal d'éther, minerai de nuit, fer volcanique, soufre.
- Puis le lot 3 : premières structures (ruines, tours de guet, forges abandonnées) et grottes spéciales.

---

## 0.1.1 (version de test) — Phase 2, lot 2 et refonte visuelle HD

Numérotation remise à 0.1.1 à la demande du joueur pour la première version de test publique.

**Travail effectué**
- **Refonte visuelle complète en pixel art HD** : objets et blocs en 128×128, habitant et armures portées ×4 ;
  moteur de rendu (relief, éclairage, matières) suivi d'une passe pixel art à palettes à décalage de teinte.
- **Ressources des biomes d'Eldoria** : fer gelé, nocturnite (minerai de nuit), fer volcanique ; cristal de givre,
  éclat d'éther, soufre ; pierre de givre, mycélium luminescent, roche calcinée (surfaces et sols de grottes).
- **Carte du monde** : commande de développement `/terresoubliees carte` (console), dessinée par le générateur.
- Écran de la fonderie : la barre du creuset ne chevauche plus la flamme.

**Tests** : serveur de test dans un monde Eldoria, tous les tests verts (blocs, objets, fonderie, équipement,
bûcheron, géographie, fer gelé naturel au nord, carte écrite).


- Publication des versions : la CI crée la release `v<version>` toute seule quand `docs/versions/<version>.md` existe
  (titre = première ligne, notes = le reste). Galerie d'aperçus dans `docs/images/` et dans le README.

---

## 0.1.2 (version de test) — style rustique

Le joueur ne voulait plus du pixel art : direction artistique refaite d'après ses références (village médiéval
chaleureux, mur de moellons réaliste). Choix validés : tout le jeu (pack intégré), objets réalistes, 128×128,
shaders plus tard (Iris n'existe pas encore pour NeoForge 26.3).

**Travail effectué**
- Moteur `outils/rustique/` : matières peintes par relief et éclairage (maçonneries, roches, bois, herbe, mousse,
  minerais, métaux, cristaux), toutes raccordables ; variantes moussues alignées sur les mêmes pierres.
- 47 textures de blocs du mod repeintes, 39 objets et les textures portées en style réaliste.
- Pack intégré « Rustique » : 94 textures de Minecraft (pierres, sols, herbe, bois de 6 essences, feuillages,
  minerais, neige, glace, basalte, porte…), activé une fois au premier lancement.
- Nouveaux blocs de construction : moellons, moellons moussus, torchis, colombage (cadre, croix, diagonale),
  bardeaux ; escaliers et dalles (moellons, moellons moussus, bardeaux), recettes et tailleur de pierre.

**Tests** : blocs de construction posés, escalier orienté, dalle double qui rend deux dalles, butin des escaliers.

---

## 0.1.3 (version de test) — armures en volume

D'après le tableau d'armures du joueur. Choix validés : tout d'un coup, volume 3D (GeckoLib), bonus de set,
mithril et adamantite en minerais rares.

**Travail effectué**
- 17 sets en volume : mithril, adamantite ; glaciaire, volcanique, forestière, marécageuse, désertique, côtière,
  corrompue ; runique, sacrée, ancienne, ultime ; garde royale, explorateur, sorcier, tempête.
- Modèles GeckoLib générés (cimiers, cornes, capuches, capes, tabard, épaulières, fourrures, tassettes, robe)
  et textures peintes (lames, garnitures, lave, runes, givre, mousse, circuits, éclairs…).
- Bonus des sets complets (vitesse, résistance, feu, gel, poison, faim, respiration, vision nocturne, force…).
- Mithril (montagnes, Hautes Terres) et adamantite (fond du monde, Profondeurs Luminescentes).
- Pack Rustique : armures de cuir, mailles, cuivre, fer, or, diamant et netherite repeintes (icônes et portées).

**Tests** : set complet sur un porte-armure, une pièce de chacun des sets, minerais et lingots des nouveaux métaux.
Le rendu porté (client) n'est pas testable sur le serveur de test : à vérifier en jeu.

---

## 0.1.4 (version de test) — esthétique

Demande du joueur : continuer le design et l'esthétique, avec des designs **plus variés**.

**Travail effectué**
- Armures : un plan de construction propre à chaque set (silhouettes et matières différentes : roche et lave,
  crâne et champignons, turban et voile, bois de cerf, auréole et ailes, couronne, chapeau de sorcier, sac à dos,
  carapace, asymétrie de l'armure corrompue…) ; icônes rendues depuis les modèles 3D.
- Pack Rustique : 48 textures d'ateliers et d'objets de village, chacun avec son style (four à arche de brique,
  fumoir en rondins, haut fourneau riveté, verre au plomb…).
- Fonderie : interface peinte (au lieu des aplats) et carnet des alliages sur parchemin.

---

## 0.2.0 (première version d'essai) — style 32×32, villages, créatures, compétences

Demandes du joueur : une esthétique plus « Minecraft » (choix : **32×32**, pixels nets), puis continuer le
développement (villages, biomes et structures, créatures et combat, compétences) et livrer une version d'essai.

**Travail effectué**
- Style : toutes les textures (blocs du mod, pack Rustique, objets, armures, interface, habitant) sont peintes en
  grand puis réduites en pixel art 32×32 (`outils/rustique/pixel.py` : palette limitée, sans tramage).
- Villages : métiers donnés avec un outil ; fermier (récolte, replante, sème), garde (rondes, combat), maçon
  (chantiers) ; faim et repas ; niveaux et capacité selon les bâtiments ; fiche du village détaillée ;
  plans chaumière, grenier, tour de guet (`outils/batiments.py`) ; commande `/village`.
- Structures d'Eldoria : tour de guet en ruine, cercle de pierres, campement abandonné ; gabarits NBT écrits par
  `outils/batisseur.py`, placés par des structures « jigsaw » avec leurs ensembles de placement.
- Créatures GeckoLib (`outils/creatures.py`) : loup des neiges (meute, morsure), sanglier (charge), cerf (fuite) ;
  apparitions dans les biomes d'Eldoria ; butins ; œufs ; fourrure, défense, venaison.
- Compétences : 5 branches, expérience par activité, bonus passifs par modificateurs d'attributs ; `/competences`.

**Tests** : créatures et butins, objets, gabarits et recherche des structures, maçon qui pose les premiers blocs,
fermier qui récolte et replante, garde qui tue un zombie, chaumière terminée, fiche du village, commandes.

---

## 0.2.1 — nouveaux designs (créatures, bâtiments, ruines)

Retour du joueur sur les aperçus de la 0.2.0 : créatures, bâtiments et ruines jugés moches ; style visé : celui des
mods populaires (Alex's Mobs, MineColonies).

**Travail effectué**
- Moteur d'aperçu `outils/rendu3d.py` + `outils/apercu_monde.py` : perspective, ombrage de Minecraft, occlusion
  ambiante, teintes de biome, modèles des blocs (escaliers, vitres, portes, trappes, lanternes…). Les aperçus
  ressemblent désormais à des captures du jeu.
- Créatures (`outils/creatures.py`) refaites : os inclinés (convention Blockbench/GeckoLib), 22 à 30 cubes,
  peinture par matières et décors (mèches, dos, ventre, yeux, truffe, sabots, miroir), mâchoire animée.
- Bâtiments (`outils/batiments.py`) refaits : maison à colombages en encorbellement avec lucarnes, grange avec
  appentis, tour de guet à hourd ; nouveau bloc « poutre » ; ruines dérivées des bâtiments (lierre, toiles,
  éboulis, plus de blocs flottants : `Grille.retirer_flottants`).
- Les lanternes suspendues sont posées par le maçon après le bloc qui les porte.

---

## 0.2.2 — habitants par métier, puits, forge

Demande du joueur : « encore davantage de production sur les graphismes ».

**Travail effectué**
- Habitants (`outils/habitants.py`) : un modèle GeckoLib par métier (coiffes et accessoires en volume : chapeau de
  paille, chapel de fer à nasal et épaulières, bonnet, coiffe de lin, capuche) et une texture par métier et par
  apparence (5 × 4). Côté jeu, `ModeleHabitant` choisit modèle et texture grâce au métier et à l'apparence
  synchronisés (`SynchedEntityData`) et transmis au rendu par des `DataTicket`.
- Deux plans : puits (effet « puits » : soins) et forge (effet « atelier » : maçon 1,5 fois plus rapide), avec
  recettes et icônes.
- Textures de chêne, de sapin et de bardeaux plus contrastées.
- Moteur d'aperçu : caméra libre pour les plans rapprochés, sol corrigé sous les chemins.

**Tests** : serveur de test 26.3 : le puits et la forge sont bâtis par `/village chantier` + `/village terminer`
(eau du puits et fonderie vérifiées), en plus de tous les tests précédents.

---

## 0.2.3 — boulangerie, scierie, marché, feuillage

Suite de la demande « encore davantage de production sur les graphismes ».

**Travail effectué**
- Trois plans (`outils/batiments.py`) : boulangerie (four bombé en briques, comptoir et gâteau), scierie (hangar
  de charpente, banc de sciage), étal de marché (auvent rayé), avec icônes et recettes.
- Ateliers (`production/Production.java`) : effet « four » (3 blés → 1 pain), effet « scierie » (bûches →
  planches, plafond de 64), effet « marché » (recrutement moins cher). Ils tournent au dépôt d'une récolte, avant
  un repas, ou avec `/village produire`.
- Pack Rustique : feuillage en touffes bombées (`matieres.feuillage_touffes`, `aiguilles_touffes`), herbe en
  petites touffes, nouvelles textures de citrouille, melon, gâteau et laine (16 couleurs).
- Aperçus : vue d'ensemble du village avec arbres, vues de face des ateliers.

**Tests** : sur le serveur de test 26.3, les trois ateliers sont bâtis par `/village chantier` +
`/village terminer`, puis `/village produire` change 6 blés en pain et 4 bûches de chêne en planches.

---

## 0.2.4 — boulanger, scieur, marchand

Demande du joueur : « fais la suite » (métiers des ateliers).

**Travail effectué**
- Trois métiers (`Metier` : BOULANGER, SCIEUR, MARCHAND) et leurs outils (pelle à enfourner, scie, balance), avec
  icônes et recettes ; tenues dessinées dans `outils/habitants.py` (toque et farine, feutre et sciure, pourpoint
  galonné et béret à plume).
- `TravailAtelier` : l'artisan va à son atelier (ancre du bâtiment), y travaille 5 secondes, puis rapporte au
  coffre ; `Production.artisan` applique son rendement (2 blés → 1 pain ; 1 bûche → 5 planches, lots de 16,
  plafond 128).
- Marchand : `Habitant` implémente `Merchant` ; `Commerce` construit les offres à partir du coffre du village et
  range les achats dans le coffre (ou retire ce qui est vendu) après chaque échange.

**Tests** : sur le serveur de test 26.3, un boulanger et un scieur font leur tournée (au moins 5 pains pour
10 blés, 20 planches pour 4 bûches), et `/village offres` liste les offres du marchand (au moins 8).

---

## 0.2.5 — shaders

Question du joueur : « pourquoi les shaders ne fonctionnent pas ».

**Cause** : le modpack ne contenait pas de chargeur de shaders. Iris n'existait pas pour NeoForge 26.3 au début du
projet (voir la décision « shaders plus tard ») ; la version 1.12.3 pour NeoForge 26.3 est sortie le 5 décembre 2026.

**Travail effectué**
- `ci/shaders.txt` + `ci/mrpack_fichiers.py` : le modpack référence Sodium 0.9.3, Iris 1.12.3 (NeoForge 26.3) et
  Complementary Reimagined r5.10.1 sur Modrinth ; la CI télécharge chaque fichier, recalcule sha1, sha512 et taille,
  vérifie qu'ils correspondent à l'API, et affiche les versions de NeoForge et de Minecraft demandées par les mods.
- `config/iris.properties` dans les overrides : shaders activés avec le pack fourni.
- Guide : section « Shaders » (modpack, installation à la main, pièges : OptiFine, dossier resourcepacks, version
  Fabric).

---

## 0.3.0 « Aventure » — pillards, raids, crypte et premier boss

Demande du joueur : « une vraie version de test avec quelque chose d'intéressant à tester », et une feuille de route
avec le taux d'avancement (docs/ROADMAP.md : 40 % avant cette version, 44 % après).

**Travail effectué**
- `outils/ennemis.py` : modèles GeckoLib humanoïdes (même squelette que les habitants) avec armes en volume :
  pillard (capuche, foulard, épée), pillard archer (arc, carquois), revenant (crâne, mailles rouillées), Roi Revenant
  (couronne, cape, grande épée ; rendu 1,4 fois plus grand) ; animations de tir, de coup lourd et d'invocation.
- Entités : `Pillard` (cible de raid sauvegardée, marche vers le village), `PillardArcher` (tir à l'arc),
  `Revenant` (mort-vivant), `RoiRevenant` (barre de boss, coup de zone, deuxième phase avec invocation).
- `village/Raid.java` : raids nocturnes déclenchés par la pierre de fondation (désormais « ticker » côté serveur),
  barre de progression, bonus des gardes avec une tour, victoire (émeraudes) ou fuite (pillage limité) ; réglages
  dans la configuration ; `/village raid`.
- Crypte du Roi Oublié : structure jigsaw enterrée (départ à −14 sous la surface, sans adaptation du terrain) ;
  le gabarit place désormais des créatures persistantes (format relevé sur un gabarit de village de Minecraft).
- Parchemin de rumeur (recherche de la structure la plus proche par le tag `terresoubliees:crypte`), Lame du Roi.

**Tests** : ennemis, morts-vivants, butins, tir de l'archer, raid jusqu'à la victoire, génération de la crypte
(boss, 4 revenants, salle du trône), rumeur ; tous les tests précédents.

---

## 0.4.0 « Progression » — recherches du village, niveaux de bâtiments, trois métiers

**Travail effectué**
- `technology/Recherche` : 16 recherches en 6 branches (GDD, section 13), avec coût pris au coffre du village,
  durée, prérequis et niveau de village. L'état (terminées, en cours, avancement) est gardé dans la pierre de
  fondation, qui fait avancer la recherche chaque seconde.
- Niveaux du village liés aux recherches (GDD, section 11 : « pas uniquement par des ressources »).
- Bâtiments à niveaux (1 à 3) : champ `niveau` dans la sauvegarde (les anciens mondes passent au niveau 1),
  effets multipliés par le niveau, amélioration contre matériaux après Organisation / Gestion.
- Conseil du village : `MenuConseil` sans emplacements, données synchronisées par `ContainerData` et actions par
  les boutons de menu (comme la table d'enchantement), donc rien à ajouter au protocole réseau ; `EcranConseil`
  dessine l'arbre, les infobulles et la liste des bâtiments.
- Mineur, forgeron, chasseur (outil : pioche, marteau de forgeron, arc), puits de mine et cabane de chasseur,
  tenues dans `outils/habitants.py`. Effets des recherches branchés dans le fermier, la faim, les soins, les gardes
  (modificateurs d'attributs), les raids et le marchand.
- Commandes d'essai : `/village rechercher`, `achever`, `ameliorer`, `artisan`.

**Tests** : lancement, refus et fin des recherches, coût prélevé, niveau requis, capacité, nouveaux bâtiments,
améliorations, production des trois métiers, offres des marchés, armure des gardes.

