package fr.terresoubliees.resources;

/**
 * Définition d'un métal du mod. Pour chaque métal, {@code ModBlocs} et {@code ModObjets} créent
 * automatiquement la même famille d'éléments :
 * <ul>
 *   <li>toujours : lingot_X (objet) et bloc_X (bloc) ;</li>
 *   <li>si le métal se trouve dans la nature : minerai_X, minerai_X_profond (ardoise des abîmes),
 *       bloc_X_brut (blocs) et X_brut (objet).</li>
 * </ul>
 * Les alliages (bronze, acier…) n'ont pas de minerai : ils se fabriquent.
 * Les textures, recettes, butins, tags et la génération sont des fichiers JSON/PNG produits par
 * {@code outils/generer_ressources.py}, qui doit déclarer les mêmes métaux.
 *
 * @param nom      identifiant court, en minuscules (ex. « etain ») ; ne doit plus changer une fois publié
 * @param rarete   catégorie de rareté du GDD
 * @param durete   dureté du minerai (pierre = 1.5, fer = 3.0) ; sans effet pour un alliage
 * @param naturel  vrai si le métal existe à l'état naturel
 */
public record Metal(String nom, Rarete rarete, float durete, boolean naturel) {

    /** Métal commun des Hautes Terres, base du bronze. Se mine avec une pioche en pierre. */
    public static final Metal ETAIN = new Metal("etain", Rarete.COMMUN, 3.0F, true);
    /** Métal précieux des profondeurs : monnaie (phase 6) et armes contre les créatures spectrales (phase 5). */
    public static final Metal ARGENT = new Metal("argent", Rarete.INTERMEDIAIRE, 3.5F, true);
    /** Alliage cuivre + étain : premier métal d'outillage du joueur. */
    public static final Metal BRONZE = new Metal("bronze", Rarete.COMMUN, 0.0F, false);

    /** Alliage fer + charbon, fabriqué uniquement à la fonderie : outils et armures au-dessus du fer. */
    public static final Metal ACIER = new Metal("acier", Rarete.INTERMEDIAIRE, 0.0F, false);

    /** Fer gelé des Marches du Givre : un fer qui garde le froid. */
    public static final Metal FER_GELE = new Metal("fer_gele", Rarete.INTERMEDIAIRE, 3.5F, true);
    /** Nocturnite (« minerai de nuit ») des Profondeurs Luminescentes : métal sombre et très rare. */
    public static final Metal NOCTURNITE = new Metal("nocturnite", Rarete.TRES_RARE, 4.5F, true);
    /** Fer volcanique des Terres Calcinées : forgé par la lave, très rare. */
    public static final Metal FER_VOLCANIQUE = new Metal("fer_volcanique", Rarete.TRES_RARE, 4.5F, true);

    /** Mithril des sommets : léger et brillant, base des armures runiques et sacrées. */
    public static final Metal MITHRIL = new Metal("mithril", Rarete.TRES_RARE, 4.5F, true);
    /** Adamantite des grandes profondeurs : le métal le plus dur d'Eldoria. */
    public static final Metal ADAMANTITE = new Metal("adamantite", Rarete.LEGENDAIRE, 5.5F, true);

    /** Tous les métaux déclarés, dans l'ordre d'affichage. Ajouter les nouveaux métaux ici. */
    public static final Metal[] TOUS = {ETAIN, ARGENT, BRONZE, ACIER, FER_GELE, NOCTURNITE, FER_VOLCANIQUE, MITHRIL,
            ADAMANTITE};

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
