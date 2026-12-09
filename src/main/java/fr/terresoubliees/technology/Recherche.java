package fr.terresoubliees.technology;

import java.util.List;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/**
 * Arbre de recherches du village (GDD, section 13) : six branches, seize recherches. Une recherche se lance depuis
 * le conseil du village (clic droit sur la pierre de fondation) ; son coût est pris dans le stockage du village,
 * puis elle avance seule, seconde après seconde, tant que le village est chargé.
 * <p>L'ordre des constantes sert d'identifiant dans l'écran du conseil : on n'en retire jamais, on ajoute à la fin.
 * L'identifiant texte ({@link #id()}) est celui des sauvegardes.
 */
public enum Recherche {
    // Administration
    RECENSEMENT("recensement", Branche.ADMINISTRATION, 0, 60, 1, Items.PAPER, List.of(), c("minecraft:paper", 8), c("minecraft:bread", 4)),
    ORGANISATION("organisation", Branche.ADMINISTRATION, 1, 120, 1, Items.WRITABLE_BOOK, List.of("recensement"),
            c("minecraft:paper", 16), c("minecraft:emerald", 2)),
    GESTION("gestion", Branche.ADMINISTRATION, 2, 240, 3, Items.BOOK, List.of("organisation"),
            c("minecraft:book", 4), c("minecraft:emerald", 8)),
    // Agriculture
    ROTATION("rotation", Branche.AGRICULTURE, 0, 90, 1, Items.WHEAT, List.of(), c("minecraft:wheat", 32), c("minecraft:wheat_seeds", 16)),
    CONSERVATION("conservation", Branche.AGRICULTURE, 1, 150, 2, Items.BARREL, List.of("rotation"),
            c("minecraft:bread", 16), c("terresoubliees:lingot_etain", 4)),
    // Industrie
    EXTRACTION("extraction", Branche.INDUSTRIE, 0, 120, 1, Items.IRON_PICKAXE, List.of(),
            c("minecraft:cobblestone", 32), c("minecraft:iron_ingot", 4)),
    METALLURGIE("metallurgie", Branche.INDUSTRIE, 1, 150, 1, Items.IRON_INGOT, List.of(),
            c("minecraft:iron_ingot", 8), c("#minecraft:coals", 16)),
    FORGE_SPECIALISEE("forge_specialisee", Branche.INDUSTRIE, 2, 240, 2, Items.CHAINMAIL_CHESTPLATE, List.of("metallurgie"),
            c("minecraft:iron_ingot", 16), c("terresoubliees:lingot_bronze", 4)),
    // Défense
    PALISSADES("palissades", Branche.DEFENSE, 0, 90, 1, Items.SPRUCE_FENCE, List.of(), c("#minecraft:planks", 32), c("minecraft:stick", 16)),
    ENTRAINEMENT("entrainement", Branche.DEFENSE, 1, 150, 2, Items.IRON_SWORD, List.of("palissades"),
            c("minecraft:iron_ingot", 8), c("minecraft:bread", 8)),
    TOURS("tours", Branche.DEFENSE, 2, 180, 2, Items.STONE_BRICKS, List.of("palissades"),
            c("minecraft:stone_bricks", 32), c("minecraft:iron_ingot", 8)),
    // Société
    LOGEMENTS("logements", Branche.SOCIETE, 0, 120, 1, Items.OAK_DOOR, List.of("recensement"),
            c("#minecraft:planks", 32), c("minecraft:glass", 8)),
    MEDECINE("medecine", Branche.SOCIETE, 1, 150, 2, Items.GLISTERING_MELON_SLICE, List.of("logements"),
            c("minecraft:apple", 8), c("minecraft:paper", 4)),
    MORAL("moral", Branche.SOCIETE, 2, 180, 2, Items.CAKE, List.of("medecine"), c("minecraft:bread", 16), c("minecraft:emerald", 4)),
    // Économie
    MARCHES("marches", Branche.ECONOMIE, 0, 90, 1, Items.EMERALD, List.of(), c("minecraft:emerald", 8)),
    COMPTOIRS("comptoirs", Branche.ECONOMIE, 1, 180, 2, Items.CHEST, List.of("marches", "recensement"),
            c("minecraft:emerald", 16), c("minecraft:iron_ingot", 8));

    /** Branches de l'arbre, dans l'ordre des colonnes de l'écran. */
    public enum Branche {
        AGRICULTURE("agriculture"), INDUSTRIE("industrie"), DEFENSE("defense"), SOCIETE("societe"), ECONOMIE("economie"),
        ADMINISTRATION("administration");

        private final String id;

        Branche(String id) {
            this.id = id;
        }

        public Component nom() {
            return Component.translatable("branche.terresoubliees." + id);
        }
    }

    /** Coût : un objet (« minecraft:paper ») ou un tag (« #minecraft:planks ») et une quantité. */
    public record Cout(String id, int nombre) {
        public boolean accepte(ItemStack pile) {
            if (id.startsWith("#")) {
                return pile.is(TagKey.create(Registries.ITEM, identifiant(id.substring(1))));
            }
            return pile.is(objet());
        }

        public Item objet() {
            if (id.startsWith("#")) {
                return switch (id) {
                    case "#minecraft:planks" -> Items.OAK_PLANKS;
                    case "#minecraft:coals" -> Items.COAL;
                    default -> Items.BARRIER;
                };
            }
            return BuiltInRegistries.ITEM.getOptional(identifiant(id)).orElse(Items.BARRIER);
        }

        public Component nom() {
            if (id.equals("#minecraft:planks")) {
                return Component.translatable("recherche.terresoubliees.planches");
            }
            if (id.equals("#minecraft:coals")) {
                return Component.translatable("recherche.terresoubliees.charbon");
            }
            return new ItemStack(objet()).getHoverName();
        }

        private static Identifier identifiant(String texte) {
            int i = texte.indexOf(':');
            return Identifier.fromNamespaceAndPath(texte.substring(0, i), texte.substring(i + 1));
        }
    }

    private final String id;
    private final Branche branche;
    private final int ligne;
    private final int duree;
    private final int niveauVillage;
    private final Item icone;
    private final List<String> prerequis;
    private final List<Cout> couts;

    Recherche(String id, Branche branche, int ligne, int duree, int niveauVillage, Item icone, List<String> prerequis, Cout... couts) {
        this.id = id;
        this.branche = branche;
        this.ligne = ligne;
        this.duree = duree;
        this.niveauVillage = niveauVillage;
        this.icone = icone;
        this.prerequis = prerequis;
        this.couts = List.of(couts);
    }

    private static Cout c(String id, int n) {
        return new Cout(id, n);
    }

    /** Identifiant stable, utilisé dans les sauvegardes : ne jamais le renommer. */
    public String id() {
        return id;
    }

    public Branche branche() {
        return branche;
    }

    /** Rang dans la branche (0 = première recherche), pour la disposition de l'écran. */
    public int ligne() {
        return ligne;
    }

    /** Durée en secondes. */
    public int duree() {
        return duree;
    }

    /** Niveau de village nécessaire pour la lancer. */
    public int niveauVillage() {
        return niveauVillage;
    }

    public ItemStack icone() {
        return new ItemStack(icone);
    }

    public List<String> prerequis() {
        return prerequis;
    }

    public List<Cout> couts() {
        return couts;
    }

    public Component nom() {
        return Component.translatable("recherche.terresoubliees." + id);
    }

    public Component description() {
        return Component.translatable("recherche.terresoubliees." + id + ".effet");
    }

    public static Recherche depuis(String id) {
        for (Recherche r : values()) {
            if (r.id.equals(id)) {
                return r;
            }
        }
        return null;
    }
}
