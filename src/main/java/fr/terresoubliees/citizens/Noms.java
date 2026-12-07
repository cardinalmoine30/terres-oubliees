package fr.terresoubliees.citizens;

import net.minecraft.util.RandomSource;

/** Noms médiévaux tirés au hasard pour les habitants et les villages. */
public final class Noms {
    private static final String[] PRENOMS = {
        "Aubin", "Bertrand", "Clotilde", "Denise", "Enguerrand", "Fulbert", "Gauvain", "Héloïse", "Isabeau", "Jehan",
        "Léonce", "Mahaut", "Nicolette", "Odon", "Perrine", "Quentin", "Roland", "Sibylle", "Thibaut", "Ursule",
        "Vivien", "Ysolde", "Amaury", "Blanche", "Côme", "Ermengarde", "Gontran", "Hugues", "Jacquette", "Mathurin",
    };

    private static final String[] DEBUTS = {"Val", "Roche", "Haute", "Clair", "Bois", "Pierre", "Mont", "Fontaine", "Belle", "Sombre"};
    private static final String[] FINS = {"ombre", "fort", "pierre", "mont", "lieu", "rive", "court", "brune", "val", "vent"};

    private Noms() {}

    public static String prenom(RandomSource alea) {
        return PRENOMS[alea.nextInt(PRENOMS.length)];
    }

    public static String village(RandomSource alea) {
        String debut = DEBUTS[alea.nextInt(DEBUTS.length)];
        String fin = FINS[alea.nextInt(FINS.length)];
        if (debut.toLowerCase().endsWith(fin.substring(0, 1))) {
            fin = fin.substring(1);
        }
        return debut + fin;
    }
}
