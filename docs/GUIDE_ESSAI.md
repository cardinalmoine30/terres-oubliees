# Guide de la version d'essai 0.4.0

Ce guide permet de tout essayer en une heure environ. Les tests automatiques passent sur un serveur, mais l'affichage
(textures, animations, écrans) ne se vérifie qu'en jouant : notez ce qui vous gêne au fil du guide.

## 1. Installer

1. Installer **Minecraft Java 26.3** et **NeoForge 26.3** (installateur sur neoforged.net, profil « NeoForge »).
2. Copier `terresoubliees-0.4.0.jar` dans le dossier `mods` du jeu
   (Windows : `%appdata%\.minecraft\mods`).
   Ou bien : importer `TerresOubliees.mrpack` dans **Modrinth App** ou **Prism Launcher**, qui installent tout seuls.
3. Lancer le jeu. Le pack **« Terres Oubliées — Rustique »** s'active au premier lancement : il habille aussi
   les blocs de Minecraft en 32×32.

### Shaders

Minecraft ne lit pas les packs de shaders tout seul : il faut **Iris**, qui demande **Sodium**.
- **Avec le modpack** (`TerresOubliees.mrpack` dans Modrinth App ou Prism Launcher) : rien à faire, tout est
  téléchargé et les shaders sont actifs (pack Complementary Reimagined).
- **Sans le modpack** : télécharger sur modrinth.com, en choisissant bien **NeoForge** et **26.3** :
  **Sodium** (0.9.3) et **Iris** (1.12.3), les mettre dans `mods` ; mettre le `.zip` d'un pack de shaders
  (Complementary Reimagined, BSL…) dans le dossier `shaderpacks` ; puis **Options → Paramètres vidéo → Packs de
  shaders** et choisir le pack.
- Ce qui ne marche pas : **OptiFine** (il n'existe pas pour NeoForge), un pack de shaders mis dans le dossier
  `resourcepacks`, ou Iris pour Fabric (il faut la version **NeoForge**).
- En jeu : **K** active ou coupe les shaders, **O** ouvre la liste des packs.

## 2. Créer le monde

**Solo → Créer un monde → Plus d'options du monde → Type de monde : « Eldoria (Terres Oubliées) »**.
Mode Créatif pour tout voir vite, ou Survie pour jouer vraiment. Activez les commandes (« Autoriser les
commandes ») pour les raccourcis de ce guide.

L'île est immense : le givre est au nord, les terres calcinées au sud, la mer tout autour.

## 3. Fonder un village

1. Fabriquer une **pierre de fondation** (5 briques de pierre et 1 bannière, disposées `#B#` sur la ligne du haut
   et `###` sur celle du bas) ou la prendre dans l'onglet créatif « Village et nature ».
2. La poser, puis poser **un coffre collé à la pierre** : c'est le stockage du village.
3. Clic droit sur la pierre avec **3 pains** : un habitant arrive (moins cher avec la compétence Commandement).
4. Tendre un outil à l'habitant (clic droit en tenant l'outil) :
   - **hache** → bûcheron (coupe les arbres autour, rapporte les bûches) ;
   - **houe** → fermier (récolte le blé, les carottes… mûrs, replante, sème) ;
   - **épée** → garde (patrouille, tue les monstres du territoire) ;
   - **pelle** → maçon (construit les plans).
   - **pelle à enfourner** → boulanger (2 blés → 1 pain, avec une boulangerie) ;
   - **scie de charpentier** → scieur (1 bûche → 5 planches, avec une scierie) ;
   - **balance de marchand** → marchand (clic droit : écran de commerce ; accroupi : sa fiche).
   L'habitant change de tenue selon son métier (chapeau de paille, bonnet, chapel de fer, coiffe de lin).
5. Clic droit à main nue sur la pierre : **fiche du village** (niveau, habitants, stock, bâtiments, chantier,
   matériau qui manque, habitants affamés, prochain niveau).

Mettre de la **nourriture** dans le coffre : chaque habitant mange une fois par jour. Affamé, il arrête de
travailler (sa fiche l'indique en rouge).

## 4. Construire avec un plan

1. Fabriquer un plan : 2 papiers + 1 charbon + torchis (maison à colombages), blé (grange), moellons (tour de guet),
   seau (puits), lingot de fer (forge), brique (boulangerie), hache en fer (scierie) ou émeraude (étal de marché).
2. Se placer **là où sera la porte**, regarder vers l'endroit où la maison doit s'étendre, et faire
   **clic droit sur le sol** avec le plan (à moins de 32 blocs de la pierre de fondation).
3. Le chat affiche la **liste des matériaux** : les mettre dans le coffre du village.
4. Le **maçon** vient chercher les matériaux et pose les blocs un par un. Accroupi + clic droit avec un plan :
   annule le chantier.

Raccourcis (commandes) :
- `/village chantier <x y z de la pierre> chaumiere <x y z de la porte> north` : ouvre un chantier ;
- `/village terminer <x y z de la pierre>` : construit tout d'un coup (pour voir le résultat) ;
- `/village info <x y z de la pierre>` : fiche du village.

Chaque **maison à colombages** ajoute 2 places, la **tour de guet** 1 place ; la **grange** fait manger deux fois moins.
Le **puits** soigne peu à peu les habitants blessés ; avec une **forge**, le maçon bâtit 1,5 fois plus vite.
La **boulangerie** change le blé du coffre en pain (3 → 1) ; la **scierie** scie les bûches du coffre en planches
(1 → 4, jusqu'à 64 de chaque bois) ; avec un **étal de marché**, recruter coûte un pain de moins. Les ateliers
travaillent quand un habitant dépose sa récolte ou prend son repas, ou tout de suite avec
`/village produire <pierre>`.
Noms des plans pour la commande : `chaumiere`, `grenier`, `tour_de_guet`, `puits`, `forge`, `boulangerie`,
`scierie`, `etal`.
Les poutres des colombages se fabriquent avec 2 bûches (bloc « Poutre de chêne »).
Le village passe **hameau** avec 2 bâtiments et 5 habitants.

## 5. Explorer

- **Créatures** : loups des neiges dans les Marches du Givre (au nord, en meute — prudence), sangliers et cerfs
  dans les Hautes Terres et la Sylve des Anciens. Œufs dans l'onglet « Village et nature ».
- **Structures** :
  - `/locate structure terresoubliees:tour_ruinee` (tour de guet en ruine, coffre au pied de l'échelle) ;
  - `/locate structure terresoubliees:cercle_de_pierres` (offrandes au centre) ;
  - `/locate structure terresoubliees:campement_abandonne` (une pierre de fondation à relever : clic droit dessus).
  - `/locate structure terresoubliees:crypte_du_roi` (premier donjon, voir le parcours ci-dessous).
- **Biomes** : `/locate biome terresoubliees:marches_du_givre` (ou hautes_terres, sylve_des_anciens,
  terres_calcinees, profondeurs_luminescentes).

## 5 bis. Parcours de la 0.3.0 « Aventure » (environ 45 minutes)

1. **Défendre le village** : un village d'au moins 4 habitants, avec un **garde** (épée) et si possible une
   **tour de guet**. Les raids viennent la nuit ; pour ne pas attendre : `/village raid ~ ~-1 ~` debout sur la pierre de
   fondation. Une barre rouge compte les pillards. Aidez les gardes ; à la victoire, des émeraudes arrivent au coffre.
2. **Trouver la crypte** : un **marchand** (balance) vend le **parchemin de rumeur** contre 2 émeraudes. Clic droit :
   « Un vieux récit parle d'une crypte à environ … blocs vers … ». Raccourci : `/locate structure terresoubliees:crypte_du_roi`.
3. **Descendre** : un mausolée de pierre en surface, un escalier de 13 marches. Dans la galerie des gisants,
   attention aux **plaques de pression** contre les murs (pièges à flèches). La salle des gardes abrite
   4 revenants et 2 coffres.
4. **Le Roi Revenant** : dans la salle du trône, au fond. Prévoir une armure de fer au moins, de la nourriture et
   un bouclier. À la moitié de sa vie, il appelle trois revenants. Récompense : la **Lame du Roi Oublié**,
   et 2 coffres au trésor derrière le trône.
5. Les **pillards** rôdent aussi la nuit dans les Hautes Terres et la Sylve des Anciens.

Œufs de pillard, de revenant et du Roi Revenant dans l'onglet « Village et nature ».

## 5 ter. Parcours de la 0.4.0 « Progression » (environ 30 minutes)

1. **Ouvrir le conseil** : clic droit sur la pierre de fondation (accroupi : la fiche dans le chat). L'en-tête dit
   ce qu'il faut pour le prochain niveau du village.
2. **Première recherche** : mettre 8 papiers et 4 pains dans le coffre du village, puis cliquer sur **Recensement**
   (colonne Administration). Elle dure une minute ; la barre se remplit. Le survol de chaque recherche montre son
   effet et son coût ; une tuile rouge veut dire que le coffre n'a pas de quoi payer.
3. **Mine et forge** : construire le **puits de mine** (plan vendu… ou fabriqué : 2 papiers, 1 charbon, 1 pioche en
   fer) et donner une **pioche** à un habitant : il devient mineur. Avec une forge et un **marteau de forgeron**
   (2 lingots de fer en haut à gauche, 1 lingot et 1 bâton au milieu, 1 bâton en bas à droite), un autre habitant
   fond le minerai en lingots.
4. **Chasseur** : plan de la cabane (papier ×2, charbon, arc) et un **arc** à un habitant.
5. **Améliorer un bâtiment** : après la recherche Organisation des métiers, onglet **Bâtiments**, bouton ▲
   (24 moellons, 16 planches, 4 lingots de fer). Une chaumière niveau 2 loge deux fois plus d'habitants.
6. **Défense** : Palissades puis Entraînement militaire et Tours renforcées : lancer ensuite `/village raid` pour voir
   la différence.

Pour aller plus vite en test : `/village rechercher <pierre> <recherche>` puis `/village achever <pierre>`.

## 6. Compétences

`/competences` affiche vos cinq branches. Elles montent en jouant :

| Branche | Comment la faire monter | Bonus par niveau |
|---|---|---|
| Combat | tuer des créatures | +0,25 dégât au corps à corps |
| Artisanat | fabriquer, fondre | +2 % de vitesse de minage |
| Exploration | parcourir le monde | +1 % de vitesse |
| Commandement | recruter, donner des métiers, bâtir | recrutement moins cher, +1 habitant tous les 5 niveaux |
| Commerce | commercer avec les villageois | +0,1 de chance |

Pour essayer vite : `/competences ajouter @s combat 4000` (niveau 10).

## 7. Le reste du mod

- **Fonderie** : bronze (3 cuivre + 1 étain) et acier (fer + charbon).
- **Armes et armures** en bronze et en acier, **17 sets d'armure en volume** avec bonus de set complet.
- **Construction** : moellons, torchis, colombages, bardeaux (escaliers et dalles).

## 8. Donner votre avis

Notez pour chaque point : ce qui est beau, ce qui est moche, ce qui ne marche pas (avec une capture d'écran si
possible). Les fichiers `latest.log` et `crash-reports` du dossier du jeu aident à corriger les erreurs.
