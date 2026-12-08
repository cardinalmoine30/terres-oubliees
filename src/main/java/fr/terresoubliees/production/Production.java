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
            produit += cuire(stockage);
        }
        if (f.effet("scierie") > 0) {
            produit += scier(stockage);
        }
        return produit;
    }

    private static int cuire(Container c) {
        int pains = Stockage.compter(c, p -> p.is(Items.WHEAT)) / BLE_PAR_PAIN;
        int faits = 0;
        for (int i = 0; i < pains; i++) {
            ItemStack reste = Stockage.inserer(c, new ItemStack(Items.BREAD));
            if (!reste.isEmpty()) {
                break; // coffre plein : le blé attend
            }
            Stockage.prendre(c, p -> p.is(Items.WHEAT), BLE_PAR_PAIN);
            faits++;
        }
        return faits;
    }

    private static int scier(Container c) {
        int faites = 0;
        int buches = 0;
        for (int i = 0; i < c.getContainerSize() && buches < BUCHES_PAR_FOURNEE; i++) {
            ItemStack pile = c.getItem(i);
            Item planche = pile.isEmpty() ? null : planchesDe(pile.getItem());
            if (planche == null) {
                continue;
            }
            while (!pile.isEmpty() && buches < BUCHES_PAR_FOURNEE
                    && Stockage.compter(c, p -> p.is(planche)) + 4 <= PLANCHES_MAX) {
                ItemStack reste = Stockage.inserer(c, new ItemStack(planche, 4));
                if (!reste.isEmpty()) {
                    return faites; // coffre plein
                }
                pile.shrink(1);
                buches++;
                faites += 4;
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
