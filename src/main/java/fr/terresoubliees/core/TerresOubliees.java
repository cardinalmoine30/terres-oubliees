package fr.terresoubliees.core;

import com.mojang.logging.LogUtils;
import fr.terresoubliees.blocks.ModBlocs;
import fr.terresoubliees.blocks.ModEntitesBloc;
import fr.terresoubliees.citizens.ModHabitants;
import fr.terresoubliees.config.Configuration;
import fr.terresoubliees.entities.ModCreatures;
import fr.terresoubliees.items.ModObjets;
import fr.terresoubliees.skills.ModCompetences;
import fr.terresoubliees.ui.ModMenus;
import fr.terresoubliees.ui.OngletsCreatifs;
import fr.terresoubliees.world.CarteEldoria;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.fml.event.lifecycle.FMLCommonSetupEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import org.slf4j.Logger;

/**
 * Point d'entrée du mod Les Terres Oubliées.
 * <p>Cette classe ne contient aucune logique de jeu : elle se contente de brancher chaque module
 * (blocs, objets, interface…) sur les bus d'événements de NeoForge.
 */
@Mod(TerresOubliees.MODID)
public final class TerresOubliees {
    public static final String MODID = "terresoubliees";
    public static final Logger LOGGER = LogUtils.getLogger();

    public TerresOubliees(IEventBus busMod, ModContainer conteneur) {
        conteneur.registerConfig(ModConfig.Type.SYNCED, Configuration.SPEC);

        // L'ordre compte : les objets de bloc ont besoin des blocs, les onglets ont besoin des deux.
        ModBlocs.enregistrer(busMod);
        ModObjets.enregistrer(busMod);
        ModEntitesBloc.enregistrer(busMod);
        ModMenus.enregistrer(busMod);
        ModHabitants.enregistrer(busMod);
        ModCreatures.enregistrer(busMod);
        ModCompetences.enregistrer(busMod);
        OngletsCreatifs.enregistrer(busMod);

        busMod.addListener(this::preparationCommune);
        NeoForge.EVENT_BUS.addListener(this::serveurDemarre);
        NeoForge.EVENT_BUS.addListener(CarteEldoria::enregistrer);
    }

    private void preparationCommune(FMLCommonSetupEvent evenement) {
        LOGGER.info("[Terres Oubliées] Initialisation : {} blocs, {} objets", ModBlocs.BLOCS.getEntries().size(),
                ModObjets.OBJETS.getEntries().size());
    }

    private void serveurDemarre(ServerStartedEvent evenement) {
        // Repère lu par le serveur de test de GitHub Actions (ci/test-server.sh).
        LOGGER.info("TERRES_OK serveur demarre avec Les Terres Oubliees");
        if (Configuration.JOURNAL_DETAILLE.get()) {
            ModObjets.OBJETS.getEntries().forEach(o -> LOGGER.info("[Terres Oubliées] objet chargé : {}", o.getId()));
        }
    }
}
