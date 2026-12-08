package fr.terresoubliees.citizens;

import fr.terresoubliees.production.Stockage;
import fr.terresoubliees.skills.Branche;
import fr.terresoubliees.skills.ModCompetences;
import fr.terresoubliees.village.EntiteFondation;
import fr.terresoubliees.village.Plan;
import java.util.EnumSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.Container;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BedPart;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.phys.Vec3;

/**
 * Travail du maçon : il bâtit le chantier ouvert du village, bloc par bloc dans l'ordre du plan.
 * Il prend les matériaux dans le stockage du village (coffre contre la pierre de fondation), dégage le terrain
 * (en gardant ce qu'il enlève) et signale au village le matériau qui manque.
 */
public class TravailMacon extends Goal {
    private static final int DUREE_POSE = 6;
    private static final int PATIENCE = 160;
    private static final int TYPES_PAR_VOYAGE = 7;

    private enum Etape { PREPARER, MATERIAUX, ALLER, POSER, ATTENDRE }

    private final Habitant habitant;
    private Etape etape = Etape.PREPARER;
    private int indice;
    private BlockPos cible;
    private BlockState voulu;
    private int compteur;

    public TravailMacon(Habitant habitant) {
        this.habitant = habitant;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        if (habitant.metier() != Metier.MACON || habitant.village() == null || habitant.affame()
                || !(habitant.level() instanceof ServerLevel)) {
            return false;
        }
        EntiteFondation f = habitant.fondation();
        return f != null && f.chantier() != null;
    }

    @Override
    public boolean canContinueToUse() {
        return canUse();
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        changer(Etape.PREPARER);
    }

    @Override
    public void stop() {
        habitant.getNavigation().stop();
    }

    @Override
    public void tick() {
        ServerLevel niveau = (ServerLevel) habitant.level();
        EntiteFondation f = habitant.fondation();
        if (f == null || f.chantier() == null) {
            return;
        }
        EntiteFondation.Chantier c = f.chantier();
        Plan plan = Plan.charger(c.plan());
        if (plan == null) {
            f.annulerChantier();
            return;
        }
        switch (etape) {
            case PREPARER -> preparer(niveau, f, c, plan);
            case MATERIAUX -> materiaux(niveau, f, c, plan);
            case ALLER -> aller();
            case POSER -> poser(niveau);
            case ATTENDRE -> {
                if (++compteur > 100) {
                    changer(Etape.PREPARER);
                }
            }
        }
    }

    // ------------------------------------------------------------------ étapes

    private void preparer(ServerLevel niveau, EntiteFondation f, EntiteFondation.Chantier c, Plan plan) {
        int i = c.indice();
        int verifies = 0;
        while (i < plan.taille() && verifies < 400 && satisfait(niveau, plan, c, i)) {
            i++;
            verifies++;
        }
        f.avancerChantier(i);
        if (i >= plan.taille()) {
            habitant.deposer(niveau, p -> false);
            f.terminerChantier(niveau);
            if (f.fondateur() != null && niveau.getServer().getPlayerList().getPlayer(f.fondateur()) instanceof ServerPlayer chef) {
                ModCompetences.gagner(chef, Branche.COMMANDEMENT, 60);
            }
            return;
        }
        if (verifies >= 400) {
            return; // longue suite de blocs déjà en place : on continue au prochain tick
        }
        indice = i;
        cible = plan.position(i, c.ancre(), c.rotation());
        voulu = plan.etat(i, c.rotation());
        Item requis = Plan.objetRequis(voulu);
        if (requis == Items.AIR || Stockage.compter(habitant.sac(), p -> p.is(requis)) > 0) {
            changer(Etape.ALLER);
        } else {
            changer(Etape.MATERIAUX);
        }
    }

    private void materiaux(ServerLevel niveau, EntiteFondation f, EntiteFondation.Chantier c, Plan plan) {
        BlockPos fondation = habitant.village();
        if (habitant.blockPosition().distSqr(fondation) > 9.0) {
            if (++compteur > PATIENCE * 2) {
                habitant.teleportTo(fondation.getX() + 0.5, fondation.getY() + 1, fondation.getZ() + 0.5);
            } else if (habitant.getNavigation().isDone()) {
                habitant.getNavigation().moveTo(fondation.getX() + 0.5, fondation.getY(), fondation.getZ() + 0.5, 1.0);
            }
            return;
        }
        habitant.getNavigation().stop();
        Container stockage = Stockage.autour(niveau, fondation);
        Map<Item, Integer> besoins = besoins(plan, c);
        habitant.deposer(niveau, p -> besoins.containsKey(p.getItem()));
        Item requis = Plan.objetRequis(plan.etat(indice, c.rotation()));
        if (stockage != null) {
            for (Map.Entry<Item, Integer> e : besoins.entrySet()) {
                int deja = Stockage.compter(habitant.sac(), p -> p.is(e.getKey()));
                int voulus = Math.min(64, e.getValue()) - deja;
                if (voulus <= 0) {
                    continue;
                }
                ItemStack pris = Stockage.prendre(stockage, p -> p.is(e.getKey()), voulus);
                if (!pris.isEmpty()) {
                    ItemStack reste = habitant.sac().addItem(pris);
                    if (!reste.isEmpty()) {
                        Stockage.inserer(stockage, reste);
                    }
                }
            }
        }
        if (Stockage.compter(habitant.sac(), p -> p.is(requis)) > 0) {
            f.signalerManque(null);
            changer(Etape.PREPARER);
        } else {
            f.signalerManque(requis);
            changer(Etape.ATTENDRE);
        }
    }

    /** Matériaux des prochains blocs du plan (quelques types à la fois, pour tenir dans le sac). */
    private Map<Item, Integer> besoins(Plan plan, EntiteFondation.Chantier c) {
        Map<Item, Integer> m = new LinkedHashMap<>();
        for (int i = indice; i < plan.taille() && i < indice + 400; i++) {
            Item it = Plan.objetRequis(plan.etat(i, c.rotation()));
            if (it == Items.AIR) {
                continue;
            }
            if (!m.containsKey(it) && m.size() >= TYPES_PAR_VOYAGE) {
                break;
            }
            m.merge(it, 1, Integer::sum);
        }
        return m;
    }

    private void aller() {
        if (aPortee(cible)) {
            habitant.getNavigation().stop();
            changer(Etape.POSER);
            return;
        }
        if (++compteur > PATIENCE) {
            changer(Etape.POSER); // inaccessible à pied : le maçon pose depuis son échafaudage
        } else if (habitant.getNavigation().isDone()) {
            Vec3 pres = Vec3.atBottomCenterOf(cible);
            habitant.getNavigation().moveTo(pres.x, pres.y, pres.z, 1.0);
        }
    }

    private void poser(ServerLevel niveau) {
        habitant.getLookControl().setLookAt(Vec3.atCenterOf(cible));
        if (++compteur == 1) {
            habitant.triggerAnim("Travail", "coupe");
        }
        EntiteFondation village = habitant.fondation();
        int duree = village != null && village.effet("atelier") > 0 ? DUREE_POSE * 2 / 3 : DUREE_POSE; // forge : outils affûtés
        if (compteur < duree) {
            return;
        }
        BlockState actuel = niveau.getBlockState(cible);
        if (!actuel.isAir() && !actuel.is(voulu.getBlock())) {
            degager(niveau, cible, actuel);
        }
        if (!voulu.isAir()) {
            Item requis = Plan.objetRequis(voulu);
            if (requis != Items.AIR) {
                ItemStack pris = Stockage.prendre(habitant.sac(), p -> p.is(requis), 1);
                if (pris.isEmpty()) {
                    changer(Etape.PREPARER);
                    return;
                }
            }
            placer(niveau, cible, voulu);
            niveau.playSound(null, cible, voulu.getSoundType().getPlaceSound(), SoundSource.BLOCKS, 0.9F, 1.0F);
        }
        changer(Etape.PREPARER);
    }

    // ------------------------------------------------------------------ blocs

    /** Un bloc du plan est en place quand le bon bloc y est (les détails d'état peuvent différer : formes, connexions). */
    static boolean satisfait(ServerLevel niveau, Plan plan, EntiteFondation.Chantier c, int i) {
        BlockPos pos = plan.position(i, c.ancre(), c.rotation());
        BlockState actuel = niveau.getBlockState(pos);
        BlockState voulu = plan.etat(i, c.rotation());
        if (actuel.getDestroySpeed(niveau, pos) < 0) {
            return true; // indestructible (bedrock…) : on passe
        }
        return voulu.isAir() ? actuel.isAir() : actuel.is(voulu.getBlock());
    }

    private void degager(ServerLevel niveau, BlockPos pos, BlockState actuel) {
        if (actuel.getDestroySpeed(niveau, pos) < 0) {
            return;
        }
        List<ItemStack> restes = Block.getDrops(actuel, niveau, pos, niveau.getBlockEntity(pos));
        niveau.destroyBlock(pos, false, habitant);
        for (ItemStack p : restes) {
            habitant.ramasser(p);
        }
    }

    /** Pose un bloc du plan (les portes et les lits sont posés en entier). */
    public static void placer(ServerLevel niveau, BlockPos pos, BlockState etat) {
        if (etat.hasProperty(BlockStateProperties.DOUBLE_BLOCK_HALF)) {
            if (etat.getValue(BlockStateProperties.DOUBLE_BLOCK_HALF) == DoubleBlockHalf.LOWER) {
                niveau.setBlock(pos, etat, Block.UPDATE_CLIENTS);
                niveau.setBlock(pos.above(), etat.setValue(BlockStateProperties.DOUBLE_BLOCK_HALF, DoubleBlockHalf.UPPER),
                        Block.UPDATE_ALL);
            } else {
                niveau.setBlock(pos, etat, Block.UPDATE_ALL);
            }
            return;
        }
        if (etat.hasProperty(BlockStateProperties.BED_PART) && etat.hasProperty(BlockStateProperties.HORIZONTAL_FACING)) {
            if (etat.getValue(BlockStateProperties.BED_PART) == BedPart.FOOT) {
                Direction d = etat.getValue(BlockStateProperties.HORIZONTAL_FACING);
                niveau.setBlock(pos, etat, Block.UPDATE_CLIENTS);
                niveau.setBlock(pos.relative(d), etat.setValue(BlockStateProperties.BED_PART, BedPart.HEAD), Block.UPDATE_ALL);
            } else {
                niveau.setBlock(pos, etat, Block.UPDATE_ALL);
            }
            return;
        }
        BlockState ajuste = Block.updateFromNeighbourShapes(etat, niveau, pos);
        niveau.setBlock(pos, ajuste.isAir() ? etat : ajuste, Block.UPDATE_ALL);
    }

    /** Construit tout le chantier d'un coup (commande /village terminer). */
    public static void toutConstruire(ServerLevel niveau, EntiteFondation f) {
        EntiteFondation.Chantier c = f.chantier();
        Plan plan = c == null ? null : Plan.charger(c.plan());
        if (plan == null) {
            return;
        }
        Rotation r = c.rotation();
        for (int i = 0; i < plan.taille(); i++) {
            BlockPos pos = plan.position(i, c.ancre(), r);
            BlockState voulu = plan.etat(i, r);
            if (!satisfait(niveau, plan, c, i)) {
                if (voulu.isAir()) {
                    niveau.setBlock(pos, voulu, Block.UPDATE_ALL);
                } else {
                    placer(niveau, pos, voulu);
                }
            }
        }
        f.avancerChantier(plan.taille());
        f.terminerChantier(niveau);
    }

    // ------------------------------------------------------------------ outils

    private void changer(Etape nouvelle) {
        etape = nouvelle;
        compteur = 0;
    }

    private boolean aPortee(BlockPos pos) {
        Vec3 c = Vec3.atCenterOf(pos);
        double dx = c.x - habitant.getX();
        double dz = c.z - habitant.getZ();
        double dy = c.y - habitant.getY();
        return dx * dx + dz * dz <= 20.0 && dy >= -4.0 && dy <= 9.0;
    }
}
