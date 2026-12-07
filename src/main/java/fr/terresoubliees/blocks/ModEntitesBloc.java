package fr.terresoubliees.blocks;

import fr.terresoubliees.blocks.fonderie.EntiteFonderie;
import fr.terresoubliees.core.TerresOubliees;
import fr.terresoubliees.village.EntiteFondation;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/** Types d'entités de bloc (les blocs qui gardent un inventaire ou un état : ateliers, puis bâtiments du village). */
public final class ModEntitesBloc {
    public static final DeferredRegister<BlockEntityType<?>> TYPES =
            DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, TerresOubliees.MODID);

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<EntiteFonderie>> FONDERIE =
            TYPES.register("fonderie", () -> new BlockEntityType<>(EntiteFonderie::new, ModBlocs.FONDERIE.get()));

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<EntiteFondation>> FONDATION =
            TYPES.register("pierre_de_fondation", () -> new BlockEntityType<>(EntiteFondation::new, ModBlocs.PIERRE_DE_FONDATION.get()));

    private ModEntitesBloc() {}

    public static void enregistrer(IEventBus busMod) {
        TYPES.register(busMod);
    }
}
