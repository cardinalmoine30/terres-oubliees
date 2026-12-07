package fr.terresoubliees.citizens;

import net.minecraft.network.chat.Component;

/**
 * Métiers des habitants (GDD, section 8). Le prototype de la phase 1 ne fait travailler que le bûcheron ;
 * les autres métiers arriveront avec le système de village complet (phase 3).
 */
public enum Metier {
    SANS_METIER("sans_metier"),
    BUCHERON("bucheron");

    private final String id;

    Metier(String id) {
        this.id = id;
    }

    /** Identifiant stable, utilisé dans les sauvegardes : ne jamais le renommer. */
    public String id() {
        return id;
    }

    public Component nom() {
        return Component.translatable("metier.terresoubliees." + id);
    }

    public static Metier depuis(String id) {
        for (Metier m : values()) {
            if (m.id.equals(id)) {
                return m;
            }
        }
        return SANS_METIER;
    }
}
