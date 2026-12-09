package fr.terresoubliees.world;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import fr.terresoubliees.core.TerresOubliees;
import java.awt.image.BufferedImage;
import java.io.File;
import java.io.IOException;
import java.util.Map;
import javax.imageio.ImageIO;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.RandomState;
import net.neoforged.neoforge.event.RegisterCommandsEvent;

/**
 * Outil de développement : {@code /terresoubliees carte [rayon] [pas]} dessine la carte du monde (biomes et relief)
 * directement à partir du générateur, sans créer de chunks, dans le fichier {@code carte_monde.png} du serveur.
 * Réservé à la console du serveur. Sert à vérifier la forme de l'île et la place des régions.
 */
public final class CarteEldoria {
    private static final Map<String, Integer> COULEURS = Map.ofEntries(
            Map.entry("terresoubliees:hautes_terres", 0x7FB24A),
            Map.entry("terresoubliees:sylve_des_anciens", 0x2F6B2A),
            Map.entry("terresoubliees:marches_du_givre", 0xE8F0F6),
            Map.entry("terresoubliees:terres_calcinees", 0x5A3A30),
            Map.entry("terresoubliees:profondeurs_luminescentes", 0x8A5AD6),
            Map.entry("minecraft:river", 0x3F76E4),
            Map.entry("minecraft:frozen_river", 0xA0C4F0),
            Map.entry("minecraft:beach", 0xE6D8A0),
            Map.entry("minecraft:snowy_beach", 0xF2F2E8),
            Map.entry("minecraft:stony_shore", 0x8C8C8C),
            Map.entry("minecraft:ocean", 0x2A4FB0),
            Map.entry("minecraft:frozen_ocean", 0x6A8ED6),
            Map.entry("minecraft:warm_ocean", 0x2A8AB8),
            Map.entry("minecraft:deep_ocean", 0x1A3070),
            Map.entry("minecraft:deep_frozen_ocean", 0x3A5A9A),
            Map.entry("minecraft:deep_lukewarm_ocean", 0x1A4A7A));

    private CarteEldoria() {}

    public static void enregistrer(RegisterCommandsEvent evenement) {
        CommandDispatcher<CommandSourceStack> d = evenement.getDispatcher();
        d.register(Commands.literal(TerresOubliees.MODID)
                .then(Commands.literal("carte")
                        .requires(source -> source.getEntity() == null) // console du serveur uniquement
                        .executes(ctx -> dessiner(ctx.getSource(), 7000, 64))
                        .then(Commands.argument("rayon", IntegerArgumentType.integer(256, 30000))
                                .then(Commands.argument("pas", IntegerArgumentType.integer(4, 512))
                                        .executes(ctx -> dessiner(ctx.getSource(),
                                                IntegerArgumentType.getInteger(ctx, "rayon"),
                                                IntegerArgumentType.getInteger(ctx, "pas"))))))
                .then(Commands.literal("rumeur")
                        .requires(source -> source.getEntity() == null) // console : ce que dirait un parchemin de rumeur
                        .then(Commands.argument("pos", net.minecraft.commands.arguments.coordinates.BlockPosArgument.blockPos())
                                .executes(ctx -> {
                                    var pos = net.minecraft.commands.arguments.coordinates.BlockPosArgument.getBlockPos(ctx, "pos");
                                    var i = fr.terresoubliees.items.ParcheminRumeur.chercher(ctx.getSource().getLevel(), pos);
                                    String texte = i == null ? "Rumeur : aucune crypte connue"
                                            : "Rumeur OK : crypte a " + i.distance() + " blocs, direction " + i.direction();
                                    ctx.getSource().sendSuccess(() -> net.minecraft.network.chat.Component.literal(texte), false);
                                    return i == null ? 0 : 1;
                                })))
                .then(Commands.literal("cibles")
                        .requires(source -> source.getEntity() == null) // console : qui vise qui (diagnostic des combats)
                        .then(Commands.argument("pos", net.minecraft.commands.arguments.coordinates.BlockPosArgument.blockPos())
                                .executes(ctx -> {
                                    var pos = net.minecraft.commands.arguments.coordinates.BlockPosArgument.getBlockPos(ctx, "pos");
                                    StringBuilder texte = new StringBuilder("Cibles :");
                                    int n = 0;
                                    for (var mob : ctx.getSource().getLevel().getEntitiesOfClass(net.minecraft.world.entity.Mob.class,
                                            new net.minecraft.world.phys.AABB(pos).inflate(32.0))) {
                                        var cible = mob.getTarget();
                                        texte.append(' ').append(mob.getName().getString()).append(" -> ")
                                                .append(cible == null ? "personne" : cible.getName().getString()).append(';');
                                        n += cible == null ? 0 : 1;
                                    }
                                    String fin = texte.toString();
                                    ctx.getSource().sendSuccess(() -> net.minecraft.network.chat.Component.literal(fin), false);
                                    return n;
                                }))));
    }

    private static int dessiner(CommandSourceStack source, int rayon, int pas) {
        ServerLevel niveau = source.getLevel();
        ChunkGenerator generateur = niveau.getChunkSource().getGenerator();
        RandomState hasard = niveau.getChunkSource().randomState();
        int taille = 2 * rayon / pas + 1;
        int mer = generateur.getSeaLevel();
        int[] hauteurs = new int[taille * taille];
        int[] couleurs = new int[taille * taille];
        for (int j = 0; j < taille; j++) {
            for (int i = 0; i < taille; i++) {
                int x = -rayon + i * pas;
                int z = -rayon + j * pas;
                int h = generateur.getBaseHeight(x, z, Heightmap.Types.OCEAN_FLOOR_WG, niveau, hasard);
                Holder<Biome> biome = niveau.getUncachedNoiseBiome(x >> 2, Math.max(h, mer) >> 2, z >> 2);
                String id = biome.getRegisteredName();
                hauteurs[j * taille + i] = h;
                couleurs[j * taille + i] = COULEURS.getOrDefault(id, 0x808080);
            }
        }
        BufferedImage image = new BufferedImage(taille, taille, BufferedImage.TYPE_INT_RGB);
        for (int j = 0; j < taille; j++) {
            for (int i = 0; i < taille; i++) {
                int k = j * taille + i;
                int h = hauteurs[k];
                double lumiere;
                if (h < mer) {
                    lumiere = 0.65 + 0.35 * Math.max(0.0, 1.0 - (mer - h) / 40.0); // plus sombre quand c'est profond
                } else {
                    // relief éclairé du nord-ouest, et plus clair en altitude
                    int voisin = hauteurs[Math.max(0, j - 1) * taille + Math.max(0, i - 1)];
                    lumiere = 0.85 + Math.max(-0.35, Math.min(0.35, (h - voisin) * 0.04)) + Math.min(0.25, (h - mer) / 400.0);
                }
                image.setRGB(i, j, ombrer(couleurs[k], lumiere));
            }
        }
        File fichier = new File("carte_monde.png");
        try {
            ImageIO.write(image, "png", fichier);
        } catch (IOException e) {
            source.sendFailure(Component.literal("Carte impossible à écrire : " + e.getMessage()));
            return 0;
        }
        TerresOubliees.LOGGER.info("CARTE_OK {} ({}x{} points, 1 point = {} blocs)", fichier.getAbsolutePath(), taille, taille, pas);
        source.sendSuccess(() -> Component.literal("Carte écrite : " + fichier.getAbsolutePath()), false);
        return 1;
    }

    private static int ombrer(int rgb, double f) {
        int r = (int) Math.max(0, Math.min(255, ((rgb >> 16) & 0xFF) * f));
        int g = (int) Math.max(0, Math.min(255, ((rgb >> 8) & 0xFF) * f));
        int b = (int) Math.max(0, Math.min(255, (rgb & 0xFF) * f));
        return (r << 16) | (g << 8) | b;
    }
}
