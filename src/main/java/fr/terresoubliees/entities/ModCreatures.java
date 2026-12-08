package fr.terresoubliees.entities;

import fr.terresoubliees.core.TerresOubliees;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.SpawnPlacementTypes;
import net.minecraft.world.entity.animal.Animal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.levelgen.Heightmap;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.event.entity.RegisterSpawnPlacementsEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * Créatures sauvages d'Eldoria (GDD, section 6) : loup des neiges (Marches du Givre), sanglier et cerf
 * (Hautes Terres, Sylve des Anciens). Modèles et animations GeckoLib produits par outils/creatures.py ;
 * apparitions déclarées dans les biomes (outils/generer_contenu.py).
 */
public final class ModCreatures {
    public static final DeferredRegister<EntityType<?>> TYPES = DeferredRegister.create(Registries.ENTITY_TYPE, TerresOubliees.MODID);

    public static final DeferredHolder<EntityType<?>, EntityType<LoupDesNeiges>> LOUP_DES_NEIGES = TYPES.register("loup_des_neiges",
            id -> EntityType.Builder.of(LoupDesNeiges::new, MobCategory.MONSTER).sized(0.9F, 1.1F).clientTrackingRange(10)
                    .build(ResourceKey.create(Registries.ENTITY_TYPE, id)));
    public static final DeferredHolder<EntityType<?>, EntityType<Sanglier>> SANGLIER = TYPES.register("sanglier",
            id -> EntityType.Builder.of(Sanglier::new, MobCategory.CREATURE).sized(0.9F, 1.0F).clientTrackingRange(10)
                    .build(ResourceKey.create(Registries.ENTITY_TYPE, id)));
    public static final DeferredHolder<EntityType<?>, EntityType<Cerf>> CERF = TYPES.register("cerf",
            id -> EntityType.Builder.of(Cerf::new, MobCategory.CREATURE).sized(0.9F, 1.6F).clientTrackingRange(10)
                    .build(ResourceKey.create(Registries.ENTITY_TYPE, id)));

    private ModCreatures() {}

    public static void enregistrer(IEventBus busMod) {
        TYPES.register(busMod);
        busMod.addListener(ModCreatures::attributs);
        busMod.addListener(ModCreatures::apparitions);
    }

    private static void attributs(EntityAttributeCreationEvent e) {
        e.put(LOUP_DES_NEIGES.get(), LoupDesNeiges.attributs().build());
        e.put(SANGLIER.get(), Sanglier.attributs().build());
        e.put(CERF.get(), Cerf.attributs().build());
    }

    private static void apparitions(RegisterSpawnPlacementsEvent e) {
        e.register(LOUP_DES_NEIGES.get(), SpawnPlacementTypes.ON_GROUND, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                Monster::checkAnyLightMonsterSpawnRules, RegisterSpawnPlacementsEvent.Operation.REPLACE);
        e.register(SANGLIER.get(), SpawnPlacementTypes.ON_GROUND, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                Animal::checkAnimalSpawnRules, RegisterSpawnPlacementsEvent.Operation.REPLACE);
        e.register(CERF.get(), SpawnPlacementTypes.ON_GROUND, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                Animal::checkAnimalSpawnRules, RegisterSpawnPlacementsEvent.Operation.REPLACE);
    }
}
