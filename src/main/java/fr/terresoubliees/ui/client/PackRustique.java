package fr.terresoubliees.ui.client;

import fr.terresoubliees.core.TerresOubliees;
import java.nio.file.Files;
import java.nio.file.Path;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.repository.Pack;
import net.minecraft.server.packs.repository.PackRepository;
import net.minecraft.server.packs.repository.PackSource;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.loading.FMLPaths;
import net.neoforged.neoforge.client.event.ScreenEvent;
import net.neoforged.neoforge.event.AddPackFindersEvent;

/**
 * Pack de textures « Terres Oubliées — Rustique » rangé dans le .jar (resourcepacks/rustique) :
 * il habille les blocs de Minecraft dans le style du mod.
 * <p>Il est activé tout seul au premier lancement, une seule fois : le joueur peut ensuite le retirer
 * dans Options → Packs de ressources (le fichier repère dans config/ empêche de le remettre).
 */
@EventBusSubscriber(modid = TerresOubliees.MODID, value = Dist.CLIENT)
public final class PackRustique {
    private static final Identifier EMPLACEMENT = Identifier.fromNamespaceAndPath(TerresOubliees.MODID, "resourcepacks/rustique");
    private static final String REPERE = "terresoubliees-pack-rustique.txt";
    private static boolean verifie;

    private PackRustique() {}

    @SubscribeEvent
    static void declarer(AddPackFindersEvent evenement) {
        evenement.addPackFinders(EMPLACEMENT, PackType.CLIENT_RESOURCES,
                Component.translatable("pack.terresoubliees.rustique"), PackSource.BUILT_IN, false, Pack.Position.TOP);
    }

    @SubscribeEvent
    static void premierEcran(ScreenEvent.Init.Post evenement) {
        if (verifie) {
            return;
        }
        verifie = true;
        try {
            Path repere = FMLPaths.CONFIGDIR.get().resolve(REPERE);
            if (Files.exists(repere)) {
                return;
            }
            Minecraft mc = Minecraft.getInstance();
            PackRepository depot = mc.getResourcePackRepository();
            String id = depot.getAvailableIds().stream().filter(i -> i.endsWith("resourcepacks/rustique")).findFirst().orElse(null);
            if (id != null && !depot.getSelectedIds().contains(id)) {
                depot.addPack(id);
                mc.options.updateResourcePacks(depot);
            }
            Files.writeString(repere, "Le pack « Terres Oubliées — Rustique » a été activé au premier lancement.\n"
                    + "Supprimez ce fichier pour qu'il soit réactivé au prochain démarrage.\n");
        } catch (Exception e) {
            TerresOubliees.LOGGER.warn("[Terres Oubliées] Le pack rustique n'a pas pu être activé : {}", e.toString());
        }
    }
}
