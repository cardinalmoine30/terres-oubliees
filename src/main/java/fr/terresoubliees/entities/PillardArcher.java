package fr.terresoubliees.entities;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.RangedAttackGoal;
import net.minecraft.world.entity.monster.RangedAttackMob;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.entity.projectile.arrow.AbstractArrow;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;

/** Pillard archer : garde ses distances et tire à l'arc (flèches ordinaires). */
public class PillardArcher extends Pillard implements RangedAttackMob {
    public PillardArcher(EntityType<? extends PillardArcher> type, Level niveau) {
        super(type, niveau);
    }

    public static AttributeSupplier.Builder attributs() {
        return Pillard.attributs().add(Attributes.MAX_HEALTH, 20.0).add(Attributes.ARMOR, 1.0);
    }

    @Override
    protected void ajouterAttaque() {
        this.goalSelector.addGoal(3, new RangedAttackGoal(this, 1.0, 30, 50, 15.0F));
    }

    @Override
    public void performRangedAttack(LivingEntity cible, float puissance) {
        if (!(level() instanceof ServerLevel niveau)) {
            return;
        }
        triggerAnim("attaque", "tir");
        ItemStack arc = new ItemStack(Items.BOW);
        AbstractArrow fleche = ProjectileUtil.getMobArrow(this, new ItemStack(Items.ARROW), puissance, arc);
        double dx = cible.getX() - getX();
        double dy = cible.getY(0.3333) - fleche.getY();
        double dz = cible.getZ() - getZ();
        double d = Math.sqrt(dx * dx + dz * dz);
        fleche.shoot(dx, dy + d * 0.2, dz, 1.6F, 14 - niveau.getDifficulty().getId() * 4);
        niveau.addFreshEntity(fleche);
        playSound(SoundEvents.SKELETON_SHOOT, 1.0F, 1.0F / (getRandom().nextFloat() * 0.4F + 0.8F));
    }
}
