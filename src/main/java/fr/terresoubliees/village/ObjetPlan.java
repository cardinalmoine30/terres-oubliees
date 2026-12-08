package fr.terresoubliees.village;

import fr.terresoubliees.skills.Branche;
import fr.terresoubliees.skills.ModCompetences;
import java.util.Map;
import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.block.Rotation;

/**
 * Plan de construction : clic droit sur le sol, là où sera la porte, à moins de 32 blocs d'une pierre de fondation.
 * Le bâtiment s'étend devant le joueur ; le maçon du village le bâtit avec les matériaux du stockage.
 * Accroupi, un clic droit annule le chantier en cours.
 */
public class ObjetPlan extends Item {
    private final String plan;

    public ObjetPlan(String plan, Item.Properties proprietes) {
        super(proprietes);
        this.plan = plan;
    }

    public String plan() {
        return plan;
    }

    @Override
    public InteractionResult useOn(UseOnContext ctx) {
        if (!(ctx.getLevel() instanceof ServerLevel niveau) || !(ctx.getPlayer() instanceof ServerPlayer joueur)) {
            return InteractionResult.SUCCESS;
        }
        Plan p = Plan.charger(plan);
        if (p == null) {
            return InteractionResult.FAIL;
        }
        EntiteFondation f = Villages.plusProche(niveau, ctx.getClickedPos(), EntiteFondation.RAYON);
        if (f == null) {
            joueur.sendSystemMessage(Component.translatable("message.terresoubliees.plan.sans_village", EntiteFondation.RAYON)
                    .withStyle(ChatFormatting.RED));
            return InteractionResult.FAIL;
        }
        f.fonderSiBesoin(niveau);
        if (f.chantier() != null) {
            if (joueur.isShiftKeyDown()) {
                f.annulerChantier();
                joueur.sendSystemMessage(Component.translatable("message.terresoubliees.plan.annule").withStyle(ChatFormatting.YELLOW));
            } else {
                joueur.sendSystemMessage(Component.translatable("message.terresoubliees.plan.occupe", f.nom(),
                        Component.translatable("plan.terresoubliees." + f.chantier().plan())).withStyle(ChatFormatting.RED));
            }
            return InteractionResult.FAIL;
        }
        BlockPos ancre = ctx.getClickedPos().relative(ctx.getClickedFace());
        Rotation rotation = Plan.rotationPour(ctx.getHorizontalDirection());
        ouvrir(niveau, f, p, ancre, rotation, joueur::sendSystemMessage);
        ModCompetences.gagner(joueur, Branche.COMMANDEMENT, 10);
        if (!joueur.getAbilities().instabuild) {
            ctx.getItemInHand().shrink(1);
        }
        return InteractionResult.SUCCESS;
    }

    /** Ouvre le chantier et annonce la liste des matériaux. */
    public static void ouvrir(ServerLevel niveau, EntiteFondation f, Plan p, BlockPos ancre, Rotation rotation,
            Consumer<Component> message) {
        f.ouvrirChantier(p, ancre, rotation);
        niveau.playSound(null, ancre, SoundEvents.BOOK_PAGE_TURN, SoundSource.PLAYERS, 1.0F, 1.0F);
        message.accept(Component.translatable("message.terresoubliees.plan.pose", p.titre(), f.nom()).withStyle(ChatFormatting.GOLD));
        for (Map.Entry<Item, Integer> e : p.materiaux().entrySet()) {
            message.accept(Component.translatable("message.terresoubliees.plan.materiau", e.getValue(), new ItemStack(e.getKey()).getHoverName())
                    .withStyle(ChatFormatting.GRAY));
        }
    }
}
