package fr.terresoubliees.ui.client;

import com.geckolib.renderer.GeoEntityRenderer;
import fr.terresoubliees.citizens.Habitant;
import fr.terresoubliees.citizens.ModHabitants;
import fr.terresoubliees.core.TerresOubliees;
import fr.terresoubliees.entities.Cerf;
import fr.terresoubliees.entities.LoupDesNeiges;
import fr.terresoubliees.entities.Pillard;
import fr.terresoubliees.entities.PillardArcher;
import fr.terresoubliees.entities.Revenant;
import fr.terresoubliees.entities.RoiRevenant;
import fr.terresoubliees.entities.ModCreatures;
import fr.terresoubliees.entities.Sanglier;
import fr.terresoubliees.ui.ModMenus;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RegisterMenuScreensEvent;

/** Partie client uniquement (jamais chargée sur un serveur) : écrans des menus, puis rendus des créatures. */
@EventBusSubscriber(modid = TerresOubliees.MODID, value = Dist.CLIENT)
public final class ClientTerres {
    private ClientTerres() {}

    @SubscribeEvent
    static void ecrans(RegisterMenuScreensEvent evenement) {
        evenement.register(ModMenus.FONDERIE.get(), EcranFonderie::new);
        evenement.register(ModMenus.CONSEIL.get(), EcranConseil::new);
    }

    /** Rendu GeckoLib des habitants : modèle, texture et animations dans assets/terresoubliees/geckolib et textures/entity. */
    @SubscribeEvent
    static void rendus(EntityRenderersEvent.RegisterRenderers evenement) {
        evenement.registerEntityRenderer(ModHabitants.HABITANT.get(),
                ctx -> new GeoEntityRenderer<Habitant, LivingEntityRenderState>(ctx, new ModeleHabitant()));
        evenement.registerEntityRenderer(ModCreatures.LOUP_DES_NEIGES.get(),
                ctx -> new GeoEntityRenderer<LoupDesNeiges, LivingEntityRenderState>(ctx, ModCreatures.LOUP_DES_NEIGES.get()));
        // Les petits (marcassins, faons) sont réduits par GeckoLib selon l'échelle de l'entité (getScale).
        evenement.registerEntityRenderer(ModCreatures.SANGLIER.get(),
                ctx -> new GeoEntityRenderer<Sanglier, LivingEntityRenderState>(ctx, ModCreatures.SANGLIER.get()));
        evenement.registerEntityRenderer(ModCreatures.CERF.get(),
                ctx -> new GeoEntityRenderer<Cerf, LivingEntityRenderState>(ctx, ModCreatures.CERF.get()));
        evenement.registerEntityRenderer(ModCreatures.PILLARD.get(),
                ctx -> new GeoEntityRenderer<Pillard, LivingEntityRenderState>(ctx, ModCreatures.PILLARD.get()));
        evenement.registerEntityRenderer(ModCreatures.PILLARD_ARCHER.get(),
                ctx -> new GeoEntityRenderer<PillardArcher, LivingEntityRenderState>(ctx, ModCreatures.PILLARD_ARCHER.get()));
        evenement.registerEntityRenderer(ModCreatures.REVENANT.get(),
                ctx -> new GeoEntityRenderer<Revenant, LivingEntityRenderState>(ctx, ModCreatures.REVENANT.get()));
        // Le Roi Revenant : même squelette que les autres, rendu 1,4 fois plus grand
        evenement.registerEntityRenderer(ModCreatures.ROI_REVENANT.get(),
                ctx -> new GeoEntityRenderer<RoiRevenant, LivingEntityRenderState>(ctx, ModCreatures.ROI_REVENANT.get()).withScale(1.4F));
    }
}
