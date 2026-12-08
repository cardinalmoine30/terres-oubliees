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

    private ObjetsVillage() {}

    static void enregistrer() {
        for (String plan : Plan.TOUS) {
            TOUS.add(ModObjets.OBJETS.registerItem("plan_" + plan, p -> new ObjetPlan(plan, p.stacksTo(16))));
        }
        TOUS.add(ModObjets.OBJETS.registerItem("oeuf_loup_des_neiges",
                p -> new SpawnEggItem(p.spawnEgg(ModCreatures.LOUP_DES_NEIGES.get()))));
        TOUS.add(ModObjets.OBJETS.registerItem("oeuf_sanglier", p -> new SpawnEggItem(p.spawnEgg(ModCreatures.SANGLIER.get()))));
        TOUS.add(ModObjets.OBJETS.registerItem("oeuf_cerf", p -> new SpawnEggItem(p.spawnEgg(ModCreatures.CERF.get()))));
        TOUS.add(ModObjets.OBJETS.registerSimpleItem("fourrure_de_loup"));
        TOUS.add(ModObjets.OBJETS.registerSimpleItem("defense_de_sanglier"));
        TOUS.add(ModObjets.OBJETS.registerSimpleItem("venaison_crue",
                p -> p.food(new FoodProperties.Builder().nutrition(3).saturationModifier(0.3F).build())));
        TOUS.add(ModObjets.OBJETS.registerSimpleItem("venaison_cuite",
                p -> p.food(new FoodProperties.Builder().nutrition(8).saturationModifier(0.8F).build())));
    }

    public static List<DeferredItem<? extends Item>> tous() {
        return Collections.unmodifiableList(TOUS);
    }
}
