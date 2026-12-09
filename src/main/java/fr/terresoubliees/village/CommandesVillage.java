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
                .then(Commands.literal("rechercher").then(Commands.argument("pierre", BlockPosArgument.blockPos())
                        .then(Commands.argument("recherche", StringArgumentType.word())
                                .suggests((ctx, b) -> {
                                    for (var r : fr.terresoubliees.technology.Recherche.values()) {
                                        b.suggest(r.id());
                                    }
                                    return b.buildFuture();
                                })
                                .executes(CommandesVillage::rechercher))))
                .then(Commands.literal("achever").then(Commands.argument("pierre", BlockPosArgument.blockPos())
                        .executes(CommandesVillage::achever)))
                .then(Commands.literal("ameliorer").then(Commands.argument("pierre", BlockPosArgument.blockPos())
                        .then(Commands.argument("plan", StringArgumentType.word())
                                .suggests((ctx, b) -> {
                                    Plan.TOUS.forEach(b::suggest);
                                    return b.buildFuture();
                                })
                                .executes(CommandesVillage::ameliorer))))
                .then(Commands.literal("artisan").then(Commands.argument("pierre", BlockPosArgument.blockPos())
                        .then(Commands.argument("metier", StringArgumentType.word())
                                .executes(CommandesVillage::artisan))))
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
        String texte = String.format("Village %s : niveau %d, %d habitants, %d batiments, chantier %s (%d %%), %d recherches, capacite %d",
                f.nom(), f.niveauVillage(), f.habitants(niveau).size(), f.batiments().size(),
                f.chantier() == null ? "aucun" : f.chantier().plan(), f.avancement(), f.nombreRecherches(), f.capacite());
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

    /** Lance une recherche (le coût est pris dans le stockage, comme depuis le conseil). */
    private static int rechercher(CommandContext<CommandSourceStack> ctx) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        EntiteFondation f = fondation(ctx);
        if (f == null) {
            return 0;
        }
        var r = fr.terresoubliees.technology.Recherche.depuis(StringArgumentType.getString(ctx, "recherche"));
        if (r == null) {
            ctx.getSource().sendFailure(Component.literal("Recherche inconnue"));
            return 0;
        }
        Component message = f.lancerRecherche(ctx.getSource().getLevel(), r);
        boolean ok = f.rechercheEnCours() == r;
        ctx.getSource().sendSuccess(() -> Component.literal((ok ? "Recherche lancee : " : "Recherche refusee : ") + r.id()
                + " (" + message.getString() + ")"), true);
        return ok ? 1 : 0;
    }

    /** Termine tout de suite la recherche en cours (essais). */
    private static int achever(CommandContext<CommandSourceStack> ctx) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        EntiteFondation f = fondation(ctx);
        if (f == null || f.rechercheEnCours() == null) {
            ctx.getSource().sendFailure(Component.literal("Aucune recherche en cours"));
            return 0;
        }
        String id = f.rechercheEnCours().id();
        f.acheverRecherche(ctx.getSource().getLevel());
        ctx.getSource().sendSuccess(() -> Component.literal("Recherche terminee : " + id + " (" + f.nombreRecherches()
                + " recherches, niveau " + f.niveauVillage() + ")"), true);
        return 1;
    }

    /** Améliore le premier bâtiment de ce plan qui peut encore monter de niveau. */
    private static int ameliorer(CommandContext<CommandSourceStack> ctx) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        EntiteFondation f = fondation(ctx);
        if (f == null) {
            return 0;
        }
        String plan = StringArgumentType.getString(ctx, "plan");
        int i = f.indexAmeliorable(plan);
        if (i < 0) {
            ctx.getSource().sendFailure(Component.literal("Aucun batiment a ameliorer : " + plan));
            return 0;
        }
        int avant = f.batiments().get(i).niveau();
        Component message = f.ameliorer(ctx.getSource().getLevel(), i);
        int apres = f.batiments().get(i).niveau();
        ctx.getSource().sendSuccess(() -> Component.literal((apres > avant ? "Amelioration OK : " + plan + " niveau " + apres
                : "Amelioration refusee : " + plan) + " (" + message.getString() + ")"), true);
        return apres > avant ? apres : 0;
    }

    /** Fait faire une tournée d'artisan (mineur, forgeron, chasseur…) sans attendre l'habitant (essais). */
    private static int artisan(CommandContext<CommandSourceStack> ctx) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        EntiteFondation f = fondation(ctx);
        if (f == null) {
            return 0;
        }
        var metier = fr.terresoubliees.citizens.Metier.depuis(StringArgumentType.getString(ctx, "metier"));
        int n = Production.artisan(ctx.getSource().getLevel(), f, metier);
        ctx.getSource().sendSuccess(() -> Component.literal("Artisan " + metier.id() + " : " + n + " objets"), true);
        return n;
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
