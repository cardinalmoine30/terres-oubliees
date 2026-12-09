package fr.terresoubliees.village;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import fr.terresoubliees.core.TerresOubliees;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BedPart;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;

/**
 * Plan de construction : liste ordonnée de blocs (couche par couche, les vides d'abord, les blocs accrochés en
 * dernier), relative à l'ancre (case du bas de la porte). Les plans sont produits par outils/batiments.py et rangés
 * dans data/terresoubliees/plans/.
 */
public final class Plan {
    /** Plans connus, dans l'ordre d'affichage. */
    public static final List<String> TOUS = List.of("chaumiere", "grenier", "tour_de_guet", "puits", "forge", "boulangerie", "scierie", "etal",
            "mine", "cabane_chasseur");

    private static final Map<String, Plan> CACHE = new HashMap<>();

    private final String id;
    private final List<BlockState> palette;
    private final int[][] blocs;
    private final Map<String, Integer> effets;

    private Plan(String id, List<BlockState> palette, int[][] blocs, Map<String, Integer> effets) {
        this.id = id;
        this.palette = palette;
        this.blocs = blocs;
        this.effets = effets;
    }

    /** Plan par identifiant (« chaumiere »…), ou null s'il n'existe pas. */
    public static synchronized Plan charger(String id) {
        if (CACHE.containsKey(id)) {
            return CACHE.get(id);
        }
        Plan plan = null;
        try (InputStream flux = Plan.class.getResourceAsStream("/data/terresoubliees/plans/" + id + ".json")) {
            if (flux != null) {
                plan = lire(id, JsonParser.parseReader(new InputStreamReader(flux, StandardCharsets.UTF_8)).getAsJsonObject());
            }
        } catch (Exception e) {
            TerresOubliees.LOGGER.error("[Terres Oubliées] plan illisible : {}", id, e);
        }
        CACHE.put(id, plan);
        return plan;
    }

    private static Plan lire(String id, JsonObject json) throws Exception {
        List<BlockState> palette = new ArrayList<>();
        for (JsonElement e : json.getAsJsonArray("palette")) {
            palette.add(BlockStateParser.parseForBlock(BuiltInRegistries.BLOCK, e.getAsString(), false).blockState());
        }
        JsonArray liste = json.getAsJsonArray("blocs");
        int[][] blocs = new int[liste.size()][];
        for (int i = 0; i < liste.size(); i++) {
            JsonArray b = liste.get(i).getAsJsonArray();
            blocs[i] = new int[] {b.get(0).getAsInt(), b.get(1).getAsInt(), b.get(2).getAsInt(), b.get(3).getAsInt()};
        }
        Map<String, Integer> effets = new LinkedHashMap<>();
        if (json.has("effets")) {
            json.getAsJsonObject("effets").entrySet().forEach(e -> effets.put(e.getKey(), e.getValue().getAsInt()));
        }
        return new Plan(id, palette, blocs, effets);
    }

    public String id() {
        return id;
    }

    public int taille() {
        return blocs.length;
    }

    public Component titre() {
        return Component.translatable("plan.terresoubliees." + id);
    }

    public int effet(String nom) {
        return effets.getOrDefault(nom, 0);
    }

    /** Rotation d'un plan posé par un joueur qui regarde dans cette direction (le bâtiment s'éloigne de lui). */
    public static Rotation rotationPour(Direction regard) {
        return switch (regard) {
            case EAST -> Rotation.CLOCKWISE_90;
            case SOUTH -> Rotation.CLOCKWISE_180;
            case WEST -> Rotation.COUNTERCLOCKWISE_90;
            default -> Rotation.NONE;
        };
    }

    public BlockPos position(int i, BlockPos ancre, Rotation r) {
        int dx = blocs[i][0];
        int dy = blocs[i][1];
        int dz = blocs[i][2];
        return switch (r) {
            case CLOCKWISE_90 -> ancre.offset(-dz, dy, dx);
            case CLOCKWISE_180 -> ancre.offset(-dx, dy, -dz);
            case COUNTERCLOCKWISE_90 -> ancre.offset(dz, dy, -dx);
            default -> ancre.offset(dx, dy, dz);
        };
    }

    public BlockState etat(int i, Rotation r) {
        return palette.get(blocs[i][3]).rotate(r);
    }

    /** Objet que le maçon doit poser pour ce bloc, ou AIR (vide, moitié haute d'une porte, tête d'un lit). */
    public static Item objetRequis(BlockState etat) {
        if (etat.isAir()) {
            return Items.AIR;
        }
        if (etat.hasProperty(BlockStateProperties.DOUBLE_BLOCK_HALF)
                && etat.getValue(BlockStateProperties.DOUBLE_BLOCK_HALF) == DoubleBlockHalf.UPPER) {
            return Items.AIR;
        }
        if (etat.hasProperty(BlockStateProperties.BED_PART) && etat.getValue(BlockStateProperties.BED_PART) == BedPart.HEAD) {
            return Items.AIR;
        }
        return etat.getBlock().asItem();
    }

    /** Liste des matériaux du plan (objet → quantité), dans l'ordre d'apparition. */
    public Map<Item, Integer> materiaux() {
        Map<Item, Integer> m = new LinkedHashMap<>();
        for (int i = 0; i < blocs.length; i++) {
            Item it = objetRequis(etat(i, Rotation.NONE));
            if (it != Items.AIR) {
                m.merge(it, 1, Integer::sum);
            }
        }
        return m;
    }
}
