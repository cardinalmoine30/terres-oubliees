package fr.terresoubliees.production;

import fr.terresoubliees.items.ModObjets;
import java.util.List;
import java.util.function.Predicate;
import java.util.function.Supplier;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/**
 * Alliages de la fonderie. Chaque recette prend deux ingrédients (dans n'importe quel ordre),
 * du combustible, et un temps de chauffe.
 * <p>Les recettes sont déclarées en Java pour la phase 1 ; elles deviendront des fichiers de données
 * quand les chaînes de production de la phase 3 auront besoin de plus de souplesse.
 */
public final class RecettesFonderie {

    /** Un ingrédient : ce qu'il accepte, en quelle quantité, et son nom pour l'interface. */
    public record Composant(Predicate<ItemStack> accepte, int quantite, Supplier<ItemStack> exemple) {
        public boolean satisfait(ItemStack pile) {
            return !pile.isEmpty() && accepte.test(pile) && pile.getCount() >= quantite;
        }
    }

    /**
     * Une recette d'alliage.
     *
     * @param duree temps de fonte en ticks (20 ticks = 1 seconde)
     */
    public record Recette(String id, Composant a, Composant b, Supplier<Item> resultat, int quantite, int duree) {
        public ItemStack nouveauResultat() {
            return new ItemStack(resultat.get(), quantite);
        }
    }

    private static Composant objet(Supplier<Item> objet, int quantite) {
        return new Composant(pile -> pile.is(objet.get()), quantite, () -> new ItemStack(objet.get(), quantite));
    }

    /** 3 cuivre + 1 étain = 4 bronze (le mélange à la main n'en donne que 2). */
    public static final Recette BRONZE = new Recette("bronze",
            objet(() -> Items.COPPER_INGOT, 3), objet(() -> ModObjets.lingot("etain"), 1),
            () -> ModObjets.lingot("bronze"), 4, 200);

    /** 1 fer + 1 charbon (ou charbon de bois) = 1 acier. Seule façon d'obtenir de l'acier. */
    public static final Recette ACIER = new Recette("acier",
            objet(() -> Items.IRON_INGOT, 1),
            new Composant(pile -> pile.is(ItemTags.COALS), 1, () -> new ItemStack(Items.COAL)),
            () -> ModObjets.lingot("acier"), 1, 400);

    public static final List<Recette> TOUTES = List.of(BRONZE, ACIER);

    private RecettesFonderie() {}

    /** Recette correspondant aux deux emplacements d'ingrédients, dans un sens ou dans l'autre ; null sinon. */
    public static Recette trouver(ItemStack premier, ItemStack second) {
        for (Recette r : TOUTES) {
            if (r.a().satisfait(premier) && r.b().satisfait(second)) {
                return r;
            }
            if (r.a().satisfait(second) && r.b().satisfait(premier)) {
                return r;
            }
        }
        return null;
    }

    /** Vrai si la pile peut servir d'ingrédient à au moins une recette. */
    public static boolean estIngredient(ItemStack pile) {
        return TOUTES.stream().anyMatch(r -> r.a().accepte().test(pile) || r.b().accepte().test(pile));
    }

    /** Durée de combustion en ticks : la fonderie ne brûle que du charbon (minerai de houille ou de bois). */
    public static int dureeCombustible(ItemStack pile) {
        if (pile.is(Items.COAL_BLOCK)) {
            return 16000;
        }
        return pile.is(ItemTags.COALS) ? 1600 : 0;
    }
}
