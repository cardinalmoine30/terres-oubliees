# Les Terres Oubliées

Mod Minecraft médiéval-fantastique : explorez une île immense, fondez un village et faites-en une seigneurie.

**Explorez • Construisez • Dirigez**

| | |
|---|---|
| Minecraft | Java Edition **26.3** |
| Chargeur | **NeoForge** 26.3.0.115 |
| Dépendance | GeckoLib (déjà incluse dans le .jar) |
| Version | 0.1.1 — version de test (pixel art HD) |

![Carte d'Eldoria](docs/images/carte_eldoria.png)

## Jouer

1. Installer Minecraft Java 26.3 avec NeoForge 26.3.
2. Télécharger `terresoubliees-0.1.1.jar` dans la release **v0.1.1** (onglet *Releases*).
   La release **dev** contient toujours la toute dernière compilation.
3. Le placer dans le dossier `mods` du jeu, puis créer un monde de type **« Eldoria (Terres Oubliées) »**.

Le fichier `TerresOubliees.mrpack` de la même release s'importe directement dans Modrinth App ou Prism Launcher.

## Aperçu

| Objets (128×128) | Blocs (128×128) |
|---|---|
| ![Objets](docs/images/objets.png) | ![Blocs](docs/images/blocs.png) |

![Premier campement](docs/images/campement.png)

![Régions d'Eldoria](docs/images/regions.png)

## Avancement

| Phase | Contenu | État |
|---|---|---|
| 0 | Préparation technique | ✅ |
| 1 | Fondations : ressources, outils, fonderie, équipement, prototype de village | ✅ |
| 2 | L'île et les 5 premiers biomes | 🟡 lot 1/3 (type de monde Eldoria, climat, 5 biomes) |
| 3 | Villages, habitants, production | ⬜ |
| 4 | Compétences et recherches | ⬜ |
| 5 | Combat, créatures, donjons | ⬜ |
| 6 | Économie et expansion | ⬜ |
| 7 | Les 9 biomes restants | ⬜ |
| 8 | Optimisation et finition | ⬜ |

## Contenu actuel

- **Monde Eldoria** : type de monde à choisir à la création (« Plus d'options du monde » → Type de monde) ;
  île immense, givre au nord, terres calcinées au sud.

- **Métaux** : étain, argent (minerais), bronze et acier (alliages).
- **Fonderie** : bronze plus rentable qu'à la main, acier uniquement ici.
- **Outils** en bronze et en acier ; **armes** (épée courte, épée longue, masse, lance) et **armures** en bronze et en acier.
- **Village (prototype)** : pierre de fondation, recrutement contre 3 pains, habitant bûcheron qui coupe les arbres
  et remplit le coffre du village.

## Documentation

- [Document de conception (GDD)](docs/GDD.md)
- [Architecture technique](docs/ARCHITECTURE.md)
- [Journal de développement](docs/JOURNAL.md)

## Développement

La compilation et les tests tournent sur GitHub Actions à chaque envoi. Les journaux de la dernière exécution
sont publiés sur la branche `ci-logs`.

Univers original, indépendant de toute licence existante. Tous droits réservés.
