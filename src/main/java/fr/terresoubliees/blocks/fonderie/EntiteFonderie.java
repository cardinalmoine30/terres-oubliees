package fr.terresoubliees.blocks.fonderie;

import fr.terresoubliees.blocks.ModEntitesBloc;
import fr.terresoubliees.production.RecettesFonderie;
import fr.terresoubliees.production.RecettesFonderie.Recette;
import net.minecraft.core.BlockPos;
import net.minecraft.core.NonNullList;
import net.minecraft.network.chat.Component;
import net.minecraft.world.Container;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.MenuProvider;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/**
 * Cœur de la fonderie : 4 emplacements (deux ingrédients, combustible, résultat), la chaleur et la progression.
 * <p>C'est un {@link Container} : les entonnoirs peuvent la remplir et la vider, son contenu tombe au sol quand on
 * la casse, et (phase 3) un habitant fondeur pourra la faire tourner avec les mêmes règles que le joueur.
 */
public class EntiteFonderie extends BlockEntity implements Container, MenuProvider {
    public static final int INGREDIENT_A = 0;
    public static final int INGREDIENT_B = 1;
    public static final int COMBUSTIBLE = 2;
    public static final int RESULTAT = 3;
    public static final int TAILLE = 4;

    /** Données envoyées à l'écran : progression, durée de la recette, chaleur restante, chaleur totale. */
    public static final int DONNEES = 4;

    private NonNullList<ItemStack> objets = NonNullList.withSize(TAILLE, ItemStack.EMPTY);
    private int progression;
    private int dureeRecette;
    private int chaleur;
    private int chaleurTotale;

    private final ContainerData donnees = new ContainerData() {
        @Override
        public int get(int i) {
            return switch (i) {
                case 0 -> progression;
                case 1 -> dureeRecette;
                case 2 -> chaleur;
                case 3 -> chaleurTotale;
                default -> 0;
            };
        }

        @Override
        public void set(int i, int valeur) {
            switch (i) {
                case 0 -> progression = valeur;
                case 1 -> dureeRecette = valeur;
                case 2 -> chaleur = valeur;
                case 3 -> chaleurTotale = valeur;
                default -> { }
            }
        }

        @Override
        public int getCount() {
            return DONNEES;
        }
    };

    public EntiteFonderie(BlockPos pos, BlockState etat) {
        super(ModEntitesBloc.FONDERIE.get(), pos, etat);
    }

    // ------------------------------------------------------------------ fonctionnement

    /** Appelé à chaque tick côté serveur. */
    public static void tickServeur(Level niveau, BlockPos pos, BlockState etat, EntiteFonderie f) {
        boolean chauffaitAvant = f.chaleur > 0;
        boolean modifie = false;
        if (f.chaleur > 0) {
            f.chaleur--;
        }
        Recette recette = RecettesFonderie.trouver(f.objets.get(INGREDIENT_A), f.objets.get(INGREDIENT_B));
        boolean possible = recette != null && f.sortieAccepte(recette.nouveauResultat());

        // Rallumer le feu seulement s'il y a quelque chose à fondre : on ne gaspille pas le charbon.
        if (f.chaleur == 0 && possible) {
            int duree = RecettesFonderie.dureeCombustible(f.objets.get(COMBUSTIBLE));
            if (duree > 0) {
                f.chaleur = duree;
                f.chaleurTotale = duree;
                f.objets.get(COMBUSTIBLE).shrink(1);
                modifie = true;
            }
        }

        if (f.chaleur > 0 && possible) {
            f.dureeRecette = recette.duree();
            f.progression++;
            if (f.progression >= recette.duree()) {
                f.produire(recette);
                f.progression = 0;
            }
            modifie = true;
        } else if (f.progression > 0) {
            // Sans chaleur ou sans ingrédients, le métal refroidit : la progression redescend.
            f.progression = Math.max(0, f.progression - 2);
            modifie = true;
        }

        if (chauffaitAvant != f.chaleur > 0) {
            niveau.setBlock(pos, etat.setValue(BlocFonderie.LIT, f.chaleur > 0), 3);
            modifie = true;
        }
        if (modifie) {
            f.setChanged();
        }
    }

    private boolean sortieAccepte(ItemStack resultat) {
        ItemStack sortie = objets.get(RESULTAT);
        if (sortie.isEmpty()) {
            return true;
        }
        return ItemStack.isSameItemSameComponents(sortie, resultat)
                && sortie.getCount() + resultat.getCount() <= sortie.getMaxStackSize();
    }

    private void produire(Recette r) {
        ItemStack a = objets.get(INGREDIENT_A);
        ItemStack b = objets.get(INGREDIENT_B);
        if (r.a().satisfait(a) && r.b().satisfait(b)) {
            a.shrink(r.a().quantite());
            b.shrink(r.b().quantite());
        } else {
            a.shrink(r.b().quantite());
            b.shrink(r.a().quantite());
        }
        ItemStack sortie = objets.get(RESULTAT);
        if (sortie.isEmpty()) {
            objets.set(RESULTAT, r.nouveauResultat());
        } else {
            sortie.grow(r.quantite());
        }
    }

    // ------------------------------------------------------------------ sauvegarde

    @Override
    protected void loadAdditional(ValueInput entree) {
        super.loadAdditional(entree);
        objets = NonNullList.withSize(TAILLE, ItemStack.EMPTY);
        ContainerHelper.loadAllItems(entree, objets);
        progression = entree.getIntOr("progression", 0);
        dureeRecette = entree.getIntOr("duree_recette", 0);
        chaleur = entree.getIntOr("chaleur", 0);
        chaleurTotale = entree.getIntOr("chaleur_totale", 0);
    }

    @Override
    protected void saveAdditional(ValueOutput sortie) {
        super.saveAdditional(sortie);
        ContainerHelper.saveAllItems(sortie, objets);
        sortie.putInt("progression", progression);
        sortie.putInt("duree_recette", dureeRecette);
        sortie.putInt("chaleur", chaleur);
        sortie.putInt("chaleur_totale", chaleurTotale);
    }

    // ------------------------------------------------------------------ menu

    @Override
    public Component getDisplayName() {
        return Component.translatable("block.terresoubliees.fonderie");
    }

    @Override
    public AbstractContainerMenu createMenu(int id, Inventory inventaire, Player joueur) {
        return new MenuFonderie(id, inventaire, this, donnees);
    }

    // ------------------------------------------------------------------ Container

    @Override
    public int getContainerSize() {
        return TAILLE;
    }

    @Override
    public boolean isEmpty() {
        return objets.stream().allMatch(ItemStack::isEmpty);
    }

    @Override
    public ItemStack getItem(int i) {
        return objets.get(i);
    }

    @Override
    public ItemStack removeItem(int i, int quantite) {
        ItemStack retire = ContainerHelper.removeItem(objets, i, quantite);
        if (!retire.isEmpty()) {
            setChanged();
        }
        return retire;
    }

    @Override
    public ItemStack removeItemNoUpdate(int i) {
        return ContainerHelper.takeItem(objets, i);
    }

    @Override
    public void setItem(int i, ItemStack pile) {
        objets.set(i, pile);
        pile.limitSize(getMaxStackSize(pile));
        setChanged();
    }

    @Override
    public boolean canPlaceItem(int i, ItemStack pile) {
        return switch (i) {
            case COMBUSTIBLE -> RecettesFonderie.dureeCombustible(pile) > 0;
            case RESULTAT -> false;
            default -> RecettesFonderie.estIngredient(pile);
        };
    }

    @Override
    public boolean stillValid(Player joueur) {
        return Container.stillValidBlockEntity(this, joueur);
    }

    @Override
    public void clearContent() {
        objets.clear();
    }
}
