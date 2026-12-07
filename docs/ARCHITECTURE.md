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

## Formats de données 26.3 à respecter

- Tables de butin : `"condition"` (singulier, objet avec `"type"`) et `"modifier"` à la place de `"conditions"` / `"functions"`.
  L'ancien format est ignoré en silence (cause des avertissements « Unreachable entry » de Royaumes Mortels).
- Caractéristiques configurées : dossier `worldgen/feature/`.
- Tags : dossiers au singulier (`tags/block`, `tags/item`).
- Outils : `AxeItem`, `ShovelItem`, `HoeItem` n'existent plus. Un outil = `Item::new` + `Item.Properties.pickaxe/axe/shovel/hoe/sword/spear`.
  L'enchantement dépend des tags `minecraft:pickaxes`, `axes`, `shovels`, `hoes`, `swords`.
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
