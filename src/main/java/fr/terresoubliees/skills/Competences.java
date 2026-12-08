package fr.terresoubliees.skills;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.ArrayList;
import java.util.List;

/**
 * Expérience du joueur dans chaque branche (donnée attachée au joueur, conservée à la mort).
 * <p>Niveau n atteint à 40 × n² points : 40 pour le niveau 1, 1 000 pour le 5, 4 000 pour le 10, 16 000 pour le 20.
 */
public final class Competences {
    public static final int NIVEAU_MAX = 20;
    private static final int FACTEUR = 40;

    public static final MapCodec<Competences> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.INT.listOf().fieldOf("xp").forGetter(Competences::liste)).apply(i, Competences::depuisListe));

    private final int[] xp = new int[Branche.values().length];

    public Competences() {}

    private static Competences depuisListe(List<Integer> liste) {
        Competences c = new Competences();
        for (int i = 0; i < Math.min(liste.size(), c.xp.length); i++) {
            c.xp[i] = Math.max(0, liste.get(i));
        }
        return c;
    }

    private List<Integer> liste() {
        List<Integer> l = new ArrayList<>();
        for (int v : xp) {
            l.add(v);
        }
        return l;
    }

    public int xp(Branche b) {
        return xp[b.ordinal()];
    }

    public int niveau(Branche b) {
        return niveauPour(xp(b));
    }

    /** Ajoute de l'expérience ; renvoie le nouveau niveau s'il a augmenté, sinon -1. */
    public int ajouter(Branche b, int points) {
        int avant = niveau(b);
        xp[b.ordinal()] = (int) Math.min(Integer.MAX_VALUE, (long) xp[b.ordinal()] + Math.max(0, points));
        int apres = niveau(b);
        return apres > avant ? apres : -1;
    }

    public static int niveauPour(int points) {
        return Math.min(NIVEAU_MAX, (int) Math.floor(Math.sqrt(points / (double) FACTEUR)));
    }

    public static int seuil(int niveau) {
        return FACTEUR * niveau * niveau;
    }
}
