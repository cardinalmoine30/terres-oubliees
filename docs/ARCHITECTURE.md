# Architecture technique

## Choix validés (phase 0)

| Élément | Choix | Raison |
|---|---|---|
| Édition | Minecraft **Java** | Seule édition qui permet des PNJ, des chaînes de production et une génération de monde de ce niveau |
| Version | **26.3** | Même base que Royaumes Mortels, déjà éprouvée |
| Chargeur | **NeoForge 26.3.0.115** | Registres, génération de monde par données, réseau client/serveur, configuration |
| Animations | **GeckoLib 5.5.7** (inclus dans le .jar) | Modèles et animations Blockbench pour les créatures et les PNJ |
| Java | **25** | Version livrée par Mojang avec la 26.3 |
| Compilation | **GitHub Actions** | Compile, lance un vrai serveur de test, publie le .jar dans la release `dev` |

## Identifiants

- Identifiant du mod : `terresoubliees`. **Ne jamais le modifier**, sinon les mondes existants perdent leur contenu.
- Paquet Java racine : `fr.terresoubliees`.
- Identifiants des blocs et objets en français, minuscules, sans accent : `minerai_etain`, `lingot_etain`…
- Tags communs `c:` en anglais (`c:ingots/tin`) pour rester compatible avec les autres mods.

## Modules (`src/main/java/fr/terresoubliees/`)

| Paquet | Rôle | Phase |
|---|---|---|
| `core` | Point d'entrée, branchement des modules | 0 |
| `config` | Configuration de type `SYNCED` : réglages décidés par le serveur et transmis aux joueurs | 0 |
| `resources` | Définitions des métaux et des raretés | 1 |
| `blocks` | Registre des blocs | 1 |
| `items` | Registre des objets | 1 |
| `ui` | Onglets créatifs, puis menus du village, des compétences, etc. | 1 → 4 |
| `world` | Île d'Eldoria et biomes | 2 |
| `structures` | Ruines, donjons | 2 |
| `village`, `citizens`, `production` | Villages, habitants, chaînes de production | 3 |
| `skills`, `technology` | Arbres de compétences et de recherches | 4 |
| `combat`, `entities` | Équipement, créatures, boss | 5 |
| `economy`, `factions` | Commerce, diplomatie | 6 |
| `data` | Sauvegarde des données | 3 |

Règle : un module peut utiliser `core`, `config` et `resources`, mais deux modules « métier » (par ex. `village` et `economy`)
communiquent par des interfaces ou des événements, jamais par dépendance circulaire.

## Ressources générées

Les fichiers JSON et PNG des métaux (textures, modèles, recettes, butins, tags, traductions, génération)
sont produits par `outils/generer_ressources.py` :

```
python3 outils/generer_ressources.py .
```

Pour ajouter un métal : une ligne dans `outils/generer_ressources.py` **et** dans `resources/Metal.java`, puis relancer le script.
Les textures sont dessinées par le script (aucune texture de Mojang n'est copiée) ; tu peux les remplacer par les tiennes
dans `src/main/resources/assets/terresoubliees/textures/` (pense alors à retirer le métal du script pour ne pas les écraser).

## Style « rustique » (pixel art 32×32)

Toutes les textures sont **peintes par programme** dans un style médiéval (pierre et mortier, bois patiné,
mousse, torchis, métal martelé). Elles sont peintes en grand (128 px par bloc) puis **réduites en pixel art 32×32**
par `pixel.py` : moyenne par zones, netteté, palette limitée (16 à 22 couleurs) sans tramage, transparence franche.
C'est ce qui donne des pixels nets « à la Minecraft » avec plus de détail que le 16×16. Rien n'est copié de Mojang.
Tout est dans `outils/rustique/` :

- `base.py` : bruits raccordables (FFT, avec `fmin` pour éviter les grandes taches répétées), Voronoï raccordable,
  éclairage par carte de hauteur (lumière en haut à gauche, occlusion, ombres portées) ;
- `maconnerie.py` : appareils de pierres en assises (moellons, pierre taillée, briques) et pavés arrondis ;
- `matieres.py` : recettes de matières (roches, sols, herbe en brins, bois au fil, écorces, feuillages, minerais,
  torchis, colombages, bardeaux…) ;
- `mod_blocs.py` : blocs du mod (minerais, métaux forgés, cristaux, blocs des biomes, fonderie, pierre de fondation,
  blocs de construction) ;
- `pack_vanilla.py` : **pack intégré « Rustique »** pour les blocs de Minecraft (`src/main/resources/resourcepacks/rustique`) ;
  les textures teintées par le jeu (herbe, feuillages) restent en niveaux de gris, calibrées à la luminosité de Minecraft ;
- `objets_reels.py` : objets, armures portées et habitant (formes de `outils/hd/`, matières réalistes, rendu lissé) ;
- `ateliers.py` : ateliers et objets de village du pack (établi, fours, tonneau, bibliothèque, foin, tables de
  métiers, métier à tisser, verre au plomb, échelle, trappe, portes) ;
- `interface.py` : interfaces peintes à 4 px par pixel d'interface (fonderie, flamme, flèche, parchemin),
  affichées par `EcranFonderie` avec `blit(RenderPipelines.GUI_TEXTURED, …)` mis à l'échelle.

Le pack est déclaré par `ui/client/PackRustique.java` (`AddPackFindersEvent`) et activé **une seule fois** au premier
lancement (fichier repère `config/terresoubliees-pack-rustique.txt`) : le joueur peut ensuite le retirer dans
Options → Packs de ressources. Format du pack : 97 (Minecraft 26.3).

```
python3 outils/generer_ressources.py .                         # modèles, recettes, butins, langues
python3 outils/generer_monde.py . <données de Minecraft>      # monde d'Eldoria
python3 outils/rustique/generer_rustique.py .                 # toutes les textures + le pack intégré
```

`generer_rustique.py` s'arrête en erreur si un bloc ou un objet n'a pas de texture, ou si une texture du pack ne
correspond à aucun nom de Minecraft 26.3 (`outils/rustique/noms_vanilla.txt`). Le rendu est déterministe.

**Formats 26.3 utiles** : butin des dalles doubles avec `"condition": {"type": "minecraft:match_block", "blocks": …,
"state": {"type": "double"}}` ; `/setblock` recalcule la forme des escaliers selon les voisins.

## Armures en volume (GeckoLib)

Les 17 sets d'armures de `items/Armures.java` sont des `ArmureGeo` (objets GeckoLib) : leur rendu porté vient d'un
modèle 3D commun aux quatre pièces du set, dessiné par `ui/client/RenduArmure.java` (GeckoLib 5.5.7,
`GeoArmorRenderer` avec `getBoneNameForSegment` surchargé). Os du modèle : `casque`, `corps`, `brasDroit`,
`brasGauche`, `jambeDroite`, `jambeGauche`, `botteDroite`, `botteGauche` ; pivots identiques au modèle humanoïde
de Minecraft. L'apparence de Minecraft (`assets/terresoubliees/equipment/<set>.json`) n'a aucune couche.

Tout est produit par `outils/armures/` :
- `donnees.py` : les sets (recette métal + emblème, couleurs, bonus) ;
- `modeles.py` : un **plan de construction par set** (`FORMES`, vocabulaire de la classe `Plan` : heaumes et
  visages, capuche, turban, chapeau, cornes, bois de cerf, couronne, auréole, panache, capes, tabard, sac à dos,
  carapace, épaulières variées…) ; UV « boîte » rangées dans une texture 128×128 texels peinte à 4 px/texel puis réduite à 2 px/texel ;
  matières peintes (métal en lames, écailles, roche et lave, écorce, cristal, os, mousse, chitine, ardoise…) ;
- `apercu3d.py` : petit moteur de rendu (projection orthographique + tampon de profondeur) pour les aperçus
  et pour les **icônes**, rendues depuis le modèle 3D de chaque pièce ;
- `icones.py` : icônes (rendu 3D), nouveaux métaux, armures de Minecraft repeintes (icônes + textures portées) ;
- `ressources.py` : objets, recettes, tags de réparation, langues (accords des adjectifs), animations vides.

Bonus des sets complets : `items/BonusArmures.java` (événement `PlayerTickEvent.Post`, effets renouvelés chaque seconde).

## Monde d'Eldoria (phase 2)

Le type de monde « Eldoria » est entièrement en données, produit par `outils/generer_monde.py` à partir des fichiers
de génération de Minecraft 26.3 :

```
# 1. extraire les données de Minecraft (une fois) : relancer la CI avec EXTRAIRE_VANILLA=1 dans ci/api.sh,
#    puis récupérer le dossier vanilla/ de la branche ci-logs
# 2. générer
python3 outils/generer_ressources.py .
python3 outils/generer_monde.py . <dossier>/data/minecraft/worldgen
```

- **Forme de l'île** (`density_function/eldoria/continents`) : `distance_to_point` au centre, rayon 5 000 blocs,
  transition de 600 blocs, ondulation géante de ±900 blocs (caps, golfes) et le bruit de continentalité de Minecraft
  pour les détails ; un anneau d'îlots vers 6 750 blocs ; mer profonde au-delà.
- **Climat** (`density_function/eldoria/temperature`) : `gradient` sur l'axe z (nord froid, sud chaud, ±4 500 blocs)
  + 30 % du bruit de température de Minecraft.
- Seules les fonctions de relief qui dépendent de la continentalité ou de la température sont recopiées
  (dossier `eldoria/`) ; tout le reste réutilise Minecraft.
- **Surfaces** (`material_rule/eldoria`) : neige et glace dans les Marches du Givre ; pierre noire, basalte et magma
  dans les Terres Calcinées ; puis les règles de Minecraft.
- **Biomes** : copies de biomes proches de Minecraft (plaines, forêt sombre, taïga enneigée, badlands, grottes luxuriantes)
  avec les couleurs et les minerais d'Eldoria ; mers, plages et rivières de Minecraft.
- **Piège** : l'ordre des caractéristiques doit être le même dans tous les biomes. Les modificateurs de biomes de
  NeoForge ajoutent nos minerais aux biomes de Minecraft par ordre alphabétique : nos biomes doivent suivre le même
  ordre, et une même caractéristique ne peut pas apparaître deux fois dans un biome.

## Formats de données 26.3 à respecter

- Tables de butin : `"condition"` (singulier, objet avec `"type"`) et `"modifier"` à la place de `"conditions"` / `"functions"`.
  L'ancien format est ignoré en silence (cause des avertissements « Unreachable entry » de Royaumes Mortels).
- Caractéristiques configurées : dossier `worldgen/feature/`.
- Tags : dossiers au singulier (`tags/block`, `tags/item`).
- Outils : `AxeItem`, `ShovelItem`, `HoeItem` n'existent plus. Un outil = `Item::new` + `Item.Properties.pickaxe/axe/shovel/hoe/sword/spear`.
  L'enchantement dépend des tags `minecraft:pickaxes`, `axes`, `shovels`, `hoes`, `swords`.
- Génération : `configured_feature` devient `feature` ; `surface_rule` devient `material_rule` (registre à part) ;
  dans une règle, `result_state` est un simple identifiant de bloc ; fonctions de densité : `left`/`right`,
  `input`, `cache`, `gradient`, `distance_to_point`, `clamp`, `sub`, `div`… ; paramètres de climat inchangés
  (`temperature`, `humidity`, `continentalness`, `erosion`, `weirdness`, `depth`, `offset`).
- Textures : `outils/dessin.py` (pierres, minerais, blocs) et `outils/sprites.py` (objets dessinés pixel par pixel).
- Configuration : types `LOCAL`, `CLIENT`, `SYNCED`, `STARTUP` (plus de `COMMON` ni `SERVER`).
- Sauvegarde : `ValueInput` / `ValueOutput` (plus de `CompoundTag` direct) ; inventaires avec
  `SimpleContainer.storeAsItemList(sortie.list("Sac", ItemStack.CODEC))`.
- Écrans : `GuiGraphicsExtractor`, `extractBackground`, `extractLabels`, `g.fill`, `g.text`, `g.item`.
- Entités : `EntityType.create(niveau, EntitySpawnReason)`, `snapTo` (ex-`moveTo`) ; `BlockPos.findClosestMatch`
  et `LivingEntity.swing(main)` n'existent plus.
- Recherche d'une classe déplacée : ajouter son nom dans `ci/api.sh` ou `ci/api.txt`, la CI exporte sa position et ses signatures.

## Tests automatiques (CI)

À chaque envoi sur GitHub :

1. compilation (`./gradlew build`) ;
2. démarrage d'un vrai serveur NeoForge 26.3 avec le mod ;
3. exécution de `ci/commandes.txt` (pose des blocs, création des objets, génération d'un filon) ;
4. échec si le serveur plante, si un test n'affiche pas son « OK », ou si **un avertissement ou une erreur cite le mod** ;
5. journaux publiés sur la branche `ci-logs`, `.jar` et `.mrpack` publiés dans la release `dev`.

## Performances (à respecter dès la phase 3)

- Simulation de gestion périodique (toutes les N secondes), jamais à chaque tick.
- Les villages hors zone chargée sont calculés de façon abstraite (production par intervalle), sans entités.
- Données de gestion séparées des entités physiques des habitants.

## Villages, plans et structures (version 0.2)

- `outils/batisseur.py` : grille de blocs (murs, boîtes, coffres à butin, ruine), sorties **plan** (JSON ordonné
  couche par couche : vides, blocs, puis blocs accrochés) et **gabarit** (NBT de structure de Minecraft, écrit à la
  main en Python, relu pour vérification).
- `outils/batiments.py` : chaumière, grenier, tour de guet (plans du maçon) ; tour en ruine, cercle de pierres,
  campement abandonné (structures d'Eldoria).
- Java : `village/Plan` (lecture des plans, rotation selon le regard du joueur), `village/EntiteFondation`
  (bâtiments, chantier, niveau, fondateur), `citizens/TravailMacon` (matériaux, dégagement, pose, portes et lits
  entiers), `citizens/TravailFermier`, `citizens/PatrouilleGarde`, `village/CommandesVillage`.

## Créatures (version 0.2)

`outils/creatures.py` décrit chaque créature en os et cubes (coordonnées Bedrock, l'avant vers −z), range les
patrons UV « boîte », peint la texture directement en pixel art (2 pixels par texel : fourrure en mèches, ventre,
dos, yeux, truffe, sabots) et écrit les animations (repos, marche, course, attaque). Java : `entities/`.

## Compétences (version 0.2)

`skills/Competences` (expérience par branche, niveau = racine de xp/40, maximum 20) est attachée au joueur
(`AttachmentType`, conservée à la mort). `skills/ModCompetences` écoute les activités (mort d'une créature,
fabrication, fonte, déplacement, commerce ; commandement depuis le village) et applique les bonus par
modificateurs d'attributs transitoires.

Ordre des générateurs : `generer_ressources.py` → `generer_monde.py` → `generer_contenu.py` →
`rustique/generer_rustique.py`.
