package fr.terresoubliees.citizens;

import com.geckolib.animatable.GeoEntity;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.object.PlayState;
import com.geckolib.constant.DefaultAnimations;
import com.geckolib.util.GeckoLibUtil;
import fr.terresoubliees.production.Commerce;
import fr.terresoubliees.production.Production;
import fr.terresoubliees.production.Stockage;
import fr.terresoubliees.skills.Branche;
import fr.terresoubliees.skills.ModCompetences;
import fr.terresoubliees.village.EntiteFondation;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.Container;
import net.minecraft.world.Containers;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.AvoidEntityGoal;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.trading.Merchant;
import net.minecraft.world.item.trading.MerchantOffer;
import net.minecraft.world.item.trading.MerchantOffers;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

/**
 * Habitant d'un village : une vraie entité avec un nom, un métier, un village de rattachement, un sac et une faim.
 * <ul>
 *   <li>Métier donné en lui tendant un outil : hache (bûcheron), houe (fermier), épée (garde), pelle (maçon).</li>
 *   <li>Il mange une fois par jour (deux fois moins souvent si le village a un grenier), dans son sac ou dans le
 *       stockage du village ; affamé, il ne travaille plus.</li>
 *   <li>Le garde chasse les monstres du territoire ; les autres habitants les fuient.</li>
 * </ul>
 */
public class Habitant extends PathfinderMob implements GeoEntity, Merchant {
    /** Taille du sac de l'habitant. */
    public static final int SAC = 9;
    /** Durée entre deux repas (un jour de Minecraft). */
    public static final int JOUR = 24000;

    /** Métier et apparence (teint, cheveux) envoyés au client : ils choisissent le modèle et la texture. */
    private static final EntityDataAccessor<Integer> DONNEE_METIER =
            SynchedEntityData.defineId(Habitant.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> DONNEE_APPARENCE =
            SynchedEntityData.defineId(Habitant.class, EntityDataSerializers.INT);
    /** Nombre d'apparences (textures par métier), voir outils/habitants.py. */
    public static final int APPARENCES = 4;

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private final SimpleContainer sac = new SimpleContainer(SAC);
    private String nom;
    private Metier metier = Metier.SANS_METIER;
    private BlockPos village;
    private int faim;
    private boolean affame;

    public Habitant(EntityType<? extends Habitant> type, Level niveau) {
        super(type, niveau);
        this.nom = Noms.prenom(niveau.getRandom());
        this.entityData.set(DONNEE_APPARENCE, niveau.getRandom().nextInt(APPARENCES));
        setPersistenceRequired();
        majNom();
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder donnees) {
        super.defineSynchedData(donnees);
        donnees.define(DONNEE_METIER, 0);
        donnees.define(DONNEE_APPARENCE, 0);
    }

    /** Métier tel que le client le connaît (pour l'affichage). */
    public Metier metierAffiche() {
        int i = this.entityData.get(DONNEE_METIER);
        return i >= 0 && i < Metier.values().length ? Metier.values()[i] : Metier.SANS_METIER;
    }

    public int apparence() {
        return Math.floorMod(this.entityData.get(DONNEE_APPARENCE), APPARENCES);
    }

    public static AttributeSupplier.Builder attributs() {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 20.0)
                .add(Attributes.MOVEMENT_SPEED, 0.3)
                .add(Attributes.FOLLOW_RANGE, 32.0)
                .add(Attributes.ATTACK_DAMAGE, 1.0);
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(1, new MeleeAttackGoal(this, 1.15, true) {
            @Override
            public boolean canUse() {
                return metier == Metier.GARDE && super.canUse();
            }
        });
        this.goalSelector.addGoal(1, new AvoidEntityGoal<>(this, Monster.class, 8.0F, 0.9, 1.2) {
            @Override
            public boolean canUse() {
                return metier != Metier.GARDE && super.canUse();
            }
        });
        this.goalSelector.addGoal(2, new TravailBucheron(this));
        this.goalSelector.addGoal(2, new TravailFermier(this));
        this.goalSelector.addGoal(2, new TravailMacon(this));
        this.goalSelector.addGoal(2, new TravailAtelier(this));
        this.goalSelector.addGoal(3, new PatrouilleGarde(this));
        this.goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 0.6));
        this.goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 6.0F));
        this.goalSelector.addGoal(7, new RandomLookAroundGoal(this));

        this.targetSelector.addGoal(1, new HurtByTargetGoal(this) {
            @Override
            public boolean canUse() {
                return metier == Metier.GARDE && super.canUse();
            }
        });
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Monster.class, 10, true, false,
                (cible, niveau) -> metier == Metier.GARDE && dansTerritoire(cible.blockPosition())) {
            @Override
            public boolean canUse() {
                return metier == Metier.GARDE && super.canUse();
            }
        });
    }

    // ------------------------------------------------------------------ village et métier

    /** Rattache l'habitant à un village (position de sa pierre de fondation) avec un métier. */
    public void rejoindre(BlockPos fondation, Metier nouveauMetier) {
        this.village = fondation.immutable();
        this.metier = nouveauMetier;
        majNom();
    }

    public void changerMetier(Metier nouveau) {
        this.metier = nouveau;
        setTarget(null);
        getNavigation().stop();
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

    public boolean affame() {
        return affame;
    }

    /** Vrai si la position est dans le territoire du village (carré de {@link EntiteFondation#RAYON} blocs). */
    public boolean dansTerritoire(BlockPos pos) {
        return village != null && Math.abs(pos.getX() - village.getX()) <= EntiteFondation.RAYON
                && Math.abs(pos.getZ() - village.getZ()) <= EntiteFondation.RAYON;
    }

    /** Pierre de fondation du village, si elle est chargée. */
    public EntiteFondation fondation() {
        if (village == null || !level().isLoaded(village)) {
            return null;
        }
        return level().getBlockEntity(village) instanceof EntiteFondation f ? f : null;
    }

    private void majNom() {
        this.entityData.set(DONNEE_METIER, metier.ordinal());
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
        if (!reste.isEmpty() && level() instanceof ServerLevel serveur) {
            spawnAtLocation(serveur, reste);
        }
    }

    public int nombreBuches() {
        return Stockage.compter(sac, p -> p.is(ItemTags.LOGS));
    }

    /** Range tout le sac dans le stockage du village, sauf ce que le test demande de garder. */
    public void deposer(ServerLevel niveau, java.util.function.Predicate<ItemStack> garder) {
        Container stockage = village == null ? null : Stockage.autour(niveau, village);
        if (stockage == null) {
            return;
        }
        for (int i = 0; i < sac.getContainerSize(); i++) {
            ItemStack pile = sac.getItem(i);
            if (!pile.isEmpty() && !garder.test(pile)) {
                sac.setItem(i, Stockage.inserer(stockage, pile));
            }
        }
        Production.produire(niveau, fondation()); // boulangerie, scierie
    }

    // ------------------------------------------------------------------ faim

    @Override
    protected void customServerAiStep(ServerLevel niveau) {
        super.customServerAiStep(niveau);
        if (village == null) {
            return;
        }
        faim++;
        if (faim % 200 != 0) {
            return;
        }
        EntiteFondation f = fondation();
        if (f != null && faim % 600 == 0 && getHealth() < getMaxHealth() && f.effet("puits") > 0) {
            heal(1.0F); // l'eau fraîche du puits soigne peu à peu les habitants blessés
        }
        if (f != null && getHealth() < getMaxHealth() && f.aRecherche(fr.terresoubliees.technology.Recherche.MEDECINE)) {
            heal(1.0F); // médecine : un point de vie toutes les 10 secondes
        }
        appliquerRecherches(f);
        int intervalle = f != null && f.effet("grenier") > 0 ? JOUR * 2 : JOUR;
        if (f != null && f.aRecherche(fr.terresoubliees.technology.Recherche.CONSERVATION)) {
            intervalle *= 2; // conservation des vivres : on mange moitié moins souvent
        }
        if (faim >= intervalle) {
            if (manger(niveau)) {
                faim = 0;
                affame = false;
            } else {
                affame = true;
                faim = intervalle - 1200; // nouvel essai dans une minute
            }
        }
    }

    /** Bonus des recherches de défense pour les gardes (palissades : armure ; entraînement : dégâts et vie). */
    private void appliquerRecherches(EntiteFondation f) {
        boolean garde = metier == Metier.GARDE && f != null;
        bonus(net.minecraft.world.entity.ai.attributes.Attributes.ARMOR, "palissades",
                garde && f.aRecherche(fr.terresoubliees.technology.Recherche.PALISSADES) ? 4.0 : 0.0);
        bonus(net.minecraft.world.entity.ai.attributes.Attributes.ATTACK_DAMAGE, "entrainement",
                garde && f.aRecherche(fr.terresoubliees.technology.Recherche.ENTRAINEMENT) ? 3.0 : 0.0);
        bonus(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH, "entrainement_vie",
                garde && f.aRecherche(fr.terresoubliees.technology.Recherche.ENTRAINEMENT) ? 10.0 : 0.0);
    }

    private void bonus(net.minecraft.core.Holder<net.minecraft.world.entity.ai.attributes.Attribute> attribut, String nomBonus, double valeur) {
        var a = getAttribute(attribut);
        if (a == null) {
            return;
        }
        var id = net.minecraft.resources.Identifier.fromNamespaceAndPath("terresoubliees", "recherche_" + nomBonus);
        if (valeur <= 0) {
            if (a.hasModifier(id)) {
                a.removeModifier(id);
            }
        } else if (!a.hasModifier(id)) {
            a.addOrUpdateTransientModifier(new net.minecraft.world.entity.ai.attributes.AttributeModifier(id, valeur,
                    net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation.ADD_VALUE));
        }
    }

    private boolean manger(ServerLevel niveau) {
        ItemStack repas = Stockage.prendre(sac, Stockage::nourriture, 1);
        if (repas.isEmpty()) {
            Production.produire(niveau, fondation()); // la boulangerie cuit le blé avant le repas
            Container stockage = Stockage.autour(niveau, village);
            if (stockage != null) {
                repas = Stockage.prendre(stockage, Stockage::nourriture, 1);
            }
        }
        if (repas.isEmpty()) {
            return false;
        }
        niveau.playSound(null, blockPosition(), SoundEvents.PLAYER_BURP, SoundSource.NEUTRAL, 0.5F, 1.2F);
        heal(4.0F);
        return true;
    }

    // ------------------------------------------------------------------ interactions

    @Override
    protected InteractionResult mobInteract(Player joueur, InteractionHand main) {
        ItemStack tenu = joueur.getItemInHand(main);
        Metier nouveau = Metier.pourOutil(tenu);
        if (joueur instanceof ServerPlayer sp) {
            if (nouveau != null && village != null && nouveau != metier) {
                donnerOutil(sp, tenu, nouveau);
            } else if (nouveau != null && village == null) {
                sp.sendSystemMessage(Component.translatable("message.terresoubliees.habitant.vagabond").withStyle(ChatFormatting.RED));
            } else if (metier == Metier.MARCHAND && village != null && !joueur.isShiftKeyDown()) {
                commercer(sp); // accroupi : la fiche de l'habitant, comme pour les autres
            } else {
                fiche(sp);
            }
        }
        return InteractionResult.SUCCESS;
    }

    // ------------------------------------------------------------------ commerce (marchand)

    private Player commercant;
    private MerchantOffers offres;

    private void commercer(ServerPlayer joueur) {
        if (commercant != null && commercant != joueur && commercant.isAlive()) {
            joueur.sendSystemMessage(Component.translatable("message.terresoubliees.marchand.occupe", nom).withStyle(ChatFormatting.GRAY));
            return;
        }
        offres = Commerce.offres((ServerLevel) level(), fondation());
        setTradingPlayer(joueur);
        openTradingScreen(joueur, getDisplayName(), 1);
    }

    @Override
    public void setTradingPlayer(Player joueur) {
        this.commercant = joueur;
    }

    @Override
    public Player getTradingPlayer() {
        return commercant;
    }

    @Override
    public MerchantOffers getOffers() {
        if (offres == null) {
            offres = level() instanceof ServerLevel serveur ? Commerce.offres(serveur, fondation()) : new MerchantOffers();
        }
        return offres;
    }

    @Override
    public void overrideOffers(MerchantOffers nouvelles) {
        this.offres = nouvelles;
    }

    @Override
    public void notifyTrade(MerchantOffer offre) {
        offre.increaseUses();
        if (level() instanceof ServerLevel serveur) {
            Commerce.apresEchange(serveur, fondation(), offre);
            serveur.sendParticles(net.minecraft.core.particles.ParticleTypes.HAPPY_VILLAGER, getX(), getY() + 2.0, getZ(),
                    3, 0.3, 0.2, 0.3, 0.0);
        }
        if (commercant instanceof ServerPlayer sp) {
            ModCompetences.gagner(sp, Branche.COMMERCE, 5);
        }
    }

    @Override
    public void notifyTradeUpdated(ItemStack pile) {
    }

    @Override
    public int getVillagerXp() {
        return 0;
    }

    @Override
    public void overrideXp(int xp) {
    }

    @Override
    public boolean showProgressBar() {
        return false;
    }

    @Override
    public SoundEvent getNotifyTradeSound() {
        return SoundEvents.VILLAGER_YES;
    }

    @Override
    public boolean isClientSide() {
        return level().isClientSide();
    }

    @Override
    public boolean stillValid(Player joueur) {
        return commercant == joueur && isAlive() && distanceToSqr(joueur) < 64.0;
    }

    private void donnerOutil(ServerPlayer joueur, ItemStack tenu, Metier nouveau) {
        ItemStack ancien = getMainHandItem();
        if (!ancien.isEmpty() && level() instanceof ServerLevel serveur) {
            spawnAtLocation(serveur, ancien.copy());
        }
        setItemSlot(EquipmentSlot.MAINHAND, tenu.copyWithCount(1));
        setDropChance(EquipmentSlot.MAINHAND, 0.0F);
        if (!joueur.getAbilities().instabuild) {
            tenu.shrink(1);
        }
        changerMetier(nouveau);
        level().playSound(null, blockPosition(), SoundEvents.VILLAGER_YES, SoundSource.NEUTRAL, 1.0F, 1.0F);
        joueur.sendSystemMessage(Component.translatable("message.terresoubliees.habitant.metier", nom, nouveau.nom())
                .withStyle(ChatFormatting.GREEN));
        ModCompetences.gagner(joueur, Branche.COMMANDEMENT, 5);
    }

    private void fiche(ServerPlayer joueur) {
        Component lieu = village == null
                ? Component.translatable("message.terresoubliees.habitant.vagabond")
                : Component.translatable("message.terresoubliees.habitant.village", village.getX(), village.getY(), village.getZ());
        Component etat = Component.translatable(affame ? "message.terresoubliees.habitant.faim"
                : "message.terresoubliees.habitant.rassasie").withStyle(affame ? ChatFormatting.RED : ChatFormatting.GREEN);
        joueur.sendSystemMessage(Component.translatable("message.terresoubliees.habitant.fiche", nom, metier.nom(), lieu, etat));
        if (metier == Metier.SANS_METIER && village != null) {
            joueur.sendSystemMessage(Component.translatable("message.terresoubliees.habitant.outils").withStyle(ChatFormatting.GRAY));
        }
    }

    @Override
    public void die(DamageSource cause) {
        if (!level().isClientSide() && level() instanceof ServerLevel serveur) {
            ItemStack outil = getMainHandItem();
            if (!outil.isEmpty()) {
                spawnAtLocation(serveur, outil.copy());
                setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
            }
            Containers.dropContents(level(), this, sac);
        }
        super.die(cause);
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
        sortie.putInt("Faim", faim);
        sortie.putBoolean("Affame", affame);
        sortie.putInt("Apparence", apparence());
        sac.storeAsItemList(sortie.list("Sac", ItemStack.CODEC));
    }

    @Override
    protected void readAdditionalSaveData(ValueInput entree) {
        super.readAdditionalSaveData(entree);
        nom = entree.getStringOr("Nom", nom);
        metier = Metier.depuis(entree.getStringOr("Metier", Metier.SANS_METIER.id()));
        village = entree.getIntArray("Village").filter(a -> a.length == 3).map(a -> new BlockPos(a[0], a[1], a[2])).orElse(null);
        faim = entree.getIntOr("Faim", 0);
        affame = entree.getBooleanOr("Affame", false);
        this.entityData.set(DONNEE_APPARENCE, entree.getIntOr("Apparence", apparence()));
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
