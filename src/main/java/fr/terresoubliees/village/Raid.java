package fr.terresoubliees.village;

import fr.terresoubliees.citizens.Habitant;
import fr.terresoubliees.citizens.Metier;
import fr.terresoubliees.entities.ModCreatures;
import fr.terresoubliees.entities.Pillard;
import fr.terresoubliees.production.Stockage;
import fr.terresoubliees.skills.Branche;
import fr.terresoubliees.skills.ModCompetences;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.BossEvent;
import net.minecraft.world.Container;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.levelgen.Heightmap;

/**
 * Raid de pillards sur un village (GDD, section 23 « Raids de bandits »).
 * <p>Une bande de 2 à 8 pillards (un tiers d'archers) apparaît à une trentaine de blocs de la pierre de fondation et
 * marche sur le village. Une barre de progression montre les pillards restants aux joueurs proches. Avec une tour de
 * guet, les gardes sont prévenus (Force et Résistance pendant le raid).
 * <ul>
 *   <li>Victoire (tous les pillards vaincus) : une émeraude par pillard dans le coffre du village, compétence
 *   Commandement pour les joueurs présents.</li>
 *   <li>Fuite (au lever du jour ou après 6 minutes) : les pillards emportent jusqu'à 6 provisions du coffre.</li>
 * </ul>
 * Le raid n'existe que tant que le village est chargé ; il ne rend jamais la progression impossible.
 */
public class Raid {
    public static final int DUREE_MAX = 20 * 60 * 6;
    private static final int PILLAGE = 6;

    private final List<UUID> pillards = new ArrayList<>();
    private final ServerBossEvent barre;
    private final int total;
    private int age;
    /** Raid lancé de nuit : les pillards fuient au lever du jour. Lancé de jour (commande) : seule la durée compte. */
    private boolean deNuit;

    private Raid(int total, Component titre) {
        this.total = total;
        this.barre = new ServerBossEvent(UUID.randomUUID(), titre, BossEvent.BossBarColor.RED, BossEvent.BossBarOverlay.PROGRESS);
    }

    public int total() {
        return total;
    }

    /** Lance un raid sur ce village ; renvoie null si aucun pillard n'a pu apparaître. */
    public static Raid lancer(ServerLevel niveau, EntiteFondation f) {
        BlockPos centre = f.getBlockPos();
        int population = f.habitants(niveau).size();
        int nombre = Math.min(8, 2 + population / 2);
        Raid raid = new Raid(nombre, Component.translatable("raid.terresoubliees.titre", f.nom()));
        raid.deNuit = fr.terresoubliees.world.Temps.nuit(niveau);
        double angle = niveau.getRandom().nextDouble() * Math.PI * 2;
        for (int i = 0; i < nombre; i++) {
            double a = angle + (niveau.getRandom().nextDouble() - 0.5) * 0.6;
            double d = 24 + niveau.getRandom().nextInt(9);
            int x = centre.getX() + (int) Math.round(Math.cos(a) * d);
            int z = centre.getZ() + (int) Math.round(Math.sin(a) * d);
            int y = niveau.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
            EntityType<? extends Pillard> type = i % 3 == 2 ? ModCreatures.PILLARD_ARCHER.get() : ModCreatures.PILLARD.get();
            Pillard p = type.create(niveau, EntitySpawnReason.EVENT);
            if (p == null) {
                continue;
            }
            p.snapTo(x + 0.5, y, z + 0.5, niveau.getRandom().nextFloat() * 360.0F, 0.0F);
            p.definirCibleRaid(centre);
            niveau.addFreshEntity(p);
            raid.pillards.add(p.getUUID());
        }
        if (raid.pillards.isEmpty()) {
            return null;
        }
        f.annoncer(niveau, Component.translatable("raid.terresoubliees.debut", f.nom(), raid.pillards.size())
                .withStyle(ChatFormatting.RED, ChatFormatting.BOLD));
        niveau.playSound(null, centre, SoundEvents.BELL_BLOCK, SoundSource.BLOCKS, 2.0F, 0.8F);
        if (f.effet("defense") > 0) {
            int force = f.aRecherche(fr.terresoubliees.technology.Recherche.TOURS) ? 1 : 0; // tours renforcées : niveau II
            for (Habitant h : f.habitants(niveau)) {
                if (h.metier() == Metier.GARDE) {
                    h.addEffect(new MobEffectInstance(MobEffects.STRENGTH, DUREE_MAX, force));
                    h.addEffect(new MobEffectInstance(MobEffects.RESISTANCE, DUREE_MAX, force));
                }
            }
            f.annoncer(niveau, Component.translatable("raid.terresoubliees.tour").withStyle(ChatFormatting.GOLD));
        }
        raid.mettreAJour(niveau, f);
        return raid;
    }

    private int vivants(ServerLevel niveau) {
        int n = 0;
        for (UUID id : pillards) {
            Entity e = niveau.getEntity(id);
            if (e != null && e.isAlive()) {
                n++;
            }
        }
        return n;
    }

    private void mettreAJour(ServerLevel niveau, EntiteFondation f) {
        int restants = vivants(niveau);
        barre.setProgress(pillards.isEmpty() ? 0.0F : (float) restants / pillards.size());
        for (ServerPlayer j : niveau.players()) {
            if (j.blockPosition().distSqr(f.getBlockPos()) <= 80 * 80) {
                barre.addPlayer(j);
            } else {
                barre.removePlayer(j);
            }
        }
    }

    /** Toutes les secondes ; renvoie faux quand le raid est terminé. */
    public boolean tick(ServerLevel niveau, EntiteFondation f) {
        age += 20;
        mettreAJour(niveau, f);
        if (vivants(niveau) == 0) {
            victoire(niveau, f);
            return false;
        }
        if (age >= DUREE_MAX || (deNuit && age > 1200 && !fr.terresoubliees.world.Temps.nuit(niveau))) {
            fuite(niveau, f);
            return false;
        }
        return true;
    }

    private void victoire(ServerLevel niveau, EntiteFondation f) {
        barre.removeAllPlayers();
        int recompense = pillards.size();
        Container coffre = Stockage.autour(niveau, f.getBlockPos());
        ItemStack reste = new ItemStack(Items.EMERALD, recompense);
        if (coffre != null) {
            reste = Stockage.inserer(coffre, reste);
        }
        if (!reste.isEmpty()) {
            BlockPos p = f.getBlockPos().above();
            net.minecraft.world.entity.item.ItemEntity e = new net.minecraft.world.entity.item.ItemEntity(niveau,
                    p.getX() + 0.5, p.getY() + 0.5, p.getZ() + 0.5, reste);
            niveau.addFreshEntity(e);
        }
        f.annoncer(niveau, Component.translatable("raid.terresoubliees.victoire", f.nom(), recompense)
                .withStyle(ChatFormatting.GREEN, ChatFormatting.BOLD));
        niveau.playSound(null, f.getBlockPos(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.BLOCKS, 0.8F, 1.0F);
        for (Habitant h : f.habitants(niveau)) {
            niveau.sendParticles(ParticleTypes.HAPPY_VILLAGER, h.getX(), h.getY() + 2.0, h.getZ(), 5, 0.3, 0.3, 0.3, 0.0);
        }
        for (ServerPlayer j : niveau.players()) {
            if (j.blockPosition().distSqr(f.getBlockPos()) <= 64 * 64) {
                ModCompetences.gagner(j, Branche.COMMANDEMENT, 20);
            }
        }
    }

    private void fuite(ServerLevel niveau, EntiteFondation f) {
        barre.removeAllPlayers();
        for (UUID id : pillards) {
            Entity e = niveau.getEntity(id);
            if (e != null && e.isAlive()) {
                niveau.sendParticles(ParticleTypes.POOF, e.getX(), e.getY() + 1, e.getZ(), 10, 0.3, 0.5, 0.3, 0.02);
                e.discard();
            }
        }
        Container coffre = Stockage.autour(niveau, f.getBlockPos());
        int emportes = 0;
        if (coffre != null) {
            emportes = Stockage.prendre(coffre, Stockage::nourriture, PILLAGE).getCount();
        }
        f.annoncer(niveau, Component.translatable("raid.terresoubliees.fuite", f.nom(), emportes).withStyle(ChatFormatting.GOLD));
    }

    /** Fin forcée (village déchargé ou pierre détruite). */
    public void arreter() {
        barre.removeAllPlayers();
    }
}
