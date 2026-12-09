# Les Terres Oubliées

Mod Minecraft médiéval-fantastique : explorez une île immense, fondez un village et faites-en une seigneurie.

**Explorez • Construisez • Dirigez**

| | |
|---|---|
| Minecraft | Java Edition **26.3** |
| Chargeur | **NeoForge** 26.3.0.115 |
| Dépendance | GeckoLib (déjà incluse dans le .jar) |
| Version | 0.4.0 « Progression » — recherches du village, niveaux de bâtiments, mineur, forgeron, chasseur |

![Carte d'Eldoria](docs/images/carte_eldoria.png)

## Jouer

1. Installer Minecraft Java 26.3 avec NeoForge 26.3.
2. Télécharger `terresoubliees-0.4.0.jar` dans la dernière release (onglet *Releases*).
   La release **dev** contient toujours la toute dernière compilation.
3. Le placer dans le dossier `mods` du jeu, puis créer un monde de type **« Eldoria (Terres Oubliées) »**.

Le fichier `TerresOubliees.mrpack` de la même release s'importe directement dans Modrinth App ou Prism Launcher.
Il installe aussi Sodium, Iris et le pack de shaders Complementary Reimagined (shaders activés d'office).

**Guide pas à pas de la version d'essai : [docs/GUIDE_ESSAI.md](docs/GUIDE_ESSAI.md).**

Au premier lancement, le pack intégré **« Terres Oubliées — Rustique »** s'active tout seul : il habille aussi les
blocs de Minecraft (pierre, bois, herbe, feuillages…) dans le style du mod. On peut le retirer dans
Options → Packs de ressources.

## Aperçu

![Puits de mine et cabane de chasseur](docs/images/mine_cabane.png)

![Raid de pillards sur le village](docs/images/raid.png)

![Crypte du Roi Oublié](docs/images/crypte.png)

![Place du village : habitants par métier, forge, maison, puits, grange](docs/images/place_village.png)

![Village : maison à colombages, tour de guet, grange, puits, forge, boulangerie, scierie, étal, habitants](docs/images/village.png)

![Habitants : marchand, scieur, boulanger, maçon, garde, fermier, bûcheron, sans métier](docs/images/habitants.png)

![Puits et forge](docs/images/puits_forge.png)

![Boulangerie, scierie, étal de marché](docs/images/nouveaux_batiments.png)

![Style 32×32 : chaumière à pans de bois et ateliers](docs/images/campement.png)

![Plans du village : maison à colombages, grange, tour de guet](docs/images/plans.png)

![Créatures : loup des neiges, sanglier, cerf](docs/images/creatures.png)

![Structures : tour en ruine, cercle de pierres, campement abandonné](docs/images/structures.png)

![Objets du village et de la nature](docs/images/objets_village.png)

![Armures en volume](docs/images/armures.png)

![Ateliers du pack Rustique](docs/images/ateliers.png)

![Écran de la fonderie](docs/images/fonderie.png)

![Blocs du mod](docs/images/blocs.png)

![Pack Rustique : blocs de Minecraft](docs/images/pack_rustique.png)

![Objets](docs/images/objets.png)

## Avancement

Avancement global : **52 %** de la version 1.0 — détail dans la [feuille de route](docs/ROADMAP.md).

| Phase | Contenu | État |
|---|---|---|
| 0 | Préparation technique | ✅ |
| 1 | Fondations : ressources, outils, fonderie, équipement, prototype de village | ✅ |
| 2 | L'île et les 5 premiers biomes | 🟡 lot 1/3 (type de monde Eldoria, climat, 5 biomes) |
| 3 | Villages, habitants, production | 🟡 11 métiers, 10 bâtiments, faim, niveaux, conseil du village |
| 4 | Compétences et recherches | 🟡 compétences du personnage, 16 recherches du village, niveaux de bâtiments |
| 5 | Combat, créatures, donjons | 🟡 ennemis, raids, crypte et premier boss |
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
- **Villages** : pierre de fondation, recrutement contre des pains, métiers donnés avec un outil (bûcheron, fermier,
  garde, maçon), faim, niveaux (campement → cité) ; **plans de construction** (chaumière, grenier, tour de guet)
  bâtis bloc par bloc par le maçon avec les matériaux du coffre du village ; commande `/village`.
- **Créatures** : loup des neiges, sanglier, cerf (modèles GeckoLib) ; fourrure, défense, venaison.
- **Progression (0.4)** : conseil du village (écran), 16 recherches en 6 branches, niveaux de bâtiments, puits de mine,
  cabane de chasseur, mineur, forgeron, chasseur.
- **Aventure (0.3)** : pillards (épéiste, archer), raids nocturnes sur les villages, revenants, crypte du Roi Oublié,
  le Roi Revenant (boss) et sa lame, parchemin de rumeur vendu par le marchand.
- **Structures d'Eldoria** : tours de guet en ruine, cercles de pierres, campements abandonnés.
- **Compétences** : combat, artisanat, exploration, commandement, commerce ; bonus passifs ; commande `/competences`.

## Documentation

- [Document de conception (GDD)](docs/GDD.md)
- [Architecture technique](docs/ARCHITECTURE.md)
- [Feuille de route et avancement](docs/ROADMAP.md)
- [Journal de développement](docs/JOURNAL.md)

## Développement

La compilation et les tests tournent sur GitHub Actions à chaque envoi. Les journaux de la dernière exécution
sont publiés sur la branche `ci-logs`.

Univers original, indépendant de toute licence existante. Tous droits réservés.
