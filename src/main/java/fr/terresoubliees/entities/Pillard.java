package fr.terresoubliees.entities;

import com.geckolib.animatable.GeoEntity;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.object.PlayState;
import com.geckolib.constant.DefaultAnimations;
import com.geckolib.util.GeckoLibUtil;
import fr.terresoubliees.citizens.Habitant;
import java.util.EnumSet;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/**
 * Pillard des Terres Oubliées : bandit humain, la nuit dans les Hautes Terres et la Sylve des Anciens, et surtout lors
 * des raids sur les villages (voir {@link fr.terresoubliees.village.Raid}). Il s'en prend aux joueurs et aux habitants.
 * Pendant un raid, il marche vers la pierre de fondation du village qu'il attaque.
 */
public class Pillard extends Monster implements GeoEntity {
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    /** Pierre de fondation du village attaqué, ou null hors raid. */
    private BlockPos cibleRaid;

    public Pillard(EntityType<? extends Pillard> type, Level niveau) {
        super(type, niveau);
        this.xpReward = 8;
    }

    public static AttributeSupplier.Builder attributs() {
        return Monster.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH, 24.0)
                .add(Attributes.MOVEMENT_SPEED, 0.3)
                .add(Attributes.ATTACK_DAMAGE, 5.0)
                .add(Attributes.FOLLOW_RANGE, 32.0)
                .add(Attributes.ARMOR, 3.0);
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        ajouterAttaque();
        this.goalSelector.addGoal(4, new AllerAuVillage(this));
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.9));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 8.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this).setAlertOthers());
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
        this.targetSelector.addGoal(3, new NearestAttackableTargetGoal<>(this, Habitant.class, false));
    }

    /** Attaque au corps à corps ; l'archer la remplace par le tir. */
    protected void ajouterAttaque() {
        this.goalSelector.addGoal(3, new MeleeAttackGoal(this, 1.15, false));
    }

    public void definirCibleRaid(BlockPos pos) {
        this.cibleRaid = pos;
        if (pos != null) {
            setPersistenceRequired();
        }
    }

    public BlockPos cibleRaid() {
        return cibleRaid;
    }

    @Override
    public boolean doHurtTarget(ServerLevel niveau, Entity cible) {
        triggerAnim("attaque", "coup");
        return super.doHurtTarget(niveau, cible);
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput sortie) {
        super.addAdditionalSaveData(sortie);
        if (cibleRaid != null) {
            sortie.store("CibleRaid", BlockPos.CODEC, cibleRaid);
        }
    }

    @Override
    protected void readAdditionalSaveData(ValueInput entree) {
        super.readAdditionalSaveData(entree);
        cibleRaid = entree.read("CibleRaid", BlockPos.CODEC).orElse(null);
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controleurs) {
        controleurs.add(DefaultAnimations.genericWalkIdleController());
        controleurs.add(new AnimationController<>("attaque", etat -> PlayState.STOP)
                .triggerableAnim("coup", DefaultAnimations.ATTACK_SWING)
                .triggerableAnim("tir", Animations.TIR));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return cache;
    }

    /** Pendant un raid : marcher vers le village tant qu'aucune cible n'est en vue. */
    static class AllerAuVillage extends Goal {
        private final Pillard pillard;

        AllerAuVillage(Pillard pillard) {
            this.pillard = pillard;
            setFlags(EnumSet.of(Flag.MOVE));
        }

        @Override
        public boolean canUse() {
            return pillard.cibleRaid != null && pillard.getTarget() == null
                    && pillard.blockPosition().distSqr(pillard.cibleRaid) > 36.0;
        }

        @Override
        public boolean canContinueToUse() {
            return canUse() && !pillard.getNavigation().isDone();
        }

        @Override
        public void start() {
            BlockPos p = pillard.cibleRaid;
            pillard.getNavigation().moveTo(p.getX() + 0.5, p.getY(), p.getZ() + 0.5, 1.0);
        }
    }
}
