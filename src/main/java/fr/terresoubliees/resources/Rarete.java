package fr.terresoubliees.resources;

import net.minecraft.world.item.Rarity;

/**
 * Les cinq catégories de rareté des ressources (GDD, section 15).
 * <p>Minecraft n'a que quatre raretés d'affichage : « très rare » et « légendaire » partagent la couleur épique.
 */
public enum Rarete {
    COMMUN(Rarity.COMMON),
    INTERMEDIAIRE(Rarity.UNCOMMON),
    RARE(Rarity.RARE),
    TRES_RARE(Rarity.EPIC),
    LEGENDAIRE(Rarity.EPIC);

    private final Rarity affichage;

    Rarete(Rarity affichage) {
        this.affichage = affichage;
    }

    /** Couleur du nom de l'objet dans l'inventaire. */
    public Rarity affichage() {
        return affichage;
    }
}
