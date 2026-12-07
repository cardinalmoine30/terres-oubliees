package fr.terresoubliees.village;

import fr.terresoubliees.blocks.ModEntitesBloc;
import fr.terresoubliees.citizens.Habitant;
import fr.terresoubliees.citizens.Noms;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.AABB;

/**
 * Données d'un village, gardées dans sa pierre de fondation (prototype de la phase 1) : nom, date de fondation, niveau.
 * <p>En phase 3, ces données passeront dans une sauvegarde globale du monde (SavedData) pour que les villages
 * continuent de produire quand ils sont loin du joueur, et la pierre deviendra le cœur de l'hôtel de ville.
 */
public class EntiteFondation extends BlockEntity {
    /** Population maximale d'un campement (niveau 1). */
    public static final int POPULATION_MAX = 5;

    private String nom = "";
    private long fondeLe;
    private int niveauVillage = 1;

    public EntiteFondation(BlockPos pos, BlockState etat) {
        super(ModEntitesBloc.FONDATION.get(), pos, etat);
    }

    /** Donne un nom au village s'il n'en a pas encore (pose par un joueur, par commande ou par structure). */
    public void fonderSiBesoin(Level niveau) {
        if (nom.isEmpty()) {
            nom = Noms.village(niveau.getRandom());
            fondeLe = niveau.getGameTime();
            setChanged();
        }
    }

    public String nom() {
        return nom;
    }

    public int niveauVillage() {
        return niveauVillage;
    }

    public long fondeLe() {
        return fondeLe;
    }

    /** Habitants vivants rattachés à cette pierre, dans la zone chargée autour du village. */
    public List<Habitant> habitants(Level niveau) {
        AABB zone = new AABB(worldPosition).inflate(64.0);
        return niveau.getEntitiesOfClass(Habitant.class, zone, h -> worldPosition.equals(h.village()));
    }

    @Override
    protected void loadAdditional(ValueInput entree) {
        super.loadAdditional(entree);
        nom = entree.getStringOr("Nom", "");
        fondeLe = entree.getLongOr("FondeLe", 0L);
        niveauVillage = entree.getIntOr("Niveau", 1);
    }

    @Override
    protected void saveAdditional(ValueOutput sortie) {
        super.saveAdditional(sortie);
        sortie.putString("Nom", nom);
        sortie.putLong("FondeLe", fondeLe);
        sortie.putInt("Niveau", niveauVillage);
    }
}
