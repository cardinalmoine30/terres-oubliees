package fr.terresoubliees.village;

import fr.terresoubliees.citizens.Habitant;
import fr.terresoubliees.citizens.Metier;
import fr.terresoubliees.citizens.ModHabitants;
import fr.terresoubliees.production.Stockage;
import fr.terresoubliees.skills.Branche;
import fr.terresoubliees.skills.ModCompetences;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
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
 *   <li>Clic droit à main nue : fiche du village (niveau, habitants, stock, bâtiments, chantier).</li>
 *   <li>Clic droit avec des pains : recrute un habitant (3 pains, moins avec la compétence Commandement).</li>
 *   <li>Un coffre ou un tonneau collé à la pierre sert de stockage du village.</li>
 *   <li>On donne un métier à un habitant en lui tendant un outil ; un plan posé près de la pierre ouvre un chantier.</li>
 * </ul>
 */
public class BlocFondation extends Block implements EntityBlock {
    /** Prix d'un recrutement sans compétence, en pains. */
    public static final int COUT_RECRUTEMENT = 3;

    public BlocFondation(BlockBehaviour.Properties proprietes) {
        super(proprietes);
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState etat) {
        return new EntiteFondation(pos, etat);
    }

    @Override
    @SuppressWarnings("unchecked")
    public <T extends BlockEntity> net.minecraft.world.level.block.entity.BlockEntityTicker<T> getTicker(Level niveau, BlockState etat,
            net.minecraft.world.level.block.entity.BlockEntityType<T> type) {
        if (niveau.isClientSide() || type != fr.terresoubliees.blocks.ModEntitesBloc.FONDATION.get()) {
            return null;
        }
        return (net.minecraft.world.level.block.entity.BlockEntityTicker<T>)
                (net.minecraft.world.level.block.entity.BlockEntityTicker<EntiteFondation>) EntiteFondation::tickServeur;
    }

    @Override
    public void setPlacedBy(Level niveau, BlockPos pos, BlockState etat, LivingEntity poseur, ItemStack pile) {
        super.setPlacedBy(niveau, pos, etat, poseur, pile);
        if (!niveau.isClientSide() && niveau.getBlockEntity(pos) instanceof EntiteFondation f) {
            f.fonderSiBesoin(niveau);
            if (poseur instanceof ServerPlayer chef) {
                f.definirFondateur(chef.getUUID());
            }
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
            if (sp.isShiftKeyDown()) {
                fiche(serveur, pos, f, sp);
            } else {
                f.mettreAJourNiveau(serveur);
                sp.openMenu(new net.minecraft.world.SimpleMenuProvider((id, inventaire, j) -> new MenuConseil(id, inventaire, f),
                        Component.translatable("container.terresoubliees.conseil", f.nom())));
            }
        }
        return InteractionResult.SUCCESS;
    }

    private static void recruter(ServerLevel niveau, BlockPos pos, EntiteFondation f, ServerPlayer joueur, ItemStack pain) {
        f.fonderSiBesoin(niveau);
        f.definirFondateur(joueur.getUUID());
        int population = f.habitants(niveau).size();
        int capacite = f.capacite() + ModCompetences.bonusPopulation(joueur);
        if (population >= capacite) {
            joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.plein", capacite)
                    .withStyle(ChatFormatting.RED));
            return;
        }
        int cout = ModCompetences.coutRecrutement(joueur);
        if (f.effet("marche") > 0) {
            cout = Math.max(1, cout - 1); // le marché attire les voyageurs : un pain de moins
        }
        if (f.aRecherche(fr.terresoubliees.technology.Recherche.MARCHES)) {
            cout = Math.max(1, cout - 1);
        }
        if (pain.getCount() < cout && !joueur.getAbilities().instabuild) {
            joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.prix", cout)
                    .withStyle(ChatFormatting.RED));
            return;
        }
        Habitant h = ModHabitants.HABITANT.get().create(niveau, EntitySpawnReason.MOB_SUMMONED);
        if (h == null) {
            return;
        }
        h.snapTo(pos.getX() + 0.5, pos.getY() + 1.0, pos.getZ() + 0.5, niveau.getRandom().nextFloat() * 360.0F, 0.0F);
        h.rejoindre(pos, Metier.SANS_METIER);
        niveau.addFreshEntity(h);
        if (!joueur.getAbilities().instabuild) {
            pain.shrink(cout);
        }
        niveau.playSound(null, pos, SoundEvents.VILLAGER_YES, SoundSource.NEUTRAL, 1.0F, 1.0F);
        joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.recrue", h.nom(), f.nom(),
                Metier.SANS_METIER.nom()).withStyle(ChatFormatting.GREEN));
        joueur.sendSystemMessage(Component.translatable("message.terresoubliees.habitant.outils").withStyle(ChatFormatting.GRAY));
        ModCompetences.gagner(joueur, Branche.COMMANDEMENT, 20);
        f.mettreAJourNiveau(niveau);
    }

    /** Fiche du village envoyée au joueur (aussi utilisée par la commande /village info). */
    public static void fiche(ServerLevel niveau, BlockPos pos, EntiteFondation f, ServerPlayer joueur) {
        f.fonderSiBesoin(niveau);
        f.mettreAJourNiveau(niveau);
        Container stockage = Stockage.autour(niveau, pos);
        List<Habitant> habitants = f.habitants(niveau);
        Component stock = stockage == null
                ? Component.translatable("message.terresoubliees.village.sans_stockage").withStyle(ChatFormatting.RED)
                : Component.translatable("message.terresoubliees.village.stock",
                        Stockage.compter(stockage, p -> p.is(ItemTags.LOGS)), Stockage.compter(stockage, Stockage::nourriture));
        joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.titre", f.nom())
                .withStyle(ChatFormatting.GOLD, ChatFormatting.BOLD));
        joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.niveau",
                Component.translatable("niveau.terresoubliees." + f.niveauVillage())));
        joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.population",
                habitants.size(), f.capacite() + ModCompetences.bonusPopulation(joueur)));
        joueur.sendSystemMessage(stock);
        if (f.batiments().isEmpty()) {
            joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.aucun_batiment").withStyle(ChatFormatting.GRAY));
        } else {
            Map<String, Integer> compte = new LinkedHashMap<>();
            f.batiments().forEach(b -> compte.merge(b.plan(), 1, Integer::sum));
            MutableComponent liste = Component.empty();
            compte.forEach((plan, n) -> {
                if (!liste.getSiblings().isEmpty()) {
                    liste.append(", ");
                }
                liste.append(Component.translatable("plan.terresoubliees." + plan)).append(" × " + n);
            });
            joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.batiments", liste));
        }
        if (f.chantier() != null) {
            joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.chantier",
                    Component.translatable("plan.terresoubliees." + f.chantier().plan()), f.avancement()).withStyle(ChatFormatting.YELLOW));
            if (f.manque() != null) {
                joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.manque", new ItemStack(f.manque()).getHoverName())
                        .withStyle(ChatFormatting.RED));
            }
            if (habitants.stream().noneMatch(h -> h.metier() == Metier.MACON)) {
                joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.sans_macon").withStyle(ChatFormatting.RED));
            }
        }
        long affames = habitants.stream().filter(Habitant::affame).count();
        if (affames > 0) {
            joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.faim", affames).withStyle(ChatFormatting.RED));
        }
        int[] seuil = f.prochainSeuil();
        if (seuil != null) {
            joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.prochain", seuil[0], seuil[1])
                    .withStyle(ChatFormatting.GRAY));
            String[] exige = EntiteFondation.exigence(f.niveauVillage() + 1);
            if (exige != null && !f.exigencesRemplies(f.niveauVillage() + 1)) {
                var r = fr.terresoubliees.technology.Recherche.depuis(exige[0]);
                joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.prochain_recherche",
                        r == null ? Component.literal(exige[0]) : r.nom(), exige[1]).withStyle(ChatFormatting.GRAY));
            }
        }
        var enCours = f.rechercheEnCours();
        if (enCours != null) {
            joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.recherche", enCours.nom(), f.progresRecherche())
                    .withStyle(ChatFormatting.AQUA));
        }
        joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.aide", ModCompetences.coutRecrutement(joueur))
                .withStyle(ChatFormatting.GRAY));
        joueur.sendSystemMessage(Component.translatable("message.terresoubliees.village.conseil").withStyle(ChatFormatting.GRAY));
    }
}
