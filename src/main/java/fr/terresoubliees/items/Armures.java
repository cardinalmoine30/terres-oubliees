package fr.terresoubliees.items;

import fr.terresoubliees.core.TerresOubliees;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.equipment.ArmorMaterial;
import net.minecraft.world.item.equipment.ArmorType;
import net.minecraft.world.item.equipment.EquipmentAsset;
import net.minecraft.world.item.equipment.EquipmentAssets;
import net.neoforged.neoforge.registries.DeferredItem;

/**
 * Les 17 sets d'armures en volume (modèles GeckoLib) : deux métaux rares, sept armures régionales,
 * quatre armures avancées et quatre sets spéciaux. Chaque set complet donne un bonus ({@link BonusArmures}).
 * <p>Repères de Minecraft : fer = 2/6/5/2 (×15), diamant = 3/8/6/3 (×33, robustesse 2),
 * netherite = 3/8/6/3 (×37, robustesse 3, recul 0,1).
 * <p>Les noms, recettes, modèles et textures sont produits par {@code outils/armures/} (mêmes identifiants).
 */
public final class Armures {

    /** Réglages d'un set. Protection : casque, plastron, jambières, bottes. */
    public record SetArmure(String id, int durabilite, int casque, int plastron, int jambieres, int bottes,
                            int enchantement, Holder<SoundEvent> son, float robustesse, float recul, Rarity rarete) {

        ArmorMaterial materiau() {
            return new ArmorMaterial(durabilite, Map.of(ArmorType.HELMET, casque, ArmorType.CHESTPLATE, plastron,
                    ArmorType.LEGGINGS, jambieres, ArmorType.BOOTS, bottes, ArmorType.BODY, plastron), enchantement, son,
                    robustesse, recul,
                    TagKey.create(Registries.ITEM, Identifier.fromNamespaceAndPath(TerresOubliees.MODID, "reparation_armure_" + id)),
                    ResourceKey.<EquipmentAsset>create(EquipmentAssets.ROOT_ID, Identifier.fromNamespaceAndPath(TerresOubliees.MODID, id)));
        }
    }

    public static final SetArmure[] SETS = {
            // Métaux rares
            new SetArmure("mithril", 30, 3, 7, 6, 3, 22, SoundEvents.ARMOR_EQUIP_CHAIN, 1.5F, 0.0F, Rarity.RARE),
            new SetArmure("adamantite", 42, 4, 9, 7, 4, 10, SoundEvents.ARMOR_EQUIP_NETHERITE, 3.5F, 0.15F, Rarity.EPIC),
            // Variantes régionales
            new SetArmure("glaciaire", 24, 3, 6, 5, 2, 12, SoundEvents.ARMOR_EQUIP_IRON, 1.0F, 0.0F, Rarity.UNCOMMON),
            new SetArmure("volcanique", 26, 3, 7, 5, 2, 10, SoundEvents.ARMOR_EQUIP_NETHERITE, 1.5F, 0.05F, Rarity.UNCOMMON),
            new SetArmure("forestiere", 20, 2, 6, 5, 2, 16, SoundEvents.ARMOR_EQUIP_LEATHER, 0.5F, 0.0F, Rarity.UNCOMMON),
            new SetArmure("marecageuse", 20, 2, 6, 5, 2, 14, SoundEvents.ARMOR_EQUIP_LEATHER, 0.5F, 0.0F, Rarity.UNCOMMON),
            new SetArmure("desertique", 20, 2, 6, 5, 2, 16, SoundEvents.ARMOR_EQUIP_LEATHER, 0.5F, 0.0F, Rarity.UNCOMMON),
            new SetArmure("cotiere", 24, 3, 6, 5, 2, 14, SoundEvents.ARMOR_EQUIP_CHAIN, 1.0F, 0.0F, Rarity.UNCOMMON),
            new SetArmure("corrompue", 28, 3, 7, 6, 3, 12, SoundEvents.ARMOR_EQUIP_NETHERITE, 2.0F, 0.05F, Rarity.RARE),
            // Armures avancées
            new SetArmure("runique", 34, 3, 8, 6, 3, 25, SoundEvents.ARMOR_EQUIP_DIAMOND, 2.5F, 0.0F, Rarity.RARE),
            new SetArmure("sacree", 34, 3, 8, 6, 3, 22, SoundEvents.ARMOR_EQUIP_GOLD, 2.5F, 0.0F, Rarity.RARE),
            new SetArmure("ancienne", 38, 4, 8, 7, 3, 12, SoundEvents.ARMOR_EQUIP_NETHERITE, 3.0F, 0.1F, Rarity.EPIC),
            new SetArmure("ultime", 48, 4, 9, 8, 4, 15, SoundEvents.ARMOR_EQUIP_NETHERITE, 4.0F, 0.2F, Rarity.EPIC),
            // Sets spéciaux
            new SetArmure("garde_royale", 30, 3, 7, 6, 3, 14, SoundEvents.ARMOR_EQUIP_IRON, 2.0F, 0.05F, Rarity.RARE),
            new SetArmure("explorateur", 18, 2, 5, 4, 2, 15, SoundEvents.ARMOR_EQUIP_LEATHER, 0.0F, 0.0F, Rarity.UNCOMMON),
            new SetArmure("sorcier", 15, 1, 4, 3, 1, 30, SoundEvents.ARMOR_EQUIP_LEATHER, 0.0F, 0.0F, Rarity.RARE),
            new SetArmure("tempete", 30, 3, 7, 6, 3, 14, SoundEvents.ARMOR_EQUIP_CHAIN, 2.0F, 0.0F, Rarity.RARE),
    };

    private static final String[] PIECES = {"casque", "plastron", "jambieres", "bottes"};
    private static final ArmorType[] TYPES = {ArmorType.HELMET, ArmorType.CHESTPLATE, ArmorType.LEGGINGS, ArmorType.BOOTS};

    private static final List<DeferredItem<Item>> TOUTES = new ArrayList<>();
    private static final Map<String, SetArmure> PAR_ID = new LinkedHashMap<>();

    private Armures() {}

    /** Appelé pendant l'initialisation de {@link ModObjets}. */
    static void enregistrer() {
        for (SetArmure s : SETS) {
            PAR_ID.put(s.id(), s);
            ArmorMaterial m = s.materiau();
            for (int i = 0; i < PIECES.length; i++) {
                ArmorType type = TYPES[i];
                TOUTES.add(ModObjets.OBJETS.<Item>registerItem(PIECES[i] + "_" + s.id(), p -> new ArmureGeo(s.id(), p),
                        p -> p.humanoidArmor(m, type).rarity(s.rarete())));
            }
        }
    }

    public static List<DeferredItem<Item>> toutes() {
        return Collections.unmodifiableList(TOUTES);
    }

    public static SetArmure get(String id) {
        return PAR_ID.get(id);
    }
}
