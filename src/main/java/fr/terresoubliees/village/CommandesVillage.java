package fr.terresoubliees.village;

import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.context.CommandContext;
import fr.terresoubliees.citizens.TravailMacon;
import fr.terresoubliees.production.Commerce;
import fr.terresoubliees.production.Production;
import fr.terresoubliees.core.TerresOubliees;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.coordinates.BlockPosArgument;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;

/**
 * Commandes d'administration des villages (permission 2) :
 * <ul>
 *   <li>{@code /village info <pierre>} : fiche du village ;</li>
 *   <li>{@code /village chantier <pierre> <plan> <porte> <direction>} : ouvre un chantier ;</li>
 *   <li>{@code /village terminer <pierre>} : bâtit le chantier en cours d'un coup.</li>
 * </ul>
 */
@EventBusSubscriber(modid = TerresOubliees.MODID)
public final class CommandesVillage {
    private CommandesVillage() {}

    @SubscribeEvent
    static void commandes(RegisterCommandsEvent e) {
        e.getDispatcher().register(Commands.literal("village").requires(Commands.hasPermission(Commands.LEVEL_GAMEMASTERS))
                .then(Commands.literal("info").then(Commands.argument("pierre", BlockPosArgument.blockPos())
                        .executes(CommandesVillage::info)))
                .then(Commands.literal("terminer").then(Commands.argument("pierre", BlockPosArgument.blockPos())
                        .executes(CommandesVillage::terminer)))
                .then(Commands.literal("produire").then(Commands.argument("pierre", BlockPosArgument.blockPos())
                        .executes(CommandesVillage::produire)))
                .then(Commands.literal("offres").then(Commands.argument("pierre", BlockPosArgument.blockPos())
                        .executes(CommandesVillage::offres)))
                .then(Commands.literal("raid").then(Commands.argument("pierre", BlockPosArgument.blockPos())
                        .executes(CommandesVillage::raid)))
                .then(Commands.literal("chantier").then(Commands.argument("pierre", BlockPosArgument.blockPos())
                        .then(Commands.argument("plan", StringArgumentType.word())
                                .suggests((ctx, b) -> {
                                    Plan.TOUS.forEach(b::suggest);
                                    return b.buildFuture();
                                })
                                .then(Commands.argument("porte", BlockPosArgument.blockPos())
                                        .then(Commands.argument("direction", StringArgumentType.word())
                                                .suggests((ctx, b) -> {
                                                    for (String d : new String[] {"north", "east", "south", "west"}) {
                                                        b.suggest(d);
                                                    }
                                                    return b.buildFuture();
                                                })
                                                .executes(CommandesVillage::chantier)))))));
    }

    private static EntiteFondation fondation(CommandContext<CommandSourceStack> ctx) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        BlockPos pos = BlockPosArgument.getLoadedBlockPos(ctx, "pierre");
        if (ctx.getSource().getLevel().getBlockEntity(pos) instanceof EntiteFondation f) {
            f.fonderSiBesoin(ctx.getSource().getLevel());
            return f;
        }
        ctx.getSource().sendFailure(Component.literal("Pas de pierre de fondation en " + pos.toShortString()));
        return null;
    }

    private static int info(CommandContext<CommandSourceStack> ctx) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        EntiteFondation f = fondation(ctx);
        if (f == null) {
            return 0;
        }
        ServerLevel niveau = ctx.getSource().getLevel();
        f.mettreAJourNiveau(niveau);
        String texte = String.format("Village %s : niveau %d, %d habitants, %d batiments, chantier %s (%d %%)",
                f.nom(), f.niveauVillage(), f.habitants(niveau).size(), f.batiments().size(),
                f.chantier() == null ? "aucun" : f.chantier().plan(), f.avancement());
        ctx.getSource().sendSuccess(() -> Component.literal(texte), false);
        if (ctx.getSource().getPlayer() != null) {
            BlocFondation.fiche(niveau, f.getBlockPos(), f, ctx.getSource().getPlayer());
        }
        return 1;
    }

    private static int terminer(CommandContext<CommandSourceStack> ctx) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        EntiteFondation f = fondation(ctx);
        if (f == null || f.chantier() == null) {
            ctx.getSource().sendFailure(Component.literal("Aucun chantier en cours"));
            return 0;
        }
        String plan = f.chantier().plan();
        TravailMacon.toutConstruire(ctx.getSource().getLevel(), f);
        ctx.getSource().sendSuccess(() -> Component.literal("Chantier termine : " + plan), true);
        return 1;
    }

    /** Lance tout de suite un raid de pillards sur ce village (essais). */
    private static int raid(CommandContext<CommandSourceStack> ctx) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        EntiteFondation f = fondation(ctx);
        if (f == null) {
            return 0;
        }
        int n = f.lancerRaid(ctx.getSource().getLevel());
        ctx.getSource().sendSuccess(() -> Component.literal(n > 0 ? "Raid lance : " + n + " pillards" : "Aucun raid lance"), true);
        return n;
    }

    /** Liste les offres qu'un marchand de ce village ferait maintenant (vérification, tests). */
    private static int offres(CommandContext<CommandSourceStack> ctx) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        EntiteFondation f = fondation(ctx);
        if (f == null) {
            return 0;
        }
        var liste = Commerce.offres(ctx.getSource().getLevel(), f);
        StringBuilder sb = new StringBuilder();
        for (var o : liste) {
            sb.append(o.getCostA().getCount()).append(' ').append(o.getCostA().getItem()).append(" -> ")
                    .append(o.getResult().getCount()).append(' ').append(o.getResult().getItem()).append("; ");
        }
        int n = liste.size();
        ctx.getSource().sendSuccess(() -> Component.literal((n >= 8 ? "Offres du marchand OK" : "Offres du marchand")
                + " (" + n + " offres) : " + sb), true);
        return n;
    }

    /** Fait tourner tout de suite les ateliers du village (boulangerie, scierie). */
    private static int produire(CommandContext<CommandSourceStack> ctx) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        EntiteFondation f = fondation(ctx);
        if (f == null) {
            return 0;
        }
        int n = Production.produire(ctx.getSource().getLevel(), f);
        ctx.getSource().sendSuccess(() -> Component.literal("Production : " + n + " objets"), true);
        return n;
    }

    private static int chantier(CommandContext<CommandSourceStack> ctx) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        EntiteFondation f = fondation(ctx);
        if (f == null) {
            return 0;
        }
        Plan p = Plan.charger(StringArgumentType.getString(ctx, "plan"));
        Direction d = switch (StringArgumentType.getString(ctx, "direction")) {
            case "north" -> Direction.NORTH;
            case "east" -> Direction.EAST;
            case "south" -> Direction.SOUTH;
            case "west" -> Direction.WEST;
            default -> null;
        };
        if (p == null || d == null) {
            ctx.getSource().sendFailure(Component.literal("Plan ou direction inconnus"));
            return 0;
        }
        BlockPos porte = BlockPosArgument.getBlockPos(ctx, "porte");
        ObjetPlan.ouvrir(ctx.getSource().getLevel(), f, p, porte, Plan.rotationPour(d),
                m -> ctx.getSource().sendSuccess(() -> m, false));
        return 1;
    }
}
