package fr.terresoubliees.world;

import com.mojang.serialization.MapCodec;
import fr.terresoubliees.core.TerresOubliees;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.levelgen.DensityFunction;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * Génération du monde d'Eldoria. Le type de monde, les biomes et le relief sont des fichiers de données
 * (src/main/resources/data/terresoubliees/worldgen, produits par outils/generer_monde.py) ;
 * ici ne vivent que les fonctions de densité qui n'existent pas dans Minecraft.
 */
public final class ModMonde {
    public static final DeferredRegister<MapCodec<? extends DensityFunction>> FONCTIONS =
            DeferredRegister.create(Registries.DENSITY_FUNCTION_TYPE, TerresOubliees.MODID);

    static {
        FONCTIONS.register("forme_ile", () -> FormeIle.CODEC_MAP);
        FONCTIONS.register("gradient_nord_sud", () -> GradientNordSud.CODEC_MAP);
    }

    private ModMonde() {}

    public static void enregistrer(IEventBus busMod) {
        FONCTIONS.register(busMod);
    }
}
