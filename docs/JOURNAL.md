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
