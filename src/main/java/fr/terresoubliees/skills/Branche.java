package fr.terresoubliees.skills;

import net.minecraft.network.chat.Component;

/**
 * Les cinq branches de compétences du personnage (GDD, section 10). Chaque branche monte avec une activité
 * et donne un bonus passif par niveau (niveau 0 à {@link Competences#NIVEAU_MAX}).
 */
public enum Branche {
    /** Tuer des créatures hostiles : dégâts au corps à corps. */
    COMBAT("combat"),
    /** Fabriquer et fondre : vitesse de minage. */
    ARTISANAT("artisanat"),
    /** Parcourir le monde : vitesse de déplacement. */
    EXPLORATION("exploration"),
    /** Recruter, donner des métiers, bâtir : recrutement moins cher, villages plus grands. */
    COMMANDEMENT("commandement"),
    /** Commercer avec les villageois : chance (meilleurs butins). */
    COMMERCE("commerce");

    private final String id;

    Branche(String id) {
        this.id = id;
    }

    public String id() {
        return id;
    }

    public Component nom() {
        return Component.translatable("competence.terresoubliees." + id);
    }

    public static Branche depuis(String id) {
        for (Branche b : values()) {
            if (b.id.equals(id)) {
                return b;
            }
        }
        return null;
    }
}
