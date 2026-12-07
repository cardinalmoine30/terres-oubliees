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

## Textures HD en pixel art

Toutes les textures du mod sont en **pixel art haute définition** : objets et blocs en **128×128**, habitant et armures
portées en ×4 (256×256 et 256×128). Elles sont produites par `outils/hd/` :

- `moteur.py` : chaque objet est une pile de pièces (forme, relief en biseau / bombé / facette, matière) éclairées
  (lumière en haut à gauche, reflets, reflet d'environnement des métaux, ombres de contact), puis une passe
  **pixel art** donne à chaque pixel une couleur exacte de la palette de sa matière et un contour d'un pixel ;
- `objets.py` : dessins des objets et palettes à décalage de teinte (ombres froides, lumières chaudes) ;
- `blocs.py` : blocs raccordables (roche, minerais, plaques rivetées, cristaux facettés, briques, fonderie…) ;
- `portes.py` : armures portées et habitant (disposition « box UV » de Minecraft, ×4).

```
python3 outils/generer_ressources.py .                         # modèles, recettes, textures de base
python3 outils/generer_monde.py . <données de Minecraft>      # monde d'Eldoria
python3 outils/hd/generer_hd.py .                             # remplace toutes les textures par les versions HD
```

`generer_hd.py` s'arrête en erreur si une texture du mod n'a pas de version HD.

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
