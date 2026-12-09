package fr.terresoubliees.entities;

import com.geckolib.animatable.GeoEntity;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.object.PlayState;
import com.geckolib.constant.DefaultAnimations;
import com.geckolib.util.GeckoLibUtil;
import fr.terresoubliees.citizens.Habitant;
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
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.AABB;

/**
 * Le Roi Revenant, maître de la crypte du Roi Oublié : premier boss des Terres Oubliées.
 * <ul>
 *   <li>Barre de vie violette pour les joueurs proches ; ne disparaît jamais.</li>
 *   <li>Coup lourd : une attaque sur trois frappe tout autour de lui et repousse.</li>
 *   <li>Deuxième phase, à la moitié de sa vie : il appelle trois revenants et devient plus rapide.</li>
 * </ul>
 * Butin : la Lame du Roi Oublié, du mithril et des émeraudes (table de butin).
 */
public class RoiRevenant extends Monster implements GeoEntity {
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private final ServerBossEvent barre = new ServerBossEvent(java.util.UUID.randomUUID(), Component.translatable("entity.terresoubliees.roi_revenant"),
            BossEvent.BossBarColor.PURPLE, BossEvent.BossBarOverlay.NOTCHED_10);
    private boolean phaseDeux;
    private int coups;

    public RoiRevenant(EntityType<? extends RoiRevenant> type, Level niveau) {
        super(type, niveau);
        this.xpReward = 150;
        setPersistenceRequired();
    }

    public static AttributeSupplier.Builder attributs() {
        return Monster.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH, 300.0)
                .add(Attributes.MOVEMENT_SPEED, 0.26)
                .add(Attributes.ATTACK_DAMAGE, 12.0)
                .add(Attributes.ATTACK_KNOCKBACK, 1.0)
                .add(Attributes.FOLLOW_RANGE, 40.0)
                .add(Attributes.ARMOR, 12.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0);
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(3, new MeleeAttackGoal(this, 1.0, true));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 16.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, false));
        this.targetSelector.addGoal(3, new NearestAttackableTargetGoal<>(this, Habitant.class, false));
    }

    @Override
    public boolean removeWhenFarAway(double distance) {
        return false;
    }

    @Override
    protected void customServerAiStep(ServerLevel niveau) {
        super.customServerAiStep(niveau);
        barre.setProgress(getHealth() / getMaxHealth());
        if (!phaseDeux && getHealth() <= getMaxHealth() / 2) {
            phaseDeux = true;
            appelerLaGarde(niveau);
        }
    }

    private void appelerLaGarde(ServerLevel niveau) {
        triggerAnim("attaque", "invocation");
        addEffect(new MobEffectInstance(MobEffects.SPEED, 20 * 60 * 10, 0));
        addEffect(new MobEffectInstance(MobEffects.RESISTANCE, 20 * 8, 1));
        niveau.playSound(null, blockPosition(), SoundEvents.WITHER_SPAWN, SoundSource.HOSTILE, 0.6F, 0.7F);
        for (ServerPlayer j : niveau.getEntitiesOfClass(ServerPlayer.class, getBoundingBox().inflate(32))) {
            j.sendSystemMessage(Component.translatable("message.terresoubliees.roi_revenant.garde").withStyle(ChatFormatting.DARK_PURPLE));
        }
        for (int i = 0; i < 3; i++) {
            double angle = i * Math.PI * 2 / 3;
            BlockPos pos = BlockPos.containing(getX() + Math.cos(angle) * 3, getY(), getZ() + Math.sin(angle) * 3);
            Revenant garde = ModCreatures.REVENANT.get().create(niveau, EntitySpawnReason.MOB_SUMMONED);
            if (garde != null) {
                garde.snapTo(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, getYRot(), 0.0F);
                garde.setPersistenceRequired();
                garde.setTarget(getTarget());
                niveau.addFreshEntity(garde);
                niveau.sendParticles(ParticleTypes.SOUL, garde.getX(), garde.getY() + 1, garde.getZ(), 20, 0.3, 0.6, 0.3, 0.02);
            }
        }
    }

    @Override
    public boolean doHurtTarget(ServerLevel niveau, Entity cible) {
        boolean touche = super.doHurtTarget(niveau, cible);
        if (++coups % 3 == 0) {
            triggerAnim("attaque", "lourd");
            AABB zone = getBoundingBox().inflate(3.0, 1.0, 3.0);
            for (LivingEntity autre : niveau.getEntitiesOfClass(LivingEntity.class, zone, e -> e != this && !(e instanceof Revenant))) {
                autre.hurtServer(niveau, damageSources().mobAttack(this), 8.0F);
                double dx = autre.getX() - getX();
                double dz = autre.getZ() - getZ();
                double d = Math.max(0.1, Math.sqrt(dx * dx + dz * dz));
                autre.push(dx / d * 1.2, 0.45, dz / d * 1.2);
            }
            niveau.sendParticles(ParticleTypes.SWEEP_ATTACK, getX(), getY() + 1, getZ(), 6, 1.5, 0.2, 1.5, 0.0);
            niveau.playSound(null, blockPosition(), SoundEvents.ANVIL_LAND, SoundSource.HOSTILE, 0.7F, 0.5F);
        } else {
            triggerAnim("attaque", "coup");
        }
        return touche;
    }

    @Override
    public void startSeenByPlayer(ServerPlayer joueur) {
        super.startSeenByPlayer(joueur);
        barre.addPlayer(joueur);
    }

    @Override
    public void stopSeenByPlayer(ServerPlayer joueur) {
        super.stopSeenByPlayer(joueur);
        barre.removePlayer(joueur);
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput sortie) {
        super.addAdditionalSaveData(sortie);
        sortie.putBoolean("PhaseDeux", phaseDeux);
    }

    @Override
    protected void readAdditionalSaveData(ValueInput entree) {
        super.readAdditionalSaveData(entree);
        phaseDeux = entree.getBooleanOr("PhaseDeux", false);
        barre.setProgress(getHealth() / getMaxHealth());
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controleurs) {
        controleurs.add(DefaultAnimations.genericWalkIdleController());
        controleurs.add(new AnimationController<>("attaque", etat -> PlayState.STOP)
                .triggerableAnim("coup", DefaultAnimations.ATTACK_SWING)
                .triggerableAnim("lourd", Animations.COUP_LOURD)
                .triggerableAnim("invocation", Animations.INVOCATION));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return cache;
    }
}
