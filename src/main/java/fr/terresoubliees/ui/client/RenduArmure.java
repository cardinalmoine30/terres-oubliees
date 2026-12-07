package fr.terresoubliees.ui.client;

import com.geckolib.animatable.GeoItem;
import com.geckolib.model.DefaultedItemGeoModel;
import com.geckolib.renderer.GeoArmorRenderer;
import fr.terresoubliees.core.TerresOubliees;
import net.minecraft.client.renderer.entity.state.HumanoidRenderState;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.Item;

/**
 * Rendu des armures en volume. Les os du modèle portent des noms français, attachés ici aux parties du corps :
 * casque, corps, brasDroit, brasGauche, jambeDroite, jambeGauche, botteDroite, botteGauche.
 */
public class RenduArmure<T extends Item & GeoItem> extends GeoArmorRenderer<T, HumanoidRenderState> {

    public RenduArmure(String set) {
        super(new DefaultedItemGeoModel<T>(Identifier.fromNamespaceAndPath(TerresOubliees.MODID, "armure/" + set)));
    }

    @Override
    public String getBoneNameForSegment(HumanoidRenderState etat, ArmorSegment segment) {
        return switch (segment) {
            case HEAD -> "casque";
            case CHEST -> "corps";
            case RIGHT_ARM -> "brasDroit";
            case LEFT_ARM -> "brasGauche";
            case RIGHT_LEG -> "jambeDroite";
            case LEFT_LEG -> "jambeGauche";
            case RIGHT_FOOT -> "botteDroite";
            case LEFT_FOOT -> "botteGauche";
        };
    }
}
