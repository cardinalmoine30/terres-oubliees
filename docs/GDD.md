# LES TERRES OUBLIÉES
## Document de conception — Game Design Document & Cahier des charges technique

**Projet :** Mod Minecraft – Médiéval fantastique, gestion de village et exploration  
**Nom de travail :** Les Terres Oubliées  
**Version du projet :** 0.1 – Concept initial  
**État :** Phase 0 validée (Java 26.3 / NeoForge / GeckoLib)  
**Jeu cible :** Minecraft  
**Développement :** Progressif, modulaire et évolutif

---

# PARTIE I — VISION DU PROJET

## 1. Concept général

Les Terres Oubliées est un mod Minecraft qui transforme l'expérience de survie classique en une aventure médiévale-fantastique axée sur l'exploration, la construction, la gestion de communautés et la progression.

Le joueur commence comme un simple aventurier dans un monde immense et mystérieux. Il devra survivre, récolter des ressources, découvrir des territoires inconnus et progressivement bâtir sa propre communauté.

Au fil de son aventure, son campement pourra devenir un hameau, puis un village, un bourg, une cité fortifiée et finalement une véritable seigneurie.

Le joueur ne sera pas uniquement un combattant ou un constructeur : il deviendra également administrateur, commerçant, artisan, explorateur et dirigeant.

Le mod doit proposer un univers original, indépendant de toute licence existante.

**Direction artistique :**
- Médiéval européen et chevaleresque.
- Architecture féodale, fortifications et châteaux.
- Fantastique discret, mystérieux et ancien.
- Créatures originales inspirées du folklore médiéval.
- Magie rare, puissante et mystérieuse.
- Environnements détaillés et immersifs.

Aucun élément de Warhammer, Age of Sigmar ou autre univers sous licence ne doit être repris.

## 2. Les piliers fondamentaux

Le développement doit respecter six piliers.

1. **Exploration :** une immense île générée procéduralement, comprenant des environnements variés et des secrets.
2. **Gestion :** une population vivante avec des besoins, des métiers et des comportements.
3. **Construction :** des bâtiments fonctionnels, évolutifs et visuellement cohérents.
4. **Progression :** deux arbres de compétences distincts, personnel et collectif.
5. **Artisanat :** de nouveaux matériaux, minerais, équipements et chaînes de production.
6. **Aventure :** des ruines, donjons, créatures, factions et événements dynamiques.

## 3. Boucle de gameplay

La progression doit naturellement encourager le joueur à alterner entre exploration et développement.

1. Explorer un nouveau territoire.
2. Découvrir des ressources et des lieux intéressants.
3. Ramener les matériaux au village.
4. Développer les infrastructures.
5. Recruter de nouveaux habitants.
6. Débloquer des technologies et compétences.
7. Améliorer les équipements et les défenses.
8. Explorer des territoires plus dangereux.
9. Développer de nouveaux avant-postes.
10. Étendre son influence sur l'île.

Chaque étape doit donner accès à de nouvelles possibilités.

---

# PARTIE II — LE MONDE

## 4. Structure générale de la carte

Le monde principal sera une immense île, entourée par un océan.

Elle devra être suffisamment vaste pour permettre plusieurs dizaines d'heures d'exploration sans donner l'impression de parcourir une succession de petites zones.

### Caractéristiques souhaitées

- Une grande île principale.
- Plusieurs îlots secondaires.
- Des chaînes de montagnes.
- Des rivières et lacs.
- Des réseaux souterrains.
- Des régions cachées.
- Des ruines et structures générées.
- Des zones dangereuses nécessitant une préparation.
- Des transitions naturelles entre les biomes.

La carte doit avoir une véritable logique géographique.

Par exemple :
- Les régions glacées peuvent se situer dans les hautes latitudes.
- Les déserts dans les régions chaudes et sèches.
- Les volcans dans les zones géologiquement actives.
- Les forêts tempérées autour des plaines.
- Les biomes souterrains peuvent s'étendre sous plusieurs régions de surface.

La génération du monde doit être pensée pour permettre une exploration progressive, sans interdire artificiellement l'accès à une région.

## 5. Les 14 biomes principaux

Chaque biome doit posséder :
- Une identité visuelle.
- Une génération de terrain spécifique.
- Une végétation particulière.
- Des minerais et ressources exclusifs.
- Des créatures spécifiques.
- Des structures générées.
- Des dangers environnementaux.
- Des possibilités d'exploitation et de développement.

### BIOME 01 — Les Marches du Givre

**Ambiance :** royaume glacé, montagnes, forteresses abandonnées.

Environnement :
- Immenses glaciers.
- Montagnes enneigées.
- Lacs gelés.
- Ruines de châteaux.
- Fortifications ensevelies.
- Tempêtes de neige.

Ressources :
- Fer gelé.
- Cristal de givre.
- Fourrures anciennes.
- Pierre de glace.
- Bois résistant au froid.

Créatures :
- Loups des neiges.
- Ours des glaces.
- Géants du givre.
- Prédateurs des glaciers.

Structures :
- Anciennes forteresses.
- Tours de guet.
- Mines abandonnées.
- Villages ensevelis.

### BIOME 02 — Les Profondeurs Luminescentes

**Ambiance :** gigantesque réseau de cavernes situé sous les Marches du Givre.

Environnement :
- Champignons géants.
- Cristaux violets et bleus.
- Lacs souterrains.
- Racines suspendues.
- Formations rocheuses gigantesques.
- Végétation bioluminescente.

Ressources :
- Mycélium luminescent.
- Cristaux d'éther.
- Minerai de nuit.
- Spores anciennes.
- Pierre phosphorescente.

Créatures :
- Araignées cavernicoles.
- Champignons vivants.
- Vers souterrains.
- Créatures aveugles.

Structures :
- Villages souterrains.
- Temples oubliés.
- Cavernes habitées.
- Anciennes exploitations minières.

### BIOME 03 — Les Terres Calcinées

**Ambiance :** territoire volcanique hostile.

Environnement :
- Volcans actifs.
- Rivières de lave.
- Roches basaltiques.
- Champs de cendres.
- Sources thermales.
- Montagnes noircies.

Ressources :
- Obsidienne.
- Fer volcanique.
- Soufre.
- Cœur magmatique.
- Basalte renforcé.

Créatures :
- Salamandres de lave.
- Golems volcaniques.
- Prédateurs ignés.
- Créatures résistantes à la chaleur.

Structures :
- Forges abandonnées.
- Sanctuaires volcaniques.
- Mines de soufre.
- Forteresses de pierre noire.

### BIOME 04 — La Sylve des Anciens

**Ambiance :** forêt primitive et mystérieuse.

Environnement :
- Arbres millénaires.
- Ruines couvertes de végétation.
- Clairières.
- Rivières.
- Marécages forestiers.
- Racines gigantesques.

Ressources :
- Bois ancestral.
- Résine sacrée.
- Herbes médicinales.
- Écorce ancienne.
- Graines rares.

Créatures :
- Cerfs géants.
- Loups forestiers.
- Gardiens sylvestres.
- Prédateurs arboricoles.

Structures :
- Sanctuaires naturels.
- Villages abandonnés.
- Cercles de pierres.
- Maisons forestières.

### BIOME 05 — Les Marais des Exilés

**Ambiance :** région humide et dangereuse.

Environnement :
- Marécages profonds.
- Brumes toxiques.
- Arbres morts.
- Îlots boueux.
- Ruines sur pilotis.
- Eaux stagnantes.

Ressources :
- Tourbe.
- Plantes toxiques.
- Minerai noir.
- Venins.
- Herbes alchimiques.

Créatures :
- Serpents des marais.
- Insectes géants.
- Créatures amphibies.
- Prédateurs aquatiques.

Structures :
- Villages sur pilotis.
- Cabanes de chasseurs.
- Laboratoires abandonnés.
- Sanctuaires engloutis.

### BIOME 06 — Les Hautes Terres

**Ambiance :** région centrale du développement humain.

Environnement :
- Plaines agricoles.
- Collines.
- Prairies.
- Forêts tempérées.
- Rivières.
- Pâturages.

Ressources :
- Fer classique.
- Cuivre.
- Pierre.
- Céréales.
- Bois commun.
- Ressources animales.

Créatures :
- Cerfs.
- Sangliers.
- Loups.
- Chevaux.
- Prédateurs classiques.

Structures :
- Fermes.
- Villages médiévaux.
- Tours de guet.
- Châteaux en ruine.
- Routes commerciales.

### BIOME 07 — Le Désert des Rois

**Ambiance :** ancienne civilisation disparue.

Environnement :
- Dunes rouges.
- Canyons.
- Oasis.
- Montagnes arides.
- Tempêtes de sable.
- Cités ensevelies.

Ressources :
- Or ancien.
- Cuivre rouge.
- Verre désertique.
- Pierres précieuses.
- Reliques royales.

Créatures :
- Scorpions géants.
- Serpents des dunes.
- Prédateurs nocturnes.
- Gardiens des tombeaux.

Structures :
- Pyramides.
- Palais ensevelis.
- Tombeaux.
- Forteresses désertiques.
- Anciennes cités.

### BIOME 08 — Les Côtes Brisées

**Ambiance :** région maritime sauvage.

Environnement :
- Falaises.
- Plages rocheuses.
- Grottes marines.
- Archipels.
- Épaves.
- Tempêtes.

Ressources :
- Sel.
- Perles.
- Corail.
- Coquillages.
- Ressources marines.

Créatures :
- Requins.
- Crabes géants.
- Prédateurs marins.
- Oiseaux côtiers.

Structures :
- Ports abandonnés.
- Phares.
- Villages de pêcheurs.
- Épaves explorables.
- Fortins côtiers.

### BIOME 09 — Les Terres Corrompues

**Ambiance :** région mystérieuse et profondément hostile.

Environnement :
- Végétation anormale.
- Arbres noirs.
- Brumes violettes.
- Sols altérés.
- Ruines étranges.
- Zones de contamination.

Ressources :
- Essence corrompue.
- Minerais instables.
- Cristaux altérés.
- Matière obscure.
- Artefacts anciens.

Créatures :
- Animaux mutés.
- Gardiens corrompus.
- Créatures nocturnes.
- Prédateurs anormaux.

Structures :
- Temples interdits.
- Forteresses déchues.
- Sanctuaires corrompus.
- Laboratoires oubliés.

### BIOME 10 — La Forêt des Colosses

**Ambiance :** forêt gigantesque où les arbres dominent le paysage.

Environnement :
- Arbres démesurés.
- Passerelles naturelles.
- Racines monumentales.
- Clairières suspendues.
- Villages arboricoles.

Ressources :
- Bois colossal.
- Écorce ancienne.
- Résine dorée.
- Sève cristallisée.

Créatures :
- Cerfs géants.
- Araignées arboricoles.
- Gardiens sylvestres.
- Prédateurs des cimes.

Structures :
- Villages dans les arbres.
- Ponts suspendus.
- Sanctuaires forestiers.
- Plateformes d'observation.

### BIOME 11 — Les Îles Suspendues

**Ambiance :** région fantastique composée de terres flottantes.

Environnement :
- Îles flottantes.
- Cascades célestes.
- Rochers suspendus.
- Ruines aériennes.
- Courants de vent puissants.

Ressources :
- Pierre céleste.
- Cristal aérien.
- Minerai de lévitation.
- Plumes rares.

Créatures :
- Griffons.
- Oiseaux prédateurs.
- Élémentaires du vent.
- Créatures volantes.

Structures :
- Temples suspendus.
- Tours aériennes.
- Ponts de pierre.
- Sanctuaires célestes.

### BIOME 12 — Le Royaume Englouti

**Ambiance :** ancienne civilisation sous-marine.

Environnement :
- Palais submergés.
- Récifs.
- Grottes marines.
- Routes anciennes.
- Jardins de corail.
- Ruines sous-marines.

Ressources :
- Corail ancien.
- Perles abyssales.
- Acier englouti.
- Coquilles nacrées.
- Cristaux marins.

Créatures :
- Serpents marins.
- Crustacés géants.
- Prédateurs abyssaux.
- Créatures des récifs.

Structures :
- Cités englouties.
- Temples submergés.
- Palais royaux.
- Anciennes installations portuaires.

### BIOME 13 — Les Bois du Crépuscule

**Ambiance :** forêt plongée dans un automne éternel.

Environnement :
- Arbres rouges et orangés.
- Brumes permanentes.
- Lacs sombres.
- Feuilles mortes.
- Manoirs abandonnés.
- Ruines gothiques.

Ressources :
- Bois rouge.
- Ambre.
- Champignons crépusculaires.
- Plantes médicinales rares.

Créatures :
- Loups spectraux.
- Cerfs noirs.
- Esprits forestiers.
- Prédateurs nocturnes.

Structures :
- Manoirs.
- Villages abandonnés.
- Cryptes.
- Chapelles.
- Cimetières anciens.

### BIOME 14 — Le Royaume des Profondeurs

**Ambiance :** ancienne civilisation minière souterraine.

Environnement :
- Salles souterraines gigantesques.
- Ponts de pierre.
- Forges antiques.
- Mines profondes.
- Cités abandonnées.
- Réseaux de galeries.

Ressources :
- Acier des anciens.
- Adamantite.
- Gemmes royales.
- Charbon pur.
- Minerai profond.

Créatures :
- Trolls des profondeurs.
- Golems de pierre.
- Vers géants.
- Créatures cavernicoles.

Structures :
- Anciennes cités minières.
- Forteresses souterraines.
- Forges monumentales.
- Mines royales.

---

# PARTIE III — GESTION DES VILLAGES

## 6. Principe général

La gestion des villages constitue le système central du mod.

Le joueur doit pouvoir créer et administrer une véritable communauté composée d'habitants ayant chacun une fonction, des besoins et une utilité.

Le système doit être plus approfondi qu'un simple système de campement.

Le joueur doit pouvoir :
- Fonder un village.
- Délimiter son territoire.
- Construire des bâtiments.
- Recruter des habitants.
- Attribuer des métiers.
- Organiser la production.
- Gérer les stocks.
- Administrer les finances.
- Développer les infrastructures.
- Organiser la défense.
- Améliorer le niveau de vie.
- Créer des avant-postes.
- Étendre son influence.

## 7. Les habitants

Chaque habitant doit être un véritable personnage non joueur.

### Caractéristiques individuelles

Chaque habitant possède :
- Un nom.
- Une apparence.
- Un métier.
- Un niveau de compétence.
- Une santé.
- Une endurance.
- Une humeur.
- Des besoins alimentaires.
- Un logement.
- Un salaire éventuel.
- Une relation avec la communauté.

Les habitants doivent avoir des comportements adaptés à leur métier.

Un forgeron doit se rendre à sa forge, un fermier à ses champs et un garde effectuer ses patrouilles.

### Besoins des habitants

Les besoins principaux sont :
- Nourriture.
- Eau.
- Logement.
- Sécurité.
- Santé.
- Repos.

Leur satisfaction influence la productivité et le moral.

Une mauvaise gestion doit avoir des conséquences : baisse de production, départs, maladies ou conflits.

## 8. Les métiers

Les métiers doivent être assignables par le joueur.

| Métier | Fonction |
|---|---|
| Fermier | Production alimentaire |
| Éleveur | Animaux et ressources animales |
| Bûcheron | Production de bois |
| Mineur | Extraction de minerais |
| Forgeron | Fabrication d'équipements |
| Maçon | Production de matériaux de construction |
| Charpentier | Structures et menuiserie |
| Cuisinier | Préparation de nourriture |
| Chasseur | Viande et peaux |
| Herboriste | Plantes et potions |
| Alchimiste | Produits spécialisés |
| Marchand | Commerce |
| Garde | Défense |
| Éclaireur | Exploration et surveillance |
| Intendant | Gestion administrative |
| Transporteur | Acheminement des ressources entre bâtiments |
| Fondeur | Transformation du minerai en lingots |
| Prêtre | Services religieux et cérémonies |

Chaque métier devra posséder des niveaux de compétence.

Un maître forgeron sera plus efficace qu'un apprenti.

## 9. Les bâtiments

Les bâtiments doivent avoir une fonction réelle.

### Bâtiments de base

- Maison.
- Entrepôt.
- Puits.
- Ferme.
- Champ agricole.
- Étable.
- Scierie.
- Carrière.

### Bâtiments artisanaux

- Forge.
- Fonderie.
- Atelier de menuiserie.
- Atelier de maçonnerie.
- Tannerie.
- Moulin.
- Cuisine.
- Herboristerie.
- Alchimisterie.

### Bâtiments économiques

- Marché.
- Comptoir commercial.
- Banque.
- Auberge.
- Maison des marchands.
- Bureau administratif.

### Bâtiments militaires

- Caserne.
- Tour de guet.
- Armurerie.
- Terrain d'entraînement.
- Écurie militaire.
- Muraille.
- Porte fortifiée.
- Arsenal.

### Bâtiments sociaux et administratifs

- Hôtel de ville.
- Chapelle.
- École.
- Infirmerie.
- Salle du conseil.
- Guilde des artisans.
- Résidence seigneuriale.

Chaque bâtiment doit proposer des améliorations et des niveaux de fonctionnement.

## 10. Les chaînes de production

La production doit être organisée en chaînes logiques.

Exemple : fabrication d'une armure métallique.

1. Le mineur extrait le minerai.
2. Le transporteur amène le minerai à la fonderie.
3. Le fondeur transforme le minerai en lingots.
4. Le forgeron récupère les lingots.
5. L'atelier fabrique les pièces d'armure.
6. Les équipements sont stockés dans l'armurerie.

Les ressources doivent pouvoir être transportées automatiquement entre les bâtiments, selon des règles de stockage et de priorité.

Le joueur doit pouvoir configurer :
- Les ressources acceptées.
- Les quantités minimales et maximales.
- Les priorités de production.
- Les destinations.
- Les réserves de sécurité.

## 11. Progression des villages

Le développement se fait en cinq grandes étapes.

**Niveau 1 — Campement**

- Quelques habitants.
- Stockage rudimentaire.
- Feu de camp.
- Abri.
- Agriculture élémentaire.

**Niveau 2 — Hameau**

- Premières maisons.
- Premiers métiers spécialisés.
- Champs agricoles.
- Puits.
- Petit atelier.

**Niveau 3 — Village**

- Population plus importante.
- Marché.
- Forge.
- Défenses rudimentaires.
- Gestion de la production.
- Premières infrastructures administratives.

**Niveau 4 — Bourg fortifié**

- Murailles.
- Caserne.
- Guilde des artisans.
- Commerce développé.
- Production spécialisée.
- Administration avancée.

**Niveau 5 — Cité et seigneurie**

- Château.
- Armée organisée.
- Plusieurs villages sous influence.
- Commerce à grande échelle.
- Technologies avancées.
- Administration territoriale.

Les niveaux ne doivent pas être débloqués uniquement par des ressources.

Ils doivent également nécessiter des infrastructures, une population suffisante et certains prérequis technologiques.

---

# PARTIE IV — PROGRESSION ET COMPÉTENCES

## 12. Arbre de compétences du personnage

Le personnage possède son propre système de progression.

Les compétences sont obtenues grâce à l'expérience, aux activités et à des points de progression.

Cinq branches principales sont prévues.

### Branche 1 — Combat

- Maîtrise des épées.
- Maîtrise des haches.
- Maîtrise des lances.
- Maîtrise des boucliers.
- Maîtrise des armes lourdes.
- Résistance.
- Parade.
- Combat monté.

### Branche 2 — Artisanat

- Forge.
- Construction.
- Menuiserie.
- Maçonnerie.
- Alchimie.
- Fabrication d'équipements.
- Réparation.

### Branche 3 — Exploration

- Minage.
- Récolte.
- Chasse.
- Survie.
- Résistance environnementale.
- Détection de ressources.
- Exploration des ruines.

### Branche 4 — Commandement

- Recrutement.
- Leadership.
- Organisation des gardes.
- Diplomatie.
- Tactique.
- Gestion des patrouilles.
- Motivation des habitants.

### Branche 5 — Commerce

- Négociation.
- Vente.
- Achat.
- Commerce à distance.
- Gestion des caravanes.
- Fiscalité.
- Relations commerciales.

Les compétences doivent proposer des améliorations progressives et des spécialisations.

Le joueur ne doit pas pouvoir tout maximiser facilement : les choix doivent avoir une véritable importance.

## 13. Arbre de compétences du village

Le village possède un arbre technologique indépendant.

Les recherches sont financées par des ressources, du temps et éventuellement des spécialistes.

### Branche Agriculture

- Rotation des cultures.
- Irrigation.
- Fertilisation.
- Élevage avancé.
- Conservation alimentaire.

### Branche Industrie

- Fonderie avancée.
- Métallurgie.
- Forge spécialisée.
- Extraction profonde.
- Machines artisanales.

### Branche Défense

- Palissades.
- Murailles.
- Tours renforcées.
- Armes de siège.
- Entraînement militaire.
- Fortifications avancées.

### Branche Société

- Logements améliorés.
- Hygiène.
- Médecine.
- Éducation.
- Augmentation de la population.
- Amélioration du moral.

### Branche Économie

- Marchés.
- Comptoirs.
- Caravanes.
- Commerce régional.
- Monnaie.
- Réseau commercial.

### Branche Administration

- Recensement.
- Impôts.
- Organisation des métiers.
- Gestion des territoires.
- Administration des villages secondaires.
- Gouvernance régionale.

## 14. Interaction entre les deux arbres

Les deux arbres doivent être complémentaires.

Exemples :

- Le joueur développe sa compétence de forge : il fabrique de meilleurs équipements.
- Le village développe sa métallurgie : ses forgerons produisent plus efficacement.
- Le joueur développe son commandement : les gardes gagnent en efficacité.
- Le village développe ses fortifications : les défenses deviennent plus résistantes.

Le joueur et sa communauté doivent donc évoluer ensemble.

---

# PARTIE V — RESSOURCES ET ARTISANAT

## 15. Nouveaux minerais

Les minerais doivent être répartis en catégories de rareté.

| Catégorie | Minerais |
|---|---|
| Communs | Cuivre, fer, étain, charbon |
| Intermédiaires | Argent, or, quartz |
| Rares | Mithril, obsidienne, cristal d'éther |
| Très rares | Fer volcanique, minerai de nuit, cœur magmatique |
| Légendaires | Adamantite, cristal primordial, métal des anciens |

Les ressources doivent avoir des emplacements géographiques cohérents.

Par exemple :
- Le fer volcanique dans les régions volcaniques.
- Le minerai de nuit dans les cavernes profondes.
- Le cristal de givre dans les glaciers.
- Le mithril dans les mines rares.
- L'adamantite dans les zones souterraines les plus dangereuses.

## 16. Nouveaux matériaux

En complément des minerais :

- Bois ancestral.
- Bois colossal.
- Bois rouge.
- Pierre céleste.
- Pierre volcanique.
- Écorce ancienne.
- Corail ancien.
- Résine dorée.
- Cuir renforcé.
- Tissu noble.
- Verre désertique.
- Pierre phosphorescente.

## 17. Équipements

Le mod doit proposer une progression complète de l'équipement.

### Armes

- Épée courte.
- Épée longue.
- Épée bâtarde.
- Épée à deux mains.
- Hache de guerre.
- Lance.
- Hallebarde.
- Masse.
- Marteau de guerre.
- Arbalète.
- Arc long.
- Dagues.

### Armures

- Armure de cuir.
- Armure renforcée.
- Cotte de mailles.
- Armure de plaques.
- Armure de chevalier.
- Armures régionales.
- Armures spécialisées contre certains environnements.

### Équipement complémentaire

- Boucliers.
- Casques.
- Capes.
- Bannières.
- Selles.
- Sacoches.
- Outils spécialisés.
- Équipements de plongée.

Chaque catégorie doit disposer de variantes matérielles et de statistiques équilibrées.

## 18. Artisanat avancé

Le système de fabrication devra dépasser les recettes classiques.

Prévoir :
- Fonderie.
- Forge.
- Enclume.
- Four spécialisé.
- Atelier de menuiserie.
- Atelier de couture.
- Alchimisterie.
- Table de construction.

Certaines recettes devront nécessiter plusieurs étapes de fabrication.

---

# PARTIE VI — UNIVERS ET AVENTURE

## 19. Ambiance et histoire du monde

L'île est appelée provisoirement **Eldoria**.

Elle aurait autrefois accueilli plusieurs civilisations médiévales ayant disparu à la suite d'un événement inconnu.

Les ruines présentes sur l'île témoignent de leur existence.

Le joueur découvrira progressivement :
- Des royaumes disparus.
- Des anciennes routes commerciales.
- Des forteresses abandonnées.
- Des temples oubliés.
- Des technologies anciennes.
- Des créatures issues de ces civilisations.
- Des fragments d'une histoire commune.

L'histoire doit être racontée principalement par l'environnement, les structures, les objets, les livres et les personnages.

Le joueur doit rester libre de construire son propre royaume sans être obligé de suivre une campagne scénarisée.

## 20. Factions

Prévoir plusieurs factions originales.

Exemples de conceptions initiales :

**Les Couronnes de Fer**

Civilisation humaine militarisée, organisée autour de forteresses et de traditions chevaleresques.

**Les Veilleurs Sylvestres**

Communautés forestières protégeant les anciennes forêts et leurs ressources.

**Les Guildes Souterraines**

Réseaux d'artisans et de mineurs maîtrisant des techniques métallurgiques avancées.

**Les Exilés des Marais**

Communautés indépendantes spécialisées dans l'alchimie, la survie et le commerce de ressources rares.

**Les Héritiers du Crépuscule**

Civilisation mystérieuse associée aux anciennes ruines et aux terres corrompues.

Ces factions doivent être originales et pourront évoluer pendant les phases de développement.

## 21. Créatures et ennemis

Prévoir plusieurs catégories :

- Animaux sauvages.
- Créatures régionales.
- Prédateurs.
- Créatures fantastiques.
- Gardiens de ruines.
- Boss régionaux.
- Créatures rares.
- PNJ humanoïdes hostiles ou neutres.

Les créatures doivent posséder des comportements propres et des interactions avec leur environnement.

## 22. Donjons et structures

Chaque biome devra posséder des structures spécifiques.

Certaines structures seront simplement explorables, d'autres proposeront des combats, des énigmes, des récompenses et des boss.

Les récompenses pourront comprendre :
- Plans de construction.
- Recettes.
- Ressources rares.
- Armes anciennes.
- Livres de compétences.
- Artefacts.
- Informations historiques.

---

# PARTIE VII — SYSTÈMES COMPLÉMENTAIRES

## 23. Défense et événements

Les villages devront pouvoir être confrontés à des événements dynamiques.

Exemples :
- Raids de bandits.
- Attaques de créatures.
- Incendies.
- Épidémies.
- Pénuries alimentaires.
- Tempêtes.
- Problèmes de commerce.
- Révoltes.
- Conflits avec des factions.

Le joueur doit pouvoir préparer ses défenses et organiser ses habitants.

Les événements doivent être configurables et ne jamais rendre la progression impossible.

## 24. Commerce et économie

Créer un système économique reposant sur :
- Une monnaie propre au mod.
- Des marchandises.
- Des prix variables.
- Des marchands itinérants.
- Des caravanes.
- Des contrats commerciaux.
- Des échanges entre villages.

Le joueur doit pouvoir produire pour vendre, acheter des ressources et développer des relations commerciales.

## 25. Transport et exploration

Prévoir progressivement :
- Chevaux.
- Chariots.
- Caravanes.
- Bateaux.
- Navires commerciaux.
- Embarcations d'exploration.
- Réseaux de routes.

Les moyens de transport doivent faciliter l'exploitation d'une île de grande taille.

## 26. Interface utilisateur

Le mod doit posséder une interface cohérente avec son univers médiéval.

Interfaces à prévoir :

**Menu du village**
- Population.
- Ressources.
- Bâtiments.
- Métiers.
- Bonheur.
- Défense.
- Production.

**Menu des compétences**
- Arbre personnel.
- Arbre collectif.
- Points disponibles.
- Prérequis.
- Description des bonus.

**Menu de construction**
- Catégories.
- Coûts.
- Plans.
- Améliorations.
- État des bâtiments.

**Menu économique**
- Revenus.
- Dépenses.
- Taxes.
- Marchandises.
- Commerce.

**Carte du monde**
- Biomes découverts.
- Villages.
- Ruines.
- Ressources connues.
- Routes commerciales.
- Avant-postes.

L'interface doit être lisible, intuitive et compatible avec les résolutions habituelles de Minecraft.

---

# PARTIE VIII — FEUILLE DE ROUTE DU DÉVELOPPEMENT

## 27. Principe de développement

Le mod doit être construit progressivement.

Il ne faut pas essayer de développer les 14 biomes, tous les métiers et les centaines d'objets simultanément.

Chaque phase doit produire une version jouable, testable et stable.

### PHASE 0 — Préparation technique

Objectifs :
- Déterminer Minecraft Java ou Bedrock.
- Déterminer la version cible.
- Choisir le framework adapté.
- Créer le projet.
- Définir l'architecture logicielle.
- Mettre en place Git.
- Préparer les outils de développement.
- Créer un premier environnement de test.

Livrable : projet Minecraft fonctionnel et compilable.

### PHASE 1 — Fondations du mod

Objectifs :
- Créer l'identité du mod.
- Ajouter les premiers objets.
- Ajouter les premiers minerais.
- Ajouter les premiers blocs.
- Ajouter les outils.
- Ajouter les équipements.
- Mettre en place les systèmes de données.
- Créer les premières interfaces.

Livrable : première version fonctionnelle avec contenu de base.

### PHASE 2 — Monde et génération

Objectifs :
- Créer la génération de l'île.
- Ajouter les premiers biomes.
- Ajouter les minerais régionaux.
- Ajouter les structures.
- Ajouter les grottes spéciales.
- Créer les premiers points d'intérêt.

Priorité initiale :
1. Hautes Terres.
2. Sylve des Anciens.
3. Marches du Givre.
4. Profondeurs Luminescentes.
5. Terres Calcinées.

Livrable : monde exploratoire fonctionnel.

### PHASE 3 — Système de village

Objectifs :
- Créer le système de fondation.
- Définir les territoires.
- Créer les habitants.
- Ajouter les besoins.
- Ajouter les métiers.
- Créer les bâtiments.
- Ajouter les chaînes de production.
- Créer l'interface administrative.

Livrable : village fonctionnel avec habitants et production.

### PHASE 4 — Progression

Objectifs :
- Créer l'arbre de compétences personnel.
- Créer l'arbre de compétences collectif.
- Ajouter les recherches.
- Ajouter les niveaux de bâtiments.
- Développer les niveaux de village.
- Mettre en place les prérequis.

Livrable : progression complète du personnage et du village.

### PHASE 5 — Combat et aventure

Objectifs :
- Ajouter les nouvelles armes.
- Ajouter les armures.
- Ajouter les créatures.
- Ajouter les donjons.
- Ajouter les boss.
- Créer les événements dynamiques.
- Développer les systèmes de défense.

Livrable : aventure et défense fonctionnelles.

### PHASE 6 — Économie et expansion

Objectifs :
- Ajouter la monnaie.
- Créer les marchands.
- Ajouter les caravanes.
- Développer les échanges.
- Créer les avant-postes.
- Gérer plusieurs villages.
- Ajouter les relations entre factions.

Livrable : système économique et territorial.

### PHASE 7 — Extension du monde

Objectifs :
- Ajouter les neuf biomes restants.
- Compléter les ressources.
- Ajouter les créatures régionales.
- Ajouter les structures uniques.
- Compléter les systèmes de transport.
- Développer les régions secrètes.

Livrable : monde complet.

### PHASE 8 — Optimisation et finition

Objectifs :
- Optimiser les performances.
- Corriger les bugs.
- Tester la sauvegarde.
- Tester les mondes existants.
- Tester le multijoueur.
- Améliorer l'interface.
- Équilibrer la progression.
- Préparer la documentation.

Livrable : version stable et publiable.

---

# PARTIE IX — CAHIER DES CHARGES TECHNIQUE

## 28. Architecture logicielle

Le mod devra être construit avec une architecture modulaire.

Les différents systèmes devront être séparés afin d'éviter un code monolithique.

Organisation conceptuelle :

- `core/` : gestion centrale du mod.
- `world/` : génération du monde et biomes.
- `resources/` : minerais et matériaux.
- `items/` : objets et équipements.
- `blocks/` : blocs et bâtiments.
- `village/` : gestion des villages.
- `citizens/` : habitants et métiers.
- `production/` : chaînes de production.
- `skills/` : compétences personnelles et collectives.
- `technology/` : recherches.
- `economy/` : commerce et monnaie.
- `combat/` : armes et systèmes de combat.
- `entities/` : créatures et PNJ.
- `structures/` : structures générées.
- `factions/` : relations et diplomatie.
- `ui/` : interfaces.
- `config/` : paramètres du mod.
- `data/` : données et configurations.

Cette organisation est conceptuelle : les packages et fichiers définitifs devront suivre les conventions du framework choisi.

## 29. Sauvegarde des données

Les données importantes devront persister après fermeture du jeu.

Cela comprend :
- Les villages.
- Les habitants.
- Les métiers.
- Les inventaires.
- Les bâtiments.
- Les compétences.
- Les recherches.
- Les finances.
- Les relations diplomatiques.
- Les territoires.
- Les événements importants.

La sauvegarde doit être robuste et éviter les pertes de progression.

## 30. Performances

Le système de gestion ne doit pas provoquer de ralentissements importants.

Principes :
- Limiter les calculs des PNJ éloignés.
- Éviter les vérifications inutiles à chaque tick.
- Utiliser des mises à jour périodiques pour la gestion.
- Optimiser les recherches de ressources.
- Limiter les entités actives.
- Prévoir une gestion des villages hors zone de chargement.
- Éviter les systèmes de navigation trop coûteux.
- Séparer les données de gestion des entités physiques lorsque possible.

Les calculs de production à distance ne doivent pas nécessiter de simuler physiquement chaque habitant en permanence.

## 31. Compatibilité

Le mod doit être conçu pour être évolutif.

Prévoir :
- Une compatibilité avec les sauvegardes.
- Des configurations modifiables.
- Une gestion propre des identifiants.
- Une architecture adaptée au multijoueur.
- Une gestion des permissions.
- Une séparation entre client et serveur.
- Une possibilité de traduction.

Aucune version ou bibliothèque ne doit être imposée avant la validation de la phase 0.

---

# PARTIE X — PROMPT PRINCIPAL DE DÉVELOPPEMENT

Le texte suivant constitue le prompt de référence à transmettre à une IA de programmation.

## 32. Prompt à utiliser

Tu es un développeur senior spécialisé dans le développement de mods Minecraft, l'architecture logicielle, la génération procédurale de mondes, les systèmes de gestion et les jeux de rôle médiévaux.

Tu dois participer au développement d'un mod Minecraft ambitieux nommé provisoirement « Les Terres Oubliées ».

Tu dois considérer le présent document de conception comme la référence principale du projet.

### OBJECTIF

Créer un mod Minecraft complet et original qui transforme l'expérience de survie en une aventure médiévale-fantastique axée sur :

- L'exploration d'une immense île.
- La découverte de 14 biomes.
- L'extraction de ressources.
- L'artisanat avancé.
- La construction de villages.
- La gestion d'une population.
- Les métiers et chaînes de production.
- La progression du personnage.
- La progression collective du village.
- L'économie.
- Les factions.
- Les créatures.
- Les combats.
- L'expansion territoriale.

Le résultat final doit être cohérent, jouable, stable et extensible.

### DIRECTIVES ABSOLUES

1. Ne développe jamais l'ensemble du projet en une seule fois.
2. Respecte les phases de développement définies dans le document.
3. Ne supprime jamais une fonctionnalité déjà validée sans justification.
4. Ne remplace jamais un système complexe par une simple simulation visuelle.
5. Les bâtiments doivent avoir de véritables fonctionnalités.
6. Les habitants doivent être des entités fonctionnelles.
7. Les ressources doivent avoir des utilisations cohérentes.
8. Les compétences doivent avoir un impact réel sur le gameplay.
9. Les villages doivent conserver leur progression après sauvegarde.
10. Les différents systèmes doivent communiquer correctement entre eux.
11. Le code doit être organisé et documenté.
12. Chaque phase doit être compilable et testable.
13. Les performances doivent être prises en compte dès le début.
14. Le multijoueur doit être anticipé dans l'architecture.
15. Le contenu doit être original et indépendant de toute licence externe.

### ÉTAPE 1 — ANALYSE TECHNIQUE

Avant toute programmation :

- Détermine si le projet cible Minecraft Java ou Bedrock.
- Identifie la version exacte de Minecraft.
- Compare les frameworks disponibles si nécessaire.
- Propose une solution technique cohérente.
- Identifie les dépendances.
- Définis l'architecture du projet.
- Évalue les difficultés techniques.
- Identifie les fonctionnalités nécessitant des prototypes.

Ne choisis pas arbitrairement une version de Minecraft ou un framework.

Présente les choix techniques et attends leur validation avant de commencer l'implémentation.

### ÉTAPE 2 — CRÉATION DU PROJET

Après validation :

- Initialise le projet.
- Configure le framework.
- Crée la structure des dossiers.
- Configure les identifiants du mod.
- Ajoute les premières ressources.
- Vérifie la compilation.
- Lance Minecraft.
- Vérifie que le mod apparaît correctement.

### ÉTAPE 3 — DÉVELOPPEMENT PROGRESSIF

Respecte rigoureusement les phases du cahier des charges.

Pour chaque fonctionnalité :

1. Décris son objectif.
2. Présente son fonctionnement.
3. Identifie ses dépendances.
4. Développe le système.
5. Vérifie la compilation.
6. Effectue les tests nécessaires.
7. Corrige les problèmes.
8. Mets à jour la documentation.
9. Indique les éléments terminés et ceux restant à faire.

Ne commence pas une phase dépendante tant que ses fondations ne sont pas fonctionnelles.

### ÉTAPE 4 — QUALITÉ DU CODE

Le code doit respecter les principes suivants :

- Architecture modulaire.
- Classes spécialisées.
- Réutilisation des systèmes.
- Gestion des erreurs.
- Sauvegardes sécurisées.
- Optimisation des performances.
- Compatibilité client/serveur.
- Identifiants stables.
- Documentation des systèmes complexes.

Évite les classes gigantesques et les dépendances circulaires.

### ÉTAPE 5 — INTERCONNEXION DES SYSTÈMES

Tous les systèmes doivent fonctionner ensemble.

Exemple :

Un joueur explore une région volcanique, découvre un minerai rare, le rapporte à son village, le fait transporter vers une fonderie, débloque une nouvelle recherche métallurgique, améliore sa forge et fabrique une armure supérieure.

Cette interaction entre exploration, ressources, gestion, recherche et équipement doit constituer la base de l'expérience.

### ÉTAPE 6 — TESTS ET VALIDATION

Chaque phase doit être accompagnée de tests.

Vérifier notamment :

- Compilation.
- Chargement du mod.
- Génération des biomes.
- Fonctionnement des blocs.
- Fonctionnement des objets.
- Sauvegarde des données.
- Fonctionnement des PNJ.
- Attribution des métiers.
- Production.
- Gestion des inventaires.
- Compétences.
- Interfaces.
- Multijoueur.
- Performances.

Ne déclare jamais une fonctionnalité terminée sans avoir vérifié son fonctionnement.

### FORMAT DES COMPTES RENDUS

À la fin de chaque étape, fournir :

**Travail effectué**
- Fonctionnalités développées.
- Fichiers créés ou modifiés.

**Tests**
- Résultats de compilation.
- Résultats des tests.
- Problèmes rencontrés.

**État du projet**
- Fonctionnalités terminées.
- Fonctionnalités en cours.
- Fonctionnalités restantes.

**Prochaine étape**
- Objectif.
- Dépendances.
- Travail prévu.

### RÈGLE FINALE

Tu dois agir comme un véritable développeur de projet sur le long terme.

La priorité est de construire des fondations solides et de développer progressivement un mod cohérent.

Ne cherche pas à produire rapidement une grande quantité de code au détriment de la qualité.

Le résultat recherché est un véritable univers médiéval-fantastique jouable, avec une gestion approfondie des villages, une exploration riche et une progression durable.

---

# PARTIE XI — OBJECTIFS DE LA VERSION FINALE

## 33. Expérience attendue

À terme, le joueur doit pouvoir :

- Commencer seul dans une région sauvage.
- Construire son premier campement.
- Recruter ses premiers habitants.
- Fonder un village.
- Développer une économie locale.
- Spécialiser ses habitants.
- Débloquer des technologies.
- Explorer les 14 biomes.
- Découvrir des civilisations disparues.
- Construire des fortifications.
- Développer une armée.
- Établir des routes commerciales.
- Fonder plusieurs villages.
- Développer une seigneurie.
- Contrôler progressivement un territoire immense.

## 34. Philosophie finale

Le mod doit conserver une liberté importante.

Le joueur doit pouvoir choisir son style de jeu :

- Seigneur féodal et bâtisseur.
- Explorateur et aventurier.
- Maître artisan.
- Commerçant.
- Commandant militaire.
- Gestionnaire de plusieurs villages.
- Explorateur des ruines anciennes.

Il ne doit pas exister une seule manière correcte de progresser.

**La véritable finalité des Terres Oubliées est de donner au joueur la possibilité de créer sa propre histoire médiévale, de bâtir son royaume et de laisser une empreinte durable sur une île immense et mystérieuse.**

---

**FIN DU DOCUMENT DE CONCEPTION — VERSION 0.1**