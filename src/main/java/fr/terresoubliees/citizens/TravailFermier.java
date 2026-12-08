package fr.terresoubliees.citizens;

import java.util.EnumSet;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.CropBlock;
import net.minecraft.world.level.block.FarmlandBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Travail du fermier : récolter les cultures mûres du territoire, replanter aussitôt, semer les terres labourées vides
 * avec les graines de son sac, puis rapporter la récolte au stockage du village.
 */
public class TravailFermier extends Goal {
    private static final int RECHERCHE = 12;
    private static final int SAC_PLEIN = 24;
    private static final int DUREE = 15;
    private static final int PATIENCE = 300;
    /** Diagnostic : les trois premières récoltes de chaque partie sont écrites dans le journal. */
    private static final java.util.concurrent.atomic.AtomicInteger TRACES = new java.util.concurrent.atomic.AtomicInteger();

    private enum Etape { CHERCHER, MARCHER, TRAVAILLER, RENTRER }

    private final Habitant habitant;
    private Etape etape = Etape.CHERCHER;
    private BlockPos cible;
    private int compteur;
    private int pause;

    public TravailFermier(Habitant habitant) {
        this.habitant = habitant;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        return habitant.metier() == Metier.FERMIER && habitant.village() != null && !habitant.affame()
                && habitant.level() instanceof ServerLevel;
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
        changer(Etape.CHERCHER);
    }

    @Override
    public void stop() {
        habitant.getNavigation().stop();
    }

    @Override
    public void tick() {
        ServerLevel niveau = (ServerLevel) habitant.level();
        switch (etape) {
            case CHERCHER -> chercher(niveau);
            case MARCHER -> marcher(niveau);
            case TRAVAILLER -> travailler(niveau);
            case RENTRER -> rentrer(niveau);
        }
    }

    static boolean estGraine(ItemStack p) {
        return p.getItem() instanceof BlockItem bi && bi.getBlock() instanceof CropBlock;
    }

    private int recolte() {
        int n = 0;
        for (ItemStack p : habitant.sac().getItems()) {
            if (!p.isEmpty() && !estGraine(p)) {
                n += p.getCount();
            }
        }
        return n;
    }

    private boolean aDesGraines() {
        for (ItemStack p : habitant.sac().getItems()) {
            if (estGraine(p)) {
                return true;
            }
        }
        return false;
    }

    private boolean aFaire(ServerLevel niveau, BlockPos p, boolean graines) {
        BlockState etat = niveau.getBlockState(p);
        if (etat.getBlock() instanceof CropBlock culture) {
            return culture.isMaxAge(etat);
        }
        return graines && etat.isAir() && niveau.getBlockState(p.below()).getBlock() instanceof FarmlandBlock;
    }

    private void chercher(ServerLevel niveau) {
        if (pause > 0) {
            pause--;
            return;
        }
        if (recolte() >= SAC_PLEIN || habitant.sac().getItems().stream().noneMatch(ItemStack::isEmpty)) {
            changer(Etape.RENTRER);
            return;
        }
        boolean graines = aDesGraines();
        BlockPos centre = habitant.blockPosition();
        BlockPos meilleure = null;
        double meilleureDistance = Double.MAX_VALUE;
        for (BlockPos p : BlockPos.betweenClosed(centre.offset(-RECHERCHE, -3, -RECHERCHE), centre.offset(RECHERCHE, 3, RECHERCHE))) {
            double d = p.distSqr(centre);
            if (d < meilleureDistance && habitant.dansTerritoire(p) && aFaire(niveau, p, graines)) {
                meilleure = p.immutable();
                meilleureDistance = d;
            }
        }
        if (meilleure == null) {
            if (recolte() > 0) {
                changer(Etape.RENTRER);
            } else {
                pause = 100;
            }
            return;
        }
        cible = meilleure;
        changer(Etape.MARCHER);
        allerVers(cible);
    }

    private void marcher(ServerLevel niveau) {
        if (!aFaire(niveau, cible, aDesGraines())) {
            changer(Etape.CHERCHER);
            return;
        }
        if (aPortee(cible)) {
            habitant.getNavigation().stop();
            changer(Etape.TRAVAILLER);
            return;
        }
        if (++compteur > PATIENCE) {
            changer(Etape.CHERCHER);
            pause = 40;
        } else if (habitant.getNavigation().isDone()) {
            allerVers(cible);
        }
    }

    private void travailler(ServerLevel niveau) {
        habitant.getLookControl().setLookAt(Vec3.atCenterOf(cible));
        if (++compteur == 1) {
            habitant.triggerAnim("Travail", "coupe");
        }
        if (compteur < DUREE) {
            return;
        }
        BlockState etat = niveau.getBlockState(cible);
        if (etat.getBlock() instanceof CropBlock culture && culture.isMaxAge(etat)) {
            List<ItemStack> recolte = Block.getDrops(etat, niveau, cible, null);
            niveau.destroyBlock(cible, false, habitant);
            Item graine = etat.getBlock().asItem();
            boolean replante = false;
            for (ItemStack p : recolte) {
                if (!replante && p.is(graine)) {
                    p.shrink(1);
                    replante = true;
                }
                if (!p.isEmpty()) {
                    habitant.ramasser(p);
                }
            }
            if (!replante) {
                replante = !prendreDuSac(graine).isEmpty();
            }
            if (replante) {
                niveau.setBlock(cible, culture.getStateForAge(0), Block.UPDATE_ALL);
            }
            if (TRACES.getAndIncrement() < 3) {
                fr.terresoubliees.core.TerresOubliees.LOGGER.info("[Terres Oubliées] fermier : récolte en {}, graine {}, butin {}, replanté {} -> {}",
                        cible.toShortString(), graine, recolte, replante, niveau.getBlockState(cible));
            }
        } else if (etat.isAir() && niveau.getBlockState(cible.below()).getBlock() instanceof FarmlandBlock) {
            ItemStack graine = prendreGraine();
            if (graine.getItem() instanceof BlockItem bi) {
                niveau.setBlock(cible, bi.getBlock().defaultBlockState(), Block.UPDATE_ALL);
                niveau.playSound(null, cible, SoundEvents.CROP_PLANTED, SoundSource.BLOCKS, 1.0F, 1.0F);
            }
        }
        changer(Etape.CHERCHER);
    }

    private ItemStack prendreDuSac(Item objet) {
        for (int i = 0; i < habitant.sac().getContainerSize(); i++) {
            ItemStack p = habitant.sac().getItem(i);
            if (p.is(objet)) {
                return p.split(1);
            }
        }
        return ItemStack.EMPTY;
    }

    private ItemStack prendreGraine() {
        for (int i = 0; i < habitant.sac().getContainerSize(); i++) {
            ItemStack p = habitant.sac().getItem(i);
            if (estGraine(p)) {
                return p.split(1);
            }
        }
        return ItemStack.EMPTY;
    }

    private void rentrer(ServerLevel niveau) {
        BlockPos fondation = habitant.village();
        if (habitant.blockPosition().distSqr(fondation) <= 9.0) {
            habitant.getNavigation().stop();
            habitant.deposer(niveau, p -> estGraine(p) && p.getCount() <= 32);
            pause = 20;
            changer(Etape.CHERCHER);
            return;
        }
        if (++compteur > PATIENCE * 2) {
            changer(Etape.CHERCHER);
            pause = 200;
        } else if (habitant.getNavigation().isDone()) {
            allerVers(fondation);
        }
    }

    private void changer(Etape nouvelle) {
        etape = nouvelle;
        compteur = 0;
    }

    private void allerVers(BlockPos pos) {
        habitant.getNavigation().moveTo(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, 0.9);
    }

    private boolean aPortee(BlockPos pos) {
        Vec3 c = Vec3.atCenterOf(pos);
        double dx = c.x - habitant.getX();
        double dz = c.z - habitant.getZ();
        double dy = c.y - habitant.getY();
        return dx * dx + dz * dz <= 4.0 && dy >= -2.0 && dy <= 3.0;
    }
}
