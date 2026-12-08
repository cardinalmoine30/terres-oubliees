package fr.terresoubliees.blocks;

import fr.terresoubliees.blocks.fonderie.BlocFonderie;
import fr.terresoubliees.core.TerresOubliees;
import fr.terresoubliees.village.BlocFondation;
import fr.terresoubliees.resources.Gemme;
import fr.terresoubliees.resources.Metal;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.function.UnaryOperator;
import net.minecraft.util.valueproviders.UniformInt;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.DropExperienceBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * Registre des blocs du mod.
 * <p>Les familles de blocs des métaux sont générées à partir de {@link Metal#TOUS}.
 * Leurs objets (pour l'inventaire) sont créés dans {@code ModObjets}.
 */
public final class ModBlocs {
    public static final DeferredRegister.Blocks BLOCS = DeferredRegister.createBlocks(TerresOubliees.MODID);

    private static final Map<String, DeferredBlock<Block>> PAR_ID = new LinkedHashMap<>();

    static {
        // Minerais d'abord (ordre d'affichage dans le menu créatif), puis les blocs de stockage.
        for (Metal metal : Metal.TOUS) {
            if (metal.naturel()) {
                float durete = metal.durete();
                ajouter(metal.minerai(), p -> p.mapColor(MapColor.STONE).strength(durete, 3.0F)
                        .requiresCorrectToolForDrops().sound(SoundType.STONE));
                ajouter(metal.mineraiProfond(), p -> p.mapColor(MapColor.DEEPSLATE).strength(durete + 1.5F, 3.0F)
                        .requiresCorrectToolForDrops().sound(SoundType.DEEPSLATE));
            }
        }
        for (Gemme g : Gemme.TOUTES) {
            int lumiere = g.lumiere();
            UniformInt xp = UniformInt.of(2, 5);
            PAR_ID.put(g.minerai(), BLOCS.registerBlock(g.minerai(), p -> new DropExperienceBlock(xp, p),
                    p -> p.mapColor(MapColor.STONE).strength(g.durete(), 3.0F).requiresCorrectToolForDrops()
                            .sound(SoundType.STONE).lightLevel(e -> lumiere)));
            PAR_ID.put(g.mineraiProfond(), BLOCS.registerBlock(g.mineraiProfond(), p -> new DropExperienceBlock(xp, p),
                    p -> p.mapColor(MapColor.DEEPSLATE).strength(g.durete() + 1.5F, 3.0F).requiresCorrectToolForDrops()
                            .sound(SoundType.DEEPSLATE).lightLevel(e -> lumiere)));
        }
        // Blocs propres aux biomes d'Eldoria
        ajouter("pierre_de_givre", p -> p.mapColor(MapColor.ICE).strength(1.5F, 6.0F).requiresCorrectToolForDrops()
                .sound(SoundType.STONE));
        ajouter("mycelium_luminescent", p -> p.mapColor(MapColor.COLOR_PURPLE).strength(0.6F).sound(SoundType.MOSS)
                .lightLevel(e -> 7));
        ajouter("roche_calcinee", p -> p.mapColor(MapColor.COLOR_BLACK).strength(1.5F, 6.0F).requiresCorrectToolForDrops()
                .sound(SoundType.BASALT));
        // Blocs de construction médiévaux (escaliers et dalles pour les moellons et les bardeaux)
        construction("moellons", p -> p.mapColor(MapColor.STONE).strength(2.0F, 6.0F).requiresCorrectToolForDrops()
                .sound(SoundType.STONE), true);
        construction("moellons_moussus", p -> p.mapColor(MapColor.STONE).strength(2.0F, 6.0F).requiresCorrectToolForDrops()
                .sound(SoundType.STONE), true);
        construction("torchis", p -> p.mapColor(MapColor.SAND).strength(1.0F, 2.0F).sound(SoundType.MUD_BRICKS), false);
        for (String colombage : new String[] {"colombage", "colombage_croix", "colombage_diagonale"}) {
            construction(colombage, p -> p.mapColor(MapColor.WOOD).strength(2.0F, 3.0F).sound(SoundType.WOOD)
                    .ignitedByLava(), false);
        }
        construction("bardeaux", p -> p.mapColor(MapColor.COLOR_BROWN).strength(2.0F, 3.0F).sound(SoundType.WOOD)
                .ignitedByLava(), true);
        // Poutre de charpente, orientable comme une bûche
        PAR_ID.put("poutre", BLOCS.<Block>registerBlock("poutre", RotatedPillarBlock::new,
                p -> p.mapColor(MapColor.COLOR_BROWN).strength(2.0F, 3.0F).sound(SoundType.WOOD).ignitedByLava()));
        for (Metal metal : Metal.TOUS) {
            ajouter(metal.bloc(), p -> p.mapColor(MapColor.METAL).strength(5.0F, 6.0F)
                    .requiresCorrectToolForDrops().sound(SoundType.METAL));
            if (metal.naturel()) {
                ajouter(metal.blocBrut(), p -> p.mapColor(MapColor.METAL).strength(5.0F, 6.0F)
                        .requiresCorrectToolForDrops());
            }
        }
        for (Gemme g : Gemme.TOUTES) {
            int lumiere = Math.max(g.lumiere(), g.lumiere() > 0 ? 10 : 0);
            ajouter(g.bloc(), p -> p.mapColor(MapColor.COLOR_LIGHT_BLUE).strength(4.0F, 6.0F).requiresCorrectToolForDrops()
                    .sound(SoundType.AMETHYST).lightLevel(e -> lumiere));
        }
    }

    /** Fonderie : alliages (bronze, acier). Éclaire quand elle chauffe. */
    public static final DeferredBlock<Block> FONDERIE = BLOCS.registerBlock("fonderie", BlocFonderie::new,
            p -> p.mapColor(MapColor.COLOR_RED).strength(3.5F).requiresCorrectToolForDrops().sound(SoundType.STONE)
                    .lightLevel(etat -> etat.getValue(BlocFonderie.LIT) ? 13 : 0));

    /** Pierre de fondation : fonde un campement et sert de cœur au village (prototype de la phase 1). */
    public static final DeferredBlock<Block> PIERRE_DE_FONDATION = BLOCS.registerBlock("pierre_de_fondation", BlocFondation::new,
            p -> p.mapColor(MapColor.STONE).strength(4.0F, 1200.0F).requiresCorrectToolForDrops().sound(SoundType.STONE));

    static {
        PAR_ID.put("fonderie", FONDERIE);
        PAR_ID.put("pierre_de_fondation", PIERRE_DE_FONDATION);
    }

    private ModBlocs() {}

    private static void ajouter(String id, UnaryOperator<BlockBehaviour.Properties> proprietes) {
        PAR_ID.put(id, BLOCS.registerBlock(id, Block::new, proprietes));
    }

    /** Bloc de construction, avec au besoin son escalier ({@code _escalier}) et sa dalle ({@code _dalle}). */
    private static void construction(String id, UnaryOperator<BlockBehaviour.Properties> proprietes, boolean marches) {
        ajouter(id, proprietes);
        if (marches) {
            DeferredBlock<Block> base = PAR_ID.get(id);
            PAR_ID.put(id + "_escalier", BLOCS.<Block>registerBlock(id + "_escalier",
                    p -> new StairBlock(base.get().defaultBlockState(), p), proprietes));
            PAR_ID.put(id + "_dalle", BLOCS.<Block>registerBlock(id + "_dalle", SlabBlock::new, proprietes));
        }
    }

    /** Tous les blocs du mod, dans l'ordre d'enregistrement (identifiant → bloc). */
    public static Map<String, DeferredBlock<Block>> tous() {
        return Collections.unmodifiableMap(PAR_ID);
    }

    public static DeferredBlock<Block> get(String id) {
        DeferredBlock<Block> bloc = PAR_ID.get(id);
        if (bloc == null) {
            throw new IllegalArgumentException("Bloc inconnu : " + id);
        }
        return bloc;
    }

    public static void enregistrer(IEventBus busMod) {
        BLOCS.register(busMod);
    }
}
