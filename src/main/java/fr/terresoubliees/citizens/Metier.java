package fr.terresoubliees.citizens;

import net.minecraft.network.chat.Component;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.item.ItemStack;

/**
 * Métiers des habitants (GDD, section 8). On donne un métier à un habitant en lui tendant l'outil du métier
 * (clic droit) : hache → bûcheron, houe → fermier, épée → garde, pelle → maçon.
 */
public enum Metier {
    SANS_METIER("sans_metier"),
    BUCHERON("bucheron"),
    FERMIER("fermier"),
    GARDE("garde"),
    MACON("macon");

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

    /** Métier correspondant à l'outil tendu, ou null si l'objet n'est pas un outil de métier. */
    public static Metier pourOutil(ItemStack outil) {
        if (outil.is(ItemTags.AXES)) {
            return BUCHERON;
        }
        if (outil.is(ItemTags.HOES)) {
            return FERMIER;
        }
        if (outil.is(ItemTags.SWORDS)) {
            return GARDE;
        }
        if (outil.is(ItemTags.SHOVELS)) {
            return MACON;
        }
        return null;
    }
}
