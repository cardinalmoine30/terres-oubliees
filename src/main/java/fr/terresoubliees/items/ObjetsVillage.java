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

    private ObjetsVillage() {}

    static void enregistrer() {
        for (String plan : Plan.TOUS) {
            TOUS.add(ModObjets.OBJETS.registerItem("plan_" + plan, p -> new ObjetPlan(plan, p.stacksTo(16))));
        }
        TOUS.add(ModObjets.OBJETS.registerItem("oeuf_loup_des_neiges",
                p -> new SpawnEggItem(p.spawnEgg(ModCreatures.LOUP_DES_NEIGES.get()))));
        TOUS.add(ModObjets.OBJETS.registerItem("oeuf_sanglier", p -> new SpawnEggItem(p.spawnEgg(ModCreatures.SANGLIER.get()))));
        TOUS.add(ModObjets.OBJETS.registerItem("oeuf_cerf", p -> new SpawnEggItem(p.spawnEgg(ModCreatures.CERF.get()))));
        PELLE_A_PAIN = ModObjets.OBJETS.registerSimpleItem("pelle_a_pain", p -> p.stacksTo(1));
        SCIE = ModObjets.OBJETS.registerSimpleItem("scie", p -> p.stacksTo(1));
        BALANCE = ModObjets.OBJETS.registerSimpleItem("balance", p -> p.stacksTo(1));
        TOUS.add(PELLE_A_PAIN);
        TOUS.add(SCIE);
        TOUS.add(BALANCE);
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
