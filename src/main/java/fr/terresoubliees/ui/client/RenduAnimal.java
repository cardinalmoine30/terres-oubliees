package fr.terresoubliees.ui.client;

import com.geckolib.animatable.GeoEntity;
import com.geckolib.renderer.GeoEntityRenderer;
import com.geckolib.renderer.base.RenderPassInfo;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.animal.Animal;

/** Rendu GeckoLib d'un animal : les petits (marcassins, faons) sont dessinés à moitié taille. */
public class RenduAnimal<T extends Animal & GeoEntity> extends GeoEntityRenderer<T, LivingEntityRenderState> {
    public RenduAnimal(EntityRendererProvider.Context ctx, EntityType<? extends T> type) {
        super(ctx, type);
    }

    @Override
    public void scaleModelForRender(RenderPassInfo<LivingEntityRenderState> info, float largeur, float hauteur) {
        float k = info.renderState().isBaby ? 0.5F : 1.0F;
        super.scaleModelForRender(info, largeur * k, hauteur * k);
    }
}
