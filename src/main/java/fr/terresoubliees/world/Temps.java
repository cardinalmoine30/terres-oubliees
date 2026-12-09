package fr.terresoubliees.world;

import net.minecraft.server.level.ServerLevel;

/**
 * Heure du jour dans Eldoria. Minecraft 26.x a remplacé le temps du jour du niveau par des horloges (« world clocks ») :
 * toute la lecture de l'heure passe par ici.
 */
public final class Temps {
    public static final long JOUR = 24000L;

    private Temps() {
    }

    /** Ticks écoulés sur l'horloge de la Surface (celle que règle /time set day|night). */
    public static long total(ServerLevel niveau) {
        return niveau.getOverworldClockTime();
    }

    /** Heure dans la journée, de 0 (lever du soleil) à 23999. */
    public static long heure(ServerLevel niveau) {
        return Math.floorMod(total(niveau), JOUR);
    }

    /** Numéro du jour. */
    public static long jour(ServerLevel niveau) {
        return Math.floorDiv(total(niveau), JOUR);
    }

    /** Vrai de la tombée de la nuit (13000) au lever du jour (23000). */
    public static boolean nuit(ServerLevel niveau) {
        long h = heure(niveau);
        return h >= 13000L && h < 23000L;
    }
}
