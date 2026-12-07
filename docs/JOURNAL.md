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
