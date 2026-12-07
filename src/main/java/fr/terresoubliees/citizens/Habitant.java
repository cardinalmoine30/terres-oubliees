package fr.terresoubliees.citizens;

import com.geckolib.animatable.GeoEntity;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.object.PlayState;
import com.geckolib.constant.DefaultAnimations;
import com.geckolib.util.GeckoLibUtil;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.Containers;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/**
 * Habitant d'un village : une vraie entité avec un nom, un métier, un village de rattachement et un sac.
 * <p>Prototype de la phase 1 : le bûcheron abat les arbres du territoire et rapporte le bois au stockage du village
 * ({@link TravailBucheron}). Les besoins, l'humeur, la santé et les autres métiers arrivent en phase 3.
 */
public class Habitant extends PathfinderMob implements GeoEntity {
    /** Taille du sac de l'habitant. */
    public static final int SAC = 9;

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private final SimpleContainer sac = new SimpleContainer(SAC);
    private String nom;
    private Metier metier = Metier.SANS_METIER;
    private BlockPos village;

    public Habitant(EntityType<? extends Habitant> type, Level niveau) {
        super(type, niveau);
        this.nom = Noms.prenom(niveau.getRandom());
        setPersistenceRequired();
        majNom();
    }

    public static AttributeSupplier.Builder attributs() {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 20.0)
                .add(Attributes.MOVEMENT_SPEED, 0.3)
                .add(Attributes.FOLLOW_RANGE, 32.0);
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new TravailBucheron(this));
        this.goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 0.6));
        this.goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 6.0F));
        this.goalSelector.addGoal(7, new RandomLookAroundGoal(this));
    }

    // ------------------------------------------------------------------ village et métier

    /** Rattache l'habitant à un village (position de sa pierre de fondation) avec un métier. */
    public void rejoindre(BlockPos fondation, Metier nouveauMetier) {
        this.village = fondation.immutable();
        this.metier = nouveauMetier;
        majNom();
    }

    public BlockPos village() {
        return village;
    }

    public Metier metier() {
        return metier;
    }

    public String nom() {
        return nom;
    }

    private void majNom() {
        setCustomName(Component.literal(nom).append(" · ").append(metier.nom()));
        setCustomNameVisible(true);
    }

    // ------------------------------------------------------------------ sac

    public SimpleContainer sac() {
        return sac;
    }

    /** Met un objet dans le sac ; ce qui ne rentre pas tombe aux pieds de l'habitant. */
    public void ramasser(ItemStack pile) {
        ItemStack reste = sac.addItem(pile);
        if (!reste.isEmpty()) {
            spawnAtLocation((net.minecraft.server.level.ServerLevel) level(), reste);
        }
    }

    public int nombreBuches() {
        int n = 0;
        for (ItemStack p : sac.getItems()) {
            if (p.is(ItemTags.LOGS)) {
                n += p.getCount();
            }
        }
        return n;
    }

    // ------------------------------------------------------------------ interactions

    @Override
    protected InteractionResult mobInteract(Player joueur, InteractionHand main) {
        if (joueur instanceof ServerPlayer sp) {
            Component lieu = village == null
                    ? Component.translatable("message.terresoubliees.habitant.vagabond")
                    : Component.translatable("message.terresoubliees.habitant.village", village.getX(), village.getY(), village.getZ());
            sp.sendSystemMessage(Component.translatable("message.terresoubliees.habitant.fiche", nom, metier.nom(), lieu,
                    nombreBuches()));
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    public void die(DamageSource cause) {
        super.die(cause);
        if (!level().isClientSide()) {
            Containers.dropContents(level(), this, sac);
        }
    }

    @Override
    public boolean removeWhenFarAway(double distance) {
        return false;
    }

    // ------------------------------------------------------------------ sauvegarde

    @Override
    protected void addAdditionalSaveData(ValueOutput sortie) {
        super.addAdditionalSaveData(sortie);
        sortie.putString("Nom", nom);
        sortie.putString("Metier", metier.id());
        if (village != null) {
            sortie.putIntArray("Village", new int[] {village.getX(), village.getY(), village.getZ()});
        }
        sac.storeAsItemList(sortie.list("Sac", ItemStack.CODEC));
    }

    @Override
    protected void readAdditionalSaveData(ValueInput entree) {
        super.readAdditionalSaveData(entree);
        nom = entree.getStringOr("Nom", nom);
        metier = Metier.depuis(entree.getStringOr("Metier", Metier.SANS_METIER.id()));
        village = entree.getIntArray("Village").filter(a -> a.length == 3).map(a -> new BlockPos(a[0], a[1], a[2])).orElse(null);
        sac.fromItemList(entree.listOrEmpty("Sac", ItemStack.CODEC));
        majNom();
    }

    // ------------------------------------------------------------------ animations GeckoLib

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controleurs) {
        controleurs.add(DefaultAnimations.genericWalkIdleController());
        controleurs.add(new AnimationController<>("Travail", etat -> PlayState.STOP)
                .triggerableAnim("coupe", DefaultAnimations.ATTACK_SWING));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return cache;
    }
}
