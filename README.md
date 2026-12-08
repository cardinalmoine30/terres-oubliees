# Les Terres Oubliées

Mod Minecraft médiéval-fantastique : explorez une île immense, fondez un village et faites-en une seigneurie.

**Explorez • Construisez • Dirigez**

| | |
|---|---|
| Minecraft | Java Edition **26.3** |
| Chargeur | **NeoForge** 26.3.0.115 |
| Dépendance | GeckoLib (déjà incluse dans le .jar) |
| Version | 0.1.4 — version de test (esthétique : armures variées, ateliers, interface) |

![Carte d'Eldoria](docs/images/carte_eldoria.png)

## Jouer

1. Installer Minecraft Java 26.3 avec NeoForge 26.3.
2. Télécharger `terresoubliees-0.1.4.jar` dans la dernière release (onglet *Releases*).
   La release **dev** contient toujours la toute dernière compilation.
3. Le placer dans le dossier `mods` du jeu, puis créer un monde de type **« Eldoria (Terres Oubliées) »**.

Le fichier `TerresOubliees.mrpack` de la même release s'importe directement dans Modrinth App ou Prism Launcher.

Au premier lancement, le pack intégré **« Terres Oubliées — Rustique »** s'active tout seul : il habille aussi les
blocs de Minecraft (pierre, bois, herbe, feuillages…) dans le style du mod. On peut le retirer dans
Options → Packs de ressources.

## Aperçu

![Armures en volume](docs/images/armures.png)

![Chaumière à pans de bois et ateliers](docs/images/campement.png)

![Ateliers du pack Rustique](docs/images/ateliers.png)

![Écran de la fonderie](docs/images/fonderie.png)

![Blocs du mod](docs/images/blocs.png)

![Pack Rustique : blocs de Minecraft](docs/images/pack_rustique.png)

![Objets](docs/images/objets.png)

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
- **Armures en volume** (modèles GeckoLib) : 17 sets — mithril, adamantite, 7 armures régionales, 4 avancées,
  4 spéciales — avec un bonus quand on porte le set complet ; armures de Minecraft repeintes dans le pack.
- **Mithril** (montagnes) et **adamantite** (fond du monde) : nouveaux minerais rares.
- **Construction médiévale** : moellons (et moussus), torchis, trois colombages (pans de bois), bardeaux ;
  escaliers et dalles de moellons et de bardeaux.
- **Pack « Rustique »** intégré : 142 blocs de Minecraft repeints en pixel art 32×32 (dont les ateliers de village)
  et les armures de Minecraft.
- **Interface peinte** de la fonderie (pierre de forge, cadre de bois et de fer, carnet sur parchemin).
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
