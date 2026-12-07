package fr.terresoubliees.items;

import com.geckolib.animatable.GeoItem;
import com.geckolib.animatable.client.GeoRenderProvider;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.renderer.GeoArmorRenderer;
import com.geckolib.util.GeckoLibUtil;
import fr.terresoubliees.ui.client.RenduArmure;
import java.util.function.Consumer;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/**
 * Pièce d'armure en volume : le rendu porté vient d'un modèle GeckoLib
 * ({@code assets/terresoubliees/geckolib/models/item/armure/<set>.geo.json}) commun aux quatre pièces du set.
 */
public class ArmureGeo extends Item implements GeoItem {
    private final String set;
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);

    public ArmureGeo(String set, Item.Properties proprietes) {
        super(proprietes);
        this.set = set;
    }

    /** Identifiant du set (« mithril », « glaciaire »…). */
    public String set() {
        return set;
    }

    @Override
    public void createGeoRenderer(Consumer<GeoRenderProvider> consommateur) {
        consommateur.accept(new GeoRenderProvider() {
            private GeoArmorRenderer<?, ?> rendu;

            @Override
            public GeoArmorRenderer<?, ?> getGeoArmorRenderer(ItemStack pile, EquipmentSlot emplacement) {
                if (rendu == null) {
                    rendu = new RenduArmure<ArmureGeo>(set);
                }
                return rendu;
            }
        });
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controleurs) {
        // armure immobile : elle suit simplement les mouvements du corps
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return cache;
    }
}
