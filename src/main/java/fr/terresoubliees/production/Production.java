package fr.terresoubliees.production;

import fr.terresoubliees.village.EntiteFondation;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.Container;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/**
 * Ateliers du village : ils transforment ce qui est rangé dans le stockage (le coffre collé à la pierre de
 * fondation) chaque fois qu'un habitant y dépose sa récolte ou y prend son repas.
 * <ul>
 *   <li>Boulangerie (effet « four ») : 3 blés donnent 1 pain.</li>
 *   <li>Scierie (effet « scierie ») : les bûches sont sciées en planches (1 → 4), jusqu'à 64 planches de chaque
 *   bois, au plus 8 bûches à la fois, pour que le maçon ne manque jamais de planches.</li>
 * </ul>
 */
public final class Production {
    public static final int BLE_PAR_PAIN = 3;
    public static final int PLANCHES_MAX = 64;
    public static final int BUCHES_PAR_FOURNEE = 8;

    private Production() {}

    /** Fait tourner les ateliers du village ; renvoie le nombre d'objets produits. */
    public static int produire(ServerLevel niveau, EntiteFondation f) {
        if (f == null) {
            return 0;
        }
        Container stockage = Stockage.autour(niveau, f.getBlockPos());
        if (stockage == null) {
            return 0;
        }
        int produit = 0;
        if (f.effet("four") > 0) {
            produit += cuire(stockage, BLE_PAR_PAIN);
        }
        if (f.effet("scierie") > 0) {
            produit += scier(stockage, 4, BUCHES_PAR_FOURNEE, PLANCHES_MAX);
        }
        return produit;
    }

    /**
     * Travail d'un artisan dans son atelier, plus rentable que l'atelier seul : le boulanger fait 1 pain avec 2 blés,
     * le scieur tire 5 planches d'une bûche, par lots de 16 bûches, jusqu'à 128 planches de chaque bois.
     * Renvoie le nombre d'objets produits (0 si le village n'a pas l'atelier du métier).
     */
    public static int artisan(ServerLevel niveau, EntiteFondation f, fr.terresoubliees.citizens.Metier metier) {
        if (f == null) {
            return 0;
        }
        Container stockage = Stockage.autour(niveau, f.getBlockPos());
        if (stockage == null) {
            return 0;
        }
        return switch (metier) {
            case BOULANGER -> f.effet("four") > 0 ? cuire(stockage, 2) : 0;
            case SCIEUR -> f.effet("scierie") > 0 ? scier(stockage, 5, 16, 128) : 0;
            default -> 0;
        };
    }

    private static int cuire(Container c, int blesParPain) {
        int pains = Stockage.compter(c, p -> p.is(Items.WHEAT)) / blesParPain;
        int faits = 0;
        for (int i = 0; i < pains; i++) {
            ItemStack reste = Stockage.inserer(c, new ItemStack(Items.BREAD));
            if (!reste.isEmpty()) {
                break; // coffre plein : le blé attend
            }
            Stockage.prendre(c, p -> p.is(Items.WHEAT), blesParPain);
            faits++;
        }
        return faits;
    }

    private static int scier(Container c, int parBuche, int lot, int plafond) {
        int faites = 0;
        int buches = 0;
        for (int i = 0; i < c.getContainerSize() && buches < lot; i++) {
            ItemStack pile = c.getItem(i);
            Item planche = pile.isEmpty() ? null : planchesDe(pile.getItem());
            if (planche == null) {
                continue;
            }
            while (!pile.isEmpty() && buches < lot
                    && Stockage.compter(c, p -> p.is(planche)) + parBuche <= plafond) {
                ItemStack reste = Stockage.inserer(c, new ItemStack(planche, parBuche));
                if (!reste.isEmpty()) {
                    Stockage.prendre(c, p -> p.is(planche), parBuche - reste.getCount()); // coffre plein : on annule
                    return faites;
                }
                pile.shrink(1);
                buches++;
                faites += parBuche;
            }
        }
        if (faites > 0) {
            c.setChanged();
        }
        return faites;
    }

    /** Planches tirées d'une bûche (chêne, sapin, bouleau… écorcée ou non), ou null si ce n'est pas une bûche. */
    public static Item planchesDe(Item buche) {
        Identifier id = BuiltInRegistries.ITEM.getKey(buche);
        String chemin = id.getPath();
        if (!chemin.endsWith("_log") && !chemin.endsWith("_wood")) {
            return null;
        }
        String essence = chemin.replaceFirst("^stripped_", "").replaceFirst("_(log|wood)$", "");
        Identifier planches = Identifier.fromNamespaceAndPath(id.getNamespace(), essence + "_planks");
        return BuiltInRegistries.ITEM.getOptional(planches).orElse(null);
    }
}
