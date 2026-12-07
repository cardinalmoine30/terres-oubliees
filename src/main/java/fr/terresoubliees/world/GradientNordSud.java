package fr.terresoubliees.world;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.util.KeyDispatchDataCodec;
import net.minecraft.world.level.levelgen.DensityFunction;

/**
 * Gradient nord → sud (type {@code terresoubliees:gradient_nord_sud}) : −1 tout au nord, +1 tout au sud.
 * <p>Sert à la température d'Eldoria : glaces au nord (Marches du Givre), terres brûlées au sud
 * (Terres Calcinées), régions tempérées au centre, comme le demande le GDD (section 4).
 *
 * @param demiHauteur distance en blocs entre le centre et l'extrémité nord (ou sud) du gradient
 */
public record GradientNordSud(double demiHauteur) implements DensityFunction.SimpleFunction {
    public static final MapCodec<GradientNordSud> CODEC_MAP = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.doubleRange(16.0, 1.0E6).fieldOf("demi_hauteur").forGetter(GradientNordSud::demiHauteur)
    ).apply(i, GradientNordSud::new));
    public static final KeyDispatchDataCodec<GradientNordSud> CODEC = KeyDispatchDataCodec.of(CODEC_MAP);

    @Override
    public double compute(DensityFunction.FunctionContext contexte) {
        return Math.max(-1.0, Math.min(1.0, contexte.blockZ() / demiHauteur));
    }

    @Override
    public double minValue() {
        return -1.0;
    }

    @Override
    public double maxValue() {
        return 1.0;
    }

    @Override
    public KeyDispatchDataCodec<? extends DensityFunction> codec() {
        return CODEC;
    }
}
