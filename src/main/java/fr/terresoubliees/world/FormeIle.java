package fr.terresoubliees.world;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.util.KeyDispatchDataCodec;
import net.minecraft.world.level.levelgen.DensityFunction;

/**
 * Forme de l'île d'Eldoria, utilisable dans les fichiers de génération (type {@code terresoubliees:forme_ile}).
 * <p>Renvoie 1 au cœur de l'île, −1 en pleine mer, et une transition douce sur la largeur {@code bordure}.
 * Le rayon varie avec l'angle (trois ondulations superposées) pour que la côte ne soit pas un cercle :
 * caps, golfes et presqu'îles à grande échelle ; le bruit de Minecraft ajoute ensuite les détails.
 *
 * @param rayon    rayon moyen de l'île en blocs
 * @param bordure  largeur de la zone de transition terre/mer en blocs
 */
public record FormeIle(double rayon, double bordure) implements DensityFunction.SimpleFunction {
    public static final MapCodec<FormeIle> CODEC_MAP = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.doubleRange(16.0, 1.0E6).fieldOf("rayon").forGetter(FormeIle::rayon),
            Codec.doubleRange(1.0, 1.0E6).fieldOf("bordure").forGetter(FormeIle::bordure)
    ).apply(i, FormeIle::new));
    public static final KeyDispatchDataCodec<FormeIle> CODEC = KeyDispatchDataCodec.of(CODEC_MAP);

    @Override
    public double compute(DensityFunction.FunctionContext contexte) {
        double x = contexte.blockX();
        double z = contexte.blockZ();
        double distance = Math.sqrt(x * x + z * z);
        double angle = Math.atan2(z, x);
        double rayonLocal = rayon * (1.0 + 0.12 * Math.sin(3.0 * angle + 1.3) + 0.07 * Math.sin(5.0 * angle + 0.4)
                + 0.04 * Math.sin(9.0 * angle + 2.1));
        double t = (rayonLocal - distance) / bordure;
        return Math.max(-1.0, Math.min(1.0, t));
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
