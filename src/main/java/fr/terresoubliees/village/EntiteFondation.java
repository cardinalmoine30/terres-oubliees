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

    /** Bâtiment terminé. */
    public record Batiment(String plan, BlockPos ancre, Rotation rotation) {
        public static final Codec<Batiment> CODEC = RecordCodecBuilder.create(i -> i.group(
                Codec.STRING.fieldOf("plan").forGetter(Batiment::plan),
                BlockPos.CODEC.fieldOf("ancre").forGetter(Batiment::ancre),
                Rotation.CODEC.fieldOf("rotation").forGetter(Batiment::rotation)).apply(i, Batiment::new));
    }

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

    /** Somme d'un effet (« logement », « grenier », « defense ») sur les bâtiments terminés. */
    public int effet(String nomEffet) {
        int total = 0;
        for (Batiment b : batiments) {
            Plan p = Plan.charger(b.plan());
            if (p != null) {
                total += p.effet(nomEffet);
            }
        }
        return total;
    }

    public int capacite() {
        return POPULATION_BASE + effet("logement");
    }

    public int nombre(String plan) {
        return (int) batiments.stream().filter(b -> b.plan().equals(plan)).count();
    }

    /** Recalcule le niveau ; annonce aux joueurs proches s'il monte. */
    public void mettreAJourNiveau(ServerLevel niveau) {
        int population = habitants(niveau).size();
        int nouveau = 1;
        for (int i = 0; i < SEUILS.length; i++) {
            if (batiments.size() >= SEUILS[i][0] && population >= SEUILS[i][1]) {
                nouveau = i + 2;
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
    }
}
