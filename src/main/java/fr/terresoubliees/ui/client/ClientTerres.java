package fr.terresoubliees.ui.client;

import fr.terresoubliees.core.TerresOubliees;
import fr.terresoubliees.ui.ModMenus;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterMenuScreensEvent;

/** Partie client uniquement (jamais chargée sur un serveur) : écrans des menus, puis rendus des créatures. */
@EventBusSubscriber(modid = TerresOubliees.MODID, value = Dist.CLIENT)
public final class ClientTerres {
    private ClientTerres() {}

    @SubscribeEvent
    static void ecrans(RegisterMenuScreensEvent evenement) {
        evenement.register(ModMenus.FONDERIE.get(), EcranFonderie::new);
    }
}
