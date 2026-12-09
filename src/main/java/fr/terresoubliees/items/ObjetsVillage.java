package fr.terresoubliees.items;

import fr.terresoubliees.entities.ModCreatures;
import fr.terresoubliees.village.ObjetPlan;
import fr.terresoubliees.village.Plan;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.SpawnEggItem;
import net.neoforged.neoforge.registries.DeferredItem;

/** Objets du village et de la nature : plans de construction, œufs des créatures, fourrure, défense, venaison. */
public final class ObjetsVillage {
    private static final List<DeferredItem<? extends Item>> TOUS = new ArrayList<>();
    /** Outils des métiers d'atelier : on les tend à un habitant pour lui donner le métier. */
    public static DeferredItem<Item> PELLE_A_PAIN;
    public static DeferredItem<Item> SCIE;
    public static DeferredItem<Item> BALANCE;
    public static DeferredItem<Item> MARTEAU;
    /** 0.3 « Aventure » : parchemin de rumeur (vers la crypte) et arme du Roi Revenant. */
    public static DeferredItem<ParcheminRumeur> PARCHEMIN_RUMEUR;
    public static DeferredItem<Item> LAME_DU_ROI;

    private ObjetsVillage() {}

    static void enregistrer() {
        for (String plan : Plan.TOUS) {
            TOUS.add(ModObjets.OBJETS.registerItem("plan_" + plan, p -> new ObjetPlan(plan, p.stacksTo(16))));
        }
        TOUS.add(ModObjets.OBJETS.registerItem("oeuf_loup_des_neiges",
                p -> new SpawnEggItem(p.spawnEgg(ModCreatures.LOUP_DES_NEIGES.get()))));
        TOUS.add(ModObjets.OBJETS.registerItem("oeuf_sanglier", p -> new SpawnEggItem(p.spawnEgg(ModCreatures.SANGLIER.get()))));
        TOUS.add(ModObjets.OBJETS.registerItem("oeuf_pillard", p -> new SpawnEggItem(p.spawnEgg(ModCreatures.PILLARD.get()))));
        TOUS.add(ModObjets.OBJETS.registerItem("oeuf_pillard_archer", p -> new SpawnEggItem(p.spawnEgg(ModCreatures.PILLARD_ARCHER.get()))));
        TOUS.add(ModObjets.OBJETS.registerItem("oeuf_revenant", p -> new SpawnEggItem(p.spawnEgg(ModCreatures.REVENANT.get()))));
        TOUS.add(ModObjets.OBJETS.registerItem("oeuf_roi_revenant", p -> new SpawnEggItem(p.spawnEgg(ModCreatures.ROI_REVENANT.get()))));
        TOUS.add(ModObjets.OBJETS.registerItem("oeuf_cerf", p -> new SpawnEggItem(p.spawnEgg(ModCreatures.CERF.get()))));
        PELLE_A_PAIN = ModObjets.OBJETS.registerSimpleItem("pelle_a_pain", p -> p.stacksTo(1));
        SCIE = ModObjets.OBJETS.registerSimpleItem("scie", p -> p.stacksTo(1));
        BALANCE = ModObjets.OBJETS.registerSimpleItem("balance", p -> p.stacksTo(1));
        MARTEAU = ModObjets.OBJETS.registerSimpleItem("marteau", p -> p.stacksTo(1));
        TOUS.add(PELLE_A_PAIN);
        TOUS.add(SCIE);
        TOUS.add(BALANCE);
        TOUS.add(MARTEAU);
        PARCHEMIN_RUMEUR = ModObjets.OBJETS.registerItem("parchemin_rumeur", ParcheminRumeur::new, p -> p.stacksTo(16));
        LAME_DU_ROI = ModObjets.OBJETS.registerItem("lame_du_roi", Item::new,
                p -> p.sword(net.minecraft.world.item.ToolMaterial.NETHERITE, 5.0F, -2.6F)
                        .rarity(net.minecraft.world.item.Rarity.EPIC).fireResistant());
        TOUS.add(PARCHEMIN_RUMEUR);
        TOUS.add(LAME_DU_ROI);
        TOUS.add(ModObjets.OBJETS.registerSimpleItem("fourrure_de_loup"));
        TOUS.add(ModObjets.OBJETS.registerSimpleItem("defense_de_sanglier"));
        TOUS.add(ModObjets.OBJETS.registerSimpleItem("venaison_crue",
                p -> p.food(new FoodProperties(3, 1.8F, false))));
        TOUS.add(ModObjets.OBJETS.registerSimpleItem("venaison_cuite",
                p -> p.food(new FoodProperties(8, 12.8F, false))));
    }

    public static List<DeferredItem<? extends Item>> tous() {
        return Collections.unmodifiableList(TOUS);
    }
}
