package fr.terresoubliees.ui.client;

import com.geckolib.constant.dataticket.DataTicket;
import com.geckolib.model.DefaultedEntityGeoModel;
import com.geckolib.renderer.base.GeoRenderState;
import fr.terresoubliees.citizens.Habitant;
import fr.terresoubliees.citizens.Metier;
import fr.terresoubliees.core.TerresOubliees;
import net.minecraft.resources.Identifier;

/**
 * Modèle GeckoLib des habitants : un modèle par métier (chapeau de paille, chapel de fer, bonnet, coiffe de maçon,
 * capuche) et une texture par métier et par apparence (teint, cheveux, barbe), produits par outils/habitants.py.
 */
public class ModeleHabitant extends DefaultedEntityGeoModel<Habitant> {
    private static final DataTicket<Integer> METIER = DataTicket.create("terresoubliees_metier", Integer.class);
    private static final DataTicket<Integer> APPARENCE = DataTicket.create("terresoubliees_apparence", Integer.class);

    private final Identifier[] modeles = new Identifier[Metier.values().length];
    private final Identifier[][] textures = new Identifier[Metier.values().length][Habitant.APPARENCES];

    public ModeleHabitant() {
        super(id("habitant"));
        for (Metier m : Metier.values()) {
            modeles[m.ordinal()] = buildFormattedModelPath(id("habitant_" + m.id()));
            for (int a = 0; a < Habitant.APPARENCES; a++) {
                textures[m.ordinal()][a] = buildFormattedTexturePath(id("habitant/" + m.id() + "_" + a));
            }
        }
    }

    private static Identifier id(String chemin) {
        return Identifier.fromNamespaceAndPath(TerresOubliees.MODID, chemin);
    }

    @Override
    public void addAdditionalStateData(Habitant habitant, Object lie, GeoRenderState etat) {
        super.addAdditionalStateData(habitant, lie, etat);
        etat.addGeckolibData(METIER, habitant.metierAffiche().ordinal());
        etat.addGeckolibData(APPARENCE, habitant.apparence());
    }

    private static int borne(int v, int n) {
        return v < 0 || v >= n ? 0 : v;
    }

    @Override
    public Identifier getModelResource(GeoRenderState etat) {
        return modeles[borne(etat.getOrDefaultGeckolibData(METIER, 0), modeles.length)];
    }

    @Override
    public Identifier getTextureResource(GeoRenderState etat) {
        int m = borne(etat.getOrDefaultGeckolibData(METIER, 0), modeles.length);
        return textures[m][borne(etat.getOrDefaultGeckolibData(APPARENCE, 0), Habitant.APPARENCES)];
    }
}
