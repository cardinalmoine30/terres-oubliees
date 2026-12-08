package fr.terresoubliees.skills;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import fr.terresoubliees.core.TerresOubliees;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import java.util.function.Supplier;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.attachment.AttachmentType;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.TradeWithVillagerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

/**
 * Compétences du personnage : gain d'expérience par activité, bonus passifs (modificateurs d'attributs), commande
 * {@code /competences}.
 */
@EventBusSubscriber(modid = TerresOubliees.MODID)
public final class ModCompetences {
    public static final DeferredRegister<AttachmentType<?>> ATTACHEMENTS =
            DeferredRegister.create(NeoForgeRegistries.Keys.ATTACHMENT_TYPES, TerresOubliees.MODID);

    public static final Supplier<AttachmentType<Competences>> COMPETENCES = ATTACHEMENTS.register("competences",
            () -> AttachmentType.builder(() -> new Competences()).serialize(Competences.CODEC).copyOnDeath().build());

    /** Bonus par niveau. */
    public static final double COMBAT_PAR_NIVEAU = 0.25;
    public static final double ARTISANAT_PAR_NIVEAU = 0.02;
    public static final double EXPLORATION_PAR_NIVEAU = 0.01;
    public static final double COMMERCE_PAR_NIVEAU = 0.1;
    /** Distance à parcourir pour un point d'exploration. */
    private static final double BLOCS_PAR_POINT = 24.0;

    private static final Map<UUID, Vec3> DERNIERE_POSITION = new HashMap<>();
    private static final Map<UUID, Double> DISTANCE = new HashMap<>();

    private ModCompetences() {}

    public static void enregistrer(IEventBus busMod) {
        ATTACHEMENTS.register(busMod);
    }

    // ------------------------------------------------------------------ accès

    public static Competences de(ServerPlayer joueur) {
        return joueur.getData(COMPETENCES);
    }

    public static int niveau(ServerPlayer joueur, Branche b) {
        return de(joueur).niveau(b);
    }

    /** Pains demandés pour recruter un habitant (3, puis 2 au niveau 5 et 1 au niveau 12 de commandement). */
    public static int coutRecrutement(ServerPlayer joueur) {
        int n = niveau(joueur, Branche.COMMANDEMENT);
        return n >= 12 ? 1 : n >= 5 ? 2 : 3;
    }

    /** Habitants supplémentaires qu'un chef peut accueillir dans son village (+1 tous les 5 niveaux). */
    public static int bonusPopulation(ServerPlayer joueur) {
        return niveau(joueur, Branche.COMMANDEMENT) / 5;
    }

    /** Donne de l'expérience ; annonce le nouveau niveau et met les bonus à jour. */
    public static void gagner(ServerPlayer joueur, Branche b, int points) {
        if (points <= 0) {
            return;
        }
        int nouveau = de(joueur).ajouter(b, points);
        if (nouveau > 0) {
            joueur.sendSystemMessage(Component.translatable("message.terresoubliees.competences.niveau", b.nom(), nouveau)
                    .withStyle(ChatFormatting.AQUA));
            joueur.level().playSound(null, joueur.blockPosition(), SoundEvents.PLAYER_LEVELUP, SoundSource.PLAYERS, 0.6F, 1.3F);
            appliquer(joueur);
        }
    }

    // ------------------------------------------------------------------ bonus

    private static Identifier id(String nom) {
        return Identifier.fromNamespaceAndPath(TerresOubliees.MODID, "competence_" + nom);
    }

    private static void modificateur(ServerPlayer joueur, Holder<Attribute> attribut, String nom, double valeur,
            AttributeModifier.Operation operation) {
        AttributeInstance a = joueur.getAttribute(attribut);
        if (a == null) {
            return;
        }
        if (valeur <= 0) {
            a.removeModifier(id(nom));
        } else {
            a.addOrUpdateTransientModifier(new AttributeModifier(id(nom), valeur, operation));
        }
    }

    public static void appliquer(ServerPlayer joueur) {
        Competences c = de(joueur);
        modificateur(joueur, Attributes.ATTACK_DAMAGE, "combat", c.niveau(Branche.COMBAT) * COMBAT_PAR_NIVEAU,
                AttributeModifier.Operation.ADD_VALUE);
        modificateur(joueur, Attributes.BLOCK_BREAK_SPEED, "artisanat", c.niveau(Branche.ARTISANAT) * ARTISANAT_PAR_NIVEAU,
                AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        modificateur(joueur, Attributes.MOVEMENT_SPEED, "exploration", c.niveau(Branche.EXPLORATION) * EXPLORATION_PAR_NIVEAU,
                AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        modificateur(joueur, Attributes.LUCK, "commerce", c.niveau(Branche.COMMERCE) * COMMERCE_PAR_NIVEAU,
                AttributeModifier.Operation.ADD_VALUE);
    }

    private static Component bonus(ServerPlayer joueur, Branche b, int n) {
        String cle = "competence.terresoubliees.bonus." + b.id();
        return switch (b) {
            case COMBAT -> Component.translatable(cle, String.format("%.2f", n * COMBAT_PAR_NIVEAU));
            case ARTISANAT -> Component.translatable(cle, Math.round(n * ARTISANAT_PAR_NIVEAU * 100));
            case EXPLORATION -> Component.translatable(cle, Math.round(n * EXPLORATION_PAR_NIVEAU * 100));
            case COMMANDEMENT -> Component.translatable(cle, coutRecrutement(joueur), bonusPopulation(joueur));
            case COMMERCE -> Component.translatable(cle, String.format("%.1f", n * COMMERCE_PAR_NIVEAU));
        };
    }

    // ------------------------------------------------------------------ sources d'expérience

    @SubscribeEvent
    static void connexion(PlayerEvent.PlayerLoggedInEvent e) {
        if (e.getEntity() instanceof ServerPlayer j) {
            appliquer(j);
        }
    }

    @SubscribeEvent
    static void reapparition(PlayerEvent.PlayerRespawnEvent e) {
        if (e.getEntity() instanceof ServerPlayer j) {
            appliquer(j);
        }
    }

    @SubscribeEvent
    static void mort(LivingDeathEvent e) {
        LivingEntity victime = e.getEntity();
        if (e.getSource().getEntity() instanceof ServerPlayer j && victime != j) {
            gagner(j, Branche.COMBAT, (int) Math.max(2, Math.min(200, victime.getMaxHealth())));
        }
    }

    @SubscribeEvent
    static void fabrication(PlayerEvent.ItemCraftedEvent e) {
        if (e.getEntity() instanceof ServerPlayer j) {
            gagner(j, Branche.ARTISANAT, Math.max(1, e.getCrafting().getCount()));
        }
    }

    @SubscribeEvent
    static void fonte(PlayerEvent.ItemSmeltedEvent e) {
        if (e.getEntity() instanceof ServerPlayer j) {
            gagner(j, Branche.ARTISANAT, Math.max(1, e.getAmountRemoved()));
        }
    }

    @SubscribeEvent
    static void commerce(TradeWithVillagerEvent e) {
        if (e.getEntity() instanceof ServerPlayer j) {
            gagner(j, Branche.COMMERCE, 8);
        }
    }

    @SubscribeEvent
    static void deplacement(PlayerTickEvent.Post e) {
        if (!(e.getEntity() instanceof ServerPlayer j) || j.tickCount % 40 != 0 || j.isSpectator()) {
            return;
        }
        Vec3 ici = j.position();
        Vec3 avant = DERNIERE_POSITION.put(j.getUUID(), ici);
        if (avant == null) {
            return;
        }
        double d = Math.hypot(ici.x - avant.x, ici.z - avant.z);
        if (d > 60) {
            return; // téléportation ou changement de dimension : ne compte pas
        }
        double total = DISTANCE.getOrDefault(j.getUUID(), 0.0) + d;
        int points = (int) (total / BLOCS_PAR_POINT);
        DISTANCE.put(j.getUUID(), total - points * BLOCS_PAR_POINT);
        gagner(j, Branche.EXPLORATION, points);
    }

    @SubscribeEvent
    static void deconnexion(PlayerEvent.PlayerLoggedOutEvent e) {
        DERNIERE_POSITION.remove(e.getEntity().getUUID());
        DISTANCE.remove(e.getEntity().getUUID());
    }

    // ------------------------------------------------------------------ commande

    @SubscribeEvent
    static void commandes(RegisterCommandsEvent e) {
        CommandDispatcher<CommandSourceStack> d = e.getDispatcher();
        d.register(Commands.literal("competences")
                .executes(ctx -> afficher(ctx.getSource(), ctx.getSource().getPlayerOrException()))
                .then(Commands.argument("joueur", EntityArgument.player())
                        .executes(ctx -> afficher(ctx.getSource(), EntityArgument.getPlayer(ctx, "joueur"))))
                .then(Commands.literal("ajouter").requires(Commands.hasPermission(Commands.LEVEL_GAMEMASTERS))
                        .then(Commands.argument("joueur", EntityArgument.player())
                                .then(Commands.argument("branche", StringArgumentType.word())
                                        .suggests((ctx, b) -> {
                                            for (Branche br : Branche.values()) {
                                                b.suggest(br.id());
                                            }
                                            return b.buildFuture();
                                        })
                                        .then(Commands.argument("points", IntegerArgumentType.integer(0, 1_000_000))
                                                .executes(ctx -> {
                                                    ServerPlayer j = EntityArgument.getPlayer(ctx, "joueur");
                                                    Branche b = Branche.depuis(StringArgumentType.getString(ctx, "branche"));
                                                    if (b == null) {
                                                        ctx.getSource().sendFailure(Component.literal("Branche inconnue"));
                                                        return 0;
                                                    }
                                                    gagner(j, b, IntegerArgumentType.getInteger(ctx, "points"));
                                                    return afficher(ctx.getSource(), j);
                                                }))))));
    }

    private static int afficher(CommandSourceStack source, ServerPlayer joueur) {
        Competences c = de(joueur);
        source.sendSuccess(() -> Component.translatable("message.terresoubliees.competences.titre", joueur.getDisplayName())
                .withStyle(ChatFormatting.AQUA, ChatFormatting.BOLD), false);
        for (Branche b : Branche.values()) {
            int n = c.niveau(b);
            Component ligne = n >= Competences.NIVEAU_MAX
                    ? Component.translatable("message.terresoubliees.competences.max", b.nom(), n, bonus(joueur, b, n))
                    : Component.translatable("message.terresoubliees.competences.ligne", b.nom(), n, c.xp(b),
                            Competences.seuil(n + 1), bonus(joueur, b, n));
            source.sendSuccess(() -> ligne, false);
        }
        return 1;
    }
}
