package fr.terresoubliees.village;

import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.entity.BlockEntity;

/** Recherche des villages (pierres de fondation chargées) autour d'une position. */
public final class Villages {
    private Villages() {}

    /** Pierre de fondation chargée la plus proche dans le rayon donné (carré horizontal), ou null. */
    public static EntiteFondation plusProche(ServerLevel niveau, BlockPos centre, int rayon) {
        EntiteFondation meilleure = null;
        double meilleureDistance = Double.MAX_VALUE;
        int cx0 = SectionPos.blockToSectionCoord(centre.getX() - rayon);
        int cx1 = SectionPos.blockToSectionCoord(centre.getX() + rayon);
        int cz0 = SectionPos.blockToSectionCoord(centre.getZ() - rayon);
        int cz1 = SectionPos.blockToSectionCoord(centre.getZ() + rayon);
        for (int cx = cx0; cx <= cx1; cx++) {
            for (int cz = cz0; cz <= cz1; cz++) {
                if (!niveau.hasChunk(cx, cz)) {
                    continue;
                }
                for (BlockEntity be : niveau.getChunk(cx, cz).getBlockEntities().values()) {
                    if (!(be instanceof EntiteFondation f)) {
                        continue;
                    }
                    BlockPos p = be.getBlockPos();
                    if (Math.abs(p.getX() - centre.getX()) > rayon || Math.abs(p.getZ() - centre.getZ()) > rayon) {
                        continue;
                    }
                    double d = p.distSqr(centre);
                    if (d < meilleureDistance) {
                        meilleure = f;
                        meilleureDistance = d;
                    }
                }
            }
        }
        return meilleure;
    }
}
