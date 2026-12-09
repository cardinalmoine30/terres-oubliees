package fr.terresoubliees.items;

import fr.terresoubliees.core.TerresOubliees;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.structure.Structure;

/**
 * Parchemin de rumeur, vendu par le marchand : à la lecture (clic droit), il indique la direction et la distance de la
 * crypte du Roi Oublié la plus proche, puis tombe en poussière.
 */
public class ParcheminRumeur extends Item {
    public static final TagKey<Structure> CRYPTES = TagKey.create(Registries.STRUCTURE,
            Identifier.fromNamespaceAndPath(TerresOubliees.MODID, "crypte"));
    /** Rayon de recherche, en tronçons (100 tronçons = 1 600 blocs). */
    public static final int RAYON = 100;

    public ParcheminRumeur(Item.Properties proprietes) {
        super(proprietes);
    }

    @Override
    public InteractionResult use(Level niveau, Player joueur, InteractionHand main) {
        if (niveau instanceof ServerLevel serveur) {
            Component reponse = rumeur(serveur, joueur.blockPosition());
            joueur.sendSystemMessage(reponse);
            serveur.playSound(null, joueur.blockPosition(), SoundEvents.BOOK_PAGE_TURN, SoundSource.PLAYERS, 1.0F, 0.8F);
            ItemStack pile = joueur.getItemInHand(main);
            if (!joueur.getAbilities().instabuild) {
                pile.shrink(1);
            }
        }
        return InteractionResult.SUCCESS;
    }

    /** Résultat d'une rumeur : distance arrondie (blocs) et direction, ou null si aucune crypte n'est connue. */
    public record Indice(int distance, String direction) {}

    public static Indice chercher(ServerLevel niveau, BlockPos depuis) {
        BlockPos crypte = niveau.findNearestMapStructure(CRYPTES, depuis, RAYON, false);
        if (crypte == null) {
            return null;
        }
        int dx = crypte.getX() - depuis.getX();
        int dz = crypte.getZ() - depuis.getZ();
        int distance = (int) Math.round(Math.sqrt((double) dx * dx + (double) dz * dz) / 50.0) * 50;
        return new Indice(Math.max(50, distance), direction(dx, dz));
    }

    /** Message de rumeur pour une position. */
    public static Component rumeur(ServerLevel niveau, BlockPos depuis) {
        Indice i = chercher(niveau, depuis);
        if (i == null) {
            return Component.translatable("message.terresoubliees.rumeur.rien").withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC);
        }
        return Component.translatable("message.terresoubliees.rumeur.crypte", i.distance(),
                Component.translatable("direction.terresoubliees." + i.direction()))
                .withStyle(ChatFormatting.GOLD, ChatFormatting.ITALIC);
    }

    /** Rose des vents à 8 directions (le nord est vers les z négatifs). */
    static String direction(int dx, int dz) {
        double angle = Math.toDegrees(Math.atan2(dx, -dz));
        int secteur = (int) Math.floorMod(Math.round(angle / 45.0), 8);
        return new String[] {"nord", "nord_est", "est", "sud_est", "sud", "sud_ouest", "ouest", "nord_ouest"}[secteur];
    }
}
