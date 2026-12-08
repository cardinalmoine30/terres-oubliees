package fr.terresoubliees.citizens;

import java.util.EnumSet;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.level.levelgen.Heightmap;

/** Ronde du garde : quand il n'a pas d'ennemi, il marche d'un point à l'autre autour de la pierre de fondation. */
public class PatrouilleGarde extends Goal {
    private static final int RAYON = 14;
    private final Habitant habitant;

    public PatrouilleGarde(Habitant habitant) {
        this.habitant = habitant;
        setFlags(EnumSet.of(Flag.MOVE));
    }

    @Override
    public boolean canUse() {
        return habitant.metier() == Metier.GARDE && habitant.village() != null && habitant.getTarget() == null
                && habitant.getRandom().nextInt(60) == 0;
    }

    @Override
    public boolean canContinueToUse() {
        return habitant.getTarget() == null && !habitant.getNavigation().isDone();
    }

    @Override
    public void start() {
        BlockPos v = habitant.village();
        int x = v.getX() + habitant.getRandom().nextInt(RAYON * 2 + 1) - RAYON;
        int z = v.getZ() + habitant.getRandom().nextInt(RAYON * 2 + 1) - RAYON;
        int y = habitant.level().getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
        habitant.getNavigation().moveTo(x + 0.5, y, z + 0.5, 0.7);
    }
}
