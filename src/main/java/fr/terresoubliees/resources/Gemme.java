package fr.terresoubliees.resources;

/**
 * Définition d'un cristal ou minéral (ce qui se ramasse tel quel, sans fonte). Pour chaque gemme,
 * {@code ModBlocs} et {@code ModObjets} créent : minerai_X et minerai_X_profond (qui donnent l'objet, avec
 * Fortune et de l'expérience), l'objet lui-même et un bloc de stockage.
 *
 * @param nom      identifiant du minerai et du bloc (minerai_givre, bloc_givre…)
 * @param objet    identifiant de l'objet ramassé (cristal_de_givre…)
 * @param rarete   catégorie de rareté du GDD
 * @param durete   dureté du minerai
 * @param lumiere  lumière émise par le minerai et le bloc (0 à 15)
 */
public record Gemme(String nom, String objet, Rarete rarete, float durete, int lumiere) {

    /** Cristal de givre (Marches du Givre) : glace qui ne fond jamais, base des objets de froid. */
    public static final Gemme GIVRE = new Gemme("givre", "cristal_de_givre", Rarete.RARE, 3.0F, 4);
    /** Cristal d'éther (Profondeurs Luminescentes) : énergie ancienne, base de la magie rare. */
    public static final Gemme ETHER = new Gemme("ether", "eclat_d_ether", Rarete.RARE, 3.5F, 9);
    /** Soufre (Terres Calcinées) : alchimie et, plus tard, poudres. */
    public static final Gemme SOUFRE = new Gemme("soufre", "soufre", Rarete.COMMUN, 2.5F, 0);

    public static final Gemme[] TOUTES = {GIVRE, ETHER, SOUFRE};

    public String minerai() {
        return "minerai_" + nom;
    }

    public String mineraiProfond() {
        return "minerai_" + nom + "_profond";
    }

    public String bloc() {
        return "bloc_" + nom;
    }
}
