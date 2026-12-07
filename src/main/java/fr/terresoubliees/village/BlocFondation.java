package fr.terresoubliees.village;

import fr.terresoubliees.citizens.Habitant;
import fr.terresoubliees.citizens.Metier;
import fr.terresoubliees.citizens.ModHabitants;
import fr.terresoubliees.production.Stockage;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.Container;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

/**
 * Pierre de fondation : la poser fonde un campement (niveau 1 du GDD).
 * <ul>
 *   <li>Clic droit à main nue : fiche du village (nom, niveau, habitants, bois en stock).</li>
 *   <li>Clic droit avec 3 pains : recrute un habitant bûcheron (5 au maximum pour un campement).</li>
 *   <li>Un coffre ou un tonneau collé à la pierre sert de stockage du village.</li>
 * </ul>
 */
public class BlocFondation extends Block implements EntityBlock {
    /** Prix d'un recrutement, en pains. */
    public static final int COUT_RECRUTEMENT = 3;

    public BlocFondation(BlockBehaviour.Properties proprietes) {
        super(proprietes);
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState etat) {
        return new EntiteFondation(pos, etat);
    }

    @Override
    public void setPlacedBy(Level niveau, BlockPos pos, BlockState etat, LivingEntity poseur, ItemStack pile) {
        super.setPlacedBy(niveau, pos, etat, poseur, pile);
        if (!niveau.isClientSide() && niveau.getBlockEntity(pos) instanceof EntiteFondation f) {
            f.fonderSiBesoin(niveau);
            if (poseur instanceof ServerPlayer joueur) {
                joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.fonde", f.nom())
                        .withStyle(ChatFormatting.GOLD));
                joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.aide", COUT_RECRUTEMENT)
                        .withStyle(ChatFormatting.GRAY));
            }
        }
    }

    @Override
    protected InteractionResult useItemOn(ItemStack pile, BlockState etat, Level niveau, BlockPos pos, Player joueur,
            InteractionHand main, BlockHitResult impact) {
        if (!pile.is(Items.BREAD)) {
            return InteractionResult.TRY_WITH_EMPTY_HAND;
        }
        if (niveau instanceof ServerLevel serveur && joueur instanceof ServerPlayer sp
                && niveau.getBlockEntity(pos) instanceof EntiteFondation f) {
            recruter(serveur, pos, f, sp, pile);
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState etat, Level niveau, BlockPos pos, Player joueur, BlockHitResult impact) {
        if (niveau instanceof ServerLevel serveur && joueur instanceof ServerPlayer sp
                && niveau.getBlockEntity(pos) instanceof EntiteFondation f) {
            f.fonderSiBesoin(serveur);
            fiche(serveur, pos, f, sp);
        }
        return InteractionResult.SUCCESS;
    }

    private static void recruter(ServerLevel niveau, BlockPos pos, EntiteFondation f, ServerPlayer joueur, ItemStack pain) {
        f.fonderSiBesoin(niveau);
        int population = f.habitants(niveau).size();
        if (population >= EntiteFondation.POPULATION_MAX) {
            joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.plein", EntiteFondation.POPULATION_MAX)
                    .withStyle(ChatFormatting.RED));
            return;
        }
        if (pain.getCount() < COUT_RECRUTEMENT && !joueur.getAbilities().instabuild) {
            joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.prix", COUT_RECRUTEMENT)
                    .withStyle(ChatFormatting.RED));
            return;
        }
        Habitant h = ModHabitants.HABITANT.get().create(niveau, EntitySpawnReason.MOB_SUMMONED);
        if (h == null) {
            return;
        }
        h.snapTo(pos.getX() + 0.5, pos.getY() + 1.0, pos.getZ() + 0.5, niveau.getRandom().nextFloat() * 360.0F, 0.0F);
        h.rejoindre(pos, Metier.BUCHERON);
        niveau.addFreshEntity(h);
        if (!joueur.getAbilities().instabuild) {
            pain.shrink(COUT_RECRUTEMENT);
        }
        niveau.playSound(null, pos, SoundEvents.VILLAGER_YES, SoundSource.NEUTRAL, 1.0F, 1.0F);
        joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.recrue", h.nom(), f.nom(),
                Metier.BUCHERON.nom()).withStyle(ChatFormatting.GREEN));
    }

    private static void fiche(ServerLevel niveau, BlockPos pos, EntiteFondation f, ServerPlayer joueur) {
        Container stockage = Stockage.autour(niveau, pos);
        Component stock = stockage == null
                ? Component.translatable("message.terresoubliees.village.sans_stockage").withStyle(ChatFormatting.RED)
                : Component.translatable("message.terresoubliees.village.stock",
                        Stockage.compter(stockage, p -> p.is(ItemTags.LOGS)));
        joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.titre", f.nom())
                .withStyle(ChatFormatting.GOLD, ChatFormatting.BOLD));
        joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.niveau",
                Component.translatable("niveau.terresoubliees." + f.niveauVillage())));
        joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.population",
                f.habitants(niveau).size(), EntiteFondation.POPULATION_MAX));
        joueur.sendSystemMessage(stock);
        joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.aide", COUT_RECRUTEMENT)
                .withStyle(ChatFormatting.GRAY));
    }
}
