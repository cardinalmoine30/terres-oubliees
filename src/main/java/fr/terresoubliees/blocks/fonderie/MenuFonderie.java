package fr.terresoubliees.blocks.fonderie;

import fr.terresoubliees.production.RecettesFonderie;
import fr.terresoubliees.ui.ModMenus;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.inventory.SimpleContainerData;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;

/**
 * Menu de la fonderie (partagé entre serveur et client). Emplacements :
 * 0 et 1 ingrédients, 2 combustible, 3 résultat, puis 27 cases d'inventaire et 9 de barre d'action.
 */
public class MenuFonderie extends AbstractContainerMenu {
    public static final int X_A = 38;
    public static final int X_B = 62;
    public static final int Y_INGREDIENTS = 17;
    public static final int X_COMBUSTIBLE = 50;
    public static final int Y_COMBUSTIBLE = 53;
    public static final int X_RESULTAT = 116;
    public static final int Y_RESULTAT = 35;

    private static final int FIN_FONDERIE = EntiteFonderie.TAILLE;
    private static final int FIN_INVENTAIRE = FIN_FONDERIE + 36;

    private final Container fonderie;
    private final ContainerData donnees;

    /** Constructeur côté client : les contenus arrivent ensuite par le réseau. */
    public MenuFonderie(int id, Inventory inventaire) {
        this(id, inventaire, new SimpleContainer(EntiteFonderie.TAILLE), new SimpleContainerData(EntiteFonderie.DONNEES));
    }

    public MenuFonderie(int id, Inventory inventaire, Container fonderie, ContainerData donnees) {
        super(ModMenus.FONDERIE.get(), id);
        checkContainerSize(fonderie, EntiteFonderie.TAILLE);
        checkContainerDataCount(donnees, EntiteFonderie.DONNEES);
        this.fonderie = fonderie;
        this.donnees = donnees;
        addSlot(new SlotFiltre(fonderie, EntiteFonderie.INGREDIENT_A, X_A, Y_INGREDIENTS));
        addSlot(new SlotFiltre(fonderie, EntiteFonderie.INGREDIENT_B, X_B, Y_INGREDIENTS));
        addSlot(new SlotFiltre(fonderie, EntiteFonderie.COMBUSTIBLE, X_COMBUSTIBLE, Y_COMBUSTIBLE));
        addSlot(new SlotFiltre(fonderie, EntiteFonderie.RESULTAT, X_RESULTAT, Y_RESULTAT));
        addStandardInventorySlots(inventaire, 8, 84);
        addDataSlots(donnees);
    }

    /** Emplacement qui respecte les règles de la fonderie (combustible seulement en bas, rien dans le résultat). */
    private static final class SlotFiltre extends Slot {
        SlotFiltre(Container c, int index, int x, int y) {
            super(c, index, x, y);
        }

        @Override
        public boolean mayPlace(ItemStack pile) {
            return container.canPlaceItem(getContainerSlot(), pile);
        }
    }

    @Override
    public ItemStack quickMoveStack(Player joueur, int index) {
        Slot slot = slots.get(index);
        if (!slot.hasItem()) {
            return ItemStack.EMPTY;
        }
        ItemStack pile = slot.getItem();
        ItemStack copie = pile.copy();
        if (index < FIN_FONDERIE) {
            // De la fonderie vers l'inventaire du joueur
            if (!moveItemStackTo(pile, FIN_FONDERIE, FIN_INVENTAIRE, true)) {
                return ItemStack.EMPTY;
            }
            slot.onQuickCraft(pile, copie);
        } else {
            // De l'inventaire vers la fonderie : le combustible en bas, les ingrédients en haut
            boolean place = false;
            if (RecettesFonderie.dureeCombustible(pile) > 0) {
                place = moveItemStackTo(pile, EntiteFonderie.COMBUSTIBLE, EntiteFonderie.COMBUSTIBLE + 1, false);
            }
            if (!place && RecettesFonderie.estIngredient(pile)) {
                place = moveItemStackTo(pile, EntiteFonderie.INGREDIENT_A, EntiteFonderie.INGREDIENT_B + 1, false);
            }
            if (!place) {
                // sinon, échange entre l'inventaire principal et la barre d'action
                int debutBarre = FIN_INVENTAIRE - 9;
                if (index < debutBarre) {
                    place = moveItemStackTo(pile, debutBarre, FIN_INVENTAIRE, false);
                } else {
                    place = moveItemStackTo(pile, FIN_FONDERIE, debutBarre, false);
                }
            }
            if (!place) {
                return ItemStack.EMPTY;
            }
        }
        if (pile.isEmpty()) {
            slot.setByPlayer(ItemStack.EMPTY);
        } else {
            slot.setChanged();
        }
        if (pile.getCount() == copie.getCount()) {
            return ItemStack.EMPTY;
        }
        slot.onTake(joueur, pile);
        return copie;
    }

    @Override
    public boolean stillValid(Player joueur) {
        return fonderie.stillValid(joueur);
    }

    /** Avancement de la fonte, de 0 à {@code largeur}. */
    public int progression(int largeur) {
        int p = donnees.get(0);
        int total = donnees.get(1);
        return total <= 0 || p <= 0 ? 0 : p * largeur / total;
    }

    /** Chaleur restante, de 0 à {@code hauteur}. */
    public int chaleur(int hauteur) {
        int c = donnees.get(2);
        int total = donnees.get(3);
        return total <= 0 || c <= 0 ? 0 : Math.max(1, c * hauteur / total);
    }

    public boolean chauffe() {
        return donnees.get(2) > 0;
    }
}
