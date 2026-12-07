package fr.terresoubliees.items;

import fr.terresoubliees.core.TerresOubliees;
import net.minecraft.core.Holder;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/**
 * Bonus des sets complets : quand un joueur porte les quatre pièces d'un même set, il reçoit son effet
 * (renouvelé chaque seconde, sans particules). Liste des bonus : voir {@code outils/armures/donnees.py}.
 */
@EventBusSubscriber(modid = TerresOubliees.MODID)
public final class BonusArmures {
    private static final EquipmentSlot[] EMPLACEMENTS = {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS,
            EquipmentSlot.FEET};

    private BonusArmures() {}

    /** Identifiant du set porté en entier, ou null. */
    public static String setComplet(Player joueur) {
        String set = null;
        for (EquipmentSlot e : EMPLACEMENTS) {
            if (!(joueur.getItemBySlot(e).getItem() instanceof ArmureGeo piece)) {
                return null;
            }
            if (set == null) {
                set = piece.set();
            } else if (!set.equals(piece.set())) {
                return null;
            }
        }
        return set;
    }

    @SubscribeEvent
    static void chaqueTick(PlayerTickEvent.Post evenement) {
        Player joueur = evenement.getEntity();
        if (joueur.level().isClientSide()) {
            return;
        }
        String set = setComplet(joueur);
        if (set == null) {
            return;
        }
        if (set.equals("glaciaire")) {
            joueur.setTicksFrozen(0); // insensible au gel, même dans la neige poudreuse
        }
        if (joueur.tickCount % 20 != 0) {
            return;
        }
        switch (set) {
            case "mithril" -> effet(joueur, MobEffects.SPEED, 0);
            case "adamantite" -> effet(joueur, MobEffects.RESISTANCE, 0);
            case "volcanique" -> effet(joueur, MobEffects.FIRE_RESISTANCE, 0);
            case "forestiere" -> {
                if (joueur.tickCount % 100 == 0 && joueur.getHealth() < joueur.getMaxHealth()) {
                    joueur.heal(1.0F);
                }
            }
            case "marecageuse" -> joueur.removeEffect(MobEffects.POISON);
            case "desertique" -> joueur.removeEffect(MobEffects.HUNGER);
            case "cotiere" -> effet(joueur, MobEffects.WATER_BREATHING, 0);
            case "corrompue" -> effet(joueur, MobEffects.NIGHT_VISION, 0);
            case "runique" -> effet(joueur, MobEffects.STRENGTH, 0);
            case "sacree" -> effet(joueur, MobEffects.REGENERATION, 0);
            case "ancienne" -> {
                effet(joueur, MobEffects.NIGHT_VISION, 0);
                joueur.removeEffect(MobEffects.DARKNESS);
            }
            case "ultime" -> {
                effet(joueur, MobEffects.STRENGTH, 0);
                effet(joueur, MobEffects.RESISTANCE, 0);
                effet(joueur, MobEffects.FIRE_RESISTANCE, 0);
            }
            case "garde_royale" -> effet(joueur, MobEffects.HERO_OF_THE_VILLAGE, 0);
            case "explorateur" -> {
                effet(joueur, MobEffects.SPEED, 0);
                effet(joueur, MobEffects.JUMP_BOOST, 0);
            }
            case "sorcier" -> effet(joueur, MobEffects.SLOW_FALLING, 0);
            case "tempete" -> effet(joueur, MobEffects.SPEED, 1);
            default -> { }
        }
    }

    private static void effet(Player joueur, Holder<MobEffect> effet, int niveau) {
        // la vision nocturne clignote sous 10 secondes : durée plus longue pour elle
        int duree = effet.equals(MobEffects.NIGHT_VISION) ? 260 : 60;
        joueur.addEffect(new MobEffectInstance(effet, duree, niveau, true, false, true));
    }
}
