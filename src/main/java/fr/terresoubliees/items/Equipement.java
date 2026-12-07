package fr.terresoubliees.items;

import fr.terresoubliees.core.TerresOubliees;
import fr.terresoubliees.resources.Metal;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ToolMaterial;
import net.minecraft.world.item.equipment.ArmorMaterial;
import net.minecraft.world.item.equipment.ArmorType;
import net.minecraft.world.item.equipment.EquipmentAssets;
import net.neoforged.neoforge.registries.DeferredItem;

/**
 * Premier équipement de combat (phase 1) : quatre armes et une armure complète par métal.
 * <ul>
 *   <li>Épée courte : rapide, peu de dégâts — l'arme du voyageur.</li>
 *   <li>Épée longue : l'équilibre, un peu plus forte et plus lente qu'une épée de Minecraft.</li>
 *   <li>Masse : lente et lourde.</li>
 *   <li>Lance : charge et allonge, avec le système de lance de Minecraft 26.x.</li>
 * </ul>
 * Les autres armes du GDD (hallebarde, marteau de guerre, arbalète, arc long…) viendront en phase 5.
 *
 * <p>Repères de Minecraft : épée = +3 dégâts, −2,4 vitesse ; armure de fer = 2/5/6/2, durabilité ×15,
 * diamant = 3/6/8/3, ×33, robustesse 2.
 */
public final class Equipement {

    /** Réglages d'un métal pour les armes et l'armure. */
    public record MateriauEquipement(Metal metal, ToolMaterial outil, float[] lance, ArmorMaterial armure) {}

    private static ResourceKey<net.minecraft.world.item.equipment.EquipmentAsset> apparence(String nom) {
        return ResourceKey.create(EquipmentAssets.ROOT_ID, Identifier.fromNamespaceAndPath(TerresOubliees.MODID, nom));
    }

    /** Bronze : un peu moins protecteur que le fer (14 points contre 15) mais plus facile à enchanter. */
    public static final MateriauEquipement BRONZE = new MateriauEquipement(Metal.BRONZE, Outils.BRONZE.materiau(),
            // entre la lance de cuivre et la lance de fer
            new float[] {0.9F, 0.88F, 0.62F, 3.25F, 11.5F, 7.5F, 5.1F, 11.9F, 4.6F},
            new ArmorMaterial(14, Map.of(ArmorType.BOOTS, 2, ArmorType.LEGGINGS, 4, ArmorType.CHESTPLATE, 6,
                    ArmorType.HELMET, 2, ArmorType.BODY, 5), 18, SoundEvents.ARMOR_EQUIP_IRON, 0.0F, 0.0F,
                    Outils.reparation(Metal.BRONZE), apparence("bronze")));

    /** Acier : 18 points de protection et un peu de robustesse, entre le fer et le diamant. */
    public static final MateriauEquipement ACIER = new MateriauEquipement(Metal.ACIER, Outils.ACIER.materiau(),
            // entre la lance de fer et la lance de diamant
            new float[] {1.0F, 1.0F, 0.55F, 2.75F, 10.5F, 6.6F, 5.1F, 10.6F, 4.6F},
            new ArmorMaterial(25, Map.of(ArmorType.BOOTS, 2, ArmorType.LEGGINGS, 6, ArmorType.CHESTPLATE, 7,
                    ArmorType.HELMET, 3, ArmorType.BODY, 8), 10, SoundEvents.ARMOR_EQUIP_IRON, 1.0F, 0.0F,
                    Outils.reparation(Metal.ACIER), apparence("acier")));

    public static final MateriauEquipement[] TOUS = {BRONZE, ACIER};

    private static final List<DeferredItem<Item>> ARMES = new ArrayList<>();
    private static final List<DeferredItem<Item>> ARMURES = new ArrayList<>();

    private Equipement() {}

    /** Appelé pendant l'initialisation de {@link ModObjets}. */
    static void enregistrer() {
        for (MateriauEquipement m : TOUS) {
            String n = m.metal().nom();
            ToolMaterial t = m.outil();
            float[] l = m.lance();
            ARMES.add(ModObjets.OBJETS.registerItem("epee_courte_" + n, Item::new, p -> p.sword(t, 2.0F, -2.0F)));
            ARMES.add(ModObjets.OBJETS.registerItem("epee_longue_" + n, Item::new, p -> p.sword(t, 4.0F, -2.7F)));
            ARMES.add(ModObjets.OBJETS.registerItem("masse_" + n, Item::new, p -> p.sword(t, 6.0F, -3.2F)));
            ARMES.add(ModObjets.OBJETS.registerItem("lance_" + n, Item::new,
                    p -> p.spear(t, l[0], l[1], l[2], l[3], l[4], l[5], l[6], l[7], l[8])));

            ArmorMaterial a = m.armure();
            ARMURES.add(ModObjets.OBJETS.registerItem("casque_" + n, Item::new, p -> p.humanoidArmor(a, ArmorType.HELMET)));
            ARMURES.add(ModObjets.OBJETS.registerItem("plastron_" + n, Item::new, p -> p.humanoidArmor(a, ArmorType.CHESTPLATE)));
            ARMURES.add(ModObjets.OBJETS.registerItem("jambieres_" + n, Item::new, p -> p.humanoidArmor(a, ArmorType.LEGGINGS)));
            ARMURES.add(ModObjets.OBJETS.registerItem("bottes_" + n, Item::new, p -> p.humanoidArmor(a, ArmorType.BOOTS)));
        }
    }

    public static List<DeferredItem<Item>> armes() {
        return Collections.unmodifiableList(ARMES);
    }

    public static List<DeferredItem<Item>> armures() {
        return Collections.unmodifiableList(ARMURES);
    }
}
