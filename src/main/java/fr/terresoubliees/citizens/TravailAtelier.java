package fr.terresoubliees.citizens;

import fr.terresoubliees.production.Production;
import fr.terresoubliees.village.EntiteFondation;
import java.util.EnumSet;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;

/**
 * Travail des artisans (boulanger, scieur, mineur, forgeron, chasseur) : aller à son atelier, y travailler quelques secondes (gestes, fumée du four
 * ou sciure), puis rapporter la fournée au coffre du village, où {@link Production#artisan} transforme le blé en pain
 * ou les bûches en planches, avec un meilleur rendement que l'atelier seul. Pause de 30 secondes entre deux tournées.
 * Sans l'atelier de son métier, l'artisan flâne au village.
 */
public class TravailAtelier extends Goal {
    private static final int DUREE_TRAVAIL = 100;
    private static final int PAUSE = 600;
    private static final int PATIENCE = 400;
    private static final double VITESSE = 0.9;

    private enum Etape { ATTENDRE, ALLER, TRAVAILLER, RAPPORTER }

    private final Habitant habitant;
    private Etape etape = Etape.ATTENDRE;
    private BlockPos atelier;
    private int compteur;
    private int pause = 40;

    public TravailAtelier(Habitant habitant) {
        this.habitant = habitant;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK));
    }

    private static String planDe(Metier m) {
        return switch (m) {
            case BOULANGER -> "boulangerie";
            case SCIEUR -> "scierie";
            case MINEUR -> "mine";
            case FORGERON -> "forge";
            case CHASSEUR -> "cabane_chasseur";
            default -> null;
        };
    }

    @Override
    public boolean canUse() {
        if (planDe(habitant.metier()) == null || habitant.village() == null || habitant.affame()
                || !(habitant.level() instanceof ServerLevel)) {
            return false;
        }
        if (pause > 0) {
            pause--;
            return false;
        }
        atelier = chercherAtelier();
        if (atelier == null) {
            pause = 200; // pas encore d'atelier : on réessaie dans 10 secondes
            return false;
        }
        return true;
    }

    @Override
    public boolean canContinueToUse() {
        return planDe(habitant.metier()) != null && habitant.village() != null && !habitant.affame() && atelier != null
                && etape != Etape.ATTENDRE;
    }

    @Override
    public boolean requiresUpdateEveryTick() {
        return true;
    }

    @Override
    public void start() {
        changer(Etape.ALLER);
        allerVers(atelier);
    }

    @Override
    public void stop() {
        habitant.getNavigation().stop();
        etape = Etape.ATTENDRE;
        if (pause <= 0) {
            pause = 100;
        }
    }

    private BlockPos chercherAtelier() {
        EntiteFondation f = habitant.fondation();
        if (f == null) {
            return null;
        }
        String plan = planDe(habitant.metier());
        for (EntiteFondation.Batiment b : f.batiments()) {
            if (b.plan().equals(plan)) {
                return b.ancre();
            }
        }
        return null;
    }

    @Override
    public void tick() {
        ServerLevel niveau = (ServerLevel) habitant.level();
        switch (etape) {
            case ALLER -> marcher(atelier, Etape.TRAVAILLER);
            case TRAVAILLER -> travailler(niveau);
            case RAPPORTER -> rapporter(niveau);
            default -> { }
        }
    }

    private void marcher(BlockPos but, Etape ensuite) {
        if (habitant.blockPosition().distSqr(but) <= 9.0) {
            habitant.getNavigation().stop();
            changer(ensuite);
            return;
        }
        if (++compteur > PATIENCE) {
            pause = PAUSE; // chemin bloqué : on abandonne cette tournée
            changer(Etape.ATTENDRE);
        } else if (habitant.getNavigation().isDone()) {
            allerVers(but);
        }
    }

    private void travailler(ServerLevel niveau) {
        habitant.getLookControl().setLookAt(Vec3.atCenterOf(atelier));
        compteur++;
        if (compteur % 20 == 1) {
            habitant.triggerAnim("Travail", "coupe");
            SimpleParticleType particule = switch (habitant.metier()) {
                case BOULANGER -> ParticleTypes.SMOKE;
                case FORGERON -> ParticleTypes.FLAME;
                case MINEUR -> ParticleTypes.POOF;
                default -> ParticleTypes.CRIT;
            };
            niveau.sendParticles(particule, habitant.getX(), habitant.getY() + 1.2, habitant.getZ(), 6, 0.3, 0.3, 0.3, 0.02);
        }
        if (compteur >= DUREE_TRAVAIL) {
            changer(Etape.RAPPORTER);
            allerVers(habitant.village());
        }
    }

    private void rapporter(ServerLevel niveau) {
        BlockPos fondation = habitant.village();
        if (habitant.blockPosition().distSqr(fondation) <= 9.0) {
            habitant.getNavigation().stop();
            int n = Production.artisan(niveau, habitant.fondation(), habitant.metier());
            if (n > 0) {
                habitant.triggerAnim("Travail", "coupe");
                niveau.sendParticles(ParticleTypes.HAPPY_VILLAGER, habitant.getX(), habitant.getY() + 1.8, habitant.getZ(),
                        4, 0.3, 0.2, 0.3, 0.0);
            }
            EntiteFondation f = habitant.fondation();
            pause = f != null && f.aRecherche(fr.terresoubliees.technology.Recherche.MORAL) ? PAUSE / 2 : PAUSE;
            changer(Etape.ATTENDRE);
            return;
        }
        marcher(fondation, Etape.RAPPORTER);
    }

    private void changer(Etape nouvelle) {
        etape = nouvelle;
        compteur = 0;
    }

    private void allerVers(BlockPos pos) {
        habitant.getNavigation().moveTo(pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, VITESSE);
    }
}
