package fr.terresoubliees.items;

import fr.terresoubliees.blocks.ModBlocs;
import fr.terresoubliees.core.TerresOubliees;
import fr.terresoubliees.resources.Gemme;
import fr.terresoubliees.resources.Metal;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.world.item.Item;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * Registre des objets du mod : matériaux des métaux, objets de bloc (la version « inventaire » de chaque bloc)
 * et outils ({@link Outils}).
 */
public final class ModObjets {
    public static final DeferredRegister.Items OBJETS = DeferredRegister.createItems(TerresOubliees.MODID);

    /** Matériaux (étain brut, lingots…), dans l'ordre d'affichage. */
    private static final List<DeferredItem<Item>> MATERIAUX = new ArrayList<>();
    private static final Map<String, DeferredItem<Item>> LINGOTS = new HashMap<>();

    static {
        for (Metal metal : Metal.TOUS) {
            if (metal.naturel()) {
                MATERIAUX.add(OBJETS.registerSimpleItem(metal.brut(), p -> p.rarity(metal.rarete().affichage())));
            }
            DeferredItem<Item> lingot = OBJETS.registerSimpleItem(metal.lingot(), p -> p.rarity(metal.rarete().affichage()));
            LINGOTS.put(metal.nom(), lingot);
            MATERIAUX.add(lingot);
        }
        for (Gemme g : Gemme.TOUTES) {
            MATERIAUX.add(OBJETS.registerSimpleItem(g.objet(), p -> p.rarity(g.rarete().affichage())));
        }
        ModBlocs.tous().values().forEach(bloc -> OBJETS.registerSimpleBlockItem(bloc));
        Outils.enregistrer();
        Equipement.enregistrer();
        Armures.enregistrer();
        ObjetsVillage.enregistrer();
    }

    private ModObjets() {}

    /** Lingot d'un métal du mod, par son nom (« etain », « bronze »…). */
    public static Item lingot(String metal) {
        return LINGOTS.get(metal).get();
    }

    public static List<DeferredItem<Item>> materiaux() {
        return Collections.unmodifiableList(MATERIAUX);
    }

    public static void enregistrer(IEventBus busMod) {
        OBJETS.register(busMod);
    }
}
