package fr.terresoubliees.village;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import fr.terresoubliees.blocks.ModEntitesBloc;
import fr.terresoubliees.citizens.Habitant;
import fr.terresoubliees.citizens.Noms;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.UUIDUtil;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.AABB;

/**
 * Données d'un village, gardées dans sa pierre de fondation : nom, fondateur, niveau, bâtiments terminés et
 * chantier en cours. Le niveau monte avec le nombre de bâtiments et d'habitants (GDD : campement → cité).
 */
public class EntiteFondation extends BlockEntity {
    /** Population d'un campement sans maison ; chaque bâtiment « logement » ajoute des places. */
    public static final int POPULATION_BASE = 5;
    /** Rayon dans lequel un plan peut être posé autour de la pierre (et territoire de travail des habitants). */
    public static final int RAYON = 32;
    /** Seuils des niveaux 2 à 5 : {bâtiments, habitants}. */
    private static final int[][] SEUILS = {{2, 5}, {5, 9}, {9, 14}, {14, 20}};

    /** Bâtiment terminé, avec son niveau (1 à {@link #NIVEAU_BATIMENT_MAX}, monté par amélioration). */
    public record Batiment(String plan, BlockPos ancre, Rotation rotation, int niveau) {
        public static final Codec<Batiment> CODEC = RecordCodecBuilder.create(i -> i.group(
                Codec.STRING.fieldOf("plan").forGetter(Batiment::plan),
                BlockPos.CODEC.fieldOf("ancre").forGetter(Batiment::ancre),
                Rotation.CODEC.fieldOf("rotation").forGetter(Batiment::rotation),
                Codec.INT.optionalFieldOf("niveau", 1).forGetter(Batiment::niveau)).apply(i, Batiment::new));

        public Batiment(String plan, BlockPos ancre, Rotation rotation) {
            this(plan, ancre, rotation, 1);
        }

        public Batiment monter() {
            return new Batiment(plan, ancre, rotation, niveau + 1);
        }
    }

    public static final int NIVEAU_BATIMENT_MAX = 3;
    /** Recherches exigées pour les niveaux 3 à 5 : {recherche obligatoire, nombre total de recherches}. */
    private static final String[][] EXIGENCES = {{"recensement", "1"}, {"palissades", "4"}, {"gestion", "8"}};

    /** Chantier en cours : le maçon pose les blocs du plan dans l'ordre, à partir de l'indice. */
    public record Chantier(String plan, BlockPos ancre, Rotation rotation, int indice) {
        public static final Codec<Chantier> CODEC = RecordCodecBuilder.create(i -> i.group(
                Codec.STRING.fieldOf("plan").forGetter(Chantier::plan),
                BlockPos.CODEC.fieldOf("ancre").forGetter(Chantier::ancre),
                Rotation.CODEC.fieldOf("rotation").forGetter(Chantier::rotation),
                Codec.INT.fieldOf("indice").forGetter(Chantier::indice)).apply(i, Chantier::new));

        public Chantier avancer(int nouvelIndice) {
            return new Chantier(plan, ancre, rotation, nouvelIndice);
        }
    }

    private String nom = "";
    private long fondeLe;
    private int niveauVillage = 1;
    private UUID fondateur;
    private final List<Batiment> batiments = new ArrayList<>();
    private Chantier chantier;
    /** Matériau qui manque au maçon (non sauvegardé : recalculé en travaillant). */
    private Item manque;
    /** Raid en cours (non sauvegardé : un raid n'existe que tant que le village est chargé). */
    private Raid raid;
    /** Jour du dernier raid (pour espacer les raids). */
    private long dernierRaid = -100;
    /** Recherches terminées (identifiants), recherche en cours et secondes écoulées. */
    private final java.util.Set<String> recherches = new java.util.LinkedHashSet<>();
    private String enCours;
    private int progres;

    public EntiteFondation(BlockPos pos, BlockState etat) {
        super(ModEntitesBloc.FONDATION.get(), pos, etat);
    }

    /** Donne un nom au village s'il n'en a pas encore (pose par un joueur, par commande ou par structure). */
    public void fonderSiBesoin(Level niveau) {
        if (nom.isEmpty()) {
            nom = Noms.village(niveau.getRandom());
            fondeLe = niveau.getGameTime();
            setChanged();
        }
    }

    public String nom() {
        return nom;
    }

    public int niveauVillage() {
        return niveauVillage;
    }

    public long fondeLe() {
        return fondeLe;
    }

    public UUID fondateur() {
        return fondateur;
    }

    public void definirFondateur(UUID joueur) {
        if (fondateur == null) {
            fondateur = joueur;
            setChanged();
        }
    }

    // ------------------------------------------------------------------ habitants et effets des bâtiments

    /** Habitants vivants rattachés à cette pierre, dans la zone chargée autour du village. */
    public List<Habitant> habitants(Level niveau) {
        AABB zone = new AABB(worldPosition).inflate(RAYON * 2.0);
        return niveau.getEntitiesOfClass(Habitant.class, zone, h -> worldPosition.equals(h.village()));
    }

    public List<Batiment> batiments() {
        return Collections.unmodifiableList(batiments);
    }

    /** Somme d'un effet (« logement », « grenier », « defense »…) sur les bâtiments terminés, multiplié par leur niveau. */
    public int effet(String nomEffet) {
        int total = 0;
        for (Batiment b : batiments) {
            Plan p = Plan.charger(b.plan());
            if (p != null) {
                total += p.effet(nomEffet) * b.niveau();
            }
        }
        return total;
    }

    /** Niveau du meilleur bâtiment qui porte cet effet (0 si le village n'en a pas). */
    public int niveauEffet(String nomEffet) {
        int max = 0;
        for (Batiment b : batiments) {
            Plan p = Plan.charger(b.plan());
            if (p != null && p.effet(nomEffet) > 0) {
                max = Math.max(max, b.niveau());
            }
        }
        return max;
    }

    public int capacite() {
        return POPULATION_BASE + effet("logement") + (aRecherche(fr.terresoubliees.technology.Recherche.LOGEMENTS) ? 3 : 0);
    }

    public int nombre(String plan) {
        return (int) batiments.stream().filter(b -> b.plan().equals(plan)).count();
    }

    /** Recalcule le niveau ; annonce aux joueurs proches s'il monte. */
    public void mettreAJourNiveau(ServerLevel niveau) {
        int population = habitants(niveau).size();
        int nouveau = 1;
        for (int i = 0; i < SEUILS.length; i++) {
            if (batiments.size() >= SEUILS[i][0] && population >= SEUILS[i][1] && exigencesRemplies(i + 2)) {
                nouveau = i + 2;
            } else {
                break;
            }
        }
        if (nouveau > niveauVillage) {
            niveauVillage = nouveau;
            setChanged();
            annoncer(niveau, Component.translatable("message.terresoubliees.village.niveau_up", nom,
                    Component.translatable("niveau.terresoubliees." + nouveau)).withStyle(ChatFormatting.GOLD, ChatFormatting.BOLD));
            niveau.playSound(null, worldPosition, SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.BLOCKS, 0.8F, 1.0F);
        }
    }

    /** Vrai si les recherches exigées pour ce niveau de village (3 à 5) sont faites. */
    public boolean exigencesRemplies(int niveau) {
        String[] e = exigence(niveau);
        return e == null || recherches.contains(e[0]) && recherches.size() >= Integer.parseInt(e[1]);
    }

    /** {recherche obligatoire, nombre de recherches} pour ce niveau de village, ou null s'il n'en faut pas. */
    public static String[] exigence(int niveau) {
        return niveau >= 3 && niveau - 3 < EXIGENCES.length ? EXIGENCES[niveau - 3] : null;
    }

    /** Seuils de bâtiments et d'habitants du niveau donné (2 à 5). */
    public static int[] seuil(int niveau) {
        return niveau >= 2 && niveau - 2 < SEUILS.length ? SEUILS[niveau - 2] : null;
    }

    /** Seuils du prochain niveau ({bâtiments, habitants}), ou null au niveau maximal. */
    public int[] prochainSeuil() {
        return niveauVillage - 1 < SEUILS.length ? SEUILS[niveauVillage - 1] : null;
    }

    public void annoncer(ServerLevel niveau, Component message) {
        for (ServerPlayer j : niveau.players()) {
            if (j.blockPosition().distSqr(worldPosition) <= 96 * 96) {
                j.sendSystemMessage(message);
            }
        }
    }

    // ------------------------------------------------------------------ chantier

    public Chantier chantier() {
        return chantier;
    }

    public void ouvrirChantier(Plan plan, BlockPos ancre, Rotation rotation) {
        chantier = new Chantier(plan.id(), ancre.immutable(), rotation, 0);
        manque = null;
        setChanged();
    }

    public void annulerChantier() {
        chantier = null;
        manque = null;
        setChanged();
    }

    public void avancerChantier(int indice) {
        if (chantier != null && indice != chantier.indice()) {
            chantier = chantier.avancer(indice);
            setChanged();
        }
    }

    /** Fin du chantier : le bâtiment rejoint le village, qui peut monter de niveau. */
    public Plan terminerChantier(ServerLevel niveau) {
        if (chantier == null) {
            return null;
        }
        Plan plan = Plan.charger(chantier.plan());
        batiments.add(new Batiment(chantier.plan(), chantier.ancre(), chantier.rotation()));
        chantier = null;
        manque = null;
        setChanged();
        if (plan != null) {
            annoncer(niveau, Component.translatable("message.terresoubliees.plan.termine", nom, plan.titre())
                    .withStyle(ChatFormatting.GREEN));
        }
        niveau.playSound(null, worldPosition, SoundEvents.VILLAGER_CELEBRATE, SoundSource.NEUTRAL, 1.0F, 1.0F);
        mettreAJourNiveau(niveau);
        return plan;
    }

    /** Pourcentage d'avancement du chantier. */
    public int avancement() {
        if (chantier == null) {
            return 0;
        }
        Plan p = Plan.charger(chantier.plan());
        return p == null || p.taille() == 0 ? 0 : chantier.indice() * 100 / p.taille();
    }

    public Item manque() {
        return manque;
    }

    public void signalerManque(Item objet) {
        manque = objet;
    }

    // ------------------------------------------------------------------ raids

    /** Appelé à chaque tick côté serveur (voir BlocFondation#getTicker). */
    public static void tickServeur(net.minecraft.world.level.Level niveau, BlockPos pos, net.minecraft.world.level.block.state.BlockState etat,
            EntiteFondation f) {
        if (!(niveau instanceof ServerLevel serveur)) {
            return;
        }
        if (f.enCours != null && serveur.getGameTime() % 20L == 0L) {
            f.avancerRecherche(serveur, 1);
        }
        long t = serveur.getGameTime();
        if (f.raid != null) {
            if (t % 20 == 0 && !f.raid.tick(serveur, f)) {
                f.raid = null;
            }
            return;
        }
        if (t % 100 != 0 || !fr.terresoubliees.config.Configuration.RAIDS.get()
                || serveur.getDifficulty() == net.minecraft.world.Difficulty.PEACEFUL) {
            return;
        }
        long heure = fr.terresoubliees.world.Temps.heure(serveur);
        long jour = fr.terresoubliees.world.Temps.jour(serveur);
        if (heure < 13000L || heure >= 13100L || jour - f.dernierRaid < fr.terresoubliees.config.Configuration.RAIDS_INTERVALLE.get()) {
            return;
        }
        if (f.habitants(serveur).size() >= 4 && serveur.getRandom().nextDouble() < fr.terresoubliees.config.Configuration.RAIDS_CHANCE.get()) {
            f.lancerRaid(serveur);
        }
    }

    /** Lance un raid tout de suite ; renvoie le nombre de pillards (0 si un raid est déjà en cours ou impossible). */
    public int lancerRaid(ServerLevel niveau) {
        if (raid != null) {
            return 0;
        }
        raid = Raid.lancer(niveau, this);
        dernierRaid = fr.terresoubliees.world.Temps.jour(niveau);
        setChanged();
        return raid == null ? 0 : raid.total();
    }

    public boolean raidEnCours() {
        return raid != null;
    }

    @Override
    public void setRemoved() {
        super.setRemoved();
        if (raid != null) {
            raid.arreter();
            raid = null;
        }
    }

    // ------------------------------------------------------------------ recherches

    public boolean aRecherche(fr.terresoubliees.technology.Recherche r) {
        return recherches.contains(r.id());
    }

    public int nombreRecherches() {
        return recherches.size();
    }

    public fr.terresoubliees.technology.Recherche rechercheEnCours() {
        return enCours == null ? null : fr.terresoubliees.technology.Recherche.depuis(enCours);
    }

    /** Avancement de la recherche en cours, en pour cent. */
    public int progresRecherche() {
        var r = rechercheEnCours();
        return r == null ? 0 : Math.min(100, progres * 100 / Math.max(1, r.duree()));
    }

    public static final int VERROUILLEE = 0, DISPONIBLE = 1, EN_COURS = 2, TERMINEE = 3, SANS_RESSOURCES = 4, EN_ATTENTE = 5;

    /**
     * État d'une recherche pour l'écran du conseil : verrouillée (prérequis ou niveau de village), disponible,
     * en cours, terminée, sans ressources (le stockage n'a pas de quoi la payer) ou en attente (une autre recherche
     * est en cours).
     */
    public int etat(fr.terresoubliees.technology.Recherche r, net.minecraft.world.Container stockage) {
        if (aRecherche(r)) {
            return TERMINEE;
        }
        if (r.id().equals(enCours)) {
            return EN_COURS;
        }
        if (!prerequisOk(r)) {
            return VERROUILLEE;
        }
        if (enCours != null) {
            return EN_ATTENTE;
        }
        return peutPayer(stockage, r.couts()) ? DISPONIBLE : SANS_RESSOURCES;
    }

    /** État de l'amélioration du bâtiment n° i : 0 niveau maximal, 1 possible, 2 recherche manquante, 3 ressources manquantes. */
    public int etatAmelioration(int i, net.minecraft.world.Container stockage) {
        if (i < 0 || i >= batiments.size() || batiments.get(i).niveau() >= NIVEAU_BATIMENT_MAX) {
            return 0;
        }
        int vise = batiments.get(i).niveau() + 1;
        if (!aRecherche(rechercheAmelioration(vise))) {
            return 2;
        }
        return peutPayer(stockage, coutAmelioration(vise)) ? 1 : 3;
    }

    private static boolean peutPayer(net.minecraft.world.Container stockage, List<fr.terresoubliees.technology.Recherche.Cout> couts) {
        if (stockage == null) {
            return false;
        }
        for (var c : couts) {
            if (fr.terresoubliees.production.Stockage.compter(stockage, c::accepte) < c.nombre()) {
                return false;
            }
        }
        return true;
    }

    private boolean prerequisOk(fr.terresoubliees.technology.Recherche r) {
        return recherches.containsAll(r.prerequis()) && niveauVillage >= r.niveauVillage();
    }

    /** Ce qui empêche de lancer la recherche (hors coût), ou null. */
    public Component obstacle(fr.terresoubliees.technology.Recherche r) {
        if (aRecherche(r)) {
            return Component.translatable("message.terresoubliees.recherche.deja", r.nom());
        }
        var courante = rechercheEnCours();
        if (courante != null) {
            return Component.translatable("message.terresoubliees.recherche.occupe", courante.nom());
        }
        for (String id : r.prerequis()) {
            if (!recherches.contains(id)) {
                var pre = fr.terresoubliees.technology.Recherche.depuis(id);
                return Component.translatable("message.terresoubliees.recherche.prerequis", pre == null ? Component.literal(id) : pre.nom());
            }
        }
        if (niveauVillage < r.niveauVillage()) {
            return Component.translatable("message.terresoubliees.recherche.niveau",
                    Component.translatable("niveau.terresoubliees." + r.niveauVillage()));
        }
        return null;
    }

    /**
     * Lance une recherche : vérifie les prérequis, prend le coût dans le stockage du village. Renvoie le message
     * pour le joueur (vert si la recherche est lancée).
     */
    public Component lancerRecherche(ServerLevel niveau, fr.terresoubliees.technology.Recherche r) {
        Component obstacle = obstacle(r);
        if (obstacle != null) {
            return obstacle.copy().withStyle(ChatFormatting.RED);
        }
        Component manque = payer(niveau, r.couts());
        if (manque != null) {
            return manque;
        }
        enCours = r.id();
        progres = 0;
        setChanged();
        niveau.playSound(null, worldPosition, SoundEvents.BOOK_PAGE_TURN, SoundSource.BLOCKS, 1.0F, 1.0F);
        Component msg = Component.translatable("message.terresoubliees.recherche.lancee", nom, r.nom(), duree(r.duree()))
                .withStyle(ChatFormatting.AQUA);
        annoncer(niveau, msg);
        return msg;
    }

    /** Prend les coûts dans le stockage ; renvoie null si tout est payé, sinon ce qui manque (rien n'est pris). */
    private Component payer(ServerLevel niveau, List<fr.terresoubliees.technology.Recherche.Cout> couts) {
        net.minecraft.world.Container stockage = fr.terresoubliees.production.Stockage.autour(niveau, worldPosition);
        if (stockage == null) {
            return Component.translatable("message.terresoubliees.village.sans_stockage").withStyle(ChatFormatting.RED);
        }
        for (var c : couts) {
            int a = fr.terresoubliees.production.Stockage.compter(stockage, c::accepte);
            if (a < c.nombre()) {
                return Component.translatable("message.terresoubliees.recherche.manque", c.nom(), c.nombre() - a)
                        .withStyle(ChatFormatting.RED);
            }
        }
        for (var c : couts) {
            fr.terresoubliees.production.Stockage.prendre(stockage, c::accepte, c.nombre());
        }
        stockage.setChanged();
        return null;
    }

    private static Component duree(int secondes) {
        return secondes >= 60 ? Component.translatable("recherche.terresoubliees.minutes", secondes / 60)
                : Component.translatable("recherche.terresoubliees.secondes", secondes);
    }

    /** Fait avancer la recherche en cours ; la termine quand sa durée est atteinte. */
    public void avancerRecherche(ServerLevel niveau, int secondes) {
        var r = rechercheEnCours();
        if (r == null) {
            enCours = null;
            return;
        }
        progres += secondes;
        if (progres >= r.duree()) {
            recherches.add(r.id());
            enCours = null;
            progres = 0;
            annoncer(niveau, Component.translatable("message.terresoubliees.recherche.terminee", nom, r.nom())
                    .withStyle(ChatFormatting.GOLD, ChatFormatting.BOLD));
            annoncer(niveau, r.description().copy().withStyle(ChatFormatting.GRAY));
            niveau.playSound(null, worldPosition, SoundEvents.PLAYER_LEVELUP, SoundSource.BLOCKS, 0.8F, 1.2F);
            mettreAJourNiveau(niveau);
        }
        setChanged();
    }

    /** Termine tout de suite la recherche en cours (commande d'essai). */
    public void acheverRecherche(ServerLevel niveau) {
        var r = rechercheEnCours();
        if (r != null) {
            avancerRecherche(niveau, r.duree());
        }
    }

    // ------------------------------------------------------------------ niveaux des bâtiments

    /** Coût de l'amélioration d'un bâtiment vers ce niveau (2 ou 3). */
    public static List<fr.terresoubliees.technology.Recherche.Cout> coutAmelioration(int niveauVise) {
        return niveauVise <= 2
                ? List.of(new fr.terresoubliees.technology.Recherche.Cout("terresoubliees:moellons", 24),
                        new fr.terresoubliees.technology.Recherche.Cout("#minecraft:planks", 16),
                        new fr.terresoubliees.technology.Recherche.Cout("minecraft:iron_ingot", 4))
                : List.of(new fr.terresoubliees.technology.Recherche.Cout("minecraft:stone_bricks", 32),
                        new fr.terresoubliees.technology.Recherche.Cout("minecraft:iron_ingot", 8),
                        new fr.terresoubliees.technology.Recherche.Cout("terresoubliees:lingot_bronze", 4));
    }

    /** Recherche qui permet d'améliorer un bâtiment vers ce niveau. */
    public static fr.terresoubliees.technology.Recherche rechercheAmelioration(int niveauVise) {
        return niveauVise <= 2 ? fr.terresoubliees.technology.Recherche.ORGANISATION : fr.terresoubliees.technology.Recherche.GESTION;
    }

    /** Améliore le bâtiment n° index ; renvoie le message pour le joueur. */
    public Component ameliorer(ServerLevel niveau, int index) {
        if (index < 0 || index >= batiments.size()) {
            return Component.literal("?").withStyle(ChatFormatting.RED);
        }
        Batiment b = batiments.get(index);
        Component nomPlan = Component.translatable("plan.terresoubliees." + b.plan());
        if (b.niveau() >= NIVEAU_BATIMENT_MAX) {
            return Component.translatable("message.terresoubliees.amelioration.max", nomPlan).withStyle(ChatFormatting.RED);
        }
        var requise = rechercheAmelioration(b.niveau() + 1);
        if (!aRecherche(requise)) {
            return Component.translatable("message.terresoubliees.amelioration.recherche", requise.nom()).withStyle(ChatFormatting.RED);
        }
        Component manque = payer(niveau, coutAmelioration(b.niveau() + 1));
        if (manque != null) {
            return manque;
        }
        batiments.set(index, b.monter());
        setChanged();
        niveau.playSound(null, b.ancre(), SoundEvents.ANVIL_USE, SoundSource.BLOCKS, 0.7F, 1.0F);
        Component msg = Component.translatable("message.terresoubliees.amelioration.faite", nom, nomPlan, b.niveau() + 1)
                .withStyle(ChatFormatting.GREEN);
        annoncer(niveau, msg);
        return msg;
    }

    /** Premier bâtiment de ce plan qui peut encore monter de niveau (-1 s'il n'y en a pas). */
    public int indexAmeliorable(String plan) {
        for (int i = 0; i < batiments.size(); i++) {
            if (batiments.get(i).plan().equals(plan) && batiments.get(i).niveau() < NIVEAU_BATIMENT_MAX) {
                return i;
            }
        }
        return -1;
    }

    // ------------------------------------------------------------------ sauvegarde

    @Override
    protected void loadAdditional(ValueInput entree) {
        super.loadAdditional(entree);
        nom = entree.getStringOr("Nom", "");
        fondeLe = entree.getLongOr("FondeLe", 0L);
        niveauVillage = entree.getIntOr("Niveau", 1);
        fondateur = entree.read("Fondateur", UUIDUtil.CODEC).orElse(null);
        batiments.clear();
        entree.read("Batiments", Batiment.CODEC.listOf()).ifPresent(batiments::addAll);
        chantier = entree.read("Chantier", Chantier.CODEC).orElse(null);
        dernierRaid = entree.getLongOr("DernierRaid", -100L);
        recherches.clear();
        entree.read("Recherches", Codec.STRING.listOf()).ifPresent(recherches::addAll);
        enCours = entree.read("RechercheEnCours", Codec.STRING).orElse(null);
        progres = entree.getIntOr("Progres", 0);
    }

    @Override
    protected void saveAdditional(ValueOutput sortie) {
        super.saveAdditional(sortie);
        sortie.putString("Nom", nom);
        sortie.putLong("FondeLe", fondeLe);
        sortie.putInt("Niveau", niveauVillage);
        sortie.storeNullable("Fondateur", UUIDUtil.CODEC, fondateur);
        sortie.store("Batiments", Batiment.CODEC.listOf(), new ArrayList<>(batiments));
        sortie.storeNullable("Chantier", Chantier.CODEC, chantier);
        sortie.putLong("DernierRaid", dernierRaid);
        sortie.store("Recherches", Codec.STRING.listOf(), new ArrayList<>(recherches));
        sortie.storeNullable("RechercheEnCours", Codec.STRING, enCours);
        sortie.putInt("Progres", progres);
    }
}
