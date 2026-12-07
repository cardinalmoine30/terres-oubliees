package fr.terresoubliees.resources;

/**
 * Définition d'un métal du mod. Pour chaque métal, {@code ModBlocs} et {@code ModObjets} créent
 * automatiquement la même famille d'éléments :
 * <ul>
 *   <li>blocs : minerai_X, minerai_X_profond (variante ardoise des abîmes), bloc_X, bloc_X_brut ;</li>
 *   <li>objets : X_brut, lingot_X.</li>
 * </ul>
 * Les textures, recettes, tables de butin et la génération restent des fichiers JSON/PNG
 * (voir outils/ et src/main/resources/data).
 *
 * @param nom     identifiant court, en minuscules (ex. « etain ») ; ne doit plus changer une fois publié
 * @param rarete  catégorie de rareté du GDD
 * @param durete  dureté du minerai (pierre = 1.5, fer = 3.0)
 */
public record Metal(String nom, Rarete rarete, float durete) {

    /** Métal commun des Hautes Terres, base du bronze. */
    public static final Metal ETAIN = new Metal("etain", Rarete.COMMUN, 3.0F);

    /** Tous les métaux déclarés, dans l'ordre d'affichage. Ajouter les nouveaux métaux ici. */
    public static final Metal[] TOUS = {ETAIN};

    public String minerai() {
        return "minerai_" + nom;
    }

    public String mineraiProfond() {
        return "minerai_" + nom + "_profond";
    }

    public String bloc() {
        return "bloc_" + nom;
    }

    public String blocBrut() {
        return "bloc_" + nom + "_brut";
    }

    public String brut() {
        return nom + "_brut";
    }

    public String lingot() {
        return "lingot_" + nom;
    }
}
