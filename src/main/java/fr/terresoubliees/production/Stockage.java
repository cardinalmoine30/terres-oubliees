package fr.terresoubliees.production;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.Container;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/**
 * Outils de stockage partagés par les habitants et les bâtiments.
 * <p>Prototype : le stockage d'un village est le coffre (ou tonneau) collé à sa pierre de fondation.
 * La phase 3 le remplacera par les entrepôts, avec quantités minimales, maximales et priorités.
 */
public final class Stockage {
    private Stockage() {}

    /** Premier inventaire (coffre, tonneau…) collé au bloc donné, ou null. */
    public static Container autour(Level niveau, BlockPos centre) {
        for (Direction d : Direction.values()) {
            if (niveau.getBlockEntity(centre.relative(d)) instanceof Container c) {
                return c;
            }
        }
        return null;
    }

    /**
     * Range une pile dans un inventaire : d'abord sur les piles identiques, puis dans les cases vides.
     *
     * @return ce qui n'a pas pu être rangé (pile vide si tout est rentré)
     */
    public static ItemStack inserer(Container c, ItemStack pile) {
        ItemStack reste = pile.copy();
        for (int i = 0; i < c.getContainerSize() && !reste.isEmpty(); i++) {
            ItemStack dedans = c.getItem(i);
            if (!dedans.isEmpty() && ItemStack.isSameItemSameComponents(dedans, reste) && c.canPlaceItem(i, reste)) {
                int place = Math.min(reste.getCount(), Math.min(c.getMaxStackSize(dedans), dedans.getMaxStackSize()) - dedans.getCount());
                if (place > 0) {
                    dedans.grow(place);
                    reste.shrink(place);
                }
            }
        }
        for (int i = 0; i < c.getContainerSize() && !reste.isEmpty(); i++) {
            if (c.getItem(i).isEmpty() && c.canPlaceItem(i, reste)) {
                int place = Math.min(reste.getCount(), c.getMaxStackSize(reste));
                c.setItem(i, reste.split(place));
            }
        }
        c.setChanged();
        return reste;
    }

    /** Retire jusqu'à {@code max} objets correspondant au test ; renvoie ce qui a été pris (pile vide sinon). */
    public static ItemStack prendre(Container c, java.util.function.Predicate<ItemStack> test, int max) {
        ItemStack pris = ItemStack.EMPTY;
        for (int i = 0; i < c.getContainerSize() && (pris.isEmpty() || pris.getCount() < max); i++) {
            ItemStack p = c.getItem(i);
            if (p.isEmpty() || !test.test(p) || (!pris.isEmpty() && !ItemStack.isSameItemSameComponents(p, pris))) {
                continue;
            }
            int n = Math.min(p.getCount(), max - (pris.isEmpty() ? 0 : pris.getCount()));
            if (pris.isEmpty()) {
                pris = p.split(n);
            } else {
                p.shrink(n);
                pris.grow(n);
            }
        }
        if (!pris.isEmpty()) {
            c.setChanged();
        }
        return pris;
    }

    /** Vrai si l'objet se mange (nourriture des habitants). */
    public static boolean nourriture(ItemStack p) {
        return p.has(net.minecraft.core.component.DataComponents.FOOD);
    }

    /** Nombre d'objets correspondant au test dans un inventaire. */
    public static int compter(Container c, java.util.function.Predicate<ItemStack> test) {
        int n = 0;
        for (int i = 0; i < c.getContainerSize(); i++) {
            ItemStack p = c.getItem(i);
            if (!p.isEmpty() && test.test(p)) {
                n += p.getCount();
            }
        }
        return n;
    }
}
