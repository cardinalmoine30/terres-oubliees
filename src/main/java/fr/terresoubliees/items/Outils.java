package fr.terresoubliees.items;

import fr.terresoubliees.core.TerresOubliees;
import fr.terresoubliees.resources.Metal;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ToolMaterial;
import net.neoforged.neoforge.registries.DeferredItem;

/**
 * Outils du mod : pour chaque matériau, une pioche, une hache, une pelle et une houe.
 * <p>Depuis la 26.x, Minecraft n'a plus de classes AxeItem / ShovelItem / HoeItem : un outil est un objet simple
 * configuré par {@code Item.Properties.pickaxe/axe/shovel/hoe}, exactement comme les outils de Minecraft.
 * L'écorçage, les chemins et le labour passent par les capacités d'outil de NeoForge (ItemAbilities) et
 * l'enchantement par les tags {@code minecraft:pickaxes}, {@code axes}… remplis par {@code outils/generer_ressources.py}.
 *
 * <p>Repères de Minecraft : fer = 250 utilisations, vitesse 6, +2 dégâts, enchantabilité 14 ;
 * diamant = 1561, 8, +3, 10.
 */
public final class Outils {

    /**
     * Un matériau d'outil du mod.
     *
     * @param metal     métal dont le lingot fabrique et répare l'outil
     * @param materiau  caractéristiques Minecraft (niveau de minage, durabilité, vitesse, dégâts, enchantabilité)
     */
    public record MateriauOutil(Metal metal, ToolMaterial materiau) {}

    /**
     * Bronze : mine comme le fer (diamant compris), un peu moins solide et rapide, mais plus facile à enchanter.
     * Il arrive tôt car le cuivre et l'étain sont communs.
     */
    public static final MateriauOutil BRONZE = new MateriauOutil(Metal.BRONZE,
            new ToolMaterial(BlockTags.INCORRECT_FOR_IRON_TOOL, 220, 5.5F, 1.5F, 18, reparation(Metal.BRONZE)));

    /**
     * Acier : forgé uniquement à la fonderie. Mine comme le fer, mais nettement plus solide et plus rapide :
     * le meilleur outillage avant le diamant.
     */
    public static final MateriauOutil ACIER = new MateriauOutil(Metal.ACIER,
            new ToolMaterial(BlockTags.INCORRECT_FOR_IRON_TOOL, 650, 7.0F, 2.5F, 12, reparation(Metal.ACIER)));

    public static final MateriauOutil[] TOUS = {BRONZE, ACIER};

    private static final List<DeferredItem<Item>> OBJETS = new ArrayList<>();

    private Outils() {}

    /** Tag des objets qui réparent les outils de ce métal à l'enclume (terresoubliees:materiaux_outils_X). */
    static TagKey<Item> reparation(Metal metal) {
        return TagKey.create(Registries.ITEM, Identifier.fromNamespaceAndPath(TerresOubliees.MODID,
                "materiaux_outils_" + metal.nom()));
    }

    /** Appelé pendant l'initialisation de {@link ModObjets}. */
    static void enregistrer() {
        for (MateriauOutil m : TOUS) {
            String n = m.metal().nom();
            ToolMaterial t = m.materiau();
            OBJETS.add(ModObjets.OBJETS.registerItem("pioche_" + n, Item::new, p -> p.pickaxe(t, 1.0F, -2.8F)));
            OBJETS.add(ModObjets.OBJETS.registerItem("hache_" + n, Item::new, p -> p.axe(t, 6.0F, -3.1F)));
            OBJETS.add(ModObjets.OBJETS.registerItem("pelle_" + n, Item::new, p -> p.shovel(t, 1.5F, -3.0F)));
            OBJETS.add(ModObjets.OBJETS.registerItem("houe_" + n, Item::new, p -> p.hoe(t, -1.5F, -1.0F)));
        }
    }

    /** Tous les outils, dans l'ordre d'affichage. */
    public static List<DeferredItem<Item>> tous() {
        return Collections.unmodifiableList(OBJETS);
    }
}
