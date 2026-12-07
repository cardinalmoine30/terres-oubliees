package fr.terresoubliees.citizens;

import fr.terresoubliees.core.TerresOubliees;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/** Types d'entités des habitants. */
public final class ModHabitants {
    public static final DeferredRegister<EntityType<?>> TYPES = DeferredRegister.create(Registries.ENTITY_TYPE, TerresOubliees.MODID);

    public static final DeferredHolder<EntityType<?>, EntityType<Habitant>> HABITANT = TYPES.register("habitant",
            id -> EntityType.Builder.of(Habitant::new, MobCategory.CREATURE)
                    .sized(0.6F, 1.95F)
                    .clientTrackingRange(10)
                    .build(ResourceKey.create(Registries.ENTITY_TYPE, id)));

    private ModHabitants() {}

    public static void enregistrer(IEventBus busMod) {
        TYPES.register(busMod);
        busMod.addListener(ModHabitants::attributs);
    }

    private static void attributs(EntityAttributeCreationEvent evenement) {
        evenement.put(HABITANT.get(), Habitant.attributs().build());
    }
}
