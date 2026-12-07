package fr.terresoubliees.citizens;

import fr.terresoubliees.production.Stockage;
import java.util.EnumSet;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.Container;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Travail du bûcheron, en quatre étapes : chercher un arbre du territoire, y marcher, le couper bûche par bûche,
 * puis rapporter le bois au stockage du village quand le sac est plein ou qu'il n'y a plus d'arbre.
 *
 * <p>Sécurité : seules les bûches entourées de feuilles (de vrais arbres) sont coupées, jamais les bûches d'une maison.
 * Performances : la recherche d'arbre ne se fait qu'à la demande, avec une pause quand il n'y a rien à couper.
 */
public class TravailBucheron extends Goal {
    /** Rayon du territoire autour de la pierre de fondation (prototype ; réglable par village en phase 3). */
    public static final int TERRITOIRE = 24;
    private static final int RECHERCHE = 16;
    private static final int SAC_PLEIN = 16;
    private static final int DUREE_COUPE = 40;
    private static final int PATIENCE = 300;
    private static final double VITESSE = 1.0;

    private enum Etape { CHERCHER, MARCHER, COUPER, RENTRER }

    private final Habitant habitant;
    private Etape etape = Etape.CHERCHER;
    private BlockPos cible;
    private int compteur;
    private int pause;
    /** Bûches inaccessibles, ignorées jusqu'au tick indiqué. */
    private final Map<BlockPos, Long> ignorees = new HashMap<>();

    public TravailBucheron(Habitant habitant) {
        this.habitant = habitant;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        return habitant.metier() == Metier.BUCHERON && habitant.village() != null && habitant.level() instanceof ServerLevel;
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
        etape = Etape.CHERCHER;
        compteur = 0;
    }

    @Override
    public void stop() {
        if (cible != null) {
            habitant.level().destroyBlockProgress(habitant.getId(), cible, -1);
        }
        habitant.getNavigation().stop();
    }

    @Override
    public void tick() {
        ServerLevel niveau = (ServerLevel) habitant.level();
        switch (etape) {
            case CHERCHER -> chercher(niveau);
            case MARCHER -> marcher(niveau);
            case COUPER -> couper(niveau);
            case RENTRER -> rentrer(niveau);
        }
    }

    private void chercher(ServerLevel niveau) {
        if (pause > 0) {
            pause--;
            return;
        }
        if (habitant.nombreBuches() >= SAC_PLEIN) {
            changer(Etape.RENTRER);
            return;
        }
        Optional<BlockPos> trouve = plusProcheBuche(niveau);
        if (trouve.isEmpty()) {
            if (habitant.nombreBuches() > 0) {
                changer(Etape.RENTRER);
            } else {
                pause = 100; // rien à couper : on se repose 5 secondes avant de chercher de nouveau
            }
            return;
        }
        cible = trouve.get().immutable();
        changer(Etape.MARCHER);
        allerVers(cible);
    }

    private void marcher(ServerLevel niveau) {
        if (!estBucheDArbre(niveau, cible)) {
            changer(Etape.CHERCHER);
            return;
        }
        if (aPortee(cible)) {
            habitant.getNavigation().stop();
            changer(Etape.COUPER);
            return;
        }
        if (++compteur > PATIENCE) {
            ignorees.put(cible, niveau.getGameTime() + 2400); // inaccessible : on l'oublie 2 minutes
            changer(Etape.CHERCHER);
        } else if (habitant.getNavigation().isDone()) {
            allerVers(cible);
        }
    }

    private void couper(ServerLevel niveau) {
        habitant.getLookControl().setLookAt(Vec3.atCenterOf(cible));
        BlockState etat = niveau.getBlockState(cible);
        if (!etat.is(BlockTags.LOGS) || !aPortee(cible)) {
            niveau.destroyBlockProgress(habitant.getId(), cible, -1);
            changer(Etape.CHERCHER);
            return;
        }
        compteur++;
        if (compteur % 10 == 1) {
            habitant.triggerAnim("Travail", "coupe");
        }
        niveau.destroyBlockProgress(habitant.getId(), cible, compteur * 10 / DUREE_COUPE);
        if (compteur >= DUREE_COUPE) {
            niveau.destroyBlockProgress(habitant.getId(), cible, -1);
            niveau.destroyBlock(cible, false, habitant);
            habitant.ramasser(new ItemStack(etat.getBlock().asItem()));
            changer(Etape.CHERCHER);
        }
    }

    private void rentrer(ServerLevel niveau) {
        BlockPos fondation = habitant.village();
        if (habitant.blockPosition().distSqr(fondation) <= 9.0) {
            habitant.getNavigation().stop();
            deposer(niveau, fondation);
            pause = 20;
            changer(Etape.CHERCHER);
            return;
        }
        if (++compteur > PATIENCE * 2) {
            // Chemin introuvable : on recommence à travailler plutôt que de rester bloqué.
            changer(Etape.CHERCHER);
            pause = 200;
        } else if (habitant.getNavigation().isDone()) {
            allerVers(fondation);
        }
    }

    private void deposer(ServerLevel niveau, BlockPos fondation) {
        Container stockage = Stockage.autour(niveau, fondation);
        if (stockage == null) {
            return; // pas de coffre contre la pierre de fondation : l'habitant garde son bois
        }
        for (int i = 0; i < habitant.sac().getContainerSize(); i++) {
            ItemStack pile = habitant.sac().getItem(i);
            if (!pile.isEmpty()) {
                habitant.sac().setItem(i, Stockage.inserer(stockage, pile));
            }
        }
    }

    // ------------------------------------------------------------------ outils

    private void changer(Etape nouvelle) {
        etape = nouvelle;
        compteur = 0;
    }

    private void allerVers(BlockPos pos) {
        habitant.getNavigation().moveTo(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, VITESSE);
    }

    private boolean aPortee(BlockPos pos) {
        Vec3 centre = Vec3.atCenterOf(pos);
        double dx = centre.x - habitant.getX();
        double dz = centre.z - habitant.getZ();
        double dy = centre.y - habitant.getY();
        return dx * dx + dz * dz <= 6.25 && dy >= -1.5 && dy <= 4.5;
    }

    private boolean dansTerritoire(BlockPos pos) {
        BlockPos f = habitant.village();
        return Math.abs(pos.getX() - f.getX()) <= TERRITOIRE && Math.abs(pos.getZ() - f.getZ()) <= TERRITOIRE;
    }

    private boolean ignoree(ServerLevel niveau, BlockPos pos) {
        Long jusqua = ignorees.get(pos);
        if (jusqua == null) {
            return false;
        }
        if (niveau.getGameTime() > jusqua) {
            ignorees.remove(pos);
            return false;
        }
        return true;
    }

    /** Bûche d'arbre la plus proche de l'habitant, dans le territoire du village et pas mise de côté. */
    private Optional<BlockPos> plusProcheBuche(ServerLevel niveau) {
        BlockPos centre = habitant.blockPosition();
        BlockPos meilleure = null;
        double meilleureDistance = Double.MAX_VALUE;
        for (BlockPos p : BlockPos.betweenClosed(centre.offset(-RECHERCHE, -4, -RECHERCHE), centre.offset(RECHERCHE, 8, RECHERCHE))) {
            double d = p.distSqr(centre);
            if (d < meilleureDistance && niveau.getBlockState(p).is(BlockTags.LOGS) && dansTerritoire(p)
                    && !ignoree(niveau, p) && estBucheDArbre(niveau, p)) {
                meilleure = p.immutable();
                meilleureDistance = d;
            }
        }
        return Optional.ofNullable(meilleure);
    }

    /** Une bûche fait partie d'un arbre si des feuilles se trouvent juste au-dessus ou autour de son tronc. */
    static boolean estBucheDArbre(ServerLevel niveau, BlockPos pos) {
        if (!niveau.getBlockState(pos).is(BlockTags.LOGS)) {
            return false;
        }
        for (BlockPos p : BlockPos.betweenClosed(pos.offset(-2, 0, -2), pos.offset(2, 7, 2))) {
            if (niveau.getBlockState(p).is(BlockTags.LEAVES)) {
                return true;
            }
        }
        return false;
    }
}
